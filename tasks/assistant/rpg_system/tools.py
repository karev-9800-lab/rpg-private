"""Инструменты для brain (tool-calls)."""
import os
import json
import logging
from datetime import datetime, date
import psycopg2

log = logging.getLogger("tools")

def _db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),
        dbname=os.getenv("DB_NAME", "rpg_stats"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS", ""))

def _log_undo(tool, args, before, after, reversible=True):
    conn = _db(); cur = conn.cursor()
    cur.execute("""INSERT INTO tool_undo_log (tool, args, before_state, after_state, reversible)
                   VALUES (%s,%s,%s,%s,%s)""",
                (tool, json.dumps(args), json.dumps(before), json.dumps(after), reversible))
    conn.commit(); cur.close(); conn.close()

# --- Tier 0: read ---
def list_tasks(filter=None, status="pending", limit=50):
    """Список задач с фильтрацией."""
    from datetime import date
    conn = _db(); cur = conn.cursor()
    q = "SELECT task_uuid, title, due_date, priority, status FROM tasks_history WHERE status=%s"
    params = [status]
    if filter and "due_before:" in filter:
        d = filter.split("due_before:")[1]
        q += " AND due_date <= %s AND due_date >= %s"
        params.extend([d, date.today().isoformat()])  # от сегодня до указанной даты
    else:
        # По умолчанию исключаем задачи старше 3 месяцев
        q += " AND due_date >= %s"
        params.append((date.today() - timedelta(days=90)).isoformat())
    q += " ORDER BY due_date LIMIT %s"
    params.append(limit)
    cur.execute(q, params)
    rows = cur.fetchall(); cur.close(); conn.close()
    return [{"uuid": r[0], "title": r[1], "due": str(r[2]), "priority": r[3], "status": r[4]} for r in rows]

def get_task_details(task_uuid):
    """Детали одной задачи."""
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT title, description, due_date, priority, status FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    r = cur.fetchone(); cur.close(); conn.close()
    if not r: return None
    return {"uuid": task_uuid, "title": r[0], "description": r[1], "due": str(r[2]), "priority": r[3], "status": r[4]}

def get_stats():
    """Статистика по задачам."""
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT status, COUNT(*) FROM tasks_history GROUP BY status")
    rows = cur.fetchall(); cur.close(); conn.close()
    return dict(rows)

# --- Tier 1: reversible ---
def update_priority(task_uuid, priority):
    """Изменить приоритет задачи (1-9)."""
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT priority FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    r = cur.fetchone()
    if not r: return {"error": "задача не найдена"}
    before = {"priority": r[0]}
    cur.execute("UPDATE tasks_history SET priority=%s WHERE task_uuid=%s", (priority, task_uuid))
    conn.commit(); cur.close(); conn.close()
    _log_undo("update_priority", {"task_uuid": task_uuid, "priority": priority}, before, {"priority": priority})
    return {"ok": True, "task_uuid": task_uuid, "new_priority": priority}

def reschedule(task_uuid, new_date):
    """Перенести дедлайн."""
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT due_date FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    r = cur.fetchone()
    if not r: return {"error": "задача не найдена"}
    before = {"due_date": str(r[0])}
    cur.execute("UPDATE tasks_history SET due_date=%s WHERE task_uuid=%s", (new_date, task_uuid))
    conn.commit(); cur.close(); conn.close()
    _log_undo("reschedule", {"task_uuid": task_uuid, "new_date": new_date}, before, {"due_date": new_date})
    return {"ok": True, "task_uuid": task_uuid, "new_date": new_date}

def complete_task(task_uuid):
    """Закрыть задачу."""
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT status FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    r = cur.fetchone()
    if not r: return {"error": "задача не найдена"}
    before = {"status": r[0]}
    cur.execute("UPDATE tasks_history SET status='completed', completed_at=NOW() WHERE task_uuid=%s", (task_uuid,))
    conn.commit(); cur.close(); conn.close()
    _log_undo("complete_task", {"task_uuid": task_uuid}, before, {"status": "completed"})
    return {"ok": True, "task_uuid": task_uuid}

def create_task(title, due_date=None, priority=5, description=""):
    """Создать задачу (возвращает uuid)."""
    from task_manager import TaskManager
    tm = TaskManager()
    uid = tm.create_task(
        title=title,
        description=description,
        due_date=datetime.strptime(due_date, "%Y-%m-%d") if due_date else None,
        priority=priority,
        calendar_name="задачи"
    )
    if not uid: return {"error": "не удалось создать"}
    _log_undo("create_task", {"title": title}, {}, {"task_uuid": uid})
    return {"ok": True, "task_uuid": uid}

# --- Tier 2: destructive ---
def delete_task(task_uuid, confirm=False):
    """Удалить задачу (требует confirm=True)."""
    if not confirm:
        return {"error": "требует подтверждения: добавь confirm=true"}
    conn = _db(); cur = conn.cursor()
    cur.execute("SELECT title FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    r = cur.fetchone()
    if not r: return {"error": "задача не найдена"}
    before = {"title": r[0]}
    cur.execute("DELETE FROM tasks_history WHERE task_uuid=%s", (task_uuid,))
    conn.commit(); cur.close(); conn.close()
    _log_undo("delete_task", {"task_uuid": task_uuid}, before, {}, reversible=False)
    return {"ok": True, "task_uuid": task_uuid}

# --- Registry ---
TOOLS = {
    "list_tasks": {"func": list_tasks, "tier": 0, "args": ["filter", "status", "limit"]},
    "get_task_details": {"func": get_task_details, "tier": 0, "args": ["task_uuid"]},
    "get_stats": {"func": get_stats, "tier": 0, "args": []},
    "update_priority": {"func": update_priority, "tier": 1, "args": ["task_uuid", "priority"]},
    "reschedule": {"func": reschedule, "tier": 1, "args": ["task_uuid", "new_date"]},
    "complete_task": {"func": complete_task, "tier": 1, "args": ["task_uuid"]},
    "create_task": {"func": create_task, "tier": 1, "args": ["title", "due_date", "priority", "description"]},
    "delete_task": {"func": delete_task, "tier": 2, "args": ["task_uuid", "confirm"]},
}

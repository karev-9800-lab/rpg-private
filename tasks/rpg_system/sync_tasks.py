import os, time, logging, vobject
from datetime import datetime, date, timedelta
import caldav, psycopg2, urllib3
urllib3.disable_warnings()

log = logging.getLogger("sync")

# ===== ГЛОБАЛЬНЫЕ ФУНКЦИИ =====
def _db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),
        dbname=os.getenv("DB_NAME", "rpg_stats"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS", ""))

def _calendar():
    client = caldav.DAVClient(
        url=os.getenv("NEXTCLOUD_URL") or os.getenv("NEXTCLOUD_URL_ASSIST"),
        username=os.getenv("NEXTCLOUD_USER"),
        password=os.getenv("NEXTCLOUD_PASS"),
        ssl_verify_cert=False)
    for cal in client.principal().calendars():
        if cal.get_display_name().lower() == "задачи":
            return cal
    log.error("Календарь 'задачи' не найден")
    return None

def _due(vt):
    if not hasattr(vt, "due"): return None
    v = vt.due.value
    return v.date() if isinstance(v, datetime) else (v if isinstance(v, date) else None)

# ===== ОЧИСТКА ПРОСРОЧКИ =====
def cleanup_overdue():
    """Помечаем задачи старше 90 дней как failed."""
    try:
        conn = _db()
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("""UPDATE tasks_history SET status='failed', failed_at=NOW()
                       WHERE status='pending' AND due_date < CURRENT_DATE - INTERVAL '90 days'""")
        n = cur.rowcount
        conn.commit(); cur.close(); conn.close()
        if n:
            log.info("🗑 cleanup: %d просроченных задач помечены failed", n)
    except Exception as e:
        log.error("cleanup error: %s", e)

# ===== СИНК =====
def sync_once():
    cal = _calendar()
    if not cal: return 0, 0
    conn = _db()
    conn.autocommit = True
    cur = conn.cursor()
    n_open = n_done = n_err = 0
    transitions = []

    for todo in cal.todos(include_completed=True):
        try:
            vt = vobject.readOne(todo.data).vtodo
            uid = str(vt.uid.value)
            title = str(vt.summary.value) if hasattr(vt, "summary") else ""
            done = hasattr(vt, "status") and str(vt.status.value).upper() == "COMPLETED"
            st = "completed" if done else "pending"

            cur.execute("SELECT status FROM tasks_history WHERE task_uuid=%s", (uid,))
            prev = cur.fetchone()
            was = prev[0] if prev else None

            cur.execute("""INSERT INTO tasks_history
                (task_uuid, title, category, calendar_name, status, due_date, completed_at, created_date, xp_reward)
                VALUES (%s,%s,'campaign','задачи',%s,%s,%s,CURRENT_DATE,10)
                ON CONFLICT (task_uuid) DO UPDATE SET
                    title=EXCLUDED.title, status=EXCLUDED.status, due_date=EXCLUDED.due_date,
                    completed_at = CASE WHEN EXCLUDED.status='completed'
                        THEN COALESCE(tasks_history.completed_at, NOW()) ELSE NULL END""",
                (uid, title, st, _due(vt), datetime.now() if done else None))

            try:
                cur.execute("""UPDATE campaign_log SET status=%s,
                    completed_at = CASE WHEN %s THEN COALESCE(completed_at, NOW()) ELSE completed_at END
                    WHERE nc_uid=%s""", (st, done, uid))
            except Exception:
                pass

            if done and was is not None and was != "completed":
                transitions.append((uid, title))

            n_done += done; n_open += (not done)
        except Exception as e:
            n_err += 1
            if n_err <= 3: log.error("sync err: %s", e)

    cur.close(); conn.close()
    log.info("🔄 sync: open=%d done=%d err=%d new_completed=%d", n_open, n_done, n_err, len(transitions))

    if transitions:
        try:
            from rpg_system.achievements import process
            process(transitions)
        except Exception as e:
            log.error("achievements: %s", e)
    return n_open, n_done

def sync_loop(interval=900):
    log.info("🔄 sync_loop запущен (интервал %dс)", interval)
    cleanup_overdue()
    while True:
        try: sync_once()
        except Exception as e: log.error("loop: %s", e)
        time.sleep(interval)

if __name__ == "__main__":
    sync_loop(60)

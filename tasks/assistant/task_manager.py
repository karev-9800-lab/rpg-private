"""Управление задачами через CalDAV с корректным ICS."""
import os, uuid, logging, caldav, vobject, psycopg2, json
from datetime import datetime, timedelta
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

class TaskManager:
    def __init__(self):
        # ЯВНЫЙ приоритет: сначала ASSIST, потом обычный URL
        self.nc_url = os.getenv('NEXTCLOUD_URL_ASSIST') or os.getenv('NEXTCLOUD_URL')
        logger.info(f"🔗 TaskManager подключается к: {self.nc_url}")
        
        self.client = caldav.DAVClient(
            url=self.nc_url,
            username=os.getenv('NEXTCLOUD_USER'),
            password=os.getenv('NEXTCLOUD_PASS'),
            ssl_verify_cert=False # Критично для внутренних https соединений в Docker
        )
        self._calendar = None

    def _get_calendar(self, name="задачи"):
        if self._calendar: return self._calendar
        try:
            for cal in self.client.principal().calendars():
                if cal.get_display_name().lower() == name.lower():
                    self._calendar = cal
                    return cal
        except Exception as e:
            logger.error(f"❌ Ошибка получения календарей: {e}")
        return None

    def create_task(self, title, description="", due_date=None, priority=5,
                    calendar_name="задачи", parent_uid=None):
        calendar = self._get_calendar(calendar_name)
        if not calendar: 
            logger.error(f"❌ Календарь '{calendar_name}' не найден!")
            return ""
            
        task_uid = str(uuid.uuid4())
        due = due_date or datetime.now() + timedelta(days=1)
        try:
            cal = vobject.iCalendar()
            cal.add('prodid').value = '-//RPG Assistant//RU'
            cal.add('version').value = '2.0'
            todo = cal.add('vtodo')
            todo.add('uid').value = task_uid
            todo.add('summary').value = str(title)
            todo.add('description').value = str(description or '')
            todo.add('status').value = 'NEEDS-ACTION'
            todo.add('due').value = due
            todo.add('priority').value = str(priority)
            if parent_uid: todo.add('related-to').value = str(parent_uid)
            
            calendar.save_event(cal.serialize())
            logger.info(f"✅ Задача создана: {title[:40]}")
            return task_uid
        except Exception as e:
            logger.error(f"❌ Ошибка создания задачи: {e}")
            return ""

    def get_tasks_today(self):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""SELECT title, calendar_name, status, xp_reward FROM tasks_history
            WHERE status='pending' AND (due_date=CURRENT_DATE OR due_date IS NULL)
            ORDER BY priority ASC LIMIT 20""")
        tasks = [{'title': r[0], 'calendar': r[1], 'status': r[2], 'xp': r[3]} for r in cur.fetchall()]
        cur.close(); conn.close(); return tasks

    def _db(self):
        return psycopg2.connect(host=os.getenv('DB_HOST','postgres'),
            dbname=os.getenv('DB_NAME','rpg_stats'), user=os.getenv('DB_USER','rpg_user'),
            password=os.getenv('DB_PASS',''))

    def get_stats_summary(self):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""SELECT COUNT(*) FILTER (WHERE status='completed'), COUNT(*) FILTER (WHERE status='failed'), COALESCE(SUM(xp_reward),0) FROM tasks_history WHERE LOWER(calendar_name)='дисциплина' AND status IN ('completed','failed') AND COALESCE(completed_at, failed_at) >= CURRENT_DATE - INTERVAL '7 days'""")
        c7, f7, xp7 = cur.fetchone()

        cur.execute("""SELECT COUNT(*) FILTER (WHERE status='completed'), COUNT(*) FILTER (WHERE status='failed'), COALESCE(SUM(xp_reward),0) FROM tasks_history WHERE status IN ('completed','failed','overdue')""")
        ca, fa, xpa = cur.fetchone()
        level = max(int(xpa // 1000) + 1, 1)

        cur.execute("""WITH RECURSIVE d AS (SELECT DISTINCT DATE(COALESCE(completed_at, failed_at)) dt FROM tasks_history WHERE status='completed' AND COALESCE(completed_at, failed_at) IS NOT NULL), s AS (SELECT MAX(dt) dt FROM d HAVING MAX(dt) >= CURRENT_DATE - 1), rec AS (SELECT dt, 1 n FROM s UNION ALL SELECT d.dt, rec.n+1 FROM rec JOIN d ON d.dt = rec.dt - 1) SELECT COALESCE((SELECT MAX(n) FROM rec),0)""")
        cur_streak = cur.fetchone()[0]

        cur.execute("""WITH d AS (SELECT DISTINCT DATE(COALESCE(completed_at, failed_at)) dt FROM tasks_history WHERE status='completed' AND COALESCE(completed_at, failed_at) IS NOT NULL), g AS (SELECT dt, dt - (ROW_NUMBER() OVER (ORDER BY dt))::int grp FROM d) SELECT COALESCE(MAX(cnt),0) FROM (SELECT grp, COUNT(*) cnt FROM g GROUP BY grp) x""")
        best_streak = cur.fetchone()[0]

        cur.execute("""SELECT CASE WHEN title ILIKE '%отжим%' OR title ILIKE '%присед%' THEN '💪 База' WHEN title ILIKE '%пробеж%' THEN '🏃 Пробежка' WHEN title ILIKE '%калистеник%' OR title ILIKE '%турник%' OR title ILIKE '%силов%' THEN '🏋️ Силовая' WHEN title ILIKE '%медитац%' THEN '🧘 Медитация' WHEN title ILIKE '%душ%' OR title ILIKE '%холодн%' THEN '❄️ Холодный душ' WHEN title ILIKE '%прогулк%' THEN '🌳 Прогулка' WHEN title ILIKE '%книг%' OR title ILIKE '%читан%' THEN '📖 Чтение' WHEN title ILIKE '%курс%' OR title ILIKE '%duolingo%' THEN '📚 Обучение' ELSE '📌 Другое' END AS cat, COUNT(*) FILTER (WHERE status='completed'), COUNT(*) FILTER (WHERE status='failed'), COALESCE(SUM(xp_reward),0) FROM tasks_history WHERE LOWER(calendar_name)='дисциплина' AND status IN ('completed','failed') AND COALESCE(completed_at, failed_at) >= CURRENT_DATE - INTERVAL '7 days' GROUP BY 1 HAVING COUNT(*) > 0 ORDER BY 3 DESC""")
        breakdown = [{'category': r[0], 'done': r[1], 'failed': r[2], 'xp': int(r[3])} for r in cur.fetchall()]

        cur.execute("""SELECT title, COUNT(*) FROM tasks_history WHERE status='failed' AND LOWER(calendar_name)='дисциплина' AND failed_at >= CURRENT_DATE - INTERVAL '7 days' GROUP BY title ORDER BY 2 DESC LIMIT 3""")
        top_fail = [{'task': r[0], 'fails': r[1]} for r in cur.fetchall()]

        cur.execute("""SELECT COUNT(*) FROM tasks_history WHERE status='pending' AND (due_date=CURRENT_DATE OR due_date IS NULL)""")
        pending_today = cur.fetchone()[0]

        cur.close(); conn.close()
        return {
            'period': 'last_7_days',
            'week': {'completed': c7, 'failed': f7, 'net_xp': int(xp7)},
            'all_time': {'completed': ca, 'failed': fa, 'net_xp': int(xpa)},
            'hero': {'level': level, 'current_streak': cur_streak, 'best_streak': best_streak},
            'breakdown_7d': breakdown,
            'top_failures_7d': top_fail,
            'pending_today': pending_today,
        }

    def remove_due_date(self, keyword):
        calendar = self._get_calendar("задачи")
        if not calendar: return 0
        count = 0
        try:
            for todo in calendar.todos(include_completed=False):
                try:
                    cal = vobject.readOne(todo.data)
                    if not hasattr(cal, 'vtodo'): continue
                    vtodo = cal.vtodo
                    title = str(vtodo.summary.value) if hasattr(vtodo, 'summary') else ""
                    if keyword.lower() in title.lower() and hasattr(vtodo, 'due'):
                        vtodo.remove(vtodo.due)
                        calendar.save_event(cal.serialize()); count += 1
                except Exception: continue
        except Exception as e:
            logger.error(f"Ошибка remove_due_date: {e}")
        return count

import re, logging, vobject
from datetime import datetime, date, timedelta
from task_manager import TaskManager

logger = logging.getLogger(__name__)

MINIMUM = [
    ('funnel',  'отклик в воронку (минимум 1)'),
    ('english', 'английский 30 мин'),
    ('body',    'тело 30 мин (спорт/душ/прогулка)'),
]
KEYWORD_MAP = {
    'funnel':  ['отклик', 'воронк', 'собес', 'ответ', 'компани'],
    'english': ['англий', 'english', 'слов'],
    'body':    ['пробеж', 'спорт', 'база', 'душ', 'тело', 'зал', 'прогулк'],
}

class CareerManager(TaskManager):
    # ---------- ВОРОНКА ----------
    def log_funnel(self, company, stage):
        conn = self._db(); cur = conn.cursor()
        cur.execute("INSERT INTO job_funnel (company, stage) VALUES (%s,%s) RETURNING id",
                    (company.strip(), stage))
        fid = cur.fetchone()[0]
        conn.commit(); cur.close(); conn.close()
        return fid

    def funnel_report(self):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""SELECT stage,
                              COUNT(*) FILTER (WHERE tx_date >= CURRENT_DATE - 7) AS w,
                              COUNT(*) AS m
                       FROM job_funnel
                       WHERE tx_date >= CURRENT_DATE - 30
                       GROUP BY stage""")
        rows = {r[0]: (r[1], r[2]) for r in cur.fetchall()}
        cur.close(); conn.close()
        return rows

    # ---------- ДНЕВНОЙ МИНИМУМ ----------
    def _today_title(self, label):
        return f"🎯 Минимум {date.today().isoformat()}: {label}"

    def create_minimum_today(self):
        created = []
        for key, label in MINIMUM:
            title = self._today_title(label)
            if self.find_todo(title[:40]):
                continue
            uid = self.create_task(title=title,
                                   description="Дневной минимум системы. Выполни — и день засчитан.",
                                   due_date=datetime.now() + timedelta(hours=1), priority=1, calendar_name="задачи")
            if uid:
                created.append(label)
        return created

    def complete_minimum(self, keys):
        done = []
        for key in keys:
            label = dict(MINIMUM).get(key)
            if not label:
                continue
            todo = self.find_todo(self._today_title(label)[:40])
            if todo and self._complete_todo(todo):
                done.append(label)
        return done

    def minimum_streak(self):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""WITH d AS (
            SELECT DATE(completed_at) dt FROM tasks_history
            WHERE title LIKE '🎯 Минимум%' AND status='completed'
            GROUP BY 1 HAVING COUNT(DISTINCT title) >= 3),
        s AS (SELECT MAX(dt) dt FROM d HAVING MAX(dt) >= CURRENT_DATE - 1),
        rec AS (SELECT dt, 1 n FROM s
                UNION ALL SELECT d.dt, rec.n+1 FROM rec JOIN d ON d.dt = rec.dt - 1)
        SELECT COALESCE((SELECT MAX(n) FROM rec),0)""")
        st = cur.fetchone()[0]
        cur.close(); conn.close()
        return st

    # ---------- НАСТРОЕНИЕ ----------
    def set_mood(self, mood):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""INSERT INTO mood_log(day, mood) VALUES (CURRENT_DATE, %s)
                       ON CONFLICT (day) DO UPDATE SET mood = EXCLUDED.mood""", (mood,))
        conn.commit(); cur.close(); conn.close()

    # ---------- D-DAY ----------
    def dday(self):
        conn = self._db(); cur = conn.cursor()
        cur.execute("SELECT value FROM finance_settings WHERE key='savings'")
        r = cur.fetchone(); savings = float(r[0]) if r else 0.0
        cur.execute("SELECT value FROM system_settings WHERE key='monthly_burn'")
        burn = float(cur.fetchone()[0])
        cur.execute("SELECT value FROM system_settings WHERE key='housing_paid_until'")
        housing = date.fromisoformat(cur.fetchone()[0])
        cur.close(); conn.close()
        days_money = int(savings / burn * 30.44) if burn > 0 else 9999
        dday_date = date.today() + timedelta(days=days_money)
        return {'savings': savings, 'burn': burn, 'days_money': days_money,
                'dday': dday_date, 'housing_days': (housing - date.today()).days,
                'housing_until': housing}

    # ---------- CALDAV HELPERS ----------
    def find_todo(self, keyword):
        calendar = self._get_calendar("задачи")
        if not calendar:
            return None
        for todo in calendar.todos(include_completed=False):
            try:
                cal = vobject.readOne(todo.data)
                vt = cal.vtodo
                title = str(vt.summary.value) if hasattr(vt, 'summary') else ""
                if keyword.lower() in title.lower():
                    return todo
            except Exception:
                continue
        return None

    def _complete_todo(self, todo):
        try:
            todo.complete()
            return True
        except Exception as e:
            logger.error(f"complete failed: {e}")
            return False

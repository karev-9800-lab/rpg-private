import logging
import psycopg2
from psycopg2.extras import execute_values
from contextlib import contextmanager
from typing import List

logger = logging.getLogger(__name__)

class DBManager:
    def __init__(self, host, dbname, user, password, port=5432):
        self.conn_params = {"host":host,"dbname":dbname,"user":user,"password":password,"port":port}

    @contextmanager
    def get_connection(self):
        conn = psycopg2.connect(**self.conn_params)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_schema(self):
        with self.get_connection() as conn, conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks_history (
                    id SERIAL PRIMARY KEY, task_uuid VARCHAR(255) UNIQUE,
                    title TEXT NOT NULL, description TEXT,
                    created_date DATE DEFAULT CURRENT_DATE, due_date DATE,
                    category VARCHAR(50), calendar_name VARCHAR(100),
                    status VARCHAR(20) DEFAULT 'pending',
                    completed_at TIMESTAMP, failed_at TIMESTAMP, overdue_at TIMESTAMP,
                    xp_reward INT DEFAULT 0, gold_reward INT DEFAULT 0,
                    streak_bonus_applied BOOLEAN DEFAULT FALSE);
                CREATE TABLE IF NOT EXISTS task_qualities (
                    id SERIAL PRIMARY KEY,
                    task_uuid VARCHAR(255) REFERENCES tasks_history(task_uuid) ON DELETE CASCADE,
                    quality VARCHAR(50) NOT NULL, points INT NOT NULL,
                    recorded_at TIMESTAMP DEFAULT NOW());
                CREATE TABLE IF NOT EXISTS daily_quality_scores (
                    id SERIAL PRIMARY KEY, stat_date DATE UNIQUE,
                    strength INT DEFAULT 0, endurance INT DEFAULT 0,
                    flexibility INT DEFAULT 0, speed INT DEFAULT 0,
                    agility INT DEFAULT 0, total_points INT DEFAULT 0,
                    current_streak INT DEFAULT 0, gold_earned INT DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT NOW());
                CREATE TABLE IF NOT EXISTS achievements (
                    id SERIAL PRIMARY KEY, name VARCHAR(100) UNIQUE,
                    unlocked_at TIMESTAMP DEFAULT NOW());
                CREATE TABLE IF NOT EXISTS achievements_progress (
                    id SERIAL PRIMARY KEY, achievement_key VARCHAR(100),
                    level INT, unlocked_at TIMESTAMP DEFAULT NOW(),
                    reward_claimed BOOLEAN DEFAULT FALSE, UNIQUE(achievement_key, level));
                CREATE TABLE IF NOT EXISTS hero_wallet (
                    id SERIAL PRIMARY KEY, total_gold BIGINT DEFAULT 0,
                    total_xp BIGINT DEFAULT 0, current_level INT DEFAULT 1,
                    current_streak INT DEFAULT 0, best_streak INT DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT NOW());
                INSERT INTO hero_wallet (id) VALUES (1) ON CONFLICT (id) DO NOTHING;
                CREATE TABLE IF NOT EXISTS weekly_bosses (
                    id SERIAL PRIMARY KEY, week_start DATE UNIQUE,
                    name VARCHAR(100), max_hp INT, current_hp INT,
                    damage_dealt INT DEFAULT 0, defeated BOOLEAN DEFAULT FALSE,
                    loot_reward TEXT, gold_reward INT DEFAULT 0,
                    created_at TIMESTAMP DEFAULT NOW());
                CREATE TABLE IF NOT EXISTS ai_insights (
                    id SERIAL PRIMARY KEY, insight_type VARCHAR(50),
                    content TEXT, stats_snapshot JSONB,
                    created_at TIMESTAMP DEFAULT NOW());
                CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks_history(status);
                CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks_history(completed_at);
                CREATE INDEX IF NOT EXISTS idx_tasks_calendar ON tasks_history(calendar_name);
                CREATE INDEX IF NOT EXISTS idx_qualities_task ON task_qualities(task_uuid);
                CREATE INDEX IF NOT EXISTS idx_qualities_quality ON task_qualities(quality);
            """)
            logger.info("✅ Схема БД инициализирована")

    def upsert_tasks_batch(self, tasks):
        if not tasks: return 0
        values = []
        for t in tasks:
            st = t.status.value if hasattr(t.status,'value') else t.status
            xp = t.xp_reward or 0
            if st == 'failed':
                base = xp if xp > 0 else 20
                xp = -int(base * 0.4) or -8
            values.append((t.uid, t.title, t.description, t.due_date,
                           t.category.value if hasattr(t.category,'value') else t.category,
                           t.calendar_name, st, t.completed_at, t.created_date, xp))
        query = """INSERT INTO tasks_history
            (task_uuid,title,description,due_date,category,calendar_name,status,completed_at,created_date,xp_reward)
            VALUES %s ON CONFLICT (task_uuid) DO UPDATE SET
            title=EXCLUDED.title, description=EXCLUDED.description, due_date=EXCLUDED.due_date,
            category=EXCLUDED.category, calendar_name=EXCLUDED.calendar_name, status=EXCLUDED.status,
            completed_at=EXCLUDED.completed_at, xp_reward=EXCLUDED.xp_reward,
            failed_at=CASE WHEN EXCLUDED.status='failed' THEN NOW() ELSE tasks_history.failed_at END"""
        with self.get_connection() as conn, conn.cursor() as cur:
            execute_values(cur, query, values)
        return len(values)

    def update_mark_overdue(self, today):
        with self.get_connection() as conn, conn.cursor() as cur:
            cur.execute("UPDATE tasks_history SET status='overdue', overdue_at=NOW() WHERE status='pending' AND due_date < %s AND due_date IS NOT NULL", (today,))

    def get_wallet(self):
        with self.get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT total_gold,total_xp,current_level,current_streak,best_streak FROM hero_wallet WHERE id=1")
            return cur.fetchone() or (0,0,1,0,0)

    def update_wallet(self, delta_gold=0, delta_xp=0, new_streak=None):
        with self.get_connection() as conn, conn.cursor() as cur:
            cur.execute("""UPDATE hero_wallet SET total_gold=total_gold+%s, total_xp=total_xp+%s,
                current_level=FLOOR((total_xp+%s)/1000)::INT+1,
                current_streak=COALESCE(%s,current_streak),
                best_streak=GREATEST(best_streak,COALESCE(%s,best_streak)), updated_at=NOW() WHERE id=1""",
                (delta_gold, delta_xp, delta_xp, new_streak, new_streak))

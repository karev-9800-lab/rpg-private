import os, logging, psycopg2
logger = logging.getLogger(__name__)

def est_tokens(s): return max(1, len(s) // 3)

class Memory:
    def __init__(self, llm):
        self.llm = llm

    def _db(self):
        return psycopg2.connect(host=os.getenv("DB_HOST", "postgres"),
            dbname=os.getenv("DB_NAME", "rpg_stats"), user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS", ""))

    def add(self, topic, role, content, model=None, intent=None):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""INSERT INTO chat_messages(topic,role,content,model,intent,tokens_est)
                       VALUES(%s,%s,%s,%s,%s,%s) RETURNING id""",
                    (topic, role, content, model, intent, est_tokens(content)))
        mid = cur.fetchone()[0]; conn.commit(); cur.close(); conn.close()
        return mid

    def recent(self, topic, limit):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""SELECT role,content FROM chat_messages
                       WHERE topic=%s AND summarized=FALSE
                       ORDER BY id DESC LIMIT %s""", (topic, limit))
        rows = cur.fetchall()[::-1]; cur.close(); conn.close()
        return [{"role": r[0], "content": r[1]} for r in rows]

    def summary(self, topic):
        conn = self._db(); cur = conn.cursor()
        cur.execute("SELECT summary FROM chat_summaries WHERE topic=%s", (topic,))
        r = cur.fetchone(); cur.close(); conn.close()
        return r[0] if r else None

    def set_state(self, topic, state):
        conn = self._db(); cur = conn.cursor()
        cur.execute("""INSERT INTO assistant_sessions(topic,state) VALUES(%s,%s)
                       ON CONFLICT (topic) DO UPDATE SET state=EXCLUDED.state, updated_at=NOW()""",
                    (topic, state))
        conn.commit(); cur.close(); conn.close()

    def compact(self, topic):
        from .chat_prompts import SUMMARY_PROMPT
        limit = int(os.getenv("CHAT_COMPACT_AFTER", "24"))
        conn = self._db(); cur = conn.cursor()
        cur.execute("""SELECT id,role,content FROM chat_messages
                       WHERE topic=%s AND summarized=FALSE ORDER BY id""", (topic,))
        rows = cur.fetchall()
        if len(rows) <= limit:
            cur.close(); conn.close(); return
        chunk = rows[:len(rows) - limit // 2]
        dialog = "\n".join(f"{r[1]}: {r[2]}" for r in chunk)[:6000]
        prev = self.summary(topic) or ""
        text = self.llm.chat(self.llm.worker,
            [{"role": "system", "content": "Ты суммаризатор диалогов."},
             {"role": "user", "content": SUMMARY_PROMPT.format(dialog=(prev + "\n" + dialog))}],
            role="worker", max_tokens=220, temperature=0.3, timeout=180)
        if text:
            upto = chunk[-1][0]
            cur.execute("""INSERT INTO chat_summaries(topic,summary,upto_id) VALUES(%s,%s,%s)
                           ON CONFLICT (topic) DO UPDATE SET summary=EXCLUDED.summary,
                           upto_id=EXCLUDED.upto_id, updated_at=NOW()""", (topic, text, upto))
            cur.execute("UPDATE chat_messages SET summarized=TRUE WHERE id<=%s", (upto,))
            conn.commit()
            logger.info("🗜 История сжата до id=%s", upto)
        cur.close(); conn.close()

    def live_context(self):
        """Компактный блок реальных цифр — источник правды для мозга."""
        out = []
        conn = self._db(); cur = conn.cursor()
        def q(sql, params=None):
            try:
                cur.execute(sql, params or ()); return cur.fetchall()
            except Exception:
                conn.rollback(); return []
        r = q("SELECT total_xp,current_level,current_streak,best_streak FROM hero_wallet WHERE id=1")
        if r: out.append(f"XP {r[0][0]}, уровень {r[0][1]}, стрик {r[0][2]} (рекорд {r[0][3]})")
        r = q("""SELECT title, due_date FROM tasks_history
                 WHERE status='pending' AND due_date IS NOT NULL AND due_date<=CURRENT_DATE
                 ORDER BY due_date LIMIT 5""")
        if r: out.append("Горит: " + "; ".join(f"{t[0]} (до {t[1]})" for t in r))
        r = q("""SELECT title FROM tasks_history WHERE status='completed'
                 ORDER BY completed_at DESC NULLS LAST LIMIT 3""")
        if r: out.append("Последние победы: " + "; ".join(t[0] for t in r))
        r = q("""SELECT stage, COUNT(*) FROM job_funnel
                 WHERE tx_date>=CURRENT_DATE-7 GROUP BY stage""")
        if r: out.append("Воронка 7д: " + ", ".join(f"{s}={c}" for s, c in r))
        r = q("""SELECT COUNT(*) FROM tasks_history
                 WHERE status='completed' AND completed_at::date=CURRENT_DATE""")
        if r: out.append(f"Сегодня выполнено задач: {r[0][0]}")
        try:
            cur.execute("SELECT value FROM finance_settings WHERE key='savings'"); s = cur.fetchone()
            cur.execute("SELECT value FROM system_settings WHERE key='monthly_burn'"); b = cur.fetchone()
            if s and b and float(b[0]) > 0:
                out.append(f"Сбережения {float(s[0]):.0f}, burn {float(b[0]):.0f}/мес, "
                           f"запас {float(s[0])/float(b[0]):.1f} мес")
        except Exception:
            conn.rollback()
        r = q("""SELECT title, due_date FROM tasks_history
                 WHERE status='pending' AND due_date IS NOT NULL
                   AND (title LIKE '⚔️%' OR title LIKE '👑%' OR title LIKE '📌%' OR title LIKE '🎯%')
                 ORDER BY due_date LIMIT 15""")
        if r:
            out.append("ОТКРЫТЫЕ КВЕСТЫ: " + "; ".join(f"{t[0]} (до {t[1]})" for t in r))
        r = q("""SELECT COUNT(*) FROM tasks_history
                 WHERE status='pending' AND title LIKE '🔁%' AND due_date = CURRENT_DATE""")
        if r and r[0][0]:
            out.append(f"Не закрыты дейлики сегодня: {r[0][0]}")
        r = q("""SELECT COUNT(*) FILTER (WHERE status='completed'), COUNT(*)
                 FROM tasks_history
                 WHERE title LIKE '⚔️%' OR title LIKE '👑%' OR title LIKE '📌%'""")
        if r:
            out.append(f"Прогресс кампании: {r[0][0]}/{r[0][1]} ваншотов закрыто")
        cur.close(); conn.close()
        return "\n".join(out) if out else "Данных пока нет."

#!/usr/bin/env python3
"""Обнуляет XP для pending и overdue задач."""
import os, warnings, psycopg2
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv('/home/karev/docker/tasks/.env')

conn = psycopg2.connect(
    host='localhost',
    dbname=os.getenv('DB_NAME', 'rpg_stats'),
    user=os.getenv('DB_USER', 'rpg_user'),
    password=os.getenv('DB_PASS'),
    port=os.getenv('DB_PORT', '5432'),
    connect_timeout=3
)
cur = conn.cursor()

# 1. Обнуляем XP для pending
cur.execute("UPDATE tasks_history SET xp_reward = 0 WHERE status = 'pending' AND xp_reward != 0")
print(f"✅ Pending исправлено: {cur.rowcount} задач")

# 2. Обнуляем XP для overdue
cur.execute("UPDATE tasks_history SET xp_reward = 0 WHERE status = 'overdue' AND xp_reward != 0")
print(f"✅ Overdue исправлено: {cur.rowcount} задач")

conn.commit()

# 3. Итоговая статистика
cur.execute("""
    SELECT status, COUNT(*) as tasks, SUM(xp_reward) as total_xp, AVG(xp_reward) as avg_xp
    FROM tasks_history GROUP BY status ORDER BY total_xp DESC
""")
print("\n📊 Статистика после исправления:")
for status, count, total, avg in cur.fetchall():
    print(f"   {status:10s} | {count:5d} задач | {total:7d} XP | средний: {avg:.1f}")

print(f"\n🎯 Реальный XP героя: ", end='')
cur.execute("SELECT SUM(xp_reward) FROM tasks_history WHERE status IN ('completed','failed')")
print(f"{cur.fetchone()[0]} XP")

cur.close()
conn.close()

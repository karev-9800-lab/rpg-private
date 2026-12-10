#!/usr/bin/env python3
"""Исправляет статусы ретро-задач: если completed_at установлен — убираем failed."""
import os
import warnings
import psycopg2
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

# 1. Находим ретро-задачи с completed_at, но статусом 'failed'
cur.execute("""
    SELECT id, title, status, completed_at, failed_at, xp_reward
    FROM tasks_history
    WHERE description LIKE '%[retro-2026]%'
      AND completed_at IS NOT NULL
      AND status IN ('failed', 'overdue')
""")
rows = cur.fetchall()
print(f"🔍 Найдено ретро-задач с конфликтом: {len(rows)}")

fixed = 0
for row in rows:
    task_id, title, status, completed_at, failed_at, xp = row
    
    # Если completed_at есть — статус должен быть 'completed'
    # И xp_reward должен быть положительным (убираем штраф)
    if xp < 0:
        # Восстанавливаем положительный XP (берём абсолютное значение / 0.6 ≈ оригинал)
        # PENALTY_MULTIPLIER = 0.4, значит xp = -int(original * 0.4)
        # original ≈ abs(xp) / 0.4
        original_xp = max(10, int(abs(xp) / 0.4))
        cur.execute("""
            UPDATE tasks_history 
            SET status = 'completed', 
                failed_at = NULL,
                xp_reward = %s
            WHERE id = %s
        """, (original_xp, task_id))
    else:
        cur.execute("""
            UPDATE tasks_history 
            SET status = 'completed', 
                failed_at = NULL
            WHERE id = %s
        """, (task_id,))
    
    fixed += 1
    if fixed % 50 == 0:
        print(f"   ✅ Исправлено {fixed}...")
        conn.commit()

conn.commit()
print(f"\n🎉 Исправлено задач: {fixed}")

# 2. Статистика после исправления
cur.execute("""
    SELECT status, COUNT(*) 
    FROM tasks_history 
    WHERE description LIKE '%[retro-2026]%'
    GROUP BY status
    ORDER BY count DESC
""")
print("\n📊 Статусы ретро-задач после исправления:")
for status, count in cur.fetchall():
    print(f"   {status}: {count}")

cur.close()
conn.close()

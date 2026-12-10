#!/usr/bin/env python3
"""Удаляет дубликаты из task_qualities, оставляя одну запись на task_uuid+quality."""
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

# 1. Считаем до очистки
cur.execute("SELECT COUNT(*) FROM task_qualities")
before = cur.fetchone()[0]
print(f"📊 Записей до очистки: {before:,}")

# 2. Удаляем дубликаты (оставляем MIN(id) для каждой пары task_uuid+quality)
cur.execute("""
    DELETE FROM task_qualities
    WHERE id NOT IN (
        SELECT MIN(id)
        FROM task_qualities
        GROUP BY task_uuid, quality
    )
""")
deleted = cur.rowcount
conn.commit()
print(f"🗑️ Удалено дубликатов: {deleted:,}")

# 3. Считаем после очистки
cur.execute("SELECT COUNT(*) FROM task_qualities")
after = cur.fetchone()[0]
print(f"📊 Записей после очистки: {after:,}")

# 4. Добавляем UNIQUE constraint (защита от будущих дубликатов)
try:
    cur.execute("""
        ALTER TABLE task_qualities 
        ADD CONSTRAINT uq_task_quality UNIQUE (task_uuid, quality)
    """)
    conn.commit()
    print("✅ Добавлен UNIQUE constraint (task_uuid, quality)")
except psycopg2.errors.DuplicateTable:
    print("⚠️ Constraint уже существует")
    conn.rollback()
except Exception as e:
    print(f"❌ Ошибка добавления constraint: {e}")
    conn.rollback()

# 5. Реальные очки качеств
cur.execute("""
    SELECT quality, COUNT(*) as tasks, SUM(points) as total_points
    FROM task_qualities
    GROUP BY quality
    ORDER BY total_points DESC
""")
print(f"\n📊 Реальные очки качеств:")
for quality, tasks, points in cur.fetchall():
    print(f"   {quality:12s} | {tasks:5d} задач | {points:7d} очков")

cur.close()
conn.close()

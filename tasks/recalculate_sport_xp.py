#!/usr/bin/env python3
"""Пересчитывает XP для спортивных задач с новой логикой."""
import os, warnings, psycopg2
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv('/home/karev/docker/tasks/.env')

# Новый маппинг XP
NEW_XP = {
    '💪 Базовые: 30 отжиманий + 30 приседаний, запись 3 дел дня': 15,
    '🏃 Основная тренировка: Пробежка 5-7 км': 25,
    '🏃 Основная тренировка: Пробежка 10 км': 30,
    '🏋️ Основная тренировка: Силовая + растяжка': 35,
    '🏋️ Основная тренировка: Калистеника': 35,
    '🧘 Лёгкая растяжка + йога': 15,
}

conn = psycopg2.connect(
    host='localhost',
    dbname=os.getenv('DB_NAME', 'rpg_stats'),
    user=os.getenv('DB_USER', 'rpg_user'),
    password=os.getenv('DB_PASS'),
    port=os.getenv('DB_PORT', '5432'),
    connect_timeout=3
)
cur = conn.cursor()

# Обновляем completed задачи
for title, base_xp in NEW_XP.items():
    cur.execute("""
        UPDATE tasks_history 
        SET xp_reward = %s 
        WHERE title = %s AND status = 'completed' AND LOWER(calendar_name) = 'дисциплина'
    """, (base_xp, title))
    print(f"✅ Completed: '{title}' → {base_xp} XP ({cur.rowcount} записей)")

# Обновляем failed задачи (штраф -40%)
for title, base_xp in NEW_XP.items():
    penalty = -int(base_xp * 0.4)
    cur.execute("""
        UPDATE tasks_history 
        SET xp_reward = %s 
        WHERE title = %s AND status = 'failed' AND LOWER(calendar_name) = 'дисциплина'
    """, (penalty, title))
    print(f"❌ Failed: '{title}' → {penalty} XP ({cur.rowcount} записей)")

# Обновляем overdue задачи (штраф -20%)
for title, base_xp in NEW_XP.items():
    penalty = -int(base_xp * 0.2)
    cur.execute("""
        UPDATE tasks_history 
        SET xp_reward = %s 
        WHERE title = %s AND status = 'overdue' AND LOWER(calendar_name) = 'дисциплина'
    """, (penalty, title))
    print(f"⏰ Overdue: '{title}' → {penalty} XP ({cur.rowcount} записей)")

conn.commit()
print("\n🎉 Пересчёт завершён")

cur.close()
conn.close()

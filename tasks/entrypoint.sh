#!/bin/bash
set -e

echo "⏳ Жду PostgreSQL..."
until python3 -c "
import psycopg2, os
conn = psycopg2.connect(
    host=os.getenv('DB_HOST','postgres'),
    dbname=os.getenv('DB_NAME','rpg_stats'),
    user=os.getenv('DB_USER','rpg_user'),
    password=os.getenv('DB_PASS','rpg_password'),
    port=os.getenv('DB_PORT','5432'))
conn.close()
" 2>/dev/null; do
    echo "   ... PostgreSQL ещё не готов, жду 3 сек"
    sleep 3
done
echo "✅ PostgreSQL доступен"

# Инициализация схемы БД
echo "🔧 Инициализация схемы БД..."
python3 -c "
from rpg_system.db_manager import DBManager
import os
db = DBManager(
    host=os.getenv('DB_HOST','postgres'),
    dbname=os.getenv('DB_NAME','rpg_stats'),
    user=os.getenv('DB_USER','rpg_user'),
    password=os.getenv('DB_PASS','rpg_password'),
    port=int(os.getenv('DB_PORT','5432')))
db.initialize_schema()
print('✅ Схема БД готова')
"

# Настройка cron-расписания
cat > /etc/cron.d/rpg-cron << 'CRON'
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
TZ=Asia/Ho_Chi_Minh

# Синхронизация задач: каждые 30 минут
*/30 * * * * cd /app && python3 sync_tasks.py >> /var/log/rpg/sync.log 2>&1

# Генерация задач на неделю: понедельник 6:00
0 6 * * 1 cd /app && python3 generate_weekly_tasks.py >> /var/log/rpg/generate.log 2>&1

# Утренний ИИ-брифинг: каждый день 7:00
0 7 * * * cd /app && python3 analyze_morning.py >> /var/log/rpg/morning.log 2>&1

# Вечерний ИИ-анализ: каждый день 22:00
0 21 * * * cd /app && python3 analyze_evening.py >> /var/log/rpg/evening.log 2>&1

# 🆕 Декомпозиция целей: воскресенье 02:00
0 2 * * 0 cd /app && python3 analyze_goals.py >> /var/log/rpg/goals.log 2>&1
CRON

chmod 0644 /etc/cron.d/rpg-cron
crontab /etc/cron.d/rpg-cron
rm -f /etc/cron.d/rpg-cron

echo "🕐 Cron-расписание настроено:"
echo "   */30 * * * *  sync_tasks.py"
echo "   0 6 * * 1     generate_weekly_tasks.py"
echo "   0 7 * * *     analyze_morning.py"
echo "   0 22 * * *    analyze_evening.py"
echo "   0 2 * * 0     analyze_goals.py  (воскресенье 02:00)"

# Запуск cron в foreground
echo "🚀 Запускаю cron..."
exec cron -f

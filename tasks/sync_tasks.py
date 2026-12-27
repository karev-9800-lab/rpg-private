#!/usr/bin/env python3
"""Синхронизация задач из Nextcloud CalDAV в PostgreSQL."""
import os
import logging
from datetime import datetime, date
from dotenv import load_dotenv
import caldav
import psycopg2
from psycopg2.extras import execute_values

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# ===== КОНФИГУРАЦИЯ =====
NEXTCLOUD_URL = os.getenv('NEXTCLOUD_URL')
NEXTCLOUD_USER = os.getenv('NEXTCLOUD_USER')
NEXTCLOUD_PASS = os.getenv('NEXTCLOUD_PASS')
DB_HOST = os.getenv('DB_HOST', 'postgres')
DB_NAME = os.getenv('DB_NAME', 'rpg_stats')
DB_USER = os.getenv('DB_USER', 'rpg_user')
DB_PASS = os.getenv('DB_PASS', '')
DB_PORT = os.getenv('DB_PORT', '5432')

CALENDARS = {
    "задачи": "general",
    "ежедневные задачи": "daily",
    "ежемесячное": "monthly",
    "Финансы": "finance",
    "Дисциплина": "discipline",
    "Награды": "rewards",
}

PRIORITY_XP = {1: 50, 5: 20, 9: 10}
DISCIPLINE_XP = {
    # Рутина (5-10 мин)
    'подъем': 5, 'подготовка ко сну': 5, 'дневник благодарностей': 5,
    'дуolingo': 10,
    
    # Лёгкая активность (10-15 мин)
    'отжиманий': 15, 'приседаний': 15, 'базовые': 15,
    'растяжка': 15, 'йога': 15, 'лёгкая растяжка': 15,
    'холодный душ': 15, 'медитация': 15,
    'чтение': 20, 'книга': 15, 'самовнушение': 15, 'курсы': 15,
    'прогулка': 15, 'вечерняя прогулка': 15,
    
    # Средняя активность (30-40 мин)
    'пробежка 5': 25, 'пробежка 10': 30,
    
    # Тяжёлая активность (60+ мин)
    'основная тренировка': 35, 'силовая': 35, 'калистеника': 35,
    'торс и руки': 30, 'ноги и пресс': 30,
    'холодная ванна': 25,
    
    # Творчество (60+ мин)
    'смонтировать': 30, 'выложить ролик': 25,
}
PENALTY_MULTIPLIER = 0.4


def is_failed(description, has_completed=False):
    """Bilingual failed-marker detection.
    A task is failed if its description contains a fail marker and it is not completed."""
    if has_completed:
        return False
    desc = (description or '').lower()
    markers = ['не выполнено', 'не сделано', 'пропущено',
               'not complete', 'not completed', 'not done',
               'incomplete', 'failed', 'skipped']
    return any(m in desc for m in markers)

def calculate_xp(title, priority, category):
    """Расчёт XP за задачу."""
    xp = PRIORITY_XP.get(priority, 20)
    
    if category == 'discipline':
        title_lower = title.lower()
        for keyword, bonus in DISCIPLINE_XP.items():
            if keyword in title_lower:
                xp = max(xp, bonus)
    
    return xp


def parse_task(todo, calendar_name, category):
    """Парсит одну задачу из CalDAV."""
    import vobject
    
    try:
        cal = vobject.readOne(todo.data)
        if not hasattr(cal, 'vtodo'):
            return None
        
        vtodo = cal.vtodo
        uid = str(vtodo.uid.value) if hasattr(vtodo, 'uid') else ""
        title = str(vtodo.summary.value) if hasattr(vtodo, 'summary') else ""
        description = ""
        if hasattr(vtodo, 'description') and vtodo.description.value:
            description = str(vtodo.description.value)
        
        # Статус
        status = 'pending'
        completed_at = None
        failed_at = None
        
        if is_failed(description, has_completed=False):
            status = 'failed'
            failed_at = due_date if due_date else datetime.now()
        elif hasattr(vtodo, 'status') and str(vtodo.status.value) == 'COMPLETED':
            status = 'completed'
            if hasattr(vtodo, 'completed') and vtodo.completed.value:
                from dateutil import parser
                completed_at = parser.parse(str(vtodo.completed.value))
            else:
                completed_at = datetime.now()
        
        # Приоритет
        priority = 5
        if hasattr(vtodo, 'priority') and vtodo.priority.value:
            try:
                priority = int(vtodo.priority.value)
            except:
                pass
        
        # Дедлайн
        due_date = None
        if hasattr(vtodo, 'due') and vtodo.due.value:
            try:
                from dateutil import parser
                due_date = parser.parse(str(vtodo.due.value)).date()
            except:
                pass
        
        # Расчёт XP
        xp = calculate_xp(title, priority, category)
        
        # Применяем штрафы/бонусы по статусу
        if status == 'failed':
            xp = -int(xp * PENALTY_MULTIPLIER)
        elif status == 'overdue':
            xp = -int(xp * PENALTY_MULTIPLIER * 0.5)  # мягкий штраф
        elif status == 'pending':
            xp = 0
        # status == 'completed' → xp остаётся положительным
        
        return {
            'uid': uid,
            'title': title,
            'description': description,
            'due_date': due_date,
            'category': category,
            'calendar_name': calendar_name,
            'status': status,
            'completed_at': completed_at,
            'failed_at': failed_at,
            'xp_reward': xp,
            'priority': priority,
        }
    except Exception as e:
        logger.debug(f"Ошибка парсинга задачи: {e}")
        return None



def get_all_tasks_from_calendar(calendar, calendar_name, category):
    """Извлекает все задачи из календаря."""
    tasks = []
    try:
        todos = calendar.todos(include_completed=True)
        logger.info(f"   📋 Задач в календаре '{calendar_name}': {len(todos)}")
        
        for todo in todos:
            task = parse_task(todo, calendar_name, category)
            if task:
                tasks.append(task)
    except Exception as e:
        logger.error(f"Ошибка чтения календаря '{calendar_name}': {e}")
    
    return tasks


def sync_all_tasks():
    """Главная функция синхронизации."""
    logger.info("=" * 60)
    logger.info("🎮 RPG СИНХРОНИЗАЦИЯ ЗАДАЧ")
    logger.info("=" * 60)
    logger.info(f"📅 Время запуска: {datetime.now()}")
    
    # Проверка переменных
    if not NEXTCLOUD_URL:
        logger.error("❌ NEXTCLOUD_URL не задан!")
        return []
    
    logger.info("🔌 Подключаюсь к Nextcloud...")
    client = caldav.DAVClient(
        url=NEXTCLOUD_URL,
        username=NEXTCLOUD_USER,
        password=NEXTCLOUD_PASS,
        ssl_verify_cert=False
    )
    
    principal = client.principal()
    all_calendars = principal.calendars()
    logger.info(f"📋 Найдено календарей: {len(all_calendars)}")
    
    all_tasks = []
    for cal in all_calendars:
        cal_name = cal.get_display_name()
        if cal_name in CALENDARS:
            category = CALENDARS[cal_name]
            logger.info(f"📁 Обработка календаря: '{cal_name}' -> {category}")
            tasks = get_all_tasks_from_calendar(cal, cal_name, category)
            logger.info(f"   ✅ Извлечено задач: {len(tasks)}")
            all_tasks.extend(tasks)
        else:
            logger.debug(f"⏭️ Пропускаем календарь: '{cal_name}'")
    
    logger.info(f"\n✨ Итого задач: {len(all_tasks)}")
    return all_tasks


def save_to_postgres(tasks):
    """Сохраняет задачи в PostgreSQL."""
    if not tasks:
        logger.info("📭 Нет задач для сохранения")
        return
    
    logger.info(f"💾 Сохранение {len(tasks)} задач в БД...")
    
    # Универсальное подключение: контейнер -> localhost
    conn = None
    for host in ['postgres', 'localhost', '127.0.0.1']:
        try:
            conn = psycopg2.connect(
                host=host, dbname=DB_NAME, user=DB_USER,
                password=DB_PASS, port=DB_PORT, connect_timeout=2)
            logger.info(f"   🔌 Подключено к БД через '{host}'")
            break
        except Exception:
            continue
    if not conn:
        logger.error("❌ Не удалось подключиться к PostgreSQL ни через контейнер, ни через localhost")
        return
    cur = conn.cursor()
    
    values = [
        (t['uid'], t['title'], t['description'], t['due_date'],
         t['category'], t['calendar_name'], t['status'],
         t['completed_at'], t['failed_at'], t['xp_reward'],
         t['priority'])
        for t in tasks
    ]
    
    query = """
        INSERT INTO tasks_history
            (task_uuid, title, description, due_date, category, calendar_name,
             status, completed_at, failed_at, xp_reward, priority)
        VALUES %s
        ON CONFLICT (task_uuid) DO UPDATE SET
            title = EXCLUDED.title,
            description = EXCLUDED.description,
            due_date = EXCLUDED.due_date,
            category = EXCLUDED.category,
            calendar_name = EXCLUDED.calendar_name,
            status = EXCLUDED.status,
            completed_at = EXCLUDED.completed_at,
            failed_at = EXCLUDED.failed_at,
            xp_reward = EXCLUDED.xp_reward,
            priority = EXCLUDED.priority
    """
    
    execute_values(cur, query, values)
    conn.commit()
    cur.close()
    conn.close()
    
    logger.info(f"✅ Сохранено {len(values)} задач")


def main():
    tasks = sync_all_tasks()
    save_to_postgres(tasks)
    logger.info("🎉 Синхронизация завершена")


if __name__ == "__main__":
    main()

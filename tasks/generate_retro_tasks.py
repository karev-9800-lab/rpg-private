#!/usr/bin/env python3
# Отключаем HTTP/3 в niquests — QUIC не проходит через WireGuard
import niquests
niquests.Session.http_version = "HTTP/1.1"
"""Ретро-генерация задач за период отсутствия (1 сентября — 24 ноября 2026)."""
import os, uuid, logging
from datetime import datetime, timedelta
import caldav, vobject
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

RETRO_MARKER = "[retro-2026]"
TARGET_CALENDAR = "Дисциплина"

# Период: 1 сентября — 24 ноября 2026
START_DATE = datetime(2026, 9, 1, 0, 0, 0)
END_DATE = datetime(2026, 11, 24, 23, 59, 59)

# ===== ТРЕНИРОВКИ =====
TRAINING_DETAILS = {
    0: {'name': 'Силовая (Зал/турники)'},  # ПН
    1: {'name': 'Пробежка 5-7 км'},         # ВТ
    2: {'name': 'Силовая (Зал/турники)'},  # СР
    3: {'name': 'Пробежка 5-7 км'},         # ЧТ
    4: {'name': 'Лёгкая растяжка + йога'}, # ПТ
    5: {'name': 'Силовая + растяжка'},     # СБ
    6: {'name': 'Силовая + растяжка'},     # ВС
}

# ===== ШАБЛОН ДНЯ (единый для всех дней) =====
DAILY_TEMPLATE = [
    ("07:00", "🌅 Подъём, стакан воды"),
    ("07:10", "💪 Базовые: 30 отжиманий + 30 приседаний"),
    ("07:20", "🏋️ {TRAINING_NAME}"),
    ("08:00", "❄ Холодный душ"),
    ("08:10", "🧘 Медитация 10 мин (ПН/СР/ПТ) или 📖 Чтение (ВТ/ЧТ/СБ/ВС)"),
    ("08:25", "📖 Чтение 15 мин"),
    ("21:00", "📓 Дневник благодарностей"),
    ("21:30", "🛁 Подготовка ко сну"),
]


def get_calendar(client, name):
    for cal in client.principal().calendars():
        if cal.get_display_name().lower() == name.lower():
            return cal
    return None


def existing_keys(calendar):
    """Собирает (title, due) существующих задач для защиты от дублей."""
    keys = set()
    try:
        for todo in calendar.todos(include_completed=True):
            c = vobject.readOne(todo.data)
            if hasattr(c, 'vtodo'):
                v = c.vtodo
                t = str(v.summary.value) if hasattr(v, 'summary') else ""
                d = str(v.due.value) if hasattr(v, 'due') else ""
                keys.add((t, d))
    except Exception:
        pass
    return keys


def create_task(calendar, title, due, xp, description=""):
    cal = vobject.iCalendar()
    cal.add('prodid').value = '-//RPG Retro//RU'
    cal.add('version').value = '2.0'
    todo = cal.add('vtodo')
    todo.add('uid').value = str(uuid.uuid4())
    todo.add('summary').value = str(title)
    todo.add('description').value = str(description or f"{RETRO_MARKER} XP: {xp}")
    todo.add('status').value = 'NEEDS-ACTION'  # pending (не выполнено)
    todo.add('due').value = due
    todo.add('priority').value = str(5)
    calendar.save_event(cal.serialize())


def main():
    logger.info(f"📅 РЕТРО-ГЕНЕРАЦИЯ: {START_DATE.strftime('%d.%m')} — {END_DATE.strftime('%d.%m')}")
    logger.info(f"   → календарь '{TARGET_CALENDAR}' (Филиппины, UTC+8)")
    
    client = caldav.DAVClient(
        url=os.getenv('NEXTCLOUD_URL'),
        username=os.getenv('NEXTCLOUD_USER'),
        password=os.getenv('NEXTCLOUD_PASS'),
        ssl_verify_cert=False)

    calendar = get_calendar(client, TARGET_CALENDAR)
    if not calendar:
        logger.error(f"❌ Календарь '{TARGET_CALENDAR}' не найден")
        return

    keys = existing_keys(calendar)
    created = 0
    
    current_date = START_DATE
    while current_date <= END_DATE:
        wd = current_date.weekday()
        training_name = TRAINING_DETAILS[wd]['name']
        
        for time_str, name in DAILY_TEMPLATE:
            title = name.replace("{TRAINING_NAME}", training_name)
            hh, mm = map(int, time_str.split(":"))
            due = current_date.replace(hour=hh, minute=mm)
            
            key = (title, str(due))
            if key in keys:
                continue  # уже есть
            
            is_training = "🏋️" in title
            is_base = "Базовые" in title
            xp = 20 if is_training else (15 if is_base else 10)
            desc = f"{RETRO_MARKER} XP: {xp}\nРетро-задача за {current_date.strftime('%d.%m.%Y')}"
            
            create_task(calendar, title, due, xp, desc)
            created += 1
            
            if created % 50 == 0:
                logger.info(f"   ✅ Создано {created} задач...")
        
        current_date += timedelta(days=1)
    
    logger.info(f"🎉 ИТОГО создано ретро-задач: {created}")
    logger.info(f"   Период: {(END_DATE - START_DATE).days + 1} дней")
    logger.info(f"   Среднее задач в день: {created / ((END_DATE - START_DATE).days + 1):.1f}")


if __name__ == "__main__":
    main()

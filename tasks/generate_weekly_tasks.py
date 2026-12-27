#!/usr/bin/env python3
"""Недельная дисциплина Себу (UTC+8). Упрощённая: школа английского + цели."""
import os, uuid, logging
from datetime import datetime, timedelta
import caldav, vobject
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

WEEKLY_MARKER = "[weekly-cebu]"
TARGET_CALENDAR = "Дисциплина"

# ===== ТРЕНИРОВКИ =====
TRAINING_DETAILS = {
    0: {  # ПН — силовая
        'name': 'Силовая (Зал/турники)',
        'warmup': ['Вращение плечами - 10 раз', 'Махи ногами - по 10', 'Наклоны корпуса - 8 раз'],
        'main': [
            'Подтягивания - 3x8',
            'Брусья (отжимания) - 3x10',
            'Отжимания - 3x15',
            'Приседания - 3x20',
        ],
        'cooldown': ['Растяжка груди и спины - 1 мин', 'Растяжка ног - 1 мин'],
    },
    1: {  # ВТ — пробежка
        'name': 'Пробежка 5-7 км',
        'warmup': ['Бег на месте - 2 мин', 'Высокие колени - 30 сек', 'Захлест голени - 30 сек'],
        'main': ['Бег в темпе - 5-7 км'],
        'cooldown': ['Растяжка подколенных - 30 сек', 'Растяжка квадрицепсов - 30 сек', 'Растяжка икр - 30 сек'],
    },
    2: {  # СР — силовая
        'name': 'Силовая (Зал/турники)',
        'warmup': ['Вращение плечами - 10 раз', 'Махи ногами - по 10', 'Наклоны корпуса - 8 раз'],
        'main': [
            'Подтягивания узким хватом - 3x8',
            'Отжимания с хлопком - 3x10',
            'Планка - 3x45 сек',
            'Приседания с выпрыгиванием - 3x15',
        ],
        'cooldown': ['Растяжка груди и спины - 1 мин', 'Растяжка ног - 1 мин'],
    },
    3: {  # ЧТ — пробежка
        'name': 'Пробежка 5-7 км',
        'warmup': ['Бег на месте - 2 мин', 'Высокие колени - 30 сек', 'Захлест голени - 30 сек'],
        'main': ['Бег в темпе - 5-7 км', 'Интервалы: 3 x 400 м'],
        'cooldown': ['Растяжка подколенных - 30 сек', 'Растяжка квадрицепсов - 30 сек', 'Растяжка икр - 30 сек'],
    },
    4: {  # ПТ — лёгкий
        'name': 'Лёгкая растяжка + йога',
        'warmup': ['Суставная гимнастика - 3 мин'],
        'main': [
            'Поза голубя - 2 мин',
            'Собака мордой вниз - 2 мин',
            'Наклоны сидя - 3x30 сек',
            'Мост - 3x5',
        ],
        'cooldown': ['Дыхательная практика - 2 мин'],
    },
    5: {  # СБ — опционально
        'name': 'Силовая + растяжка (опционально)',
        'warmup': ['Общая разминка - 5 мин'],
        'main': [
            'Подтягивания - 3x8',
            'Отжимания - 3x15',
            'Выпады - 3x10',
        ],
        'cooldown': ['Глубокая растяжка - 5 мин'],
    },
    6: {  # ВС — опционально
        'name': 'Силовая + растяжка (опционально)',
        'warmup': ['Общая разминка - 5 мин'],
        'main': [
            'Мост - 3x5',
            'Отжимания с хлопком - 3x12',
            'Приседания - 3x20',
        ],
        'cooldown': ['Глубокая растяжка - 5 мин', 'Дыхательная практика - 2 мин'],
    }
}

# ===== ШАБЛОНЫ ДНЕЙ =====
{
  "STRENGTH_DAY": [
    {"time": "06:00", "activity": "🌅 Подъём, стакан воды"},
    {"time": "06:10", "activity": "💪 Базовые: 30 отжиманий + 30 приседаний"},
    {"time": "06:20", "activity": "🏋️  {TRAINING_NAME}"},
    {"time": "07:10", "activity": "❄ Холодный душ"},
    {"time": "07:20", "activity": "🧘 Медитация 10 мин"},
    {"time": "07:35", "activity": "📖 Чтение 15 мин"},
    {"time": "22:00", "activity": "📓 Дневник благодарностей"},
    {"time": "22:30", "activity": "🛁 Подготовка ко сну"}
  ],
  "RUN_DAY": [
    {"time": "06:00", "activity": "🌅 Подъём, стакан воды"},
    {"time": "06:10", "activity": "💪 Базовые: 30 отжиманий + 30 приседаний"},
    {"time": "06:20", "activity": "🏃  {TRAINING_NAME}"},
    {"time": "07:10", "activity": "❄ Холодный душ"},
    {"time": "07:20", "activity": "🧘 Медитация 10 мин"},
    {"time": "07:20", "activity": "📖 Чтение 15 мин"},
    {"time": "22:00", "activity": "📓 Дневник благодарностей"},
    {"time": "22:30", "activity": "🛁 Подготовка ко сну"}
  ],
  "LIGHT_DAY": [
    {"time": "06:00", "activity": "🌅 Подъём, стакан воды"},
    {"time": "06:10", "activity": "💪 Базовые: 30 отжиманий + 30 приседаний"},
    {"time": "06:20", "activity": "🧘 {TRAINING_NAME}"},
    {"time": "07:00", "activity": "❄ Холодный душ"},
    {"time": "07:10", "activity": "🧘 Медитация 10 мин"},
    {"time": "06:25", "activity": "📖 Чтение 15 мин"},
    {"time": "21:00", "activity": "📓 Дневник благодарностей"},
    {"time": "21:30", "activity": "🛁 Подготовка ко сну"}
  ],
  "WEEKEND_DAY": [
    {"time": "08:00", "activity": "🌅 Подъём (поспать подольше)"},
    {"time": "07:20", "activity": "🧘 Медитация 10 мин"},
    {"time": "08:10", "activity": "💪 Базовые: 30 отжиманий + 30 приседаний"},
    {"time": "08:20", "activity": "🌊 Море / длинная прогулка"},
    {"time": "22:00", "activity": "📓 Дневник благодарностей"},
    {"time": "22:30", "activity": "🛁 Подготовка ко сну"}
  ]
}

DAY_TEMPLATES = {
    0: STRENGTH_DAY,  # ПН
    1: RUN_DAY,       # ВТ
    2: STRENGTH_DAY,  # СР
    3: RUN_DAY,       # ЧТ
    4: LIGHT_DAY,     # ПТ
    5: WEEKEND_DAY,   # СБ
    6: WEEKEND_DAY,   # ВС
}


def training_description(day_idx):
    t = TRAINING_DETAILS[day_idx]
    lines = [WEEKLY_MARKER, "", "🔹 РАЗМИНКА:"]
    lines += [f"  • {x}" for x in t['warmup']]
    lines += ["", "🔹 ОСНОВНАЯ ЧАСТЬ:"]
    lines += [f"  • {x}" for x in t['main']]
    lines += ["", "🔹 ЗАМИНКА:"]
    lines += [f"  • {x}" for x in t['cooldown']]
    return "\n".join(lines)


def get_calendar(client, name):
    for cal in client.principal().calendars():
        if cal.get_display_name().lower() == name.lower():
            return cal
    return None


def existing_keys(calendar):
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
    cal.add('prodid').value = '-//RPG Weekly Cebu//RU'
    cal.add('version').value = '2.0'
    todo = cal.add('vtodo')
    todo.add('uid').value = str(uuid.uuid4())
    todo.add('summary').value = str(title)
    todo.add('description').value = str(description or f"{WEEKLY_MARKER} XP: {xp}")
    todo.add('status').value = 'NEEDS-ACTION'
    todo.add('due').value = due
    todo.add('priority').value = str(5)
    calendar.save_event(cal.serialize())


def main():
    logger.info(f"🌴 ГЕНЕРАЦИЯ НЕДЕЛИ СЕБУ (UTC+8) → '{TARGET_CALENDAR}'")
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
    now = datetime.now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    created = 0

    for i in range(7):
        day = start + timedelta(days=i)
        wd = day.weekday()
        training_name = TRAINING_DETAILS[wd]['name']
        training_desc = training_description(wd)

        for time_str, name in DAY_TEMPLATES[wd]:
            title = name.replace("{TRAINING_NAME}", training_name)
            hh, mm = map(int, time_str.split(":"))
            due = day.replace(hour=hh, minute=mm)
            if due < now:
                continue

            key = (title, str(due))
            if key in keys:
                continue

            is_training = any(k in title for k in ["🏋️", "🏃", "🧘 Лёгкая"])
            is_base = "Базовые" in title
            xp = 20 if is_training else (15 if is_base else 10)
            desc = training_desc if is_training else f"{WEEKLY_MARKER} XP: {xp}"

            create_task(calendar, title, due, xp, desc)
            created += 1
            logger.info(f"   ✅ {day.strftime('%a %d.%m')} {time_str} {title[:50]}")

    logger.info(f"🎉 Создано задач: {created}")


if __name__ == "__main__":
    main()

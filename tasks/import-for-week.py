#!/usr/bin/env python3
# generate_weekly_tasks.py - Генерация задач на неделю с сегодняшнего дня

import caldav
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import time

load_dotenv()

# ===== НАСТРОЙКИ =====
NEXTCLOUD_URL = os.getenv('NEXTCLOUD_URL')
NEXTCLOUD_USER = os.getenv('NEXTCLOUD_USER')
NEXTCLOUD_PASS = os.getenv('NEXTCLOUD_PASS')
CALENDAR_NAME = "Дисциплина"
# =====================

# ===== КАЧЕСТВА =====
QUALITIES = {
    'strength': {'name': '💪 Сила', 'emoji': '💪'},
    'endurance': {'name': '🏃 Выносливость', 'emoji': '🏃'},
    'flexibility': {'name': '🧘 Гибкость', 'emoji': '🧘'},
    'speed': {'name': '⚡ Быстрота', 'emoji': '⚡'},
    'agility': {'name': '🌀 Ловкость', 'emoji': '🌀'},
}

# Детальные планы тренировок по дням
TRAINING_DETAILS = {
    0: {  # Понедельник - Калистеника
        'name': 'Калистеника (Сила + Ловкость)',
        'focus': ['strength', 'agility'],
        'warmup': [
            'Вращение шеи (4 стороны x 10 сек)',
            'Вращение плечами (вперед/назад x 10)',
            'Круговые движения тазом (по 10 раз)',
            'Махи ногами (вперед/вбок по 10)',
            'Наклоны корпуса (8 раз)',
        ],
        'main': [
            'Отжимания с хлопком - 3x12',
            'Подтягивания широким хватом - 3x8',
            'Брусья (отжимания) - 3x10',
            'Прыжки "звездочка" - 3x12',
            'Латеральные прыжки - 3x10',
        ],
        'cooldown': [
            'Растяжка грудных мышц - 30 сек',
            'Растяжка спины - 30 сек',
        ]
    },
    1: {  # Вторник - Пробежка 5-7 км
        'name': 'Пробежка 5-7 км (Выносливость + Гибкость)',
        'focus': ['endurance', 'flexibility'],
        'warmup': [
            'Бег на месте - 2 мин',
            'Высокие колени - 30 сек',
            'Захлест голени - 30 сек',
            'Выпады с поворотом корпуса - 10 раз',
        ],
        'main': [
            'Бег в темпе - 5-7 км',
            'Интервалы: 4 x 400 м с отдыхом 2 мин',
        ],
        'cooldown': [
            'Растяжка подколенных сухожилий - 30 сек',
            'Растяжка квадрицепсов - 30 сек',
            'Растяжка икр - 30 сек',
        ]
    },
    2: {  # Среда - Торс и Руки
        'name': 'Торс и Руки (Сила + Быстрота)',
        'focus': ['strength', 'speed'],
        'warmup': [
            'Вращение плечами - 10 раз',
            'Круговые движения руками - 10 раз',
            'Отжимания от стены - 10 раз',
        ],
        'main': [
            'Отжимания с хлопком - 3x12',
            'Подтягивания узким хватом - 3x8',
            'Спринт 30 м на месте - 5x8 сек',
            'Бёрпи с прыжком вверх - 3x12',
            'Планка с переходом - 3x10',
        ],
        'cooldown': [
            'Растяжка трицепса - 30 сек',
            'Растяжка бицепса - 30 сек',
        ]
    },
    3: {  # Четверг - Пробежка 10 км
        'name': 'Пробежка 10 км (Выносливость + Быстрота)',
        'focus': ['endurance', 'speed'],
        'warmup': [
            'Бег на месте - 3 мин',
            'Скиппинг - 30 сек',
            'Захлест голени - 30 сек',
        ],
        'main': [
            'Бег в темпе - 10 км',
            'Фартлек: 6 x 200 м ускорений',
        ],
        'cooldown': [
            'Растяжка всех групп мышц - 5 мин',
        ]
    },
    4: {  # Пятница - Ноги и Пресс
        'name': 'Ноги и Пресс (Сила + Гибкость)',
        'focus': ['strength', 'flexibility'],
        'warmup': [
            'Махи ногами - по 10 раз',
            'Круговые движения стопами - по 10 раз',
            'Выпады без веса - 10 раз',
        ],
        'main': [
            'Выпады с прыжком - 3x12',
            'Болгарские приседания - 3x10',
            'Мост - 3x5',
            'Скручивания на пресс - 3x20',
            'Подъем ног в висе - 3x10',
        ],
        'cooldown': [
            'Растяжка квадрицепсов - 30 сек',
            'Растяжка подколенных - 30 сек',
            'Растяжка приводящих - 30 сек',
        ]
    },
    5: {  # Суббота - Силовая + растяжка
        'name': 'Силовая + растяжка (Сила + Гибкость)',
        'focus': ['strength', 'flexibility'],
        'warmup': [
            'Общая разминка - 5 мин',
            'Суставная гимнастика',
        ],
        'main': [
            'Подтягивания + брусья - 3x8',
            'Отжимания широким хватом - 3x15',
            'Собака мордой вниз → вверх - 3x8',
            'Выпады с поворотом корпуса - 3x10',
            'Мост через плечи - 3x5',
        ],
        'cooldown': [
            'Глубокая растяжка всех групп - 5 мин',
        ]
    },
    6: {  # Воскресенье - Силовая + растяжка
        'name': 'Силовая + растяжка (Гибкость + Сила)',
        'focus': ['flexibility', 'strength'],
        'warmup': [
            'Общая разминка - 5 мин',
            'Суставная гимнастика',
        ],
        'main': [
            'Мост - 3x5',
            'Наклоны сидя - 3x30 сек',
            'Отжимания с хлопком - 3x12',
            'Приседания с выпрыгиванием - 3x12',
            'Поза голубя - 3x30 сек',
        ],
        'cooldown': [
            'Глубокая растяжка всех групп - 5 мин',
            'Дыхательная практика - 2 мин',
        ]
    }
}

# ===== ШАБЛОНЫ РАСПИСАНИЯ =====

# Шаблон для ОФИСНОГО дня (один полноценный завтрак дома)
OFFICE_DAY = {
    "tasks": [
        {"name": "🌅 Подъем, стакан воды", "time": "05:00"},
        {"name": "💪 Базовые упражнения: 30 отжиманий + 30 приседаний, запись 3 дел дня", "time": "05:05"},
        {"name": "🏋️ Основная тренировка: {TRAINING_NAME}", "time": "05:15"},
        {"name": "❄ Холодный душ", "time": "06:00"},
        {"name": "🧠 Самовнушение 10 мин", "time": "06:10"},
        {"name": "📖 Чтение 20 мин", "time": "06:25"},
        {"name": "🍳 Полноценный завтрак дома", "time": "06:45"},
        {"name": "🚗 Сборы и дорога в офис (подкасты/музыка)", "time": "07:30"},
        {"name": "📋 Подготовка к работе (план дня)", "time": "08:30"},
        {"name": "💼 Работа в офисе", "time": "09:00"},
        {"name": "🥗 Обед без экранов", "time": "13:00"},
        {"name": "💼 Работа в офисе", "time": "14:00"},
        {"name": "🚗 Дорога домой (переключение)", "time": "18:00"},
        {"name": "🍲 Ужин дома + переключение", "time": "19:00"},
        {"name": "📚 Курсы / Обучение 45 мин", "time": "19:30"},
        {"name": "🇬🇧 Duolingo 15 мин", "time": "20:15"},
        {"name": "😴 Пассивный отдых: тупление, чай", "time": "20:30"},
        {"name": "📓 Дневник благодарностей", "time": "20:45"},
        {"name": "🌳 Вечерняя прогулка", "time": "21:00"},
        {"name": "🛁 Подготовка ко сну", "time": "21:20"},
        {"name": "📕 Бумажная книга в постели", "time": "21:30"},
    ]
}

# Шаблон для ДОМАШНЕГО дня
HOME_DAY = {
    "tasks": [
        {"name": "🌅 Подъем, стакан воды", "time": "05:00"},
        {"name": "💪 Базовые упражнения: 30 отжиманий + 30 приседаний, запись 3 дел дня", "time": "05:05"},
        {"name": "🏋️ Основная тренировка: {TRAINING_NAME}", "time": "05:15"},
        {"name": "❄ Холодный душ", "time": "06:00"},
        {"name": "🧘 Медитация 15 мин", "time": "06:10"},
        {"name": "📖 Чтение 15 мин", "time": "06:25"},
        {"name": "🦉 Duolingo 15 мин", "time": "06:50"},
        {"name": "📚 Курсы / Обучение 1 час", "time": "07:10"},
        {"name": "🍳 Завтрак дома", "time": "08:10"},
        {"name": "💻 Работа удаленно", "time": "09:00"},
        {"name": "🥗 Обед без экранов", "time": "13:00"},
        {"name": "💻 Работа удаленно", "time": "14:00"},
        {"name": "🍲 Ужин без экранов", "time": "18:00"},
        {"name": "🔥 Активный отдых: спорт, прогулка, друзья", "time": "18:45"},
        {"name": "🎨 Творчество / Хобби", "time": "19:30"},
        {"name": "📖 Чтение для души", "time": "20:15"},
        {"name": "💬 Общение / Спонтанные дела", "time": "20:30"},
        {"name": "📓 Дневник благодарностей", "time": "20:45"},
        {"name": "🌳 Вечерняя прогулка", "time": "21:00"},
        {"name": "🛁 Подготовка ко сну", "time": "21:20"},
        {"name": "📕 Бумажная книга", "time": "21:30"},
    ]
}

# Шаблон для ВЫХОДНОГО дня
WEEKEND_DAY = {
    "tasks": [
        {"name": "🌅 Подъем, стакан воды", "time": "05:00"},
        {"name": "💪 Базовые упражнения: 30 отжиманий + 30 приседаний, запись 3 дел дня", "time": "05:05"},
        {"name": "🏋️ Основная тренировка: {TRAINING_NAME}", "time": "05:15"},
        {"name": "❄ Холодный душ/ванна", "time": "06:00"},
        {"name": "🧘 Медитация 15 мин", "time": "06:10"},
        {"name": "📖 Чтение 15 мин", "time": "06:25"},
        {"name": "🦉 Duolingo 15 мин", "time": "06:50"},
        {"name": "🍳 Завтрак", "time": "08:10"},
        {"name": "🧹 Бытовые дела / Съемка / Проекты", "time": "09:00"},
        {"name": "🎬 СМОНТИРОВАТЬ И ВЫЛОЖИТЬ РОЛИК", "time": "14:00"},
        {"name": "🍲 Ужин (если не в гостях)", "time": "18:00"},
        {"name": "🎉 Активный отдых / подготовка к выходу", "time": "18:45"},
        {"name": "🎉 Впечатления: кино, театр, гости", "time": "19:30"},
        {"name": "📓 Дневник благодарностей", "time": "20:45"},
        {"name": "🌳 Вечерняя прогулка", "time": "21:00"},
        {"name": "🛁 Подготовка ко сну", "time": "21:20"},
        {"name": "📕 Бумажная книга", "time": "21:30"},
    ]
}

# Расписание по дням недели (0 = Понедельник, 6 = Воскресенье)
SCHEDULE = {
    0: {  # Понедельник - ОФИС
        "type": "office",
        "training_key": 0,  # Калистеника
        "tasks": OFFICE_DAY["tasks"].copy()
    },
    1: {  # Вторник - ДОМ
        "type": "home",
        "training_key": 1,  # Пробежка 5-7 км
        "tasks": HOME_DAY["tasks"].copy()
    },
    2: {  # Среда - ОФИС
        "type": "office",
        "training_key": 2,  # Торс и Руки
        "tasks": OFFICE_DAY["tasks"].copy()
    },
    3: {  # Четверг - ДОМ
        "type": "home",
        "training_key": 3,  # Пробежка 10 км
        "tasks": HOME_DAY["tasks"].copy()
    },
    4: {  # Пятница - ДОМ
        "type": "home",
        "training_key": 4,  # Ноги и Пресс
        "tasks": HOME_DAY["tasks"].copy()
    },
    5: {  # Суббота - ВЫХОДНОЙ
        "type": "weekend",
        "training_key": 5,  # Силовая + растяжка
        "tasks": WEEKEND_DAY["tasks"].copy()
    },
    6: {  # Воскресенье - ВЫХОДНОЙ
        "type": "weekend",
        "training_key": 6,  # Силовая + растяжка (Гибкость + Сила)
        "tasks": WEEKEND_DAY["tasks"].copy()
    },
}


def get_start_date():
    """Возвращает сегодняшнюю дату"""
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def create_task(calendar, task_name, due_datetime):
    """Создаёт обычную задачу"""
    try:
        due_str = due_datetime.strftime("%Y%m%dT%H%M%S")
        task_uuid = str(uuid.uuid4())
        
        ics_data = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RPG Tasks//RU
BEGIN:VTODO
UID:{task_uuid}
SUMMARY:{task_name}
STATUS:NEEDS-ACTION
DUE;VALUE=DATE-TIME:{due_str}
PRIORITY:5
END:VTODO
END:VCALENDAR"""

        calendar.save_event(ics_data)
        return True
    except Exception as e:
        print(f"    ❌ Ошибка: {e}")
        return False


def create_training_task(calendar, day_of_week, due_datetime):
    """Создаёт детальную задачу тренировки с описанием упражнений"""
    training = TRAINING_DETAILS.get(day_of_week)
    if not training:
        return False
    
    # Формируем описание с правильными переносами для iCalendar
    lines = [
        f"🏋️ {training['name']}",
        "",
        "🔹 РАЗМИНКА:",
    ]
    for ex in training['warmup']:
        lines.append(f"  • {ex}")
    lines.append("")
    lines.append("🔹 ОСНОВНАЯ ЧАСТЬ:")
    for ex in training['main']:
        lines.append(f"  • {ex}")
    lines.append("")
    lines.append("🔹 ЗАМИНКА:")
    for ex in training['cooldown']:
        lines.append(f"  • {ex}")
    lines.append("")
    focus_str = ', '.join([QUALITIES[q]['emoji'] + QUALITIES[q]['name'] for q in training['focus']])
    lines.append(f"🎯 Фокус: {focus_str}")
    
    # Собираем всё в одну строку с переносами для iCalendar
    description_text = "\\n".join(lines)
    
    task_name = f"🏋️ Основная тренировка: {training['name']}"
    
    due_str = due_datetime.strftime("%Y%m%dT%H%M%S")
    task_uuid = str(uuid.uuid4())
    
    ics_data = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//RPG Tasks//RU
BEGIN:VTODO
UID:{task_uuid}
SUMMARY:{task_name}
DESCRIPTION:{description_text}
STATUS:NEEDS-ACTION
DUE;VALUE=DATE-TIME:{due_str}
PRIORITY:5
END:VTODO
END:VCALENDAR"""
    
    try:
        calendar.save_event(ics_data)
        return True
    except Exception as e:
        print(f"    ❌ Ошибка создания тренировки: {e}")
        return False


def task_exists(calendar, task_name, target_date):
    """Проверяет, существует ли уже задача на эту дату"""
    try:
        todos = calendar.todos()
        date_str = target_date.strftime("%Y%m%d")
        for todo in todos:
            data = todo.data
            if task_name in data and date_str in data:
                return True
    except:
        pass
    return False


def main():
    print("=" * 60)
    print("📅 ГЕНЕРАЦИЯ ЗАДАЧ НА НЕДЕЛЮ (с сегодняшнего дня)")
    print("=" * 60)

    client = caldav.DAVClient(
        url=NEXTCLOUD_URL,
        username=NEXTCLOUD_USER,
        password=NEXTCLOUD_PASS,
        ssl_verify_cert=False
    )

    tasks_calendar = None
    for cal in client.principal().calendars():
        name = cal.get_display_name()
        if name == CALENDAR_NAME:
            tasks_calendar = cal
            print(f"✅ Найден календарь: {name}")
            break

    if not tasks_calendar:
        print(f"❌ Календарь '{CALENDAR_NAME}' не найден")
        return

    start_date = get_start_date()

    print(f"\n📅 Неделя начинается с: {start_date.strftime('%A (%d.%m.%Y)')}")
    print("=" * 60)

    created = 0
    skipped = 0

    for day_offset in range(7):
        current_date = start_date + timedelta(days=day_offset)
        weekday = current_date.weekday()
        day_schedule = SCHEDULE.get(weekday, {"tasks": []})
        
        # Получаем название тренировки для этого дня
        training_key = day_schedule.get("training_key")
        training_name = TRAINING_DETAILS.get(training_key, {}).get('name', 'Тренировка')
        
        # Подставляем название тренировки в задачи
        tasks_list = []
        for task in day_schedule.get("tasks", []):
            task_name = task["name"].replace("{TRAINING_NAME}", training_name)
            tasks_list.append({"name": task_name, "time": task["time"]})

        print(f"\n📅 {current_date.strftime('%A (%d.%m.%Y)')} [{day_schedule.get('type', 'unknown')}]")
        print(f"   📋 Задач на день: {len(tasks_list)}")

        for task_info in tasks_list:
            task_name = task_info["name"]
            task_time = task_info["time"]

            hour, minute = map(int, task_time.split(':'))
            due_datetime = datetime(
                current_date.year, current_date.month, current_date.day,
                hour, minute, 0
            )

            # Проверяем, является ли задача тренировкой
            is_training = (
                task_name.startswith("🏋️") or 
                task_name.startswith("🏃") or 
                task_name.startswith("💪")
            )
            
            if task_exists(tasks_calendar, task_name, current_date):
                print(f"      ⏭ {task_name} (до {task_time}) - уже есть")
                skipped += 1
            else:
                if is_training:
                    # Создаём детальную тренировку
                    success = create_training_task(tasks_calendar, training_key, due_datetime)
                else:
                    # Обычная задача
                    success = create_task(tasks_calendar, task_name, due_datetime)
                
                if success:
                    print(f"      ✅ {task_name} (до {task_time})")
                    created += 1
                time.sleep(0.05)

    print(f"\n📊 ИТОГ:")
    print(f"   ✅ Создано: {created}")
    print(f"   ⏭ Пропущено (уже есть): {skipped}")


if __name__ == "__main__":
    main()

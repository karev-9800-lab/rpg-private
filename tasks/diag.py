#!/usr/bin/env python3

import caldav
import vobject
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ===== НАСТРОЙКИ =====
NEXTCLOUD_URL = "https://192.168.36.144/nextcloud/remote.php/dav/"
NEXTCLOUD_USER = "prrt"
NEXTCLOUD_PASS = "Prrt11253!@#$%^&*())(*&^%$#@!"
CALENDAR_NAME = "задачи"
# =====================

def get_calendar():
    client = caldav.DAVClient(
        url=NEXTCLOUD_URL,
        username=NEXTCLOUD_USER,
        password=NEXTCLOUD_PASS,
        ssl_verify_cert=False
    )
    principal = client.principal()
    for cal in principal.calendars():
        if CALENDAR_NAME.lower() in cal.get_display_name().lower():
            print(f"✅ Найден календарь: {cal.get_display_name()}")
            return cal
    print(f"❌ Календарь '{CALENDAR_NAME}' не найден")
    return None

def check_tasks(calendar):
    # КЛЮЧЕВОЙ МОМЕНТ: просим сервер вернуть все задачи, включая завершенные
    print("\n📥 Запрашиваем задачи с сервера (включая завершенные)...")
    try:
        # Попробуем использовать параметр include_completed
        tasks = calendar.todos(include_completed=True)
    except TypeError:
        # Если версия caldav не поддерживает этот параметр, используем запасной вариант
        print("   Параметр include_completed не поддерживается, пробуем без него...")
        tasks = calendar.todos()

    print(f"📊 Всего получено задач от сервера: {len(tasks)}\n")

    completed_count = 0
    for task in tasks[:15]: # Проверим первые 15 задач
        try:
            # Получаем сырые данные задачи
            raw_data = task.data
            if not raw_data:
                continue

            # Парсим через vobject
            cal = vobject.readOne(raw_data)
            if hasattr(cal, 'vtodo'):
                todo = cal.vtodo
                title = todo.summary.value if hasattr(todo, 'summary') else 'Без названия'

                print(f"📌 Задача: {title}")

                # Самый надежный способ проверить, выполнена ли задача — это наличие поля completed в данных
                # Конвертируем в строку и ищем подстроку 'COMPLETED' или 'COMPLETED:'
                is_completed = 'COMPLETED' in raw_data.upper()

                if is_completed:
                    completed_count += 1
                    print(f"   ✅ Статус: ЗАВЕРШЕНА")
                else:
                    print(f"   ❌ Статус: НЕ ЗАВЕРШЕНА")

                # Выводим информацию о статусе, если она есть
                if hasattr(todo, 'status'):
                    print(f"   📋 Поле статуса: {todo.status.value}")
                else:
                    print(f"   📋 Поле статуса: отсутствует")

                if hasattr(todo, 'completed'):
                    print(f"   🕒 Поле completed: {todo.completed.value}")
                else:
                    print(f"   🕒 Поле completed: отсутствует")

                print("-" * 50)
        except Exception as e:
            print(f"Ошибка при обработке задачи: {e}")
            continue

    print(f"\n🏁 ИТОГ: Найдено завершенных задач: {completed_count} из {len(tasks[:15])} проверенных")

if __name__ == "__main__":
    calendar = get_calendar()
    if calendar:
        check_tasks(calendar)

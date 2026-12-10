#!/usr/bin/env python3
"""Добавляет 'Не выполнено' в description всех ретро-задач."""
import os
import caldav
import vobject
from dotenv import load_dotenv

# Явный путь — иначе AssertionError при запуске через heredoc/cron
load_dotenv('/home/karev/docker/tasks/.env')

TARGET_CALENDAR = "Дисциплина"
RETRO_MARKER = "[retro-2026]"
MARK = "Не выполнено"

client = caldav.DAVClient(
    url=os.getenv('NEXTCLOUD_URL'),
    username=os.getenv('NEXTCLOUD_USER'),
    password=os.getenv('NEXTCLOUD_PASS'),
    ssl_verify_cert=False
)

cal = next((c for c in client.principal().calendars()
            if c.get_display_name().lower() == TARGET_CALENDAR.lower()), None)

if not cal:
    print(f"❌ Календарь '{TARGET_CALENDAR}' не найден")
    exit(1)

print(f"🔍 Сканирую календарь '{TARGET_CALENDAR}'...")

updated = 0
skipped = 0
for todo in list(cal.todos(include_completed=True)):
    try:
        c = vobject.readOne(todo.data)
        v = c.vtodo
        desc = str(v.description.value) if hasattr(v, 'description') else ""

        if RETRO_MARKER not in desc:
            continue
        if MARK in desc:
            skipped += 1
            continue

        # Вставляем "Не выполнено" второй строкой (после маркера с XP)
        lines = desc.split('\n')
        lines.insert(1, MARK)
        v.description.value = '\n'.join(lines)
        cal.save_event(c.serialize())
        updated += 1
        if updated % 50 == 0:
            print(f"   ✅ Обновлено {updated}...")
    except Exception:
        continue

print(f"🎉 Обновлено: {updated} | Уже было помечено: {skipped}")

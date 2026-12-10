#!/usr/bin/env python3
"""Массово выполняет ретро-задачи через прямую PUT-загрузку ICS."""
import os
import warnings
import uuid
from datetime import datetime, date
import requests
import caldav
import vobject
from dotenv import load_dotenv

warnings.filterwarnings("ignore", category=Warning)
load_dotenv('/home/karev/docker/tasks/.env')

TARGET_CALENDAR = "Дисциплина"
RETRO_MARKER = "[retro-2026]"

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
print(f"📅 Помечаю ретро-задачи как выполненные")
print(f"⚠️  Фильтр: ТОЛЬКО задачи с маркером '{RETRO_MARKER}'\n")


def build_completed_ics(original_vtodo):
    """Генерирует ЧИСТЫЙ ICS с нуля (не модифицирует старый)."""
    # Копируем данные из оригинала
    uid = original_vtodo.uid.value if hasattr(original_vtodo, 'uid') else str(uuid.uuid4())
    summary = str(original_vtodo.summary.value) if hasattr(original_vtodo, 'summary') else ""
    description = str(original_vtodo.description.value) if hasattr(original_vtodo, 'description') else ""
    priority = str(original_vtodo.priority.value) if hasattr(original_vtodo, 'priority') else "5"
    
    due_value = original_vtodo.due.value if hasattr(original_vtodo, 'due') else datetime.now()
    
    # Приводим к naive datetime (без tzinfo — vobject не умеет с ним)
    if isinstance(due_value, datetime) and due_value.tzinfo is not None:
        due_value = due_value.replace(tzinfo=None)
    elif isinstance(due_value, date) and not isinstance(due_value, datetime):
        due_value = datetime(due_value.year, due_value.month, due_value.day, 23, 59)
    elif not isinstance(due_value, datetime):
        due_value = datetime.now()

    # Строим НОВЫЙ ICS с нуля — vobject сам сделает правильный line folding
    ics = vobject.iCalendar()
    ics.add('prodid').value = '-//RPG Retro Complete//RU'
    ics.add('version').value = '2.0'
    
    todo = ics.add('vtodo')
    todo.add('uid').value = uid
    todo.add('summary').value = summary
    todo.add('description').value = description
    todo.add('priority').value = priority
    todo.add('status').value = 'COMPLETED'
    todo.add('percent-complete').value = '100'
    todo.add('completed').value = due_value
    todo.add('due').value = due_value
    
    return ics.serialize(), uid


def put_task_directly(task_url, ics_data):
    """Прямой PUT на URL задачи (обходим caldav.save_event)."""
    headers = {
        'Content-Type': 'text/calendar; charset=utf-8',
        'If-None-Match': '*',  # не перезаписывать если вдруг нет
    }
    # Убираем If-None-Match — нам нужно ПЕРЕЗАПИСАТЬ существующую
    headers.pop('If-None-Match')
    
    r = requests.put(
        str(task_url),
        data=ics_data.encode('utf-8'),
        headers=headers,
        auth=(os.getenv('NEXTCLOUD_USER'), os.getenv('NEXTCLOUD_PASS')),
        verify=False,
        timeout=30
    )
    return r.status_code in (200, 201, 204), r.status_code, r.text[:200]


completed = 0
skipped = 0
errors = 0
error_samples = []

all_todos = list(cal.todos(include_completed=True))
print(f"   Найдено всего задач: {len(all_todos)}\n")

for todo in all_todos:
    try:
        c = vobject.readOne(todo.data)
        v = c.vtodo
        desc = str(v.description.value) if hasattr(v, 'description') else ""

        # 🔒 Только ретро-задачи
        if RETRO_MARKER not in desc:
            continue

        # Уже выполнено — пропускаем
        if hasattr(v, 'status') and v.status.value == 'COMPLETED':
            skipped += 1
            continue

        # Генерируем НОВЫЙ чистый ICS
        ics_data, uid = build_completed_ics(v)
        
        # Прямой PUT на URL задачи
        task_url = todo.url
        ok, status, resp = put_task_directly(task_url, ics_data)
        
        if ok:
            completed += 1
            if completed % 50 == 0:
                print(f"   ✅ Выполнено {completed}...")
        else:
            errors += 1
            if len(error_samples) < 3:
                title = str(v.summary.value) if hasattr(v, 'summary') else "?"
                error_samples.append(f"   📄 {title}: HTTP {status} — {resp[:150]}")
    except Exception as e:
        errors += 1
        if len(error_samples) < 3:
            title = ""
            try:
                title = str(v.summary.value) if hasattr(v, 'summary') else "?"
            except:
                pass
            error_samples.append(f"   📄 {title}: {type(e).__name__}: {e}")

print(f"\n🎉 ИТОГО:")
print(f"   ✅ Выполнено задач: {completed}")
print(f"   ⏭ Уже было выполнено: {skipped}")
print(f"   ❌ Ошибок: {errors}")

if error_samples:
    print(f"\n🔎 Примеры ошибок:")
    for s in error_samples:
        print(s)

#!/usr/bin/env python3
# csv_to_ics.py - Конвертация CSV в iCalendar (.ics)

import csv
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
import uuid
import os

# ===== НАСТРОЙКИ =====
CSV_FILE = "morning_evening_tasks.csv"
ICS_FILE = "tasks_export.ics"
TIMEZONE = "Europe/Moscow"
# =====================

def parse_date(date_str):
    """Парсит дату из CSV (формат YYYY-MM-DD)"""
    try:
        parts = date_str.strip().split('-')
        if len(parts) == 3:
            return date(int(parts[0]), int(parts[1]), int(parts[2]))
    except:
        pass
    return None

def parse_recurrence(rule_str):
    """Конвертирует правило повторения в RRULE формат"""
    if not rule_str:
        return None
    
    # FREQ=WEEKLY;BYDAY=MO,TU,WE
    rule_str = rule_str.strip().upper()
    
    # Заменяем дни недели на английские
    day_map = {
        'ПН': 'MO', 'ВТ': 'TU', 'СР': 'WE', 
        'ЧТ': 'TH', 'ПТ': 'FR', 'СБ': 'SA', 'ВС': 'SU'
    }
    for ru, en in day_map.items():
        if ru in rule_str:
            rule_str = rule_str.replace(ru, en)
    
    # Убеждаемся что формат правильный
    if not rule_str.startswith('FREQ='):
        return None
    
    return rule_str

def escape_ics(text):
    """Экранирует специальные символы для ICS"""
    if not text:
        return ""
    return text.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

def generate_ics():
    """Генерирует ICS файл из CSV"""
    
    print("=" * 60)
    print("📥 КОНВЕРТАЦИЯ CSV -> ICS")
    print("=" * 60)
    
    tasks = []
    
    # Читаем CSV
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            subject = row.get('Subject', '').strip()
            if not subject:
                continue
            
            due_date_str = row.get('Due date', '').strip()
            recurrence = row.get('Recurrence rule', '').strip()
            priority = row.get('Priority', '').strip()
            categories = row.get('Categories', '').strip()
            description = row.get('Description', '').strip()
            
            due_date = parse_date(due_date_str)
            if not due_date:
                print(f"⚠️ Пропущена (нет даты): {subject[:50]}")
                continue
            
            tasks.append({
                'subject': subject,
                'due_date': due_date,
                'recurrence': recurrence,
                'priority': priority,
                'categories': categories,
                'description': description
            })
    
    print(f"📊 Задач с датами: {len(tasks)}")
    
    # Генерируем ICS
    with open(ICS_FILE, 'w', encoding='utf-8') as f:
        # Заголовок
        f.write("BEGIN:VCALENDAR\n")
        f.write("VERSION:2.0\n")
        f.write("PRODID:-//RPG Hero//Task Import//RU\n")
        f.write("CALSCALE:GREGORIAN\n")
        f.write("METHOD:PUBLISH\n")
        
        # Каждая задача
        for task in tasks:
            uid = str(uuid.uuid4())
            now = datetime.now().strftime("%Y%m%dT%H%M%SZ")
            due = task['due_date'].strftime("%Y%m%d")
            
            f.write("BEGIN:VTODO\n")
            f.write(f"UID:{uid}\n")
            f.write(f"DTSTAMP:{now}\n")
            f.write(f"DTSTART;VALUE=DATE:{due}\n")
            f.write(f"DUE;VALUE=DATE:{due}\n")
            f.write(f"SUMMARY:{escape_ics(task['subject'])}\n")
            
            # Приоритет
            if task['priority']:
                prio_map = {'1': '1', '2': '5', '3': '9'}
                f.write(f"PRIORITY:{prio_map.get(str(task['priority']), '5')}\n")
            
            # Статус
            f.write("STATUS:NEEDS-ACTION\n")
            
            # Категории (теги)
            if task['categories']:
                f.write(f"CATEGORIES:{escape_ics(task['categories'])}\n")
            
            # Описание
            if task['description']:
                f.write(f"DESCRIPTION:{escape_ics(task['description'])}\n")
            
            # Повторение
            rrule = parse_recurrence(task['recurrence'])
            if rrule:
                f.write(f"RRULE:{rrule}\n")
            
            f.write("END:VTODO\n")
        
        f.write("END:VCALENDAR\n")
    
    print(f"✅ Создан файл: {ICS_FILE}")
    print(f"📁 Размер: {os.path.getsize(ICS_FILE)} байт")
    print("\n📥 Следующий шаг:")
    print("   1. Зайди в Nextcloud → Календарь")
    print("   2. Настройки → Импорт календаря")
    print("   3. Выбери файл tasks_export.ics")
    print("   4. Выбери календарь 'Задачи'")
    print("   5. Импорт")

if __name__ == "__main__":
    generate_ics()

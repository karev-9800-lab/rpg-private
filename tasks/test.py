#!/usr/bin/env python3
# analyze_today_task.py - Анализ сегодняшней задачи

import caldav
import vobject
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

# ===== НАСТРОЙКИ =====
NEXTCLOUD_URL = os.getenv('NEXTCLOUD_URL')
NEXTCLOUD_USER = os.getenv('NEXTCLOUD_USER')
NEXTCLOUD_PASS = os.getenv('NEXTCLOUD_PASS')
CALENDAR_NAME = "Дисциплина"
# =====================

def analyze_tasks():
    """Анализирует задачи в календаре"""
    print("🔍 АНАЛИЗ ЗАДАЧ В КАЛЕНДАРЕ")
    print("=" * 60)
    
    # Подключаемся к Nextcloud
    print("\n🔌 Подключаюсь к Nextcloud...")
    try:
        client = caldav.DAVClient(
            url=NEXTCLOUD_URL,
            username=NEXTCLOUD_USER,
            password=NEXTCLOUD_PASS,
            ssl_verify_cert=False
        )
        principal = client.principal()
        print("✅ Подключение успешно")
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return
    
    # Находим календарь
    target_calendar = None
    for cal in principal.calendars():
        if cal.get_display_name() == CALENDAR_NAME:
            target_calendar = cal
            break
    
    if not target_calendar:
        print(f"❌ Календарь '{CALENDAR_NAME}' не найден")
        return
    
    print(f"\n📁 Календарь: {CALENDAR_NAME}")
    print("=" * 60)
    
    # Получаем все события
    events = target_calendar.events()
    print(f"\n📅 Всего событий в календаре: {len(events)}")
    
    # Фильтруем по сегодняшней дате
    today = datetime.now().date()
    today_str = today.strftime("%Y%m%d")
    
    print(f"\n📅 Сегодня: {today.strftime('%d.%m.%Y')}")
    print("=" * 60)
    
    today_events = []
    for event in events:
        try:
            data = event.data
            if today_str in data:
                today_events.append(event)
        except:
            pass
    
    print(f"\n📋 Найдено событий на сегодня: {len(today_events)}")
    
    if not today_events:
        print("   ⚠️ Нет событий на сегодня!")
        return
    
    # Анализируем каждое событие на сегодня
    for idx, event in enumerate(today_events, 1):
        print(f"\n{'='*60}")
        print(f"📌 ЗАДАЧА #{idx}")
        print('='*60)
        
        try:
            data = event.data
            print(f"\n📄 Полный ICS-контент:")
            print('-'*40)
            print(data)
            print('-'*40)
            
            # Парсим vobject
            cal = vobject.readOne(data)
            
            # Проверяем, что внутри
            print(f"\n📊 Структура:")
            
            # Проверяем VEVENT (событие в календаре)
            if hasattr(cal, 'vevent'):
                vevent = cal.vevent
                print(f"\n   ✅ VEVENT (событие в календаре):")
                if hasattr(vevent, 'summary'):
                    print(f"      📝 Название: {vevent.summary.value}")
                if hasattr(vevent, 'dtstart'):
                    print(f"      🕐 Начало: {vevent.dtstart.value}")
                if hasattr(vevent, 'dtend'):
                    print(f"      🕑 Конец: {vevent.dtend.value}")
                if hasattr(vevent, 'status'):
                    print(f"      📊 Статус: {vevent.status.value}")
            
            # Проверяем VTODO (задача в списке задач)
            if hasattr(cal, 'vtodo'):
                vtodo = cal.vtodo
                print(f"\n   ✅ VTODO (задача в списке):")
                if hasattr(vtodo, 'summary'):
                    print(f"      📝 Название: {vtodo.summary.value}")
                if hasattr(vtodo, 'due'):
                    print(f"      🕐 Дедлайн: {vtodo.due.value}")
                if hasattr(vtodo, 'status'):
                    print(f"      📊 Статус: {vtodo.status.value}")
            
            # Если нет ни VEVENT, ни VTODO
            if not hasattr(cal, 'vevent') and not hasattr(cal, 'vtodo'):
                print(f"\n   ⚠️ Нет ни VEVENT, ни VTODO!")
                print(f"   Содержимое: {cal}")
                
        except Exception as e:
            print(f"\n   ❌ Ошибка при разборе: {e}")
    
    # Выводим итоговую статистику
    print(f"\n{'='*60}")
    print("📊 СТАТИСТИКА:")
    print('='*60)
    
    # Проверяем, есть ли у событий и VEVENT, и VTODO
    has_both = 0
    has_vevent_only = 0
    has_vtodo_only = 0
    
    for event in today_events:
        try:
            data = event.data
            cal = vobject.readOne(data)
            has_vevent = hasattr(cal, 'vevent')
            has_vtodo = hasattr(cal, 'vtodo')
            
            if has_vevent and has_vtodo:
                has_both += 1
            elif has_vevent:
                has_vevent_only += 1
            elif has_vtodo:
                has_vtodo_only += 1
        except:
            pass
    
    print(f"   📌 И VEVENT, и VTODO: {has_both}")
    print(f"   📌 Только VEVENT: {has_vevent_only}")
    print(f"   📌 Только VTODO: {has_vtodo_only}")
    
    # Проверяем, как отображается в календаре
    print(f"\n📋 РЕКОМЕНДАЦИЯ:")
    if has_both > 0:
        print("   ✅ Задачи созданы правильно (VEVENT + VTODO)")
        print("   Они будут отображаться и в календаре, и в списке задач")
    elif has_vevent_only > 0:
        print("   ⚠️ Задачи созданы только как VEVENT")
        print("   Они будут отображаться ТОЛЬКО в календаре")
    elif has_vtodo_only > 0:
        print("   ⚠️ Задачи созданы только как VTODO")
        print("   Они будут отображаться ТОЛЬКО в списке задач")
        print("   ❌ ЭТО ПРОБЛЕМА! Они НЕ будут видны в календаре")


if __name__ == "__main__":
    analyze_tasks()

import caldav, os, vobject
from dotenv import load_dotenv
load_dotenv()

print("🔍 Начинаю диагностику...")
print(f"NEXTCLOUD_URL: {os.getenv('NEXTCLOUD_URL')}")
print(f"NEXTCLOUD_USER: {os.getenv('NEXTCLOUD_USER')}")

try:
    client = caldav.DAVClient(
        url=os.getenv('NEXTCLOUD_URL'),
        username=os.getenv('NEXTCLOUD_USER'),
        password=os.getenv('NEXTCLOUD_PASS'),
        ssl_verify_cert=False
    )
    print("✅ Подключение к Nextcloud успешно")
    
    calendars = client.principal().calendars()
    print(f"📁 Найдено календарей: {len(calendars)}")
    
    for cal in calendars:
        print(f"  - {cal.get_display_name()}")
    
    target_cal = None
    for cal in calendars:
        if cal.get_display_name() == "задачи":
            target_cal = cal
            break
    
    if not target_cal:
        print("❌ Календарь 'задачи' не найден!")
        exit(1)
    
    todos = target_cal.todos(include_completed=True)
    print(f"\n📋 Всего задач в календаре 'задачи': {len(todos)}")
    
    trigger = "Основная задача"
    found = 0
    
    for i, todo in enumerate(todos, 1):
        try:
            c = vobject.readOne(todo.data)
            if not hasattr(c, 'vtodo'):
                continue
            v = c.vtodo
            title = str(v.summary.value) if hasattr(v, 'summary') else "(без названия)"
            desc = str(v.description.value) if hasattr(v, 'description') and v.description.value else ""
            
            desc_norm = ' '.join(desc.lower().split())
            
            if trigger.lower() in desc_norm:
                found += 1
                print(f"\n✅ [{i}] НАЙДЕНО: {title}")
                print(f"   Описание: {desc[:200]}")
        except Exception as e:
            print(f"❌ Ошибка обработки задачи {i}: {e}")
    
    print(f"\n📊 ИТОГО: найдено {found} задач с триггером '{trigger}'")
    
    if found == 0 and len(todos) > 0:
        print("\n--- Первые 3 задачи для проверки ---")
        for i, todo in enumerate(todos[:3], 1):
            try:
                c = vobject.readOne(todo.data)
                if hasattr(c, 'vtodo'):
                    v = c.vtodo
                    title = str(v.summary.value) if hasattr(v, 'summary') else "(без названия)"
                    desc = str(v.description.value) if hasattr(v, 'description') and v.description.value else "(пусто)"
                    print(f"\n[{i}] {title}")
                    print(f"    Описание: {desc[:150]}")
            except Exception as e:
                print(f"❌ Ошибка: {e}")

except Exception as e:
    print(f"❌ Критическая ошибка: {e}")
    import traceback
    traceback.print_exc()

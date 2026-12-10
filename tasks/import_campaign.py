#!/usr/bin/env python3
"""import_campaign.py — кампания «Глобальная удалёнка».
Команды:
  clean [--keep-db]   — удалить все задачи кампании из Nextcloud
  seed [--dry-run]    — создать/обновить задачи (идемпотентно)
"""
import os, re, sys, json, uuid, logging, argparse
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import psycopg2, caldav, vobject, requests, urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("import_campaign")

TZ = ZoneInfo(os.getenv("RPG_TZ", "Asia/Manila"))
DUE_SHIFT_HOURS = int(os.getenv("DUE_SHIFT_HOURS", "1"))
GATE = date(2027, 2, 1)
CAMPAIGN_KEY = "global-remote"
MAIN_TITLE = "🎯 ЦЕЛЬ · Операция «Глобальная удалёнка»"

ACT_LABEL = {"act1": "I", "act2": "II", "act3": "III", "side": "SIDE", "habit": "HAB"}

def T(key, act, typ, xp, due=None, rec=None, start=None, end=None, title="", notes=""):
    return dict(key=key, act=act, type=typ, xp=xp, due=due, recurrence=rec,
                start=start, end=end, title=title, notes=notes)

TASKS = [
    T("funnel","act1","main",30,"2026-12-08",title="Таблица-воронка + daily-reminder в ntfy",
      notes="Колонки: дата, компания, канал, статус. <5% ответов после 40 откликов → чинить резюме."),
    T("npd","act1","main",40,"2026-12-08",title="Зарегистрировать НПД (Мой налог)",
      notes="6% на иностранный доход. Чеки = подтверждение дохода для виз/банков."),
    T("acr","act1","main",50,"2026-12-09",title="Забрать ACR I-Card в BI",
      notes="Выдаётся после 59 дней. Ключ к банку и верификациям."),
    T("linkedin","act1","main",60,"2026-12-10",title="LinkedIn EN: заголовок-ниша, About, Open to work",
      notes="VoIP & Infrastructure Engineer | Asterisk/FreeSWITCH/SIP | Proxmox·Docker·Observability | B2B contractor, UTC+8."),
    T("upwork","act1","main",100,"2026-12-11",title="Upwork: локация PH, верификация, 3 нишевых профиля",
      notes="Пакет: паспорт + штамп + ACR + lease. Никаких РФ-адресов и VPN. Профили: FreePBX / SIP / Proxmox+мониторинг."),
    T("bank","act1","main",100,"2026-12-11",title="Открыть счёт BPI или BDO",
      notes="Паспорт + ACR + proof of address. Отказали — иди в другой."),
    T("police-cert","act1","main",60,"2026-12-11",title="Справка о несудимости РФ + апостиль",
      notes="Удалённо через сервис. 1–2 мес. Досье Бразилии (VITEM XIV)."),
    T("cv-voip","act1","main",80,"2026-12-12",title="Резюме VoIP/Telephony Engineer (ATS, цифры)",
      notes="Asterisk/FreeSWITCH/SIP/WebRTC вперёд. Каждая строка — с метрикой."),
    T("cv-devops","act1","main",80,"2026-12-13",title="Резюме DevOps/Infrastructure Engineer (ATS)",
      notes="Docker/Traefik/CI-CD/Prometheus/Grafana/Loki. Отдельная версия."),
    T("portfolio","act1","main",150,"2026-12-14",title="rpg_ntfy → публичное портфолио",
      notes="README EN, схема архитектуры, скрины дашбордов."),
    T("communities","act1","main",40,"2026-12-14",title="5–10 TG-чатов RU-IT за рубежом + VOIP-сообщества",
      notes="Интро-пост: стек, ниша, «ищу контракты»."),
    T("first-dollar","act2","milestone",120,"2026-12-21",title="Первый платный заказ",
      notes="Upwork или прямой клиент. Старт $30–45/ч."),
    T("income-1000","act2","milestone",150,"2027-01-05",title="$1000 заработано суммарно"),
    T("retainer-talks","act2","milestone",100,"2027-01-05",title="2–3 ретейнера в переговорах",
      notes="$500–1500/мес каждый."),
    T("interviews-3","act3","milestone",200,"2027-01-25",title="3–5 активных интервью-процессов",
      notes="Январская волна найма. 10–15 точечных откликов/нед."),
    T("visa-check","act3","main",50,"2027-01-25",title="Проверить визу PH, продлить за 7–10 дней",
      notes="Продление ~$80–100."),
    T("mrr-1500","act3","boss",300,"2027-02-01",title="Гейт: доход ≥$1500/мес или оффер",
      notes="Порог бразильской DNV. Сначала доход, потом страна."),
    T("cert-book","side","side",60,"2027-01-11",title="Забронировать AWS SAA или CKA"),
    T("terraform","side","side",150,"2027-01-18",title="Terraform+Ansible мини-проект в GitHub",
      notes="Снимает фильтр «нет cloud-опыта»."),
    T("kamailio","side","side",150,"2027-01-25",title="Kamailio/LiveKit лабораторка (AI-voice)",
      notes="Дефицитная ниша на буме голосовых агентов."),
    T("brazil-docs","side","side",100,"2027-01-31",title="Бразильское досье: справка+апостиль на руках",
      notes="Дальше присяжный перевод. РФ — безвизовая."),
    T("english","habit","daily",15,rec="daily",start="2026-12-07",end="2027-02-01",
      title="English 60 мин (30 — mock/STAR)", notes="8–10 STAR-историй, запись на видео."),
    T("proposals","habit","daily",20,rec="daily",start="2026-12-15",end="2027-02-01",
      title="Upwork: 5–10 proposals"),
    T("outreach","habit","daily",20,rec="daily",start="2026-12-15",end="2027-02-01",
      title="3 аутрича (LinkedIn/TG)", notes="CTO/Head of Infra: MSP, VoIP, AI-voice, RU-founded."),
    T("hh-bridge","habit","daily",10,rec="daily",start="2026-12-15",end="2027-02-01",
      title="hh.ru: 1 отклик на удалёнку (₽-мост)"),
    T("funnel-log","habit","daily",10,rec="daily",start="2026-12-07",end="2027-02-01",
      title="Занести отклики в воронку"),
    T("case-post","habit","weekly",40,rec="weekly",start="2026-12-15",end="2027-02-01",
      title="Кейс-пост LinkedIn (пн)", notes="Проблема → решение → цифры."),
    T("mock","habit","weekly",40,rec="weekly",start="2027-01-06",end="2027-02-01",
      title="Mock-интервью с записью", notes="2 раза в неделю."),
    T("review","habit","weekly",30,rec="weekly",start="2026-12-07",end="2027-02-01",
      title="Вс: ревью воронки + план недели", notes="Удвоить конвертящее, убить мёртвое."),
]

def fmt(dstr): return date.fromisoformat(dstr).strftime("%d.%m")

def title_for(t, instance_date=None):
    act = ACT_LABEL[t["act"]]
    if t["act"] == "habit":
        d = instance_date or date.today()
        return f"🔁 {t['title']} · {d.strftime('%d.%m')}"
    mark = "👑" if t["type"] == "boss" else ("📌" if t["act"] == "side" else "⚔️")
    return f"{mark} {act} · {t['title']} ({fmt(t['due'])})"

def get_db():
    return psycopg2.connect(host=os.getenv("DB_HOST","postgres"),
        dbname=os.getenv("DB_NAME","rpg_stats"), user=os.getenv("DB_USER","rpg_user"),
        password=os.getenv("DB_PASS",""), port=int(os.getenv("DB_PORT","5432")))

def ensure_table(con):
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS campaign_log (
        id SERIAL PRIMARY KEY, campaign_key TEXT NOT NULL, task_key TEXT NOT NULL,
        act TEXT, type TEXT, xp INTEGER, due TEXT, recurrence TEXT, title TEXT,
        notes TEXT, nc_uid TEXT, created_at TIMESTAMPTZ DEFAULT NOW(),
        UNIQUE(campaign_key, task_key))""")
    con.commit()

def log_task(con, t, uid, nc_title):
    cur = con.cursor()
    cur.execute("""INSERT INTO campaign_log
        (campaign_key,task_key,act,type,xp,due,recurrence,title,notes,nc_uid)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (campaign_key,task_key) DO UPDATE SET nc_uid=EXCLUDED.nc_uid, title=EXCLUDED.title""",
        (CAMPAIGN_KEY, t["key"], t["act"], t["type"], t["xp"], t.get("due"),
         t.get("recurrence"), nc_title, t.get("notes"), uid))
    con.commit()

def nc():
    client = caldav.DAVClient(url=os.getenv("NEXTCLOUD_URL_ASSIST"),
        username=os.getenv("NEXTCLOUD_USER"), password=os.getenv("NEXTCLOUD_PASS"),
        ssl_verify_cert=False)
    for cal in client.principal().calendars():
        if cal.get_display_name().lower() == "задачи":
            return cal
    raise RuntimeError("Календарь 'задачи' не найден")

def list_todos(calendar):
    out = []
    for todo in calendar.todos(include_completed=True):
        try:
            cal = vobject.readOne(todo.data)
            vt = cal.vtodo
            uid = str(vt.uid.value) if hasattr(vt, "uid") else ""
            title = str(vt.summary.value) if hasattr(vt, "summary") else ""
            out.append((uid, title, todo))
        except Exception:
            continue
    return out

def create_task(calendar, title, description, due_dt, parent_uid=None):
    task_uid = str(uuid.uuid4())
    cal = vobject.iCalendar()
    cal.add("prodid").value = "-//RPG Campaign//RU"
    cal.add("version").value = "2.0"
    todo = cal.add("vtodo")
    todo.add("uid").value = task_uid
    todo.add("summary").value = title
    todo.add("description").value = description or ""
    todo.add("status").value = "NEEDS-ACTION"
    todo.add("due").value = due_dt
    todo.add("priority").value = "1"
    if parent_uid:
        todo.add("related-to").value = parent_uid
    calendar.save_event(cal.serialize())
    return task_uid

def make_due(dstr):
    return datetime.fromisoformat(dstr) + timedelta(hours=DUE_SHIFT_HOURS)

def cmd_clean(con, calendar, args):
    # ИСПРАВЛЕНИЕ: разделяем cursor/execute/fetchall
    cur = con.cursor()
    cur.execute("SELECT nc_uid FROM campaign_log WHERE campaign_key=%s AND nc_uid IS NOT NULL", (CAMPAIGN_KEY,))
    rows = cur.fetchall()
    uids = {r[0] for r in rows if r[0]}
    removed = 0
    for uid, title, todo in list_todos(calendar):
        if uid in uids or title == MAIN_TITLE or title.startswith("🎯 ЦЕЛЬ"):
            try:
                todo.delete()
                removed += 1
            except Exception as e:
                logger.error(f"не удалил {title[:40]}: {e}")
    if not args.keep_db:
        cur.execute("DELETE FROM campaign_log WHERE campaign_key=%s", (CAMPAIGN_KEY,))
        con.commit()
    print(f"🧹 Удалено задач из Nextcloud: {removed}")

def cmd_seed(con, calendar, args):
    existing = {title for _, title, _ in list_todos(calendar)}
    if args.dry_run:
        for t in TASKS:
            print(f"[{t['act']:5}] {t.get('due') or 'habit':10} {t['xp']:>3}XP  {title_for(t)}")
        return

    # Главная цель — ровно одна
    if MAIN_TITLE in existing:
        main_uid = next((u for u, ttl, _ in list_todos(calendar) if ttl == MAIN_TITLE), None)
        logger.info("Цель уже есть, переиспользуем")
    else:
        main_uid = create_task(calendar, MAIN_TITLE,
            "Спринт 07.12.2026 → 01.02.2027. Цель: ≥$1500/мес или full-time. Босс-гейт 1 февраля.",
            make_due("2027-02-01"))
        logger.info(f"🎯 Цель создана: {main_uid}")

    created, skipped = 0, 0
    for t in TASKS:
        if t.get("recurrence"):
            start = date.fromisoformat(t["start"]); end = date.fromisoformat(t["end"])
            cur = start
            while cur <= end:
                if t["recurrence"] == "weekly" and t["key"] != "mock":
                    if cur.weekday() != 0:
                        cur += timedelta(days=1); continue
                if t["key"] == "mock" and cur.weekday() not in (1, 3):
                    cur += timedelta(days=1); continue
                ttl = title_for(t, cur)
                if ttl in existing:
                    skipped += 1
                else:
                    uid = create_task(calendar, ttl,
                        f"[{t['act']}] XP: {t['xp']}\n{t.get('notes','')}",
                        datetime.combine(cur, datetime.min.time()) + timedelta(hours=DUE_SHIFT_HOURS),
                        parent_uid=main_uid)
                    log_task(con, {**t, "key": f"{t['key']}:{cur.isoformat()}", "due": cur.isoformat()}, uid, ttl)
                    created += 1
                cur += timedelta(days=1)
            continue
        ttl = title_for(t)
        if ttl in existing:
            skipped += 1; continue
        uid = create_task(calendar, ttl,
            f"[{t['act']}] XP: {t['xp']}\n{t.get('notes','')}",
            make_due(t["due"]), parent_uid=main_uid)
        log_task(con, t, uid, ttl)
        created += 1

    print(f"✅ Создано: {created} | пропущено (уже есть): {skipped}")
    print(f"🎯 Цель: {MAIN_TITLE}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["clean", "seed"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-db", action="store_true")
    args = ap.parse_args()
    con = get_db(); ensure_table(con)
    calendar = nc()
    if args.cmd == "clean":
        cmd_clean(con, calendar, args)
    else:
        cmd_seed(con, calendar, args)

if __name__ == "__main__":
    main()

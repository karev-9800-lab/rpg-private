import os, re, json, logging
from datetime import datetime, date
import psycopg2, requests, urllib3
urllib3.disable_warnings()

log = logging.getLogger("ach")
RARITY_XP = {"common": 15, "rare": 40, "epic": 100, "legendary": 250}
MAX_PER_RUN = int(os.getenv("ACH_MAX_PER_RUN", "3"))

ACH_PROMPT = """Ты — генератор наград в RPG-системе продуктивности. Придумай достижение за событие.
СОБЫТИЕ: {event}
ФАКТЫ (только они, не выдумывай): {facts}
Подсказка по редкости: {rarity}

Верни СТРОГО JSON одной строкой, без markdown:
{{"title":"...","description":"...","icon":"🏅","rarity":"{rarity}"}}
Правила: title до 40 символов, description до 120 символов, по-русски, живо и с лёгкой иронией, без пафоса. icon — один эмодзи."""


def _db():
    return psycopg2.connect(host=os.getenv("DB_HOST", "postgres"),
        dbname=os.getenv("DB_NAME", "rpg_stats"), user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS", ""))


def _notify(text):
    base = os.getenv("NTFY_URL", "http://ntfy:2586").rstrip("/")
    topic = os.getenv("NTFY_TOPIC", "rpg_hero")
    try:
        requests.post(f"{base}/{topic}", data=text.encode("utf-8"),
            headers={"Title": "Achievement", "Tags": "bot,trophy", "Priority": "4"},
            timeout=20, verify=False)
    except Exception as e:
        log.error("notify: %s", e)


def _exists(cur, key):
    cur.execute("SELECT 1 FROM llm_achievements WHERE ach_key=%s", (key,))
    return cur.fetchone() is not None


def _fallback(event, rarity):
    return {"title": event[:40], "description": "Достижение разблокировано.",
            "icon": "🏅", "rarity": rarity}


def _generate(event, facts, rarity):
    from .llm import LLM
    llm = LLM()
    raw = llm.chat(llm.worker,
        [{"role": "user", "content": ACH_PROMPT.format(event=event, facts=facts, rarity=rarity)}],
        role="worker", max_tokens=160, temperature=0.8, timeout=180)
    try:
        m = re.search(r"\{.*\}", raw or "", re.S)
        d = json.loads(m.group(0))
        d["rarity"] = d.get("rarity") if d.get("rarity") in RARITY_XP else rarity
        return d
    except Exception:
        return _fallback(event, rarity)


def award(key, event, facts, rarity="common", scope="task", task_uuid=None, campaign=None):
    """Генерирует нарратив через LLM, пишет ачивку, начисляет XP, шлёт уведомление."""
    conn = _db(); conn.autocommit = True; cur = conn.cursor()
    if _exists(cur, key):
        cur.close(); conn.close(); return None
    data = _generate(event, facts, rarity)
    rarity = data.get("rarity", rarity)
    xp = RARITY_XP.get(rarity, 15)
    cur.execute("""INSERT INTO llm_achievements
        (ach_key,title,description,icon,rarity,xp_bonus,scope,source_task_uuid,campaign_key,meta)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (ach_key) DO NOTHING""",
        (key, data.get("title", event)[:80], data.get("description", "")[:300],
         data.get("icon", "🏅")[:8], rarity, xp, scope, task_uuid, campaign,
         json.dumps({"event": event, "facts": facts}, ensure_ascii=False)))
    cur.execute("UPDATE hero_wallet SET total_xp = total_xp + %s, updated_at=NOW() WHERE id=1", (xp,))
    cur.close(); conn.close()
    _notify(f"🏅 ДОСТИЖЕНИЕ РАЗБЛОКИРОВАНО\n\n{data.get('icon','🏅')} {data.get('title')}\n"
            f"{data.get('description')}\n\nРедкость: {rarity} · +{xp} XP")
    log.info("🏅 %s (%s) +%dXP", data.get("title"), rarity, xp)
    return key


def detect(cur, task_uuid, title):
    """Детерминированные правила: какие ачивки положены за закрытие задачи."""
    out = []
    today = date.today().isoformat()

    if "👑" in title:
        out.append((f"boss:{task_uuid}", "Закрыт босс-гейт кампании", title, "legendary", "boss"))
    if "🎯 ЦЕЛЬ" in title or "🎯 ГЛАВНАЯ" in title:
        out.append((f"goal:{task_uuid}", "Завершена главная цель", title, "legendary", "goal"))

    cur.execute("SELECT COUNT(*) FROM tasks_history WHERE status='completed' AND completed_at::date=CURRENT_DATE")
    n_today = cur.fetchone()[0]
    if n_today == 1:
        out.append((f"first:{today}", "Первая задача дня закрыта", f"Задача: {title}", "common", "day"))
    if n_today == 5:
        out.append(("day5:" + today, "Пять задач за один день", f"5 задач {today}", "rare", "day"))
    if datetime.now().hour < 9:
        out.append((f"early:{today}", "Задача закрыта до 9 утра", title, "rare", "secret"))

    cur.execute("SELECT COUNT(*) FROM tasks_history WHERE status='completed'")
    total = cur.fetchone()[0]
    if total and total % 100 == 0:
        out.append((f"tasks:{total}", f"{total} задач закрыто за всё время", f"Юбилей: {total}", "epic", "milestone"))

    cur.execute("SELECT current_streak FROM hero_wallet WHERE id=1")
    r = cur.fetchone()
    if r and r[0] in (7, 14, 30, 60, 100, 365):
        out.append((f"streak:{r[0]}", f"Стрик {r[0]} дней", f"Текущий стрик: {r[0]}",
                    "epic" if r[0] >= 30 else "rare", "streak"))

    cur.execute("""SELECT act, COUNT(*) FILTER (WHERE status='completed'), COUNT(*)
                   FROM campaign_log WHERE campaign_key='global-remote' AND recurrence IS NULL
                   GROUP BY act""")
    for act, done, tot in cur.fetchall():
        if tot and done == tot:
            out.append((f"act:{act}", f"Акт кампании полностью пройден", f"{act}: {done}/{tot}", "epic", "act"))
    return out


def process(transitions):
    """transitions: [(task_uuid, title), ...] — задачи, перешедшие в completed."""
    if not transitions:
        return 0
    conn = _db(); conn.autocommit = True; cur = conn.cursor()
    issued = 0
    for uuid, title in transitions:
        if issued >= MAX_PER_RUN:
            break
        for key, event, facts, rarity, scope in detect(cur, uuid, title):
            if issued >= MAX_PER_RUN:
                break
            if award(key, event, facts, rarity, scope, task_uuid=uuid, campaign="global-remote"):
                issued += 1
    cur.close(); conn.close()
    log.info("🏅 ачивок выдано: %d", issued)
    return issued


def summary(limit=10):
    conn = _db(); cur = conn.cursor()
    cur.execute("""SELECT rarity, COUNT(*) FROM llm_achievements GROUP BY rarity""")
    counts = dict(cur.fetchall())
    cur.execute("""SELECT icon, title, rarity, xp_bonus, unlocked_at::date
                   FROM llm_achievements ORDER BY unlocked_at DESC LIMIT %s""", (limit,))
    rows = cur.fetchall(); cur.close(); conn.close()
    total = sum(counts.values())
    head = (f"🏅 ДОСТИЖЕНИЯ: {total}\n"
            f"common {counts.get('common',0)} · rare {counts.get('rare',0)} · "
            f"epic {counts.get('epic',0)} · legendary {counts.get('legendary',0)}\n")
    body = "\n".join(f"{i} {t} [{r}] +{x} XP · {d}" for i, t, r, x, d in rows) or "Пока пусто."
    return head + "\n" + body

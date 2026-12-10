import os
import re
import glob
import json
import random
import time
import requests
from patchright.sync_api import sync_playwright, TimeoutError as PWTimeout
from datetime import datetime

# --- НАСТРОЙКИ ---
NTFY_URL = os.environ.get("NTFY_URL", "http://rpg_ntfy/upwork_alerts")
NTFY_USER = os.environ.get("NTFY_USER", "")
NTFY_PASS = os.environ.get("NTFY_PASS", "")
STATE_FILE = "seen_jobs.json"
DEBUG_DIR = "debug"
PROFILE_DIR = "/app/profile"
ALERT_COOLDOWN = 7200   # алерт о блокировке не чаще раза в 2 часа
MAX_PER_CYCLE = 10      # максимум пушей за цикл; остальное — в следующий

# Настоящие вкладки фида Find Work (персонализированы под профиль)
FEEDS = [
    ("best-matches", "https://www.upwork.com/nx/s/find-work/best-matches"),
    ("most-recent", "https://www.upwork.com/nx/s/find-work/most-recent"),
]
FEED_LABEL = {"best-matches": "best matches", "most-recent": "most recent"}

# Ссылки на вакансии в разных форматах URL (/jobs/~01..., /nx/jobs/..., ~01hash в href)
JOB_SELECTOR = 'a[href*="/jobs/"], a[href*="~01"]'
JOB_ID_RE = re.compile(r"~0[0-9a-fA-F]+")

# Сторонние трекеры (не трогаем собственные эндпоинты Upwork)
TRACKER_PATTERNS = [
    "google-analytics.com",
    "googletagmanager.com",
    "doubleclick.net",
    "facebook.net",
    "facebook.com/tr",
    "hotjar.com",
    "segment.io",
    "segment.com",
    "amplitude.com",
    "mixpanel.com",
]
MEDIA_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".webm", ".svg", ".woff", ".woff2")

# Снимаем stale-локи Chrome после аварийного завершения login-контейнера
for f in glob.glob(f"{PROFILE_DIR}/Singleton*"):
    try:
        os.remove(f)
    except OSError:
        pass


def log(msg):
    print(f"[{datetime.now()}] {msg}", flush=True)


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_state(seen):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(seen[-1000:], f)


def send_ntfy(title, message, tag="briefcase", priority=4, click=None):
    """JSON-публикация: UTF-8 в теле, никаких эмодзи в HTTP-заголовках"""
    base, topic = NTFY_URL.rsplit("/", 1)
    payload = {
        "topic": topic,
        "title": title,
        "message": message,
        "priority": priority,
        "tags": [t.strip() for t in tag.split(",") if t.strip()],
    }
    if click:
        payload["click"] = click
    auth = (NTFY_USER, NTFY_PASS) if NTFY_USER and NTFY_PASS else None
    try:
        r = requests.post(base + "/", json=payload, auth=auth, timeout=10)
        r.raise_for_status()
        return True
    except Exception as e:  # ловим ВСЁ: сбой отправки = ретрай, не смерть цикла
        log(f"❌ ntfy: {e}")
        return False


def is_login_page(page):
    """Сессия протухла: Upwork редиректит на логин"""
    u = page.url.lower()
    t = (page.title() or "").lower()
    return "account-security/login" in u or "log in" in t or "login" in t


def challenge_state(page):
    """Тип страницы анти-бота по заголовку"""
    t = (page.title() or "").lower()
    if "attention required" in t or "access denied" in t:
        return "hard"
    if "just a moment" in t or "human" in t:
        return "js"
    return None


def wait_js_challenge(page, timeout=45):
    """JS-challenge в headed-режиме часто проходит сам — ждем"""
    end = time.time() + timeout
    while time.time() < end:
        if challenge_state(page) != "js":
            return True
        time.sleep(3)
    return False


def dump_debug(page, name):
    os.makedirs(DEBUG_DIR, exist_ok=True)
    try:
        page.screenshot(path=f"{DEBUG_DIR}/{name}.png")
        log(f"[{name}] 💾 debug saved, title: {page.title()!r}")
    except Exception:
        pass


def maybe_alert_blocked():
    try:
        last = float(open("last_block_alert").read())
    except Exception:
        last = 0
    if time.time() - last > ALERT_COOLDOWN:
        send_ntfy("⚠️ Upwork monitor blocked",
                  "Session expired or Cloudflare hard block. Re-login: "
                  "docker compose run --rm --service-ports upwork-login",
                  tag="warning")
        open("last_block_alert", "w").write(str(time.time()))


# === МАСКИРОВКА: имитация человеческого поведения ===

def human_delay(min_sec=0.5, max_sec=2.0):
    """Случайная пауза, как у человека"""
    time.sleep(random.uniform(min_sec, max_sec))


def random_mouse_movement(page):
    """Случайное движение мыши в пределах вьюпорта"""
    try:
        viewport = page.viewport_size
        if not viewport:
            return
        page.mouse.move(random.randint(0, viewport["width"]),
                        random.randint(0, viewport["height"]))
        human_delay(0.1, 0.5)
    except Exception:
        pass


def random_scroll(page):
    """Случайный скролл страницы"""
    try:
        page.mouse.wheel(0, random.randint(200, 800) * random.choice([1, -1]))
        human_delay(0.3, 1.5)
    except Exception:
        pass


def simulate_human_activity(page):
    """Пара движений мыши и скроллов — как будто человек читает страницу"""
    for _ in range(random.randint(2, 5)):
        random_mouse_movement(page)
        human_delay(0.2, 0.8)
    for _ in range(random.randint(1, 3)):
        random_scroll(page)
        human_delay(0.5, 1.5)


def browse_around(page):
    """«Прогулка» по сайту для правдоподобной истории поведения"""
    try:
        actions = [
            lambda: page.goto("https://www.upwork.com/nx/messages/",
                              wait_until="domcontentloaded", timeout=20000),
            lambda: page.goto("https://www.upwork.com/nx/profile/",
                              wait_until="domcontentloaded", timeout=20000),
            lambda: None,  # остаемся где есть
        ]
        random.choice(actions)()
        human_delay(2.0, 5.0)
        simulate_human_activity(page)
    except Exception as e:
        log(f"Browse around failed: {e}")


def setup_stealth_route(page):
    """Блокировка сторонних трекеров и тяжелых медиа"""
    def route_handler(route):
        url = route.request.url
        if any(p in url for p in TRACKER_PATTERNS):
            route.abort()
            return
        path = url.split("?")[0]
        if path.endswith(MEDIA_EXTS):
            route.abort()
            return
        route.continue_()

    page.route("**/*", route_handler)


# === ОСНОВНАЯ ЛОГИКА ===

def check_upwork():
    seen_list = load_state()
    seen_set = set(seen_list)
    queued = set()
    candidates = []
    blocked = 0

    # Проверка доступности ntfy до скрапинга
    try:
        base = NTFY_URL.rsplit("/", 1)[0]
        requests.get(f"{base}/v1/health", timeout=5)
        log(f"ntfy health OK ({base})")
    except requests.RequestException as e:
        log(f"⚠️ ntfy unreachable: {e} — jobs will be retried next cycle")

    log(f"Cycle feeds: {[label for label, _ in FEEDS]}")

    with sync_playwright() as p:
        # Не задаем кастомный UA/viewport — patchright должен выглядеть как обычный Chrome
        ctx = p.chromium.launch_persistent_context(
            PROFILE_DIR, channel="chrome", headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        setup_stealth_route(page)

        # Иногда «гуляем» по сайту перед парсингом
        if random.random() < 0.3:
            log("Browsing around to look human...")
            browse_around(page)
            human_delay(3.0, 8.0)

        for i, (label, url) in enumerate(FEEDS):
            if i:
                human_delay(15, 40)
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=45000)

                # Имитируем, что человек читает страницу
                human_delay(2.0, 4.0)
                simulate_human_activity(page)

                if is_login_page(page):
                    log(f"[{label}] 🔑 session expired (login page) — re-login needed")
                    dump_debug(page, label)
                    blocked += 1
                    continue

                ch = challenge_state(page)
                if ch == "js":
                    log(f"[{label}] JS challenge, waiting for auto-pass...")
                    if not wait_js_challenge(page):
                        ch = "hard"
                if ch == "hard":
                    log(f"[{label}] ⛔ hard block")
                    dump_debug(page, label)
                    blocked += 1
                    continue

                try:
                    page.wait_for_selector(JOB_SELECTOR, timeout=30000)
                except PWTimeout:
                    log(f"[{label}] ⏱ no job links (empty feed?)")
                    dump_debug(page, label)
                    continue

                # Человек прокручивает список вакансий
                for _ in range(random.randint(2, 5)):
                    random_scroll(page)
                    human_delay(1.0, 3.0)

                links = page.query_selector_all(JOB_SELECTOR)
                found = 0
                parsed = 0
                for link in links:
                    href = link.get_attribute("href") or ""
                    title = " ".join((link.inner_text() or "").strip().split("\n")[0].split())
                    if len(title) < 15:
                        continue
                    m = JOB_ID_RE.search(href)
                    jid = m.group(0) if m else href.split("/")[-1].split("?")[0]
                    if not jid:
                        continue
                    parsed += 1
                    if jid in seen_set or jid in queued:
                        continue
                    queued.add(jid)
                    full = href if href.startswith("http") else "https://www.upwork.com" + href
                    candidates.append({"id": jid, "title": title, "url": full, "feed": label})
                    found += 1

                    # Иногда «кликаем» по вакансии (без перехода)
                    if random.random() < 0.1:
                        random_mouse_movement(page)
                        human_delay(0.3, 0.8)

                log(f"[{label}] checked: {len(links)} links, {parsed} jobs, {found} new")
            except Exception as e:
                log(f"[{label}] error: {e}")
                dump_debug(page, label)
        ctx.close()

    if blocked == len(FEEDS):
        maybe_alert_blocked()

    # Помечаем seen ТОЛЬКО успешно доставленные; лимит пушей за цикл
    delivered = 0
    for j in candidates:
        if delivered >= MAX_PER_CYCLE:
            log(f"Per-cycle cap reached ({MAX_PER_CYCLE}); remaining {len(candidates) - delivered} deferred")
            break
        if send_ntfy(f"🚀 New Job ({FEED_LABEL.get(j['feed'], j['feed'])})",
                     f"{j['title']}\n\n{j['url']}",
                     tag=f"briefcase,{j['feed']}", click=j["url"]):
            seen_list.append(j["id"])
            seen_set.add(j["id"])
            delivered += 1
        else:
            break  # ntfy недоступен — ретрай в следующем цикле
    save_state(seen_list)
    log(f"Done: {delivered}/{len(candidates)} delivered")


if __name__ == "__main__":
    check_upwork()

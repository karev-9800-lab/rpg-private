import os
import glob
import time
from patchright.sync_api import sync_playwright

PROFILE_DIR = "/app/profile"

# Снимаем stale-локи Chrome
for f in glob.glob(f"{PROFILE_DIR}/Singleton*"):
    try:
        os.remove(f)
    except OSError:
        pass

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        PROFILE_DIR, channel="chrome", headless=False,
        args=["--no-sandbox", "--disable-dev-shm-usage"],
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()

    # Инструкции ДО навигации — noVNC можно открывать сразу
    print(">>> Открой http://192.168.1.35:6080/vnc.html <<<", flush=True)
    print(">>> Пройди капчу, залогинься, открой поиск вакансий <<<", flush=True)
    print(">>> Затем Ctrl+C здесь. Профиль сохраняется автоматически. <<<", flush=True)

    # Навигация не фатальна: при таймауте сессия живет, рулишь вручную через noVNC
    try:
            page.goto("https://www.upwork.com/nx/s/find-work/best-matches",
              wait_until="domcontentloaded", timeout=60000)
    except Exception as e:
        print(f">>> goto не догрузился (не страшно, продолжай в noVNC): {e}", flush=True)

    try:
        time.sleep(900)  # 15 минут на логин
    except KeyboardInterrupt:
        pass
    ctx.close()

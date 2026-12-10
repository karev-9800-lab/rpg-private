import os
import requests
import json
import re
import time
import sseclient
import urllib3
from urllib.parse import urlparse, urlunparse

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ==========================================
# НАСТРОЙКИ
# ==========================================
NTFY_URL = os.getenv("NTFY_URL", "https://rpg_ntfy:2586")
NTFY_REQUEST_TOPIC = os.getenv("NTFY_REQUEST_TOPIC", "playlist-requests")
NTFY_RESPONSE_TOPIC = os.getenv("NTFY_RESPONSE_TOPIC", "playlist-results")
NTFY_TOKEN = os.getenv("NTFY_TOKEN", "")

NAVIDROME_URL = os.getenv("NAVIDROME_URL", "http://navidrome:4533/navi")
NAVIDROME_USERNAME = os.getenv("NAVIDROME_USERNAME", "")
NAVIDROME_PASSWORD = os.getenv("NAVIDROME_PASSWORD", "")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

MUSIC_DIR = os.getenv("MUSIC_DIR", "/music")
PLAYLISTS_DIR = os.path.join(MUSIC_DIR, "playlists")

# ==========================================
# NAVIDROME
# ==========================================
def get_navidrome_base_urls():
    urls = []
    parsed = urlparse(NAVIDROME_URL)
    urls.append(NAVIDROME_URL.rstrip('/'))
    path_parts = parsed.path.rstrip('/').split('/')
    if path_parts and path_parts[-1] == 'navi':
        new_path = '/'.join(path_parts[:-1])
        urls.append(urlunparse(parsed._replace(path=new_path)).rstrip('/'))
    if parsed.path and parsed.path != '/':
        urls.append(urlunparse(parsed._replace(path='')).rstrip('/'))
    return list(dict.fromkeys(urls))

def get_navidrome_auth_token():
    for base in get_navidrome_base_urls():
        try:
            response = requests.post(f"{base}/auth/login", json={
                "username": NAVIDROME_USERNAME, "password": NAVIDROME_PASSWORD
            }, timeout=10)
            if response.status_code == 200:
                return response.json().get("token"), base
        except Exception:
            continue
    return None, None

def get_all_tracks():
    token, base_url = get_navidrome_auth_token()
    if not token:
        print("❌ Ошибка авторизации в Navidrome")
        return []

    headers = {"x-nd-authorization": f"Bearer {token}", "Content-Type": "application/json"}
    print("📊 Получаем список всех треков из Navidrome...")

    try:
        response = requests.get(f"{base_url}/api/song", headers=headers, params={"_end": "10000"}, timeout=60)
        response.raise_for_status()
        tracks = response.json()
        print(f"   ✓ Получено {len(tracks)} треков")
        return tracks
    except Exception as e:
        print(f"❌ Ошибка получения треков: {e}")
        return []

# ==========================================
# ИИ ДЛЯ КЛЮЧЕВЫХ СЛОВ (гибридная стратегия)
# ==========================================
def get_keywords_from_ai(query):
    print(f"🧠 Спрашиваем у ИИ жанры для запроса: '{query}'")

    prompt = f"""User wants a playlist with this vibe: "{query}".
Return ONLY a JSON array of 3 to 5 music genres or style keywords (in English or Russian) that match this vibe.
Example: ["J-Pop", "K-Pop", "City Pop", "Anime"] or ["Post-rock", "Ambient", "Instrumental"]
Do not add any explanations."""

    try:
        print(f"⏳ Отправляем запрос в Ollama: {OLLAMA_URL}")
        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_ctx": 512,
                "num_predict": 64
            }
        }, timeout=(5, 600))

        response.raise_for_status()
        raw_response = response.json()["response"]
        clean_response = re.sub(r'^```json\s*|\s*```$', '', raw_response).strip()

        keywords = json.loads(clean_response)
        if isinstance(keywords, list):
            print(f"   ✓ ИИ предложил жанры: {keywords}")
            return [k.lower() for k in keywords if isinstance(k, str)]
        return []
    except requests.exceptions.ConnectionError:
        print(f"❌ Не удалось подключиться к Ollama ({OLLAMA_URL}). Проверьте IP в .env")
        return []
    except requests.exceptions.Timeout:
        print("❌ Ollama не ответил за 90 секунд. Сервер перегружен.")
        return []
    except Exception as e:
        print(f"❌ Ошибка ИИ: {e}")
        return []

def filter_tracks_by_keywords(tracks, keywords):
    print(f"🔍 Фильтруем {len(tracks)} треков по ключевым словам...")
    matched_tracks = []

    for track in tracks:
        artist = str(track.get("artist", "")).lower()
        genre = str(track.get("genre", "")).lower()
        title = str(track.get("title", "")).lower()

        for kw in keywords:
            if kw in genre or kw in artist or kw in title:
                matched_tracks.append(track)
                break

    print(f"   ✓ Найдено {len(matched_tracks)} подходящих треков")
    return matched_tracks

# ==========================================
# СОЗДАНИЕ ПЛЕЙЛИСТА
# ==========================================
def create_playlist(selected_tracks, playlist_name):
    os.makedirs(PLAYLISTS_DIR, exist_ok=True)
    if not selected_tracks:
        return None

    safe_name = re.sub(r'[^\w\s-]', '', playlist_name).strip()
    safe_name = re.sub(r'[-\s]+', '_', safe_name)
    if not safe_name:
        safe_name = "ai_playlist"

    m3u_path = os.path.join(PLAYLISTS_DIR, f"{safe_name}.m3u")

    unique_tracks = {}
    for track in selected_tracks:
        path = track.get("path", "")
        if path and path not in unique_tracks:
            unique_tracks[path] = track

    with open(m3u_path, 'w', encoding='utf-8') as f:
        f.write("#EXTM3U\n")
        for path, track in unique_tracks.items():
            artist = track.get("artist", "Unknown")
            title = track.get("title", "Unknown")

            # Пути относительно MUSIC_DIR (без ../)
            if path.startswith(MUSIC_DIR + "/"):
                rel_path = path[len(MUSIC_DIR) + 1:]
            elif path.startswith(MUSIC_DIR):
                rel_path = path[len(MUSIC_DIR):]
            else:
                rel_path = os.path.basename(path)

            if rel_path:
                f.write(f"#EXTINF:-1,{artist} - {title}\n")
                f.write(f"{rel_path}\n")

    return {
        "name": playlist_name,
        "file": f"{safe_name}.m3u",
        "track_count": len(unique_tracks),
        "artists": list(set(t.get("artist") for t in unique_tracks.values()))[:5]
    }

# ==========================================
# NTFY
# ==========================================
def send_ntfy_response(response_text):
    url = f"{NTFY_URL}/{NTFY_RESPONSE_TOPIC}"
    headers = {"Title": "Playlist Created", "Content-Type": "text/plain; charset=utf-8"}
    if NTFY_TOKEN:
        headers["Authorization"] = f"Bearer {NTFY_TOKEN}"

    try:
        requests.post(url, headers=headers, data=response_text, timeout=10, verify=False)
        print(f"   ✅ Ответ отправлен в {NTFY_RESPONSE_TOPIC}")
    except Exception as e:
        print(f"   ❌ Ошибка отправки ответа: {e}")

def process_request(raw_message):
    print(f"\n{'='*60}")
    try:
        payload = json.loads(raw_message)
        query = payload.get("message", raw_message)
    except json.JSONDecodeError:
        query = raw_message

    print(f"🎯 Извлеченный запрос: '{query}'")
    print(f"{'='*60}")

    tracks = get_all_tracks()
    if not tracks:
        send_ntfy_response("❌ Ошибка: не удалось получить список треков из Navidrome")
        return

    keywords = get_keywords_from_ai(query)
    if not keywords:
        send_ntfy_response(f"❌ ИИ не ответил или не смог определить жанры для: '{query}'.\n\n⚠️ Проверьте, что Ollama доступен по адресу из .env. Выполните на хосте: curl http://localhost:11434/api/tags")
        return

    selected_tracks = filter_tracks_by_keywords(tracks, keywords)

    if not selected_tracks:
        send_ntfy_response(f"❌ По жанрам ({', '.join(keywords)}) треков в библиотеке не найдено.\n\n💡 Попробуйте запросы: 'рок', 'метал', 'электроника', 'джаз', 'саундтрек'.")
        return

    result = create_playlist(selected_tracks, query)
    if not result or result['track_count'] == 0:
        send_ntfy_response("❌ Ошибка создания файла плейлиста.")
        return

    response_text = f"""✅ Готово! "{result['name']}"
📊 {result['track_count']} треков
🏷️ Жанры: {', '.join(keywords)}
🎤 Исполнители: {', '.join(result['artists'])}
💾 Файл: {result['file']}

⚠️ Запустите сканирование в Navidrome (Настройки → Сканировать), чтобы увидеть плейлист."""

    send_ntfy_response(response_text)
    print(f"\n{response_text}")

# ==========================================
# MAIN LOOP
# ==========================================
def listen_ntfy():
    url = f"{NTFY_URL}/{NTFY_REQUEST_TOPIC}/sse"
    headers = {"Authorization": f"Bearer {NTFY_TOKEN}"} if NTFY_TOKEN else {}

    print(f"🎧 Слушаю ntfy топик: {NTFY_REQUEST_TOPIC}")
    print(f"   URL: {url}")
    print(f"   Ответы будут в: {NTFY_RESPONSE_TOPIC}")
    print("⏳ Ожидание сообщений...\n")

    while True:
        try:
            response = requests.get(url, headers=headers, stream=True, timeout=None, verify=False)
            response.raise_for_status()
            client = sseclient.SSEClient(response)
            for event in client.events():
                if event.event == "message" and event.data:
                    process_request(event.data)
        except requests.exceptions.ConnectionError:
            print("⚠️ Соединение потеряно, переподключение через 5 секунд...")
            time.sleep(5)
        except Exception as e:
            print(f" Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    if not all([NAVIDROME_USERNAME, NAVIDROME_PASSWORD]):
        print("❌ Проверьте переменные окружения")
        exit(1)
    listen_ntfy()

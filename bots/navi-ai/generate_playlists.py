import os
import requests
import json
import re
import time
from urllib.parse import urlparse, urlunparse
from collections import defaultdict

# ==========================================
# НАСТРОЙКИ
# ==========================================
NAVIDROME_URL = os.getenv("NAVIDROME_URL", "http://navidrome:4533/navi")
NAVIDROME_USERNAME = os.getenv("NAVIDROME_USERNAME", "")
NAVIDROME_PASSWORD = os.getenv("NAVIDROME_PASSWORD", "")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
MUSIC_DIR = os.getenv("MUSIC_DIR", "/music")
PLAYLISTS_DIR = os.path.join(MUSIC_DIR, "playlists")

# Разбиваем на 2 группы, чтобы не перегружать Ollama
ACTIVE_CATEGORIES = ["Путешествие", "Уборка", "Спорт"]
CALM_CATEGORIES = ["Утро", "Спокойное"]
MIN_RATING = 3.0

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
                token = response.json().get("token")
                if token:
                    return token, base
        except requests.exceptions.RequestException:
            continue
    return None, None

def get_top_rated_artists():
    print("📊 Получаем топ исполнителей из Navidrome...")
    token, base_url = get_navidrome_auth_token()
    if not token:
        print("❌ Ошибка авторизации в Navidrome")
        return {}
    
    headers = {"x-nd-authorization": f"Bearer {token}", "Content-Type": "application/json"}
    try:
        response = requests.get(f"{base_url}/api/song", headers=headers, params={
            "_sort": "rating", "_order": "DESC", "_end": "2000"
        }, timeout=30)
        response.raise_for_status()
        
        artist_ratings = defaultdict(list)
        for song in response.json():
            rating = float(song.get("rating", 0))
            if rating >= MIN_RATING:
                artist_ratings[song.get("artist", "Unknown")].append(rating)
        
        sorted_artists = sorted(
            [(artist, sum(r)/len(r)) for artist, r in artist_ratings.items() if (sum(r)/len(r)) >= MIN_RATING],
            key=lambda x: x[1], reverse=True
        )[:20]  # Уменьшили с 60 до 20
        
        print(f"   ✓ Найдено {len(sorted_artists)} исполнителей с рейтингом >= {MIN_RATING}")
        return dict(sorted_artists)
    except Exception as e:
        print(f"❌ Ошибка получения данных: {e}")
        return {}

# ==========================================
# OLLAMA (оптимизированный)
# ==========================================
def categorize_artists_with_ai(artists_dict, categories, batch_name):
    artists_list = list(artists_dict.keys())[:15]  # Берем только топ-15
    print(f"🧠 [{batch_name}] Запрашиваем категоризацию {len(artists_list)} исполнителей для {len(categories)} плейлистов...")
    
    prompt = f"""Categorize these artists into playlists: {categories}.
An artist can be in multiple playlists. If doesn't fit, omit.
Artists: {artists_list}

Return ONLY valid JSON. Keys = exact playlist names, values = arrays of artist names.
Example: {{"Спорт": ["Artist A"], "Спокойное": ["Artist B"]}}"""
    
    max_retries = 2
    for attempt in range(max_retries):
        try:
            response = requests.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": "json",
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_ctx": 2048,      # Уменьшили контекст
                    "num_predict": 512    # Ограничили длину
                }
            }, timeout=120)  # Уменьшили таймаут
            response.raise_for_status()
            
            result = response.json()["response"]
            result = re.sub(r'^```json\s*|\s*```$', '', result).strip()
            
            parsed = json.loads(result)
            if isinstance(parsed, dict):
                return {k: v for k, v in parsed.items() if k in categories and isinstance(v, list)}
            return {}
            
        except requests.exceptions.Timeout:
            print(f"   ⚠️ Попытка {attempt+1}/{max_retries}: Превышено время ожидания")
            if attempt < max_retries - 1:
                print("   ⏳ Ждем 5 секунд перед повторной попыткой...")
                time.sleep(5)
            else:
                print("   ❌ Ollama не отвечает. Пропускаем эту группу.")
                return {}
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            return {}

def generate_m3u_files(categorized_artists):
    print("📂 Создание .m3u плейлистов...")
    os.makedirs(PLAYLISTS_DIR, exist_ok=True)
    
    artists_lower_map = {artist.lower(): artist for artist in categorized_artists.keys()}
    
    for category, artists in categorized_artists.items():
        print(f"   🎧 {category} ({len(artists)} исполнителей)")
        m3u_path = os.path.join(PLAYLISTS_DIR, f"{category}.m3u")
        
        tracks_found = 0
        with open(m3u_path, 'w', encoding='utf-8') as f:
            f.write("#EXTM3U\n")
            
            for root, dirs, files in os.walk(MUSIC_DIR, followlinks=False):
                for file in files:
                    if file.lower().endswith(('.mp3', '.flac', '.m4a', '.ogg', '.wav')):
                        rel_path = os.path.relpath(root, MUSIC_DIR)
                        path_parts = rel_path.split(os.sep)
                        folder_artist = path_parts[0].lower() if path_parts else ""
                        
                        if folder_artist in artists_lower_map:
                            original_artist_name = artists_lower_map[folder_artist]
                            if original_artist_name in artists:
                                file_rel_path = os.path.relpath(os.path.join(root, file), MUSIC_DIR)
                                f.write(f"#EXTINF:-1,{original_artist_name} - {file}\n")
                                f.write(f"{file_rel_path}\n")
                                tracks_found += 1
        
        print(f"      ✅ {category}.m3u ({tracks_found} треков)")

# ==========================================
# MAIN
# ==========================================
if __name__ == "__main__":
    if not all([NAVIDROME_USERNAME, NAVIDROME_PASSWORD]):
        print("❌ Проверьте переменные окружения NAVIDROME_USERNAME и NAVIDROME_PASSWORD")
        exit(1)
        
    print("="*60)
    top_artists = get_top_rated_artists()
    if not top_artists:
        print("❌ Не удалось получить исполнителей из Navidrome")
        exit(1)
    
    all_categorized = {}
    
    # Этап 1: Активные плейлисты
    print("\n" + "="*60)
    print("🏃 ЭТАП 1: Активные плейлисты")
    print("="*60)
    active_categorized = categorize_artists_with_ai(top_artists, ACTIVE_CATEGORIES, "Активные")
    all_categorized.update(active_categorized)
    
    # Пауза между запросами, чтобы дать Ollama "остыть"
    print("\n⏳ Пауза 3 секунды перед следующим запросом...")
    time.sleep(3)
    
    # Этап 2: Спокойные плейлисты
    print("\n" + "="*60)
    print("🌙 ЭТАП 2: Спокойные плейлисты")
    print("="*60)
    calm_categorized = categorize_artists_with_ai(top_artists, CALM_CATEGORIES, "Спокойные")
    all_categorized.update(calm_categorized)
    
    if not all_categorized:
        print("❌ Ollama не вернул корректную категоризацию")
        exit(1)
        
    print("\n📋 Результат категоризации:")
    for cat, artists in all_categorized.items():
        print(f"   {cat}: {', '.join(artists[:5])}{'...' if len(artists)>5 else ''}")
    
    print("\n" + "="*60)
    generate_m3u_files(all_categorized)
    print("="*60)
    print("🎉 Готово! Navidrome подхватит плейлисты при следующем обновлении библиотеки.")

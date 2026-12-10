import os
import requests
import json
import re
from urllib.parse import urlparse, urlunparse
from collections import defaultdict

# ==========================================
# НАСТРОЙКИ
# ==========================================
LIDARR_URL = os.getenv("LIDARR_URL", "http://lidarr:8686")
LIDARR_API_KEY = os.getenv("LIDARR_API_KEY", "")
NAVIDROME_URL = os.getenv("NAVIDROME_URL", "http://navidrome:4533/navi")
NAVIDROME_USERNAME = os.getenv("NAVIDROME_USERNAME", "")
NAVIDROME_PASSWORD = os.getenv("NAVIDROME_PASSWORD", "")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
MUSIC_ROOT_PATH = os.getenv("MUSIC_ROOT_PATH", "/music")
NUM_RECOMMENDATIONS = 10
MIN_RATING = 3.0

HEADERS_LIDARR = {
    "X-Api-Key": LIDARR_API_KEY,
    "Content-Type": "application/json"
}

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
    print("🔐 Аутентификация в Navidrome...")
    for base in get_navidrome_base_urls():
        try:
            response = requests.post(f"{base}/auth/login", json={
                "username": NAVIDROME_USERNAME, "password": NAVIDROME_PASSWORD
            }, timeout=10)
            if response.status_code == 200:
                token = response.json().get("token")
                if token:
                    print(f"   ✓ Успешно: {base}/auth/login")
                    return token, base
        except requests.exceptions.RequestException:
            continue
    print("❌ Не удалось авторизоваться")
    return None, None

def get_favorites_from_navidrome(token, base_url):
    headers = {"x-nd-authorization": f"Bearer {token}", "Content-Type": "application/json"}
    print("⭐ Получаем избранные треки из Navidrome...")

    try:
        response = requests.get(f"{base_url}/api/song", headers=headers, params={
            "_sort": "starred_at", "_order": "DESC", "_end": "2000"
        }, timeout=30)
        response.raise_for_status()

        songs = response.json()
        starred_songs = [s for s in songs if s.get("starred")]
        print(f"   ✓ Найдено избранных треков: {len(starred_songs)}")

        if not starred_songs:
            print("   ⚠️ Нет избранных треков")
            return {}

        artist_favorites = defaultdict(int)
        for song in starred_songs:
            artist_favorites[song.get("artist", "Unknown")] += 1

        sorted_artists = sorted(artist_favorites.items(), key=lambda x: x[1], reverse=True)
        print("   Топ-5 исполнителей по избранному:")
        for artist, count in sorted_artists[:5]:
            print(f"      {artist}: {count} избранных треков")

        return dict(sorted_artists[:50])
    except Exception as e:
        print(f"❌ Ошибка получения избранных: {e}")
        return {}

def get_rated_artists_from_navidrome(token, base_url):
    headers = {"x-nd-authorization": f"Bearer {token}", "Content-Type": "application/json"}
    print("📊 Получаем исполнителей с высоким рейтингом...")

    try:
        response = requests.get(f"{base_url}/api/song", headers=headers, params={
            "_sort": "rating", "_order": "DESC", "_end": "5000"
        }, timeout=30)
        response.raise_for_status()

        artist_ratings = defaultdict(list)
        for song in response.json():
            rating = float(song.get("rating", 0))
            if rating >= MIN_RATING:
                artist_ratings[song.get("artist", "Unknown")].append(rating)

        good_artists = {
            artist: {"avg": sum(r)/len(r), "count": len(r)}
            for artist, r in artist_ratings.items() if (sum(r)/len(r)) >= MIN_RATING
        }

        sorted_artists = sorted(good_artists.items(), key=lambda x: x[1]["avg"], reverse=True)
        print(f"   ✓ Найдено исполнителей с рейтингом >= {MIN_RATING}: {len(good_artists)}")

        return {artist: data["avg"] for artist, data in sorted_artists[:50]}
    except Exception as e:
        print(f"❌ Ошибка получения рейтингов: {e}")
        return {}

def combine_artist_sources(favorites, rated):
    combined = {}
    for artist, count in favorites.items():
        combined[artist] = count * 2.0
    for artist, avg_rating in rated.items():
        if artist in combined:
            combined[artist] += avg_rating
        else:
            combined[artist] = avg_rating

    sorted_artists = sorted(combined.items(), key=lambda x: x[1], reverse=True)

    print(f"\n🎯 Итоговый список топ-исполнителей: {len(sorted_artists)}")
    print("   Топ-5:")
    for artist, weight in sorted_artists[:5]:
        sources = []
        if artist in favorites:
            sources.append(f"{favorites[artist]} избранных")
        if artist in rated:
            sources.append(f"рейтинг {rated[artist]:.1f}")
        print(f"      {artist}: {', '.join(sources)}")

    return dict(sorted_artists[:50])

# ==========================================
# LIDARR
# ==========================================
def get_current_artists_from_lidarr():
    response = requests.get(f"{LIDARR_URL}/api/v1/artist", headers=HEADERS_LIDARR)
    response.raise_for_status()
    return {a["artistName"].lower(): a["artistName"] for a in response.json()}

def is_name_similar(name1, name2, threshold=0.6):
    n1, n2 = name1.lower().strip(), name2.lower().strip()
    if n1 == n2 or n1 in n2 or n2 in n1:
        return True
    w1, w2 = set(n1.split()), set(n2.split())
    return len(w1 & w2) / max(len(w1), len(w2)) >= threshold if w1 and w2 else False

def add_artist_to_lidarr(artist_name, existing_artists_lower):
    if artist_name.lower() in existing_artists_lower:
        real_name = existing_artists_lower[artist_name.lower()]
        print(f"️ '{real_name}' уже есть в библиотеке.")
        return False

    search_url = f"{LIDARR_URL}/api/v1/artist/lookup?term={requests.utils.quote(artist_name)}"
    print(f"🔍 Ищу '{artist_name}'...")

    try:
        candidates = requests.get(search_url, headers=HEADERS_LIDARR, timeout=10).json()
        if not candidates:
            print(f"   ❌ Не найден в MusicBrainz.")
            return False

        best_match = next((c for c in candidates[:5] if is_name_similar(artist_name, c.get("artistName", ""))), None)
        if not best_match:
            print(f"   ❌ Не найдено точного совпадения.")
            return False

        print(f"   ✓ Найден: {best_match.get('artistName')}")

        add_payload = {
            "artistName": best_match.get("artistName"),
            "foreignArtistId": best_match.get("foreignArtistId"),
            "rootFolderPath": MUSIC_ROOT_PATH,
            "qualityProfileId": int(os.getenv("QUALITY_PROFILE_ID", 1)),
            "metadataProfileId": int(os.getenv("METADATA_PROFILE_ID", 1)),
            "monitor": "all",
            "tags": [],
            "addOptions": {"searchForMissingAlbums": True}
        }

        add_resp = requests.post(f"{LIDARR_URL}/api/v1/artist", headers=HEADERS_LIDARR, json=add_payload)

        if add_resp.status_code in [200, 201, 202]:
            print(f"   ✅ Добавлен в Lidarr!")
            return True
        elif add_resp.status_code == 400:
            error_data = add_resp.json()
            if any(err.get("errorCode") == "ArtistExistsValidator" for err in error_data):
                print(f"   ⏭️ Уже существует в Lidarr.")
                return False

        print(f"   ⚠️ Ошибка {add_resp.status_code}: {add_resp.text[:100]}")
        return False
    except Exception as e:
        print(f"   ❌ Ошибка сети: {e}")
        return False

# ==========================================
# OLLAMA
# ==========================================
def ask_ollama(combined_artists, existing_artists_lower):
    top_artists = list(combined_artists.keys())[:50]

    prompt = f"""You are a music expert. These are my ABSOLUTE FAVORITE artists (sorted by preference): {top_artists}.

Recommend exactly {NUM_RECOMMENDATIONS} NEW artists that are SIMILAR to my favorites but NOT in this list.
IMPORTANT: Only recommend REAL, EXISTING artists that can be found on MusicBrainz. Do not invent names.
Focus on genres: industrial metal, metalcore, post-hardcore, pop-punk, electronic rock, synthwave, alternative metal.

Return ONLY a valid JSON array of strings. Example: ["Artist One", "Artist Two"]"""

    try:
        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL, "prompt": prompt, "format": "json", "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": 1024}
        }, timeout=180)
        response.raise_for_status()
        result = response.json()["response"]
        result = re.sub(r'^```json\s*|\s*```$', '', result).strip()

        parsed = json.loads(result)
        recs = parsed if isinstance(parsed, list) else []
        if isinstance(parsed, dict):
            recs = next((v for v in parsed.values() if isinstance(v, list)), [])

        seen = set()
        return [a for a in recs if a and a not in seen and not seen.add(a)]
    except Exception as e:
        print(f"❌ Ошибка Ollama: {e}")
        return []

# ==========================================
# MAIN
# ==========================================
if __name__ == "__main__":
    if not all([LIDARR_API_KEY, NAVIDROME_USERNAME, NAVIDROME_PASSWORD]):
        print("❌ Проверьте переменные окружения")
        exit(1)

    print("="*60)
    print(" АНАЛИЗ МУЗЫКАЛЬНЫХ ПРЕДПОЧТЕНИЙ")
    print("="*60)

    token, base_url = get_navidrome_auth_token()
    if not token:
        print("❌ Не удалось авторизоваться в Navidrome")
        exit(1)

    favorites = get_favorites_from_navidrome(token, base_url)
    rated = get_rated_artists_from_navidrome(token, base_url)

    if not favorites and not rated:
        print("❌ Нет ни избранных, ни рейтинговых исполнителей")
        exit(1)

    combined = combine_artist_sources(favorites, rated)

    print("\n🎵 Проверка библиотеки Lidarr...")
    existing_lower = get_current_artists_from_lidarr()
    print(f"   Всего в библиотеке: {len(existing_lower)}")

    print(f"\n🧠 Запрос {NUM_RECOMMENDATIONS} рекомендаций у Ollama...")
    recommendations = ask_ollama(combined, existing_lower)
    print(f"   Получено: {len(recommendations)}\n   {recommendations}\n")

    print("🚀 Добавление в Lidarr...")
    print("-" * 60)
    added = sum(1 for artist in recommendations if add_artist_to_lidarr(artist, existing_lower))

    print("="*60)
    print(f"📊 ИТОГО: Успешно добавлено {added} из {len(recommendations)} новых исполнителей.")
    print("="*60)

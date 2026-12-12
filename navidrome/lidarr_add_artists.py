#!/usr/bin/env python3

import time
from pathlib import Path
import requests

# =========================
# Настройки Lidarr
# =========================

LIDARR_URL = "http://localhost:8686" # Укажи свой адрес Lidarr
API_KEY = "c9474c4f7a37492aa0f33027921323c1"

QUALITY_PROFILE_ID = 1
METADATA_PROFILE_ID = 1
ROOT_FOLDER = "/music"

ARTISTS_FILE = "recommended_artists.txt"

# Режим теста. True - только поиск без добавления.
DRY_RUN = False

MONITORED = True
SEARCH_FOR_MISSING_ALBUMS = False

# Увеличил задержку до 2.5 секунд, чтобы не получить бан от api.lidarr.audio
SLEEP_SECONDS = 2.5

# =========================
# Код
# =========================

headers = {
    "X-Api-Key": API_KEY,
}

def api_get(path, params=None, max_retries=3, backoff=15):
    """Функция GET с защитой от падений API (500/503 ошибки)"""
    url = f"{LIDARR_URL}/api/v1{path}"

    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)

            # Ошибки 5xx означают, что упал сам Lidarr или его прокси к api.lidarr.audio
            if response.status_code in (500, 502, 503, 504):
                wait_time = backoff * (attempt + 1)
                print(f"  ⚠️ Внутренняя ошибка API ({response.status_code}). Пауза {wait_time} сек...")
                time.sleep(wait_time)
                continue

            if response.status_code != 200:
                return None, f"HTTP {response.status_code}: {response.text[:100]}"

            return response.json(), None

        except requests.exceptions.RequestException as e:
            wait_time = backoff * (attempt + 1)
            print(f"  ⚠️ Ошибка соединения: {e}. Пауза {wait_time} сек...")
            time.sleep(wait_time)

    return None, "Не удалось получить ответ после нескольких попыток (API лежит)"


def api_post(path, payload):
    url = f"{LIDARR_URL}/api/v1{path}"
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        if response.status_code not in (200, 201):
            return None, f"HTTP {response.status_code}: {response.text[:100]}"
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def main():
    artists_file = Path(ARTISTS_FILE)

    if not artists_file.exists():
        raise SystemExit(f"Файл не найден: {ARTISTS_FILE}")

    lines = artists_file.read_text(encoding="utf-8").splitlines()

    print("Получение списка уже добавленных исполнителей...")
    existing_artists, err = api_get("/artist")
    if err:
        print(f"Не удалось получить список существующих: {err}")
        existing_artists = []

    existing_names = {
        artist.get("artistName", "").casefold()
        for artist in existing_artists
    }
    existing_foreign_ids = {
        artist.get("foreignArtistId")
        for artist in existing_artists
        if artist.get("foreignArtistId")
    }

    failed_artists = []
    found_artists = []

    total = len([l for l in lines if l.strip()])
    current = 0

    for raw_line in lines:
        name = raw_line.strip()
        if not name:
            continue

        current += 1
        print(f"\n[{current}/{total}] Обработка: {name}")

        if name.casefold() in existing_names:
            print(f" -> [SKIP] Уже есть в Lidarr.")
            continue

        data, error = api_get("/artist/lookup", {"term": name})

        if error:
            print(f" -> [FAIL] Ошибка поиска: {error}")
            failed_artists.append(name)
            continue

        if not data:
            print(f" -> [SKIP] Lidarr не нашёл (пустой ответ).")
            failed_artists.append(name)
            continue

        # Иногда API возвращает словарь вместо списка, приводим к списку
        if isinstance(data, dict):
            data = [data]

        candidate = data[0]
        foreign_artist_id = candidate.get("foreignArtistId")

        if not foreign_artist_id:
            print(f" -> [SKIP] Нет MusicBrainz ID.")
            failed_artists.append(name)
            continue

        if foreign_artist_id in existing_foreign_ids:
            print(f" -> [SKIP] Уже есть по ID.")
            continue

        payload = {
            "foreignArtistId": foreign_artist_id,
            "artistName": candidate.get("artistName") or name,
            "monitored": MONITORED,
            "qualityProfileId": QUALITY_PROFILE_ID,
            "metadataProfileId": METADATA_PROFILE_ID,
            "rootFolderPath": ROOT_FOLDER,
            "tags": [],
            "addOptions": {
                "monitor": "all",
                "searchForMissingAlbums": SEARCH_FOR_MISSING_ALBUMS,
            },
        }

        if DRY_RUN:
            print(f" -> [DRY RUN] Найден: {payload['artistName']} (ID: {foreign_artist_id})")
            found_artists.append(payload["artistName"])
            time.sleep(SLEEP_SECONDS)
            continue

        added, add_error = api_post("/artist", payload)

        if add_error:
            print(f" -> [FAIL] Ошибка добавления: {add_error}")
            failed_artists.append(name)
        elif added:
            added_name = added.get("artistName", payload["artistName"])
            added_foreign_id = added.get("foreignArtistId", foreign_artist_id)
            print(f" -> [ADDED] Успешно добавлен: {added_name}")
            existing_names.add(added_name.casefold())
            existing_foreign_ids.add(added_foreign_id)
            found_artists.append(added_name)
        else:
            failed_artists.append(name)

        time.sleep(SLEEP_SECONDS)

    print("\n" + "="*50)
    print("ИТОГ")
    print("="*50)
    print(f"Успешно обработано/найдено: {len(found_artists)}")
    print(f"Возникли проблемы с поиском: {len(failed_artists)}")

    if failed_artists:
        with open("failed_artists.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(failed_artists))
        print("Список проблемных исполнителей сохранен в failed_artists.txt")

    if DRY_RUN and found_artists:
        with open("dry_run_success.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(found_artists))
        print("Успешно найденные в DRY RUN сохранены в dry_run_success.txt")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_nsp.py — генератор правил smart playlists по карте жанров.

Что делает:
  1. Берёт genre-map.yaml (жанр -> плейлисты)
  2. Тянет реальные жанры из Navidrome (getGenres)
  3. Для каждого плейлиста собирает {"is": {"genre": ...}} только из реальных написаний
  4. Переписывает *.nsp (сохраняя sort/limit/comment)
  5. В режиме --apply: записывает, делает git commit, вызывает /startScan

Запуск:
  python generate_nsp.py              # dry-run, показать diff
  python generate_nsp.py --apply      # применить
  python generate_nsp.py --map ./genre-map.yaml
"""

import argparse
import difflib
import getpass
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("Нужен requests:  pip install requests")

# ----------------------- константы -----------------------
SALT = "gensp"
BEHAVIORAL = {"1favorite.nsp", "1last.nsp", "rand.nsp"}
DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"), "-")


# ----------------------- нормализация жанра -----------------------
def gkey(s):
    """Ключ группировки: регистр, дефисы, &, невидимые символы — всё схлопывается."""
    s = unicodedata.normalize("NFKC", s).translate(DASHES).casefold()
    s = s.replace("&", " and ")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", "", s, flags=re.UNICODE)


# ----------------------- Navidrome Subsonic -----------------------
class PrefixError(Exception): pass
class AuthError(Exception):   pass


def sub_call(host, base, user, pw, method, **extra):
    params = dict(u=user, t=hashlib.md5((pw + SALT).encode()).hexdigest(), s=SALT,
                  v="1.16.1", c="gensp", f="json", **extra)
    r = requests.get(f"{host}{base}/rest/{method}", params=params, timeout=60)
    if r.status_code == 404:
        raise PrefixError(base)
    r.raise_for_status()
    body = r.json()["subsonic-response"]
    if body.get("status") != "ok":
        e = body.get("error", {})
        raise AuthError(f"код {e.get('code')}: {e.get('message')}")
    return body


def detect_base(host, user, pw, forced=None):
    for b in ([forced] if forced is not None else ["/navi", ""]):
        try:
            sub_call(host, b, user, pw, "ping"); return b
        except PrefixError:
            continue
    sys.exit("Не найден рабочий префикс.")


def fetch_genres(host, user, pw, base):
    body = sub_call(host, base, user, pw, "getGenres")
    raw = body.get("genres", {}).get("genre", []) or []
    return {g["value"]: int(g.get("songCount", 0)) for g in raw if g.get("value")}


def trigger_scan(host, user, pw, base):
    try:
        body = sub_call(host, base, user, pw, "startScan")
        print(f"\nСкан запущен: {body['scanStatus']['count']} файлов в обработке")
        return True
    except AuthError as e:
        print(f"\nСкан не удался ({e}). Запусти скан вручную из UI Navidrome.")
        return False


# ----------------------- загрузка карты -----------------------
def load_map(path):
    """Поддержка YAML и JSON."""
    txt = Path(path).read_text(encoding="utf-8")
    try:
        import yaml
        return yaml.safe_load(txt)
    except ImportError:
        try:
            return json.loads(txt)
        except json.JSONDecodeError:
            sys.exit("Нужен PyYAML для .yaml карты:  pip install pyyaml")


def parse_map(cfg):
    """Возвращает:
      map: {canonical: {"playlists": [...], "aliases": [...]}}
      never_merge: [...]
      special: {...}
    """
    m, never, special = {}, [], cfg.get("special", {})
    for canon, body in (cfg.get("map") or {}).items():
        if isinstance(body, str):
            m[canon] = {"playlists": [], "aliases": [], "reason": body}
            continue
        pls = body.get("playlists", [])
        aliases = body.get("aliases", [])
        if isinstance(aliases, str):
            aliases = [aliases]
        m[canon] = {"playlists": list(pls), "aliases": list(aliases),
                    "reason": body.get("reason", "")}
    never = cfg.get("never_merge", [])
    return m, never, special


# ----------------------- построение правил -----------------------
def build_rules_for_playlist(plid, map_data, lib_genres):
    """Собирает список {"is": {"genre": X}} для данного плейлиста.
    X берётся ТОЛЬКО из реальных написаний библиотеки (lib_genres.keys())."""
    rules, used = [], set()
    for canon, info in map_data.items():
        if plid not in info["playlists"]:
            continue
        variants = [canon] + info["aliases"]
        # только те написания, которые реально есть в библиотеке
        live = [v for v in variants if v in lib_genres]
        for v in live:
            if v not in used:
                rules.append({"is": {"genre": v}})
                used.add(v)
    return rules, used


def build_special_meditation(spec, lib_genres):
    """Meditation: узкий набор жанров + lt bpm:80. Мусорные жанры убираем."""
    allowed = [g for g in spec.get("genres", []) if g in lib_genres]
    if not allowed:
        return None, f"нет ни одного живого жанра из {spec.get('genres')}"
    any_rules = [{"is": {"genre": g}} for g in allowed]
    bpm_cap = spec.get("bpm_cap", 80)
    return {"all": [{"any": any_rules}, {"lt": {"bpm": bpm_cap}}]}, None


def build_special_travel(spec, _):
    """Travel: только поведенческие правила (loved + rating>4)."""
    return {"all": spec.get("rules", [
        {"any": [{"gt": {"rating": 4}}, {"is": {"loved": True}}]}
    ])}, None


# ----------------------- чтение/запись .nsp -----------------------
def read_nsp(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e:
        print(f"  ! {path.name}: не удалось разобрать ({e})")
        return None


def merge_into(original, rules_block):
    """Берём из оригинала sort/limit/order/name/comment, заменяем only all/any."""
    out = {}
    for k in ("name", "comment", "sort", "order", "limit", "limitPercent",
              "offset", "refreshDelay"):
        if k in original:
            out[k] = original[k]
    out.update(rules_block)
    return out


def write_nsp(path, data):
    txt = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    path.write_text(txt, encoding="utf-8")


def show_diff(path, old_text, new_text):
    if old_text == new_text:
        return False
    diff = difflib.unified_diff(
        old_text.splitlines(keepends=True), new_text.splitlines(keepends=True),
        fromfile=f"a/{path.name}", tofile=f"b/{path.name}")
    sys.stdout.writelines(diff)
    return True


# ----------------------- git -----------------------
def git_commit(pldir, message):
    if not (pldir / ".git").is_dir():
        subprocess.run(["git", "-C", str(pldir), "init"], check=True, capture_output=True)
        # первый коммит — baseline
        subprocess.run(["git", "-C", str(pldir), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(pldir), "commit", "-m", "baseline: ручные правила до куратора"],
                       check=True)
    subprocess.run(["git", "-C", str(pldir), "add", "-A"], check=True)
    r = subprocess.run(["git", "-C", str(pldir), "status", "--porcelain"],
                       capture_output=True, text=True)
    if not r.stdout.strip():
        print("git: изменений нет, коммит не нужен")
        return
    subprocess.run(["git", "-C", str(pldir), "commit", "-m", message], check=True)
    print(f"git: commit OK")


# ----------------------- main -----------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="записать файлы, коммит, скан")
    ap.add_argument("--host", default=os.environ.get("ND_HOST", "http://127.0.0.1:4533"))
    ap.add_argument("--user", default=os.environ.get("ND_USER", "prrt"))
    ap.add_argument("--base", default=None)
    ap.add_argument("--map", default=os.environ.get("CURATOR_MAP", "./genre-map.yaml"))
    ap.add_argument("--playlists",
                    default="~/docker/nc/data/prrt/files/archive/Музыка/playlists")
    ap.add_argument("--no-scan", action="store_true", help="не дёргать /startScan")
    a = ap.parse_args()

    pldir = Path(a.playlists).expanduser()
    if not pldir.is_dir():
        sys.exit(f"Каталог плейлистов не найден: {pldir}")
    if not Path(a.map).exists():
        sys.exit(f"Карта не найдена: {a.map}")

    pw = os.environ.get("ND_PASSWORD") or getpass.getpass(f"Navidrome password for {a.user}: ")
    base = detect_base(a.host, a.user, pw, a.base)
    lib_genres = fetch_genres(a.host, a.user, pw, base)
    print(f"Библиотека: {len(lib_genres)} жанров, {sum(lib_genres.values())} треков с жанром")

    cfg = load_map(a.map)
    map_data, never_merge, special = parse_map(cfg)
    print(f"Карта: {len(map_data)} канонических жанров, "
          f"{sum(1 for i in map_data.values() if i['playlists'])} покрытых, "
          f"{len(never_merge)} запретов слияния")

    # группируем канонические жанры по плейлистам
    by_pl = defaultdict(set)
    for canon, info in map_data.items():
        for p in info["playlists"]:
            by_pl[f"{p}.nsp"].add(canon)

    changed_any = False
    for f in sorted(pldir.glob("*.nsp")):
        if f.name in BEHAVIORAL:
            print(f"[{f.name}] поведенческий, пропускаем")
            continue
        original = read_nsp(f)
        if original is None:
            continue

        if f.stem in special:
            spec = special[f.stem]
            if spec.get("mode") == "behavioral-only":
                rules_block, err = build_special_travel(spec, lib_genres)
            elif spec.get("mode") == "guarded-genres":
                rules_block, err = build_special_meditation(spec, lib_genres)
            else:
                print(f"[{f.name}] неизвестный режим special: {spec.get('mode')}")
                continue
            if err:
                print(f"[{f.name}] ! {err}")
                continue
            new_data = merge_into(original, rules_block)
            new_text = json.dumps(new_data, ensure_ascii=False, indent=2) + "\n"
            old_text = f.read_text(encoding="utf-8")
            changed_any |= show_diff(f, old_text, new_text)
            if a.apply:
                write_nsp(f, new_data)
            continue

        # обычный плейлист
        rules, used = build_rules_for_playlist(f.stem, map_data, lib_genres)
        if not rules:
            print(f"[{f.name}] нет канонических жанров в карте — пропускаем")
            continue
        new_data = merge_into(original, {"all": [{"any": rules}]})
        new_text = json.dumps(new_data, ensure_ascii=False, indent=2) + "\n"
        old_text = f.read_text(encoding="utf-8")
        changed = show_diff(f, old_text, new_text)
        if changed:
            print(f"[{f.name}] {len(rules)} жанровых правил")
            changed_any = True
            if a.apply:
                write_nsp(f, new_data)

    if not changed_any:
        print("\nИзменений нет.")
        return

    if not a.apply:
        print(f"\n{chr(9552)*60}")
        print("DRY-RUN: файлы не изменены.")
        print("Для применения:  python generate_nsp.py --apply")
        return

    # применяем
    git_commit(pldir, f"genre-map: обновление правил {Path(a.map).name}")
    if not a.no_scan:
        trigger_scan(a.host, a.user, pw, base)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
genre_audit.py — аудит жанров Navidrome (шаги 1-2 схемы) + сверка правил .nsp.

Что делает:
  1. Тянет реальный список жанров из Navidrome (Subsonic getGenres)
  2. Группирует варианты написания: регистр, дефисы, пробелы, &, невидимые символы
  3. Показывает жанры с невидимыми символами и русские жанры (риск регистра в LIKE)
  4. Сверяет правила .nsp с библиотекой: мёртвые правила, протечки contains,
     потери треков на кириллице
  5. Сохраняет genres.json (для генератора) и genre-audit.txt (отчёт)

Запуск:
  pip install requests
  ND_PASSWORD='пароль' python genre_audit.py
"""

import argparse
import getpass
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("Нужен requests:  pip install requests")

SALT = "genreaudit"
TOP = 40
NEG_OPS = {"notcontains", "isnot"}
OUT = []


def say(line=""):
    print(line)
    OUT.append(line)


class PrefixError(Exception):
    """404 — неверный префикс ND_BASEURL."""


class AuthError(Exception):
    """Subsonic вернул status=failed."""


# ----------------------------- Subsonic API -----------------------------
def call(host, base, user, pw, method, **extra):
    params = dict(u=user, t=hashlib.md5((pw + SALT).encode()).hexdigest(), s=SALT,
                  v="1.16.1", c="genre-audit", f="json", **extra)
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
            call(host, b, user, pw, "ping")
            say(f"Подключение OK: {host}{b or ''}  (пользователь {user})")
            return b
        except PrefixError:
            continue
    sys.exit("Не найден рабочий префикс. Проверь ND_BASEURL и доступность порта 4533.")


# --------------------------- нормализация жанров ---------------------------
DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"), "-")


def gkey(s):
    """Ключ группировки. ТОЛЬКО для склейки вариантов — в .nsp идёт оригинал."""
    s = unicodedata.normalize("NFKC", s).translate(DASHES).casefold()
    s = s.replace("&", " and ")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", "", s, flags=re.UNICODE)


def has_weird_chars(s):
    if s != s.strip():
        return True
    for c in s:
        if unicodedata.category(c) in ("Cf", "Zs", "Cc") and c != " ":
            return True
        if ord(c) > 127 and not c.isalnum() and c != "-":
            return True
    return False


# ------------------------- эмуляция SQLite LIKE -------------------------
def ascii_fold(s):
    """SQLite LIKE сворачивает регистр ТОЛЬКО для ASCII."""
    return "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in s)


def like_match(pattern, s):
    rx = "".join(".*" if c == "%" else "." if c == "_" else re.escape(c) for c in pattern)
    return re.fullmatch(rx, ascii_fold(s), flags=re.S) is not None


def rule_catches(op, value, genres):
    """Какие реальные жанры ловит правило. Для is — точное совпадение."""
    op = op.lower()
    if op in ("is", "eq"):
        return [g for g in genres if g == value]
    v = ascii_fold(value)
    pat = {"contains": f"%{v}%", "startswith": f"{v}%", "endswith": f"%{v}"}.get(op)
    return [g for g in genres if like_match(pat, g)] if pat else []


# ------------------------------ разбор .nsp ------------------------------
def walk_rules(node):
    if isinstance(node, list):
        for x in node:
            yield from walk_rules(x)
    elif isinstance(node, dict):
        for op, val in node.items():
            if op.lower() in ("all", "any", "and", "or") and isinstance(val, list):
                yield from walk_rules(val)
            elif isinstance(val, dict):
                for field, v in val.items():
                    yield op, field, v


def analyze_playlists(pldir, genres):
    files = sorted(Path(pldir).glob("*.nsp"))
    if not files:
        say(f"\n.nsp не найдены в {pldir} — пропускаю сверку")
        return
    say(f"\n{'=' * 70}\nПРАВИЛА .nsp ПРОТИВ РЕАЛЬНОЙ БИБЛИОТЕКИ  ({len(files)} файлов)\n{'=' * 70}")
    covered = set()
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8-sig"))
        except Exception as e:
            say(f"\n[{f.name}] ОШИБКА разбора JSON: {e}")
            continue
        rules = [(op, str(v)) for op, fld, v in walk_rules(data) if fld.lower() == "genre"]
        if not rules:
            say(f"\n[{f.name}] {data.get('name', '')} — жанровых правил нет (поведенческий), пропуск")
            continue
        pos = [(op, v) for op, v in rules if op.lower() not in NEG_OPS]
        neg = [(op, v) for op, v in rules if op.lower() in NEG_OPS]
        caught, problems = set(), []
        for op, v in pos:
            hit = rule_catches(op, v, genres)
            caught.update(hit)
            if not hit:
                problems.append(f"  ! мертво: {op} {v!r} — ни одного жанра не ловит")
                continue
            if op.lower() == "contains":
                exact = {g for g in hit if gkey(g) == gkey(v)}
                extra = sorted(set(hit) - exact, key=lambda g: -genres[g])
                if extra:
                    problems.append(f"  ! протечка: contains {v!r} ловит также "
                                    + " ".join(f"{g!r}({genres[g]})" for g in extra[:8]))
                uni = {g for g in genres if v.casefold() in g.casefold()}
                lost = sorted(uni - set(hit), key=lambda g: -genres[g])
                if lost:
                    problems.append(f"  ! кириллица: contains {v!r} НЕ ловит "
                                    + " ".join(f"{g!r}({genres[g]})" for g in lost[:8])
                                    + "  (LIKE сворачивает регистр только ASCII)")
        covered.update(caught)
        say(f"\n[{f.name}] {data.get('name', '')}")
        say(f"  правил: {len(pos)} | ловит жанров: {len(caught)} | "
            f"~треков: {sum(genres[g] for g in caught)}  (с двойным счётом мультижанров)")
        for op, v in neg:
            say(f"  исключение: {op} {v!r}")
        for p in problems:
            say(p)
        if not problems and not neg:
            say("  ok")

    uncovered = sorted(set(genres) - covered, key=lambda g: -genres[g])
    say(f"\n--- НЕ ПОКРЫТО НИ ОДНИМ ПЛЕЙЛИСТОМ: {len(uncovered)} жанров, "
        f"{sum(genres[g] for g in uncovered)} треков ---")
    for g in uncovered[:30]:
        say(f"  {genres[g]:6d}  {g!r}")


# ---------------------------------- main ----------------------------------
def main():
    ap = argparse.ArgumentParser(description="Аудит жанров Navidrome")
    ap.add_argument("--host", default=os.environ.get("ND_HOST", "http://127.0.0.1:4533"))
    ap.add_argument("--user", default=os.environ.get("ND_USER", "prrt"))
    ap.add_argument("--base", default=None,
                    help="префикс ND_BASEURL, напр. /navi (по умолчанию — автоопределение)")
    ap.add_argument("--playlists",
                    default="~/docker/nc/data/prrt/files/archive/Музыка/playlists")
    ap.add_argument("--no-playlists", action="store_true")
    ap.add_argument("--out", default=".", help="куда положить genres.json и genre-audit.txt")
    a = ap.parse_args()

    pw = os.environ.get("ND_PASSWORD") or getpass.getpass(f"Пароль Navidrome для {a.user}: ")

    try:
        base = detect_base(a.host, a.user, pw, a.base)
        body = call(a.host, base, a.user, pw, "getGenres")
    except AuthError as e:
        sys.exit(f"Авторизация не прошла ({e}). Проверь логин/пароль: user={a.user!r}")
    except requests.RequestException as e:
        sys.exit(f"Сеть/HTTP: {e}")

    raw = body.get("genres", {}).get("genre", []) or []
    genres = {g["value"]: int(g.get("songCount", 0)) for g in raw if g.get("value")}
    if not genres:
        sys.exit("Navidrome вернул пустой список жанров. Библиотека отсканирована?")

    groups = defaultdict(list)
    for g, c in genres.items():
        groups[gkey(g)].append((g, c))

    say(f"\nжанров всего: {len(genres)} | групп после склейки: {len(groups)} "
        f"| треков с жанром: {sum(genres.values())}")

    say("\n--- ВАРИАНТЫ НАПИСАНИЯ (склеятся автоматически) ---")
    dups = sorted(((k, v) for k, v in groups.items() if len(v) > 1),
                  key=lambda x: -sum(c for _, c in x[1]))
    for k, items in dups:
        say(f"  {k:20s} " + " | ".join(f"{n!r}:{c}" for n, c in items))
    if not dups:
        say("  нет")

    say(f"\n--- ТОП-{TOP} ПО ЧИСЛУ ТРЕКОВ ---")
    for g, c in sorted(genres.items(), key=lambda x: -x[1])[:TOP]:
        say(f"  {c:6d}  {g!r}")

    say("\n--- НЕВИДИМЫЕ СИМВОЛЫ / ПРОБЕЛЫ ПО КРАЯМ ---")
    bad = [g for g in genres if has_weird_chars(g)]
    for g in sorted(bad, key=lambda x: -genres[x]):
        say(f"  {g!r}  ({genres[g]} треков)")
    if not bad:
        say("  нет")

    say("\n--- РУССКИЕ ЖАНРЫ (риск: LIKE не сворачивает регистр кириллицы) ---")
    ru = [g for g in genres if re.search(r"[а-яА-ЯёЁ]", g)]
    for g in sorted(ru, key=lambda x: -genres[x]):
        say(f"  {genres[g]:6d}  {g!r}")
    if not ru:
        say("  нет")

    if not a.no_playlists:
        pldir = Path(a.playlists).expanduser()
        if pldir.is_dir():
            analyze_playlists(pldir, genres)
        else:
            say(f"\nКаталог плейлистов не найден: {pldir}\n"
                f"Задай путь через --playlists или отключи сверку --no-playlists")

    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    (out / "genres.json").write_text(json.dumps(genres, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    (out / "genre-audit.txt").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    print(f"\nСохранено: {out / 'genres.json'} и {out / 'genre-audit.txt'}")


if __name__ == "__main__":
    main()

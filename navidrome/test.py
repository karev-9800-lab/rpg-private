#!/usr/bin/env python3
# genre_audit.py — дамп жанров + автогруппировка вариантов
import hashlib, os, re, unicodedata, requests
from collections import defaultdict

u, pw, salt = "prrt", os.environ["1253"], "curator1"
r = requests.get("http://127.0.0.1:4533/navi/rest/getGenres", params=dict(
    u=u, t=hashlib.md5((pw+salt).encode()).hexdigest(), s=salt,
    v="1.16.1", c="curator", f="json"), timeout=60).json()
genres = {g["value"]: g["songCount"] for g in r["subsonic-response"]["genres"]["genre"]}

DASH = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"), "-")
def gkey(s):
    s = unicodedata.normalize("NFKC", s).translate(DASH).casefold().strip()
    return re.sub(r"[^0-9a-zа-яё]+", "", s.replace("&", " and "))

groups = defaultdict(list)
for g, c in genres.items():
    groups[gkey(g)].append((g, c))

print(f"жанров всего: {len(genres)} | групп после склейки: {len(groups)}")
print("\n--- варианты написания (склеятся сами) ---")
for k, items in sorted(groups.items(), key=lambda x: -sum(c for _, c in x[1])):
    if len(items) > 1:
        print(f"  {k:18s} " + " | ".join(f"{n!r}:{c}" for n, c in items))
print("\n--- топ-40 по числу треков ---")
for g, c in sorted(genres.items(), key=lambda x: -x[1])[:40]:
    print(f"  {c:6d}  {g!r}")
print("\n--- невидимые символы / пробелы по краям ---")
for g in genres:
    if g != g.strip() or any(ord(ch) > 127 and not ch.isalpha() for ch in g):
        print(f"  {g!r}")

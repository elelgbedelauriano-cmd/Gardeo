"""Dernière passe : Wikidata, noms proches (orthographes différentes), quartiers rangés dans la commune voisine par OSM."""
import json, re, unicodedata, difflib, sys, io, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
Q = json.load(open("quartiers_places.json", encoding="utf-8"))
OSM = json.load(open("lieux_osm.json", encoding="utf-8"))
WD = json.load(open("wikidata_lieux.json", encoding="utf-8"))
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(1er|2eme|3eme|4eme|5eme|arrondissement)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def fold(s):  # orthographes locales : r/l, kb/gb, ey/e, my/me
    s = norm(s).replace(" ", "")
    return s.replace("r", "l").replace("kb", "gb").replace("ey", "e").replace("my", "me").replace("ou", "u")
CENTRES = [(6.49907, 2.62534), (6.4991, 2.6253)]
def is_centre(la, lo): return any(abs(la - a) < 0.0006 and abs(lo - b) < 0.0006 for a, b in CENTRES)
cands = [(o["n"], o["lat"], o["lon"], "osm") for o in OSM]
cands += [(n, la, lo, "wikidata") for n, (la, lo) in WD.items() if not is_centre(la, lo) and "arrondissement" not in n.lower()]
F = [(fold(n), n, la, lo, src) for n, la, lo, src in cands]
up = 0
for q in Q:
    if q.get("precision") == "exacte": continue
    f = fold(q["n"])
    best = max(F, key=lambda c: difflib.SequenceMatcher(None, f, c[0]).ratio())
    r = difflib.SequenceMatcher(None, f, best[0]).ratio()
    if r >= 0.86:
        q["lat"], q["lon"] = best[2], best[3]; q["precision"] = "exacte"; q["source"] = f"{best[4]} ({best[1]})"; up += 1
json.dump(Q, open("quartiers_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("améliorés", up, Counter(q.get("precision", "AUCUNE") for q in Q))
for q in Q:
    if q.get("source", "").startswith(("osm (", "wikidata")): print("  ", q["n"], "<-", q["source"])
print("restent:", [q["n"] for q in Q if q.get("precision") in ("arrondissement", None)])

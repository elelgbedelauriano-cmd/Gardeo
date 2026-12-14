"""Affine les quartiers mal placés grâce aux lieux nommés d'OpenStreetMap (écoles, églises, rues…)."""
import json, re, unicodedata, statistics, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
Q = json.load(open("quartiers_places.json", encoding="utf-8"))
N = json.load(open("noms_osm.json", encoding="utf-8"))
COM = json.load(open("communes.json", encoding="utf-8"))
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def polys(g): return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def inside(lon, lat, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def in_c(lat, lon, c): return any(inside(lon, lat, p[0]) for p in polys(COM[c]["geojson"]))
GEN = {"nord","sud","centre","daho","kpodji","tokpa","gbago","sodji","arrondissement","eme","1er","4eme","2eme","plage","fusion","social","mairie","hopital","poste","voirie","radio","chateau","eau","akpro","misserete","porto","novo","seme","podji","kpadé","kpade","aga","odo","gare","est"}
NN = [(norm(n), la, lo) for n, la, lo, t in N]
changed = 0
for q in Q:
    if q.get("precision") == "exacte": continue
    full = norm(q["n"]); words = [w for w in full.split() if len(w) >= 4 and w not in GEN]
    hits = [(la, lo) for n, la, lo in NN if re.search(r"\b" + re.escape(full) + r"\b", n) and in_c(la, lo, q["commune"])]
    how = "nom complet"
    if not hits and q.get("precision") in (None, "arrondissement"):
        for w in sorted(words, key=len, reverse=True):
            hits = [(la, lo) for n, la, lo in NN if re.search(r"\b" + re.escape(w) + r"\b", n) and in_c(la, lo, q["commune"])]
            if hits: how = "mot " + w; break
    if hits:
        la = statistics.median(h[0] for h in hits); lo = statistics.median(h[1] for h in hits)
        q["lat"], q["lon"] = round(la, 5), round(lo, 5); q["precision"] = "proche"; q["source"] = f"lieux osm ({how}, {len(hits)})"; changed += 1
json.dump(Q, open("quartiers_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("améliorés", changed, Counter(q.get("precision", "AUCUNE") for q in Q))
for q in Q:
    if q.get("precision") in ("arrondissement", None): print("  reste", q["commune"][:5], q["arrondissement"], q["n"])

"""Donne une position à chacun des 205 quartiers officiels.
Ordre : 1) nom identique dans OpenStreetMap ; 2) recherche Nominatim limitée à la commune ;
3) quartier « parent » (ex. Oganla Nord -> Oganla) ; 4) centre des quartiers connus du même arrondissement.
Chaque position garde sa source (precision = exacte / proche / arrondissement)."""
import json, re, time, unicodedata, urllib.request, urllib.parse, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = "../"
Q = json.load(open(D + "donnees/quartiers_officiels.json", encoding="utf-8"))
OSM = json.load(open(D + "donnees/lieux_osm.json", encoding="utf-8"))
COM = json.load(open(D + "donnees/communes.json", encoding="utf-8"))
try:
    OLD = json.load(open(D + "quartiers-nominatim.json", encoding="utf-8"))
except Exception:
    OLD = []

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(1er|2eme|3eme|4eme|5eme|arrondissement|akpro misserete|akpro-misserete)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def polys(g): return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def inside(lon, lat, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def in_commune(lat, lon, name):
    return any(inside(lon, lat, p[0]) for p in polys(COM[name]["geojson"]))

known = {}
for o in OSM:
    known.setdefault((o["commune"], norm(o["n"])), (o["lat"], o["lon"]))
for o in OLD:
    if isinstance(o, list) and len(o) >= 3 and o[0] != "Djèrègbé":
        known.setdefault(("Porto-Novo", norm(o[0])), (float(o[1]), float(o[2])))

def nominatim(name, commune):
    bb = COM[commune]["boundingbox"]  # [s, n, w, e]
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({
        "q": f"{name}, {commune}, Bénin", "format": "json", "limit": 5,
        "viewbox": f"{bb[2]},{bb[1]},{bb[3]},{bb[0]}", "bounded": 1})
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=30))
    except Exception as e:
        print("nominatim échec", name, e); return None
    finally:
        time.sleep(1.1)
    for x in d:
        lat, lon = float(x["lat"]), float(x["lon"])
        if in_commune(lat, lon, commune) and norm(name).split()[0] in norm(x["display_name"]):
            return lat, lon
    return None

for q in Q:
    k = (q["commune"], norm(q["n"]))
    if k in known:
        q["lat"], q["lon"] = known[k]; q["precision"] = "exacte"; q["source"] = "osm"; continue
    r = nominatim(q["n"], q["commune"])
    if r:
        q["lat"], q["lon"] = r; q["precision"] = "exacte"; q["source"] = "nominatim"; continue
    # quartier parent : le plus long préfixe connu (ex. « oganla nord » -> « oganla »)
    words = norm(q["n"]).split()
    for L in range(len(words) - 1, 0, -1):
        kk = (q["commune"], " ".join(words[:L]))
        if kk in known:
            q["lat"], q["lon"] = known[kk]; q["precision"] = "proche"; q["source"] = "parent:" + kk[1]; break
    else:
        # dernier mot (ex. « Houinta Djèrègbé » -> Djèrègbé) ou n'importe quel mot connu
        for w in words:
            kk = (q["commune"], w)
            if len(w) > 3 and kk in known:
                q["lat"], q["lon"] = known[kk]; q["precision"] = "proche"; q["source"] = "mot:" + w; break

# 4) arrondissement : centre des quartiers déjà placés du même arrondissement
from collections import defaultdict
acc = defaultdict(list)
for q in Q:
    if q.get("precision") == "exacte": acc[(q["commune"], q["arrondissement"])].append((q["lat"], q["lon"]))
for q in Q:
    if "lat" not in q:
        pts = acc.get((q["commune"], q["arrondissement"]))
        if pts:
            q["lat"] = sum(p[0] for p in pts) / len(pts); q["lon"] = sum(p[1] for p in pts) / len(pts)
            q["precision"] = "arrondissement"; q["source"] = "centre arrondissement"
for q in Q:
    if "lat" in q: q["lat"], q["lon"] = round(q["lat"], 5), round(q["lon"], 5)

json.dump(Q, open(D + "donnees/quartiers_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(q.get("precision", "AUCUNE") for q in Q))
print(Counter((q["commune"], q.get("precision", "AUCUNE")) for q in Q))
print("sans position :", [q["n"] for q in Q if "lat" not in q])

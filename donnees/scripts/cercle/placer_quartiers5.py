"""Position des quartiers et villages officiels d'Adjarra, Avrankou, Aguégués, Dangbo, Ifangni.
Ordre : 1) même nom dans OpenStreetMap, dans la commune ; 2) Nominatim limité à la commune ;
3) nom très proche dans OSM ; 4) centre de l'arrondissement (approximatif)."""
import json, re, time, unicodedata, difflib, urllib.request, urllib.parse, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
Q = json.load(open("quartiers_officiels5.json", encoding="utf-8"))
COM = json.load(open("communes8.json", encoding="utf-8"))
EL = json.load(open("osm_lieux_cercle.json", encoding="utf-8"))["elements"]

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(quartier|village|centre|ecole|epp|eglise|marche|arret)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def polys(g): return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def inside(lon, lat, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def in_c(lat, lon, c, m=0.012):
    for dl in ([(0, 0)] + ([(m, 0), (-m, 0), (0, m), (0, -m)] if m else [])):
        if any(inside(lon + dl[1], lat + dl[0], p[0]) for p in polys(COM[c]["geojson"])): return True
    return False

# Lieux OSM : places d'abord (rang 0), puis repères (écoles, arrêts…) qui portent souvent le nom du quartier
places = []
for e in EL:
    t = e.get("tags", {}); n = t.get("name")
    la = e.get("lat") or e.get("center", {}).get("lat"); lo = e.get("lon") or e.get("center", {}).get("lon")
    if not n or not la: continue
    places.append({"n": n, "k": norm(n), "lat": la, "lon": lo, "rank": 0 if "place" in t else 1})

CACHE = "nominatim5.json"
cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
def nominatim(name, c):
    key = name + "|" + c
    if key not in cache:
        time.sleep(1.1)
        u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": f"{name}, {c}, Bénin", "format": "json", "limit": 5, "countrycodes": "bj"})
        try: cache[key] = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=60).read())
        except Exception as e: print("nominatim", e); cache[key] = []
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    for r in cache[key]:
        la, lo = float(r["lat"]), float(r["lon"])
        if in_c(la, lo, c, 0.02) and norm(name).split()[0] in norm(r["display_name"]): return la, lo
    return None

out = []
for q in Q:
    c, k = q["commune"], norm(q["n"])
    k2 = re.sub(r"\b(i|ii|iii|nord|sud|est|ouest|centre|\d+)\b", " ", k).strip()
    pos = prec = src = None
    for rank in (0, 1):
        m = [p for p in places if p["rank"] == rank and p["k"] == k and in_c(p["lat"], p["lon"], c)]
        if m: pos, prec, src = (m[0]["lat"], m[0]["lon"]), "exacte" if rank == 0 else "proche", "osm"; break
    if not pos:
        r = nominatim(q["n"], c)
        if r: pos, prec, src = r, "exacte", "nominatim"
    if not pos:
        best = None
        for p in places:
            if not in_c(p["lat"], p["lon"], c): continue
            s = difflib.SequenceMatcher(None, k, p["k"]).ratio()
            if k2 and k2 != k and p["k"] == k2: s = max(s, .9)
            if s >= .85 and (not best or (s, -p["rank"]) > (best[0], -best[1]["rank"])): best = (s, p)
        if best: pos, prec, src = (best[1]["lat"], best[1]["lon"]), "proche", "osm ~ " + best[1]["n"]
    out.append({**q, "lat": pos[0] if pos else None, "lon": pos[1] if pos else None, "precision": prec, "src": src})

# Centre de l'arrondissement pour les quartiers restants
for o in out:
    if o["lat"] is not None: continue
    arr = o["arrondissement"]; c = o["commune"]
    same = [x for x in out if x["commune"] == c and x["arrondissement"] == arr and x["lat"] is not None and x["precision"] == "exacte"]
    an = norm(arr.replace("-", " "))
    named = [p for p in places if p["rank"] == 0 and p["k"] == an and in_c(p["lat"], p["lon"], c)]
    if named: o["lat"], o["lon"] = named[0]["lat"], named[0]["lon"]
    elif same: o["lat"], o["lon"] = sum(x["lat"] for x in same) / len(same), sum(x["lon"] for x in same) / len(same)
    else: o["lat"], o["lon"] = COM[c]["lat"], COM[c]["lon"]
    o["precision"], o["src"] = "arrondissement", "centre de l'arrondissement " + arr

json.dump(out, open("quartiers5_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(o["precision"] for o in out)); print(Counter((o["commune"], o["precision"]) for o in out))

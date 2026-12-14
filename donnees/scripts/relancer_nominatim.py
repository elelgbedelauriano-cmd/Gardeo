import json, time, urllib.request, urllib.parse, re, unicodedata, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
Q = json.load(open("quartiers_places.json", encoding="utf-8"))
A = json.load(open("abmed_zone.json", encoding="utf-8"))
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
def in_any(lat, lon): return any(inside(lon, lat, p[0]) for c in COM.values() for p in polys(c["geojson"]))
# repères : pharmacies officielles avec position valable, et quartier cité dans leur adresse ou leur nom
anch = []
for r in A:
    try: a, b = float(r["Latitude"]), float(r["Longitude"])
    except: continue
    la, lo = (b, a) if a < 3 else (a, b)
    if in_any(la, lo): anch.append((norm(r["Localisation"] + " " + r["Dénomination"]), la, lo, r["Dénomination"]))
SKIP = {"nord","sud","aga","agbokomey","gbago","kpade","akpro","misserete"}
def nomi(q):
    bb = COM[q["commune"]]["boundingbox"]
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": f'{q["n"]}, Bénin', "format": "json", "limit": 5,
        "viewbox": f"{float(bb[2])-0.02},{float(bb[1])+0.02},{float(bb[3])+0.02},{float(bb[0])-0.02}", "bounded": 1})
    for k in range(3):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=40)); time.sleep(1.1); break
        except Exception as e:
            time.sleep(5); d = []
    first = norm(q["n"]).split()[0]
    for x in d:
        if first in norm(x["display_name"]): return float(x["lat"]), float(x["lon"]), x["display_name"][:50]
    return None
for q in Q:
    if q.get("precision") not in ("arrondissement", None): continue
    r = nomi(q)
    if r:
        q["lat"], q["lon"] = round(r[0], 5), round(r[1], 5); q["precision"] = "exacte"; q["source"] = "nominatim (" + r[2] + ")"
        print("N ", q["n"], "<-", r[2]); continue
    for w in [w for w in norm(q["n"]).split() if len(w) >= 5 and w not in SKIP]:
        hit = [h for h in anch if re.search(r"\b" + w + r"\b", h[0])]
        if hit:
            q["lat"], q["lon"] = hit[0][1], hit[0][2]; q["precision"] = "proche"; q["source"] = "pharmacie " + hit[0][3]
            print("P ", q["n"], "<-", hit[0][3]); break
json.dump(Q, open("quartiers_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(q.get("precision", "AUCUNE") for q in Q))
print("restent:", [q["n"] for q in Q if q.get("precision") in ("arrondissement", None)])

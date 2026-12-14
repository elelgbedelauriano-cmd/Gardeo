"""Récupère pharmacies et lieux (quartiers, villages) des 3 communes depuis OpenStreetMap,
et classe chaque point dans sa commune grâce aux limites de communes.json."""
import json, time, urllib.request, urllib.parse, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = "./"
BB = "6.35,2.47,6.65,2.71"
Q = f"""[out:json][timeout:120];
(
 node["amenity"="pharmacy"]({BB}); way["amenity"="pharmacy"]({BB});
 node["healthcare"="pharmacy"]({BB}); way["healthcare"="pharmacy"]({BB});
 node["shop"="chemist"]({BB});
 node["place"~"^(suburb|quarter|neighbourhood|village|hamlet|town|city_block|locality|isolated_dwelling)$"]({BB});
);
out center tags;"""
SERVERS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
data = None
for attempt in range(8):
    for srv in SERVERS:
        try:
            req = urllib.request.Request(srv, data=urllib.parse.urlencode({"data": Q}).encode(),
                                         headers={"User-Agent": "gardeo-maquette/0.1"})
            raw = urllib.request.urlopen(req, timeout=150).read()
            data = json.loads(raw)
            print("ok", srv, len(data["elements"]))
            break
        except Exception as e:
            print("échec", srv, str(e)[:80])
    if data: break
    time.sleep(20 * (attempt + 1))
if not data:
    sys.exit("Aucun serveur OSM n'a répondu")
json.dump(data, open(D + "osm_brut.json", "w", encoding="utf-8"), ensure_ascii=False)

# Classement par commune (point dans polygone)
communes = json.load(open(D + "communes.json", encoding="utf-8"))
def polys(g):
    return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def inside(lon, lat, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def commune(lat, lon):
    for name, x in communes.items():
        for poly in polys(x["geojson"]):
            if inside(lon, lat, poly[0]) and not any(inside(lon, lat, h) for h in poly[1:]):
                return name
    return None

ph, pl = [], []
for e in data["elements"]:
    t = e.get("tags", {}); lat = e.get("lat", e.get("center", {}).get("lat")); lon = e.get("lon", e.get("center", {}).get("lon"))
    if lat is None: continue
    c = commune(lat, lon)
    if not c: continue
    if t.get("place"):
        if t.get("name"): pl.append({"n": t["name"], "type": t["place"], "lat": round(lat, 6), "lon": round(lon, 6), "commune": c})
    else:
        ph.append({"n": t.get("name") or "", "lat": round(lat, 6), "lon": round(lon, 6), "commune": c,
                   "tel": t.get("phone") or t.get("contact:phone") or "", "rue": t.get("addr:street") or "",
                   "horaires": t.get("opening_hours") or "", "osm": f'{e["type"]}/{e["id"]}'})
json.dump(ph, open(D + "pharmacies_osm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(pl, open(D + "lieux_osm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("pharmacies:", len(ph), Counter(p["commune"] for p in ph))
print("sans nom:", sum(1 for p in ph if not p["n"]))
print("lieux:", len(pl), Counter(p["commune"] for p in pl), Counter(p["type"] for p in pl))

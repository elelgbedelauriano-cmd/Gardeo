"""Limites (polygones) des 8 communes du cercle autour de Porto-Novo, via Nominatim."""
import json, time, urllib.request, urllib.parse, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
old = json.load(open("../communes.json", encoding="utf-8"))
NEW = {"Adjarra": "Adjarra, Ouémé", "Avrankou": "Avrankou, Ouémé", "Aguégués": "Aguégués, Ouémé",
       "Dangbo": "Dangbo, Ouémé", "Ifangni": "Ifangni, Plateau"}
out = dict(old)
for name, q in NEW.items():
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q + ", Bénin", "format": "json", "polygon_geojson": 1, "limit": 5, "countrycodes": "bj"})
    r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=60).read())
    best = next((x for x in r if x.get("geojson", {}).get("type") in ("Polygon", "MultiPolygon")), None)
    print(name, [ (x["display_name"][:60], x["geojson"]["type"], x.get("addresstype")) for x in r][:3])
    if best:
        out[name] = {"display_name": best["display_name"], "boundingbox": [float(v) for v in best["boundingbox"]],
                     "geojson": best["geojson"], "lat": float(best["lat"]), "lon": float(best["lon"])}
    time.sleep(1.2)
print({k: (v.get("boundingbox")) for k, v in out.items()})
json.dump(out, open("communes8.json", "w", encoding="utf-8"), ensure_ascii=False)

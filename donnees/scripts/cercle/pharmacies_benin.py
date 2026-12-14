"""Liste des pharmacies pour Gardéo, version « tout le Bénin ».
- Zone détaillée (cercle autour de Porto-Novo, 8 communes) : liste déjà vérifiée des 3 communes (pharmacies_finales.json)
  + registre ABMed et OpenStreetMap pour Adjarra, Avrankou, Aguégués, Dangbo, Ifangni.
- Reste du pays : registre officiel ABMed (officines autorisées) seulement.
Position : registre si cohérente avec la commune, sinon même pharmacie dans OSM, sinon centre de la commune (approx)."""
import json, re, unicodedata, difflib, math, time, urllib.request, urllib.parse, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
FIN = json.load(open("../pharmacies_finales.json", encoding="utf-8"))
ALL = json.load(open("../abmed_tout.json", encoding="utf-8"))
COM = json.load(open("communes8.json", encoding="utf-8"))
OSMR = json.load(open("osm_pharmacies_benin.json", encoding="utf-8"))["elements"]
ZONE = list(COM.keys())

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(pharmacie|pharmacy|nouvelle|grande|sarl|sas|s a s|de|du|la|le|l|des|d|ex)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
def nkey(s):  # pour comparer les communes (Sèmè-Kpodji / SEME-KPODJI / Sèmè-Podji)
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", s).replace("kpodji", "podji")
def km(a, b, c, d):
    t = math.radians; h = math.sin(t(c - a) / 2) ** 2 + math.cos(t(a)) * math.cos(t(c)) * math.sin(t(d - b) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))
def polys(g): return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def inside(lon, lat, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][:2]; x2, y2 = ring[(i + 1) % n][:2]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
    return c
def commune_of(lat, lon):
    for name, x in COM.items():
        if any(inside(lon, lat, p[0]) for p in polys(x["geojson"])): return name
    return None
def pretty(n):
    n = re.sub(r"\s+", " ", n).strip()
    n = re.sub(r"(?i)\b(sarl|s\.?a\.?s\.?|sa)\b\.?", "", n).strip(" -,")
    return n if re.match(r"(?i)(pharmacie|nouvelle pharmacie|grande pharmacie|centrale)", n) else "Pharmacie " + n

# Centre de chaque commune du registre (Nominatim, gardé en cache)
CACHE = "centres_communes.json"
centres = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
def centre(commune, dep):
    k = nkey(commune)
    if k in centres: return centres[k]
    q = {"semepodji": "Sèmè-Podji"}.get(k, commune.title() if commune.isupper() else commune)
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": f"{q}, {dep.title()}, Bénin", "format": "json", "limit": 1, "countrycodes": "bj"})
    time.sleep(1.1)
    r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=60).read())
    if not r:
        time.sleep(1.1)
        u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": f"{q}, Bénin", "format": "json", "limit": 1, "countrycodes": "bj"})
        r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "gardeo-maquette/0.1"}), timeout=60).read())
    centres[k] = [float(r[0]["lat"]), float(r[0]["lon"]), q] if r else None
    print("centre", commune, centres[k])
    json.dump(centres, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return centres[k]

osm = []
for e in OSMR:
    t = e.get("tags", {}); n = t.get("name") or t.get("name:fr")
    la = e.get("lat") or e.get("center", {}).get("lat"); lo = e.get("lon") or e.get("center", {}).get("lon")
    if n and n.isupper(): n = n.title()
    if n and len(re.sub(r"[^A-Za-z]", "", n)) >= 3 and la: osm.append({"n": n, "lat": la, "lon": lo, "tel": t.get("phone") or t.get("contact:phone") or ""})
print("OSM Bénin :", len(osm))

def osm_match(name, lat, lon, rkm):
    k = norm(name); best = None
    for o in osm:
        if km(lat, lon, o["lat"], o["lon"]) > rkm: continue
        r = difflib.SequenceMatcher(None, k, norm(o["n"])).ratio()
        if norm(o["n"]) and (k in norm(o["n"]) or norm(o["n"]) in k) and min(len(k), len(norm(o["n"]))) >= 4: r = max(r, .9)
        if r >= .82 and (not best or r > best[0]): best = (r, o)
    return best[1] if best else None
def tel(s):
    t = re.sub(r"\D", "", (s or "").split("/")[0])
    if t.startswith("229"): t = t[3:]
    if len(t) == 8: t = "01" + t
    return t if len(t) == 10 else ""

out = []
# 1) liste vérifiée des 3 communes : on garde tout, commune recalculée (Adjarra, Avrankou… pour celles de la limite)
for p in FIN:
    c = commune_of(p["lat"], p["lon"]) if not p["approx"] else p["commune"]
    out.append({**p, "commune": c or p["commune"], "zone": True})
FIXC = {"Pharmacie Malanhoui": "Adjarra", "Pharmacie Grâce Divine d'Agata": "Adjarra", "Pharmacie Miracle de Tanzoun": "Avrankou", "Pharmacie Adjarra Docodji": "Adjarra"}
for p in out:
    if p["n"] in FIXC: p["commune"] = FIXC[p["n"]]
seen = {norm(p["n"]) for p in out}
def tok(s): return " ".join(sorted(norm(s).split()))
seent = {tok(p["n"]) for p in out}
OLD3 = {nkey(x) for x in ["Porto-Novo", "Sèmè-Podji", "Akpro-Missérété"]}

# 2) registre ABMed, reste du pays et 5 nouvelles communes
skipped = []
for r in ALL:
    com, dep = r["Commune"], r["Département"]
    if nkey(com) in OLD3: continue  # déjà traité avec soin dans la liste vérifiée
    name = pretty(r["Dénomination"])
    if re.search(r"(?i)\b(ong|dépôt|depot)\b", name): skipped.append(name); continue
    if norm(name) in seen or tok(name) in seent: continue
    cen = centre(com, dep)
    pos, src, approx = None, "", False
    try:
        a, b = float(r["Latitude"].replace(",", ".")), float(r["Longitude"].replace(",", "."))
        la, lo = (b, a) if a < 4 else (a, b)
        if 6.1 < la < 12.5 and 0.7 < lo < 3.9 and (not cen or km(la, lo, cen[0], cen[1]) < 35): pos, src = (la, lo), "registre"
    except Exception: pass
    if not pos and cen:
        o = osm_match(name, cen[0], cen[1], 30)
        if o: pos, src = (o["lat"], o["lon"]), "osm"
    if not pos and cen: pos, src, approx = (cen[0], cen[1]), "centre de la commune", True
    if not pos: skipped.append(name + " (" + com + ")"); continue
    c = commune_of(*pos) if not approx else None
    cname = c or (cen[2] if cen else com)
    out.append({"n": name, "lat": round(pos[0], 6), "lon": round(pos[1], 6), "tel": tel(r.get("Contact structure")),
                "commune": cname, "approx": approx, "src": src, "zone": cname in ZONE})
    seen.add(norm(name))

# 3) OSM seulement, dans les 5 nouvelles communes du cercle (comme on l'a fait pour les 3 premières)
NEW5 = {"Adjarra", "Avrankou", "Aguégués", "Dangbo", "Ifangni"}
for o in osm:
    c = commune_of(o["lat"], o["lon"])
    if c not in NEW5: continue
    name = pretty(o["n"]).replace("Pharmacie d Ifangni", "Pharmacie d'Ifangni")
    if re.search(r"(?i)\b(ong|dépôt|depot)\b", name): skipped.append(name); continue
    k = norm(name)
    if k in seen or tok(name) in seent or any(difflib.SequenceMatcher(None, k, s).ratio() > .85 for s in seen): continue
    if any(km(o["lat"], o["lon"], p["lat"], p["lon"]) < .08 and not p["approx"] for p in out): continue
    out.append({"n": name, "lat": o["lat"], "lon": o["lon"], "tel": tel(o["tel"]), "commune": c, "approx": False, "src": "osm", "zone": True})
    seen.add(k)

for p in out: p["zone"] = p["commune"] in ZONE
json.dump(out, open("pharmacies_benin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("total", len(out), "zone", sum(p["zone"] for p in out), "approx", sum(p["approx"] for p in out))
print(Counter(p["commune"] for p in out if p["zone"]))
print("écartées :", skipped)

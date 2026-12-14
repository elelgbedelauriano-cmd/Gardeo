"""Liste finale des pharmacies : registre officiel ABMed (officines autorisées) + OpenStreetMap.
Zone : Porto-Novo, Akpro-Missérété, Sèmè-Podji, plus les officines à moins de ~1,5 km de leurs limites.
Position : ABMed si valable, sinon OSM (même pharmacie), sinon quartier de l'adresse, sinon centre de l'arrondissement (approx)."""
import json, re, unicodedata, difflib, math, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
A = json.load(open("abmed_zone.json", encoding="utf-8"))
O = json.load(open("pharmacies_osm.json", encoding="utf-8"))
QP = json.load(open("quartiers_places.json", encoding="utf-8"))
COM = json.load(open("communes.json", encoding="utf-8"))
ALL = json.load(open("abmed_tout.json", encoding="utf-8"))

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(pharmacie|pharmacy|nouvelle|sarl|sas|s a s|de|du|la|le|l|des|porto novo|ex)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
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
def near_zone(lat, lon, km=1.5):
    if commune_of(lat, lon): return commune_of(lat, lon)
    d = km / 111
    for a in range(8):
        t = a * math.pi / 4; c = commune_of(lat + d * math.sin(t), lon + d * math.cos(t))
        if c: return c + " (limite)"
    return None
def coords(r):
    try: a, b = float(r["Latitude"]), float(r["Longitude"])
    except: return None
    la, lo = (b, a) if a < 4 else (a, b)
    return (la, lo) if near_zone(la, lo) else None
def tel(r):
    t = (r.get("Contact structure") or "").split("/")[0]
    d = re.sub(r"\D", "", t)
    if len(d) == 8: d = "01" + d
    return d if len(d) == 10 else ""
def nice(n):
    n = n.strip(); n = re.sub(r"\s*\((Porto - Novo|Ex [^)]*)\)", "", n)
    if n.isupper(): n = n.title()
    return n if re.match(r"(?i)(pharmacie|nouvelle pharmacie|grande pharmacie|centrale)", n) else "Pharmacie " + n

# Repères connus pour les officines sans position dans le registre
ZONE_C = ("porto novo", "seme kpodji", "seme podji", "akpro misserete")
MANUEL = {
 "Catchi": ((6.484506, 2.620588), "osm (Pharmacie de la place Cachi)", False),
 "Nouvel Horizon": ((6.379541, 2.608283), "osm (Nouvelle Horizont)", False),
 "La Place Kokoye": ((6.476978, 2.622667), "repère : Centrale Kokoyè", True),
 "Saint Raymond du Marché Agata": ((6.507866, 2.646579), "repère : Agata", True),
 "Centrale d’Adjarra": ((6.525122, 2.65933), "osm (ancienne liste)", False),
 "Owodé": (None, None, None),
 "Grande Pharmacie de Comè Sarl": None, "Nouvel Espoir (Ex Victoria)": None,
}
# centre des quartiers de chaque arrondissement (pour les officines sans adresse)
from collections import defaultdict
_acc = defaultdict(list)
for q in QP:
    if "lat" in q: _acc[(norm(q["commune"]).replace("podji", "kpodji"), re.sub(r"\D", "", q["arrondissement"].replace("-3", "")))].append((q["lat"], q["lon"]))
ARR = {k: (sum(a for a, b in v) / len(v), sum(b for a, b in v) / len(v)) for k, v in _acc.items()}
_ow = [q for q in QP if q["n"] == "Kandévié Owodé"][0]
MANUEL["Owodé"] = ((_ow["lat"], _ow["lon"]), "quartier Kandévié Owodé", True)
_sp = [(q["lat"], q["lon"]) for q in QP if q["commune"] == "Sèmè-Podji" and "lat" in q]
MANUEL["Kayossi"] = ((sum(a for a, b in _sp) / len(_sp), sum(b for a, b in _sp) / len(_sp)), "commune de Sèmè-Podji", True)
_dj = [q for q in QP if q["n"] == "Djèrègbé"][0]
MANUEL["Notre Dame de l'Atlantique Akondé"] = ((_dj["lat"], _dj["lon"]), "quartier Djèrègbé", True)

# 1) officines ABMed de la zone (+ toutes celles du pays dont la position tombe dans la zone)
cand = {r["Numéro"]: r for r in A}
for r in ALL:
    if coords(r): cand.setdefault(r["Numéro"], r)
out, used_osm = [], set()
qidx = {norm(q["n"]): q for q in QP}
for r in cand.values():
    if "come" in norm(r["Commune"]) or norm(r["Commune"]) in ("adjohoun", "dangbo"): continue
    c = coords(r); src = "registre"
    nm = norm(r["Dénomination"])
    # même pharmacie dans OSM ?
    best, br = None, 0
    for i, o in enumerate(O):
        if not o["n"]: continue
        x = difflib.SequenceMatcher(None, nm, norm(o["n"])).ratio()
        if nm and (nm in norm(o["n"]) or norm(o["n"]) in nm) and len(norm(o["n"])) > 3: x = max(x, .9)
        if x > br: best, br = i, x
    if br >= .8:
        used_osm.add(best)
        if not c: c = (O[best]["lat"], O[best]["lon"]); src = "osm"
    approx = False
    if not c:
        loc = norm(r["Localisation"] + " " + r["Dénomination"] + " " + r["Arrondissement"])
        hit = [q for k, q in qidx.items() if k and len(k) > 4 and re.search(r"\b" + re.escape(k) + r"\b", loc)]
        if not hit:
            hit = [q for q in QP if any(len(w) > 4 and re.search(r"\b" + w + r"\b", loc) for w in norm(q["n"]).split()[:1])]
        if hit:
            q = max(hit, key=lambda q: len(q["n"])); c = (q["lat"], q["lon"]); src = "quartier " + q["n"]; approx = True
    if not c and r["Dénomination"] in MANUEL:
        m = MANUEL[r["Dénomination"]]
        if m is None: continue
        c = m[0]; src = m[1]; approx = m[2]
    if not c and r["Arrondissement"]:
        k = (norm(r["Commune"]), re.sub(r"\D", "", r["Arrondissement"]))
        if k in ARR: c = ARR[k]; src = "centre de l'arrondissement"; approx = True
    if not c:
        print("SANS POSITION (écartée de la carte) :", r["Dénomination"], "|", r["Commune"], r["Arrondissement"], "|", r["Localisation"]); continue
    z = near_zone(*c)
    if not z: continue
    rc = norm(r["Commune"])
    if not any(x in rc for x in ZONE_C) and not ("adjarra" in rc or "avrankou" in rc): continue
    if any(x in rc for x in ZONE_C): z = z.replace(" (limite)", "")
    out.append({"n": nice(r["Dénomination"]), "lat": round(c[0], 6), "lon": round(c[1], 6), "tel": tel(r),
                "commune": z, "approx": approx, "src": src})
# 2) pharmacies OSM absentes du registre
for i, o in enumerate(O):
    if i in used_osm or not o["n"]: continue
    if re.search(r"(?i)\b(ong|dépôt|depot)\b", o["n"]): print("écartée (pas une officine) :", o["n"]); continue
    t = re.sub(r"\D", "", o["tel"]); t = "01" + t if len(t) == 8 else (t if len(t) == 10 else "")
    out.append({"n": nice(o["n"]), "lat": o["lat"], "lon": o["lon"], "tel": t, "commune": o["commune"], "approx": False, "src": "osm seul"})
# doublons proches (même nom à < 300 m)
final = []
for p in sorted(out, key=lambda p: p["src"] != "registre"):
    if any(difflib.SequenceMatcher(None, norm(p["n"]), norm(f["n"])).ratio() > .8 and abs(p["lat"] - f["lat"]) < .004 and abs(p["lon"] - f["lon"]) < .004 for f in final):
        print("doublon :", p["n"]); continue
    final.append(p)
final.sort(key=lambda p: (p["commune"], p["n"]))
json.dump(final, open("pharmacies_finales.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(final), Counter(p["commune"] for p in final), "approx:", sum(p["approx"] for p in final))
for p in final: print(f'{p["commune"][:18]:18} | {p["n"][:42]:42} | {p["tel"]:10} | {p["src"]}')

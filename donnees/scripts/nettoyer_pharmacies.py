import json, math, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
F = json.load(open("pharmacies_finales.json", encoding="utf-8"))
def d(a, b): return math.hypot((a["lat"] - b["lat"]) * 111000, (a["lon"] - b["lon"]) * 110000)
byn = {p["n"]: p for p in F}
for reg, osm in [("Pharmacie Koutongbé", "Pharmacie Kountouge"), ("Pharmacie Notre Dame de l'Atlantique Akondé", "Pharmacie Djeregbé")]:
    if reg in byn and osm in byn:
        byn[reg].update(lat=byn[osm]["lat"], lon=byn[osm]["lon"], approx=False, src="osm (" + osm + ")"); F.remove(byn[osm])
out = []
for p in sorted(F, key=lambda p: p["src"] == "osm seul"):
    q = None if p["approx"] else next((o for o in out if not o["approx"] and d(o, p) < 80), None)
    if q: print("fusion :", p["n"], "->", q["n"], round(d(p, q)), "m"); continue
    out.append(p)
REN = {"Pharmacie Notre Dame de l'Atlantique Akondé": "Pharmacie Notre Dame de l'Atlantique", "Pharmacie Adjibade Sarl": "Pharmacie Adjibadé (Houinmè)",
       "Pharmacie Nouvelle Horizont": "Pharmacie Nouvel Horizon", "Pharmacie L'unité": "Pharmacie de l'Unité", "Pharmacie Val des Graces Sarl": "Pharmacie Val des Grâces",
       "Pharmacie Metogninsè d'Anavié S.A.S": "Pharmacie Metogninsè d'Anavié", "Pharmacie La Place Kokoye": "Pharmacie La Place Kokoyè",
       "Pharmacie Du Boulevard Djassin": "Pharmacie du Boulevard Djassin", "Pharmacie Du Cinquantenaire Adjakahoué": "Pharmacie du Cinquantenaire",
       "Nouvelle Pharmacie Du Grand Marché": "Nouvelle Pharmacie du Grand Marché", "Pharmacie Grande Pharmacie Krake": "Grande Pharmacie de Kraké",
       "Grande Pharmacie Krake": "Grande Pharmacie de Kraké", "Pharmacie Agata Grace Divine": "Pharmacie Grâce Divine d'Agata", "Centrale d’Adjarra": "Pharmacie Centrale d'Adjarra",
       "Centrale Kokoyè": "Pharmacie Centrale Kokoyè", "Pharmacie Djegan Kpevi": "Pharmacie Djègan Kpèvi", "Pharmacie Adjarra Docodji UPAO": "Pharmacie Adjarra Docodji",
       "Pharmacie La Jouvence Tokpota Dadjrougbe": "Pharmacie La Jouvence (Tokpota)", "Pharmacie Saint Pierre de Sèmè Kpodji": "Pharmacie Saint-Pierre de Sèmè"}
for p in out:
    p["n"] = REN.get(p["n"], p["n"]); p["commune"] = p["commune"].replace(" (limite)", "")
out.sort(key=lambda p: (p["commune"], p["n"]))
json.dump(out, open("pharmacies_finales.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), Counter(p["commune"] for p in out), "approx", sum(p["approx"] for p in out))

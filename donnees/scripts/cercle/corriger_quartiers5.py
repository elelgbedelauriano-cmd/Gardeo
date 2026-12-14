"""Remet au centre de leur arrondissement les quartiers repérés sur un nom voisin trop loin (vérification à l'œil)."""
import json, statistics as st
Q = json.load(open("quartiers5_places.json", encoding="utf-8"))
DOUTE = {("Adjarra", "Sèdjè"), ("Dangbo", "Aligbo"), ("Ifangni", "Akpadja-Gbodjè")}
for q in Q:
    if (q["commune"], q["n"]) in DOUTE:
        same = [x for x in Q if x["arrondissement"] == q["arrondissement"] and x["commune"] == q["commune"] and (x["commune"], x["n"]) not in DOUTE and x["precision"] != "arrondissement"]
        if not same: same = [x for x in Q if x["arrondissement"] == q["arrondissement"] and x["commune"] == q["commune"] and (x["commune"], x["n"]) not in DOUTE]
        print(q["n"], len(same))
        q["lat"], q["lon"] = st.median(x["lat"] for x in same), st.median(x["lon"] for x in same)
        q["precision"], q["src"] = "arrondissement", "centre de l'arrondissement " + q["arrondissement"]
json.dump(Q, open("quartiers5_places.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter; print(Counter(q["precision"] for q in Q))

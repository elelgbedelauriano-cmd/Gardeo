"""Lit le répertoire officiel des officines autorisées (ABMed) et garde Porto-Novo, Akpro-Missérété, Sèmè-Podji.
On ne garde que les infos utiles au public : nom, commune, arrondissement, adresse, position, téléphone de la structure."""
import re, html, json, time, urllib.request, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = "./"
URL = "https://abmed.bj/licence-etablissements/repertoire-des-officines-autorises?page={}"
FIELDS = ["Numéro", "Département", "Zone sanitaire", "Commune", "Arrondissement", "Dénomination", "Localisation",
          "Longitude", "Latitude", "Contact structure"]

def fetch(p):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(URL.format(p), headers={"User-Agent": "Mozilla/5.0 gardeo-maquette"}), timeout=60).read().decode("utf-8", "replace")
        except Exception as e:
            print("réessai page", p, e); time.sleep(5 * (k + 1))
    return ""

def parse(s):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "|", t)); t = re.sub(r"\s*\|[\s|]*", "|", t)
    out = []
    for block in t.split("Détails de l'officine|")[1:]:
        block = block.split("|Fermer|")[0]
        rec = {}
        for f in FIELDS:
            m = re.search(r"\|?" + re.escape(f) + r" :\|([^|]*)\|", "|" + block)
            v = m.group(1).strip() if m else ""
            if v.endswith(":"): v = ""
            rec[f] = v
        out.append(rec)
    return out

allrec = []
first = fetch(1)
last = max(int(x) for x in re.findall(r"page=(\d+)", first))
print("pages :", last)
allrec += parse(first)
for p in range(2, last + 1):
    time.sleep(1.0)
    allrec += parse(fetch(p))
print("officines lues :", len(allrec))
json.dump(allrec, open(D + "abmed_tout.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ZONE = ("porto-novo", "akpro", "sèmè", "seme", "missérété", "misserete")
keep = [r for r in allrec if any(z in (r["Commune"] + " " + r["Zone sanitaire"]).lower() for z in ZONE)]
from collections import Counter
print("dans la zone :", len(keep), Counter(r["Commune"] for r in keep))
json.dump(keep, open(D + "abmed_zone.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

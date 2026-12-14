"""Liste officielle des quartiers de ville et villages (découpage loi 2013-05) des 3 communes,
lue sur toutbenin.com (Localisation 229). On ne garde que les noms et l'arrondissement."""
import re, html, json, time, urllib.request, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = "./"
BASE = "https://toutbenin.com/benin/"

def get(u):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 gardeo-maquette"}), timeout=60).read().decode("utf-8", "replace")
        except Exception as e:
            print("réessai", u, e); time.sleep(4 * (k + 1))
    return ""

out = []
for slug, name in [("oueme/adjarra", "Adjarra"), ("oueme/avrankou", "Avrankou"), ("oueme/aguegues", "Aguégués"), ("oueme/dangbo", "Dangbo"), ("plateau/ifangni", "Ifangni")]:
    s = get(BASE + slug)
    if not s:
        # le slug peut différer : on le cherche sur la page du département
        dep = get(BASE.rstrip("/"))
        m = re.findall(r'href="https://toutbenin.com/benin/([a-z-]+/[a-z-]+)"', get("https://toutbenin.com/benin/oueme")+get("https://toutbenin.com/benin/plateau"))
        print("slugs Ouémé :", sorted(set(m)))
        continue
    arrs = sorted(set(re.findall(r'href="(https://toutbenin.com/benin/%s/[a-z0-9-]+)"' % re.escape(slug), s)))
    print(name, len(arrs), "arrondissements")
    for a in arrs:
        page, seen = 1, set()
        while True:
            p = get(a + ("?page=%d" % page if page > 1 else ""))
            time.sleep(0.6)
            # liens vers un quartier : /<arr>/<quartier>
            links = re.findall(r'<a[^>]+href="%s/([a-z0-9-]+)"[^>]*>(.*?)</a>' % re.escape(a), p, re.S)
            new = 0
            for q, label in links:
                lab = html.unescape(re.sub(r"<[^>]+>", " ", label)).strip()
                lab = re.sub(r"\s+", " ", lab)
                if q in seen or not lab: continue
                seen.add(q); new += 1
                out.append({"commune": name, "arrondissement": a.rsplit("/", 1)[1], "slug": q, "n": lab})
            pages = [int(x) for x in re.findall(r"\?page=(\d+)", p)]
            if not new or page >= max(pages or [1]): break
            page += 1
        print("  ", a.rsplit("/", 1)[1], len(seen))

json.dump(out, open(D + "quartiers_officiels5.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("total", len(out), Counter(o["commune"] for o in out))

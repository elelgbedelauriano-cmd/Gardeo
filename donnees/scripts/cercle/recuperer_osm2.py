"""OpenStreetMap : 1) toutes les pharmacies du Bénin ; 2) les lieux nommés (quartiers, villages) du cercle autour de Porto-Novo."""
import json, time, urllib.request, urllib.parse, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SERVERS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter",
           "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
def run(q, name):
    for attempt in range(6):
        for srv in SERVERS:
            try:
                req = urllib.request.Request(srv, data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "gardeo-maquette/0.1"})
                d = json.loads(urllib.request.urlopen(req, timeout=200).read())
                print("ok", name, srv, len(d["elements"])); return d
            except Exception as e:
                print("échec", name, srv, str(e)[:70])
        time.sleep(15 * (attempt + 1))
    sys.exit("échec " + name)
ph = run("""[out:json][timeout:180];area["ISO3166-1"="BJ"][admin_level=2]->.a;
(nwr["amenity"="pharmacy"](area.a);nwr["healthcare"="pharmacy"](area.a);node["shop"="chemist"](area.a););out center tags;""", "pharmacies")
json.dump(ph, open("osm_pharmacies_benin.json", "w", encoding="utf-8"), ensure_ascii=False)
BB = "6.42,2.43,6.76,2.81"
pl = run(f"""[out:json][timeout:180];(node["place"]["name"]({BB});way["place"]["name"]({BB});
node["name"]["highway"="bus_stop"]({BB});node["name"]["amenity"~"school|place_of_worship|marketplace"]({BB}););out center tags;""", "lieux")
json.dump(pl, open("osm_lieux_cercle.json", "w", encoding="utf-8"), ensure_ascii=False)

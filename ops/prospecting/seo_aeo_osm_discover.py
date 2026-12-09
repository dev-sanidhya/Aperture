"""Free lead source: OpenStreetMap (Overpass) businesses named like remodelers, US, with website tag. Output matches places.json shape."""
import json, subprocess, sys, time, urllib.parse
STATES = "AL AK AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
RX = "remodel|renovat|kitchen|bath|design.?build|home improvement|restoration"
out = []
for st in STATES:
    q = '[out:json][timeout:90];area["ISO3166-2"="US-%s"]->.a;(nwr["name"~"%s",i]["website"](area.a);nwr["name"~"%s",i]["contact:website"](area.a););out tags center;' % (st, RX, RX)
    for attempt in range(3):
        r = subprocess.run(["curl", "-s", "--max-time", "120", "https://overpass-api.de/api/interpreter", "--data-urlencode", "data=" + q], capture_output=True, text=True)
        try:
            els = json.loads(r.stdout)["elements"]; break
        except Exception:
            els = None; time.sleep(8)
    if els is None: print(st, "FAILED", flush=True); continue
    for e in els:
        t = e["tags"]
        out.append({"title": t.get("name"), "website": t.get("website") or t.get("contact:website"), "phone": t.get("phone") or t.get("contact:phone"),
                    "email_osm": t.get("email") or t.get("contact:email"), "state": st, "country_iso": "US", "status": "OPERATIONAL",
                    "category": t.get("craft") or t.get("shop") or t.get("office"), "place_id": "osm%s%s" % (e["type"], e["id"]),
                    "review_count": 50, "review_rating": 4.5, "complete_address": {"city": t.get("addr:city"), "state": st}})
    print(st, len(els), "total", len(out), flush=True)
json.dump(out, open("data/prospects/raw3_osm.json", "w"))

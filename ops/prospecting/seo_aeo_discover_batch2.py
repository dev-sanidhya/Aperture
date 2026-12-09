"""Batch 2 US remodeler discovery. Same actor as batch 1, new metros, stops near the Apify free cap."""
import json, os, subprocess, sys, tempfile
TOKEN = os.environ["APIFY_TOKEN"]; ACTOR = "S3TUPOWUK8RoocPjh"
OUT = "data/prospects/raw2/places.json"; STOP_AT = 4.93
METROS = ["Phoenix, AZ", "Las Vegas, NV", "Austin, TX", "San Antonio, TX", "Jacksonville, FL", "Indianapolis, IN",
          "Cincinnati, OH", "Pittsburgh, PA", "St. Louis, MO", "Salt Lake City, UT", "Louisville, KY", "Oklahoma City, OK",
          "Omaha, NE", "Milwaukee, WI", "Tucson, AZ", "Albuquerque, NM", "Greenville, SC", "Chattanooga, TN",
          "Colorado Springs, CO", "Fort Worth, TX", "Baltimore, MD", "Virginia Beach, VA"]
def curl(args):
    r = subprocess.run(["curl", "-s"] + args, capture_output=True, text=True, timeout=330)
    try: return json.loads(r.stdout)
    except Exception: return None
def usage():
    d = curl(["--max-time", "40", "https://api.apify.com/v2/users/me/limits?token=%s" % TOKEN])
    return float(d["data"]["current"]["monthlyUsageUsd"])
places = json.load(open(OUT)) if os.path.exists(OUT) else []
done = {p["_metro"] for p in places}
for m in METROS:
    if m in done: continue
    u = usage()
    print("usage", round(u, 3), "next", m, flush=True)
    if u >= STOP_AT: break
    body = {"searchStringsArray": ["kitchen and bathroom remodeling contractor %s, United States" % m],
            "maxCrawledPlacesPerSearch": 20, "language": "en", "skipClosedPlaces": True}
    fd, inp = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f: json.dump(body, f)
    res = curl(["--max-time", "290", "-X", "POST", "-H", "Content-Type: application/json", "-d", "@" + inp,
                "https://api.apify.com/v2/acts/%s/run-sync-get-dataset-items?token=%s&format=json&clean=true&memory=2048" % (ACTOR, TOKEN)])
    os.remove(inp)
    if not isinstance(res, list):
        print("fail/limit:", str(res)[:200]); break
    for p in res: p["_metro"] = m
    places += res
    json.dump(places, open(OUT, "w"))
    print(m, len(res), "total", len(places), flush=True)

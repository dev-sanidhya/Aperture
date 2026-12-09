import json, re, subprocess, sys, html
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, urljoin
import urllib.request, ssl

import os
S = os.environ.get("SEO_RAW", "data/prospects/raw")
places = json.load(open(S + "/places.json"))
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

BIG = re.compile(r"home depot|lowe|sears|ikea|renewal by andersen|bath fitter|re-bath|american standard|king of|four seasons|window world|lumber|abt|costco|bath planet|west shore|power home|zen windows|closets|diy|showroom|supply|tile shop|floor ?& ?decor|cabinets? to go|builders first|bathroom.* wholesale", re.I)
GENERIC = {"info", "contact", "hello", "office", "sales", "admin", "enquiries", "inquiries", "enquiry", "service", "team", "support", "mail", "estimates", "quotes", "quote", "projects", "design"}
BAD_DOM = ("sentry", "wixpress", "example.", "domain.com", "email.com", "yourdomain", "godaddy", "squarespace", "wordpress", "schema.org", "sentry.io", "u003e")
EMAIL = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9\-]+(?:\.[a-zA-Z0-9\-]+)*\.[a-zA-Z]{2,}")

def fetch(url, t=10):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t, context=ctx)
        if "html" not in (r.headers.get("content-type") or ""):
            return ""
        return r.read(600000).decode("utf-8", "ignore")
    except Exception:
        return ""

def root(url):
    u = urlparse(url if "//" in url else "http://" + url)
    return "%s://%s" % (u.scheme or "https", u.netloc), u.netloc.lower().replace("www.", "")

def emails_from(h, dom):
    h = html.unescape(h)
    h = h.replace("[at]", "@").replace("(at)", "@")
    out = set()
    for m in EMAIL.findall(h):
        m = m.lower().strip(".")
        if m.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".js", ".css")):
            continue
        if any(b in m for b in BAD_DOM):
            continue
        out.add(m)
    return out

mx_cache = {}
def has_mx(d):
    if d in mx_cache: return mx_cache[d]
    try:
        o = subprocess.run(["dig", "+short", "+time=3", "+tries=1", "MX", d], capture_output=True, text=True, timeout=10).stdout.strip()
        ok = bool(o) and o != "0 ."
    except Exception:
        ok = False
    mx_cache[d] = ok
    return ok

def seo(home):
    low = home.lower()
    s = {}
    s["title"] = (re.search(r"<title[^>]*>(.*?)</title>", home, re.I | re.S) or [0, ""])[1].strip()[:90] if home else ""
    s["has_schema"] = "application/ld+json" in low
    s["local_schema"] = bool(re.search(r'"@type"\s*:\s*"?\[?"?(LocalBusiness|HomeAndConstructionBusiness|GeneralContractor|Contractor|Organization)', home, re.I))
    s["has_faq"] = "faq" in low or "frequently asked" in low
    s["h1"] = len(re.findall(r"<h1", low))
    s["meta_desc"] = 'name="description"' in low or "name='description'" in low
    s["blog"] = bool(re.search(r'href="[^"]*(blog|news|articles|resources)', low))
    s["canonical"] = "rel=\"canonical\"" in low
    s["gen"] = (re.search(r'name="generator"\s+content="([^"]+)"', home, re.I) or [0, ""])[1][:30]
    return s

def work(p):
    web = p.get("website") or ""
    if not web: return None
    base, dom = root(web)
    home = fetch(base)
    if not home:
        home = fetch(web)
    if not home: return None
    found = emails_from(home, dom)
    paths = re.findall(r'href=["\']([^"\']*(?:contact|about|team|connect|reach|estimate|quote)[^"\']*)["\']', home, re.I)
    tried = set()
    for pth in paths:
        if len(tried) >= 3: break
        u = urljoin(base + "/", pth)
        if urlparse(u).netloc.lower().replace("www.", "") != dom or u in tried: continue
        tried.add(u)
        found |= emails_from(fetch(u), dom)
    if not tried:
        for pth in ("/contact", "/contact-us", "/about"):
            found |= emails_from(fetch(base + pth), dom)
            if found: break
    good = []
    for e in sorted(found):
        ed = e.split("@")[1]
        local = e.split("@")[0]
        on_dom = ed.replace("www.", "") == dom or dom.endswith(ed) or ed.endswith(dom)
        if not has_mx(ed): continue
        good.append({"email": e, "on_domain": on_dom, "role": local in GENERIC})
    return {"email_candidates": good, "seo": seo(home), "domain": dom}

def keep(p):
    rc = p.get("review_count") or 0
    rt = p.get("review_rating") or 0
    if p.get("status") != "OPERATIONAL": return False
    if not p.get("website"): return False
    if not (20 <= rc <= 500): return False
    if rt < 4.0: return False
    if BIG.search(p.get("title") or ""): return False
    if any(x in (p.get("website") or "") for x in ("facebook.com", "yelp.com", "instagram.com", "homeadvisor", "angi.com", "houzz.com")): return False
    return True

seen = set(); cand = []
for p in places:
    k = p.get("place_id")
    if k in seen or not keep(p): continue
    seen.add(k); cand.append(p)
print("candidates after filter:", len(cand), "of", len(places), file=sys.stderr)

with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(lambda p: (p, work(p)), cand))

rows = []
for p, r in res:
    if not r: continue
    rows.append({
        "company": p["title"], "category": p.get("category"), "city": (p.get("complete_address") or {}).get("city"),
        "state": (p.get("complete_address") or {}).get("state"), "country": p.get("country_iso"),
        "reviews": p.get("review_count"), "rating": p.get("review_rating"), "phone": p.get("phone"),
        "website": p.get("website"), "maps": p.get("link"), **r})
json.dump(rows, open(S + "/enriched.json", "w"), indent=1)
print("reachable sites:", len(rows), "with >=1 email:", sum(1 for r in rows if r["email_candidates"]), file=sys.stderr)

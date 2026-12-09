"""For reachable sites with no published email, guess role mailboxes and keep only SMTP-verified ones on non-catch-all domains."""
import json, os, random, smtplib, string, subprocess
from concurrent.futures import ThreadPoolExecutor
S = os.environ.get("SEO_RAW", "data/prospects/raw2")
rows = json.load(open(S + "/enriched.json")); smtp = json.load(open(S + "/smtp.json"))
def mx(d):
    o = subprocess.run(["dig", "+short", "+time=3", "+tries=1", "MX", d], capture_output=True, text=True).stdout.split("\n")
    l = sorted([(int(x.split()[0]), x.split()[1].rstrip(".")) for x in o if len(x.split()) == 2 and x.split()[0].isdigit()])
    return l[0][1] if l else None
def rcpt(h, a):
    try:
        s = smtplib.SMTP(timeout=12); s.connect(h, 25); s.ehlo("mail.aperturecm.in"); s.mail("hello@aperturecm.in"); c, _ = s.rcpt(a); s.quit(); return c
    except Exception: return -1
def go(r):
    if any(smtp.get(c["email"]) in ("valid", "catch-all") for c in r["email_candidates"]): return None
    d = r["domain"]; h = mx(d)
    if not h: return None
    rnd = "".join(random.choices(string.ascii_lowercase, k=14)) + "@" + d
    c2 = rcpt(h, rnd)
    if c2 == -1 or 200 <= c2 < 300: return None  # unreachable or catch-all
    for loc in ("info", "contact", "office", "hello", "admin", "sales", "estimates"):
        a = "%s@%s" % (loc, d)
        c = rcpt(h, a)
        if 200 <= c < 300: return (d, a)
    return None
with ThreadPoolExecutor(12) as ex: res = [x for x in ex.map(go, rows) if x]
json.dump(dict(res), open(S + "/guessed.json", "w"), indent=1)
print(len(res), "guessed+verified")

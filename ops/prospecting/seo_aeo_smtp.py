import json, smtplib, subprocess, random, string, socket
from concurrent.futures import ThreadPoolExecutor
import os
S=os.environ.get("SEO_RAW","data/prospects/raw")
rows=json.load(open(S+"/enriched.json"))
FREE=("gmail.com","yahoo.com","outlook.com","hotmail.com","icloud.com","aol.com","bigpond.com","live.com","msn.com")
mxc={}
def mx(d):
    if d in mxc: return mxc[d]
    o=subprocess.run(["dig","+short","+time=3","+tries=1","MX",d],capture_output=True,text=True).stdout.split("\n")
    l=sorted([(int(x.split()[0]),x.split()[1].rstrip(".")) for x in o if len(x.split())==2 and x.split()[0].isdigit()])
    mxc[d]=l[0][1] if l else None; return mxc[d]
def rcpt(host,addr):
    try:
        s=smtplib.SMTP(timeout=12); s.connect(host,25); s.ehlo("mail.aperturecm.in")
        s.mail("hello@aperturecm.in"); c,_=s.rcpt(addr); s.quit(); return c
    except Exception as e: return -1
def check(e):
    d=e.split("@")[1]
    if d in FREE: return ("free-unverifiable",None)
    h=mx(d)
    if not h: return ("no-mx",None)
    c=rcpt(h,e)
    if c==-1: return ("unknown",None)
    if 200<=c<300:
        rnd="".join(random.choices(string.ascii_lowercase,k=14))+"@"+d
        c2=rcpt(h,rnd)
        return ("catch-all" if 200<=c2<300 else "valid",None)
    if 500<=c<600: return ("invalid",None)
    return ("unknown",None)
allem=sorted({c["email"] for r in rows for c in r["email_candidates"]})
with ThreadPoolExecutor(12) as ex: out=dict(zip(allem,[x[0] for x in ex.map(check,allem)]))
json.dump(out,open(S+"/smtp.json","w"),indent=1)
from collections import Counter; print(len(allem),Counter(out.values()))

import csv,json,re,random,datetime as dt
from urllib.parse import urlparse
from collections import Counter
random.seed(7)
rows=[x for x in csv.DictReader(open("data/prospects/seo_aeo_remodelers_us_au_2026-12-09.csv")) if x["email_confidence"][0] in "AB"]
pl={p["title"]:p for p in json.load(open("data/prospects/raw/places.json"))}
US={"CA":-8,"OR":-8,"WA":-8,"ID":-7,"UT":-7,"CO":-7,"AZ":-7,"TX":-6,"MN":-6,"MO":-6,"KS":-6,"TN":-6,"IN":-5,"OH":-5,"NC":-5,"SC":-5,"GA":-5,"FL":-5,"VA":-5,"NY":-5}
AU={"NSW":11,"VIC":11,"ACT":11,"TAS":11,"QLD":10,"SA":10.5,"WA":8,"NT":9.5}
auq={"Sydney":"NSW","Melbourne":"VIC","Brisbane":"QLD","Perth":"WA","Adelaide":"SA","Gold Coast":"QLD","Canberra":"ACT","Newcastle":"NSW"}
fullus={"California":"CA","Oregon":"OR","Washington":"WA","Idaho":"ID","Colorado":"CO","Texas":"TX","Minnesota":"MN","Missouri":"MO","Kansas":"KS","Tennessee":"TN","Ohio":"OH","North Carolina":"NC","South Carolina":"SC","Georgia":"GA","Florida":"FL","Virginia":"VA","New York":"NY"}
fullau={"New South Wales":"NSW","Victoria":"VIC","Australian Capital Territory":"ACT","Queensland":"QLD","Western Australia":"WA","South Australia":"SA"}
def tz(r):
    p=pl.get(r["company"]) or {}; q=p.get("company_id") or ""
    cty=r["country"] or ("AU" if ".au" in r["website"] else "US")
    if cty=="AU":
        st=fullau.get(r["state"]) or next((v for k,v in auq.items() if k in q),None) or "NSW"
        return "AU",AU[st],st
    st=fullus.get(r["state"])
    if not st:
        m=re.search(r",\s*([A-Z]{2})\b",q) or re.search(r",\s*([A-Z]{2})\s+\d{5}",p.get("address") or "")
        st=m.group(1) if m else None
    return "US",US.get(st,-6),st or "?"
ROLE={"info","contact","hello","office","sales","admin","enquiries","inquiries","enquiry","service","team","support","mail","estimates","quotes","quote","projects","design","remodel","remodeling"}
FREE=("gmail.com","yahoo.com","outlook.com","hotmail.com","icloud.com","aol.com")
def first(r):
    l,d=r["email"].lower().split("@")
    if l in ROLE or d in FREE or not re.fullmatch(r"[a-z]{3,12}",l): return None
    return l.capitalize() if r["email_type"].startswith("personal") else None
def hook(r,dom):
    g=r["seo_aeo_gaps"]; city=r["city"] or "your city"
    if "no schema" in g and "no FAQ" in g: return f"Your site, {dom}, has no structured data and no FAQ content, so AI tools have little to quote about you."
    if "no schema" in g: return f"Your site, {dom}, has no structured data, so Google and AI tools struggle to tell what you do and where."
    if "no FAQ" in g: return f"Your site, {dom}, has no FAQ content, which is what AI answers like ChatGPT and Google AI Overviews quote."
    if "city missing" in g: return f"Your homepage title on {dom} never mentions {city}, so it can't rank for local searches."
    return f"Your site, {dom}, has gaps in how Google and AI tools read your pages."
rows.sort(key=lambda r:(r["email_confidence"][0],-float(r["score"])))
days=[dt.date(2026,12,d) for d in (10,11,14,15,16,17,18)]
per=18; out=[]
for i,r in enumerate(rows):
    day=days[min(i//per,len(days)-1)]
    c,off,st=tz(r)
    mins=random.randint(9*60+5,11*60+25)
    local=dt.datetime.combine(day,dt.time(mins//60,mins%60))
    utc=local-dt.timedelta(hours=off)
    dom=urlparse(r["website"]).netloc.replace("www.","")
    co=re.sub(r"\s*[-|,].*$","",r["company"]).strip(); co=re.sub(r"\s+(LLC|Inc\.?|Pty Ltd|PTY LTD)$","",co)
    n=first(r)
    h=hook(r,dom); h=h[0].upper()+h[1:]
    body=f"""Hi {n or co+" team"},

We rank #3 on Google for "AI automation agency Gurugram" with a site we built and optimised ourselves. We do the same for local businesses, on Google and in ChatGPT answers.

For a Bangalore interior design firm, we grew Google impressions 42% in 4 weeks.

{h} We can fix that.

Open to a 15-minute call? https://calendly.com/aperture_inc/30min

Best,
Sanidhya
Aperture Studio | www.aperturecm.in"""
    out.append({"n":i+1,"tier":r["email_confidence"][0],"company":r["company"],"to":r["email"],"subject":f"{co} and Google search","body":body,"country":c,"state":st,"local_send":local.strftime("%Y-%m-%d %H:%M"),"send_at_utc":utc.strftime("%Y-%m-%dT%H:%M:%SZ"),"send_at_ist":(utc+dt.timedelta(hours=5.5)).strftime("%Y-%m-%d %H:%M")})
json.dump(out,open("data/prospects/seo_aeo_send_plan_2026-12-09.json","w"),indent=1)
w=csv.DictWriter(open("data/prospects/seo_aeo_send_plan_2026-12-09.csv","w",newline=""),fieldnames=[k for k in out[0] if k!="body"],extrasaction="ignore");w.writeheader();w.writerows(out)
print(len(out),Counter(o["country"] for o in out),sum(o["state"]=="?" for o in out))
print(sorted(Counter(o["send_at_ist"][:10] for o in out).items()))
print(out[0]["body"]);print(out[0]["local_send"],out[0]["send_at_ist"])

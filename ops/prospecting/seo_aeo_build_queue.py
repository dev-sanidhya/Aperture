import json,glob,random,datetime as dt
random.seed(11)
plan={x["n"]:x for x in json.load(open("data/prospects/seo_aeo_send_plan_2026-12-09.json"))}
ids={}
for f in glob.glob("data/prospects/draft_ids_*.json"):
    for x in json.load(open(f)): ids[x["n"]]=x["draft_id"]
US={"CA":-8,"OR":-8,"WA":-8,"ID":-7,"UT":-7,"CO":-7,"AZ":-7,"TX":-6,"MN":-6,"MO":-6,"KS":-6,"TN":-6,"IN":-5,"OH":-5,"NC":-5,"SC":-5,"GA":-5,"FL":-5,"VA":-5,"NY":-5,"?":-6}
AU={"NSW":11,"VIC":11,"ACT":11,"TAS":11,"QLD":10,"SA":10.5,"WA":8,"NT":9.5}
now=dt.datetime.utcnow()
q=[];used=set()
for n,p in sorted(plan.items()):
    if p["country"]=="US":
        off=US.get(p["state"],-6); day=dt.date(2026,12,9)
        lo,hi=9*60+30,15*60+30
    else:
        off=AU.get(p["state"],11); day=dt.date(2026,12,10)
        lo,hi=9*60+5,11*60+25
    while True:
        m=random.randint(lo,hi)
        loc=dt.datetime.combine(day,dt.time(m//60,m%60)); utc=loc-dt.timedelta(hours=off)
        k=utc.strftime("%Y%m%d%H%M")
        if k not in used and utc>now+dt.timedelta(minutes=12): used.add(k);break
    q.append({"n":n,"to":p["to"],"company":p["company"],"draft_id":ids[n],"country":p["country"],"local_send":loc.strftime("%a %Y-%m-%d %H:%M"),"send_at_utc":utc.strftime("%Y-%m-%dT%H:%M:00Z"),"status":"pending"})
q.sort(key=lambda x:x["send_at_utc"])
json.dump(q,open("data/prospects/send_queue.json","w"),indent=1)
us=[x for x in q if x["country"]=="US"]; au=[x for x in q if x["country"]=="AU"]
print(len(q),"US",len(us),us[0]["send_at_utc"],us[-1]["send_at_utc"],"AU",len(au),au[0]["send_at_utc"],au[-1]["send_at_utc"])

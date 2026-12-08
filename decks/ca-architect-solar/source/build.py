"""Builds three ROI decks (CA firm, architect, solar) from the Indore Solar deck's theme.
Run: python3 build.py   (writes ca.html, architect.html, solar.html next to this file)"""
import re, pathlib
here = pathlib.Path(__file__).parent
base = (here / "../../indore-solar/source/deck.html").read_text()
css = re.search(r"<style>(.*?)</style>", base, re.S).group(1)
syms = re.search(r"(<svg width=\"0\".*?</svg>)", base, re.S).group(1)
css += """
.cb{display:flex;flex-direction:column;gap:12px;padding:24px 30px}
.m{max-width:82%;padding:12px 20px;font-size:23px;line-height:1.3;border:3px solid var(--ink)}
.m.u{background:var(--card);align-self:flex-start}.m.b{background:var(--or);align-self:flex-end;font-weight:600}
.rt{display:grid;grid-template-columns:1fr 330px 200px;gap:20px;align-items:center;padding:22px 0;border-bottom:2px solid #3a3731}
.rt h3{font-size:32px;font-weight:700}.rt p{font-size:23px;color:#bdb7ad;margin-top:6px;line-height:1.3}
.rt .calc{font-family:'JetBrains Mono',monospace;font-size:19px;letter-spacing:.06em;color:#8a857c;text-transform:uppercase}
.rt .v{font-family:'Archivo Black',sans-serif;font-size:44px;color:var(--or);text-align:right}
"""
D = {
"ca": dict(
 file="ca.html", title="Aperture for CA firms", who="chartered accountant offices", fee="30,000",
 h1="EVERY ENQUIRY BOOKED.<br><span class=or>PARTNER TIME PROTECTED.</span>",
 sub="An assistant on WhatsApp and Google that fills your calendar with the right appointments and sends each one to the right person.",
 probs=[("Calls to book calls","Staff lose hours on back and forth just to fix one slot."),("After-hours silence","Night and Sunday enquiries wait until Monday, and go elsewhere."),("Everything lands on the partner","Unqualified enquiries eat senior time."),("Clashes and no-shows","Double bookings, no reminders, empty slots.")],
 steps=[("chat","Enquiry","WhatsApp and Google"),("bolt","Instant reply","Any hour, any language"),("check","Qualify","Service, entity, urgency"),("cal","Book","9 to 6, Mon to Sat, right associate, no clash"),("send","Notify","Email, WhatsApp, group, reminder")],
 chat=[("u","Hi, I need GST filing help for my firm"),("b","Happy to help. Is it a proprietorship or a company? How many invoices a month?"),("u","Pvt Ltd, around 80"),("b","Thanks. I can book you with our GST associate. Tomorrow 11:00 or 4:00?"),("u","11 works"),("b","Booked for tomorrow 11:00. I will remind you 30 minutes before.")],
 panel=("Booked","Tomorrow 11:00",[("Service","GST filing"),("Type","Pvt Ltd, ~80 invoices"),("Routed to","GST associate"),("Calendar","Checked, no clash")],["Associate email","Office WhatsApp group","Client reminder"]),
 roi=[("Staff time on booking","390 enquiries x 10 min, 90% handled by the assistant = 58 hrs at ₹300","₹17,500"),("Enquiries no longer missed","15% recovered = 58, 30% book, 35% sign = 6 clients at ₹20,000 a year","₹1,20,000")],
 total="₹1,37,500", ratio="4.6x", be="One extra client a month covers the fee.",
 comp=[("Booking a slot","Staff or a booking link","Conversation, then booked and routed"),("Out of hours","Waits for Monday","Replies instantly"),("Who gets the lead","You assign by hand","Right associate, clash checked"),("Qualifying","A form to fill","Asks the right questions in chat"),("Notifications","Email only","Email, WhatsApp, group, reminder"),("Setup","You configure it","Built around your office")]),
"architect": dict(
 file="architect.html", title="Aperture for architects and interior designers", who="architect and interior design studios", fee="35,000",
 h1="ONLY SERIOUS CLIENTS<br><span class=or>REACH YOUR CALENDAR.</span>",
 sub="An assistant that talks to every enquiry first, checks budget and scope, and books a call only when the project is a real fit.",
 probs=[("First calls that go nowhere","Hours spent on people with no budget or a wrong scope."),("Slow replies lose projects","The studio that answers first usually wins the brief."),("Details lost in chat","Budget, city, timeline and plans scattered across messages."),("No clean pipeline","Hard to see who is warm, who is cold, who is next.")],
 steps=[("chat","Enquiry","Instagram, WhatsApp, website"),("check","Qualify","Budget, scope, city, timeline"),("layers","Score","Fit or not fit, with reasons"),("cal","Book","Only fits get a call slot"),("folder","CRM","Brief and chat saved to the lead")],
 chat=[("u","Planning to redo my 3BHK, interiors and furniture"),("b","Lovely. Which city, and roughly what budget range are you thinking?"),("u","Indore, around 12 lakh"),("b","Good fit for us. When do you plan to start?"),("u","In about 2 months"),("b","Great. A 20 minute call with the design team: Thursday 12:00 or Friday 5:00?")],
 panel=("Qualified lead","Fit: high",[("Project","3BHK interiors"),("City","Indore"),("Budget","~₹12 lakh"),("Start","In 2 months")],["Pushed to CRM","Call on designer calendar","Brief attached"]),
 roi=[("Wasted first calls","120 enquiries, 60% not a fit, 30 min each = 36 hrs at ₹1,200","₹43,000"),("Faster reply, more signed","One extra project every quarter at ₹2.5L design fee","₹83,000")],
 total="₹1,26,000", ratio="3.6x", be="The time saved alone covers the fee.",
 comp=[("Qualifying","A form to fill","Asks budget, scope, city in chat"),("Reply speed","When someone is free","Instant, any hour"),("Calendar","Open to everyone","Only fits get a slot"),("Lead record","Name and number","Full brief and chat attached"),("Notifications","Email only","Email, WhatsApp, group, reminder"),("Setup","You configure it","Built around your studio")]),
"solar": dict(
 file="solar.html", title="Aperture for solar companies", who="solar installation companies", fee="40,000",
 h1="FILTER THE LEADS.<br><span class=or>CLOSE THE RIGHT ONES.</span>",
 sub="An assistant that qualifies every enquiry, books site surveys only for viable roofs, and chases documents so files do not stall.",
 probs=[("Surveys on dead leads","Rented homes, shaded roofs and low bills still get a site visit."),("Enquiries go cold","No follow-up after the first call, so they buy elsewhere."),("Documents chased by hand","Bill, Aadhaar and bank details take days of calls."),("Marketing leads mixed with sales leads","Nobody knows which are ready to buy.")],
 steps=[("chat","Enquiry","Ads, Instagram, WhatsApp, calls"),("check","Qualify","Bill, own roof, load, budget"),("layers","Filter","Marketing lead or sales lead"),("cal","Survey","Booked for viable roofs only"),("doc","Documents","Requested and chased until done")],
 chat=[("u","Hi, I want solar for my home"),("b","Great. What is your monthly electricity bill, roughly?"),("u","About 4,500"),("b","Do you own the house, with a free roof?"),("u","Yes, own it"),("b","Perfect. A free site survey: Thursday 10:00 or Friday 3:00?")],
 panel=("Sales lead","Ready to buy",[("Bill","₹4,500 a month"),("Roof","Owned, open"),("Survey","Thursday 10:00"),("Next","Documents requested")],["Survey team calendar","Lead in CRM","Customer reminder"]),
 roi=[("Surveys not wasted","150 enquiries, 40% not viable, 30 surveys avoided at ₹1,000","₹30,000"),("Coordinator time","Document chasing and follow-ups, 40 hrs at ₹300","₹12,000"),("Follow-up that closes","3 extra installs a month at ₹20,000 margin","₹60,000")],
 total="₹1,02,000", ratio="2.5x", be="One extra install plus the time saved covers the fee.",
 comp=[("Lead filtering","Manual, or a score you set up","Qualifies in chat, marks marketing or sales"),("Site survey","Booked for everyone","Only for viable roofs"),("Follow-up","Reminders you write","Automatic nurture schedule"),("Documents","Chased by hand","Requested and chased by the assistant"),("Notifications","Email only","Email, WhatsApp, group, reminder"),("Setup","You configure it","Built around your installs")]),
}
def ico(n): return f'<svg><use href="#i-{n}"/></svg>'
def hd(sec,dark=False): return f'<div class="hd"><b>Aperture</b><span>{sec}</span><span>aperturecm.in</span></div>'
def ft(n): return f'<div class="ft"><span>Sample figures are illustrative</span><span>{n:02d}</span></div>'
def build(d):
    s=[]
    s.append(f'''<section class="s dark" style="padding:0">{hd("AI automation and software studio")}
<div style="position:absolute;left:104px;top:190px;width:1200px"><div class="ey">For {d["who"]}</div>
<h1 style="font-size:100px;line-height:.98;color:#F2EEE7">{d["h1"]}</h1>
<p style="font-size:34px;line-height:1.4;color:#d8d2c8;margin-top:36px;width:900px">{d["sub"]}</p></div>
<div style="position:absolute;right:-200px;top:90px;width:800px;height:800px;background:var(--or);transform:rotate(7deg);display:flex;align-items:center;justify-content:center"><svg style="width:640px;height:640px;transform:rotate(-7deg)"><use href="#shutter"/></svg></div>
<div class="ft"><span>Value, ROI and pricing</span><span>December 2026</span></div></section>''')
    cards="".join(f'<div class="box pc"><div class="pn">0{i+1}</div><h3>{t}</h3><p>{p}</p></div>' for i,(t,p) in enumerate(d["probs"]))
    s.append(f'''<section class="s">{hd("The problem today")}<div class="ey">The problem today</div>
<h2>Where the <span class="hl">hours</span> go</h2><div class="cols" style="grid-template-columns:repeat(4,1fr);margin-top:80px">{cards}</div>{ft(2)}</section>''')
    steps="".join(f'<div class="box step"><div class="ico f" style="margin-bottom:22px">{ico(i)}</div><div class="n">0{k+1}</div><h3>{t}</h3><p>{p}</p></div>' for k,(i,t,p) in enumerate(d["steps"]))
    s.append(f'''<section class="s dark">{hd("What Aperture does")}<div class="ey">What Aperture does</div>
<h2>One assistant. <span class="or">Five jobs.</span></h2><div class="cols" style="grid-template-columns:repeat(5,1fr);margin-top:80px">{steps}</div>{ft(3)}</section>''')
    msgs="".join(f'<div class="m {k}">{t}</div>' for k,t in d["chat"])
    pt,ps,rows,notes=d["panel"]
    rws="".join(f'<div class="row"><span style="color:var(--gray)">{a}</span><b>{b}</b></div>' for a,b in rows)
    nts="".join(f'<span class="st k" style="margin:0 10px 10px 0;display:inline-block">{n}</span>' for n in notes)
    s.append(f'''<section class="s">{hd("What it looks like")}<div class="ey">What it looks like</div>
<h2 style="font-size:84px">Enquiry to <span class="hl">booked</span></h2>
<div style="display:grid;grid-template-columns:1.1fr .9fr;gap:60px;margin-top:40px">
<div class="box"><div class="win"><span class="dot"></span><span class="dot o"></span><span class="dot r"></span>&nbsp;WhatsApp &middot; sample data</div><div class="cb">{msgs}</div></div>
<div class="box"><div class="win"><span class="dot o"></span>&nbsp;{pt} &middot; sample data</div><div style="padding:30px"><div class="big" style="font-size:54px">{ps}</div><div style="margin-top:22px">{rws}</div><div class="mono" style="font-size:17px;color:var(--gray);margin:26px 0 14px">Notified automatically</div>{nts}</div></div></div>{ft(4)}</section>''')
    rr="".join(f'<div class="rt"><div><h3>{a}</h3><p>{b}</p></div><div></div><div class="v">{c}</div></div>' for a,b,c in d["roi"])
    rr=rr.replace('<div></div>','')  # simplify to 2 columns
    rr=rr.replace('class="rt"','class="rt" style="grid-template-columns:1fr 230px"')
    s.append(f'''<section class="s dark">{hd("ROI")}<div class="ey">Return on investment</div>
<h2 style="font-size:84px">Value every month, <span class="or">in rupees</span></h2>
<div style="display:grid;grid-template-columns:1.5fr 1fr;gap:70px;margin-top:40px"><div>{rr}<div class="rt" style="grid-template-columns:1fr 330px;border-bottom:none"><div><h3 class="or">Monthly value, approx.</h3></div><div class="v" style="font-size:60px">{d["total"]}</div></div></div>
<div class="box" style="padding:44px;align-self:start"><div class="mono" style="font-size:18px;color:#bdb7ad">Fee &#8377;{d["fee"]} a month</div><div class="big or" style="font-size:150px;margin:18px 0">{d["ratio"]}</div><p style="font-size:30px;line-height:1.3">value for every rupee spent.</p><p style="font-size:26px;color:#bdb7ad;margin-top:24px;line-height:1.35"><b style="color:#F2EEE7">Break-even:</b> {d["be"]}</p></div></div>
<p style="position:absolute;left:104px;bottom:100px;font-size:22px;color:#8a857c;width:1400px">Illustrative assumptions, not guarantees. On the demo call we replace them with your own numbers.</p>{ft(5)}</section>''')
    cr="".join(f'<tr><td style="font-weight:700">{a}</td><td style="color:var(--gray)">{b}</td><td style="background:#f8dcc8;font-weight:700">{c}</td></tr>' for a,b,c in d["comp"])
    s.append(f'''<section class="s">{hd("Why not just a CRM")}<div class="ey">Why not just a CRM</div>
<h2 style="font-size:84px">A tool you set up, or <span class="hl">a system built for you</span></h2>
<div class="box" style="margin-top:50px;background:var(--card)"><table><tr><th></th><th>Off-the-shelf CRM</th><th>Aperture</th></tr>{cr}</table></div>{ft(6)}</section>''')
    s.append(f'''<section class="s dark">{hd("Pricing and next step")}<div class="ey">Pricing and next step</div>
<h2 style="font-size:84px">One price. <span class="or">All inclusive.</span></h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:70px;margin-top:56px">
<div class="box" style="padding:48px"><div class="mono" style="font-size:18px;color:#bdb7ad">Starting at, per month</div><div class="big or" style="font-size:130px;margin:16px 0 8px">&#8377;{d["fee"]}</div><p style="font-size:24px;color:#bdb7ad">Plus GST. Final price depends on your enquiry volume and channels.</p>
<div style="margin-top:34px"><div class="row"><span>WhatsApp and messaging costs</span><b>Included</b></div><div class="row"><span>AI and API costs</span><b>Included</b></div><div class="row"><span>Platform and hosting</span><b>Included</b></div></div></div>
<div><div class="li"><div class="ico f">{ico("phone")}</div><div><h3>20 minute custom demo</h3><p>Your own workflow, shown live. No generic slides.</p></div></div>
<div class="li"><div class="ico f">{ico("cal")}</div><div><h3>Built around your office</h3><p>Your hours, your people, your channels.</p></div></div>
<div class="li"><div class="ico f">{ico("shield")}</div><div><h3>We stay with you</h3><p>Someone sits down and tunes it. No ticket queue.</p></div></div></div></div>
<div style="position:absolute;right:-200px;bottom:-200px;width:360px;height:360px;background:var(--or);transform:rotate(7deg);display:flex;align-items:center;justify-content:center"><svg style="width:260px;height:260px;transform:rotate(-7deg)"><use href="#shutter"/></svg></div>{ft(7)}</section>''')
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{d["title"]}</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=Archivo+Black&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet"><style>{css}</style></head><body>{syms}{"".join(s)}</body></html>'
for k,d in D.items(): (here/d["file"]).write_text(build(d))

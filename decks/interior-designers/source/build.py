"""Builds the Meta automation deck for interior designers from the Indore Solar deck theme.
Run: python3 build.py   (writes deck.html next to this file)"""
import re, pathlib
here = pathlib.Path(__file__).parent
base = (here / "../../indore-solar/source/deck.html").read_text()
css = re.search(r"<style>(.*?)</style>", base, re.S).group(1)
syms = re.search(r"(<svg width=\"0\".*?</svg>)", base, re.S).group(1)
css += """
.cb{display:flex;flex-direction:column;gap:12px;padding:24px 30px}
.m{max-width:84%;padding:12px 20px;font-size:23px;line-height:1.3;border:3px solid var(--ink)}
.m.u{background:var(--card);align-self:flex-start}.m.b{background:var(--or);align-self:flex-end;font-weight:600}
.dark .m{border-color:#F2EEE7}.dark .m.u{background:#1d1b17}.dark .m.b{border-color:var(--or);color:var(--ink)}
.rt{display:grid;grid-template-columns:1fr 220px;gap:20px;align-items:center;padding:18px 0;border-bottom:2px solid #3a3731}
.rt h3{font-size:31px;font-weight:700}.rt p{font-size:21px;color:#bdb7ad;margin-top:6px;line-height:1.3}
.rt .v{font-family:'Archivo Black',sans-serif;font-size:42px;color:var(--or);text-align:right}
.tier{padding:40px 38px;display:flex;flex-direction:column}
.tier .nm{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:20px;letter-spacing:.12em;text-transform:uppercase;color:var(--or)}
.tier .pr{font-family:'Archivo Black',sans-serif;font-size:76px;line-height:1;margin:16px 0 4px}
.tier .pm{font-size:22px;color:var(--gray);margin-bottom:22px}
.tier .it{font-size:25px;padding:11px 0;border-bottom:2px solid #cfc9be;line-height:1.25}
.tier .vr{margin-top:auto;padding-top:22px;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:20px;letter-spacing:.08em;text-transform:uppercase}
.tier.hi{background:var(--or)}.tier.hi .nm,.tier.hi .pm{color:var(--ink)}.tier.hi .it{border-color:#0b0b0a55}
.k4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
"""
def ico(n): return f'<svg><use href="#i-{n}"/></svg>'
def hd(sec): return f'<div class="hd"><b>Aperture</b><span>{sec}</span><span>aperturecm.in</span></div>'
def ft(n,t="Sample data and illustrative figures"): return f'<div class="ft"><span>{t}</span><span>{n:02d}</span></div>'
def li(i,h,p): return f'<div class="li"><div class="ico f">{ico(i)}</div><div><h3>{h}</h3><p>{p}</p></div></div>'
S=[]
# 1 cover
S.append(f'''<section class="s dark" style="padding:0">{hd("AI automation and software studio")}
<div style="position:absolute;left:104px;top:190px;width:1250px"><div class="ey">For interior designers and design studios</div>
<h1 style="font-size:104px;line-height:.98;color:#F2EEE7">EVERY META LEAD<br><span class="or">ANSWERED IN SECONDS.</span></h1>
<p style="font-size:34px;line-height:1.4;color:#d8d2c8;margin-top:36px;width:960px">Instagram and Facebook automation that replies, qualifies and books site visits for you. Plus the team workflow and a voice agent for the calls you miss.</p></div>
<div style="position:absolute;right:-200px;top:90px;width:800px;height:800px;background:var(--or);transform:rotate(7deg);display:flex;align-items:center;justify-content:center"><svg style="width:640px;height:640px;transform:rotate(-7deg)"><use href="#shutter"/></svg></div>
<div class="ft"><span>Value, ROI and pricing</span><span>December 2026</span></div></section>''')
# 2 problems
P=[("Slow replies lose briefs","The studio that answers first usually wins the project."),("Comments go unanswered","Reels get 'price?' and 'details' and nobody replies."),("Bad-fit leads eat calls","Hours spent on no budget or the wrong scope."),("Details lost in chat","Budget, city, plan and timeline scattered across DMs.")]
cards="".join(f'<div class="box pc"><div class="pn">0{i+1}</div><h3>{t}</h3><p>{p}</p></div>' for i,(t,p) in enumerate(P))
S.append(f'''<section class="s">{hd("The problem today")}<div class="ey">The problem today</div>
<h2>Where Meta <span class="hl">leads leak</span></h2><div class="cols" style="grid-template-columns:repeat(4,1fr);margin-top:80px">{cards}</div>{ft(2)}</section>''')
# 3 how it works
ST=[("insta","Ad or reel","Instagram and Facebook"),("chat","Instant reply","DM or WhatsApp, any hour"),("check","Qualify","City, scope, budget, timeline"),("layers","Score","Fit or not fit, with reasons"),("cal","Book","Site visit on the designer's calendar")]
steps="".join(f'<div class="box step"><div class="ico f" style="margin-bottom:22px">{ico(i)}</div><div class="n">0{k+1}</div><h3>{t}</h3><p>{p}</p></div>' for k,(i,t,p) in enumerate(ST))
S.append(f'''<section class="s dark">{hd("Meta automation")}<div class="ey">Meta automation</div>
<h2>One flow. <span class="or">Five steps.</span></h2><div class="cols" style="grid-template-columns:repeat(5,1fr);margin-top:80px">{steps}</div>
<p style="font-size:27px;color:#bdb7ad;margin-top:60px">Every lead lands in one CRM with the full chat attached.</p>{ft(3,"Aperture")}</section>''')
# 4 comment to DM
S.append(f'''<section class="s">{hd("Meta automation / comments")}
<div class="split" style="justify-content:space-between"><div style="width:800px"><div class="ey">Comment to DM</div>
<h2 style="font-size:90px">Comments<br>become <span class="hl">leads.</span></h2>
<p class="sub" style="margin-bottom:44px">Someone comments on your reel. The assistant opens a DM within seconds.</p>
{li("insta","Keyword triggers","'PLAN' or 'PRICE' gets an instant DM")}{li("chat","Story and DM replies","Answered any hour, in your tone")}{li("bolt","Lead forms to WhatsApp","Ad leads contacted in a minute")}</div>
<div class="box" style="width:880px;padding:0"><div class="win"><span class="dot"></span><span class="dot o"></span><span class="dot r"></span><span style="margin-left:14px">Instagram / @yourstudio / sample</span></div>
<div style="padding:24px 30px 0;display:flex;gap:20px"><div style="width:230px;height:230px;background:var(--or);border:3px solid var(--ink);display:flex;align-items:center;justify-content:center"><svg style="width:90px;height:90px;stroke:var(--ink);fill:none;stroke-width:1.6"><use href="#i-home"/></svg></div>
<div style="flex:1;font-size:24px;line-height:1.35"><b>Reel: 3BHK makeover, 45 days</b><div style="margin-top:12px;color:var(--gray)">Comment <b style="color:var(--ink)">PLAN</b> for a free estimate</div><div style="margin-top:16px;border-top:2px solid #cfc9be;padding-top:12px;font-size:22px"><b>riya.m</b> PLAN<br><b>karan_s</b> plan pls<br><b>ananya.d</b> PLAN</div></div></div>
<div style="padding:20px 30px 30px"><div class="bb" style="border:3px solid var(--ink);background:var(--card)"><div class="bl" style="color:var(--or);font-weight:700">DM sent in 5 sec</div><div class="bt" style="font-size:24px">Hi Riya! Which city is the home in, and is it a 2, 3 or 4 BHK?</div></div>
<div style="display:flex;gap:12px;margin-top:18px"><span class="st o">3 DMs sent</span><span class="st">3 chats started</span></div></div></div></div>{ft(4)}</section>''')
# 5 qualify + lead card
chat=[("u","Hi, saw your ad. Need interiors for my flat"),("b","Lovely. Which city, and 2, 3 or 4 BHK?"),("u","Pune, 3BHK, around 1,300 sqft"),("b","Great. What budget range are you thinking?"),("u","About 14 lakh, start in 2 months"),("b","Good fit. Site visit Saturday 11:00 or Sunday 4:00?")]
msgs="".join(f'<div class="m {k}">{t}</div>' for k,t in chat)
rows=[("Project","3BHK full interiors"),("City","Pune, 1,300 sqft"),("Budget","~14 lakh"),("Start","In 2 months"),("Source","Instagram ad")]
rws="".join(f'<div class="row"><span style="color:#8a857c">{a}</span><b>{b}</b></div>' for a,b in rows)
S.append(f'''<section class="s dark">{hd("Meta automation / qualify")}<div class="ey">Qualify and book</div>
<h2 style="font-size:84px">Ad lead to <span class="or">booked visit</span></h2>
<div style="display:grid;grid-template-columns:1.1fr .9fr;gap:60px;margin-top:40px">
<div class="box"><div class="win" style="border-color:#F2EEE7"><span class="dot" style="background:#F2EEE7"></span><span class="dot o"></span>&nbsp;WhatsApp &middot; sample data</div><div class="cb">{msgs}</div></div>
<div class="box"><div class="win" style="border-color:#F2EEE7"><span class="dot o"></span>&nbsp;Lead card &middot; sample data</div><div style="padding:30px"><div class="big or" style="font-size:54px">Fit: high</div><div style="margin-top:18px">{rws}</div>
<div style="margin-top:24px"><span class="st o" style="margin-right:10px">Visit Sat 11:00</span><span class="st">In CRM</span></div></div></div></div>{ft(5)}</section>''')
# 6 CRM
kc=[("Hot",[("Riya M.","3BHK Pune, 14 lakh",1),("Neha K.","Villa Jaipur, 40 lakh",1)]),("Warm",[("Karan S.","2BHK Indore",0),("Amit P.","Kitchen, Delhi",0)]),("Cold",[("Sunil R.","Just exploring",0)]),("Not a fit",[("Pooja T.","Budget too low",0)])]
kcols="".join(f'<div class="col" style="min-height:330px"><div class="h"><span>{h}</span><span>{len(c)}</span></div>'+"".join(f'<div class="cd{" al" if a else ""}"><b>{n}</b><span>{t}</span></div>' for n,t,a in c)+'</div>' for h,c in kc)
S.append(f'''<section class="s">{hd("Built in / CRM")}
<div class="split" style="justify-content:space-between"><div style="width:800px"><div class="ey">Built in / Your CRM</div>
<h2 style="font-size:80px">Nothing<br>gets <span class="hl">lost.</span></h2>
<p class="sub" style="margin-bottom:28px;margin-top:18px;font-size:28px">Every lead goes into one CRM, automatically.</p>
{li("folder","Sorted by type","Hot, warm, cold or not a fit")}{li("star","Ranked by priority","Best projects on top")}{li("send","Team told instantly","WhatsApp alert for every hot lead")}{li("shield","Full chat saved","Open any lead and see everything")}</div>
<div class="box" style="width:880px;padding:0"><div class="win"><span class="dot"></span><span class="dot o"></span><span class="dot r"></span><span style="margin-left:14px">Lead CRM / sample</span></div>
<div style="padding:24px"><div class="kb" style="grid-template-columns:repeat(4,1fr)">{kcols}</div>
<div style="margin-top:20px;background:var(--or);padding:14px 20px;font-weight:700;font-size:24px">Team alert: Hot lead Riya M., 3BHK Pune. Call today.</div></div></div></div>{ft(6)}</section>''')
# 7 value
V=[("Fast","Every enquiry gets a reply in seconds, day or night."),("Nothing lost","Every lead is saved in your CRM with the full chat."),("Right clients","Only serious projects reach your calendar."),("Less work","Your team stops chasing and starts designing.")]
vt="".join(f'<div class="box pc" style="padding:40px 32px;min-height:400px"><div class="big or" style="font-size:54px;line-height:1.05;text-transform:uppercase">{a}</div><p style="font-size:31px;margin-top:26px;color:#d8d2c8;line-height:1.35">{b}</p></div>' for a,b in V)
S.append(f'''<section class="s dark">{hd("The value")}<div class="ey">The value</div>
<h2 style="font-size:92px">What you <span class="or">get</span></h2>
<div class="cols" style="grid-template-columns:repeat(4,1fr);margin-top:70px">{vt}</div>
<p class="big" style="font-size:52px;margin-top:90px;text-transform:uppercase">More projects. <span class="or">Less chasing.</span></p>{ft(7,"Aperture")}</section>''')
# 7 ROI
R=[("Enquiries no longer lost","Meta automation","150 a month, 20% slip away, a third recovered, 1 in 4 reaches a call, 1 in 5 signs = 0.5 project at ₹2,00,000 margin","₹1,00,000"),
("Wasted calls and slow replies","Meta automation","30 no-fit calls skipped x 30 min at ₹1,200, plus 16 hrs of first replies at ₹400","₹24,400"),
("Coordination time","Internal workflow","Reminders, quote and payment follow-ups, 30 hrs at ₹300","₹9,000"),
("Missed calls caught","Voice agent","40 missed calls, 16 real, 8 would not call back, 2 visits, 0.4 project at ₹2,00,000","₹80,000")]
rr="".join(f'<div class="rt"><div><div class="mono or" style="font-size:16px;margin-bottom:6px">{b}</div><h3>{a}</h3><p>{c}</p></div><div class="v">{d}</div></div>' for a,b,c,d in R)
S.append(f'''<section class="s dark">{hd("ROI")}<div class="ey">Return on investment</div>
<h2 style="font-size:78px">Value every month, <span class="or">in rupees</span></h2>
<div style="display:grid;grid-template-columns:1.6fr 1fr;gap:64px;margin-top:20px"><div>{rr}</div>
<div class="box" style="padding:38px;align-self:start;margin-top:14px"><div class="mono" style="font-size:17px;color:#bdb7ad">Value per rupee of fee</div>
<div class="row" style="margin-top:14px"><span>Meta automation</span><b class="or" style="font-size:50px;font-family:'Archivo Black'">5.6x</b></div>
<div class="row"><span>+ Workflow</span><b class="or" style="font-size:50px;font-family:'Archivo Black'">4.0x</b></div>
<div class="row" style="border:none"><span>+ Voice agent</span><b class="or" style="font-size:50px;font-family:'Archivo Black'">4.8x</b></div>
<p style="font-size:24px;color:#bdb7ad;margin-top:22px;line-height:1.35"><b style="color:#F2EEE7">Break-even:</b> one extra project every 9 months covers the Meta automation fee.</p></div></div>
<p style="position:absolute;left:104px;bottom:100px;font-size:21px;color:#8a857c;width:1500px">Illustrative assumptions, not guarantees. On the demo call we replace them with your own enquiry volume and margins.</p>{ft(8,"Value is cumulative: Meta ₹1,24,400, with workflow ₹1,33,400, with voice ₹2,13,400")}</section>''')
# 8 internal workflow
kb=[("Enquiry",[("Riya M.","3BHK Pune",1),("Karan S.","2BHK Indore",0)]),("Site visit",[("Ananya D.","Sat 11:00",0)]),("Design",[("Mehta villa","Quote sent, day 3",1)]),("Execution",[("Shah flat","Stage 2 due",0)])]
cols_="".join(f'<div class="col" style="min-height:300px"><div class="h"><span>{h}</span><span>{len(c)}</span></div>'+"".join(f'<div class="cd{" al" if a else ""}"><b>{n}</b><span>{s}</span></div>' for n,s,a in c)+'</div>' for h,c in kb)
S.append(f'''<section class="s">{hd("Add-on / internal workflow")}
<div class="split" style="justify-content:space-between"><div style="width:800px"><div class="ey">Add-on / Internal workflow</div>
<h2 style="font-size:80px">Your team<br>runs on <span class="hl">rails.</span></h2>
<p class="sub" style="margin-bottom:28px;margin-top:18px;font-size:28px">The same system keeps projects moving after the lead signs.</p>
{li("cal","Visit and meeting reminders","Client and designer, automatically")}{li("doc","Quote follow-up","Chased until a yes or a no")}{li("tool","Site and vendor updates","Posted on chat, tracked on one board")}{li("send","Stage payment nudges","Polite reminders before each milestone")}</div>
<div class="box" style="width:880px;padding:0"><div class="win"><span class="dot"></span><span class="dot o"></span><span class="dot r"></span><span style="margin-left:14px">Project board / sample</span></div>
<div style="padding:24px"><div class="kb" style="grid-template-columns:repeat(4,1fr)">{cols_}</div>
<div style="margin-top:20px;background:var(--or);padding:14px 20px;font-weight:700;font-size:24px">Alert: Mehta villa quote unanswered for 3 days. Reminder sent.</div></div></div></div>{ft(8)}</section>''')
# 9 voice agent
vc=[("b","Hi, you have reached the studio. The team is on site. May I take your details?"),("u","Yes, I want to redo my kitchen"),("b","Which city, and roughly what budget?"),("u","Jaipur, about 6 lakh"),("b","Noted. A designer will confirm a visit tomorrow. Anything else?")]
vm="".join(f'<div class="m {k}">{t}</div>' for k,t in vc)
S.append(f'''<section class="s dark">{hd("Add-on / voice agent")}
<div class="split" style="justify-content:space-between"><div style="width:800px"><div class="ey">Add-on / Voice agent</div>
<h2 style="font-size:88px">Busy on site?<br><span class="or">It picks up.</span></h2>
<p class="sub" style="margin-bottom:40px">Calls you cannot take are answered, not lost.</p>
{li("phone","Answers when you are busy","Or after hours, in Hindi and English")}{li("mic","Takes the brief","City, scope, budget, timeline")}{li("cal","Books or hands over","Visit booked, summary on WhatsApp")}</div>
<div class="box" style="width:880px;padding:0"><div class="win" style="border-color:#F2EEE7"><span class="dot o"></span><span style="margin-left:14px">Missed call / 6:40 pm / sample</span></div>
<div class="cb">{vm}</div>
<div style="padding:0 30px 30px"><div class="ba"><div class="bl or">Summary sent to designer</div><div class="bt" style="font-size:23px">Kitchen redo, Jaipur, ~6 lakh. Visit to confirm tomorrow.</div></div></div></div></div>{ft(9)}</section>''')
# 10 pricing
def tier(nm,pr,items,vr,hi=False):
    its="".join(f'<div class="it">{i}</div>' for i in items)
    return f'<div class="box tier{" hi" if hi else ""}"><div class="nm">{nm}</div><div class="pr">&#8377;{pr}</div><div class="pm">per month, excl. GST</div>{its}<div class="vr">{vr}</div></div>'
t1=tier("Meta automation","22,222",["Comment to DM, DM and story replies","Ad lead forms to WhatsApp","Qualify, score and book visits","Central CRM with full chats"],"Value ~₹1.24L &middot; 5.6x")
t2=tier("+ Workflow","33,333",["Everything in Meta automation","Project board and reminders","Quote and payment follow-ups","Team assistant on chat, up to 10"],"Value ~₹1.33L &middot; 4.0x",True)
t3=tier("+ Voice agent","44,444",["Everything in + Workflow","AI answers missed calls","1,500 call minutes a month","1,000 scored calls"],"Value ~₹2.13L &middot; 4.8x")
S.append(f'''<section class="s">{hd("Pricing")}<div class="ey">Pricing</div>
<h2 style="font-size:84px">Start small. <span class="hl">Add as you grow.</span></h2>
<div class="cols" style="grid-template-columns:repeat(3,1fr);margin-top:40px;gap:36px">{t1}{t2}{t3}</div>
<p style="position:absolute;left:104px;bottom:96px;font-size:21px;color:var(--gray);width:1700px;line-height:1.4">One-time setup from &#8377;25,000, quoted at scoping. Extra call minute &#8377;10, extra scored call &#8377;5. Meta ad spend, phone numbers and WhatsApp conversation fees at actual cost.</p>{ft(10,"Aperture")}</section>''')
# 11 next step
NS=[("Step 1","Map","One call on how enquiries reach you"),("Step 2","Connect","Instagram, Facebook ads, WhatsApp"),("Step 3","Pilot","30 days on new enquiries"),("Step 4","Go live","Add workflow and voice when ready")]
nb="".join(f'<div class="box step" style="padding:22px 24px;width:270px{";background:var(--or);color:var(--ink);border-color:var(--ink)" if i==3 else ""}"><div class="n"{" style=color:var(--ink)" if i==3 else ""}>{a}</div><h3 style="font-size:34px;margin:8px 0 8px">{b}</h3><p style="font-size:21px;color:{"var(--ink)" if i==3 else "#bdb7ad"}">{c}</p></div>' for i,(a,b,c) in enumerate(NS))
S.append(f'''<section class="s dark" style="padding:0">{hd("Next step")}
<div style="position:absolute;left:104px;top:170px;width:1250px"><div class="ey">Next step</div>
<h1 style="font-size:92px;line-height:1;color:#F2EEE7">START WITH<br><span class="or">NEXT MONTH&rsquo;S LEADS.</span></h1>
<div style="display:flex;gap:18px;margin-top:44px">{nb}</div>
<a href="https://calendly.com/aperture_inc/30min" style="text-decoration:none;display:inline-block;background:var(--or);color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:24px;letter-spacing:.12em;padding:20px 32px;margin-top:44px">BOOK A CALL &rarr; CALENDLY.COM/APERTURE_INC/30MIN</a></div>
<div style="position:absolute;right:120px;top:150px;width:400px;height:400px;background:var(--or);transform:rotate(-6deg);display:flex;align-items:center;justify-content:center"><svg style="width:320px;height:320px;transform:rotate(6deg)"><use href="#shutter"/></svg></div>
<div style="position:absolute;right:104px;top:720px;text-align:right;font-size:28px;line-height:1.6;color:#d8d2c8"><b style="color:#fff">Atharva Singh</b> +91 99900 52074<br><b style="color:#fff">Sanidhya Shishodia</b> +91 93683 22072<br>info@aperturecm.in</div>
<div class="ft"><span>Aperture / Gurugram, India</span><span>11</span></div></section>''')
import re as _r
S=[_r.sub(r'(<div class="ft"><span>[^<]*</span><span>)\d\d(</span></div>)',lambda m,i=i:m.group(1)+f"{i+1:02d}"+m.group(2),x) for i,x in enumerate(S)]
html=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Aperture for Interior Designers</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=Archivo+Black&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet"><style>{css}</style></head><body>{syms}{"".join(S)}</body></html>'
(here/"deck.html").write_text(html)

"""Builds the Go Study Overseas deck (post-qualification automation + voice agent) from the Indore Solar deck theme.
Run: python3 build.py   (writes deck.html next to this file)"""
import re, pathlib
here = pathlib.Path(__file__).parent
base = (here / "../../indore-solar/source/deck.html").read_text()
css = re.search(r"<style>(.*?)</style>", base, re.S).group(1)
syms = re.search(r"(<svg width=\"0\".*?</svg>)", base, re.S).group(1)
css += """
.cb{display:flex;flex-direction:column;gap:12px;padding:24px 30px}
.m{max-width:84%;padding:12px 20px;font-size:23px;line-height:1.3;border:3px solid var(--ink)}
.m.u{background:var(--card);align-self:flex-end}.m.b{background:var(--or);align-self:flex-start;font-weight:600}
.m.f{background:#e9f1ff;align-self:flex-end;font-family:'JetBrains Mono',monospace;font-size:20px}
.dark .m{border-color:#F2EEE7}.dark .m.u{background:#1d1b17}.dark .m.b{border-color:var(--or);color:var(--ink)}
.rt{display:grid;grid-template-columns:1fr 240px;gap:20px;align-items:center;padding:20px 0;border-bottom:2px solid #3a3731}
.rt h3{font-size:31px;font-weight:700}.rt p{font-size:21px;color:#bdb7ad;margin-top:6px;line-height:1.3}
.rt .v{font-family:'Archivo Black',sans-serif;font-size:42px;color:var(--or);text-align:right}
.tag{display:inline-block;font-family:'JetBrains Mono',monospace;font-weight:700;font-size:17px;padding:5px 12px;border:3px solid var(--ink);letter-spacing:.06em}
.tag.ai{background:var(--or)}.tag.tm{background:var(--ink);color:#F2EEE7}.tag.st{background:#25d366}.tag.old{background:#e3ded4;color:var(--gray);border-color:var(--gray)}
.jr{display:grid;grid-template-columns:repeat(3,1fr);gap:18px 22px}
.jr .box{padding:18px 26px}
.jr .n{font-family:'Archivo Black',sans-serif;font-size:30px;color:var(--or)}
.jr h3{font-size:31px;margin:6px 0 8px}.jr p{font-size:21px;color:var(--gray);line-height:1.3;margin-bottom:12px}
.w3 .box{padding:34px 32px}
.w3 h3{font-family:'Archivo Black',sans-serif;text-transform:uppercase;font-size:38px;margin:16px 0 14px;line-height:1.05}
.w3 .it{font-size:25px;padding:12px 0;border-bottom:2px dashed #cfc9be;line-height:1.25}
.ck{display:flex;justify-content:space-between;align-items:center;font-size:24px;padding:12px 0;border-bottom:2px solid #cfc9be}
.ck b{font-family:'JetBrains Mono',monospace;font-size:18px;padding:4px 10px;border:2px solid var(--ink)}
.ck b.g{background:#bfe8c9}.ck b.r{background:#f6b3a8}.ck b.y{background:#ffe590}
"""
def ico(n): return f'<svg><use href="#i-{n}"/></svg>'
def hd(sec): return f'<div class="hd"><b>Aperture</b><span>{sec}</span><span>aperturecm.in</span></div>'
def ft(n,t="Sample data, not real figures"): return f'<div class="ft"><span>{t}</span><span>{n:02d}</span></div>'
def li(i,h,p): return f'<div class="li"><div class="ico f">{ico(i)}</div><div><h3>{h}</h3><p>{p}</p></div></div>'
def win(t,dark=False):
    b=' style="border-color:#F2EEE7"' if dark else ''
    return f'<div class="win"{b}><span class="dot"></span><span class="dot o"></span><span class="dot r"></span><span style="margin-left:14px">{t}</span></div>'
DEMO="aperture-gostudyoverseas-demo.vercel.app"
S=[]
# 1 cover
S.append(f'''<section class="s dark" style="padding:0">{hd("Prepared for Go Study Overseas, Indore")}
<div style="position:absolute;left:104px;top:190px;width:1250px"><div class="ey">For Go Study Overseas</div>
<h1 style="font-size:104px;line-height:.98;color:#F2EEE7">AFTER THE STUDENT<br>SAYS YES,<br><span class="or">IT RUNS ITSELF.</span></h1>
<p style="font-size:34px;line-height:1.4;color:#d8d2c8;margin-top:36px;width:980px">An AI assistant calls your new leads. Then it looks after every student on WhatsApp, till the day they fly. Your team only makes the big decisions.</p></div>
<div style="position:absolute;right:-200px;top:90px;width:800px;height:800px;background:var(--or);transform:rotate(7deg);display:flex;align-items:center;justify-content:center"><svg style="width:640px;height:640px;transform:rotate(-7deg)"><use href="#shutter"/></svg></div>
<div class="ft"><span>Live demo: {DEMO}</span><span>December 2026</span></div></section>''')
# 2 where it fits
F=[("old","Already live","Meta ad lead","Comes in from your ads"),("old","Already live","Qualified","Team is told"),("ai","New","Confirm call","AI calls the lead and books a visit"),("ai","New","After the yes","Fees, documents, resume, SOP, applications"),("ai","New","Till they fly","Offer, deposit, visa, travel, review")]
fl="".join(f'<div class="box step" style="padding:26px 24px{";opacity:.6" if k=="old" else ""}"><span class="tag {k}">{t.upper()}</span><h3 style="font-size:34px;margin:22px 0 10px">{h}</h3><p>{p}</p></div>' for k,t,h,p in F)
S.append(f'''<section class="s">{hd("Where this fits")}<div class="ey">Where this fits</div>
<h2>You automated the start.<br><span class="hl">We automate the rest.</span></h2>
<div class="cols" style="grid-template-columns:repeat(5,1fr);margin-top:70px">{fl}</div>
<p class="sub" style="margin-top:56px">Right now your team does everything after this. That is where most of their time goes.</p>{ft(2,"Aperture")}</section>''')
# 3 journey
J=[("Confirm call","Call the lead, book a visit","ai"),("Welcome and fee","Next steps, fee link, reminders","ai"),("Documents","Asks for them, checks each one","ai"),("Resume check","Reads the CV, suggests universities","tm"),("SOP and letters","Asks questions, chases letters","ai"),("Applications","Submit, then update student","tm"),("Offer and deposit","Reminds before every deadline","ai"),("Visa","Visa papers, bank balance check","tm"),("Fly and after","Travel list, check-in, Google review","ai")]
jr="".join(f'<div class="box"><div class="n">0{i+1}</div><h3>{a}</h3><p>{b}</p><span class="tag {k}">{"AI DOES IT" if k=="ai" else "AI HELPS, TEAM DECIDES"}</span></div>' for i,(a,b,k) in enumerate(J))
S.append(f'''<section class="s" style="padding-top:150px">{hd("The student journey")}<div class="ey">The journey after the yes</div>
<h2 style="font-size:76px">9 steps. <span class="hl">The AI handles them.</span></h2>
<div class="jr" style="margin-top:30px">{jr}</div>{ft(3,"Aperture")}</section>''')
# 4 who does what
W=[("st","The student","Just chats on WhatsApp",["Sends photos or PDFs","Replies, even by voice note","Pays from a link","No app, no login"]),
("ai","The AI agent","Does the chasing",["Calls new leads","Collects and checks documents","Reads the resume","Sends every reminder"]),
("tm","Your team","Makes the decisions",["Meets the student and closes","Says yes to the university list","Writes the final SOP","Submits applications and visa"])]
w3="".join(f'<div class="box"><span class="tag {k}">{a.upper()}</span><h3>{b}</h3>'+"".join(f'<div class="it">{x}</div>' for x in L)+'</div>' for k,a,b,L in W)
S.append(f'''<section class="s">{hd("Who does what")}<div class="ey">How it is coordinated</div>
<h2 style="font-size:84px">Who does <span class="hl">what</span></h2>
<div class="cols w3" style="grid-template-columns:repeat(3,1fr);margin-top:44px;gap:40px">{w3}</div>
<div style="margin-top:50px;background:var(--or);border:3px solid var(--ink);padding:22px 30px;font-size:28px;font-weight:700">If the AI is not sure, it never guesses. It asks your team first.</div>{ft(4,"Aperture")}</section>''')
# 5 voice agent
vc=[("b","Hi Riya, this is Aanya from Go Study Overseas. You asked about the UK. Is this a good time?"),("u","Yes, tell me."),("b","Which course and intake? Have you taken IELTS?"),("u","MS Data Science, Sep 2027. IELTS 6.5."),("b","Our counsellor can meet you Saturday 11 am. Office or video?"),("u","Office.")]
vm="".join(f'<div class="m {k}">{t}</div>' for k,t in vc)
S.append(f'''<section class="s dark">{hd("Step 1 / voice agent")}
<div class="split" style="justify-content:space-between"><div style="width:780px"><div class="ey">Step 1 / Confirm call</div>
<h2 style="font-size:86px">Your team<br>stops <span class="or">dialling.</span></h2>
<p class="sub" style="margin-bottom:40px">Every new lead gets a call in a few minutes. Day or night.</p>
{li("phone","Calls in minutes","In Hindi and English")}{li("check","Checks if they are serious","Course, intake, IELTS, budget")}{li("cal","Books the visit","Office or video, reminder on WhatsApp")}</div>
<div class="box" style="width:900px;padding:0">{win("AI voice agent / call transcript / sample",True)}
<div class="cb">{vm}</div>
<div style="padding:0 30px 30px"><div class="ba"><div class="bl or">Note sent to your counsellor</div><div class="bt" style="font-size:23px">Confirmed. MS Data Science, Sep 2027, IELTS 6.5, budget 30 to 35 lakh. Visit Sat 11:00.</div></div></div></div></div>{ft(5)}</section>''')
# 6 documents
dc=[("b","Please send: passport, marksheets, IELTS, CV, 2 letters. Photos are fine."),("f","12th_marksheet.jpg"),("b","The bottom is blurry, marks not readable. Could you retake it in daylight?"),("f","12th_marksheet_new.jpg"),("b","Clear now ✓ (86%)")]
dm="".join(f'<div class="m {k}">{t}</div>' for k,t in dc)
ck=[("Passport","valid till 2031","g"),("12th marksheet","86%","g"),("B.Tech marksheets","sem 8 pending","y"),("IELTS scorecard","6.5 (W 6.0)","g"),("Recommendation letters","reminder sent","r")]
cks="".join(f'<div class="ck"><span>{a}</span><b class="{c}">{b}</b></div>' for a,b,c in ck)
S.append(f'''<section class="s">{hd("Step 3 / documents")}<div class="ey">Steps 2 and 3 / Fee and documents</div>
<h2 style="font-size:80px">Every document <span class="hl">checked.</span></h2>
<div style="display:grid;grid-template-columns:1.05fr .95fr;gap:56px;margin-top:40px">
<div class="box" style="padding:0">{win("WhatsApp / Riya / sample")}<div class="cb">{dm}</div></div>
<div class="box" style="padding:0">{win("Riya's checklist / sample")}<div style="padding:22px 30px">{cks}
<p style="font-size:22px;color:var(--gray);margin-top:18px;line-height:1.35">It checks: right document? Clear to read? Name matches? Anything missing?</p></div></div></div>{ft(6)}</section>''')
# 7 resume
S.append(f'''<section class="s dark">{hd("Step 4 / resume check")}<div class="ey">Step 4 / The question from our call</div>
<h2 style="font-size:80px">How the AI <span class="or">checks a resume</span></h2>
<div style="display:grid;grid-template-columns:1fr 70px 1fr 70px 1fr;gap:10px;margin-top:56px;align-items:stretch">
<div class="box" style="padding:30px"><div class="mono or" style="font-size:18px">1. Student sends CV</div><div style="background:#F2EEE7;color:var(--ink);margin-top:20px;padding:22px;font-size:22px;line-height:1.5"><b style="font-size:26px">Riya Sharma</b><br>B.Tech CSE · CGPA 7.8<br>Data Analyst · 14 months<br>IELTS 6.5 (writing 6.0)</div></div>
<div class="big or" style="display:grid;place-items:center;font-size:60px">&rarr;</div>
<div class="box" style="padding:30px"><div class="mono or" style="font-size:18px">2. Notes the key points</div><div style="font-size:24px;line-height:1.9;margin-top:18px">Degree and marks<br>Work experience<br>IELTS score<br>Any gap years<br>Budget</div></div>
<div class="big or" style="display:grid;place-items:center;font-size:60px">&rarr;</div>
<div class="box" style="padding:30px;background:var(--or);color:var(--ink);border-color:var(--or)"><div class="mono" style="font-size:18px">3. Uses your rules</div><div style="font-size:24px;line-height:1.6;margin-top:18px">Good fit for UK MS<br>Warns: writing score is low<br>Suggests 5 universities<br><b>Your counsellor says yes</b></div></div></div>
<p class="sub" style="margin-top:56px;color:#bdb7ad">Like a new counsellor you have trained. It suggests. Your senior counsellor decides.</p>{ft(7)}</section>''')
# 8 reminders and parents
rc=[("b","Leeds deposit of £3,000 is due in 3 days (15 March). Send the receipt here once paid."),("f","deposit_receipt.pdf"),("b","Received ✓ Your CAS is being requested."),("b","Bank statement checked: about ₹1.7 lakh short of the visa amount. Neha will call you today.")]
rm="".join(f'<div class="m {k}">{t}</div>' for k,t in rc)
S.append(f'''<section class="s">{hd("Steps 5 to 9 / until they fly")}
<div class="split" style="justify-content:space-between"><div style="width:780px"><div class="ey">Steps 5 to 9 / Until they fly</div>
<h2 style="font-size:84px">No deadline<br><span class="hl">gets missed.</span></h2>
<p class="sub" style="margin-bottom:34px;margin-top:18px">It reminds everyone on time. It spots problems before you file.</p>
{li("clock","Fee and deposit reminders","7 days, 3 days and 1 day before")}{li("doc","Visa papers and bank balance","Tells you early if money is short")}{li("users","Updates to parents","Offer, deposit, visa, in Hindi")}{li("star","After they land","Check-in, Google review, referral")}</div>
<div class="box" style="width:900px;padding:0">{win("WhatsApp / Riya / sample")}<div class="cb">{rm}</div>
<div style="padding:0 30px 30px"><div style="background:var(--ink);color:#F2EEE7;padding:16px 22px;font-size:23px"><b class="or">To parent:</b> Riya has an offer from the University of Leeds 🎉</div></div></div></div>{ft(8)}</section>''')
# 9 how we start (moved to slide 5 below)
WK=[("Week 1","We learn how your team works","We sit with your counsellors and ask simple questions. The AI then follows your way of working, not ours.",["How do you shortlist universities?","Which documents for which country?","What are your fees and due dates?","When do you remind a student?","What must always go to a counsellor?"],False),
("Week 2","The AI starts. Your team checks.","The AI starts working with real students. Your team looks at what it sends and corrects anything.",[],False),
("Week 3 onwards","Your team relaxes.","The AI does the follow-ups every day. Your team only steps in to make decisions.",[],True)]
def wk(w,h,p,q,hi):
    qs="".join(f'<div style="font-size:20px;padding:6px 0;border-top:2px dashed #4a463f">{x}</div>' for x in q)
    st=";background:var(--or);color:var(--ink);border-color:var(--or)" if hi else ""
    pc="var(--ink)" if hi else "#d8d2c8"
    return f'<div class="box" style="padding:32px 30px{st}"><div class="mono" style="font-size:20px;color:{"var(--ink)" if hi else "var(--or)"}">{w}</div><h3 style="font-size:38px;margin:14px 0 14px;line-height:1.1">{h}</h3><p style="font-size:24px;color:{pc};line-height:1.35;margin-bottom:14px">{p}</p>{qs}</div>'
wks="".join(wk(*x) for x in WK)
S.append(f'''<section class="s dark">{hd("How we start")}<div class="ey">How we start</div>
<h2 style="font-size:80px">One week to learn. <span class="or">Then your team relaxes.</span></h2>
<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:36px;margin-top:30px;align-items:start">{wks}</div>
<p class="sub" style="margin-top:24px;color:#bdb7ad">Nothing technical for your team. They just answer our questions in week 1. New rule or fee later? Send us a WhatsApp.</p>{ft(9,"Aperture")}</section>''')
# 10 ROI
R=[("More students from quick calls","AI calling","150 leads a month, 1 more in every 100 joins, ₹60,000 per student","₹90,000"),
("Fewer students drop out","WhatsApp assistant","20 join a month, 1 in 10 drops out today, we keep half of them","₹60,000"),
("Team time saved","Both","About 158 hours of calling and chasing a month, at ₹25,000 salary","₹24,600")]
rr="".join(f'<div class="rt"><div><div class="mono or" style="font-size:16px;margin-bottom:6px">{b}</div><h3>{a}</h3><p>{c}</p></div><div class="v">{d}</div></div>' for a,b,c,d in R)
S.append(f'''<section class="s dark">{hd("Value")}<div class="ey">The value</div>
<h2 style="font-size:78px">What you <span class="or">get back</span></h2>
<div style="display:grid;grid-template-columns:1.6fr 1fr;gap:64px;margin-top:20px"><div>{rr}</div>
<div class="box" style="padding:38px;align-self:start;margin-top:14px"><div class="mono" style="font-size:17px;color:#bdb7ad">Estimated value a month</div>
<div class="big or" style="font-size:84px;margin-top:10px">₹1,74,600</div>
<div class="row" style="margin-top:20px;border:none"><span>Against a fee of ₹30,000</span><b class="or" style="font-size:56px;font-family:'Archivo Black'">5.8x</b></div>
<p style="font-size:24px;color:#bdb7ad;margin-top:16px;line-height:1.35">It pays for itself with <b style="color:#F2EEE7">one extra student every two months.</b></p></div></div>
<p style="position:absolute;left:104px;bottom:100px;font-size:21px;color:#8a857c;width:1600px">These are our guesses, not your numbers. Try your own numbers on the demo page.</p>{ft(10)}</section>''')
# 11 price
inc=["AI calling for new leads (1,000 minutes a month)","WhatsApp AI assistant for every student","Document and resume checks","Reminders for fees, deadlines and visa","Updates to parents","One screen to see every student","Week 1 setup with your team, updates every month"]
its="".join(f'<div class="it" style="font-size:27px;padding:14px 0;border-bottom:2px solid #cfc9be">{i}</div>' for i in inc)
S.append(f'''<section class="s">{hd("Price")}
<div class="split" style="justify-content:space-between;align-items:flex-start"><div style="width:720px"><div class="ey">Price</div>
<h2 style="font-size:84px">One monthly<br><span class="hl">retainer.</span></h2>
<div class="big" style="font-size:150px;line-height:1;margin-top:50px">₹30,000</div>
<p style="font-size:30px;color:var(--gray);margin-top:8px">per month, plus GST</p>
<p style="font-size:27px;margin-top:36px;line-height:1.35">About the cost of one counsellor. But it works nights, Sundays, and for every student at once.</p></div>
<div class="box" style="width:960px;padding:40px 44px"><div class="mono or" style="font-size:20px;margin-bottom:10px">What is included</div>{its}
<p style="font-size:21px;color:var(--gray);margin-top:22px;line-height:1.4">WhatsApp message charges are paid to Meta directly. Extra call minutes ₹10 each.</p></div></div>{ft(11,"Aperture")}</section>''')
# 12 next step
NS=[("Week 1","Learn","We learn your process from your team"),("Week 1","Set up","On your own WhatsApp number"),("Week 2","Check","Your team checks the AI's work"),("Week 3 on","Relax","The AI runs it every day")]
nb="".join(f'<div class="box step" style="padding:22px 24px;width:270px{";background:var(--or);color:var(--ink);border-color:var(--ink)" if i==3 else ""}"><div class="n"{" style=color:var(--ink)" if i==3 else ""}>{a}</div><h3 style="font-size:32px;margin:8px 0 8px">{b}</h3><p style="font-size:21px;color:{"var(--ink)" if i==3 else "#bdb7ad"}">{c}</p></div>' for i,(a,b,c) in enumerate(NS))
S.append(f'''<section class="s dark" style="padding:0">{hd("Next step")}
<div style="position:absolute;left:104px;top:170px;width:1250px"><div class="ey">Next step</div>
<h1 style="font-size:92px;line-height:1;color:#F2EEE7">START WITH YOUR<br><span class="or">NEXT BATCH OF STUDENTS.</span></h1>
<div style="display:flex;gap:18px;margin-top:44px">{nb}</div>
<a href="https://{DEMO}" style="text-decoration:none;display:inline-block;background:var(--or);color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:24px;letter-spacing:.08em;padding:20px 32px;margin-top:44px">SEE THE DEMO &rarr; {DEMO.upper()}</a></div>
<div style="position:absolute;right:120px;top:150px;width:400px;height:400px;background:var(--or);transform:rotate(-6deg);display:flex;align-items:center;justify-content:center"><svg style="width:320px;height:320px;transform:rotate(6deg)"><use href="#shutter"/></svg></div>
<div style="position:absolute;right:104px;top:720px;text-align:right;font-size:28px;line-height:1.6;color:#d8d2c8"><b style="color:#fff">Atharva Singh</b> +91 99900 52074<br><b style="color:#fff">Sanidhya Shishodia</b> +91 93683 22072<br>info@aperturecm.in</div>
<div class="ft"><span>Aperture / Gurugram, India</span><span>12</span></div></section>''')
S.insert(4,S.pop(8))
S=[re.sub(r'(<div class="ft"><span>[^<]*</span><span>)\d\d(</span></div>)',lambda m,i=i:m.group(1)+f"{i+1:02d}"+m.group(2),x) for i,x in enumerate(S)]
html=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Aperture for Go Study Overseas</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=Archivo+Black&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet"><style>{css}</style></head><body>{syms}{"".join(S)}</body></html>'
(here/"deck.html").write_text(html)

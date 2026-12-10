# Aperture Decks

All pitch decks live here, one folder per deck. PDFs are the deliverable, `source/` holds the editable HTML.

| Folder | Audience | Latest PDF | Date |
| --- | --- | --- | --- |
| `aperture-ops/` | BPOs and call centers (Aperture Ops platform): 5 problems, 5 blockers, then regional AI calling, QA on every call, live agent assist, performance pay, client portal, pilot | `Aperture_BPO_Deck.pdf` (12 pages, problem-led, source in `source/deck.html`) | 2026-12-08 |
| `influencer-agencies/` | Influencer marketing and management agencies (Glad U Came system) | `Aperture_Influencer_Agencies_Deck_v1.pdf` | 2026-11-17 |
| `client-results/` (source only) | Any prospect: social media automation results (Glad U Came, ROCCS), calling add-on (Tanu Locks) | `Aperture_Client_Results.pdf` (in decks/) | 2026-11-25 |
| `unified-system/` | Any prospect: the full Aperture system (Instagram agent, CRM, team assistant, AI calling, call QA, rewards, client portal) with client proof and pricing | `Aperture_Proposal.pdf` (10 pages, plain language) | 2026-11-27 |
| `services/` | Any prospect: everything Aperture does (chat agents, CRM, voice, call QA, team assistant, websites, apps, integrations) | `Aperture_Services_Deck_v1.pdf` (14 pages, no pricing) | 2026-11-30 |
| `real-estate/` | Real estate developers (WhatsApp follow-up for housing projects, based on the live demo at aperture-realestate-demo.vercel.app) | `Aperture_Real_Estate_Deck.pdf` (12 pages, problem-led: 5 problems, 5 blockers, 5 fixes; source `source/deck_v2.html`). v1 kept | 2026-12-08 |
| `cambridge-overseas/` | Cambridge Overseas, Chandigarh (study visa + IELTS coaching): ad replies, coaching to visa handoff, documents, application board, deadlines, parent updates, one-time build. Based on cambridge-overseas-demo.vercel.app | `Aperture_Cambridge_Overseas_Deck_v1.pdf` (10 pages, no pricing, sample data) | 2026-12-07 |
| `edifice-builders/` | Edifice Builders, Bangalore (Nikhil Thard): WhatsApp enquiry assistant plus lead generation with success fee | `Aperture_Edifice_Proposal_v2.pdf` (3 pages, original pricing plus success fee) | 2026-12-07 |
| `indore-solar/` | Indore Solar Energy Solution Pvt Ltd (rooftop solar, PM Surya Ghar, Indore): 9-step rooftop journey, 5 problems, 5 blockers, WhatsApp reply and qualify, surveys, documents, internal job board, customer updates and after-sales, Meta automation add-on | `Aperture_Solar_Deck.pdf` (12 pages, company not named in the deck, no pricing, sample data plus 3 sourced market figures) | 2026-12-08 |
| `ca-architect-solar/` | Three leads from one partner call: CA firm, architect and interior studio, solar company. 7 pages each: problem, what it does, sample chat, ROI in rupees, why not a CRM, pricing and demo | `Aperture_CA_Firm_ROI.pdf`, `Aperture_Architect_ROI.pdf`, `Aperture_Solar_ROI.pdf` (source `source/build.py` generates the HTML). Fees 30K/35K/40K a month and all ROI inputs are my assumptions, to be replaced with the client's numbers | 2026-12-08 |
| `interior-designers/` | Interior designers and design studios: Meta automation (comment to DM, ad lead forms, qualify, book visits), value and ROI in rupees, internal workflow and voice agent add-ons, three-tier pricing (22,222 / 33,333 / 44,444 a month excl. GST) | `Aperture_Interior_Designers_Meta_Automation_v1.pdf` (12 pages, source `source/build.py` generates `deck.html`). ROI inputs are my illustrative assumptions | 2026-12-10 |
| `go-study-overseas/` | Go Study Overseas, Indore (study abroad): everything after Meta lead qualifying. AI voice agent confirmation calls, then a WhatsApp agent from fee to flight (documents, resume check, SOP, applications, deposit, visa, after landing), who does what, team as knowledge base, ROI, 30K a month retainer. Based on aperture-gostudyoverseas-demo.vercel.app | `Aperture_Go_Study_Overseas_Deck_v1.pdf` (12 pages, source `source/build.py` generates `deck.html`). ROI inputs are my assumptions | 2026-12-10 |

## Conventions
- Folder name: lowercase audience slug. File name: `Aperture_<Audience>_Deck_v<N>.pdf`. Bump the version instead of overwriting.
- Keep editable source in `<deck>/source/` (HTML plus `img/`). Problem-led decks (BPO v3, real estate v2) follow: cover, 5 problems, 5 blockers, solution map, one slide per fix, before and after, pilot or next step.
- Theme: cream #F2EEE7, ink #0B0B0A, orange #F26A21, Archivo Black headlines, JetBrains Mono labels, hard offset shadows, very little text. Start new decks from `_template.html`.
- Product visuals are drawn mockups marked "sample data". Only real client figures are shown as real.
- Render PDF: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer --virtual-time-budget=20000 --print-to-pdf=out.pdf file://$PWD/source/deck.html`
- Client names and figures need the client's OK before a deck goes out.

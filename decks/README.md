# Aperture Decks

All pitch decks live here, one folder per deck. PDFs are the deliverable, `source/` holds the editable HTML.

| Folder | Audience | Latest PDF | Date |
| --- | --- | --- | --- |
| `aperture-ops/` | BPOs and call centers (Aperture Ops platform) | `Aperture_Ops_Pitch_Deck_v2.pdf` | Nov 2026 |
| `influencer-agencies/` | Influencer marketing and management agencies (Glad U Came system) | `Aperture_Influencer_Agencies_Deck_v1.pdf` | 2026-11-17 |
| `client-results/` (source only) | Any prospect: social media automation results (Glad U Came, ROCCS), calling add-on (Tanu Locks) | `Aperture_Client_Results.pdf` (in decks/) | 2026-11-25 |
| `unified-system/` | Any prospect: the full Aperture system (Instagram agent, CRM, team assistant, AI calling, call QA, rewards, client portal) with client proof and pricing | `Aperture_Proposal.pdf` (10 pages, plain language) | 2026-11-27 |
| `services/` | Any prospect: everything Aperture does (chat agents, CRM, voice, call QA, team assistant, websites, apps, integrations) | `Aperture_Services_Deck_v1.pdf` (14 pages, no pricing) | 2026-11-30 |
| `real-estate/` | Real estate developers (WhatsApp follow-up for housing projects, based on the live demo at aperture-realestate-demo.vercel.app) | `Aperture_Real_Estate_Deck_v1.pdf` (13 pages, no pricing, no client names) | 2026-12-05 |
| `cambridge-overseas/` | Cambridge Overseas, Chandigarh (study visa + IELTS coaching): ad replies, coaching to visa handoff, documents, application board, deadlines, parent updates, one-time build. Based on cambridge-overseas-demo.vercel.app | `Aperture_Cambridge_Overseas_Deck_v1.pdf` (10 pages, no pricing, sample data) | 2026-12-07 |
| `edifice-builders/` | Edifice Builders, Bangalore (Nikhil Thard): WhatsApp enquiry assistant plus lead generation with success fee | `Aperture_Edifice_Proposal_v2.pdf` (3 pages, original pricing plus success fee) | 2026-12-07 |

## Conventions
- Folder name: lowercase audience slug. File name: `Aperture_<Audience>_Deck_v<N>.pdf`. Bump the version instead of overwriting.
- Keep editable source in `<deck>/source/` (HTML plus `img/`). Decks without source (like `aperture-ops`) hold the PDF only.
- Theme: cream #F2EEE7, ink #0B0B0A, orange #F26A21, Archivo Black headlines, JetBrains Mono labels, hard offset shadows, very little text. Start new decks from `_template.html`.
- Product visuals are drawn mockups marked "sample data". Only real client figures are shown as real.
- Render PDF: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer --virtual-time-budget=20000 --print-to-pdf=out.pdf file://$PWD/source/deck.html`
- Client names and figures need the client's OK before a deck goes out.

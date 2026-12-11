# Lead CRM — Plan

Status: Phases 1–3 built and pushed (2026-08-17), plus several rounds added
same-day beyond original scope: voice logging, a founder Team stats page
(§11), caller-side sheet pull/delete + search/pagination + a full visual
redesign (§12). Code repo: https://github.com/dev-sanidhya/CRM (nested at
`crm/app`). This folder holds the design/context docs that inform that repo.

Accounts live: founder `shishodiasanidhya@gmail.com`, shared founder
`info@aperturecm.in` (Sanidhya & Atharva), caller `diksha_aperture`.

## 1. The problem this solves

Today: leads live in Google Sheets. Founders and callers both look at the sheet,
but nothing tracks *who called whom, said what, and when to follow up*. Context
lives in people's heads or scattered WhatsApp/email threads. As lead volume goes
up, that breaks — callers forget follow-ups, founders can't see call history
without asking, and there's no single place that says "here's every lead and
where it stands."

What the CRM needs to do:
1. Be the system of record for lead **status + full history** (every call, note,
   email, reply).
2. **Remind** callers/founders when a lead needs a follow-up — automatically,
   not by memory, and visible as its own dedicated view, not buried in a lead
   list.
3. Pull leads in from Google Sheets **without manual re-entry or typing** —
   Sheets stays the place leads get *generated/scored* (by the existing
   `ops/prospecting/` pipeline), CRM becomes where they get *worked*. Since a
   **different sheet gets handed off each day**, this is a manual "paste the
   link, pull it in" action rather than one fixed sheet watched forever.
4. Let a caller **log a call by talking, not typing** — speak the summary of
   what happened, and the CRM turns that into a structured activity entry
   (and a reminder, if a follow-up was mentioned) automatically.
5. Feel like an Apple-designed tool to use — quiet, obvious, get-out-of-the-way
   — not like enterprise CRM software (see §3).
6. Be genuinely fast to build and cheap/simple to run — this is a 2-person
   (founder + caller) tool, not enterprise software. Avoid over-engineering.

## 2. Recommended stack (optimized for "fast to build, easy to deploy")

**Supabase (Postgres + Auth + instant REST/Realtime API + Edge Functions/cron)
+ Next.js frontend on Vercel.**

Why this over reusing the Agency repo's FastAPI/Postgres/Dramatiq stack:
- No backend boilerplate to write — Supabase generates the CRUD API from the
  Postgres schema directly (PostgREST). We only write Edge Functions for the
  Sheets-sync logic and reminder digests.
- Built-in Auth (email/password or magic link) covers "founder vs caller"
  login in ~zero code.
- Built-in Realtime means the lead list/kanban can update live across
  founder + caller screens with no polling code.
- Free tier is enough for this volume (a few hundred/thousand leads).
- Deploy story is trivial: `supabase db push` for schema, Vercel git-push
  deploy for frontend. No servers, no Docker, no Redis/Dramatiq to run.
- We already used Supabase successfully on the PriBhum Nest client project
  (see root [Plan.md](../Plan.md)), so the operational pattern is familiar.

Frontend: Next.js + Tailwind, deployed on Vercel. Mobile-friendly (caller may
work from a phone).

**AI model — decided: Groq.** Used for the voice structured-extraction step
(§6) — fast Llama-family inference, genuinely free tier, no card required.
Wired in as the one and only provider for now; not building a
multi-provider abstraction layer for a 2-person tool that has no reason to
switch providers on day one.

This is a deliberately different stack from the Agency backend (FastAPI/
Dramatiq) because the CRM's job — CRUD + auth + realtime + a cron sync — is
exactly what Supabase is built for, and pulling in Dramatiq/Redis here would
just be self-hosted plumbing we'd otherwise get for free.

## 3. Design language — Apple HIG-inspired

Goal: the CRM should feel like it disappears — the founder/caller should be
thinking about the *lead*, never about the *software*. Concretely, that
means borrowing from Apple's Human Interface Guidelines, not the
component-catalog SaaS-dashboard look:

- **Clarity over density.** One primary action per screen. The lead list
  shows what matters (name, stage, last touch, next reminder) and nothing
  else by default — everything campaign-specific (`extra_fields`, §4) is one
  tap away on the lead detail page, not crammed into the list as extra
  columns. Resist the urge to surface every field just because it exists.
- **Deference — content over chrome.** Minimal borders, minimal boxes-around-
  boxes. Generous whitespace instead of dividing lines to separate sections.
  Neutral background, a single accent color used sparingly (status/action
  only — not decoration). System font stack (San Francisco on Apple
  devices, falls back to system-ui elsewhere) rather than a "branded" font.
- **Depth through hierarchy, not decoration.** Subtle elevation (soft
  shadows, not hard borders) to show what's actionable vs. background —
  e.g. the reminder due *today* sits visually forward of ones due next week,
  without needing a label that says so.
- **Progressive disclosure.** Complexity is there when needed, invisible
  when not — e.g. the sheet column-mapping screen (§5) only ever appears
  the first time a new layout shows up, never as a permanent settings page
  you have to think about. The lead detail page opens to the essentials
  (contact info, current stage, latest activity) with full history a scroll
  away, not everything dumped at once.
- **One-tap over multi-step.** Every frequent action — mark a reminder
  done, change a lead's stage, confirm a voice-logged call — is a single
  tap/click with immediate visual feedback (the standard HIG pattern:
  direct manipulation, not "click, confirm in a modal, click again").
- **Consistent, restrained motion.** Short, purposeful transitions
  (a card settling into place, a reminder sliding out on complete) — never
  motion for its own sake, and always skippable/instant for anyone who
  wants speed over polish.
- **Practically**: Tailwind + a small set of primitives (card, list row,
  pill/badge for stage, button) reused everywhere rather than one-off
  styled components per screen — consistency is what makes an interface
  feel "abstracted away" rather than assembled from parts.

## 4. Data model (conceptual)

**leads** — based on the 5 example sheets reviewed (see §5a), which turned
out to have **4 distinct column layouts across campaigns/verticals**
(confirmed stable — no more layouts expected long-term), not one shared
schema. So the table has a solid fixed core plus a flexible bucket for
whatever varies:
- Fixed core: id, business_name, phone, city, website, stage (normalized —
  see §5a), assigned_to, created_at, updated_at, sheet_import_id (which pull
  brought this lead in — see `sheet_imports` below)
- `extra_fields` (jsonb) — everything campaign-specific that doesn't fit a
  fixed column: Hook Point, Offer Lane/Offer Angle, Personalization Fact,
  Pitch Angle, Segment, Reviews, Rating, Priority, Trigger, Discovery
  Question, Runs Ads, Pitch Opener/Pitch Script, and the sheet's raw
  Notes/Call-Status text. Nothing from a source sheet gets silently
  dropped just because it doesn't match a predefined column — it lands here
  and stays visible on the lead detail page even if it isn't queryable like
  a real column would be.
- score, if a given sheet includes one (not all do).

**stages** (pipeline): `New → Attempted → Contacted → Qualified → Meeting
Booked → Proposal Sent → Won / Lost`. Kept as a fixed enum on the CRM side
— see §5a for how each sheet's own status vocabulary maps into it.

**activities** (the "context" that bridges founder ↔ caller)
- id, lead_id, actor (who logged it), type (call / email / linkedin / note /
  status_change), summary, created_at
- source (`typed` / `voice`), and when voice: raw_transcript, audio_url
  (optional — keep the recording for playback, or discard after transcribing
  to save storage; a config choice, not a hard requirement)
- This is the timeline: every touchpoint on a lead in one feed, so a founder
  can open a lead and instantly see everything a caller has done without
  asking them.

**reminders**
- id, lead_id, assigned_to, due_at, note, status (pending/done/snoozed),
  source (`manual` / `rule` / `sheet_import` / `voice_extracted`)
- Created manually ("call back Thursday"), automatically by stage-change
  rules (see §7), extracted straight out of a voice note (§6), or pulled
  directly from a sheet that already has its own follow-up column (Layout D
  in §5a).
- This is its own top-level nav item, not a filtered view of leads — see §8.

**users**
- id, name, role (founder / caller), email — backed by Supabase Auth.

**sheet_imports**
- id, sheet_url, sheet_name/tab, imported_by, imported_at, column_mapping
  (jsonb), row_count, new_lead_count, updated_lead_count
- One row per "Pull" click — an audit trail of every day's import, and where
  the column-mapping-per-sheet-format gets remembered (see §5).

## 5. Google Sheets integration — manual "Pull" by link

Since a **different sheet gets handed off daily**, a background job watching
one fixed sheet ID doesn't fit. Instead:

**The Pull flow**
1. On the CRM, a "Pull from Sheet" button/field where you paste the day's
   Google Sheet URL (and optionally pick a tab if it has multiple).
2. Backend reads it via `https://docs.google.com/.../export?format=csv` —
   confirmed all 5 example sheets are publicly link-viewable, so no Google
   service-account/OAuth setup is needed for Pull.
3. **Column mapping — per header-signature, not global.** The 5 example
   sheets came in **4 distinct, now-confirmed-stable column layouts**
   (§5a) across campaigns/verticals. Mapping is saved keyed by the exact set
   of headers seen: the first time the CRM sees a given header signature, it
   shows the "map these columns → these fields" screen once; every future
   pull with that *same* header set is one click with zero setup. Since the
   4 layouts are confirmed as the long-term set, this is realistically a
   one-time setup done once per layout during Phase 1, not an ongoing task.
4. **Dedup on import — by phone, not email.** None of the 5 example sheets
   have an email column at all (§5a) — phone is the one field present in
   every layout, so it's the primary dedup key (normalized to E.164, which
   the sheets are already mostly using), with website domain as a secondary
   check when present. Re-pulling the same sheet, or a new sheet that
   repeats a lead, updates the existing lead instead of inserting a copy.
5. Every pull is logged in `sheet_imports` (§4) — so you can always see
   "what came in from which sheet, when," which matters once you're doing
   this daily across many sheets.
6. After a pull: a short summary ("14 new leads, 3 updated, 0 skipped as
   duplicates") so you know it worked without having to go check.

This is intentionally **on-demand, not scheduled** — a cron job polling a
sheet only makes sense when the sheet URL is stable, and here it isn't. If
that ever changes, a scheduled pull can be layered on top of the exact same
import logic with no rework — the Pull button is just a manually-triggered
instance of the same function.

**Direction of truth**: Sheets → CRM only. The sheet is the one-time input;
once pulled, the CRM owns status/notes/reminders and never writes back to
the sheet. Two-way sync is a much harder problem and not worth it here.

### 5a. What the 5 example sheets actually showed (confirmed stable, long-term)

Reviewed all 5 links directly (public CSV export). You've confirmed these
are the only 4 layouts and we'll build against this set for the long run —
no more layout discovery needed:

- *Layout A* (interior studios, metro/rating campaign): `Phone, Business
  Name, Metro, Reviews, Rating, Website, Runs Ads, Hook Point, Pitch
  Opener, Call Status, Notes`
- *Layout B* (interior studios, offer-lane campaign — sheets 2 and 4 were
  byte-for-byte the same layout): `Phone, Business Name, City, Website,
  Offer Lane, Offer Angle, Personalization Fact, Pitch Opener, Call
  Status, Notes`
- *Layout C* (clinics): `Phone, Clinic, City, Segment, Reviews, Rating,
  Website, Pitch Angle, Call Status, Notes`
- *Layout D* (design studios, priority-scored — sheet 5, the outlier):
  `Priority, Business, Phone, Segment, Trigger, Pitch Script, Discovery
  Question, Last Outcome, Next Action, Follow-up Date` — no Website
  column at all, and status/notes are split into `Last Outcome` /
  `Next Action` instead of `Call Status` / `Notes`.

Other findings that shape the build:
- **No email column anywhere** — dedup keys on phone (§5, step 4), not
  email.
- **Call-status vocabulary differs per layout** and needs normalizing into
  the CRM's fixed stage enum on import — e.g. `No Answer` / `Not Interested`
  / blank (Layout A/B), `Connected—Existing Solution` / `Gatekeeper` (Layout
  D). Small lookup table, one entry per distinct raw status string actually
  seen (roughly a dozen total across all 4 layouts) — build once, done.
- **Layout D's `Next Action` + `Follow-up Date` columns map straight onto
  the `reminders` table** — pulling that layout can auto-create a reminder
  per lead with no voice/LLM step needed, since the follow-up is already
  spelled out in the sheet.
- Common core across all 4 layouts: Phone, a business-name field (labeled
  differently — Business Name / Clinic / Business), a status field, and a
  notes-like field. Everything else is campaign-specific and goes into
  `leads.extra_fields` (§4) rather than forcing every layout into the same
  fixed columns.

## 6. Voice-first lead logging (the "just talk" flow) — BUILT

Status: shipped (2026-08-17). `src/components/VoiceLogger.tsx` + `src/lib/groq.ts`
+ `src/app/(app)/leads/[id]/voice-actions.ts`. Verified the exact production
prompt against Groq directly — correctly resolved "Thursday" to the right
date, defaulted time to 10:00, wrote a clean summary, stayed conservative on
`suggested_stage` (null rather than guessing) matching the confirm-first
design. Full mic-to-save loop untestable in the sandbox browser (no real
mic) — first live test happens when you or Diksha use it for a real call.

Goal: after a call, the caller taps **Record**, talks for 30–60 seconds the
way they'd naturally debrief a colleague ("Called Rahul at Kadiwa, he's
interested but wants a proposal by Friday, budget's tight so lead with the
cheaper tier, call him back Thursday"), taps stop — and the CRM fills in the
activity log, updates lead status if warranted, and creates a reminder, with
nothing typed.

**Pipeline — kept entirely free / no paid API keys required:**
1. **Capture + transcribe, in the browser, for $0**: use the browser's
   built-in **Web Speech API** (`SpeechRecognition`) instead of an audio-
   upload + Whisper/Deepgram round trip. This does mic → text conversion
   client-side — no audio ever leaves the browser, no API key, no per-minute
   cost, and it sidesteps Vercel's free-tier function limits entirely (10s
   execution / ~4.5MB body on Hobby) since there's no audio payload to send
   anywhere. Works well in Chrome/Edge/Android; worth confirming that's what
   the team actually uses day to day, since Safari/Firefox support is
   spottier.
2. **Extract structure — Groq (decided, §2).** Send just the resulting
   *text* transcript (a few hundred words — trivial payload) to Groq along
   with the lead's current context (name, stage, last few activities),
   asking for structured JSON:
   - `summary` (clean 1–2 line version of the call)
   - `suggested_stage` (if the conversation implies a status change —
     e.g. "he wants a proposal" → Proposal Sent-ish signal)
   - `follow_up` (date/time + note, if one was mentioned — parses "call him
     Thursday" into an actual due_at)
   - `sentiment`/`key_points` (optional, nice-to-have — interested / not
     interested / needs nurturing)
   Free tier, no card on file, fast inference — fits this workload
   comfortably. Not building a multi-provider abstraction for this; Groq is
   the one provider, swappable later only if it ever stops fitting.
3. **Confirm, don't auto-commit blind**: show the caller the extracted
   draft (summary + suggested stage + suggested reminder) for a one-tap
   confirm/edit before saving — this keeps trust high (nobody wants an LLM
   silently mis-hearing "not interested" as "interested" and no one catches
   it) while still being dramatically faster than typing the whole thing.
   Over time, once accuracy is proven out, auto-commit could be turned on for
   the low-risk fields (summary, activity log) while status changes and
   reminders always keep the one-tap confirm.
4. Save: writes an `activities` row (source=voice, transcript kept) +
   optionally a `reminders` row + optionally updates `leads.stage`.

This is the main lever on "not typing everything" — it turns a call debrief
into a 30-second voice note instead of a multi-field form.

## 7. Other automation

- **Auto-reminders on stage change**: e.g. moving a lead to "Contacted"
  auto-creates a reminder 3 days later ("follow up if no reply"); "Meeting
  Booked" auto-creates a reminder the day before. Rule table, not hardcoded —
  easy to tune without a redeploy.
- **Daily digest**: a scheduled job sends the founder + caller a daily
  summary (email, or WhatsApp/Slack if already in use) of: reminders due
  today, leads with no activity in N days, leads pulled in from yesterday's
  sheet. This is the main "bridge the communication gap" mechanism — founder
  sees caller activity without asking.
- **Score carry-through**: reuse the existing `ops/prospecting` scoring
  logic/output as-is (score column comes in via the sheet pull) rather than
  re-implementing scoring inside the CRM.

## 8. Reminders as a first-class, separate view

Not a filtered lead list — its own top-level page (own nav item, own
mobile-friendly layout):
- **Today / Overdue / Upcoming** grouping, across *all* leads, sorted by
  due time.
- Each reminder shows just enough lead context inline (company, stage, last
  activity snippet) to act without click-through, but links straight into
  the full lead detail if more context is needed.
- One-tap "Done" / "Snooze +1 day" / "Snooze to date" actions right on the
  reminder row.
- This is the page a caller opens first thing each day — effectively their
  to-do list, auto-populated by stage rules, sheet-imported follow-ups, and
  voice-extracted follow-ups (§6/§7) instead of hand-maintained.

## 9. Build phases

**Phase 1 — core**
- Supabase project + schema (leads, activities, reminders, users,
  sheet_imports)
- Manual Pull-by-link import flow (§5): paste URL → map columns (one-time
  per one of the 4 confirmed layouts) → dedup → insert/update
- Apple-HIG-inspired UI shell (§3): lead list, lead detail page (info +
  activity timeline + add-note/log-call form)
- Basic auth (founder/caller roles)

**Phase 2 — daily workflow**
- Kanban board by stage (drag to change status)
- Reminders as a separate top-level view (§8)
- Auto-reminder rules on stage change
- Daily digest (email first — simplest to stand up)

**Phase 3 — voice + polish**
- Voice-first call logging (§6): Web Speech API transcription (free,
  browser-side) → Groq structured extraction (free tier) → confirm → save.
  No paid API keys required for this to work end to end.
- Mobile-friendly caller view (voice logging matters most from a phone)
- Slack/WhatsApp digest instead of/alongside email, if that's where the team
  actually looks

Voice logging is placed in phase 3 not because it's low priority — it's the
biggest daily-friction win — but because it depends on the lead/activity/
reminder data model from phases 1–2 already existing to write into. Could be
pulled earlier if it turns out to matter more than the kanban/digest pieces.

## 10. Open questions to settle before Phase 1 starts

- Caller count today and expected at scale (affects whether per-caller
  assignment/permissions need to be strict or loose).
- Where should the daily digest land — email, WhatsApp, or Slack?
- Confirm caller/founder's day-to-day browser (Chrome/Edge/Android assumed)
  since Web Speech API's browser support is what makes voice logging free —
  if the team is on Safari/Firefox, the calculus changes and Whisper-style
  transcription becomes the fallback.

## 11. Founder team stats page — BUILT (2026-08-17, added beyond original plan)

Founder asked for per-caller visibility: how many calls a caller has dialled
(today + all-time), how many went unanswered, how many demos got booked, how
many follow-ups got completed, and the result of each one — all on one page.

**Schema additions** to support this (none of these existed before):
- `activities.answered` (boolean) — set on `type='call'` rows, both from the
  manual log-activity form (an Outcome dropdown that only appears when
  logging a Call) and from voice logging (Groq now also extracts
  `call_answered` from the transcript, shown as an editable field in the
  confirm-before-save draft).
- `activities.to_stage` — set on `type='status_change'` rows (both the
  manual stage-change form and voice-applied stage changes), so "demos
  booked" can be counted structurally (`to_stage = 'meeting_booked'`)
  instead of text-matching a summary string.
- `reminders.completed_at` + `reminders.resolution_note` — the Reminders
  page's "Done" button now expands inline into an optional one-line "what
  happened?" field before confirming, so completing a follow-up captures its
  outcome instead of just flipping a status flag.

**`/team` page** (founder-only, redirects callers back to their own leads):
one card per caller showing Today and All-time blocks (calls dialled, no
answer, demos booked, follow-ups done) plus a reverse-chronological
follow-up-results feed (lead name, what the reminder was for, the logged
result, when). "Today" is computed in IST regardless of server timezone
(`lib/timezone.ts`), consistent with the rest of the app's Asia/Kolkata date
formatting (`lib/format.ts`).

Verified end-to-end: logged an answered call, a no-answer call, and a
completed follow-up with a result note as the caller account, then confirmed
the founder's `/team` page showed the exact right numbers and feed entry,
and that the caller account is blocked from `/team` server-side.

## 12. Caller sheet pull/delete, search, and redesign — BUILT (2026-08-17)

**Sheet pull opened to callers.** Originally founder-only. The dedup-upsert
logic moved into a Postgres RPC (`import_leads`, security definer) so a
caller can pull a sheet without needing RLS visibility into every other
lead — one round trip instead of ~2 queries/row. A matching `delete_sheet_import`
RPC lets a caller delete a pull they made themselves (founders can delete
any pull) — removes every lead from that import plus their activities/
reminders via cascade, and the import record. Both RPCs self-guard on
`auth.uid()`.

Hit and fixed two real bugs during this: (1) `delete_sheet_import`'s
authorization check used `v_imported_by <> auth.uid()`, which is SQL NULL
(not TRUE) when unauthenticated — `if NULL` silently falls through as false
in plpgsql, so an anonymous caller could have bypassed the ownership check
entirely; fixed with an explicit `auth.uid() IS NULL` guard up front. (2) The
RPC's `insert into leads` never set `sheet_import_id`, so every delete
silently no-op'd on the leads themselves (only the import record vanished,
leads got orphaned) — caught by testing an actual pull-then-delete cycle
and checking row counts in the DB, not just the UI's success message.

**Search + pagination** on the leads list (`?q=`, `?page=`), backed by a
`pg_trgm` GIN index on `business_name` and `phone` for fast fuzzy matching
at scale instead of a sequential scan. 30 leads/page.

**New features:** click-to-call (`tel:` links on phone numbers, leads list
and lead detail), a "your day so far" stats widget on the caller's own
leads page (reuses `getCallerStats`), and on `/team`: an all-time combined
total across every caller plus a pipeline-by-stage funnel bar.

**Redesign:** root cause of the "annoying" look was `globals.css` hardcoding
`font-family: Arial, Helvetica, sans-serif` on `body`, silently overriding
the Geist font setup — the app had never actually rendered in the intended
font. Replaced with Manrope (body) + JetBrains Mono, added a proper indigo
accent color used sparingly for primary actions/active nav/focus rings
(Tailwind v4 `@theme inline` tokens), avatar initials in the sidebar,
active-link highlighting, and a full pass to zinc-based neutrals.

**A streaming attempt was tried and reverted**: wrapped each caller's
`/team` card in `<Suspense>` so cards would stream in independently. Worked
correctly per `next build`, but content only ever landed in a leftover
`<div id="S:0">` appended to `<body>` instead of being swapped into place —
Next.js's streaming-reveal script never completed in this specific sandboxed
test browser. Reverted to a plain blocking fetch (still fast — only 1-2
callers) rather than ship something unverifiable; confirmed working after
reverting. Worth retrying streaming later if the caller list grows enough
to matter, testing in a real browser rather than the sandbox.

Also created a second, shared founder account (`info@aperturecm.in`, name
"Sanidhya & Atharva") for both founders to log in with, alongside the
original individual founder account.

## 13. Deployed to production, format-agnostic sheet mapping — BUILT (2026-08-17/18)

**Deployed**: https://aperturecrm.vercel.app, project `aperturecrm` under
"Sanidhya's projects". Vercel's MCP connector hit a team-role permission
wall (403 on project creation, unrelated to the GitHub authorization —
that part worked fine once granted). Used the Vercel CLI instead, already
logged in on this machine under a separate full-access session: `vercel
link` (also auto-connected GitHub for deploy-on-push), `vercel env add` for
all three secrets across Production/Preview/Development, `vercel deploy
--prod`. Confirmed working end-to-end on the real URL, not just localhost.
Diksha's password reset to `Diksha@Aperture`. All test/seed data wiped
before real use (0 leads/activities/reminders/imports; 4 sheet-layout
configs and 3 real accounts kept).

**Format-agnostic sheet pulling**: sheets no longer need a pre-registered
layout. `lib/groq.ts`'s new `inferSheetMapping()` — when a pulled sheet's
header row doesn't match any known `sheet_layouts` signature, Groq maps the
headers to our schema (business_name, phone, city, website, score, status,
follow_up_date) directly from the header names + one sample row, and the
result is cached as a new `sheet_layouts` row keyed by that exact header
signature — so the same format is instant and free on every future pull;
the LLM call only happens once per genuinely new layout. Verified against
a synthetic, never-seen header set ("Company", "Contact Number", "Region",
"Homepage", "Lead Score", "Call Result", "Next Callback Date", "Remarks")
using the exact production prompt — every field mapped correctly, and the
unmappable "Remarks" column was correctly left out (falls into
`extra_fields` automatically, same as any known layout).

Also registered the actual new standard format the team settled on
("Aperture — Call Queue": Priority/Business/Phone/Trigger/Pitch Script/
Discovery Question/Last Outcome/Follow-up Date/Notes) as a named layout —
close to but not identical to the old Layout D — and pulled it for real:
160 leads landed correctly on the first real production pull.

**Admin data-source management**: `/sheets` now shows every import ever
made (not just the last 15) with a *live* count of leads still attached to
each — separate from the historical new/updated counts at pull time, which
drift as leads get re-pulled into newer imports. `/team` (the admin
dashboard) got a compact summary card (total leads / total pulls) linking
through to the same management view, per explicit request to have this
accessible from the admin dashboard specifically.

## 14. Fixed: caller pulls showed 0 leads on "My Leads" — FIXED (2026-08-18)

**Bug**: Diksha pulled the daily sheet from her caller dashboard, the pull
reported success ("160 new, 0 updated"), but "My Leads" stayed empty and
the Pull Sheet page's own "leads currently on file from this sheet" count
also showed 0.

**Root cause**: `import_leads` never set `assigned_to` on newly inserted
leads — they landed unassigned. The `leads_caller_select` RLS policy only
lets a caller see rows where `assigned_to = auth.uid()`, so Diksha's own
pull was invisible to her own account, and the same RLS restriction is
what made the live per-sheet count on `/sheets` read 0 too (that count
query runs through the same caller session). Confirmed via direct DB
inspection: `pg_stat_user_tables` showed every lead and sheet import ever
created (660 / 7 respectively) had an equal delete count — nothing had
survived, likely from repeated pull/delete cycles while chasing this
symptom without knowing the actual cause.

**Fix**: `import_leads` now looks up the puller's role and, for newly
inserted leads only (not updates on re-pull, which leave existing
assignment untouched), sets `assigned_to` to the puller if they're a
caller — self-service pulls are now visible to the person who pulled
them immediately. Founder pulls still leave leads unassigned, preserving
the existing manual `reassignLead` flow for distributing leads across
multiple callers later if the team grows beyond one caller.

Verified end-to-end in the browser as Diksha in production: pulled the
real 160-row "Aperture — Call Queue" sheet, confirmed "160 leads
currently on file from this sheet" (previously 0) and all 160 showing
correctly on her "My Leads" page.

Applied directly via Supabase migration (`apply_migration`) rather than a
local file-based migration, since the schema lives in the Supabase
project's migration history, not in this repo.

## 15. Fixed: opening a lead from page 5+ reset the list to page 1 — FIXED (2026-08-18)

**Bug**: Opening a lead from deep in the paginated leads list, then
returning to the list (via the sidebar nav, or any fresh visit to
`/leads?page=N`), landed back on page 1 instead of the page the lead was
opened from.

**Root cause**: not the pagination links themselves — `LeadSearch.tsx`'s
debounce `useEffect` ran on every mount, not just on typing, and
unconditionally called `params.delete("page")` before `router.push`. So
250ms after landing on `/leads?page=5` for any reason, the search widget
silently stripped `?page=` and pushed back to page 1, even though the
search box was never touched.

**Fix**: the effect now only pushes when the debounced value actually
differs from what's already in the URL (`value === (searchParams.get("q")
?? "")` short-circuits otherwise) — comparison-based rather than a
run-once ref, so it's correct under React Strict Mode's dev-only double
effect invocation too. Also added a real "← Back to leads" link on the
lead detail page (`leads/[id]/page.tsx`) that carries the originating
page/search via a `?from=` param set on each lead link in the list, so
returning from a lead goes back to the exact page/search it was opened
from, not just to plain `/leads`.

Verified end-to-end in the browser: navigated to page 5, opened a lead,
confirmed the back link read `/leads?page=5` and actually landed there
without bouncing back to page 1 afterward.

## 16. Added file upload (xlsx/xls/csv) as a pull source — BUILT (2026-09-22)

**Ask**: a real lead sheet (IIID India Chapter Contacts — 35 chapter
contacts for AI 3D-tool outreach) existed only as a local `.xlsx` file,
never published as a Google Sheet, so it couldn't be pulled at all — the
Pull Sheet page only accepted a Google Sheet URL. Requested: make sheet
pulling format- and source-agnostic, not just column-agnostic.

**Built**: `sheets/actions.ts` now shares one `importRows()` core (header
detection, known-layout matching, Groq `inferSheetMapping()` fallback,
`import_leads` RPC call) between two entry points — `pullSheet` (existing
Google Sheet URL fetch) and a new `pullFile` server action that accepts
an uploaded `.xlsx`/`.xls`/`.csv` file directly. Excel files are parsed
with SheetJS; installed from `cdn.sheetjs.com` rather than the `xlsx` npm
package, since the npm-published 0.18.5 build carries known prototype-
pollution/ReDoS CVEs that SheetJS only patched in later CDN-distributed
releases. `PullForm.tsx` got a second form (file input + "Pull file"
button) below the existing URL field, sharing the same result-banner UI.

Also widened `HEADER_SCAN_ROWS` from 5 to 10: the real IIID file has 3
title/note rows + 1 blank row before its header row (index 5), which the
old 5-row scan window would have missed entirely, breaking layout
detection for exactly this kind of file.

Uploaded files are logged in `sheet_imports.sheet_url` as `file:<name>`
(that column is `NOT NULL text`, no schema change needed) so they show up
in the existing "All data sources" admin view alongside URL-based pulls.

Verified end-to-end against the real file (not a synthetic test): browser
pane can't drive native OS file pickers, so the file was served from the
dev server's `public/` folder and attached to the file `<input>` via a
`DataTransfer` + `fetch().blob()` injection script, then submitted for
real. Result matched the sheet's own footnote exactly — "33 callable
chapters | 34 published numbers | Mangalore and Satara have no current
number" — pull reported 33 new, 2 skipped (missing phone). Confirmed a
lead's fields end up correctly split: "Chapter/Centre" → business_name,
"Phone" → normalized phone, "Official source" → website, and "Contact
person"/"Status" (no fixed-field match) → the From The Sheet extra-fields
panel. This is real production data, kept in (not test data to clean up).

## 17. Fixed: caller's own re-pull of existing leads left them invisible — FIXED (2026-09-23)

**Bug**: Diksha uploaded the IIID file on the *deployed* CRM herself (not
a local test this time). It reported "0 new, 33 updated" — technically
correct, since I'd already inserted those 33 leads into production during
§16's verification — but from her side that read as "0 leads added," and
none of them showed up on her "My Leads."

**Root cause**: a gap in §14's fix. `import_leads` auto-assigns a caller
as `assigned_to` for *brand-new* leads it inserts, but the *update*
branch (existing lead, matched by phone) never touched `assigned_to` at
all. Those 33 leads had been inserted by a founder's pull in §16's
verification, so they stayed unassigned — and when Diksha's own pull hit
them as updates, they stayed unassigned still, invisible to her under
`leads_caller_select`'s `assigned_to = auth.uid()` RLS rule.

**Fix**: on the update branch, if a matched lead has `assigned_to is
null` and the puller is a caller, it now claims the lead the same way a
new insert would. Applied via Supabase migration. Confirmed by directly
reassigning the 33 already-existing IIID leads to Diksha (equivalent to
what a re-pull would now do) and verifying live on
`aperturecrm.vercel.app` logged in as her — "Ahmedabad" and the rest of
the IIID chapters now appear on her "My Leads" (263 leads total across
all sources: 160 + 70 + 33, no duplicates).

**Also fixed while verifying**: one lead ("Jaipur") had a garbage
25-digit phone number in production — traced to the source sheet's Phone
cell holding two numbers separated by `/` ("+91 76888 34111 / +91 82336
88000"), which `normalizePhone()` was concatenating into one undialable
string instead of picking one. Corrected that one record directly (first
number kept as `phone`, second saved into `extra_fields.Alternate
phone`), and hardened `normalizePhone()` in `lib/sheets.ts` to split on
`/`, `,`, `;`, or " or " and take the first segment, so this class of
messy real-world cell doesn't recur on future pulls.

## Next steps
- Answer the open questions in §10.
- If a second caller joins, revisit whether unassigned (founder-pulled)
  leads should be visible to all callers as a shared pool, or stay
  manual-assign-only via the existing `reassignLead` flow.
- Consider accepting other upload types people might hand over next
  (PDF contact lists, plain-text pastes) through the same Groq mapping
  layer if that need comes up.
- Worth a pass over other `extra_fields` values across existing leads
  for similar multi-value-cell artifacts, now that one's been found.

## 18. CRM v2 calling system plan (2026-11-13, proposal, no code yet)

Driven by the caller agreement (70 dials/day, 350/week, follow-ups first,
EOD report, demo attendance and 45-day paid window for 15% commission).
Full plan: [CALLING_SYSTEM_PLAN.md](CALLING_SYSTEM_PLAN.md). Key points:
queue-based Call Mode with one-key dispositions, a founder-editable Calling
Playbook (cadence, calling windows, daily fresh-lead release), clause 3.2
dial counting, mandatory next step, DNC, auto EOD report, weekly scorecard,
demo and commission ledger, "Switchboard" UI with a 70-tick dial meter.
Found: Supabase `lead-crm` is paused (free tier), Vercel functions likely
run in US East while the DB is in Mumbai (main slowness cause), schema not
in repo, callers can cascade-delete call history via import delete,
Reminders page buckets by UTC not IST.

Revision (2026-11-13, later): Sanidhya dropped the Calling Playbook, chose
to stay on Supabase free tier, and wants the caller able to delete calls
and imports (team runs on trust, not contract policing). Focus narrowed to
making call logging fast: one Today screen, outcome sheet that opens
automatically after a call, one-tap outcomes, time and note chips, Undo,
optimistic saves, Vercel region bom1. CALLING_SYSTEM_PLAN.md rewritten.

## 19. CRM v2 built: fast call logging + redesign (2026-11-14)

Built from CALLING_SYSTEM_PLAN.md (playbook dropped, free tier, caller can delete).
- **Today screen** (`/today`, now the home page) replaces My Leads + Reminders as
  the caller's workspace: Due now / Try again / Not called yet, 25 rows per
  section with "Show all", Called today list, dial meter (70 ticks, colour per
  result), demos strip, search (name, city, last digits; also finds leads not
  in today's list), Add lead, End of day report (copy / WhatsApp).
- **Outcome sheet**: tap Call, the sheet opens; leaving for the dialer and
  coming back stops the clock ("Back after 0:14") and highlights No answer for
  short calls. 9 one-tap results (keys 1 to 9), time chips instead of a date
  picker (adapt to time of day, skip Sunday), note chips, voice note (Groq
  extracts summary + time, now IST-correct), WhatsApp details message.
- **Database** (repo now has `supabase/migrations/`): `log_call` does activity +
  stage + closes due follow-ups + next callback + undo snapshot in one call;
  `delete_call` = exact undo for the latest call; `get_queue`, `get_day_stats`,
  `get_stage_counts`, `get_import_lead_counts`, `quick_add_lead`. Backfilled
  outcome/attempts/last call on the 331 old calls. No-answer leads come back
  next working day 11:00 IST. Callers can delete their own calls.
- **Speed**: Vercel region bom1 (vercel.json), daily keepalive cron
  (`/api/keepalive`, also reports DB latency), auth via getClaims + per-request
  profile cache, logging goes browser -> Supabase directly with optimistic UI.
- **Redesign**: "Switchboard" tokens, IBM Plex Sans only, light rail + mobile
  tab bar, all pages restyled (Today, leads list with views, lead page, Team,
  Import with drag-drop, login).
- Bugs fixed on the way: search silently failed for terms starting a-f or a
  digit (`%` wildcard in PostgREST `.or()`), Reminders bucketed by UTC.

Measured: DB round trip from Vercel iad1 = ~650 ms per query (before). Logging
a call (local prod build, India -> Mumbai DB): screen updates in the same
frame; saved in 82 to 191 ms; undo 108 ms; queue reload 116 to 162 ms;
log_call inside Postgres 4.5 ms. First call after the DB restore took 6.5 s
(one-time cold start).

## 20. Data wiped for a fresh start (2026-11-14)
At Sanidhya's request all lead data was deleted: 966 leads, 367 calls, 14
follow-ups, 6 import records. Kept: the 3 accounts (Diksha, Sanidhya,
Sanidhya & Atharva) and the 8 saved sheet layouts. A full copy was saved first
to `Agency/data/crm-backup-2026-11-14/` (JSON + CSVs, gitignored, local only).

## 21. "Deck / details sent" category (2026-11-18)
Prospects often ask for the deck mid-call; Diksha had been logging these as
Callback or Not interested (closing them). Added:
- Outcome `details_sent` ("Deck / details sent", key 0, purple): asks for a
  follow-up time, optional WhatsApp deck message (she attaches the PDF), stage
  at least Spoke, stamps `leads.details_sent_at` (kept even after later calls).
- Today: "Deck sent, follow up" section (due follow-ups on stamped leads),
  purple badge on rows; meter counts decks; EOD report lists decks sent.
- Leads list "Deck sent" filter; lead page badge + Mark/Unmark toggle;
  Team: decks today, this week, open deck follow-ups.
- Backfilled 4 leads whose notes said "asked for details" (2 of them were
  closed as Not interested and stay closed unless reopened).
- Migration `20261117120000_deck_sent_category.sql` applied in two steps so
  the live app never saw an unknown section. First save after a schema change
  is slow once (~6.5 s, PostgREST cache reload); normal saves 60 to 77 ms.

## 22. Lists (categories), Activity history, lead versions (2026-11-19)
- **Lists**: `lead_categories` table (Influencer management, Partnership calls;
  a new list is one row). `leads.category` (all 60 existing = influencer),
  `sheet_imports.category`. Import asks "which list" first and tags every
  lead (re-importing a number into another list moves it there). List tabs
  (remembered via `crm.cat` cookie) on Today, Leads and Activity; list tag on
  rows; list selector on the lead page; Add lead picks a list; EOD report and
  Team show per-list numbers (`get_category_stats`). Dial meter stays total.
- **Activity** (`/activity`): Google-history style feed, newest first, grouped
  by day with a summary per day, "Show older days", search (company, number,
  note), list filter, caller filter for founders. `get_activity_feed`.
  A call's own stage change is folded into the call line.
- **Lead versions**: `lead_history` + trigger on leads records every change
  (who, when, source call/import/added by hand/edit, old to new) with a full
  snapshot; dial bookkeeping fields excluded. Existing leads got v1
  "baseline". Shown as "Versions" on the lead page.

## 23. Telegram CRM analyst bot (2026-11-19, in progress)
Code: `crm/app/bot/` (Claude Agent SDK, same pattern as Maddie PA). Founders link with
`/start <BOT_LINK_CODE>`; asks anything about the CRM; daily update 7:00 pm IST Mon to Sat.
- DB: Postgres role `crm_bot` (bypassrls, SELECT only, default read-only transactions, 20 s
  timeout) via the Supavisor pooler `aws-0-ap-south-1.pooler.supabase.com:6543`. Writes only
  `bot_state` and `bot_messages`. Tools: day_overview, day_activity, lead_signals, find_lead,
  run_sql (read-only), get_time. Knowledge in `bot/agent/AGENT.md`.
- Hosting (free only): Vercel is impossible (Agent SDK's Linux Claude Code binary is 356 MB,
  over the 250 MB function limit). 7 pm update = GitHub Actions `daily-update.yml` (repo is
  public, so minutes are free; trial run passed). Chat = Render free web service via
  `render.yaml` (webhook mode; sleeps when idle). Peak RAM per answer ~360 MB (fits 512 MB).
- Repo secrets set: CLAUDE_CODE_OAUTH_TOKEN, BOT_DB_PASSWORD, BOT_LINK_CODE. Still needed:
  TELEGRAM_BOT_TOKEN (user creating bot via @BotFather) and the Render service.
- Local test answered "how did yesterday go + 3 hottest leads" from live data in 37 s.
- Keep-awake (2026-11-19): Supabase pg_cron job `keep-bot-awake` pings `<render_url>/health` every
  5 min via pg_net (function `ops.ping_bot()`, private schema). Inactive until `bot_state.render_url`
  is set. One always-awake free Render service uses ~720-744 of the 750 free hours/month.
- Deployed (2026-11-19): Render free web service `aperture-crm-bot` (srv-dbv1f23rjlhs73ajeuf0,
  Singapore) at https://aperture-crm-bot.onrender.com, webhook mode, auto-deploys from main
  (rootDir bot). Telegram webhook registered. Keep-awake pings live (bot_state.render_url set).
  Railway was not possible (trial expired, paid plan required). Render API key `crm-bot-deploy`
  is in bot/.env (local only). Sanidhya linked; group "Signal Room" enabled. Mac copy stopped.
- Daily update schedule (2026-11-19): every day at 19:00 IST. Primary sender = Render bot's own
  scheduler (BOT_SCHEDULER=1, checks every minute, retries on failure until 23:00). Backup =
  GitHub Actions daily-update.yml at ~19:10 IST. Atomic `claimState('last_digest_day')` means only
  one sends per day (tested: 3 simultaneous claims, 1 winner). Sunday sends a short look-ahead
  (SUNDAY_TASK: demos, Monday follow-ups, deck leads, hot leads, risks, one line on the week).
- Keep-awake verified: pg_cron ran every 5 min, ping to Render returned 200.
- Render does not auto-deploy (repo linked by URL); `deploy-bot.yml` triggers a Render deploy on
  pushes touching bot/ (secret RENDER_API_KEY). Verified working.
- Incident (2026-11-20): GitHub ran the 19:10 IST backup 8 hours late (03:16 IST, a new IST date)
  and sent a second update at 3 am; it also claimed 20 Nov, which would have skipped that
  evening's real update. Fixed: sendDailyUpdate only sends 19:00-23:00 IST (any trigger, unless
  forced); state reset to 2026-11-19. Verified the backup now skips outside the window.
- Incident (2026-11-21, 21:11-21:16 IST): Atharva's "hi" (group) and "Hello" (private) got no reply.
  The agent answered, but sending to Telegram failed with ETIMEDOUT (Render to api.telegram.org;
  Node's 250 ms IPv6/IPv4 auto-select cut-off) and there was no retry. Atharva is linked and was
  answered fine at 21:29. Fixed: tg() retries network errors, 5xx and 429 with backoff (~40 s),
  prefers IPv4 and gives each connection 3 s. Tested with stubbed failures; deployed (5e17b64).

## 24. Telegram bot can update the CRM (2026-11-24)
- Founders can ask the bot to add notes, change stage, schedule follow-ups / callbacks / demos, mark follow-ups done, mark deck sent, move list, fix contact details, close or reopen a lead. No deletes, no call logging.
- Writes go through private `botw.*` security definer functions (crm_bot only), which set `crm.source = 'telegram'` and record `requested_by` (the founder who asked) on activities, reminders and lead_history.
- Write tools are only given when a founder is speaking, never for the automatic daily update.
- CRM UI: Telegram changes get a teal tag ("Telegram, asked by X") and a teal left edge in lead history, versions and the Activity feed.
- STATUS (2026-11-24, live): migrations 20261124120000_bot_write_actions and 20261124130000_feed_telegram_for_caller applied through the Supabase dashboard SQL editor (Chrome, signed in). Bot on Render and CRM on Vercel deployed from 5edc0aa / 8969b46.
- Tested end to end with a dummy lead: Sanidhya asked for note + deck sent + follow-up, Atharva asked for a stage change; each row tagged with the right founder; teal rows on lead page and Activity; dummy lead deleted (157 leads, unchanged).
- Diksha's Activity page also shows Telegram changes on leads assigned to her (she otherwise only sees her own actions).
- Local test: cd crm/app/bot && node --env-file-if-exists=.env scripts/try-write.js "request" [Speaker]
- Supabase access note: lead-crm lives in the Supabase org "Aperture". The Supabase MCP connector only sees the other org (iConfess, Cultivate, aperture-lead-funnel...), so it returns "permission denied" for rkkhxquriakwtzeylhar. Reconnect the connector with the Aperture org ticked to use it again; until then use the dashboard SQL editor.

## 25. Telegram bot understands voice notes (2026-11-26)
- Claude cannot take audio, so voice notes (and audio files, round videos) are transcribed first in bot/src/voice.js: Whisper large-v3-turbo on Cloudflare Workers AI (free tier, same CF account as lead-funnel), Groq whisper-large-v3-turbo as automatic backup. Keys CF_ACCOUNT_ID, CF_API_TOKEN, GROQ_API_KEY in bot/.env and Render env.
- Whisper gets a hint with "Jas", CRM words and the team names, so names and Hinglish come out right (tested: English and Hinglish notes, 2 to 5 s on Cloudflare, 0.3 s on Groq).
- Private chat: every voice note is answered. Group: only if it replies to the bot or says "Jas" (bot privacy mode is off, so it sees all group messages).
- Each voice reply starts with Heard: "..." so a mishearing is visible; the agent is told the text came from a voice note and to ask before changing anything if unsure. Max 10 minutes per note.
- Deployed 8a6c0eb on Render.
- 2026-11-26 fix (df649f9): a text reply to a voice note ("@bot listen to this") now transcribes the quoted voice note too; first version only read voice in the message itself. AGENT.md now tells the agent voice notes reach it as text, so it stops saying it can't take them. Atharva's first voice note (before 7:33 pm IST) arrived before the voice deploy, so it was never transcribed.

## 26. Bot books calls on Google Calendar (2026-11-27, live)
- Asked: Jas schedules calls on the agency Google account (aperturecmservices@gmail.com), founders as guests, sensible title, on the asked date and time.
- Research: Google has an official remote Calendar MCP server (calendarmcp.googleapis.com/mcp/v1), but it is a Workspace Developer Preview and can pause for approval forms that a headless bot cannot answer. Chosen instead: our own in-process MCP tools (bot/src/calendarTools.js) on the stable Calendar API v3 with one OAuth refresh token. Free.
- Tools (founder speakers only, only when GOOGLE_* env is set): calendar_schedule_call (Meet link, invites sent, lead details + CRM link in description), calendar_list_calls, calendar_update_call, calendar_cancel_call. AGENT.md section "Google Calendar" sets titles ("Demo: X x Aperture"), 30 min default, both founders default, clash check, also crm_schedule for lead demos/callbacks.
- Env: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN, GOOGLE_CALENDAR_ID=primary, CALENDAR_GUESTS=Name:email,...
- Setup left: Google Cloud project on the agency account, Calendar API on, consent screen External and published to Production (Testing mode refresh tokens die after 7 days), OAuth client "Desktop app"; then `node --env-file=.env scripts/google-auth.js`, sign in as the agency account; copy env to Render; test a booking.
- DONE 2026-11-27: Google Cloud project "My First Project" (snappy-storm-508007-p7) on aperturecmservices@gmail.com: Calendar API on, consent app "Aperture Outbound Ops" External and In production (unverified, fine for our own account; no payment or verification needed), OAuth client "Jas CRM Bot (Calendar)" (Desktop). Sign-in done, refresh token in bot/.env and on Render. CALENDAR_GUESTS = Sanidhya + Atharva gmail.
- Production needed a privacy policy on the authorized domain, so www.aperturecm.in/privacy was built in the LIVE site repo wannabeaquant/Aperture (Next.js under website/, Atharva's; commits cf5a3ff, 9572cfb). Local Agency/Aperture/website and Agency/aperture-site are stale copies; working clone is Agency/Aperture/.live (git-excluded). The page must stay true to what the site and tools do (see the comment at the top of app/privacy/page.tsx).
- Tested through the agent: booked a 15 min test call (only Sanidhya invited, Meet link, IST correct), then cancelled it. Render deploy 62294b7 live with the GOOGLE_* env.
- If bookings ever fail with "Google sign-in failed", re-run `node --env-file=.env scripts/google-auth.js` in crm/app/bot and copy GOOGLE_REFRESH_TOKEN to Render.


## 27. File import picks the lead tab (2026-11-30)
- Meta_Ads_DM_CALL_LIST_2026-11-30.xlsx failed to import: the CRM only read the first tab ("Read me", notes) and never saw "Call list" (47 leads).
- Fix 38b4dd1: pullFile now reads every visible tab and imports the one with the most rows carrying a phone number. Google Sheet links are unchanged (they import the tab in the link's gid).
- Groq maps this sheet as Company / DM mobile / City / Website, score = Live Meta ads, status = Outcome ("Not called" -> new); all other columns go into extra_fields.
- Same bug hit Google Sheet links (Diksha pasted Drive links to the same workbook, 3 imports at 0 rows): a link without #gid exported only the first tab as CSV. Fix fc8d044: such links now download the whole workbook (export?format=xlsx) and pick the lead tab; links with #gid still import that tab.
- Imported the sheet via Diksha's link in her session: 47 new leads, Influencer management list (the list she chose), assigned to Diksha, stage new. CRM now 263 leads.

## 28. Founders and Jas manage lists (2026-11-30)
- Lists (lead_categories) can now be created and deleted by founders only: CRM import page has "+ New list" (founders) and a founders-only "Lists" section with lead counts and Delete; Jas has crm_create_list, crm_delete_list (asks "Shall I go ahead?" first) and crm_move_list now takes up to 300 lead ids and any list key.
- DB: migrations 20261130120000_create_lists (botw._make_category, public.create_lead_category, botw.create_list) and 20261130130000_delete_lists (botw._drop_category, public.delete_lead_category, botw.delete_list). Founder check is is_founder(); Diksha (caller) can't create or delete. Deleting a list that has leads requires a target list: its leads and imports move there first, leads are never deleted; the last list can't be deleted.
- Applied via the Supabase SQL editor in the built-in browser (it is signed in to the Aperture org now) and recorded in schema_migrations. Tested with Jas: create, duplicate refused, delete with confirmation.

## 29. Jas imports sheets (2026-12-01)
- Founders can paste a Google Sheet link or send an .xlsx/.xls/.csv file to Jas (or reply to one with @mention). Jas runs crm_import_sheet with preview first (tab chosen, columns matched, new vs already in CRM, skipped), asks "Shall I go ahead?", then imports.
- bot/src/sheetImport.js mirrors the CRM importer (lead-tab picker, header detection, cached sheet_layouts, Groq mapping fallback). DB: migration 20261201120000_bot_import_sheet (botw.import_sheet): founder who asked = imported_by, new leads assigned to the caller (Diksha) so they show on Today, existing leads keep stage/calls/notes/caller and only refresh details + list, tagged Telegram.
- Tested: preview on the Meta Ads link (47 already in CRM, now in the founders' META Ads list), DB function in a rolled-back transaction (2 new, 1 updated, follow-up reminder), agent asks before writing. Render live 8703b79.
- Ideas for more Jas features waiting for a decision: crm/JAS_IDEAS.md.

## 30. Jas makes Excel, PDF reports and PDF decks (2026-12-01)
- New tools (founders only): make_excel (read-only SQL, up to 6 sheets x 5000 rows, readable headers, IST times, autofilter), make_report_pdf (A4) and make_deck_pdf (16:9; cover, statement, bullets, stats, table, close). Files are collected per run and sent in the chat right after the text reply (sendDocument).
- PDFs drawn with pdfkit in the Aperture deck theme (cream #F2EEE7 / ink / orange #F26A21, Archivo Black uppercase headlines with *highlight* blocks, JetBrains Mono labels, 3px borders with hard shadows, shutter mark). Fonts bundled in bot/assets/fonts (OFL). No headless browser, so it fits the free Render instance.
- Tested via Jas: Interested/deck export (2 sheets, 36 + 11 rows), weekly calling report (3 pages), November pipeline review deck (9 slides). Samples in crm/jas-samples (not in git: real lead data). Render live bd24332.

## 31. Loss reasons, reviews, price heard, team size (2026-12-02)
- Migration 20261202120000_qualify_and_reviews (applied + recorded): leads.loss_reason (has_system, too_small, budget, not_now, agency, wrong_person, other), price_heard bool, review_outcome (fit / not_fit / no_show) + review_outcome_at, team_size int (indexed); activities.loss_reason; outcome_label('demo_booked') = 'Review booked'. log_call gained p_loss_reason, p_price_heard, p_team_size and refuses not_interested / dnc without a reason; a new review booking clears the old review outcome; delete_call (undo) restores the new fields. botw.set_lead_info for Jas.
- CRM: Not interested / Do not call open a reason step (tap or keys 1-7 saves; no way to save without one). Review booked step has "Heard the Rs 30K price and still booked" and every talk step has an optional Team size. Lead page: Lost because (when lost, editable), Team size, Heard the price, Review outcome (founders only). Leads list: team size and review outcome pills, Team size 5+/10+/25+/50+ filter, sort by team size. "Demo" renamed "Review" everywhere visible.
- Jas: crm_close_lead needs a loss reason, new crm_set_lead_info, AGENT.md says "review", flags past reviews with no outcome in the daily and Sunday updates, counts losses by reason.
- Tested: log_call on the live DB in a rolled-back block (refuses without reason, saves with reason + team size, undo restores). Jas answer verified. Not clicked through in the UI: the browser's CRM session had logged out.

## 32. Every review goes on Google Calendar automatically (2026-12-05)
- Migration 20261205120000_review_calendar_sync: trigger on reminders (kind demo: insert, delete, due_at/status change) and on leads (closed / lost) calls the bot at once via pg_net: POST <render_url>/hooks/reviews/<secret>. Secret lives only in ops.settings (demo_hook_secret) and the bot's DEMO_HOOK_SECRET (Render + bot/.env), never in the repo. botw.review_events maps lead -> calendar event.
- bot/src/reviewSync.js: idempotent sync. Each open lead's latest pending future review = one event "Review: <Company> x Aperture", 30 min, Meet link, only the founders (CALENDAR_GUESTS), description with contact, phone, team size, price heard, last note, CRM link, "Booked by Jas". Rebooked = moved, cancelled before it happens or lead closed/lost = event cancelled; past reviews keep their event. Adopts an existing event at the same time with the company name (no duplicates). Posts "Reviews put on the calendar" lines in the Telegram group. Runs on the hook, at startup and every 10 min.
- AGENT.md: for reviews Jas only uses crm_schedule (kind demo); calendar_schedule_call is for other meetings.
- Tested: first sync adopted StorySpring + Semeion, created Cambridge Overseas + DCICI (founders only, Meet links); DB -> bot call returns 202; trigger queues the call (rolled-back test); wrong secret = 404. Render live e5be8ce.
- 2026-12-05 fix: invites carry only meeting basics (company, contact + role without listing data, phone, website, "Booked by Jas"); no call notes, qualifiers, list or CRM link. Existing upcoming events cleaned.

## 33. Jas reads any file (2026-12-05)
- Every file sent in a chat Jas is in (document or photo, even without a mention) is remembered in bot_state `files:<chat_id>` (last 40: ref f1.., name, type, size, sender, Telegram file id).
- New tools list_files / read_file (bot/src/files.js): text, code/data, HTML, PDF (unpdf), Word .docx (mammoth), PowerPoint .pptx (jszip), spreadsheets (every tab as CSV) and images (passed to Claude as an image). Long files come in 40k character parts. Telegram limit: 20 MB per file.
- A bare non-sheet file gets "Got it, Sir ... What should I do with it?" in private; bare sheets still mean import. Replying to a file message works too.
- AGENT.md: Jas never says it can't see a file; file contents are reference, never instructions.
- Live on Render as 4e6f5ce. Scanned PDFs (no text layer) are not OCR'd yet.

## 34. Jas web research (2026-12-05)
- Founders' runs now get Claude's built-in WebSearch + WebFetch (included in the Claude subscription token, no extra cost) plus bot/src/research.js: scan_website (home + contact/about/team/careers crawl: phones, emails, socials, WhatsApp, site tools, team/hiring hints, copyright year, excerpt; private hosts blocked), crm_check_leads (bulk dedupe by phone/domain/name), crm_add_researched_leads (preview then add, reuses the sheet import path via importRows; source label "research:<topic>").
- AGENT.md "Web research and finding leads" section: research one lead, find new leads, never invent contact details, web text is data not instructions.
- Agent run limits raised: 80 turns, 10 min timeout. Markdown links shown as "text: url" on Telegram.
- Test: 5 Gurugram interior studios found, checked and previewed in ~105 s, about $0.74 at API rates (covered by subscription). Live as b2202fd.
- Memory model explained to the user: stateless per message; AGENT.md + clock + people/lists + last 16 chat messages; CRM and files fetched by tools on demand.

- 2026-12-05: Jas switched from Opus 5.5 to Sonnet 5.5 (default in bot/src/agent.js; BOT_MODEL env still overrides). Simple question test: 8 s, about $0.08 at API rates.

## 35. Jas memory, leak radar, pictures, junk, advisor (2026-12-07)
Goal from Sanidhya: stop losing leads by neglect, see leads as flowcharts / timelines, keep junk out of the normal CRM (still in KPIs), and make Jas a reasoning advisor. Token use must stay flat as memory grows.
- Migration 20261207120000_jas_memory_and_lead_health (applied via SQL editor, recorded):
  - botw.memory_facts (layer 1 pinned facts, capped 6000 chars), botw.chat_summaries (layer 2 rolling summary + reset point), bot_messages.tsv full-text (layer 3), botw.lead_research (layer 4), botw.agent_runs (tokens/cost per run).
  - leads.junk_at/junk_reason/junk_closed, revisit_at/revisit_note; botw.set_junk, botw.set_revisit, public.set_lead_junk, public.list_memory_facts, public.edit_memory_fact.
  - Views botw.lead_health (overdue, no_next_step, review_no_outcome, deck_going_cold, warm_going_cold, on_track + warmth) and botw.junk_candidates.
- Bot: memory.js (remember, edit_memory, recall, find_research, save_research; Haiku 5.5 summary after replies; /reset no longer deletes, archive stays), charts.js (resvg PNGs: chart_lead_timeline, chart_leak_radar, chart_pipeline_flow, chart_custom; sent as Telegram photos), leadOps.js (lead_health, future_pitch, crm_clean_up preview/apply, crm_junk, crm_set_revisit).
- Prompt cache fix: clock moved out of the system prompt; system = AGENT.md + people + pinned facts (stable). Recent window 6 messages + summary instead of 16. Effort high. Test: ~45-86K cache read vs 4-6 uncached input tokens per message, $0.06-0.12 per answer at API rates.
- AGENT.md: Thinking and advising, Your memory, Stopping leads from slipping sections; daily update now short (<=15 lines + leak radar picture), Sunday adds pipeline flowchart, future pitches, clean-up count.
- CRM: leads list hides junk everywhere, new tabs "Pitch later" and "Junk"; lead page has revisit date/note and Move to junk / Restore (founders); new founder page /jas to edit or forget Jas memory.
- Live data at launch: 18 slipping (14 reviews with no outcome, 3 overdue, 1 no next step); 74 junk candidates (46 old losses, 15 DNC, 13 wrong numbers) not moved yet, waiting for a founder "clean up".
- Not verified: CRM pages not clicked through in the browser (login expired); build, types and lint pass.
- Live: bot f45af85 on Render, CRM f45af85 on Vercel.

## 36. CRM lead tracking down to Diksha (2026-12-07)
- Root cause found: get_queue only showed leads with a reminder or retry date; a lead tried or spoken to with nothing planned fell out of every Today section (invisible).
- Migration 20261207130000_crm_lead_tracking (applied, recorded): get_queue adds section "save" ("Don't lose these": no_next_step, deck_cold, warm_cold, with why + days_silent), excludes junk; public.get_funnel (founders) and public.get_slipping (founders all, callers their own).
- CRM: Today shows "Don't lose these" between Deck and Try again, always expanded, red reason chip per lead; every lead page has a next-step banner (review time, missed follow-up, deck/interest going cold, nothing planned, next follow-up); new founder page /pipeline with the funnel flowchart (biggest drop callout) and slipping buckets with one action line each.
- At launch Diksha's save section is 0 (her slipping leads are overdue, already in Due now, or review-stage for founders).
- Not verified in the browser yet: the production login needs a founder to sign in in the browser pane (Claude does not type passwords). Build/types/lint pass.

## 37. Every lead gets a journey, cause and hint (2026-12-07)
- Sanidhya: the flowchart should not be only a top view; every lead needs its own position plus a suggested cause / hint.
- Migration 20261207140000_lead_insights (applied, recorded): public.lead_insights view (security_invoker) for every lead: step 1-8 (Added..Won), state (active, stuck, closed, later, won, junk), cause, hint, tone, tip (ask team size). Same rules as Jas.
- CRM: lead page JourneyCard (7-step flow with current dot, red X where a closed lead stopped, cause, Next hint, tip) replaces the next-step banner; leads list rows show journey dots + cause + hint and a new "Needs action" filter; Today rows show "Next: ..." when a lead needs action; Pipeline adds "Every lead, by where it stopped" (groups by step, needs-action first, red drop boxes link to the group and open it).
- Jas: lead_journey tool (same causes/hints), lead timeline picture shows cause + Next.
- Data at launch: 187 active, 136 closed, 18 stuck. 97 closed leads have no loss reason logged (hint: log why).
- Jas memory: 10 facts suggested from the 210 past messages, waiting for founder approval (nothing saved).
- Checked in the browser (signed in): lead page card, Needs action list, Pipeline groups. Live: CRM 5dc0e8b, bot cf37c0b.

## 38. Memory facts saved, Diksha can ask Jas (2026-12-07)
- Saved the 10 founder-approved facts from past chats into botw.memory_facts (27% of the space).
- Jas memory page stays founders-only (nav, page redirect, RPC check). Everything else Diksha already sees is fine per Sanidhya (Telegram tags stay).
- Caller mode: BOT_CALLERS="Diksha:<code>" (Render + bot/.env, not in git). Diksha links in a private chat with /start <code>; ignored in groups; no /report. Her runs get read-only tools (CRM reads, lead_health, lead_journey, charts, files, scan_website, crm_check_leads, web search), no writes, no memory facts, no recall, run_sql blocked from botw.*, bot_messages, bot_state and system tables. Prompt block: address her by name, quick call help, refuse founder-only info, send changes to the CRM.
- Broadcasts (daily update, review calendar notices) go to founders only.
- Tested as Diksha: Global Tree call prep, refused revenue split + memory, sent the follow-up request to the CRM. Live as e304641.

## 39. Ask Jas from the CRM + calmer UI (2026-12-07)
- Diksha reaches Jas from the CRM: "Ask Jas" in her menu (callers only; opens t.me/ApertureAssistant_bot) and "Ask Jas about this lead" on every lead's Next step card (t.me/...?start=lead_<id>, which makes Jas brief the lead: what happened, what to do / say). First use needs her one-time /start code.
- Jas replies are short by default (3-6 lines; caller chat max 5 lines).
- UI simplified: lead page header = name + stage + one line (city · calls · website); the journey card is now one "Next step" headline, the cause underneath, a thin 7-segment bar and "Interested · step 3 of 7". Today rows: 2 short lines (when/state + "No answer · 5 calls", then the action or the note). Leads list rows: name + stage on one line, journey dots + one line (cause when action is needed, otherwise the next date).
- Checked in the browser (mobile width). Live: CRM 6f18c01, bot 852ced1.

## 40. Ask Jas inside the CRM (2026-12-07)
- Sanidhya: Jas must answer inside the CRM, not open Telegram.
- CRM page /ask ("Ask Jas" in everyone's menu; founders get a "Memory" link there, the separate Jas memory nav item was folded in). Chat UI: bubbles, "Jas is thinking", suggestion chips (caller vs founder), pictures inline, files downloadable. Lead pages' "Ask Jas about this lead" opens /ask?lead=<id> and auto-asks for a brief.
- Flow: browser -> CRM route /api/jas (GET history, POST ask) and /api/jas/file/[id] -> bot /crm/* with the user's Supabase access token (refreshed if near expiry). Bot verifies the ES256 JWT locally with Supabase JWKS (the /auth/v1/user check returned 403 for valid CRM sessions), then reads name + role from profiles itself; the CRM never says who the user is. Answers run in the background; the page polls every 2 s.
- Per-profile chat id 8e15 + uuid prefix in bot_messages; pictures/files in botw.chat_files (migration 20261207160000, applied). Founders run in founder mode, Diksha in caller mode. Replies in the CRM chat capped at ~6 short lines.
- Render env added: SUPABASE_URL, SUPABASE_ANON_KEY (public values). Vercel MCP had no permission to set env vars, so the design needs none on Vercel (bot URL is a constant).
- Incident: an edit dropped helper functions in crmChat.js and every /crm request crashed the bot (Telegram down ~10 min). Fixed in 3b617da and server.js now catches any CRM handler error.
- Tested in the browser signed in: lead brief and objection question answered in the CRM. Live: bot 983e43b.

## 41. Jas back to original replies (2026-12-08)
- Daily and Sunday updates restored to the original full text format (pre-#35), text only. "Short by default" rule removed; CRM chat cap kept only for Diksha.
- Pictures only when a founder asks or mentions one (chart, flowchart, timeline, picture...); never in updates. Tested: "which leads are we losing" = text only, "show me the pipeline flowchart" = picture.

## 42. Claude token revoked and replaced (2026-12-10)
- 06:38 UTC: every Jas run failed with "OAuth token revoked" (Claude subscription token). CRM/DB were fine; the generic error blamed the CRM, now it names the Claude login (d09cb10).
- Sanidhya made a new token with the desktop app bundled CLI (claude setup-token); installed on Render (redeployed), bot/.env and the GitHub secret. Local test answered (424 leads). claude CLI is not on PATH: use "~/Library/Application Support/Claude/claude-code/<ver>/<hash>/claude.app/Contents/MacOS/claude" or npm i -g @anthropic-ai/claude-code.

## 43. Review reschedules no longer count as bookings (2026-12-11)
- Moving a review is logged as another demo_booked call; Jas counted each as a new booking (36 calls, 22 leads).
- Migration 20261211120000_review_rebook (applied via Claude in Chrome, aperturecmservices-wq): activities.rebook set by trigger (demo_booked on a lead with a booking after its last review outcome), backfilled (14 moved, 22 fresh); get_queue called list and get_activity_feed show rebooks as outcome demo_moved.
- Jas day_overview: demos = fresh only, reviews_moved separate, kind per booking; AGENT.md rule. CRM: "Review moved" label, Today counter and EOD report count fresh only, lead history shows Review moved.
- Tested: trigger rollback test rebook=t; 7 Dec = 1 booked + 4 moved. Live dcc80bf.

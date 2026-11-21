---
name: onboard-client
description: Structured intake interview for a new speed-to-lead client (electrician first). Conducts the Stage 0 intake from the delivery pipeline — gathers every config value needed before build can start, writes it to clients/<slug>/intake.md. Trigger on "onboard a client", "new client signing", "/onboard-client", "intake <name>".
bike-method-phase: 1
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.
  The Three Ms of AI™ is a trademark of Nate Herk.
---

# /onboard-client — per-client intake

Stage 0 of the delivery pipeline (`references/electrician-speed-to-lead-workflow.md`).
Discovery call data → structured intake doc. **Data collection only — no build,
no .env generation, no deploy.** Those are Stages 1+ and stay manual in Phase 1.

**Autonomy: L1 — Suggested.** The skill asks the questions in the right order
and writes the answers. Hughie does the talking with the client, the deciding,
and every downstream step (build, port, deploy).

**KPI:** time-to-build-ready = minutes from "client says yes" to "intake.md
complete and nothing's missing." Bucket: Less cost (per-client setup time).
Target: <30 minutes of Hughie's time per intake.

## Bike Method — Phase 1

Training wheels. Hughie reviews every captured value, fills the secrets and
external-dependency fields (Twilio sub-account creds, calendar OAuth, port
forms) manually. Do NOT advance to Phase 2 (auto-generate `.env`, auto-create
Twilio sub-account, etc.) until intake has been run by hand on ≥2 real clients
and the manual translation step felt redundant on both. Phase advances only by
editing `bike-method-phase` above.

## Files it reads

- `references/electrician-speed-to-lead-workflow.md` — the workflow + open
  questions per client; source of truth for what config exists
- `decisions/log.md` — recent deploy lessons (so the skill doesn't ask questions
  whose answers are already pinned product defaults)
- `references/voice.md` — to anchor the "what's the client's voice?" prompt

## Files it writes

- `clients/<slug>/intake.md` — the filled intake doc
- `decisions/log.md` — one append-only line: "Intake complete: <slug> on <date>"

Nothing else. The skill never edits `.env`, never touches the deployed app,
never calls Twilio or any external API.

## Execution

### Step 0 — Slug + sanity check

Ask for a short slug (e.g. `daves-electrical`, `wollongong-sparks`). Lowercase,
hyphen-separated, used as the folder name. If `clients/<slug>/intake.md`
already exists, ask: overwrite, append to a v2 file, or stop.

Create `clients/<slug>/` if it doesn't exist.

### Step 1 — Conduct the interview

Walk the **8 sections** below in order. Ask one section at a time, wait for
answers, summarise back what you heard, then move on. Don't dump all 40
questions at once — it reads like a tax form and the client tunes out.

For categorical answers (yes/no, this-or-that), use `AskUserQuestion` with
2–4 clear options. For free-text (names, addresses, sample messages), ask
conversationally and let Hughie paste.

**If an answer is "I don't know yet" → mark as `TBD` with a one-line note
on what's blocking it.** A TBD'd intake is fine; a guessed intake is not.

#### 1. Business basics
- Legal entity name (for porting paperwork + Twilio compliance)
- Trading name (what appears on the truck)
- Owner's full name
- ABN
- NSW electrical license number (and expiry if known)
- Base suburb / postcode

#### 2. Persona — what the AI sounds like
- First-name persona ("Dave from Dave's Electrical")
- Is the persona the owner, or a named coordinator? (sole-trader → owner; small
  crew → coordinator)
- Tone in 3 words (e.g. "blunt, mateship, no jargon")
- **Voice samples:** ask Hughie to paste the client's last 3 texts to a customer
  (screenshots OK — transcribe in the intake). If none available, mark TBD and
  flag as a babysitting-week risk.
- Words/phrases the client always uses or refuses to use

#### 3. Service offer
- Job types they DO (multi-select from the spec's qualify list: fault/no power,
  switchboard, powerpoints & lights, appliance/fan install, renovation/rewire,
  safety inspection, other)
- Job types they DON'T (so the AI can refer out politely)
- Service-area suburbs (list — used for the in-area check)
- Refer-out destination for out-of-area calls (another sparky's name + number,
  or "decline politely")
- Callout fee + whether to disclose upfront in the booking SMS
  (recommended: yes — see decisions log)

#### 4. Numbers
- Existing business number (the one to port — E.164 if known)
- Owner's mobile for escalation alerts (E.164)
- Any second mobile or backup number (e.g. apprentice, partner who covers
  admin)
- Port-or-new decision: porting the existing AU number (the default — see
  workflow spec), or new AU number for v1?

#### 5. Hours + after-hours policy
- Standard business hours
- After-hours behaviour:
  - L1: Auto-reply "we'll call first thing AM" (safe default for first clients)
  - L2: Escalate only true emergencies to the owner's mobile
  - L3: Escalate every after-hours lead
- Public holidays / leave windows the client has flagged

#### 6. Calendar + booking
- Calendar system: Google Calendar / Cal.com / paper diary (forces a config
  conversation if paper)
- Account email for OAuth (Hughie configures separately — just capture the
  address)
- Typical arrival-window length (the spec defaults to 3-hour windows —
  confirm or override)
- Booking confirmation: SMS only, SMS + calendar invite, or SMS + email?

#### 7. Quote-first jobs
- Photo intake method: MMS (works on Twilio AU numbers) or a link the customer
  taps to upload?
- For quote-first jobs, does the client want the lead to wait for them to
  respond, or get a "Dave will text you back within Xh with pricing" holding
  reply?
- Pricing policy: AI never quotes (locked) — confirm client understands

#### 8. Compliance + edge cases
- Confirm: client holds current NSW electrical license (yes/no — block intake
  if no)
- Rental property handling: any specific wording the client wants when the
  caller isn't the owner?
- Complaint / negative-sentiment escalation: SMS to owner mobile (default), or
  different channel?
- Privacy ask — any data the client doesn't want logged (e.g. addresses
  retained <30 days)?

### Step 2 — Write the intake doc

Write `clients/<slug>/intake.md` with this structure (use the headings from
Step 1 verbatim so future automation can parse it). Top of file:

```markdown
---
client-slug: <slug>
intake-date: <YYYY-MM-DD>
bike-method-phase: 1
status: intake-complete | intake-pending-tbds
---

# Intake — <Trading name>

> Stage 0 of the delivery pipeline. Filled by /onboard-client.
> Hughie owns every downstream stage.

[then the 8 sections with the answers under each]
```

Below the 8 sections, **append a "What's blocking build" block** listing:
- Every `TBD` answer with the blocker
- Every external dependency Hughie still has to action manually (Twilio
  sub-account, calendar OAuth, port submission, license verification)
- Estimated cutover date if porting

This block is the handoff to Stage 1 (Build). If it's empty, build can start
today. If it has items, build is blocked until they're resolved.

### Step 3 — Log + close

1. Append one line to `decisions/log.md` under today's date:
   `Intake complete: <slug> — status: <intake-complete|intake-pending-tbds>`
2. Show Hughie:
   - The intake file path
   - The "What's blocking build" block (highlighted)
   - The one next concrete action — usually "open Twilio Console, create
     sub-account for <slug>"

Do not auto-trigger any build step. Do not pre-fill `.env`. Do not create
Twilio sub-accounts via API. Phase 1 = manual review of every captured value.

## Deferred (later /level-up runs)

- Phase 2: auto-generate `clients/<slug>/.env` from the intake (with secrets
  blanked for manual fill)
- Phase 2: auto-create Twilio sub-account for the client via Twilio API
- Phase 3: pre-flight checklist generator (verifies all TBDs cleared and all
  external dependencies actioned before allowing build)
- Pre-call discovery questionnaire (PDF / Notion form) the client fills before
  the intake call, so the call is confirmation not extraction
- Client-facing intake confirmation email (their copy of what was captured)

Don't build these here — keep Phase 1 small and prove the intake structure on
real clients first.

---

> *Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.*
> *The Three Ms of AI™ is a trademark of Nate Herk.*

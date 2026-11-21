---
name: outreach
description: Draft voice-matched follow-up and outreach messages for warm leads tracked in outreach/leads.md. Use when following up with prospects met at events, referrals, or DMs — or on "draft a follow-up", "who needs a touch", "/outreach".
bike-method-phase: 1
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.
  The Three Ms of AI™ is a trademark of Nate Herk.
---

# /outreach — warm-lead follow-up engine

Drafts the next outreach message for warm leads so they don't go cold. Hughie
meets people in person — Chamber events, workshops, referrals — this makes sure
every one of them gets a fast, voice-matched follow-up.

**Autonomy: L2 — Drafted.** The skill drafts. Hughie reviews, edits, and sends
by hand. The skill never sends anything itself.

**KPI:** reply rate = replies ÷ messages sent. Bucket: More customers. Report it
on every run.

## Bike Method — Phase 1

This skill is in Phase 1: training wheels. Every step is manual — Hughie triggers
it, sends the message, confirms the status update. Do NOT advance to auto-send
(Phase 2+) until the drafts have been run manually enough times to trust them.
The phase advances only by editing `bike-method-phase` in the frontmatter above.

## Files it reads

- `outreach/leads.md` — the lead table; source of truth for who needs a touch
- `references/voice.md` — Hughie's register, so drafts sound like him
- `outreach/style.md` — message format + persona. If still marked unfilled, fall
  back to `voice.md` plus a plain, direct default.

## Execution

### Step 1 — Show the board

Read `outreach/leads.md`. Compute and print:
- **Reply rate so far** — rows with `Replied? = Y` ÷ rows with `Touches ≥ 1`
- **Due now** — leads that are `new`, or `contacted` with last touch ≥ 4 days ago
- Skip `replied`, `call booked`, `closed`, `dead`

If nothing is due, say so and stop.

### Step 2 — Draft per lead

For each due lead, pick the message type:
- `new`, 0 touches → **first touch** — reference where you met, one specific
  reason you're worth a reply, soft ask (a quick call).
- `contacted`, 1–2 touches → **follow-up** — short, a new angle or value, no guilt.
- `contacted`, 3+ touches → **break-up** — last message, easy to say no, leaves
  the door open.

Draft each in Hughie's voice (`voice.md` + `style.md`). Keep it short, one clear
ask. Use the lead's Source and Notes to make it specific — generic gets deleted.

Present all drafts together so Hughie can review in one pass.

### Step 3 — Log what was sent

After Hughie confirms which drafts he sent, update `outreach/leads.md` for each:
- `Status` → `contacted`
- `Touches` → +1
- `Last touch` → today
- Append a one-line note if the angle is worth remembering.

When a reply lands, Hughie sets `Replied?` → `Y` and `Status` → `replied` (or
`call booked`). That is what feeds the reply-rate KPI.

After any edit to `leads.md`, regenerate the visual pipeline:
`python outreach/build-crm.py` → refreshes `outreach/crm.html` (open in a browser).

## Deferred (later /level-up runs)

Gmail reply auto-detection · follow-up reminders and scheduling · the Instagram
leg · lead table → Notion. Don't build these here — keep Phase 1 small.

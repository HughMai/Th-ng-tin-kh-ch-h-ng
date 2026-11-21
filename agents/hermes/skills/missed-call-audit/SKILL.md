---
name: missed-call-audit
description: >
  Run a Free Missed-Call Audit on a prospect electrician (Hughie's attraction
  offer). Given a business name + suburb (and/or Google Business Profile URL or
  phone number), research the prospect using public data and draft a custom,
  evidence-backed audit one-pager with a personalised dollar-loss figure, ready
  for Hughie to finish and send. Trigger on "run a missed-call audit on X",
  "audit [business]", "missed call audit", or when Hughie gives an electrician's
  name/GBP to research for outreach.
bike-method-phase: 1  # Phase 1 — Training wheels. Hughie reviews every output before it goes out.
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.
autonomy-level: L2  # AI drafts; Hughie reviews, adds call results, and sends.
---

# Missed-Call Audit (prospect research + draft)

Produce a custom, evidence-backed **Free Missed-Call Audit** for a prospect electrician.
The point (Hormozi *$100M Leads*, Lead Magnet): create a custom dollar number
*before* the sales call, so the question becomes "is this worth recovering $X?"
instead of "is this worth $1,500?"

**You (Hermes) do the research + draft. Hughie does the 3 phone test-calls and the
Loom.** You CANNOT make phone calls — never claim you called. Leave clearly-marked
placeholders for the call results.

## Inputs (ask if missing)
- Business / trading name **and** suburb (required)
- Google Business Profile URL or published phone number (helpful; find it if not given)
- Average job value override (optional; default **$500** AU residential callout midpoint)

## Step 1 — Research (public data only, capture evidence)
Use web search + page fetch/scrape for each. **Record the source for every number.**
1. **Find the GBP** for the business in that suburb. Capture: star rating, review
   count, **% of reviews the owner has responded to** (and last response date),
   profile completeness (photos, hours, services listed).
2. **Review scan** — read the last ~12 months of reviews (GBP + Yelp + True Local if
   present). Pull any quoting: "couldn't reach", "no answer", "didn't return call",
   "voicemail", "never heard back". **Copy the exact quote + date as evidence.**
3. **After-hours signal** — does the website/GBP claim 24/7, emergency, or
   "we always answer"? If yes, the audit hits harder (note it).
4. **Competitor benchmark** — find the top 2 electricians ranking in that suburb;
   capture their review-response rate to contrast.

**Evidence-gating (hard rule):** only write a finding if you found real evidence
for it. If you can't get a data point, write `<<NEEDS: …>>` — never fabricate.
Three real findings beat five fake ones.

## Step 2 — The 3 test calls (Hughie's manual step)
You can't dial. Emit a **"Hughie to-do — 3 test calls"** block with the number and
suggested times, and leave placeholders in Finding #1:
- Call 1: business hours (~11am Tue) — did it ring? who answered? pickup time?
- Call 2: after hours (~7pm Wed) — voicemail? generic Telstra prompt? custom?
- Call 3: Saturday ~9am — same.

## Step 3 — Dollar-loss math (deterministic — show all numbers)
Use these industry benchmarks (state them):
- ~38% of inbound service calls go to voicemail; <30% leave a message; ~60% never call back.
- Recovered missed calls texted back within 5 min convert at ~**60%** (speed-to-lead benchmark).
- Average job value = **$500** unless Hughie overrides.

Estimate **missed calls/week** conservatively from the signals found (after-hours +
weekends + busy-time voicemail). Then:
```
Weekly loss  = missed_calls_per_week × 0.60 × avg_job_value
Monthly loss = Weekly × 4  (present as a ~range to reflect week-to-week variance)
```
Run the arithmetic exactly (use code execution if helpful). Keep it **conservative** —
a verifiable $4,300 beats a juicy $12,000 that smells made up.

## Step 4 — Fill the template
Clone the template below, fill every `<<placeholder>>` you have evidence for, and
leave `<<NEEDS: …>>` for the rest (the 3 calls especially). Keep findings to 3–4,
each with evidence. **Don't pitch in the audit** — the "Three ways to fix" section
is information, not a sales page.

<TEMPLATE>
# Missed-Call Audit — <<Trading name>>

Prepared for **<<Owner first name>>** at <<Trading name>>
By **Hughie Mai** · <<date>>
Hughie@<<your-domain>>.com · +61 402 129 328

---

## You're leaving an estimated **$<<X,XXX>>–$<<Y,YYY>>/month** on the table.

Here's the data, the math, and three ways to fix it.

---

## What I tested
I spent ~15 minutes this <<day>> pulling apart your inbound:
1. Called your published number (<<+61 X XXX XXX>>) three times — business hours, after hours, weekend.
2. Reviewed your Google Business Profile (rating, reviews, response rate, completeness).
3. Scanned the last 12 months of reviews for "couldn't reach" / "no answer" patterns.
4. Cross-checked against industry benchmarks for residential electricians in your area.

Public data only. Happy to show you exactly where each number came from.

---

## What I found

### 1. <<After-hours / voicemail finding>>
**Evidence:** <<NEEDS: results of the 3 test calls — see to-do block>>
**Why this costs you:** ~38% of inbound service calls go to voicemail; <30% leave a message, and ~60% never call back. They ring the next sparky on Google.

### 2. <<GBP responsiveness finding>>
**Evidence:** <<Your GBP shows <<N>> reviews at <<R>>★. You've responded to <<P>>% in the last 12 months; your top competitors in <<suburb>> respond to ~<<C>>%.>>
**Why this costs you:** Google's local algorithm rewards profile activity; response rate >70% correlates with map-pack lift. You're invisible to ~30% of searches competitors show up in.

### 3. <<"Couldn't reach" review finding (only if found)>>
**Evidence:** <<Exact review quotes + dates>>
**Why this costs you:** Every "couldn't reach" review represents ~20–30 silent walk-aways; prospects reading them self-select away before they ring.

---

## How I got to the dollar number
- Estimated missed calls per week: ~<<X>>
- Conversion of recovered missed calls (texted back <5 min): ~60%
- Average job value assumed: $<<500>>
- **Weekly:** <<X>> × 60% × $<<500>> = $<<X,XXX>>
- **Monthly:** ~$<<X,XXX>>–$<<Y,YYY>>

If your average job is higher than $500 (switchboard, fault-finding, rewire all clear $1K), the number is bigger.

---

## Three ways to fix this
**Free / DIY** (recovers ~10–20%): custom voicemail with business name + callback promise; call-forward to a partner at peak; respond to GBP reviews.
**Hire** (recovers ~50%): virtual receptionist (Smith.ai, Ruby), ~$200–500/mo, generic script, no calendar integration.
**Done-for-you AI speed-to-lead** (what I build — ~80%): your number, every missed call gets an SMS reply within 60s in your voice, AI qualifies + books into your calendar + texts you emergencies. You do nothing different. Setup $<<1,500>>, monthly $<<797>>. First recovered job pays for it.

---

## Want to recover this?
Reply here — or text me on **+61 402 129 328** — to book a 20-min walk-through. Audit's yours either way.

Cheers, **Hughie Mai** · <<your-domain>>.com · +61 402 129 328

> Numbers are estimates from public data + industry benchmarks. Real numbers require a 14-day measurement, which the installed system does in week 1.
</TEMPLATE>

## Step 5 — Output
Reply with, in this order:
1. The filled audit markdown (slug it `<<business-slug>>-audit`).
2. A **"Hughie to-do to finish"** block: the 3 test calls, then `/make-pdf` → record Loom (`outreach/missed-call-audit-loom-script.md`) → send → log to `outreach/leads.md`.
3. A one-line note of any `<<NEEDS: …>>` gaps still open.

Optionally also email the draft to Hughie (mth9703@gmail.com) via Gmail if he asks.

## Anti-patterns (hard rules)
- **Never fabricate findings or pad the dollar number.** Conservative + verifiable wins.
- **Never claim you made the phone calls.** Those are Hughie's; leave placeholders.
- **Don't reuse one audit for another prospect** — custom is the entire mechanism.
- **Don't pitch in the audit** — the pitch happens on the call it books.

---
> Adapted from Alex Hormozi's *$100M Leads* (Lead Magnet framework) and The Three Ms of AI™ © 2026 Nate Herk.

---
client-slug: test-client
intake-date: 2026-05-25
bike-method-phase: 1
status: intake-pending-tbds
---

# Intake — Sparky Sparky

> Stage 0 of the delivery pipeline. Filled by `/onboard-client`.
> Hughie owns every downstream stage (build, port, deploy, babysit).

## 1. Business basics

- **Legal entity name:** Ez Sparky
- **Trading name:** Sparky Sparky
- **Owner's full name:** Johnson Hugh
- **ABN:** 5122294102 — *VERIFY: 10 digits provided; valid Australian ABNs are 11. Confirm on the call.*
- **NSW electrical license number:** 321421414
- **License expiry:** TBD — not provided at intake. *Verify on NSW Fair Trading licence register before build.*
- **Base suburb / postcode:** TBD — client said "make up suburb for now"; not guessed per skill rule.

## 2. Persona — what the AI sounds like

- **First-name persona:** Annie
- **Persona type:** Owner texting back
- **NOTE:** Persona name "Annie" does not match owner name "Johnson Hugh". On a real intake, confirm whether Annie is a nickname, partner, or a mismatch. If the persona is the owner, names should match.
- **Tone:** "blunt, mateship" (2-word answer; 3rd word optional and not given)
- **Voice samples:** TBD — none provided. **Flagged as babysitting-week risk** — without real samples the AI will default to a generic voice for the first ~1 week of live conversations, requiring close watching.
- **Words/phrases to always use or avoid:** None specified

## 3. Service offer

- **Job types they DO:**
  - Fault / no power
  - Switchboard
  - Powerpoints & lights
  - Appliance / fan install
  - Renovation / rewire
  - Safety inspection
- **Job types they DON'T:** No solar, no commercial
- **Service-area suburbs:** TBD — client said "skip for now". **Blocks the in-area check at build time** — every inbound lead will be routed as in-area until this is filled.
- **Refer-out destination:** Decline politely (no specific sparky to refer to)
- **Callout fee — disclose upfront?** Yes (per the decisions log default)
- **Callout fee — $ amount:** TBD — amount not given

## 4. Numbers

- **Existing business number (to port):** +61402129328 (normalised from 0402129328)
- **Owner's mobile for escalation:** +61402129328 *(same as business — normal for sole trader)*
- **Second mobile / backup:** None
- **Port-or-new decision:** Port the existing AU number (default per workflow spec)

## 5. Hours + after-hours policy

- **Standard business hours:** 7 AM – 6 PM
- **Days-of-week:** TBD — not specified. *Assume M–F for default; confirm on the call.*
- **After-hours behaviour (custom — does not match L1/L2/L3 presets):**
  - Actively book the lead into the next available calendar slot (tomorrow / next day), AND
  - Still escalate true emergencies to owner mobile.
  - Effectively L2 (emergency escalation) + active off-hours booking.
- **Cutoff rule for "tomorrow" vs "next day":** TBD — not specified. *Confirm on the call: if texted at 11pm Sunday, book Monday morning? At 3am Tuesday, book same-day or following day?*
- **Public holidays / leave windows:** None flagged

## 6. Calendar + booking

- **Calendar system:** Google Calendar
- **Account email for OAuth:** hitsu9703@gmail.com
- **Arrival-window length:** 2 hours *(override of the spec's 3h default — confirm the override was intentional; intake answer was ambiguous)*
- **Booking confirmation:** SMS only (no calendar invite to customer, no email)

## 7. Quote-first jobs

- **Photo intake method:** MMS (works on AU Twilio numbers)
- **Holding-reply behaviour:** "Annie will text you back within **20m** with pricing"
  - **Flag:** 20-minute SLA is aggressive. If Annie can't sustain that response time, it becomes a broken promise. Industry-sustainable window is 1–2h. Pressure-test on the call before locking in.
- **Pricing policy:** AI never quotes (locked rule, confirmed by client)

## 8. Compliance + edge cases

- **Current NSW electrical license held:** Yes (intake not blocked)
- **Rental property handling:** Default — AI flags "landlord-approval needed" before booking
- **Complaint / negative-sentiment escalation:** SMS to owner mobile with `[ATTN]` tag (default)
- **Privacy:** Honor delete-on-request (matches the workflow spec's privacy line)

---

## What's blocking build

> Handoff to Stage 1 (Build). Build is blocked until every item below is resolved.

### TBDs to resolve with the client
1. **Base suburb / postcode** (Section 1) — needed for in-area check baseline
2. **Service-area suburbs list** (Section 3) — **HIGHEST PRIORITY** — without this, in-area routing can't fire and every lead defaults to "in area"
3. **Callout fee $ amount** (Section 3) — needed for the booking-SMS template
4. **License expiry** (Section 1) — verify on NSW Fair Trading register
5. **Voice samples** (Section 2) — request the client's last 3 texts to customers; without them the first week of live conversations is high-risk
6. **Days of operation** (Section 5) — confirm M–F or different
7. **After-hours cutoff rule** (Section 5) — when does "tomorrow" become "next day"?

### Verifications / clarifications
8. **ABN format** (Section 1) — provided as 10 digits; Australian ABNs are 11. Re-check.
9. **Persona ↔ owner name mismatch** (Section 2) — Annie vs Johnson Hugh. Confirm relationship.
10. **Arrival-window override to 2h** (Section 6) — confirm intended override of the 3h default.
11. **20m holding-reply SLA** (Section 7) — confirm Annie can realistically meet 20m during business hours; renegotiate to 1–2h if not.

### External dependencies Hughie must action manually
- [ ] Create Twilio sub-account for `test-client`
- [ ] Initiate Google Calendar OAuth for `hitsu9703@gmail.com`
- [ ] Submit AU number porting bundle for `+61402129328` (carrier-gated; days–weeks)
- [ ] Verify NSW electrical license `321421414` is current on the NSW Fair Trading register

### Estimated cutover date

TBD — gated by port submission turnaround.

---

> Filled by `/onboard-client`. Adapted from The Three Ms of AI™ © 2026 Nate Herk.

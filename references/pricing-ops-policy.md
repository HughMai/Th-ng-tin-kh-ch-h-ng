---
status: draft
locked-decisions: [pricing-model-flat, managed-service-model-a, tier-1-price-300]
proposed-decisions: [fair-use-cap, setup-fee, cancellation-window]
owner: Hughie
last-updated: 2026-06-17
---

# Pricing + Ops Policy — Speed-to-Lead

> Internal reference. The basis for proposals, intake calls, and "how do I handle X?"
> moments. Not the client-facing contract — that's a separate artifact (deferred).

## 1. Pricing model — LOCKED

**Flat monthly fee, billed in advance, one invoice per client.**

Rationale: predictable for the client (they hate surprise bills more than they like
saving a few dollars on a slow month) and predictable for you (you can model cash
flow without forecasting lead volume). Pay-per-lead pricing would penalise the
client for their own marketing investment — wrong incentive.

Ruled out:
- *Per-lead fees* → punishes growth, exposes you to fraud disputes ("that lead was junk")
- *% of revenue / success fee* → unverifiable on a tradie's books, recurring trust headache
- *Tiered by feature* → too many options on a sales call kills sales

## 2. Service model — LOCKED (Model A: Managed)

Hughie's accounts hold everything: VPS, Twilio master + per-client sub-account,
Anthropic API key. Client sees one invoice, logs into nothing.

The client gets:
- 24/7 missed-call → SMS coverage on **their existing ported number**
- AI qualification + triage (job type / urgency / suburb / property type)
- Calendar booking on their Google Calendar
- Emergency + hot-lead escalation SMS to their mobile, with a structured summary
- Monthly outcome report (PDF or email)
- Direct support channel (text/call Hughie)

The client does NOT get:
- Live inbound voice AI (Phase 2 of the product — explicitly named as out-of-scope)
- Automated quoting (AI never quotes; non-negotiable, electrical liability)
- Outbound marketing / cold-SMS campaigns (Spam Act risk + not the product)
- Logins to any SaaS (managed-service framing; the moment they log into Twilio
  you've stopped delivering the product they bought)

## 3. Pricing tiers — PROPOSED

Single tier for v1. Two-tier optimisation is premature until you've signed
3+ clients and seen real lead-volume distribution.

| Tier | Price | Fair-use cap | Above cap |
|---|---|---|---|
| **Standard** | **$300/mo AUD** (DECIDED 2026-06-17) | 100 inbound leads/month | Conversation, not auto-billing |

**Setup fee — PROPOSED $0 for clients #1–3.** The first three are case-study clients
— lower friction wins more than a $497 one-time hits the P&L. From client #4 (once
the build is more templated and time-to-live drops below ~3 hours of your work),
introduce a one-time setup fee of $497–997.

**Why $300/mo:**
- Direct monthly cost per client ~$55–60 (Twilio SMS dominates — see workflow spec)
- Gross margin ~$240/mo per client at this price (custom build; see GHL note below)
- ROI to client is obvious: 1 saved job (>$500 typical) covers the month several times over
- Cleanly below the $497 anchor, lowers friction for case-study clients #1–3
- Round number, easy to say on a sales call

> **⚠️ GHL note:** if delivery moves to a white-labeled GoHighLevel (SaaS/agency mode),
> the platform base cost to Hughie (~US$497/mo to HighLevel, ≈A$750) means $300/mo is
> **underwater until ~3 clients** amortise the base fee. At the custom FastAPI/Twilio
> build, $300 holds ~$240 margin from client #1. Pick the delivery model before
> treating $300 as locked-profitable. See `references/ghl-research.md`.

**When to revisit:**
- 3 signed clients → look at actual SMS spend, adjust if margin drifts below $200/mo
- Any client breaches 100-lead fair-use cap twice in a row → introduce a Growth tier

## 4. Fair-use policy — PROPOSED

100 inbound leads/month included. "Inbound lead" = an inbound message (missed call,
SMS, or form submission) that triggers the workflow at least once.

Above cap: **conversation, not surcharge.** Text the client:

> "Mate, you're tracking ~140 leads this month — that's a good problem. Want to
> stay on Standard and absorb it for this one, or move to a higher tier from next
> month?"

Hughie absorbs the first over-cap month per client per year as goodwill. Repeat
overage = tier upgrade conversation, not a fight.

## 5. Service-level commitments — PROPOSED

Honest, not corporate. Don't promise 99.99% if the box is one Hostinger VPS.

| Commitment | Target | What you do if you miss it |
|---|---|---|
| Missed call → SMS reply | <60s, ≥95% of the time | Investigate within 24h, root-cause to client if asked |
| Emergency escalation → owner SMS | <2 min, 100% of the time | Same-day post-mortem to client |
| Platform uptime | ~99% (~7h downtime/month worst case) | Honest about it on the sales call. Failover TwiML Bin keeps calls reaching the mobile during outages. |
| Critical bug response | Within 24h of report | Telegram alert + status update |
| Non-critical bug | Within 1 week | |
| Monthly outcome report | First Monday of the month | If late, send by EOD Tuesday with apology |

## 6. Onboarding timeline — committed to client

Stated up front, no surprises:

- **Day 0:** Intake call (`/onboard-client`), sign service agreement, sign port form
- **Day 1–2:** Build + QA on free US dev number (you, head-down)
- **Day 3–14:** Wait on AU port (carrier-gated — this is the long pole, name it honestly)
- **Cutover day:** Scheduled deliberately. Never a Monday morning. Tuesday afternoon ideal.
- **Cutover → Day +14:** Babysit week. Watch every conversation. Tune as needed.
- **Day +15 onward:** Steady state. First monthly report in <30 days.

Worst-case timeline named on the sales call: "**Live within 2 weeks, sometimes 3
if the carrier drags its feet on porting.**"

## 7. Cancellation + data export — PROPOSED

- **30-day notice**, in writing (email or SMS). No fixed contract term beyond that.
- **Number port-out:** free, you cooperate fully. Same carrier-gated timeline.
- **Conversation history:** exported as CSV (default) or JSONL (on request). Delivered
  within 7 days of cancellation request.
- **Data deletion:** within 30 days of port-out completion, all client data wiped from
  the VPS + Anthropic logs. Confirmation email to client.
- **Pro-rata refund:** none. Final month billed in full; client uses the remainder.

Reasoning: friction-free exit builds trust and word-of-mouth. The clients who feel
trapped on the way out trash you on the way out.

## 8. Outage + risk policy

| Failure mode | What happens | Client impact |
|---|---|---|
| VPS down | Twilio's voice-fallback URL (TwiML Bin) routes inbound calls directly to client mobile. SMS replies pause. | Calls still ring through. No missed-call text-back during outage. |
| Twilio outage | No alternative; client loses inbound for the duration. | Communicated to client within 30 min of detection. Reports as outage-attributable in monthly report. |
| Anthropic API down | Engine fail-open: customer gets reassurance SMS, escalation alert to client mobile. | Lead doesn't disappear; client handles manually for the window. |
| Single-VPS = single point of failure | Migrate to managed cloud (Fly.io / Railway) at client 6. | Plan, not promise. |

**Outage detection:** UptimeRobot free tier hitting `/health` every 5 min, alert via
Telegram to Hughie. (Not built yet — add when client #1 signs.)

**Communication rule:** if an outage affects the client's inbound for >30 min, Hughie
texts the client *before* they ask. Proactive comms during pain converts an outage
from a churn risk into a trust deposit.

## 9. What this doc doesn't cover (yet)

These belong in the **client service agreement** — get a lawyer or template before
client #1 signs. Don't draft them yourself.

- IP ownership of conversation data
- Liability cap for engine errors / missed escalations
- Indemnity for the client's electrical licensing position
- GST treatment + tax invoicing
- Dispute resolution / governing law

Also deferred (future `/level-up` candidates):
- **Pricing for client #4+** — revisit the $497 once 3 clients are live and the SMS
  spend distribution is real, not modelled
- **Multi-tenant refactor** — currently each client = one container on the VPS;
  fine through ~10 clients, problematic beyond
- **Standalone client-facing proposal template** — drives shorter sales cycles

## 10. Operating constraints / boundaries

Things to remind yourself when scope-creep pressure hits:

- **AI never quotes.** Licensed-trade liability is the line. If a client asks for
  it, say no, explain why, hold the line.
- **No outbound marketing.** Spam Act exposure is real. The product replies to
  inbound only. STOP is honored instantly.
- **No multi-vertical creep.** Stay on electricians through client #5. Plumbers
  and other emergency trades are Phase 2 of the *business*, not the product.
- **Managed-service means managed.** The day a client logs into Twilio Console,
  you've broken the model — figure out what they actually needed instead.

---

> Adapted from The Three Ms of AI™ © 2026 Nate Herk.

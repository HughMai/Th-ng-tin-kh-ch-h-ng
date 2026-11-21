# Legal Pack — Hughie's AI Service Business

> ⚠️ **These are starting templates, not legal advice.** Hughie is not a lawyer and neither is the AIOS that drafted these. Two items below (the Service Agreement's liability/indemnity/IP clauses, and your Privacy Act position) **must** be reviewed by an Australian solicitor before they touch a client. Budget one fixed-fee small-business legal review (~$300–800) — it is the cheapest insurance you'll buy this year.

Jurisdiction assumed: **New South Wales, Australia.** Entity assumed: **sole trader** trading under your personal name (per `decisions/log.md` 2026-05-24).

---

## The map — what running this business actually requires

Three buckets: **registrations** (you apply, nothing to draft), **documents** (drafted here), and **insurance** (you buy).

### 1. Registrations — do these, not draftable

| Item | Status | Action | Cost |
|---|---|---|---|
| **ABN** (Australian Business Number) | Decided, do now | [abr.gov.au](https://abr.gov.au) — free, instant, sole trader | $0 |
| **Business name** | Deferred | Only if you trade as anything other than "Hugh Mai". Register at [asic.gov.au](https://asic.gov.au) when branding lands | $44/yr (1yr) or $102 (3yr) |
| **GST registration** | Deferred until $75k turnover | Mandatory at $75k/yr; optional below and not worth the BAS overhead | $0 |
| **TFN** | You already have one | Sole trader uses your personal TFN | $0 |
| **.au domain** (if not done) | — | auDA requires an ABN to hold a `.com.au` | ~$20/yr |

### 2. Documents — drafted in this folder

| File | Purpose | Self-serve or lawyer? | When you need it |
|---|---|---|---|
| `service-agreement.md` | The master client contract: scope, fees, term, SLA, IP, **liability cap, indemnity**, GST, dispute, governing law | **Lawyer review required** — draft skeleton only | Before client #1 signs |
| `privacy-policy.md` | How you collect/use/store personal info (you handle the client's customers' phone numbers + transcripts) | **Lawyer should confirm your Privacy Act position** — draft is APP-structured | Before any live lead data flows; publish on site |
| `number-porting-authority.md` | Letter of Authority — client authorises porting their business number to your Twilio | Self-serve template; Twilio also has its own LOA form | Day 0 of every onboarding |
| `website-terms.md` | Terms of Use + lead-capture privacy notice for the live demo simulator | Self-serve template | Now — the simulator is live and collecting leads |
| `invoice-template.md` | ATO-compliant invoice (non-GST "Invoice", not "Tax Invoice") | Self-serve | Before you bill anyone |

### 3. Insurance — buy before client #1

| Cover | Why | Where |
|---|---|---|
| **Professional Indemnity (PI)** | Covers claims your service caused financial loss (a missed escalation → lost job) | [BizCover](https://bizcover.com.au) — get a quote |
| **Public Liability (PL)** | Standard for any service business; some clients require it contractually | Same quote, usually bundled |

Your pricing-ops policy already names BizCover and PI+PL — this just makes it a line item, not a someday.

---

## Priority order (what unblocks what)

1. **ABN** — free, instant, blocks the invoice template and the porting form (Twilio AU numbers need an ABN).
2. **Website terms + privacy policy published** — the simulator is *live and capturing leads now*; this is your only currently-exposed gap.
3. **PI + PL quote** — before any signed client.
4. **Service agreement → lawyer** — the moment a prospect says yes, you need the reviewed version in hand. Don't wait until the call.
5. **Porting authority** — Day 0 of onboarding, per the pricing-ops timeline.

---

## What these drafts deliberately reflect (your locked decisions)

- **Inbound-only, AI never quotes** → keeps you clear of Spam Act 2003 cold-SMS exposure and electrical-licensing liability. The agreement states this as a hard boundary.
- **Named-human persona, honest when asked** → the agreement + privacy policy disclose AI involvement, which is your Australian Consumer Law (misleading-conduct) mitigation.
- **Managed-service, you hold the accounts** → the agreement makes the *number* the client's asset with a free port-out, but the engine, prompts, and pooled/labelled data yours (your moat).
- **30-day notice, free port-out, data export in 7 / deletion in 30** → lifted straight from `references/pricing-ops-policy.md` §7.

---

*Not covered here (genuinely lawyer/accountant territory): your personal tax structure, whether the Privacy Act small-business exemption applies to you, and any contract a specific client's own lawyer marks up. Route those to a professional.*

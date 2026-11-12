# Decisions Log

Append-only record of meaningful decisions and why they were made. `/level-up` Phase 2 (Method interview) writes scoped automation specs here. You can also append manually whenever you decide something worth remembering.

**Format per entry:**

```
## YYYY-MM-DD — Short title

**Decision:** what was decided.

**Why:** the reasoning, constraints, and what would change your mind.

**Alternatives considered:** what else was on the table.

**Owner:** who's accountable.
```

Keep it terse. Future-you will thank present-you for capturing the *why*, not just the *what*.

---

## 2026-05-16 — Hermes Agent on Hostinger VPS via OpenRouter

**Decision:** Run Hermes Agent (Nous Research) in a Hostinger Docker container, using OpenRouter as the LLM provider, with Telegram (`@BaoBei09bot`) as the messaging interface.

**Why:** Hermes ships with the learning loop (memory, skills, GEPA) needed for a personal AIOS. Hostinger gives 24/7 uptime without managing infra. OpenRouter chosen over direct Anthropic API because Hermes's Anthropic provider sends OpenAI-format requests to Anthropic's URL (platform bug as of May 2026) — OpenRouter natively accepts that format and proxies to Claude.

**Alternatives considered:**
- Direct Anthropic API → broken in Hermes (400 errors)
- Custom Python bot using Anthropic SDK directly → simpler but loses the Hermes learning loop, skills hub, and built-in tooling
- Claude OAuth token (uses subscription) → not tested, may have same provider bug

**Lessons (file at `references/hermes-setup.md`):**
1. Always run `chown hermes:hermes` on `/opt/data/*.yaml|.env|.json` after editing as root — gateway runs as `hermes` user and silently falls back to defaults if it can't read configs
2. Configure providers via `./hermes setup` wizard, not piecemeal `config set` — wizard populates required `base_url` and `api_mode` fields
3. First debug step when bot doesn't respond: `tail /opt/data/logs/gateway.log` for `Permission denied`

**Owner:** Hughie

---

## 2026-05-21 — Build speed-to-lead product before ads or clients (dental, email, named persona)

**Decision:** Build the dental follow-up sequence as the v1 product before running any ads or pitching any clients. Locked specs: dental vertical, email-first channel, named human persona ("Sarah" / front-desk coordinator).

**Why:** A working sequence IS the demo and the unfair advantage. Selling lead gen without a real conversion differentiator puts us in a commoditized market against established agencies. The speed-to-lead edge — instant response, branching that sounds human, clean escalation — is the moat. 2–4 weeks building beats 2–4 weeks pitching a deck nothing backs.

Channel pick (email): cheapest infra to stand up (no Twilio + TCPA), full deliverability control, no carrier compliance. SMS is Phase 2 once the core funnel proves out.

Vertical pick (dental): less marketing-savvy owners than med spa = AI feels more magical to them = easier first sale. Longer LTV than real estate. The $99 special is an established hook in the space. Real estate skipped — too crowded with lead-gen vendors.

Persona pick (named human): converts meaningfully better than disclosed-AI. Mitigation: bot answers honestly when directly asked + always offers human handoff = ethically defensible. Never claims to be human, just leads with a human name.

**Alternatives considered:**
- Sell first, build second → high paralysis risk; nothing to demo; commoditized pitch.
- SMS-first → faster reply latency but higher infra + TCPA cost. Defer to Phase 2.
- Vertical-agnostic v1 → diffuses focus, harder to nail tone, offer hook, and escalation rules.
- Disclosed-AI persona → easier ethically but kills the conversion edge that is the whole point of v1.

**Spec file:** `references/dental-speed-to-lead-sequence.md`

**Open questions tracked in spec file** (persona name policy, calendar source of truth, CRM destination, escalation channel, send domain, offer hook variants) — answer these before infrastructure build.

**Owner:** Hughie

---

## 2026-05-22 — Pivot to trades; v1 product = electrician speed-to-lead (supersedes 2026-05-21)

**Decision:** Pivot the target market from dental / med spa / real estate to **trades**, and lock the v1 product as a **speed-to-lead workflow for electricians**. Same GetLeadMate-style mechanic (instant reply → qualify → quote → book, 24/7), but rebuilt **SMS-first with missed-call-text-back** instead of email. Supersedes the 2026-05-21 dental decision in full.

**Why:**
- *Market:* Construction is Wollongong's largest industry — 3,185 businesses, 19.6% of all businesses (ABS, FY2025), mostly small "Construction Services" operators — the exact solo-operator buyer. `priorities.md` already flagged "pick trades or healthcare."
- *Vertical (electricians):* an emergency-driven trade — the customer rings 2–3 businesses and the first to respond wins, so speed-to-lead *is* the product; no education needed to sell it. The owner is on the tools and structurally can't answer the phone — undeniable pain, one-line ROI.
- *Channel (SMS / missed-call-text-back, not email):* tradies and their customers live on the phone, not the inbox. Missed-call-text-back is the headline feature. GetLeadMate is Messenger-first — this is the wedge.
- *GetLeadMate model:* a vertical-locked, templated, fast-deploy speed-to-lead product already shipping (getleadmate.com.au) — proof the mechanic works. They have zero customer proof after ~6 months; v1's job is one real local before/after stat to out-credential them.

**What changed from the dental decision:** vertical dental → electricians; channel email-first → SMS / missed-call-text-back; shape 14-day 5-touch drip → fast first-5-minutes conversation. **Kept:** build-before-sell, named-human persona with honest disclosure, one local client for proof, clonable per-client template.

**Alternatives considered:**
- *Plumbers* — near-identical fit; electricians taken as the recommended default (marginally higher small-fault call volume and callout ticket). Product is ~90% portable to plumbers as client #2.
- *Stay broad ("trades") for v1* — rejected; the product needs one frozen vertical to nail tone, job types, and escalation logic.
- *Keep dental* — rejected; market data and emergency-trade speed-to-lead fit are stronger.

**Spec file:** `references/electrician-speed-to-lead-workflow.md`

**Superseded:** the dental spec moved to `archives/dental-speed-to-lead-sequence.md` (kept as a template reference, not deleted).

**Open questions tracked in spec file:** founding electrician, phone setup (forward vs. port), after-hours policy, service area, callout-fee disclosure, calendar choice, quote-photo capture.

**Owner:** Hughie

---

## 2026-05-22 — Production telephony: port the electrician's number (not call-forwarding)

**Decision:** For the production build, **port the founding electrician's existing business number** onto the programmable telephony provider (Twilio), rather than conditional call-forwarding to a separate number. Resolves open question #2 in `electrician-speed-to-lead-workflow.md`.

**Why:** Missed-call-text-back needs programmable control of the number — a raw consumer SIM exposes no missed-call webhook and no API SMS, so a provider has to be in the loop regardless. Porting keeps the digits identical: the customer dials, and is texted back from, the electrician's own advertised number — the automation stays invisible, which protects the named-human persona and trust. Call-forwarding leaves the text-back coming from a second, unfamiliar number and, depending on the carrier, can strip the original caller's ID from forwarded calls — and with no caller number there is no one to text back. Cost is trivial either way; UX integrity and reliability decide it. What would change this: if porting the founding electrician's number proves slow or blocked (number locked to a contract), use call-forwarding for the pilot and port later.

**Alternatives considered:**
- *Conditional call-forwarding to a Twilio number* — faster to stand up, no porting wait, but the text-back comes from a different number and forwarded-call caller-ID is unreliable. Kept only as a fallback.
- *A brand-new Twilio number as the business number* — rejected; discards the electrician's existing number equity (trucks, cards, Google listing).
- *Raw consumer SIM, no provider* — not possible; consumer mobile plans expose no missed-call or SMS API.

**Spec file:** `references/electrician-speed-to-lead-workflow.md` (Stage 1 + build stack updated to porting).

**Owner:** Hughie

---

## 2026-05-22 — /outreach agent: warm-lead follow-up engine (level-up scope)

**Decision:** Build `/outreach`, an AI-assisted skill that drafts voice-matched follow-up/outreach messages for warm leads tracked in `outreach/leads.md`. Autonomy L2 — the skill drafts, Hughie reviews and sends by hand; it never sends on its own. Week-1 scope is the message-drafter + lead table only.

**Method spec (3Ms / `/level-up`):**
1. *Constraint:* warm leads from in-person events and referrals go cold — follow-up is ad-hoc. Serves priority #2 (land first client).
2. *EAD:* Automate — not eliminate (following up warm leads is the highest-ROI sales act), not delegate (solo, his voice and relationships). 60/30/10 split.
3. *Process:* trigger = manual `/outreach` run; sources = `leads.md` + `references/voice.md` + `outreach/style.md`; transform = lead context → voice-matched draft; decisions = who's due + message type (first / follow-up / break-up) + channel; destination = drafts → manual send → status update.
4. *Autonomy:* L2 Drafted.
5. *KPI:* Bucket = More customers. Metric = reply rate (replies ÷ messages sent).

**Machine:** AI-assisted skill — deterministic can't voice-match, a sub-agent is overkill. Ships at Bike Method Phase 1 (manual trigger, manual send, manual status update). Message format + persona slotted into `outreach/style.md` for Hughie to fill in later; until then the skill falls back to `references/voice.md`.

**Why:** The bottleneck for client #1 is follow-up discipline, not lead-finding — `priorities.md` says the channel is in-person and referral. Reframed from a cold "Outreach.io clone" to a warm-lead follow-up engine so the build matches the real channel. Boring-is-beautiful: markdown lead table, one AI call, zero infra.

**Deferred** (future `/level-up` runs): Gmail reply auto-detection, follow-up scheduling/reminders, the Instagram automation leg, lead table → Notion.

**Alternatives considered:**
- *Full cold-email Outreach.io clone* (scraping, sequencer, mass send) — rejected; wrong channel, deliverability risk, scope feeds decision paralysis.
- *Buy Instantly / Smartlead* — viable for pure email volume, but doesn't fit warm or IG follow-up and skips the agent-pattern learning.
- *L3 auto-send* — rejected for first build; sender-reputation and off-tone risk before L2 is proven.
- *Lead table in Notion* — deferred; markdown is zero-infra for week 1.

**Artifact:** `.claude/skills/outreach/SKILL.md` (+ `outreach/leads.md`, `outreach/style.md`)

**Owner:** Hughie

---

## 2026-05-22 — v1 captures outcome-labeled lead data (two-layer visibility)

**Decision:** The electrician speed-to-lead product captures **outcome-labeled lead data** from v1 — per lead: source, time, request, full transcript, booked/not-booked (and why), job value, repeat-customer status. Visibility splits into two layers:
- *Raw layer (operator-only):* full transcripts, per-call failure diagnostics, and cross-client pooled patterns. This is the compounding asset and never leaves Hughie.
- *Client outcome report (trades see this):* a monthly per-client summary — leads captured, jobs booked, job value handled, response time, missed-call recovery. Their own numbers only; never another client's data and never the pooled patterns.

**Why:** A thin LLM wrapper has no moat (Hormozi's point) — but a service business's moat is distribution, trust, and switching cost, not data. The genuinely defensible asset over 12–18 months is *outcome-labeled* data: most competitors capture the conversation, few capture the booked/not + revenue outcome that makes it predictive. It's nearly free to instrument now and expensive to backfill later. Clients must see the outcome report because it's the ROI receipt — it makes value visible, which is what prevents churn and doubles as a sales asset for the next prospect. The split protects the moat (pooled data stays operator-side) while keeping clients honest-numbers transparent. Constraint: capture must be a byproduct of booking jobs, not a separate data-platform build. What would change this: if a client contractually demands a full data export, treat their leads/customers/job-values as their data (it is) but keep the labeled/pooled derived layer as Hughie's.

**Alternatives considered:**
- *Operator-only, no client visibility* — rejected; value goes invisible, client forgets why they pay, churn risk.
- *Full data/dashboard access for clients* — rejected for v1; hands over the moat and over-scopes into a data-platform build. Dashboard is a later decision, only if clients ask.
- *Capture conversation only, skip outcome labels* — rejected; the outcome label is the entire differentiator.

**Spec file:** to fold into `references/electrician-speed-to-lead-workflow.md`. Client report ships in v1 as a dead-simple generated summary, not a dashboard.

**Owner:** Hughie

---

## 2026-05-22 — Telephony failover: fail open to the electrician's mobile

**Decision:** The ported business number must **fail open** — if any part of the automation stack is unreachable, an inbound call still rings the electrician's mobile exactly like an ordinary call. A broken automation degrades to a normal phone; it never degrades to dead air.

Mechanism:
- *Voice path independent of the orchestrator.* The basic "ring the mobile" instruction is a static Twilio TwiML Bin (Twilio-hosted, zero external dependency), wired as the number's **fallback voice URL**. The smart routing (missed-call detection, n8n) is the *primary* handler; if it errors or times out, Twilio falls through to the static Bin and the call connects. The call ringing through never depends on n8n being up.
- *Smart layer is allowed to degrade.* If n8n or the Claude API is down, the worst case is no text-back — an ordinary missed call, the exact pre-product status quo. Acceptable, not a catastrophe.
- *First text-back is a static template.* The opening "sorry I missed you, Dave will call back" SMS uses a fixed template, so a Claude outage still sends it — only the follow-up *conversation* needs the LLM.
- *Health alerting.* An uptime check on n8n pings Hughie when the stack is degraded, so he learns it from a monitor, not a client complaint.

**Why:** Porting the client's number (decision 2026-05-22) makes Hughie a single point of failure in a business whose livelihood is inbound calls. An automation outage that drops calls would lose real jobs, destroy trust, and kill the pilot's before/after proof. The cost of fail-open is trivial (TwiML Bins are free); the cost of fail-closed is the whole client relationship. What would change this: at scale, a second telephony provider for true number-provider redundancy — over-engineering for v1.

**Alternatives considered:**
- *No failover (automation down = phone down)* — rejected; catastrophic for a client whose income is inbound calls, and it would sink the pilot.
- *Full multi-provider telephony redundancy (second number provider)* — rejected for v1; over-engineering. Twilio's own uptime is high; a Twilio-level outage is the rare residual risk, accepted for now.
- *Failover on the SMS/text-back path only* — insufficient; the critical path is the voice call *connecting*, not the text.

**Spec file:** verified in the QA stage of the delivery pipeline — `references/electrician-speed-to-lead-workflow.md`.

**Owner:** Hughie

---

## 2026-05-22 — Hosting: one multi-tenant n8n on a Hostinger VPS; maintenance by monitoring

**Decision:** The speed-to-lead system runs as **one self-hosted n8n instance on a single Hostinger VPS** (Docker), multi-tenant — every client is a cloned workflow with their own config on the same instance. Not per-client VPSes. Everything else is SaaS in other providers' clouds (Twilio, Claude API, Google Calendar, Airtable); the n8n orchestrator is the only box Hughie hosts.

Account ownership: the **Twilio account is Hughie's**, one sub-account per client — so a churned client can't lock him out of numbers he operates. Counterweight: the number stays the client's business asset; the contract must commit to porting it back out if they leave. The raw/pooled data layer stays operator-only (per outcome-capture decision); each client gets a shared view of their own Airtable base.

Maintenance after handoff is **monitoring, not babysitting** — every failure must announce itself so Hughie responds to alerts instead of logging in to check:
- *Synthetic canary (highest leverage)* — a scheduled job runs a fake lead through the whole pipeline every few hours and alerts on failure; the QA harness promoted to run forever in production. Catches the silent breakages (expired Google OAuth token, lapsed Twilio card, exhausted Claude credits, config-permission slips) before a customer does.
- *Uptime monitor* — UptimeRobot on an n8n health endpoint.
- *Conversation quality* — weekly spot-check of the raw data layer; graduates to an agentic conversation monitor (review exceptions, not every transcript) past ~10 clients.
- *Patching* — n8n pinned to a known-good version, updates tested on the dev workflow first; Hermes config/permission lessons apply.

**Why:** One VPS is a flat ~$5–15/mo regardless of client count, reuses the Hostinger + Docker muscle already built for Hermes, and minimises boxes to maintain — which is what "run solo" requires. Per-client VPSes scale both cost and patching load linearly. The multi-tenant single-instance risk is bounded by the failover decision: if the VPS dies, calls still ring through — every client degrades to an ordinary missed call, not dead air. The silent failures, not the loud crashes, are what lose clients, so the canary is the load-bearing maintenance mechanism. What would change this: a client big or sensitive enough that shared-instance risk is unacceptable, or hiring help that makes more infra manageable — revisit then, not before.

**Alternatives considered:**
- *Per-client isolated VPS/instance* — rejected for v1; maximum isolation but cost and ops load scale linearly with clients, fighting the solo constraint. Reconsider only at a large or compliance-sensitive client.
- *n8n Cloud (managed SaaS)* — rejected; no server to patch, but higher per-month cost at multi-client scale and less control; the self-hosted box is already a known quantity.
- *Client holds the Twilio account* — rejected; hands number control to the client and creates lock-out risk if the relationship sours.

**Spec file:** to fold into `references/electrician-speed-to-lead-workflow.md` (hosting note + canary in the delivery pipeline's steady-state stage).

**Owner:** Hughie

---

## 2026-05-22 — Drop n8n: production layer extends the FastAPI engine directly

**Decision:** The Twilio production layer is built by **extending the existing FastAPI conversation engine** (`product/speed-to-lead-demo/`) with Twilio webhook endpoints, SQLite conversation-state persistence, and escalation-SMS routing. **No n8n.** Supersedes the n8n orchestration choice in the build-stack table of the electrician spec and the "one n8n instance" element of the 2026-05-22 hosting decision. The single Hostinger VPS, Docker deployment, and the fail-open telephony decision all still stand.

**Why:** A working, production-quality conversation engine already exists in Python — `workflow.py` runs the full qualify→triage→book/escalate workflow with structured Pydantic output and prompt caching. Building "in n8n" would mean either rebuilding that engine as n8n nodes (discards working code; n8n is weaker at structured-LLM logic) or running n8n purely as Twilio glue — a second always-on service to deploy, patch, and monitor for ~100 lines of work. Adding the glue to the FastAPI service that already exists is smaller and leaves one service, not two — the "run solo / minimize boxes" principle the hosting decision is built on. n8n's real value (visual, clonable, non-coder-maintainable workflows) is an agency-scale benefit; with zero clients and a capable coder it is premature. SQLite (a file, no extra service) replaces the planned Postgres for v1; Postgres stays the upgrade path. What would change this: client volume large enough that visual, delegate-able workflow management is worth a second service — revisit n8n then.

**Alternatives considered:**
- *n8n as glue calling the Python engine* — rejected; a second always-on service for a job Python does in ~100 lines, against the minimize-boxes principle.
- *Rebuild the engine as n8n nodes* — rejected outright; discards working code and moves structured-LLM logic into a weaker tool.

**Affects:** `product/speed-to-lead-demo/` — Twilio endpoints, SQLite store, escalation routing added. The build-stack table in `references/electrician-speed-to-lead-workflow.md` still says n8n — to be corrected (n8n → FastAPI) with the other pending spec folds.

**Owner:** Hughie

---

## 2026-05-24 — Business entity: sole trader under personal name, GST deferred

**Decision:** Trade as a **sole trader** under Hughie's personal name. Apply for an ABN immediately (free, instant via abr.gov.au). **Do not register for GST** until turnover hits the $75k/yr threshold. **Do not register a business name** until a trading-as name is actually needed. Revisit the Pty Ltd question only when liability exposure or revenue warrants it.

**Why:** Sole trader is the cheapest, simplest entity to stand up — zero setup cost, no annual ASIC fees, profits flow straight onto the personal tax return. The job at v1 is landing the first paying client, not optimising for tax structures that only matter post-revenue. GST registration below $75k is optional admin overhead with no upside for a service business selling to GST-registered SMBs (who don't care either way pre-threshold). A Pty Ltd structure adds ~$500 setup + ~$310/yr ASIC fee + accountant complexity, and its main benefit (limited liability) is largely covered by Professional Indemnity + Public Liability insurance at this stage. What would change this: hitting $75k turnover (forces GST), signing a client whose contract requires Pty Ltd, or taking on enough risk/staff that personal liability becomes material.

**Alternatives considered:**
- *Pty Ltd from day 1* — rejected; ~$500 setup, ~$310/yr ASIC, separate tax return, accountant overhead. Liability protection real but premature; insurance covers the early-stage risk.
- *Register for GST voluntarily* — rejected; adds BAS lodgement every quarter for zero net benefit until $75k. Trades clients don't care about GST status pre-threshold.
- *Register a business name now* — deferred; only needed if trading as something other than "Hugh Mai." Decide at branding time, not before.

**Next actions:** Apply for ABN at [abr.gov.au](https://abr.gov.au); open a business transaction account; get Professional Indemnity + Public Liability quote via BizCover before first signed client.

**Owner:** Hughie

---

## 2026-05-24 — AU carriers silently filter human-sounding outbound SMS from US long-codes

**Decision:** Treat outbound SMS from the US demo number `+19129785856` to AU mobiles as **unreliable for conversational/persona-matched content** and reliable only for terse system messages (test pings, internal alerts). Use the web simulator (`https://stl.187-77-133-39.sslip.io/`) for all engine iteration; reserve real SMS tests for smoke-checking the wire. Real AU-phone tests of the engine's actual replies are deferred until production replaces the US demo number with a ported AU number (per the 2026-05-22 porting decision).

**Why:** Empirical evidence from slice 1 deploy day — four outbound messages from the same Twilio US number to the same AU mobile (+61402129328) in one afternoon, all with Twilio `status=sent` and **no Twilio-side error**:

| # | Body | Style | Delivered |
|---|---|---|---|
| 1 | "Speed-to-lead deploy test 2 — full account check…" | Generic test | ✅ |
| 2 | "NEW LEAD — Power out. Still qualifying…" | Terse internal alert | ✅ |
| 3 | "Hey, no worries — I'll get Dave onto it. Quick check…" | Engine reply, persona-matched | ❌ |
| 4 | "Hi, it's Dave from Dave's Electrical — sorry I missed your call…" | Static opener, persona-matched | ❌ |

Pattern fits AU carriers' tightened anti-foreign-long-code filtering (active since 2024 under ACMA's anti-scam codes): system-style messages pass; marketing/conversational text from a US long code to an AU mobile is silently dropped at the carrier with no upstream error. The technical pipeline (app → Twilio API → carrier accept) is **fully proven**; the carrier-to-handset leg is the unreliable bit, and only for this specific US-long-code → AU-mobile configuration.

This is a **testing limitation, not a product limitation**: in production the SMS originates from a *ported AU number* (decision 2026-05-22), which is AU-to-AU and not filtered. The go-to-market path is unchanged — only how slice 1 is exercised on the operator's own AU phone.

**Alternatives considered:**
- *AU Sender ID registration on the US number* — weeks of paperwork and additional cost, throwaway work the moment a real client's AU number is ported. Rejected.
- *Buy an AU number for testing now* — Twilio AU local numbers need a regulatory bundle (ID, address proof, ABN for mobile-class numbers) and 1–5 days approval. Throwaway given the production plan. Rejected.
- *Test conversational delivery with a US-mobile recipient (friend / burner)* — would prove the carrier-leg works for US-to-US; useful as a one-off sanity check, not a daily workflow.

**Implication for the demo / sales path:** the **web simulator IS the demo** for prospect pitches — same engine, same prompts, zero per-message cost, zero carrier risk. Real SMS is a smoke test, not a workflow.

**Owner:** Hughie

---

## 2026-05-24 — Speed-to-lead deploy lessons (env_file, image rebuild, ZeroSSL, TwiML Bin, Hermes env)

**Decision:** Capture five operational facts surfaced during real deploys (slice 1 plus the lead-capture layer) so future client onboardings (or a fresh deploy) don't relitigate them. Each is a 1-line runbook pin that saves a 30-minute debug cycle.

**Lessons:**

1. **`docker compose restart` does NOT reload `env_file`.** Restarting a container preserves its existing env; `.env` changes only take effect on container *recreation*. The right command after editing `.env` is `docker compose up -d` (or `--force-recreate <service>` for an explicit reload). Slice 1 lost ~30 minutes debugging "why is Twilio signature validation failing?" because the running container still had the placeholder `your-auth-token` after a `restart`. Pin to the per-client runbook.

2. **`docker compose up -d` does NOT rebuild the image.** Recreates the container with the current `.env` (fixing lesson 1's gap) but reuses the existing image. After **code** changes, use `docker compose up -d --build`. The two flags pair: `--force-recreate` for env-only changes, `--build` for code changes (which implies recreate). Hit during the lead-capture deploy when `POST /api/lead` returned 404 because the running image was stale.

3. **`sslip.io` is Let's Encrypt rate-limited.** Caddy's first cert request hit HTTP 429 ("too many certificates issued for sslip.io in the last 168h") because LE treats sslip.io as one registered domain and the shared community blows through the per-domain limit. Caddy fell back to LE *staging* (works but staging certs aren't publicly trusted → TLS internal-error alert in clients). Fix: set a global `email` directive in the Caddyfile, which engages Caddy's automatic **ZeroSSL** fallback (separate ACME CA, no shared rate limit). ZeroSSL is now the de-facto cert provider for `stl.187-77-133-39.sslip.io`. A real registered domain wouldn't hit this — sslip.io is the only place it bites.

4. **Twilio TwiML Bins are Console-only.** No REST API to create them — clicked through in 2 minutes. Wiring the Bin's URL as a number's Voice **Fallback URL** *can* be done via API and was. Per-client runbook: TwiML Bin = manual click; wiring = API.

5. **Hermes' `.env` is inside the container, not on the host.** The `references/hermes-setup.md` notes describe paths like `/opt/data/.env` — those paths are *inside* the `hermes-agent-…` container, not at `/opt/data/` on the host VPS. To pull a value (e.g., for reuse between containers): `docker exec hermes-agent-5c1k-hermes-agent-1 sh -c 'grep ^KEY= /opt/data/.env'`. Hit during the lead-capture deploy when pulling Hermes' `TELEGRAM_BOT_TOKEN` to reuse `@BaoBei09bot` for `[NEW LEAD]` notifications.

**Why log this:** all five surfaced during a real deploy and all five will recur for every future deploy. Each is a 1-sentence pin to the runbook.

**Spec file:** to fold into a "Deploy lessons" section of `references/electrician-speed-to-lead-workflow.md` alongside the existing delivery pipeline.

**Owner:** Hughie

---

## 2026-05-24 — /level-up Method spec: demo→lead capture on the live simulator

**Decision:** Add a deterministic lead-capture surface to the live speed-to-lead simulator (`https://stl.187-77-133-39.sslip.io/`). After a prospect exchanges 2+ messages with the demo, a CTA banner surfaces asking for name + business + contact. Submission writes a lead record to `/app/data/leads.jsonl` on the VPS and pings Hughie's Telegram via the existing `@BaoBei09bot` (Hermes bot reused for notifications, `[NEW LEAD]` prefix differentiates from Hermes traffic). Hughie manually transfers each captured lead from Telegram into `outreach/leads.md` to enter the `/outreach` follow-up pipeline. Autonomy **L0 throughout** — no AI in the capture loop.

**Method spec (3Ms / `/level-up`):**
1. *Constraint:* Without a capture surface, prospects sent to the simulator URL (Chamber events, in-person follow-ups, link-in-bio) vanish without a follow-up vector. Serves priority #2 (land first paying client).
2. *EAD:* **Automate**. Eliminate rejected (URL goes to people whose contact isn't already on hand); delegate doesn't fit (small deterministic surface). 60/30/10 split: capture loop is ~100% deterministic; AI-drafted follow-up belongs in `/outreach`.
3. *Process map:*
   - **Trigger:** prospect engages simulator → after 2nd customer message, CTA banner surfaces
   - **Sources:** form fields (name, business, contact) + browser-held conversation thread
   - **Transformations:** bundle into a JSONL record (identity + 1-line conversation summary + UTC timestamp + message count)
   - **Decision points:** CTA timing (after 2 messages); destinations (Telegram ping + JSONL log on VPS)
   - **Destination:** VPS `/app/data/leads.jsonl` (persistent volume) + Telegram chat with Hughie via `@BaoBei09bot`
4. *Autonomy:* **L0** throughout. Pure deterministic. AI-drafted follow-up belongs in `/outreach` (separate skill, separate `/level-up` run).
5. *KPI:* Bucket = **More customers**. Metric = captured leads per week (raw count for now; conversion rates once volume exists).

**Machine:** deterministic code change to the existing live product:
- `index.html` — CTA banner (hidden until 2nd customer message) + lead modal + JS submit handler
- `app.py` — new `POST /api/lead` endpoint (writes JSONL, sends Telegram)
- `.env.example` — adds `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `LEADS_PATH`
- `LEAD-CAPTURE.md` — runbook with `bike-method-phase: 1` frontmatter + Three Ms attribution

Telegram reuses the existing `@BaoBei09bot` token (read from `/opt/data/.env`, the Hermes env). One bot, two senders — distinguished by `[NEW LEAD]` prefix.

**Bike Method Phase 1 (training wheels):** capture runs live; Hughie manually reviews each Telegram ping and copies the lead into `outreach/leads.md` before `/outreach` picks it up. After ~10 captured leads, decide whether to automate the VPS → `leads.md` sync (Phase 2).

**Why:** First `/level-up` run. Priorities playbook says months 1–3 = Chamber events + in-person → warm leads. Web simulator IS the demo (per the 2026-05-24 AU SMS filtering decision). Capture surface is the missing layer between "tries the demo" and "Hughie follows up via `/outreach`."

**Alternatives considered:**
- *Google Form linked from simulator* — easiest, but loses conversation context + breaks UX flow. Rejected.
- *Notion direct write via MCP* — cross-device access, queryable, but adds Notion API dependency + DB schema work. Rejected for slice 1; revisit after Phase 1 review.
- *Persistent or exit-intent CTA* — captures more visitors but lower intent. Rejected; intent quality > volume at this stage.
- *Build AI-drafted follow-up inline* — scope creep; `/outreach` already handles drafting, would duplicate.

**Deferred** (future `/level-up` runs):
- VPS → `outreach/leads.md` sync automation (eliminate the manual copy-paste)
- AI-drafted personalised follow-up referencing the prospect's actual demo conversation
- Analytics on the simulator (visit count, message-count per visit, conversion funnel)
- Dedicated `@LeadsBot` if same-thread Telegram traffic gets noisy

**Artifact:** code changes in `product/speed-to-lead-demo/` (index.html, app.py, .env.example) + `product/speed-to-lead-demo/LEAD-CAPTURE.md` (runbook with Bike Method Phase 1 frontmatter).

**Owner:** Hughie

> Adapted from The Three Ms of AI™ © 2026 Nate Herk.

---

## 2026-05-25 — /onboard-client skill: Stage 0 intake interview

**Decision:** Ship `/onboard-client` as a dedicated skill (`.claude/skills/onboard-client/SKILL.md`) that conducts the Stage 0 intake interview from the delivery pipeline (`references/electrician-speed-to-lead-workflow.md`). Skill is **data-collection only** — asks the questions in the right order across 8 sections (business basics, persona, service offer, numbers, hours, calendar, quote-first jobs, compliance), writes answers to `clients/<slug>/intake.md`, and produces a "what's blocking build" block listing every TBD and external dependency. **No `.env` generation, no Twilio API calls, no auto-build.** Those are Stage 1+ and remain manual in Phase 1.

**Why now (not "when client #1 signs"):** Pre-building the intake structure before the first signed client converts the discovery call from extraction to confirmation. Without it, the first intake call risks freelancing the questions, missing fields, and triggering rework. Scoped tight enough that there's no over-engineering risk — the skill is essentially a structured question list with an output contract.

**Method spec (3Ms / `/level-up`):**
1. *Constraint:* No structured per-client intake → every new client = ad-hoc discovery call, forgotten fields, post-call back-and-forth, slow time-to-build. Serves priority #2 (land + ship first paying client cleanly).
2. *EAD:* **Automate**. Eliminate rejected (intake is non-skippable per the delivery pipeline). Delegate doesn't fit (Hughie does the call; the skill structures the capture). Mostly deterministic (~90%) — just ordered Q&A → markdown file. AI's only role is conversational pacing.
3. *Process map:*
   - **Trigger:** new signed client → Hughie invokes `/onboard-client`
   - **Sources:** answers from Hughie's discovery call (typed/pasted), workflow spec defaults (callout-fee-disclose default, 3h window default, etc.)
   - **Transformations:** structured into 8-section markdown + "what's blocking build" block
   - **Decision points:** TBD-vs-answered (skill doesn't guess); license-held check (blocks intake if no)
   - **Destination:** `clients/<slug>/intake.md` + one-line entry in `decisions/log.md`
4. *Autonomy:* **L1 — Suggested.** Skill asks; Hughie answers, decides, and does every downstream step manually. L0 would be a static template (rejected — loses ordering + completeness check). L2+ would auto-generate `.env` (deferred to Phase 2 after ≥2 manual intakes).
5. *KPI:* Bucket = **Less cost** (per-client setup time). Metric = minutes of Hughie's time from "yes" to "intake.md complete with no TBDs." Target: <30 min. Secondary metric over time: % of fields TBD'd at first pass (proxy for discovery-call quality).

**Machine:**
- `.claude/skills/onboard-client/SKILL.md` — frontmatter (`bike-method-phase: 1`, three-ms-attribution), 8-section interview spec, output contract, deferred list
- No code, no other files. Skill writes its outputs at run-time into `clients/<slug>/` (created on first use).

**Bike Method Phase 1 (training wheels):** every captured value reviewed by Hughie; secrets and external dependencies (Twilio sub-account creation, calendar OAuth, port form submission, license verification) all manual. Phase 2 = auto-generate `.env` from intake. Advance only after ≥2 real intakes where the manual translation step felt redundant on both.

**Alternatives considered:**
- *Defer until client #1 signs (the prior queue position)* — risks freelancing the first intake; reversed because the skill is small and the structure is genuinely portable across clients regardless of which client is first.
- *Notion form / Google Form for the client to fill themselves* — better for steady-state (client #3+) but the first 2 intakes need conversational extraction; client doesn't know what fields matter. Deferred to a future Phase as "pre-call discovery questionnaire."
- *Bundle `.env` generation into the same skill* — would cross the L1→L2 line on first ship; explicitly rejected per the user's "(a) only" scope pick.
- *Multi-skill split (intake / build / port / handoff as separate skills)* — premature. Don't write the full delivery runbook before client #1 (explicit guidance in workflow spec line 181). Intake is the only stage with enough pattern certainty to skill-ify today.

**Deferred** (future `/level-up` runs):
- Phase 2: auto-generate `clients/<slug>/.env` from intake (with secrets blanked)
- Phase 2: auto-create Twilio sub-account via Twilio API
- Phase 3: pre-flight checklist generator (verifies all TBDs cleared before build)
- Pre-call discovery questionnaire the client fills before the intake call
- Client-facing intake confirmation (their copy of what was captured)

**Artifact:** `.claude/skills/onboard-client/SKILL.md` (only file created). `clients/<slug>/` directories created at run-time per intake.

**Owner:** Hughie

> Adapted from The Three Ms of AI™ © 2026 Nate Herk.

---

## 2026-05-25 — Intake run: `test-client`

Intake complete: `test-client` — status: **intake-pending-tbds** (11 items in the "What's blocking build" block: 7 TBDs, 4 verifications/clarifications, 4 external dependencies). First dry-run of `/onboard-client` skill — verifies the 8-section flow holds together and the TBD-over-guess rule fires cleanly. Artifact: `clients/test-client/intake.md`.

---

## 2026-05-25 — Pricing + service model: flat fee, managed-service (Model A)

**Decision (LOCKED):**
1. **Pricing model: flat monthly fee.** Single recurring charge per client. Rules out per-lead, per-feature tiers, and success/revenue-share.
2. **Service model: Model A (Managed).** Hughie's accounts hold VPS, Twilio master + per-client sub-account, Anthropic key. Client logs into nothing. One invoice. Failure mode: the moment a client logs into Twilio Console, the model has broken — find out what they actually needed instead.

**Decisions PROPOSED (not yet locked — Hughie's call on real numbers after client #1–3):**
- Standard tier: **$497/mo AUD** flat
- Fair-use cap: **100 inbound leads/month**, with conversation-not-surcharge above
- Setup fee: **$0 for clients #1–3** (case-study clients, lower friction wins); **$497–997 from #4 onward** once build is templated
- Cancellation: **30-day notice**, free port-out, data export within 7 days, deletion within 30 days, no pro-rata refund

**Why flat:**
- Predictable for client (no surprise bills on a busy month) AND predictable for Hughie (no lead-volume forecasting for cash flow)
- Per-lead = punishes growth + fraud-dispute exposure ("that lead was junk")
- % of revenue = unverifiable on a tradie's books
- Tiered-by-feature = decision fatigue on the sales call

**Why Model A for client #1:**
- Trades electricians don't want to manage SaaS — the entire pitch is "you keep your job, I handle the digital"
- Splitting bills breaks the managed-service framing
- Unit economics (direct cost ~$60/mo dominated by Twilio SMS, ~$440/mo gross margin at $497) make absorbing variability safe through ~3× lead surge

**Unit economics (steady state, per client, AUD/month):**
- VPS share: ~$1–2 (Hostinger box amortised across clients + Hermes)
- Anthropic API: ~$2 (Haiku 4.5, ~$0.04/conversation × ~50 leads)
- Twilio AU number rental: ~$1.50
- Twilio SMS: ~$50 (~$0.10/msg × ~10 msgs/lead × ~50 leads) ← dominant variable
- **Total recurring direct cost: ~$55–60/mo**
- Gross margin at $497 PROPOSED tier: ~$440/mo

**Risk safeguards Hughie must action before client #1:**
1. Per-sub-account Twilio daily spend cap (loop-runaway protection)
2. Anthropic API key spend limit + quarterly rotation
3. UptimeRobot free tier → `/health` every 5 min → Telegram alert
4. Failover TwiML Bin already shipped (decisions log 2026-05-23)

**Out-of-scope for this policy (deferred):**
- Client service agreement (IP, liability cap, indemnity, GST, dispute resolution) — needs lawyer or template before client #1 signs; do NOT self-draft
- Pricing revision for client #4+ — revisit when 3 clients live and SMS distribution is observed
- Multi-tenant refactor — current 1-container-per-client fine through ~10 clients
- Client-facing proposal template — separate artifact, drives shorter sales cycles

**Artifact:** `references/pricing-ops-policy.md` (10 sections — pricing, service model, tiers, fair-use, SLAs, onboarding timeline, cancellation, outage policy, deferred items, operating constraints).

**Owner:** Hughie

---

## 2026-05-25 — Free Missed-Call Audit shipped (first attraction offer per Hormozi Money Model)

**Decision:** Ship the **Free Missed-Call Audit** as the speed-to-lead attraction offer. Two artifacts: `outreach/missed-call-audit-template.md` (the audit one-pager template Hughie clones per prospect) + `outreach/missed-call-audit-loom-script.md` (the 5–7 min walk-through script).

**Why:** Hormozi review of the pricing+ops policy (same date) flagged the Money Model gap — the policy assumes the prospect is already a client and skips the attraction-offer layer. Per *$100M Leads* Lead Magnet framework (Free Audit / Diagnostic): give the strongest hit first, create a *custom dollar number for each prospect* before the sales call, so the conversation shifts from "is this worth $X" to "is this worth recovering $Y." Without this layer, every cold outreach starts at price defensiveness; with it, every cold outreach starts at problem recognition.

**Mechanism:**
1. 15 min of research per prospect (3 test calls + GBP scan + review scan + benchmark lookup)
2. Fill the template → personalised PDF with custom dollar figure
3. Record 5–7 min Loom walking through the findings live
4. Send email/DM with Loom link + PDF attached
5. Log to `outreach/leads.md` → `/outreach` handles the follow-up cadence

**Money Model position (per Hormozi $100M Money Models):**
- **Attraction offer:** Free Missed-Call Audit ← NEW, this artifact
- **Core offer:** Speed-to-Lead install + retainer (currently $497/mo PROPOSED — under repricing review per same-date Hormozi entry)
- **Upsell offer:** TBD (Review Reactivation Engine, Quote Follow-Up Bot — named, not built)
- **Downsell offer:** TBD ("DIY Setup + 30-day support")
- **Continuity offer:** monthly retainer (present)

**Bike Method Phase 1:** Hughie does every step manually for the first ~5 prospects — the research, the writing, the Loom recording, the send. Phase 2 candidates (future `/level-up` runs):
- Auto-research script (GBP scrape + test-call dialer + benchmark fetch → pre-filled template)
- Audit JSONL log keyed by prospect (mirrors the `outreach/leads.md` schema)
- Loom-view-rate → outreach prioritisation (anyone past 50% watched = warm)

**Why now (not deferred):** Hormozi pushback identified this as the single highest-leverage move blocking the rest of the pricing conversation. Without an attraction offer, the underpriced $497 retainer (separate decision) can't be raised — there's nothing creating the value perception that justifies a higher price. Attraction offer + repricing are paired moves.

**Alternatives considered:**
- *Defer until pricing is finalised* — rejected; the audit IS what enables the repricing conversation. Order matters: build the value mechanism first, then raise the price.
- *Ship a generic 1-pager (not personalised)* — rejected; per Hormozi, custom is the entire mechanism. A generic PDF is just a brochure.
- *Skip the Loom and just send the PDF* — rejected; the face-cam Loom is the trust delta. Tradies trust the bloke they can see talk.

**Deferred** (named, not built):
- Auto-research script
- Auto-fill of the template from scraped data
- Loom analytics → `/outreach` prioritisation
- Audit metrics tracking (send → watch rate → reply rate → call-booked rate)

**Artifacts:**
- `outreach/missed-call-audit-template.md` — the audit template + pre-fill checklist + workflow + anti-patterns
- `outreach/missed-call-audit-loom-script.md` — the 5–7 min Loom script with timing beats, variations, and after-Loom workflow

**Owner:** Hughie

> Adapted from Alex Hormozi's *$100M Leads* (Lead Magnet framework) and *$100M Money Models* (Four Types of Offers).

---

## 2026-06-17 — Hermes LLM swapped to NVIDIA DeepSeek V4 Flash (free) — supersedes 2026-05-16 provider

**Decision:** Run Hermes Agent on **`deepseek-ai/deepseek-v4-flash`** via NVIDIA's **native `nvidia` provider** (`base_url: https://integrate.api.nvidia.com/v1`, key in `NVIDIA_API_KEY`). Supersedes the 2026-05-16 OpenRouter/Claude-Sonnet setup. The box had silently drifted to `meta-llama/llama-3.3-70b-instruct:free` on OpenRouter's free tier and was throwing **HTTP 429** (rate-limited) — effectively down under any load.

**Why:** DeepSeek V4 Flash is free on NVIDIA's endpoint (no per-token charge, no card on file → can't bill, only throttles), is strong at **tool calling** (verified live — returned a correct `tool_call`), and is low-latency, which matters for Hermes's tool-heavy loop (up to 90 iterations). Net effect: inference cost dropped to **$0** (was about to pay OpenRouter/Anthropic rates). Trade-off: NVIDIA free tier is rate-limited (~40 req/min) — fine for demo/testing, **must move to a paid endpoint before a paying client pushes real lead volume.**

**The load-bearing lesson (cost ~6 debug cycles):** Hermes's **`model.base_url` field is IGNORED when `model.provider` is a named provider** (`openrouter`, etc.) — the provider plugin hardcodes its own URL. Setting `provider: openrouter` + `base_url: nvidia` sent the NVIDIA key to **openrouter.ai** → `HTTP 401 Missing Authentication header`. Fix: set `provider:` to the **matching native provider name** (`nvidia`), which supplies the correct base_url and reads the right key env var. Hermes ships native provider plugins under `/opt/hermes/plugins/model-providers/` (nvidia, deepseek, openai, gemini, xai, custom, etc.) — `_URL_TO_PROVIDER` in `agent/model_metadata.py` maps host → provider name. The earlier "Nous Research base_url" in config was always decorative for the same reason (provider was openrouter → it hit OpenRouter all along).

**Also learned:**
- Live config + real `.env` are on the **host** at `/docker/hermes-agent-5c1k/data/` (the `/opt/data/...` paths are the in-container view).
- `request_dump_*.json` files are written **only on errors** — absence of a fresh dump after a message = clean success.
- `chown hermes:hermes` fails on the host (no such user there) but is harmless; the gateway reads the bind-mounted config fine. Restart via `docker restart hermes-agent-5c1k-hermes-agent-1`.

**Alternatives considered:**
- *DeepSeek V4 Pro / Nemotron Ultra 550B / Qwen3.5-397b* — stronger but likely partner (paid) endpoints and heavier → more rate-limit pressure on a free tier.
- *Stay on OpenRouter free Llama* — rejected; that's the 429 status quo we were fixing.
- *Keep paid Claude via OpenRouter* — reliable but costs money; deferred to "before first client" as the paid-endpoint upgrade path.
- *Qwen3-next-80b* — kept as the automatic fallback pick if deepseek-v4-flash had been partner-gated (it wasn't — tested 200 OK).

**Verification:** direct API test (200 OK + valid tool_call) → config swap → live Telegram message answered cleanly on `provider=nvidia` with no 401/429.

**Affects:** `references/hermes-setup.md` and `references/vps-access.md` updated to the live DeepSeek/NVIDIA config; `agents/hermes/.env` records `NVIDIA_API_KEY` + `HERMES_MODEL`.

**Open / next:** NVIDIA free `nvapi` key is now exposed (pasted in chat) — **rotate it** and add an SSH key to the VPS, then rotate the root password. Move to a paid endpoint before client #1.

**Owner:** Hughie

---

## 2026-06-17 — Seeded Hermes persistent memory with Hughie's context

**Decision:** Populate Hermes Agent's persistent memory so it acts as a context-aware personal assistant, not a blank-slate chatbot. Wrote two files to `/docker/hermes-agent-5c1k/data/memories/` (injected into every turn):
- **`USER.md`** (1164/1375 chars) — identity profile: 22, Wollongong, solo founder, the two businesses (own AI service + HTP), 3-year north star, decision-paralysis blocker, and working-style preferences (direct, action-first, "to what extent could AI do this?").
- **`MEMORY.md`** (1410/2200 chars) — durable facts: Q2 priorities, trades/electricians locked, flat-fee managed-service pricing, Free Missed-Call Audit attraction offer, Chamber/in-person channel, HTP's KH/ĐL tiers, Hormozi-first + 3Ms frameworks.

Both distilled from `context/about-me.md`, `context/about-business.md`, `context/priorities.md`. Old `USER.md` (stale "prefers Claude Haiku" note) backed up on the box.

**Why:** Hermes injects `USER.md`/`MEMORY.md` into every turn (char-capped: 1375 / 2200), so the highest-leverage facts must be distilled, not dumped. A context-loaded agent reduces repeated steering — it already knows the businesses, priorities, and preferred register. Wrote files directly (owned UID 10000 = in-container hermes user); no restart needed since memory is read fresh per turn. Hermes also self-updates memory as it learns from chats, so this is a seed, not a freeze.

**Open / deferred:** optional one-command (or cron) sync to re-push `context/` → Hermes memory whenever the repo files change — not built yet; current state is a manual seed.

**Owner:** Hughie

---

## 2026-06-17 — OPEN QUESTION: white-label GoHighLevel vs. the already-built custom stack (NOT decided)

**Status:** OPEN — strategic reconsideration, *not* a decision. Logged so it doesn't float in conversation. Conflicts with locked decisions below; resolve before any money is spent or any GHL account is created.

**The question:** Should v1 delivery be **white-labeled GoHighLevel** (resell + configure GHL sub-accounts per client, Agency/SaaS tier ~$297–497/mo) instead of the **custom-built stack already shipped**? Hughie is energized by the white-label model (ship fast, enterprise-grade on day one, snapshot = clonable per-client template, GHL Conversation AI for the agentic layer).

**Why this is a real fork, not an add-on — what GHL would SUPERSEDE if chosen:**
- *2026-05-22 "Drop n8n":* the custom **FastAPI conversation engine** (`product/speed-to-lead-demo/`) already runs qualify→book/escalate with structured output + prompt caching. GHL replaces this with its own workflows + Conversation AI.
- *2026-05-22/23 telephony:* **ported AU number on Hughie's Twilio**, fail-open TwiML Bin, single Hostinger VPS. GHL brings its own telephony/Twilio rebilling — different ownership model.
- *2026-05-25 pricing/ops:* Model A managed-service, ~$60/mo direct cost → ~$440 margin at $497. GHL adds a ~$297–497/mo *platform floor* before client #1, compressing margin and changing the unit economics.
- *2026-05-24/25 moat:* outcome-labeled data + custom engine = the stated differentiator vs. "thin wrapper." White-labeling GHL makes Hughie "just another GHL agency" — weaker moat, but faster to a paying client.

**The genuine tension (why it's worth asking despite the sunk work):**
- *For GHL:* speed-to-cash. Land + deliver a Wollongong electrician faster; the North Star filter (documented, repeatable audit→configure→deliver loop via GHL snapshot) passes. Sidesteps the AU SMS carrier-filter pain (2026-05-24) via GHL's A2P registration flow. Lower maintenance than self-hosting.
- *Against GHL:* a working custom stack already exists and is *deployed* — switching discards real shipped code, hands the moat to a platform, and adds a fixed monthly cost. Classic decision-paralysis trap: forking to a new path before the built one has a client.

**What would resolve it (decide BEFORE building/buying):**
1. Unit-economics comparison: custom (~$60/mo cost) vs. GHL (~$297–497 floor + Twilio) → margin per client at 1 / 3 / 10 clients.
2. Honest read: is the blocker *delivery tech* (then GHL helps) or *getting client #1 to say yes* (then GHL changes nothing — the custom stack already works)?
3. If GHL wins, this entry is rewritten as a decision that explicitly supersedes the 2026-05-22/23/25 stack decisions.

**Recommendation (mine, not locked):** The custom stack is already shipped and the simulator *is* the demo (2026-05-24). The bottleneck is client #1, not delivery tech — so don't switch yet. Use GHL only if a concrete blocker in the built stack proves it. Keep this OPEN.

**Owner:** Hughie

---

## 2026-06-19 — Hermes LLM swapped to OpenRouter GLM-4.7-flash — supersedes 2026-06-17 NVIDIA

**Decision:** Run Hermes Agent on **`z-ai/glm-4.7-flash`** via the native **`openrouter`** provider (`base_url: https://openrouter.ai/api/v1`, key in `OPENROUTER_API_KEY`). Supersedes the 2026-06-17 NVIDIA DeepSeek V4 Flash setup. The NVIDIA free endpoint was throwing **HTTP 429** under normal use (~40 req/min cap) — the bot was effectively down.

**Why:** A ChatGPT subscription gives **no API access** (it's the chat app only), so it can't power Hermes — the real options are pay-per-token API keys. Used the `OPENROUTER_API_KEY` already on the box (no new account/billing). GLM-4.7-flash is a cheap **execution-tier** model: **$0.06 in / $0.40 out per Mtok** (~20× cheaper than GLM 5.2, which is the *priciest* GLM despite the higher version number), 200K context, strong tool-calling. Reasonable reliability + tiny cost vs. NVIDIA's free-but-throttled tier. Trade-off: now paying per token (cents/day at this volume) instead of $0; GLM does light reasoning so replies are a touch slower than NVIDIA.

**The wasted cycle (logged so it doesn't recur):** First attempt edited `agents/hermes/hermes.py` + `agents/hermes/.env` in the repo — but **those files are NOT the live bot.** The live Hermes is the Nous Research **product** on the VPS, configured by `/docker/hermes-agent-5c1k/data/config.yaml`. The repo `hermes.py` is an unrelated/abandoned custom FastAPI script. Editing repo files changes nothing live. The retry/"trying fallback" text in Telegram is the *product's* built-in handling, not our code — its absence from `hermes.py` was the tell.

**How the switch was actually made:** edited `config.yaml` on the host — `model.default → z-ai/glm-4.7-flash`, `model.provider → openrouter`, `model.base_url → openrouter URL` (per 2026-06-17 lesson: `base_url` is decorative for named providers; `provider:` is what routes). Backed up config, `docker restart hermes-agent-5c1k-hermes-agent-1`. Verified: container Up, Telegram reconnected, zero errors. `providers: {}` stays empty — `openrouter` is a native plugin like `nvidia`, no explicit block needed.

**Alternatives considered:**
- *OpenAI API direct* — needs a new funded API account; OpenRouter key already existed → no setup.
- *GLM 5.2 (what Hughie named)* — most expensive GLM ($1.20/$4.10); overkill for an execution bot. Flash chosen; one-line switch to 5.2/4.6 documented.
- *Stay on free NVIDIA* — rejected; that's the 429 status quo we were fixing.

**Open / next:** still must rotate exposed secrets (NVIDIA keys, VPS root password) + add SSH key. Watch OpenRouter spend at openrouter.ai/activity.

**Affects:** live `config.yaml` on VPS; `references/hermes-setup.md` + `references/vps-access.md` updated to the OpenRouter/GLM config.

**Owner:** Hughie

---

## 2026-06-19 — Gmail + Calendar wired to Hermes via Google Workspace MCP

**Decision:** Give Hermes Gmail (read+send) and Calendar (read/write) by connecting it — as an MCP client — to the **Google Workspace MCP server** (`taylorwilsdon/google_workspace_mcp`, PyPI `workspace-mcp`, run via `uvx` inside the Hermes container, stdio transport, `--single-user --permissions gmail:send calendar:full`). Uses Hughie's own Google Cloud OAuth client (Desktop app, project `hermes-gmail`, account `mth9703@gmail.com`). Verified live: read 3 latest emails + 3 upcoming calendar events through Telegram.

**Why:** Hermes has no native Gmail; MCP is its supported extension path (`hermes mcp add`). The Workspace MCP is the most complete Google MCP and keeps the data path entirely Hughie's infra → Google (no third party). Chose Gmail+Calendar together (one server) since Calendar was the next CLAUDE.md integration anyway. Read+send (not read-only) so Hermes can act on outreach later; Calendar full for scheduling.

**ChatGPT subscription dead-end (logged so it's not re-asked):** a ChatGPT/OpenAI *subscription* grants no API or automation access — irrelevant to wiring tools. The only credential that mattered was a Google OAuth client, which only Hughie could create (his account + browser consent).

**CLI vs MCP (considered, rejected CLI):** a CLI via Hermes's terminal tool has lower idle token cost but is less reliable (model hand-writes shell + parses text) and still needs the identical OAuth consent. MCP overhead (~5k tokens/msg ≈ $0.0003 on GLM-4.7-flash) is negligible. **Mitigation:** trimmed enabled tools 20→10 (kept search/read/send/draft/label, list-calendars/get-events/manage-event, re-auth; disabled batch-fetch, attachments, label-admin, OOO, focus-time, free/busy, create-calendar) — ~half the overhead, full reliability. Reversible via `hermes tools enable`.

**Load-bearing lessons (full writeup: `references/gmail-hermes-setup.md`):**
1. **Creds dir must be owned by uid 10000** (the gateway/MCP user). A `./hermes -z` test run via `docker exec` defaults to **root** and wrote a root-owned `oauth_states.json` → MCP got `Errno 13 Permission denied` and couldn't start auth. Fix: `chown -R 10000:10000 /opt/data/google_creds`.
2. **Headless OAuth callback** (`localhost:8000/oauth2callback`, callback server inside the container, port unpublished) needs a bridge: a temporary in-container TCP forwarder (`0.0.0.0:8765 → 127.0.0.1:8000`) + laptop SSH tunnel `-L 8000:172.16.1.2:8765`. Removed after consent.
3. Token persists at `/opt/data/google_creds/` (bind-mounted → survives restarts). `python3` not on container PATH (use `/opt/hermes/.venv/bin/python3`); background via `docker exec -d`. `hermes mcp add` prompts to enable tools → pipe `printf 'Y\n'`.

**Open / next:**
- **7-day token expiry:** app is in OAuth "testing" mode → refresh token expires weekly. Hughie to click **Publish app** on the consent screen to make it permanent. Re-auth runbook in the reference file if it lapses.
- Still pending from 2026-06-19 OpenRouter switch: rotate exposed secrets (NVIDIA keys, VPS root password) + add SSH key.

**Artifacts:** live MCP config on VPS (`config.yaml` server `google-workspace`, wrapper `/opt/data/google-workspace-mcp.sh`); new `references/gmail-hermes-setup.md`.

**Owner:** Hughie

---

## 2026-06-19 — /level-up Method spec: Missed-Call Audit research bot (Hermes skill)

**Decision:** Ship `missed-call-audit` as a **Hermes skill** (on the VPS, triggered from Telegram) that automates the research + drafting of the Free Missed-Call Audit attraction offer. Autonomy **L2** — Hermes scrapes public data, computes the dollar-loss, and drafts the audit one-pager with evidence; Hughie reviews, adds the 3 test-call results, records the Loom, and sends.

**Method spec (3Ms / `/level-up`):**
1. *Constraint:* ~15 min of manual research per prospect throttles audit volume — and audits-sent is the top of the only client-acquisition funnel (priority #2, and the "audit SMBs" front of the north-star loop).
2. *EAD:* **Automate.** Not eliminate (the custom $-number is the entire Hormozi mechanism); not delegate (solo). 60/30/10: ~60% deterministic (GBP scrape, competitor benchmark, review-text scan, $-loss formula), ~30% AI-assisted (drafting findings in voice), ~10% manual & retained by Hughie (the 3 phone test-calls — Hermes has no telephony — and the face-cam Loom).
3. *Process map:* **Trigger** = Hughie gives a business name/suburb (or GBP URL) to @BaoBei09bot. **Sources** = GBP, website, top-2 local competitors, review corpus. **Transform** = scrape → compute weekly/monthly $-loss → fill template. **Decision point** = evidence-gating (write a finding only with real evidence, else `<<NEEDS: …>>`; never fabricate). **Destination** = drafted `<<slug>>-audit.md` back in Telegram → Hughie finishes → `/make-pdf` → Loom → send → log to `outreach/leads.md`.
4. *Autonomy:* **L2 — Drafted.** L3 (auto-send) rejected: sending unreviewed audits risks fabricated findings reaching prospects. Bike Method Phase 1 (review every output).
5. *KPI:* Bucket = **More customers.** Metric = research time per audit (~15 min → <5 min of Hughie's time) + audits-sent/week.

**Machine:** AI-assisted Hermes skill (Boring-is-Beautiful: mostly deterministic, one drafting pass, no sub-agent). Self-contained — embeds the audit template, the $-loss formula + benchmarks, evidence-gating, and the anti-fabrication rules. Source-of-truth copy in repo; deployed to VPS.

**Boundaries:** Hermes cannot make the 3 phone test-calls (no telephony) — it leaves placeholders. Current Google scope is Gmail+Calendar only (no Sheets/Drive), which this skill doesn't need.

**Deferred** (future `/level-up` runs): auto-log the prospect into `outreach/leads.md` + set a Calendar follow-up (ties into the proposed lead follow-up engine); pull live AU benchmark figures instead of the static ones; auto-record/host the Loom.

**Artifacts:** `agents/hermes/skills/missed-call-audit/SKILL.md` (repo source) + deployed to `/opt/data/skills/missed-call-audit/SKILL.md` on the VPS (Hermes shows it `enabled`).

**Owner:** Hughie

> Adapted from The Three Ms of AI™ © 2026 Nate Herk.


## 2026-06-21 — Onboard GHL clients via Snapshot + API, not Playwright

**Decision:** Provision each new client's GHL sub-account by cloning a saved "Speed-to-Lead v1" Snapshot via the v2 API (`agents/onboarder/clone_client.py`), then swapping per-client custom values. Build the template once in the UI; never script the UI per client.

**Why:** Snapshots are GHL's native "build-once, clone-per-client" mechanism — stable, fast, scriptable. Playwright-per-client is brittle (breaks on every UI change, fights 2FA, slow to debug) and re-does work the platform already does for free. Fits the "one well-built agent beats five manual workflows" rule.

**What stays manual (API can't):** phone-number provisioning + AU A2P/compliance, and final go-live approval. Snapshots also don't carry phone numbers, sending domains, or A2P registration — those are per-location.

**Open risk:** snapshot-assign-on-create (`snapshotId` on `POST /locations/`) is flagged TODO-VERIFY in code — may be gated to SaaS-mode agencies, or need a separate "load snapshot into location" call. Verify on one throwaway sub-account before relying on it.

**Auth:** agency-level Private Integration token (`pit-...`). Company ID `WBcLFKbpX2Dh0Kvvix0l` retrieved via `clone_client.py --check`. Token was exposed in chat during setup — rotate before going live.

**Alternatives considered:**
- Playwright per client → brittle, slow, rejected.
- Fully custom FastAPI/Twilio build (no GHL) → the long-term moat, but slower to client #1; GHL validates first.

**Owner:** Hughie

---

## 2026-06-21 — Connect client numbers via AU Conditional Call Forwarding (GSM codes), not porting or US codes

**Decision:** Wire each client's existing business number into the GHL missed-call→AI-text-back flow using **Conditional Call Forwarding (CCF)** — divert on no-answer/busy/unreachable to a GHL AU mobile number. Use the **GSM standard codes** (`*61*`, `*67*`, `*62*`), which work on every AU carrier (Telstra/Optus/Vodafone + MVNOs). No number porting. SOP + onboarding email at `references/ccf-setup-au.md`.

**Why:** CCF keeps the client's number, lets their phone ring normally first, and only hands off on a miss — lowest-friction, no porting risk. AU is all-GSM so one code set covers every carrier (unlike the US, which needs carrier-specific codes). This is also the concrete edge over LeadSaver, which only catches Google-listing calls; CCF on the client's own mobile catches *every* missed call (referrals, repeats, van signage).

**Key gotcha (verify per client):** carrier voicemail/MessageBank competes with the divert. If voicemail picks up before the no-answer divert fires, nothing forwards. Fix: set divert timer short (`*61*[N]**20#`) or disable carrier voicemail. Test every go-live.

**Also locked:** first text-back is a STATIC instant SMS (speed + reliability); Conversation AI (stable, non-BETA) handles the reply/qualify/book — not the first message.

**Alternatives considered:**
- US carrier codes from the original Gemini playbook → wrong country, don't work in AU. Rejected.
- Number porting → slow, scary, breaks things; unnecessary with CCF.
- AI-generated first text → adds latency + hallucination risk on the one message that must always send. Rejected.

**Owner:** Hughie

---

## 2026-06-22 — 🔒 LOCKED: Build own self-hosted platform; GHL demoted to fallback (supersedes 2026-06-21 GHL onboarding)

**Status:** LOCKED.

**Decision:** Build and ship Hughie's **own self-hosted speed-to-lead platform** on the existing `product/speed-to-lead-demo/` engine (FastAPI + Twilio + Claude + SQLite, on the Hostinger VPS), and make it **configurable by describing workflows to an AI**. **GHL is demoted to a fallback** — used only to land client #1 fast *if* a client says yes before the own-platform path is client-ready. The own platform is the primary build. Source-of-truth plan: `product/speed-to-lead-demo/OWN-PLATFORM-PLAN.md`.

**Why:** Three driving reasons — (1) kill GHL's ~$297/mo subscription floor (own stack costs only Twilio + LLM *usage*); (2) own the client relationship end-to-end, signups into Hughie's own system, no third-party app dependency; (3) build/edit each client's workflow by *talking to an AI* — a capability GHL structurally cannot offer, and the real moat. Decisive enabler: the audit (2026-06-22) found the core is **already ~80% built** — `workflow.py` runs qualify→triage→book/escalate with the no-quote guardrail already enforced (line 123), and `app.py` already does missed-call→text-back via Twilio (the exact thing the GHL build got stuck on in `draft`). So this is **not** a from-scratch rebuild that risks the "fork before client #1" trap — it extends shipped, working code. What would change this: a client signs and needs delivery *now* before Phases 1-3 are ready → use the GHL fallback for that one, migrate later.

**Honest cost caveat:** "no external fees" is not literally achievable — telephony (Twilio) and the LLM API are irreducible usage costs. What dies is the subscription floor + commodity-reseller positioning.

**The build (phases in the plan doc):**
1. Externalize workflow into per-tenant config (keystone refactor — unlocks multi-tenancy + AI editing).
2. AI workflow-builder — describe in English → AI rewrites tenant config → validate → hot-reload. ⭐ the moat.
3. Multi-tenant routing + owner dashboard (replaces GHL's app).
4. Self-serve signup that provisions a tenant.

**Alternatives considered:**
- Stay on GHL as primary → recurring platform tax + commodity moat + the build kept getting stuck (draft/publish/token friction); rejected as primary, kept as fallback.
- Full rebuild of every GHL feature before a client → the decision-paralysis trap flagged 2026-06-17; avoided by building only the differentiated slice on the existing engine and serving one real client.

**Supersedes:** 2026-06-21 "Onboard GHL clients via Snapshot + API" and the GHL-primary stance — those are now the fallback path, not the main one.

**Owner:** Hughie

---

## 2026-06-23 — 🏁 MILESTONE: own platform v1 feature-complete (Phases 0–3 shipped)

**Status:** Milestone log. Built in one session on `product/speed-to-lead-demo/`. Plan + status: `product/speed-to-lead-demo/OWN-PLATFORM-PLAN.md`.

**What shipped (all verified, mostly against the live model):**
- **Phase 1 — config-driven tenants.** Per-client config (`tenants/<id>.json`) renders the engine prompt; `dave` stays byte-identical. `tenants.py` loads/validates.
- **Phase 2 — AI workflow-builder + trade-neutral engine.** `build_tenant.py`: describe a business in plain English → Claude writes a full validated tenant config (identity, trade-specific triage/examples, quoting policy). All trade-specific content moved out of the shared prompt into config (sentinels in `workflow.py`), so a locksmith no longer talks like an electrician. Per-tenant `quoting_policy` (never/ranges/full) with a high-salience override (single clause-swap was insufficient — found via smoke test). New outcomes `callback` + `not_a_job`.
- **Phase 3a — multi-tenant telephony.** Inbound routes by `To` number → tenant (`tenants.find_by_number`); engine runs per-tenant (`run_turn(system=…)`, cached); store keyed by `(tenant_id, phone)`; `provision_number.py` assigns a number + wires webhooks.
- **Phase 3b — Google Calendar booking.** `connect_calendar.py` (one-time OAuth → per-tenant refresh token); engine returns ISO `booking_start`/`booking_end`; `app.py` creates the event (fail-open, `gcal.py`). Bookings are forced forward in time by both prompt rule and a deterministic `_roll_to_future` guard (never books the past).
- **Phase 3c — owner dashboard.** Read-only token-gated console at `/dashboard`: tenants + counts → per-tenant pipeline grouped by stage → conversation transcript. Server-rendered, XSS-safe.

**Honest state / what's NOT done:**
- The irreducible **manual/live steps** (need real creds, cost money, regulatory): buy Twilio number + **AU A2P SMS registration**; create Google OAuth client + run `connect_calendar.py` per client.
- **Phase 4 (self-serve signup)** not built.
- Dashboard auth is a single shared `DASHBOARD_TOKEN` — harden to per-client logins before any client-facing access.
- Minor refinements logged: `full` quoting needs a per-tenant price list; callback alert fires after collecting a name (could be immediate).
- **Deploy debt:** new deps (`google-api-python-client`, `google-auth`, `google-auth-oauthlib`, `tzdata`) → `pip install -r requirements.txt` on the VPS; set `DASHBOARD_TOKEN`; new tenant configs are live SMS state (DB auto-migrates `conversations` to `(tenant_id, phone)`).

**Why log as a milestone:** large surface shipped in one session; this is the checkpoint to resume from and the basis for the next decision (Phase 4 vs deploy-and-land-client-#1).

**Owner:** Hughie

---

## 2026-06-23 — Client logins (operator-provisioned); supersedes "client logs into nothing"

**Decision:** Clients get their **own login** to a tenant-scoped dashboard. Signup is **operator-provisioned**, not self-serve: when a client agrees, Hughie builds + customizes their tenant (`build_tenant.py` → `provision_number.py` → `connect_calendar.py`), then runs `create_account.py --tenant <id> --username <u>` to mint credentials and hands over the username + password. The client logs in at `/login` and sees ONLY their own leads. **Public self-serve signup + payment is deferred** (Phase 4b) — not needed for client #1–N. This supersedes the 2026-05-25 managed-service stance of "client sees one invoice, logs into nothing."

**Why:** Letting a client see their own lead inbox / pipeline / booked jobs makes the ROI visible, which is a retention and upsell asset (and a live sales proof for the next prospect). Operator-provisioned (vs self-serve) avoids building a public signup + billing flow before there's volume to justify it — Hughie controls account creation, which is fine at this stage and keeps the build small. What would change this: enough inbound that manual account creation is a bottleneck → build 4b (self-serve + Stripe).

**Auth model:** signed session cookie (HMAC via `SECRET_KEY`); two roles — admin (Hughie, sees every tenant, can also `?key=DASHBOARD_TOKEN`) and tenant (a client, hard-scoped to their own `tenant_id`, 403 on any other). Client passwords are pbkdf2-hashed in `data/accounts.json` (gitignored). Verified: client blocked from other tenants, logout clears, admin sees all.

**Security fix (same day):** tenant configs (`tenants/*.json`) hold per-client secrets (Google refresh token, numbers) and are now **gitignored** (with a committed `tenants/example.json` template); they live on the VPS as per-deployment data, never committed. No secrets were ever tracked. Before going client-facing: set a strong random `SECRET_KEY`, serve over HTTPS only, and consider rotating tokens that appeared in chat during setup.

**Alternatives considered:**
- *Keep "logs into nothing" (operator-only dashboard)* — simpler, but the client never sees their ROI; weaker retention and no self-serve proof. Rejected now that the dashboard exists.
- *Public self-serve signup now* — over-build before volume; needs billing + abuse handling. Deferred to 4b.
- *Secrets in tenant config, committed* — leaks Google tokens; rejected. Secrets stay in gitignored files on the VPS.

**Artifacts:** `accounts.py`, `create_account.py`, `/login`+`/logout`+scoped `/dashboard` in `app.py`, `.gitignore` (tenants), `tenants/example.json`.

**Owner:** Hughie

---

## 2026-06-23 — Speed-to-lead demo proven END-TO-END on a live AU number

**Decision:** The first fully-wired, live demo of the speed-to-lead product is running on a real AU Twilio number (`+61468089224`) against a demo tenant (`rapidflow-plumbing` — a fictional Wollongong plumbing business, "RapidFlow Plumbing & Gas"). Verified end-to-end with **real Conditional Call Forwarding**: missed call → carrier forwards to Twilio → AI greeting → instant text-back to the caller → AI qualify/book → owner-alert SMS. Demo to prospects via the Twilio number directly; CCF stays a per-client onboarding step.

**Verified against Twilio logs (2026-06-23):**
- Direct call + direct SMS to the number → AI flow runs, text-back delivered.
- Real CCF: a forwarding phone diverted an unanswered call to Twilio → text-back delivered to the **original caller** (correct `From` routing, no loop).

**Key findings:**
- **amaysim (Optus MVNO) does NOT complete forwarded calls.** The divert activates (immediate, no ring) but the leg never reaches Twilio. Worked perfectly on a different carrier. → Carrier limitation, not a product bug. CCF belongs to per-client onboarding on the client's (typically Telstra/Optus postpaid) line.
- **App now sends outbound SMS from the AU number.** It was sending from a leftover US number (`+19129785856`) via the VPS `.env` `TWILIO_NUMBER`; that would have broken reply routing (replies must come back to the tenant's own number). Fixed.
- **US test number released** (de-activated → deleted): stops billing, useless for an AU trades business.
- **New `voice_textback_only` tenant flag.** For CCF safety-net tenants, the Twilio voice handler must NOT dial the owner back (the caller already missed them) — it greets + texts back only, preventing a forward→dial-back loop (`ccf-setup-au.md` gotcha #2). Default `false` preserves the ring-owner behaviour for other tenants.
- **Regulatory bundle:** using an Individual bundle for now (Business bundle needs a website); switch to Business under the entity before the first paying client.

**Deploy note (cost ~1 cycle):** tenants are baked into the image (only `./data` is a volume). New/edited tenants need a `docker cp` into the running container (live, ephemeral) **and** an image rebuild (`docker compose up -d --build app`) to persist. `docker restart` / `--force-recreate` alone **reverts** cp'd changes and does **not** reload `.env`.

**Artifacts:** `tenants/rapidflow-plumbing.json`, `voice_textback_only` branch in `app.py` `/twilio/voice`, VPS `/opt/speed-to-lead` rebuilt + redeployed.

**Owner:** Hughie

---

## 2026-06-24 — Self-serve calendar connect + conversation-engine fixes shipped to live prod

**Decision:** Clients can now connect their Google Calendar themselves from their dashboard (a "Connect Google Calendar" button → web OAuth → back to "Connected ✓"), instead of Hughie running `connect_calendar.py` per client. Also fixed three conversation-engine defects found in a live RapidFlow test and shipped everything to the production VPS.

**What shipped (live on `https://stl.187-77-133-39.sslip.io`):**
- **Self-serve calendar OAuth.** New web-flow helpers in `gcal.py` (`is_configured`, `authorization_url`, `exchange_code`), `tenants.save_google_calendar`, a status banner + two routes (`/dashboard/{id}/calendar/connect`, `/oauth/google/callback`) in `app.py`. State is an HMAC-signed, 10-min, tenant-scoped capability reusing the existing `_sign`/`_unsign`. PKCE disabled (confidential web client) — required, else `invalid_grant: Missing code verifier`.
- **Phone-number bug.** Engine never actually received the caller's number, so it kept asking for it. Now injected into the per-turn context note in `app.py` + a hard rule in the prompt.
- **Address gap.** A "booked" job had no street address. Added `address` to the `Qualified` structured output and required it before booking; calendar event title/description now carry address + customer number.
- **Booking railguard.** "Just book it" on a quote-first job used to deflect to a phone callback (so `booking_start` was never set → no calendar event). Now confirms a window and sets `booking_start/end`.
- **`load_dotenv` ordering fix** in `app.py` (gcal read `GOOGLE_CLIENT_ID` at import before `.env` loaded — broke local dev, incl. the CLI booking path).

**Model decision:** Production stays on **`claude-haiku-4-5`** ($1/$5 per Mtok). The defects were prompt/wiring, not capability. If post-fix booking date-math or quote-vs-book judgment still flakes, bump to **`claude-sonnet-4-6`** ($3/$15) — a one-line change in `workflow.py:25`. Cost is negligible either way (cents/conversation vs a multi-hundred-dollar job); don't use Opus (overkill, slower for SMS).

**Caveats:**
- **Google OAuth app is in "Testing" mode** — only added test-user Gmails can connect, tokens expire after 7 days. Must move to "Production" (triggers Google verification review for the `calendar.events` scope, can take days) **before** onboarding a paying client who isn't a test user.
- **Client secret (`GOCSPX-…`) was pasted in chat** during setup — consider rotating before first paying client.
- Tested tenant must have its calendar connected for a booking to actually create an event.

**Deploy:** 4 files (`app.py`, `gcal.py`, `tenants.py`, `workflow.py`) scp'd to `/opt/speed-to-lead`; `GOOGLE_CLIENT_ID`/`SECRET` appended to VPS `.env`; `docker compose up -d --build` (pip layer cached). Verified live: `/health` ok, oauth routes present, `gcal.is_configured: True`, `address` field live, prod redirect URI correct. **Rollback:** prior files backed up to `/opt/speed-to-lead/.bak/20260624-102311/`.

**Artifacts:** `gcal.py`, `tenants.py`, `app.py`, `workflow.py`, `.env.example` (Google web-client docs); VPS `/opt/speed-to-lead` rebuilt + redeployed.

**Owner:** Hughie

---

## 2026-06-24 — Conversation engine bumped Haiku 4.5 → Sonnet 4.6 (executes the 2026-06-24 conditional bump)

**Decision:** Switch the Twilio conversation engine model from `claude-haiku-4-5` to `claude-sonnet-4-6` — one line, `workflow.py:25`. This executes the conditional upgrade path flagged in the same-day calendar/engine-fixes entry ("If post-fix booking date-math or quote-vs-book judgment still flakes, bump to `claude-sonnet-4-6`"). `build_tenant.py` (one-off tenant-config generator) stays on Haiku — not on the live response path.

**Why:** Hughie's call to run the higher-capability model on the lead-facing replies. Verified with the full `smoke_test.py` run on Sonnet — all five scenarios route correctly (bookable → windows + address, emergency → instant escalation, callback → `notify_kind=callback`, not-a-job → closed with no owner alert, quoting never vs ranges behaves per policy). Replies are noticeably warmer/sharper than Haiku.

**Trade-off:** Sonnet is $3/$15 per Mtok vs Haiku's $1/$5 (~3× input, ~3× output) plus slightly higher latency — both negligible at cents/conversation against multi-hundred-dollar jobs, and well inside the ~$440/mo gross margin in the pricing-ops unit economics. Opus stayed ruled out (overkill + slower for SMS).

**Caveat:** The unit-economics line in the 2026-05-25 pricing decision still cites "Haiku 4.5, ~$0.04/conversation" — now stale; per-conversation API cost roughly triples (still ~$6/mo per client at ~50 leads, immaterial).

**Affects:** `product/speed-to-lead-demo/workflow.py:25`. **Deployed live 2026-06-24** to the VPS `/opt/speed-to-lead`: old file backed up to `.bak/20260624-180610/`, `workflow.py` scp'd up, `docker compose up -d --build` (image rebuilt, `speed-to-lead-app-1` recreated). Verified — running container shows `claude-sonnet-4-6` on line 25, `/health` 200 on `https://stl.187-77-133-39.sslip.io`, clean startup logs. Rollback: restore from `.bak/20260624-180610/workflow.py` + rebuild.

**Owner:** Hughie

---

## 2026-06-25 — Eval-gated prompt tuning: majority-vote gate + precision/triage/safety fixes

**Decision:** Adopt a majority-vote-over-N eval harness (`evals.py`) as the quality gate for the conversation engine, and ship a set of *measured* changes through it: engine `temperature=0.4`; a "don't invent / don't guess" accuracy rule; earlier triage + bookable decisiveness; sharper quote follow-up (ask if they've seen the quote, don't re-send); per-tenant `emergency_safety` guidance; rapidflow opener no longer self-discloses as AI.

**Why:** A single-run eval was too noisy to trust (same HEAD scored 90% then 70%). Majority-vote over N (parallelised, ~2 min at N=8) separates real failures from sampling noise and gates on robust safety (each safety scenario ≥80% of runs) + overall ≥90%. Measuring caught two things eyeballing would have missed: (1) brevity-forcing prompt edits *dropped required steps* (quote photo, rental landlord note) — reverted; replies were already tight (~1.2 lines), so brevity was the wrong target; (2) the engine occasionally gave operational emergency advice ("switch off the power") — fixed trade-aware so an electrician never tells someone to touch a faulty board, while a plumber can still say "turn off the water at the mains".

**Result:** Gate PASS at N=8 — safety 10/10 robust, overall 19/20 (95%), precision 1.1 lines / 193 chars / 92% one-question. B1 + F3 fixed solidly; B3 ("downlight swap, no details") remains borderline (~3/8 — model asks two relevant questions) and is flagged advisory.

**Alternatives considered:**
- Apply prompt edits and eyeball the demo (fast path) → rejected; would have shipped the dropped-step + emergency-advice regressions invisibly.
- Hardcode a no-power-switching rule in the shared prompt → rejected; breaks plumbers. Used the per-tenant `<<emergency_safety>>` sentinel instead.

**Affects:** `product/speed-to-lead-demo/workflow.py`, `app.py` (idempotency + `/health/deep` + ROI report route), `store.py` (`mark_seen` + `report_counts` + `processed_events` table), `report.py` (new), `evals.py` (majority-vote + `--runs`/`--concurrency`), `tenants/{dave,rapidflow-plumbing,lockedout-locksmiths,example}.json` (new `emergency_safety`).

**Deployed live 2026-06-26** to VPS `/opt/speed-to-lead`: backup at `.bak/20260626-001331/` (app.py, store.py, workflow.py, tenants/, .env.bak); scp'd `workflow.py app.py store.py report.py canary.py`; patched `tenants/{dave,rapidflow-plumbing,example}.json` **in place** (added `emergency_safety`, updated rapidflow opener) to preserve VPS secrets — `lockedout` is not on the VPS; appended `CANARY_TOKEN` to `.env` to gate `/health/deep`; `docker compose up -d --build`. Verified: `/health` 200, `/health/deep` `{db:ok,engine:ok}`, 403 without token, both tenants load + render `emergency_safety`, `processed_events` table present, clean startup logs. **Rollback:** restore from `.bak/20260626-001331/` + rebuild.

**Follow-ups:** B3 triage-field + X2 rental-landlord note are advisory-flaky; lockedout's "are you a bot?" reply claims to be human ("I'm Mick, real person") — contradicts the shared "never claim to be human" rule, worth a separate fix.

**Owner:** Hughie

---

## 2026-06-26 — Pricing & go-to-market: free pilot → $300/mo, performance-based deferred

**Decision:** Land client #1 with a **free pilot first** (prove real work + conversion on a live line), then convert to a flat **$300/mo** retainer. **Performance-based pricing** (per recovered booking) is deferred — revisit only after the $300 model has proven conversion with at least one client. Reserve premium tiers ($1k+) for multi-van / higher-ticket firms later; not the wedge.

**Why:** Came out of the `/roast` council (verdict: RESHAPE). The earlier $2k–$4k/mo target was demolished by the unit-economics math (a solo sparky at ~$350/job doesn't have the call volume to clear a 3x value ratio) and by live AU competitor pricing — Leva $199, Lana $300, Sophiie $300/mo. $300 sits dead-on the established market rate, so it's a price tradies already accept and won't anchor against. Free-first kills the two biggest objections at once (no-clients-yet trust gap + "prove I'm actually losing money") and produces the one asset that makes every later sale close on math: a real recovered-dollar number + testimonial. Performance-based is the *right* long-term model (fee can never exceed value delivered) but needs a proven conversion baseline first — you can't price per booking until you know your booking rate.

**What would change my mind:** once the free pilot yields a hard recovered-$/mo figure and a repeatable booking rate, move to performance-based or raise the floor. If conversion proves the value is well above $300, raise it; if a multi-van firm bites, that's the $1k+ tier.

**Alternatives considered:**
- $500–900/mo entry (council's suggested floor) → rejected; $300 matches the proven AU market rate and lowers the barrier to client #1 in the 5-week window.
- Performance-based from day one → rejected; no conversion baseline yet to price against.
- Charge from day one (no free pilot) → rejected; no case study + no-client trust gap makes a cold paid close in 5 weeks unlikely.

**Owner:** Hughie

---

## 2026-07-03 — Price corrected to $99/mo (supersedes 2026-06-26 $300)

**Decision:** The monthly price is **$99/mo**, not $300. Everything else from the 2026-06-26 entry stands: **free pilot first** to prove work + conversion, then convert to $99/mo; **performance-based deferred** until conversion is proven. $99 is the number already quoted by the live product ("LeadResponder, from $99/month, no lock-in" in the demo-call bot), so this also reconciles the code and the plan to one figure.

**Why:** As a no-name solo founder with zero case studies, price is a barrier to client #1, not a profit lever yet. $99 undercuts the AU field (Leva $199, Lana/Sophiie ~$300) and removes "too expensive / unproven" as an objection entirely — the goal this quarter is a signed client + a testimonial, not margin. It's also what the demo bot already says, so a prospect who takes the 20-second demo call and then talks to Hughie hears one consistent number. Raise later once there's a proven recovered-$ result (the price-raise is the reward for proof).

**What would change my mind:** once the free pilot produces a hard recovered-$/mo figure, revisit — raise the floor or move to performance-based (per recovered booking). A multi-van / higher-ticket firm is still a separate, higher tier.

**Affects:** demo pitch in `product/speed-to-lead-demo/voice_server.py` (`_demo_prompt`, already says $99) — now the canonical price. Supersedes the $300 figure in the 2026-06-26 entry.

**Owner:** Hughie

---

## 2026-06-26 — Front door: SMS text-back → instant AI voice callback (modifies 2026-05-22 channel)

**Decision:** Flip the speed-to-lead first touch from **SMS missed-call-text-back** to an **instant AI voice callback**. On a missed call the system rings the caller straight back with a live AI voice agent; **SMS text-back becomes the fallback** when the callback isn't answered or hits voicemail. Voice is **ElevenLabs**; built **fully in-house** — Twilio Media Streams → Deepgram (streaming STT) → the existing Claude brain → ElevenLabs (streaming TTS). Modifies (does not supersede) the channel element of the 2026-05-22 electrician pivot: missed-call-text-back is now the safety net, not the headline. Everything else from that decision stands (trades/electricians, build-before-sell, named-human persona with honest AI disclosure, fail-open, single VPS).

**Why:** A human-sounding callback ~30s after a missed call beats a text on the one axis that wins emergency-trade jobs — the caller is still in buying-mode and the first real voice to reach them takes the job. In Hormozi's Value Equation (*$100M Offers*) it crushes two levers at once: **time delay** (instant) and **effort/sacrifice** (the caller just answers a ringing phone — no reading, no typing). Because the lead rang us first, an instant callback is a *returned missed call*, not cold outbound — it sidesteps AU Do Not Call / telemarketing exposure that would kill prospecting calls, and the existing "always disclose you're an AI + offer a human" rule carries straight over. The existing `workflow.py` trade brain (triage, two-window booking, emergency handling) is reused verbatim — only the I/O contract changes from one-shot structured output to streaming text + tool calls. COGS rises ~5–10× vs SMS (~$0.30–0.60 for a 3-min call, ElevenLabs the dominant layer) but stays trivial against a caught job ($150–2,000+), and buys materially higher conversion.

**What would change my mind:** the live risk is **latency/barge-in** on the raw media loop. If tuning the in-house pipeline eats too much time, fall back to **Twilio ConversationRelay** — it hands the STT/TTS plumbing to Twilio while still keeping the Claude brain *and* an ElevenLabs voice; the only thing lost is "full in-house." Also revisit if a tradie's customers turn out to prefer text (then keep SMS primary, voice opt-in).

**Alternatives considered:**
- *Voice-only, retire SMS* → rejected; no fallback when the caller can't take a call right then = dropped lead.
- *Keep SMS primary, voice opt-in* → rejected for the wedge; voice is the differentiator, lead with it.
- *ElevenLabs Agents Platform / Vapi / Retell (managed)* → faster to live, but re-authors the brain into their config or adds a platform per-minute margin; "full in-house" picked for control + lowest per-minute cost.
- *Twilio ConversationRelay* → strong middle ground (kept as the documented fallback above), but not full in-house.

**Build approach:** `voice_engine.py` (streaming + tool-calling adapter over `system_for(tenant)`; Haiku 4.5 default for low latency) — **shipped + verified**. `voice_server.py` (media bridge) and the `app.py` trigger + no-answer→SMS fallback — **specced, not yet built**. New deps: `deepgram-sdk`, `elevenlabs`. New env: `DEEPGRAM_API_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, public `wss://` tunnel. The media loop's real verification needs live keys + a real phone call.

**Owner:** Hughie

> Value framing per Alex Hormozi's *$100M Offers* (Value Equation).

---

## 2026-06-26 — Voice agent shipped on Deepgram's managed Voice Agent API (pivots the in-house/ElevenLabs build above)

**Decision:** Built the live voice front door on **Deepgram's managed Voice Agent API** (`wss://agent.deepgram.com/v1/agent/converse`), not the in-house Twilio→Deepgram-STT→Claude→ElevenLabs-TTS pipeline the earlier 2026-06-26 entry specced. One WebSocket: Deepgram owns STT (nova-3), turn-taking, barge-in, **Aura-2 TTS** (`aura-2-thalia-en`, replacing ElevenLabs) **and hosts the Claude brain**. Tools (`alert_owner` / `book_job` / `end_call`) run client-side over the same socket and fire through the existing SMS-path modules. Also note: the wiring is **inbound-answer** (AI picks up when the customer dials, via `<Connect><Stream>` on `voice_answer: true` tenants) — not the outbound missed-call callback the prior entry described.

**Why:** Deepgram's managed API takes the two things that were the live risk in the prior plan — latency and barge-in on a raw media loop — off our plate, over a single socket. Far less plumbing than self-hosting STT + streaming TTS + the turn-taking loop. This is essentially the "ConversationRelay-style managed fallback" the prior entry pre-authorised, landed on Deepgram instead of Twilio so we keep one vendor for STT+TTS+brain. The trade brain is reused, not rewritten: `voice_engine.VOICE_MODE` + the `workflow.py` SYSTEM_PROMPT become Deepgram's `think.prompt`, `voice_engine.TOOLS` become its `think.functions`.

**Trade-offs / constraints:** Deepgram hosts the LLM, so the model id is pinned to `claude-sonnet-4-20250514` (their Anthropic enum lags — newer ids are rejected; SMS path is on Sonnet 4.6). The long example exchanges + knowledge file are dropped from the voice prompt to fit Deepgram's prompt cap (`_lean_voice_prompt`). The self-hosted `stream_voice_turn` path (voice_engine.py, Haiku) stays **dormant as the fallback** and is what `evals.py --mode voice` exercises — the prompt is shared, so prompt tuning transfers, but the eval does not exercise the live Deepgram path.

**Status:** Settings schema, Aura-2 greeting audio, and all 3 functions **validated via `/voice/probe` against the live key**. **NOT yet verified on a real call** (FunctionCall round-trip + barge-in + the hosted-LLM first turn are unexercised). Code compiles clean.

**Open issues — both resolved 2026-06-26 (same session):**
1. ~~Blocker: `DEEPGRAM_API_KEY` missing from `product/speed-to-lead-demo/.env`.~~ **Fixed** — copied from the root vault's `Deepgram_API` into the product `.env` (the app's `load_dotenv()` resolves to the product `.env`, never the root). For the live VPS test it must also be in the Docker env.
2. ~~Prompt/wiring mismatch: `VOICE_MODE` framed the call as an outbound callback while the wiring is inbound-answer.~~ **Fixed** — rewrote `voice_engine.VOICE_MODE` to inbound-answer ("the customer rang {business} and you answered… don't say you're ringing them back"). This also removed a contradiction the voice eval was feeding the model (every eval scenario starts with the customer speaking first).

**Also shipped this session (supporting reliability + proof layer):** webhook **idempotency** guards (`store.mark_seen` / `processed_events` table — stops Twilio retries double-texting/double-booking); a **synthetic canary** (`canary.py` + `/health/deep`) that probes DNS→TLS→Caddy→app→Claude→DB and alerts on `@BaoBei09bot`; an **owner ROI report** (`report.py` + `/dashboard/{tenant}/report` — conservative booked-jobs-only $ value, the proof that justifies the invoice); and a **goal-driven auto-fix loop** (`goal_loop.py` + `run_loop.ps1`) that measures the voice eval and lets `claude -p` apply one allowlisted prompt edit per pass until safety-100%/overall-≥90%. Plus trade-brain prompt hardening in `workflow.py` (book sooner, no-invent rule, emergency-safety per tenant).

**Update (live-call debugging, 2026-06-26):** First real calls dropped ~5s in. Two stacked causes: (1) the dialled AU number routed to the **RapidFlow** tenant, which was `voice_textback_only` (the old say-and-text path) — switched it to `voice_answer`. (2) The voice agent then dropped right after the greeting because Deepgram's hosted Anthropic returned **404 not_found for `claude-sonnet-4-20250514`** (still on Deepgram's allowlist but retired upstream) → `THINK_REQUEST_FAILED` → `FAILED_TO_THINK` → socket close → call ends. Fixed by switching `DG_THINK_MODEL` to **`claude-sonnet-4-6`** (current, on Deepgram's allowlist, matches the SMS engine; verified live by injecting Deepgram-TTS speech and confirming an LLM reply + `alert_owner` tool-call with no error). Also added Deepgram `Error`/`Warning` logging + `PYTHONUNBUFFERED=1` so future think failures surface in `docker logs`. **Lesson:** Deepgram's model allowlist ≠ what's actually live upstream — pin to a current id, and a dead think model fails *silently* (clean socket close) unless you log the `Warning`/`Error` events.

**Owner:** Hughie

---

## 2026-06-26 - Voice latency/naturalness tuning + post-call owner summary shipped live

**Decision:** The live Deepgram voice agent now prioritises lower latency and a more natural call close. Current live voice config: Deepgram Flux listen (`flux-general-en`, `version=v2`, `eot_threshold=0.65`, `eager_eot_threshold=0.45`, `eot_timeout_ms=1500`), Anthropic hosted think model `claude-haiku-4-5` at temperature `0.3`, and Deepgram Aura voice `aura-2-hyperion-en`. The server now queues `alert_owner` and `book_job` actions during the call, then sends one consolidated owner SMS/Telegram summary after the call ends. `end_call` waits about 2 seconds after the goodbye, hangs up, then flushes queued owner actions. The Twilio stream also passes `caller` and `call_sid` into `/twilio/voice-stream`, so post-call summaries identify the caller.

**Why:** Immediate Telegram/SMS/calendar work during the live call risks adding latency and makes the conversation feel less natural. The caller should hear only the receptionist flow; the owner should receive one clean handoff after the customer is finished. The model is instructed to ask "Anything else I can help you with?" before closing; if the caller says no, it gives a short warm goodbye and ends the call.

**Verification:** Local product suite passed (`41 passed`). Deployed to VPS `/opt/speed-to-lead` with backups `.bak/20260626-113123/` and `.bak/20260626-113803/`; rebuilt with `docker compose up -d --build app`. Verified public health `https://stl.187-77-133-39.sslip.io/health` = ok, inside-container `/health` = ok, clean startup logs, and live container config shows Flux v2 + Haiku + Aura Hyperion. `/voice/probe` shows `Welcome` + `SettingsApplied` + greeting audio; its `ok:false` remains expected because the probe still looks for an old `Ready` event this Deepgram API version does not send.

**Affects:** `product/speed-to-lead-demo/app.py`, `voice_server.py`, `voice_engine.py`, `tests/test_voice_server.py`, `tests/test_webhook.py`.

**Owner:** Hughie

---

## 2026-06-27 — Voice: Cartesia→Aura revert (Australian voice) + Deepgram handshake pre-connect

**Decision (3 changes, all live on `https://stl.187-77-133-39.sslip.io`):**
1. **Revert TTS Deepgram Cartesia → native Aura.** The 2026-06-26 Cartesia/Katie switch was the wrong call: Katie was **en-US** (lost the Australian accent) **and** added a separate TTS provider hop on top of the ~800ms Deepgram socket connect. Aura is Deepgram-native (no extra hop). `DEEPGRAM_TTS_PROVIDER` cartesia→deepgram in the VPS `.env`.
2. **Female Australian voice:** `DEEPGRAM_VOICE=aura-2-theia-en` (was unset → code default `aura-2-hyperion-en`, male). Verified it resolves via `/voice/probe` (SettingsApplied, no Error). The code default stays `hyperion` so `test_voice_agent_defaults…` still asserts it.
3. **Handshake pre-connect (option b).** Open the Deepgram WebSocket during Twilio's ring (fired from `app.py:twilio_voice` at webhook time, keyed by `CallSid`) and reuse it when the caller's media arrives — hides the cross-ocean handshake (the box is in Brazil) behind the ring. **Settings is NOT sent on the pre-connection**, only the bare socket, so the greeting still speaks into a live bridge (sending Settings early would speak the greeting into a socket with no caller yet and lose it). Env kill-switch `VOICE_PRECONNECT=0`; any failure silently falls back to a fresh open on the stream = today's behaviour.

**Why:** Hughie's live ear caught that the post-Cartesia voice felt slower and lost its accent. Confirmed on the box: `dg_connect_ms≈791`, `first_agent_audio_ms≈2001`, dominated by the per-call Deepgram socket connect (not TTS). Aura removes the extra hop and restores the accent in one move; the pre-connect targets the handshake itself. The full-open-early + buffer-greeting version (option a) was rejected: it can't be tested without a real call (the synthetic `voice_stress.py` harness connects to Deepgram *directly*, bypassing the Twilio media-stream path) and the greeting-timing logic is exactly the kind of subtle thing that breaks a live demo.

**Honest verification state:**
- Unit-tested the coordination logic (3 new tests: preconnect-hit reuses the warm socket with `dg_connect_ms=0`; preconnect-failure falls back to fresh; kill-switch opens fresh) — **8/8 pass** in-container. Plus `/health` ok, probe clean, startup clean.
- **NOT verified end-to-end:** neither the probe nor `voice_stress.py` exercises the media-stream path, so the actual latency win + no-call-drop is confirmed only by a real phone call. `docker logs speed-to-lead-app-1 | grep "voice latency"` will show `preconnect=hit|miss` on real calls — a high hit rate = the win landed. If a real call regresses, `VOICE_PRECONNECT=0` + recreate kills it instantly with no redeploy.

**Trade-off noted:** on the rare race where media arrives fast AND the Deepgram connect is pathologically slow that call, the stream waits ≤`PRECONNECT_WAIT_S` (0.5s) then opens fresh — up to ~0.5s worse than today on that one call, never a broken call. Tunable via env.

**Alternatives considered:**
- *Option a (pre-open + send Settings early, buffer the greeting)* — bigger latency win but untestable blind and carries the greeting-loss landmine; rejected for a live demo that just regressed.
- *Leave latency, only do the voice revert* — Hughie explicitly asked for the pre-connect; built it with the safety contract instead.
- *Keep Cartesia* — rejected; lost the accent and added a hop for no benefit over native Aura.

**Affects:** `product/speed-to-lead-demo/voice_server.py` (preconnect registry + `_take_or_open_dg` + `_open_dg_authed`/`_safe_close`/`_reap_preconnect`; `voice_stream` now take-or-open then send Settings; latency log gains `preconnect=`), `app.py` (fires `preconnect_call` in the `voice_answer` webhook branch), `tests/test_voice_server.py` (3 new tests + the defaults test made env-independent). VPS `.env`: `DEEPGRAM_TTS_PROVIDER=deepgram`, `DEEPGRAM_VOICE=aura-2-theia-en`, `VOICE_DEBUG_EVENTS=0`, `VOICE_PRECONNECT=1`. Owner-phone routing already `+61402129328` via `ELECTRICIAN_MOBILE` (the `dave` tenant has no `owner_mobile` override) — no change. Deploy: scp `voice_server.py`/`app.py` → `docker compose up -d --build app`; pre-existing files backed up to `/opt/speed-to-lead/.bak/preconnect/`. `VOICE_DEBUG_EVENTS=1` (left on from last session's debugging) turned off.

**Owner:** Hughie

---

## 2026-06-27 — Client intake: crown-st-auto (automotive — first non-electrician vertical)

**Decision:** Onboard John's automotive repair shop (220 Crown St, West Wollongong) as client `crown-st-auto`. Repoint the existing Twilio number **224** (currently the `dave` electrician tenant) to this client; **retire dave.** "Port" = reconfigure the on-platform number's webhook/tenant, **not** a carrier port — 224 is already provisioned, so no AU regulatory paperwork and a config-only (same-day-capable) cutover. Intake status: **intake-pending-tbds.**

**Why:** dave was a demo/placeholder electrician tenant; John's auto shop is the real first non-electrician client and a deliberate vertical-generalisation test for the intake template (NSW electrical licence → NSW motor vehicle repairer's licence; electrical job types → mechanical services). Repointing 224 is the simplest path — no new number, no port wait. The "open 24/7" instruction was resolved with Hughie to mean *the AI answers round the clock so no call is missed; the workshop + owner work day hours; off-hours/breakdown callers get a detailed message and a first-thing-AM callback* — so the prompt's after-hours section is correct as written.

**Build-blockers captured in `clients/crown-st-auto/intake.md`:** (1) full static rate card — prompt has only 2 example prices + a `[Insert your actual static rate prices here]` placeholder; (2) NSW motor vehicle repairer's licence confirmation (compliance gate); (3) calendar system + OAuth account; (4) the 224 webhook/tenant repoint (Hughie, manual — no API). Voice samples still TBD → tone-tuning risk during babysitting.

**Alternatives considered:** issue a new Twilio number for the auto shop (rejected — 224 is free once dave retires, no need for a second live number); keep dave live and add the auto shop on a separate number (rejected — dave is a placeholder, not a paying client). Real AU carrier port of John's existing shop number (rejected for v1 — 224 is already on-platform; revisit only if John insists customers must dial his long-standing advertised digits).

**Owner:** Hughie

---

## 2026-06-27 — Global voice-agent persona name: Syanna (all clients)

**Decision:** The live voice agent's persona is named **Syanna** on every tenant, regardless of vertical or client. Standing product default — not a per-client choice.

**Why:** Hughie wants one consistent AI identity across the whole book — simpler branding, one voice customers recognise, and it removes a naming decision from every intake. It also cleanly decouples the **AI persona (Syanna, front-desk)** from the **human business owner (per-client — John here)**: Syanna deflects technical work and exact pricing to the owner / "head mechanic," who is a separate named human.

**Affects:** every client's deployed voice system prompt (introduce as Syanna); the intake template §2 (persona name is now a fixed default, not a per-client question). crown-st-auto ships as Syanna.

**Alternatives considered:** per-client named persona (the original v1 default, e.g. "Dave from Dave's Electrical") — rejected for one standing identity; unnamed front-desk — rejected, Hughie wants a name.

**Owner:** Hughie

---

## 2026-06-27 — crown-st-auto build scope: Syanna deferred, pricing = never

**Decision:** For the crown-st-auto go-live, (1) **Syanna is a fast-follow** — ship the client first with the existing "{business}'s AI assistant" identity, then add the global Syanna persona-name engine change as the next task (no persona field exists today; it's a code change across the prompt builders, not config). (2) **Pricing = quoting_policy "never"** for v1 — the AI defers all pricing to the head mechanic, guaranteeing zero hallucinated prices. The $199 service / $150-axle-brake rate card is therefore unused in v1 until a rate-card feature is built.

**Why:** Hughie wants the client live fast; Syanna and rate-card quoting each need engine work that shouldn't block the cutover. "Never quote" is the strictest possible no-hallucination stance and ships today with zero code change.

**Owner:** Hughie

---

## 2026-06-27 — crown-st-auto LIVE on +61468089224 (224 repointed from rapidflow-plumbing)

**Decision:** crown-st-auto (John's auto shop, 220 Crown St West Wollongong) is live. Repointed Twilio number **+61468089224** ("224") from the `rapidflow-plumbing` demo tenant → `crown-st-auto`; stripped rapidflow's `twilio_number`. `quoting_policy=never` (zero price hallucination), `voice_answer=true`, owner alerts → +61402129328 (John). AI identity is still the default "{business}'s AI assistant" — **Syanna is a fast-follow** (needs an engine change; no persona field exists yet). Voice = existing `aura-2-theia-en` (unchanged).

**Verified:** in-container `find_by_number('+61468089224') → crown-st-auto` (voice=true, owner=John, policy=never); image rebuilt + container recreated; public `/health` `{"status":"ok"}`; clean uvicorn startup. **NOT verified:** a real inbound call — the only end-to-end proof (Hughie's step). Calendar OAuth (mth9703@gmail.com) not yet connected; answering/triage/escalation work without it, the booking-into-calendar flow waits on it.

**Key correction from the intake assumption:** 224 was live on **rapidflow-plumbing** (a plumber, owner +61426601862), NOT the dave/electrician tenant the session handoff implied — dave has no number at all. Hughie confirmed rapidflow is a demo, so taking 224 was safe. (Repoint was app-side data only — the number's webhooks already pointed at `/twilio/voice`+`/twilio/sms`, and routing is `find_by_number(To)`; no Twilio console/API change.)

**Rollback:** restore `twilio_number` to rapidflow from `/opt/speed-to-lead/.bak/crown-st-auto-go-live-20260627-042557/` + rebuild.

**Owner:** Hughie

---

## 2026-06-27 — Voice theia→thalia; John's login; crown-st-auto calendar connected

**Decision:** (1) Swapped `DEEPGRAM_VOICE` aura-2-theia-en → **aura-2-thalia-en** (Deepgram's featured clear female, American accent). Hughie found theia unclear on calls; theia is the **only** female Australian voice in Aura-2, so a clearer female voice required dropping the AU accent. thalia is customer-service/IVR-tuned. (2) Created John's client dashboard login — username `john`, pbkdf2-hashed in `data/accounts.json` (password printed once, hand to John). (3) Hughie connected crown-st-auto's Google Calendar (mth9703@gmail.com) via the dashboard self-serve flow.

**Verified:** env = thalia in-container; probe `SettingsApplied` (no Error); `/health` ok. Calendar token persisted host-side via `docker cp`.

**Footgun noted:** the dashboard self-serve OAuth writes the refresh token into the CONTAINER's writable layer (tenant configs are baked into the image, not mounted) — so it would be LOST on the next rebuild/recreate. Persisted to the host file this time via `docker cp speed-to-lead-app-1:/app/tenants/crown-st-auto.json`. Real fix (future `/level-up`): mount `tenants/` as a volume, or store OAuth tokens under the already-mounted `data/` dir so self-serve connections survive deploys without a manual copy.

**Owner:** Hughie

---

## 2026-06-27 - Netlify landing page source: `leadresponder (2).html`

**Decision:** The public LeadResponder Netlify landing page uses `C:\Users\mth97\Downloads\leadresponder (2).html` as the source of truth, copied into `product/speed-to-lead-demo/site/index.html`. The previous hand-editable static HTML is no longer the live version.

**Why:** Hughie explicitly chose the downloaded `leadresponder (2).html` version over the current deployed page. Netlify is already linked to the `leadresponder` project, so the fastest reliable path was a direct static-file replacement and production deploy.

**Affects:** `product/speed-to-lead-demo/site/index.html`; Netlify project `leadresponder` at `https://leadresponder.netlify.app`.

**Verified:** Production deploy completed via `netlify.cmd deploy --dir=site --no-build --prod`. Live URL returned 200 with title `LeadResponder | Never Lose a Lead to a Missed Call`. Unique deploy URL: `https://6a3f7de1fddd64da4e55b57d--leadresponder.netlify.app`.

**Owner:** Hughie

---

## 2026-06-27 - Website login routes to client dashboard

**Decision:** The public website now exposes `https://leadresponder.netlify.app/login` as the client login entry point. Netlify redirects `/login`, `/dashboard`, `/dashboard/*`, and `/logout` to the live FastAPI dashboard on `https://stl.187-77-133-39.sslip.io`. The landing page shows a `Client Login` link that points to `/login`, and `create_account.py` prints the branded website login URL when a client account is created.

**Why:** The dashboard auth already works with operator-provisioned tenant accounts and signed session cookies on the FastAPI host. A redirect keeps that auth flow intact while giving clients a simple website URL to use. Full same-domain proxying or self-serve signup/payment is deferred until there is a real app subdomain and a billing/onboarding flow.

**Affects:** `product/speed-to-lead-demo/netlify.toml`, `product/speed-to-lead-demo/site/index.html`, `product/speed-to-lead-demo/create_account.py`, `.env.example`.

**Verified:** Production deploy completed via `netlify.cmd deploy --dir=site --no-build --prod`. Live homepage contains `Client Login` with `href="/login"` and mobile `Login` text. `https://leadresponder.netlify.app/login` returns `302` to `https://stl.187-77-133-39.sslip.io/login`; following redirects with GET returns `200`. Unique deploy URL: `https://6a3f80874f3ca288336535ea--leadresponder.netlify.app`.

**Owner:** Hughie

---

## 2026-06-28 — Voice stack: stay managed (Deepgram + Twilio); moat = shadow FSM, not hand-rolled transport

**Decision (LOCKED):**
1. **Build-vs-buy:** STAY on the managed stack — Deepgram Voice Agent API + Twilio (the live agent, persona Syanna, on +61468089224). Do NOT hand-roll the 5-layer voice stack (LiveKit / Silero VAD / raw Deepgram / Groq / Cartesia), and do NOT add Silero VAD. Deepgram manages 4 of 5 layers at ~$0.085/min all-in, AU-native (Aura-2 + +61 DID). Extends the 2026-06-26 voice-pivot entry (Deepgram over an in-house build); this entry closes the "own more of the stack?" question.
2. **The moat is the brain/orchestration/data layer, not the transport.** Ship a **shadow FSM** in our own code (observer + enforcer) — "Pockets of Determinism" — that gates the 4 existing tools at the `_run_function` seam and adds one `report_state` tool. Commodity plumbing is not the moat.
3. **Tier-1 first:** observability only — `voice_call_states` + `voice_gate_log` tables, a thin `observe()`, shadow-mode, **no gating**. Harvest the `divergence_flag` corpus on live calls *before* building any preventive gates.

**Trigger to re-evaluate platforms:** when client #2 signs and multi-tenancy becomes real → revisit Vapi (~$0.05/min incl. tax) vs. Deepgram.

**Why:**
- *Stay managed:* Deepgram owns realtime transport, STT, LLM, and TTS. Owning more transport = commodity plumbing any competitor can buy = no moat, plus more boxes to run solo. The leverage is what Deepgram CAN'T do: deterministic safety/revenue guarantees layered on a stochastic LLM.
- *No Silero VAD:* redundant with Deepgram's flux VAD. Inference is <1ms but buffering adds 20–40ms and clips utterance onsets; no cost saving (Deepgram bills per connected minute). Only earns its keep if the dormant self-hosted `stream_voice_turn` path is activated — not now.
- *Shadow FSM is the moat:* a service business's moat is distribution, trust, switching cost, and outcome-labeled data (2026-05-22). The FSM makes the stochastic agent deterministic where it matters (emergency escalation, agreement-before-book, no-hangup-before-booking) AND captures the labeled corpus competitors don't. Hormozi lens: More-not-Better + value-equation — don't build the 5th transport layer; build the one thing that makes the product trustworthy enough to charge for.

**Honest caveats (load-bearing):**
1. Gates are **DETECTIVE, not PREVENTIVE** — streaming-to-TTS means a caller can hear the wrong thing before a gate can retract. The FSM catches and flags; it doesn't always stop.
2. `report_state` is **logging + tie-breaker only** — every gate fires on transcript observation, not on the agent's self-report.
3. No mid-call **force-speak** primitive → emergency safety is code-side (force-fire owner alert + deterministic safety SMS), not a spoken line the LLM might mangle.

**Why tier-1 now (on a free pilot):** crown-st-auto (John) is a **free pilot, not paying**. Binding constraint = convert John to a paid case study OR land paying client #1. FSM *gating* is premature until then — but tier-1 **observability** is not: call data can't be backfilled, it's zero-risk to the live line (logs only, never raises into the call path), and it starts the moat corpus compounding from day one. Defer the safety/revenue gates until John converts OR the corpus shows real divergence.

**Spec:** `.planning/voice-fsm-spec.md` (17 sections; 11 states; gates G0–G11; `report_state` schema; two DDLs; `call_state.py` pseudocode; build order §14).

**Alternatives considered:**
- *Hand-roll the 5-layer stack* → commodity plumbing, more solo ops load, no moat. Rejected.
- *Add Silero VAD now* → redundant, adds latency, clips onsets, saves nothing. Rejected (reserved for the dormant self-hosted path).
- *Switch to Vapi now* → cheaper/min but premature before multi-tenancy is real. Deferred to client #2.
- *Build safety/revenue gates immediately* → premature on a free pilot with no conversion. Defer per tier-1-first.

**Owner:** Hughie

---

## 2026-06-28 — Tier-1 shadow FSM SHIPPED (observe + log only); the verification that earned its keep

**What:** Implemented the spec's Tier 1 — a pure, unit-testable shadow FSM (`product/speed-to-lead-demo/call_state.py`) that runs alongside Deepgram's hosted LLM and derives call state from the transcript + tool stream. It OBSERVES and LOGS only; it gates nothing and force-fires nothing on a live call. The `divergence_flag` (FSM decision ≠ LLM `report_state` claim) is the eval corpus Tier 1 exists to harvest on `+61468089224`.

**Files (all additive — nothing rewritten):** `call_state.py` (new; `CallState`/`LeadCapture`/`Directive`/`CallFSM`, two-tier accent-robust emergency matcher, negation/amendment-aware agreement, G0/G2/G3/G6/G7/G9/G10), `store.py` (`voice_call_states` + `voice_gate_log` tables with `divergence_flag`, `save_voice_state`/`log_gate`), `voice_engine.py` (`report_state` tool + one VOICE_MODE line), `voice_server.py` (FSM lifecycle: instantiate after Twilio `start`, threaded through both bridges, `observe()` off-loop, snapshot in `finally`, `report_state` logged with divergence).

**The bug the adversarial verification caught (load-bearing):** a 4-lens verification workflow (shadow-safety / spec-conformance / threading / test-coverage → adversarial confirm) found that the production `_run_function` call site was passing 6 args — `fsm` defaulted to `None`, so on the live line `report_state` never ingested (no divergence corpus), `note_tool_call` never observed tools, and `note_service_area` never fed area status. CI was green while production was blind — every `_run_function` test omitted `fsm`, mirroring the bug. One-token fix (thread `fsm`), plus 15 wiring/regression tests that pin it: the production call-site guard, the **never-force-fire** shadow invariant, divergence-to-DB, and FSM/DB exception isolation. The workflow also confirmed the shadow guarantee holds *structurally* (`_handle_fsm_directives` can't reach `send_sms`/`_queue_alert`/`dg.send` — the sinks aren't in scope), so this was a correctness defect, never a live-safety regression. Also caught on re-read: the matcher would false-trigger `"sparky"` (AU slang for electrician) and `"gasp"` — fixed by using disambiguating phrases.

**Verified:** `pytest` = **111 passed**. Pure-FSM behavior (state walks, G3 two-tier+accent incl. `boning smell`→burning, G7 negation/window-match, can_book/can_close, divergence) + the wiring seam (production path threads fsm, shadow never force-fires, divergence reaches `voice_gate_log`, FSM/DB faults swallowed). Deploy to the live line is the remaining manual step (Deepgram-side `report_state` schema acceptance can't be proven offline).

**Tier-2 promotion gate (do NOT enforce until):** (1) ~1 week of live `voice_gate_log` rows showing the FSM's `can_book`/`can_close` verdicts are right, and (2) `note_service_area` reliably fires before `book_job` (the `can_book` G4 check depends on it — now wired, but unproven on real calls). Enforcement = flipping the log-only `_handle_fsm_directives` to also act on alert/sms/inject directives at the `_run_function` seam (spec §4b). Safety tier (G3 deterministic owner-alert + 000/utility SMS) is spec §14 step 2.

**Why this was worth doing on a free pilot:** call data can't be backfilled; the corpus compounds from day one; Tier 1 is zero-risk to the live line (logs only, never raises into the call path, structurally cannot force-fire). The deterministic safety/revenue fixes stay off until the corpus justifies them.

**Owner:** Hughie

---

## 2026-06-28 (later) — Pivot BACK to text-back as primary; voice demoted to dormant

**Decision:** Missed-call-text-back is the primary lead-response again (it was the original SMS-first v1; the 2026-06-26 voice pivot only demoted it, never deleted it). crown-st-auto flipped `voice_answer: true` → `voice_textback_only: true` in `tenants/crown-st-auto.json`: inbound calls now get a static spoken greeting + opener SMS + hang-up (`app.py:287-308`), then flow into the existing two-way SMS convo (`/twilio/sms` → `workflow.run_turn` → `twilio_io.send_sms`). The Deepgram voice agent (Syanna) is dormant behind the flag — **not deleted**; `voice_server.py` / `voice_engine.py` / `call_state.py` stay banked.

**Why:** the live voice agent is "terrible" — concretely **latency (too slow)** and **mishearing callers** (STT/intent errors, AU accents). These are the two classic frontier voice-AI problems: improvable but with no guaranteed payoff and real solo opportunity-cost. Text-back **eliminates both by construction** — no streaming race = no latency floor; no STT = no mishearing. And text-back was already built + tested (`tests/test_webhook.py:43,144,154`), so the pivot was a **one-flag flip (hours), not a build (days)**.

**Hormozi lens (value equation):** John didn't buy "an AI voice agent" — he bought *"no lead goes cold, jobs get booked."* Voice's wow-factor is a seller-side benefit (demo sexiness); buyers pay for booked jobs. The binding constraint is converting John / landing client #1, not perfecting voice. Text-back delivers the dream outcome more reliably today.

**Reverses:** the 2026-06-26 voice-pivot and the 2026-06-28 "stay managed voice" decisions above. The voice FSM tier-1 work shipped today (commits `65efabf` / `5e75050` / `3d4a122`) **stays banked** — reusable verbatim if voice is revived; the deterministic/corpus thinking carries to text.

**Moat caveat:** a *generic* auto-text-back is commoditized. To stay chargeable, port the deterministic FSM gates to text (deterministic output is even more achievable in text — full output control, no streaming race). Without that, text-back is a race to the bottom.

**Deploy:** `tenants/*.json` is gitignored + baked into the container image, so this flag flip is a **local edit that goes live on Hughie's next deploy** (image rebuild, or `docker cp` into the running container + restart, per the 2026-06-27 OAuth-persist note) — NOT a git commit. Only this log entry is committed.

**Alternatives considered:**
- *Fix the voice agent (latency + STT)* → frontier-grade, no guaranteed payoff, weeks of tuning. Rejected at this stage; deferred until after client #1 if voice is revived.
- *Text-primary + voice-on-emergency-only* → would wire the dormant `twilio_io.place_call` for qualified emergencies. Rejected for now — pure text-back is simplest and most reliable for converting John.
- *Text live + voice for demos* → keep voice on a flag/number for prospect demos. Deferred — add it if a sales demo needs the wow-factor.

**Owner:** Hughie

---

## 2026-06-29 — Voice revived for crown-st-auto; shadow FSM tier-1 deployed live (reverses 2026-06-28 dormant pivot)

**Decision:** crown-st-auto answers by voice again — `tenants/crown-st-auto.json` is `voice_answer:true`, `voice_textback_only:false`. The Tier-1 shadow FSM (observe + log only, never steers) is live in the production image.

**Why:** The 2026-06-28 "dormant" flip was never actually deployed — the live container already had `voice_answer:true`. Voice is the front door that converts John (first non-electrician vertical). The shadow FSM (`call_state.py` + the `report_state` path + `store.log_gate` voice/gate tables) is the moat per the 2026-06-28 stack decision: it flags divergence between the LLM's claim and its own observed state — the eval corpus for later gating. Tier 1 is log-only, so it can't regress call quality while it earns trust.

**Note:** Records what shipped across the 06-28→29 sessions; the reversal was left un-logged until now. Made durable this session (see next entry).

**Owner:** Hughie

---

## 2026-06-29 — Voice latency: cut the report_state per-turn round-trip + add an EOT-inclusive timer; image rebuilt durable

**Decision:** Removed `report_state` from the live Deepgram tool menu (and the "call it EVERY turn" prompt instruction), trimmed the tool schemas (`book_job` lost `job_type`/`address`, `end_call` lost `reason`), and added a second per-turn timer `turn_eot_ms` (armed on `UserStoppedSpeaking`) alongside the existing `turn_resp_ms`. Rebuilt the `speed-to-lead-app` image so all of it survives container recreates.

**Why:** Per-turn latency was ~3s on the one instrumented call (n=2). Root cause: the prompt forced a `report_state` call every turn, and Deepgram's managed flow is function-first — it blocks the spoken reply on our `FunctionCallResponse` — so every turn paid a serialized round-trip for a Tier-1 *log-only* signal that never steers. Dropping it from menu + prompt kills that round-trip for zero functional loss: the shadow FSM still observes every transcript and tool call via `_fsm_observe` / `note_tool_call`; only the LLM's self-reported claim is gone.

`turn_eot_ms` fixes a measurement blind spot. `turn_resp_ms` arms on `ConversationText role=user` (finalized transcript), which fires *after* Deepgram's EOT detection — so it never captured EOT dwell. `turn_eot_ms` arms on `UserStoppedSpeaking` (VAD), so the diff between the two timers IS the hidden dwell — the headroom for the `eot_threshold` / `eot_timeout_ms` lever. Without it, EOT tuning couldn't be validated either way.

**Durability:** Previous deploys were `docker cp` into the running layer (lost on recreate). Confirmed `/app` code is NOT bind-mounted (only `/app/data` is). So I synced the 4 drifted files (`voice_server.py`, `voice_engine.py`, `call_state.py`, `store.py`) from the running container into the `/opt/speed-to-lead` build context, ran `docker compose build app`, then `docker compose up -d app`. Verified post-recreate from the image alone: tool menu = `[alert_owner, check_service_area, book_job, end_call]` (no report_state), EOT timer present, 73 unit tests pass, Uvicorn clean.

**Alternatives considered:**
- *Tune `DEEPGRAM_EOT_TIMEOUT_MS` 1500→900* → rejected: `turn_resp_ms` couldn't see EOT dwell (the blind spot), and 900ms risks interrupting AU callers who pause to check a calendar. Deepgram's guidance for pausing callers is the opposite (eot_threshold ~0.8, timeout 7–8s). Defer until `turn_eot_ms` data lands.
- *Migrate the Deepgram leg to the AU endpoint* → weak: the 3s is LLM + tool latency, not RTT, and "jumpy" can't be established at n=1. The real ocean hop is the LLM (Anthropic has no Sydney region) — a later Gemini-Flash-Sydney lever, not the Deepgram leg.
- *Keep report_state non-blocking* → Deepgram's managed function-first flow can't fire-and-forget a tool; the only non-blocking home is deriving FSM state server-side from the transcript (future work, restores the telemetry).

**Watch next:** after 3–4 multi-turn calls, read `turn_resp_avg_ms` (expect a drop vs the 3032ms baseline) and the new `turn_eot_avg_ms` (the EOT-dwell signal). Flat+high on the EOT timer → relax EOT toward 0.8; if turns are still slow, next levers are the remaining tool-call path and the prompt trim (VOICE_MODE override ~19.3k → ~9k).

**Owner:** Hughie

---

## 2026-06-29 — Voice platform pivot: build on Retell AI going forward (reverses the 2026-06-28 LOCKED "stay on Deepgram managed")

**Decision:** Retell AI is the go-forward voice platform. New voice work targets Retell's managed orchestration + telephony instead of the Deepgram Voice Agent stack. Interpreted as **go-forward**: the live in-house Deepgram stack on +61468089224 (crown-st-auto) keeps running until a Retell path is validated and migrated — **not** ripped out today. This reverses the 2026-06-28 LOCKED "stay managed on Deepgram + Twilio" decision and supersedes the same-day Deepgram latency-tuning direction (report_state round-trip cut, EOT timer).

**Why:** Solo, pre-first-paying-client, with decision paralysis as the top pain. The last several sessions were consumed tuning the Deepgram media loop (preconnect, EOT thresholds, report_state round-trip, durable image rebuilds). Offloading telephony + turn-taking orchestration to Retell removes that maintenance + tuning surface so effort goes to converting John / landing client #1, not the media loop. Hughie's call after a live latency benchmark this session.

**Benchmark that informed it (this session):**
- Retell e2e turn latency over real PSTN (wired our live AU line via a Twilio elastic SIP trunk, 9 turns): **p50 1.08s, p90 2.19s, p99 2.67s**. LLM leg p50 508ms (Retell's *built-in* model), TTS leg p50 199ms (ElevenLabs under the hood). Line reverted to the in-house webhook after the test.
- TTS TTFB, warm, from AU: ElevenLabs Flash ~220ms ≈ Cartesia Sonic-2 tier ≈ Retell's 199ms; Deepgram Aura-2 ~500ms (REST — the real Voice Agent websocket path is likely faster, never confirmed); ElevenLabs Multilingual ~1.0s (disqualified for live).
- Architecture clarification logged for future-me: ElevenLabs/Cartesia/Aura are TTS **components** (the "mouth"); Retell/Vapi/ElevenLabs-Agents are managed **orchestration platforms** (the "socket"). Retell uses ElevenLabs as its TTS — they sit at different layers, so "ElevenLabs vs Retell" was never the real choice; the choice is managed-orchestration vs in-house-orchestration.
- Scripts left in `product/speed-to-lead-demo/`: `retell_latency.py` (web-call), `retell_wire_twilio.py` (wire/status/revert via Twilio SIP trunk), `eleven_latency.py`.

**What would change your mind (the caveat — this rests on an incomplete comparison):**
- Retell's 1.08s/2.2s used its **built-in LLM**, not our Claude brain. The likely real shape of "build on Retell" is Retell telephony + **our Claude as a custom LLM** (websocket) — which adds the Claude leg back, so a true apples-to-apples e2e was never measured and could land *above* the in-house stack.
- In-house e2e was **never measured after today's report_state round-trip fix** — the ~3s baseline that motivated leaving was n=2 and pre-fix. If the fixed in-house stack lands ≲1.5s e2e at zero per-minute margin, the cost/control/FSM-corpus case argues for staying.
- Retell adds a per-minute platform margin and the **shadow-FSM eval moat** (the 2026-06-28 LOCKED rationale) must be re-homed: it lives at Deepgram's `_run_function` seam today; on Retell it would have to move to the custom-LLM websocket. Portable, but it's migration work, not free.

**Alternatives considered:**
- *Stay on Deepgram managed, finish the latency tuning* → rejected for now; maintenance + decision-load too high for a solo pre-client operator, even though cost/control is strong and today's fix is unmeasured.
- *Hybrid: Retell telephony + our Claude custom-LLM + port the shadow FSM* → the concrete shape to validate first; preserves brain + moat, offloads orchestration. Measure its real PSTN e2e (with Claude) before committing migration effort.

**Owner:** Hughie

---

## 2026-06-29 — Retell transition path locked: built-in LLM, build on live 224, post-call-webhook for side-effects

**Decision:** Execute the Retell transition with **Retell's built-in LLM** (not a custom-Claude bridge), building on the **live 224 line** (crown-st-auto). Side-effect parity (owner alert + calendar booking) is achieved via Retell's **`call_analyzed` post-call webhook**, not mid-call function calls — Retell extracts the booking/lead fields, POSTs to a new `/retell/call-webhook` endpoint, and we reuse the in-house `voice_server._flush_post_call_actions` / `_create_booking` path verbatim. Consciously **drops the Claude brain and the shadow-FSM moat from the live voice path** (the 2026-06-28 LOCKED moat thesis) in exchange for far less build + maintenance — the right trade for a solo operator whose binding constraint is landing client #1, not voice fidelity.

**Why post-call webhook (not live function webhooks):** the in-house design already queues alerts+booking and flushes them at call-end (`_flush_post_call_actions` runs in `_end_call`/finally) — even emergencies are post-call today. So a single post-call extraction endpoint gives full behavioural parity with the current stack, at lower latency and far more testably than live per-tool webhooks.

**Built this session (artifacts, not yet deployed):**
- `retell_webhook.py` — FastAPI router, `POST /retell/call-webhook`: maps `to_number`→tenant via `tenants.find_by_number`, builds `actions` from Retell's `custom_analysis_data`, calls `_flush_post_call_actions` (owner SMS + Telegram + gcal booking). Reuses in-house code; no logic re-implemented.
- `retell_configure_agent.py` — flips the live Retell agent from the demo prompt to a production prompt (no tools; side-effects are post-call), adds Retell-native `end_call`, sets the agent `webhook_url` + `post_call_analysis_data` extraction schema (booked/window/start_iso/end_iso/job_type/suburb/urgency/owner_message). Runnable + verified against the Retell API this session.

**Deploy gate (Hughie's step — I cannot reach the VPS):** add `app.include_router(retell_router)` to `app.py`, then `docker compose up -d --build app` on the box so `/retell/call-webhook` is live at `https://stl.187-77-133-39.sslip.io`. Until then, 224 talks correctly but **books nothing** (post-call webhook 404s harmlessly).

**Current live liability (accepted):** 224 is on the Retell agent with **no working side-effects until the webhook is deployed** — a real inbound lead books nothing and John is not alerted. `retell_wire_twilio.py revert` restores the in-house stack in one command as the safety valve.

**Follow-on phases (not done):** (1) signature-verify the webhook (`X-Retell-Signature`); (2) per-call action persistence if app runs >1 worker; (3) multi-tenant Retell agents + number routing; (4) SMS no-answer fallback decision; (5) decommission the Deepgram path once stable.

**Owner:** Hughie

---

## 2026-06-30 — Live-call fixes: owner SMS gated off + deployed; "silence after address" prompt bug fixed

**Context:** After a few live test calls to 224, two defects: (1) the owner still got a post-call text, and (2) the agent went **completely silent after the caller gave an address**, killing the call.

**Fix 1 — owner SMS disconnected (deployed):** Gated the post-call owner SMS in `voice_server._flush_post_call_actions` behind `OWNER_SMS_ENABLED` (default `"0"` = off). Root cause of "still texting" was a **deploy gap** — the prior session changed local code but never rebuilt the VPS image. Copied `voice_server.py` to the VPS (backup `voice_server.py.bak-ownersms`), `docker compose up -d --build app`, verified the running container has the flag and the env var is unset → SMS OFF. Telegram + customer-facing flows untouched. Re-enable with `OWNER_SMS_ENABLED=1`. Three voice-server tests opt back into the flag to keep covering SMS formatting (43 pass).

**Fix 2 — silence after address (prompt, live on Retell agent):** Pulled the call transcript: the agent broke its own no-address rule ("a job that needs an on-site quote... what's your address?"), got the address, then had no instruction for what to do with it and produced an **empty turn → dead air → caller hung up**. Fixed in `retell_build_multiprompt.py` (re-pushed to the live agent): (a) hard rule never to ask for a street address even on big/on-site-quote jobs; (b) recovery rule — if the caller volunteers an address, say one short line and keep going, never leave dead air; (c) route large/rewire/on-site-quote jobs to the **booking** state instead of dead-ending on an address question. Hughie confirms it's "working a bit better" after several test calls.

**Owner:** Hughie

---

## 2026-06-30 — Outbound speed-to-lead callback enabled on 224 (Retell + Twilio trunk termination auth)

**Decision:** Add **outbound** calling on the live 224 line so a customer number can be entered and the Syanna electrician agent dials them immediately — the speed-to-lead callback (lead in → ring back now). Same agent + post-call webhook as inbound, so booking/owner-summary behaviour is identical.

**What it took:** the wire script had only set up **origination** (inbound: Twilio → Retell). Outbound (Retell → Twilio → PSTN) needs the Twilio trunk's **termination** to authorise Retell. First outbound attempt failed `not_connected / telephony_provider_permission_denied`. Per Retell's Twilio guide, fixed by whitelisting Retell's SBC IP block **`18.98.16.120/30`** via a Twilio **IP Access Control List** attached to the trunk (IP auth, so no number re-import — the credential-auth alternative would have required re-importing with sip_trunk_auth_username/password). Verified: outbound call to Hughie's mobile reached `status: ongoing` (connected).

**Artifacts:**
- `retell_outbound.py <number> [note]` — place an immediate outbound call from 224 with the electrician agent; normalises AU numbers (04xx → +61), uses override_agent_id, stores a metadata note.
- `retell_enable_outbound.py {enable|status|disable}` — manage the trunk IP ACL; `ip_acl_sid` saved into `.retell_wire.json`.

**Open / follow-on:** (1) `retell_wire_twilio.py revert` deletes the trunk but leaves the ACL resource orphaned (harmless; `retell_enable_outbound.py disable` cleans it, or do it before revert). (2) Outbound is currently a manual CLI — wiring it to the website "get a demo call" form (auto-dial on form submit) is the real product shape, not yet built. (3) Same tenant-mismatch caveat as inbound: 224 maps to crown-st-auto while the agent is an electrician.

**Owner:** Hughie

---

## 2026-06-30 — Website "get a demo call" form wired to the Retell outbound callback (live)

**Decision:** The website demo form now fires the **Retell** outbound call (live agent on 224), not the dead in-house Deepgram media-stream path. A prospect submits name/phone/consent → Netlify `submission-created.js` → VPS `POST /api/demo-call` → Retell `create-phone-call`. Booking/owner side-effects fire post-call via the same `/retell/call-webhook`.

**What changed (app.py):** kept all guardrails (shared-secret auth, AU-only validation, consent required, per-phone 24h cap, global daily cap); replaced only step 4 — swapped the `twilio_io.place_call` + `<Connect><Stream>` TwiML for a stdlib `urllib` POST to Retell `create-phone-call` (new helper `_place_retell_demo_call`, run via `run_in_threadpool`). Removed the now-orphaned `_ws_url_base`. Added env: `RETELL_API_KEY`, `RETELL_AGENT_ID`. `test_demo_call.py` updated to mock the Retell placer; full suite 117 pass.

**Note:** the old `/api/demo-call` was never actually live — the VPS had no `DEMO_CALL_SECRET`/`DEMO_FROM_NUMBER`, so it 503'd. This is the first working version of the form callback.

**Deployed + verified:** set `RETELL_API_KEY`, `RETELL_AGENT_ID=agent_f771...`, `DEMO_FROM_NUMBER=+61468089224`, `DEMO_CALL_SECRET` on the VPS `.env` (backups `.env.bak-democall`, `app.py.bak-democall`); rebuilt the app container. End-to-end test through the real endpoint dialled Hughie's mobile — Retell call `outbound / ongoing`, metadata `source: demo_form`.

**Hughie's remaining step (Netlify dashboard env):** set `DEMO_BACKEND_URL=https://stl.187-77-133-39.sslip.io` and `DEMO_CALL_SECRET=<the secret set on the VPS>` so the Netlify function can reach the backend. Until then the form collects submissions but doesn't dial.

**Open / follow-on:** same tenant-mismatch caveat (224 → crown-st-auto while the agent is an electrician); caps are per-number 24h + daily ceiling (DEMO_DAILY_CAP, default 20).

**Owner:** Hughie

---

## 2026-06-30 — Tenant mismatch fixed: Retell agent pinned to a dedicated electrician tenant

**Problem:** the Retell post-call webhook routed by dialled number. Two bugs: (1) inbound to 224 resolved to `crown-st-auto` (the auto-shop demo, wrong business/owner for an electrician agent); (2) on OUTBOUND demo calls `to_number` is the *prospect*, so `find_by_number` returned None and side-effects never fired at all.

**Fix:**
- New tenant `tenants/illawarra-electrical.json` matching the live agent (Illawarra Electrical, electrician trade, Wollongong/Illawarra suburbs reused from crown-st-auto, owner_mobile = Hughie's +61402129328). Deliberately **no `twilio_number`** so it doesn't add to the existing 224 routing collision.
- `retell_webhook.py`: pin the agent's calls to a configured tenant via `RETELL_TENANT_ID` (env), with number-routing as fallback. Resolve the caller by `call.direction` — prospect = `to_number` on outbound, `from_number` on inbound. This fixes both the wrong-tenant and the no-tenant-on-outbound bugs in one place.
- New `tests/test_retell_webhook.py` (none existed) covers: non-analyzed events ignored, outbound pins the electrician + uses the prospect number, inbound uses from_number. Full suite **120 pass**.

**Deployed + verified:** `RETELL_TENANT_ID=illawarra-electrical` on VPS `.env` (backup `retell_webhook.py.bak-tenant`); tenant file copied; container rebuilt. Live check: outbound `call_analyzed` POST → `{"tenant":"illawarra-electrical"}`.

**Still true (by design):** owner SMS stays globally gated off (`OWNER_SMS_ENABLED` unset, from the earlier "disconnect the text" request); the electrician tenant has no Telegram or Google Calendar connected, so post-call side-effects are effectively no-ops until Hughie turns one on. So bookings are captured in the transcript/analysis but not yet pushed anywhere.

**Pre-existing latent issue (not touched):** both `crown-st-auto.json` and `rapidflow-plumbing.json` declare `twilio_number` +61468089224; `find_by_number` returns the alphabetically-first (crown). Doesn't affect the Retell path now (it's pinned), but the in-house revert path still maps 224 → crown. Flagging, not fixing.

**Owner:** Hughie


---

## 2026-07-04 — QR dine-in menu built for Mylan (single-tenant, no payments)

**Decisions (locked):**
1. **Single-tenant for Mylan only** — multi-tenancy deferred. Noted as a resale opportunity (the same stack — menu-in-DB, table ordering, kitchen board, owner admin — templates onto any café/restaurant). No tenant dimension in the schema; one `menu.db`.
2. **No online payment in v1** — diners pay in person (table/counter). Stripe only added if the client asks. Keeps scope tight and avoids PCI/compliance for a v1.
3. **Menu authored in the DB, owner-maintained via `/admin`; the two 2025 PDFs are seed-only.** The owner edits prices/items themselves; PDFs are not the source of truth once seeded.

**What was built (`product/qr-menu/`):** FastAPI + SQLite + Docker/Caddy, three single-file vanilla-JS surfaces — diner menu (`/?t=<table>`: browse → variant picker → cart → order), staff kitchen board (`/staff`: polls every 5s, beeps on new, new→preparing→served), owner admin (`/admin`: inline price edit, availability "86" toggle, full CRUD incl. variant `options` JSON). Reused `speed-to-lead-demo` patterns verbatim where it mattered: `store.py` (`configure`/`_connect` WAL + `CREATE TABLE IF NOT EXISTS`), signed HMAC-SHA256 session cookie (`_sign`/`_unsign`), `telegram_io.py`. Added a real `require(*roles)` dependency (speed-to-lead guarded routes by inline convention — a footgun) + explicit page redirects; two roles (owner=admin, staff=board-only).

**Critical safety property:** prices are never trusted from the client — `POST /api/order` re-prices every line from the DB (`base_price` + matched choice prices by group+label), rejects unavailable items and missing required choices, per-table duplicate-tap throttle (10s).

**Verified end-to-end (local):** `/api/menu` (13 groups, 81 available items); order with variant + flat item → subtotal matches menu math; duplicate→409; missing-required→400; wrong-password rejected; staff login works but is 401 on admin endpoints; admin full CRUD lifecycle (create unavailable→hidden, toggle→appears, edit price, delete→gone). All three frontends pass JS syntax check. QR generator (`segno`) produces valid per-table PNGs + printable sheet.

**Data caveats the owner MUST verify in `/admin` before go-live:**
- **Vietnamese (`name_vi`) is reconstructed, not verbatim** — the PDFs use CID fonts with no Unicode map, so diacritics couldn't be machine-extracted. English names, prices and structure are authoritative; Vietnamese tones need a quick owner pass.
- **`(CF)` is an undefined tag** — printed on many dinner items but the menu legend only defines `(GF)`/`(VG)`. Stored verbatim; diner UI only renders GF/VG/V chips.
- **Dinner = available, Lunch (take-away) = unavailable by default** (dine-in scope). Owner enables any lunch items they also serve dine-in.
- **7 beverage rows were auto-corrected** during seeding: they had `base_price` + same-priced choices (would have double-charged, e.g. $6.90 → $13.80); corrected to free-choice ($base + $0). Owner should eyeball these.

**Owner:** Hughie

---

## 2026-07-09 — HTP becomes an active workstream; start with operations discovery

**Decision:** Treat **Hưng Thành Phát (HTP)** — the family door business (Cửa Cuốn / Cửa Kéo / Cửa Nhôm Kính; KH retail + ĐL dealer tiers) — as an active AIOS workstream while Hughie is in Vietnam managing it. First step is **operations discovery, not building**: run a full A-to-Z interview of how the business actually operates before automating anything.

**Why:** You can't automate a process you haven't mapped, and HTP's process lives largely in the parents' heads and scattered across Zalo/Excel/paper. Discovery first (1) surfaces the real bottlenecks instead of assumed ones, (2) captures tribal knowledge before it's automated away, and (3) turns the interview into a *ranked automation build list* rather than guessing. Matches the AIOS principle: don't automate a mess — map it, then pick the highest frequency × pain × AI-fit candidate and ship one well-built thing.

**Artifacts:**
- `htp/operations-discovery.md` — 14-section A-to-Z interview guide (English), each section flagged with an automation lens + a scoring table (Frequency × Time × Pain × AI-fit) to rank candidates.
- `htp/operations-discovery-vi.md` — Vietnamese version, to hand directly to parents/staff.

**First-pass automation hypotheses (to validate in the interview, not assumed):** (1) Báo Giá quote automation, (2) quote follow-up, (3) Zalo/Facebook speed-to-lead reply, (4) order status tracking, (5) dealer (ĐL) receivables reminders.

**Note:** HTP already has one shipped automation — `/htp-review` (Vietnamese Google review reply drafter) — and the `product/qr-menu/` QR-menu stack (built for Mylan) is a portable template if a hospitality angle ever comes up. This discovery is the front door to a proper HTP automation roadmap.

**Owner:** Hughie

---

## 2026-07-12 — HTP = client-zero; custom CRM built on the house stack

**Decision:** (1) Treat HTP (the family door business) as client-zero — the proving ground for the automation products Hughie sells. (2) Build the HTP CRM as a custom web app at `product/htp-crm/` (FastAPI + SQLite + server-rendered Vietnamese HTML, Docker behind the shared STL Caddy on the Hermes VPS) rather than Google Sheets/Airtable. (3) v1 scope = customer records + quote follow-up + warranty/service log + dealer công nợ, plus four GHL-inspired copies: manual reminders, lead-source attribution, post-install review asks, pipeline value totals. Users = parents + staff → 100% Vietnamese, phone-first, one shared family password.

**Why:** Discovery named the leaks in Hughie's own words: quotes get zero follow-up and all customer info lives in a paper notebook. At ~800M VND/mo and 15% margin, one recovered quote/month pays for the build. Custom app over Sheets because it becomes a portfolio piece + resellable template, and the house stack already exists (qr-menu/STL patterns were copied, not reinvented). No Zalo API exists for personal accounts, so messaging stays human-in-the-loop: the app computes who/what, a person taps copy → send.

**Alternatives considered:** Google Sheets + Apps Script (lowest adoption friction, but clunky on phones and dead-ends before quotes/orders); hybrid app + Sheet sync (more work, deferred); GHL itself (subscription cost, English UI, automation features dead without Zalo/SMS APIs).

**Owner:** Hughie (build: AIOS; adoption: Hughie with parents)

---

## 2026-07-12 — HTP CRM: pivot to Zalo OA (Official Account) API for messaging

**Decision:** Supersede the "no Zalo API" call from the CRM-build decision above. Integrate Zalo's **Official Account (OA)** API — `product/htp-crm/zalo_client.py` (OAuth token exchange/refresh, webhook receiver, send-text) plus `/zalo` admin route, per-customer link/unlink, and `zalo_events`/`zalo_user_id` tracking in `store.py`. Human-in-the-loop copy→send is dropped in favor of the app sending Zalo messages directly once a customer is linked to their Zalo user id.

**Why:** The earlier decision ruled out messaging automation because "no Zalo API exists for personal accounts" — true, but Zalo OA is a separate, legitimate business-account API (same category as WhatsApp Business API), not the personal-account API that was ruled out. It supports OAuth-based sending once an Official Account is set up, so direct send is viable without violating personal-account ToS.

**Owner:** Hughie

---

## 2026-07-13 — HTP CRM: redeployed live (Khách hàng tab simplification + accumulated changes)

**What shipped:** Fixed a kebab-menu CSS bug on `/khach` (`.card-menu{display:flex}` was overriding the `hidden` attribute, so Sửa thông tin/Gọi điện/Xóa khách hàng always showed instead of only on ⋮ click). Simplified the Khách hàng tab per Hughie's request: removed the "+ Khách mới (xin báo giá)" button, the Khách chính/Lead toggle, the Tất cả/Khách lẻ/Đại lý filter chips, and the "Nhập nhiều khách một lúc" link — that tab now always shows all converted customers (leads/quotes still managed from Báo giá tab, which has its own add button). Also pushed accumulated local changes to `app.py`, `store.py`, `pricing.py`, `templates_vi.py`, and `requirements.txt` (adds `openpyxl`) that had drifted from the 2026-07-12 deploy.

**Deploy gotcha found:** `app.py` imports `baogia.py`, which was missing from the documented scp file list in both `README.md` and `references/vps-access.md` — first rebuild crash-looped with `ModuleNotFoundError: No module named 'baogia'`. Fixed by scp'ing the missing file and updating both docs' file lists so future deploys don't hit this.

**Verified:** Container `htp-crm-app` up cleanly, no errors in `docker logs`. Public `https://crm.187-77-133-39.sslip.io/health` → 200, `/khach` → 303 (login redirect, expected unauthenticated). Data untouched (deploy only copies code files, not `data/`).

**Owner:** Hughie

## 2026-07-14 — HTP work board: zca-js bot in existing Zalo group, web board canonical

**Decision:** Build the technician work board as a mobile page in htp-crm (`/viec`, new limited `tho` login role) and add a Zalo layer via **zca-js** — an unofficial personal-account bot on a warmed-up burner SIM account sitting in the family's existing Zalo group. Bot posts a 7:00 digest + stage-change pings and accepts exactly one command (`xong <N>`). Board stays the source of truth; bot is a disposable convenience layer with loud failure (status card on `/zalo`). Plan: `product/htp-crm/ZALO-BOT-PLAN.md` (planned on Fable, execution on Sonnet).

**Why:** Zalo has no bot API for normal groups. The official route (OA + GMF) requires a paid Nâng cao/Premium OA package AND a new OA-created group whose members must follow the OA — the family wants their existing group. zca-js is actively maintained and the usage profile (a few messages/day, one group) is the lowest-risk automation pattern. Would change my mind: repeated bans/breakage → pay for OA GMF (upgrade path already scoped).

**Alternatives considered:** OA + GMF group (official, stable, but paid + new group); pinned-link-only web board with no chat layer (fallback that ships first anyway as Phase 1).

**Owner:** Hughie (burner account warm-up + group admin); agent (build/deploy).

## 2026-07-14 — Amendment: cut the /viec web board from v1, chat-first

**Decision:** Drop Phase 1 (web work board + `tho` login role) from ZALO-BOT-PLAN. v1 is chat-only: the Zalo group is the technician interface (digest, pings, `xong <N>`, plus a new `viec` command that replies with a fresh numbered list). CRM stays canonical; family workflow unchanged.

**Why:** For a family-scale crew the board is a parallel UI that may never get opened — speculative code. Bot-death fallback is just the status quo (phone calls), not a catastrophe. The board's one real advantage (always-current view) is mostly covered by the `viec` command + pinning the latest digest message in the group. Would change my mind: bot proves fragile or chat proves insufficient → build the board then (demand-tested) or upgrade to OA/GMF.

**Alternatives considered:** keep both layers (original plan — more code, untested demand).

**Owner:** Hughie.


## 2026-07-14 — Quote Follow-up Engine (L2 Autonomy)

**Decision:** Build a Quote Follow-up Engine for the HTP CRM at L2 (Drafted) autonomy. The system will detect quotes in the "Đã gửi" state for >48 hours without a reply, draft personalized follow-up messages using `templates_vi.py`, and notify Hughie to review and bulk-send them via Zalo.

**Why:** Quotes sent without follow-up are a direct revenue leak. Automating the send completely (L3/L4) is too risky for customer relationships in v1. L2 ensures every pending quote gets a drafted follow-up without risking an off-tone automated message being sent. It plugs the leak while keeping a human in the loop. KPI is Quote-to-Closed conversion rate.

**Alternatives considered:**
- *L3/L4 Auto-send:* Rejected for v1; high risk of sending inappropriate messages if the customer replied through a different channel (e.g. called back directly instead of Zalo).
- *L1 Manual Tap:* Status quo; relies on the operator checking the dashboard daily, which is the exact bottleneck causing missed follow-ups.

**Owner:** Hughie

## 2026-07-16 — HTP Zalo work bot: go-live (Phase 2) + behavior tuning from real testing

**Decision:** Deployed the zca-js bot sidecar (built in the 2026-07-14 decision, Phase 1) to the VPS and took it live: burner account logged in via QR, family group discovered and locked in (`GROUP_THREAD_ID`), bidirectional flow confirmed. Found and fixed a real bug in the process — `bot.js`'s QR callback never called zca-js's `event.actions.saveToFile()`, so `qr.png` was never written and login could never succeed no matter how many times the QR card was reloaded. After Hughie's first live test, tuned two behaviors he flagged: (1) stage changes into "Hoàn thành" no longer ping the group — it's a to-do list, not a completion log; (2) chốt-ing a báo giá now pings the group immediately with the new job's bộ cửa details (door/kích thước/màu), reusing the existing copy-to-Zalo handoff text (`production_message`) with every VND figure stripped out, instead of waiting for the 7am digest.

**Why:** The QR bug was invisible from the CRM side (health endpoint correctly reported `awaitingQR: true`; only the actual image file was missing) — smoke tests don't exercise the real zca-js network calls, so this only surfaced on the real go-live attempt. The ping tuning came directly from Hughie watching the bot behave with real data: a "job marked done" ping is noise once the CRM is the record of truth, and the highest-value moment to notify the group is the instant a job becomes real (chốt), not the next morning.

**Alternatives considered:** Sending the full `production_message` (with prices) and trusting operators not to forward it — rejected, violates the locked "no VND in group messages, ever" rule from the 2026-07-14 plan. Building a separate message template from scratch — rejected in favor of reusing `production_message`'s exact phrasing/structure (now factored out as `production_message_no_price`) so the family sees consistent formatting whether it's manually copied or auto-sent.

**Also found:** `product/htp-crm/{app.py,views.py,store.py,static/app.css}` carry an uncommitted, already-deployed "sổ đơn hàng" category-filter feature (chips by loại cửa, day-grouped headers) from an earlier session. Left untouched and uncommitted — out of scope for this task; smoke tests pass with it present, so it's safe to commit separately whenever Hughie wants it in git history.

**Owner:** Hughie (burner account + live testing); agent (bug fix, deploy, behavior tuning)

## 2026-07-17 — HTP CRM: per-door ghi chú field, dropped fabricated Nhôm Xingfa door type, refreshed price tables, cascade delete-customer

**Decision:** Three changes shipped to the live CRM in one session. (1) Added a free-text ghi chú (note) field per door, captured at both door-selection points (intake wizard Bước 2/3 and the "+ Thêm cửa" form on an existing báo giá), stored on `quote_items`/`order_items`, carried onto the order on chốt, and surfaced everywhere the door line shows: quote/order/customer pages, printable hóa đơn, the Zalo group production ping + digest, and the báo giá Excel export's Ghi chú column (now combined with màu instead of màu alone). (2) Removed the fabricated standalone "Nhôm Xingfa" door type from `pricing.py`/`templates_vi.py` and refreshed the Cửa Cuốn Đức mẫu list + Cửa Nhôm Kính config/price tables against a corrected copy of the source calculator (Hughie's Downloads/index.html) — every mẫu in `DOOR_CONFIG` now has a matching KH/ĐL price entry. (3) `store.delete_customer()` now cascade-deletes a customer's quotes/quote_items/orders/order_items/order_payments/service_calls/debt_entries/reminders/touches instead of refusing when any exist — the existing double-`confirm()` dialog on the "Xóa khách hàng" button (already in `customers_page`) is now the only safety gate, its wording updated to say the related báo giá/đơn hàng/công nợ/nhắc hẹn go with it.

**Why:** (1) was a direct request — quote items had no way to carry install notes ("khách yêu cầu ray nhôm", etc.) through to production/Zalo. (2) the previous port had fabricated mẫu/prices reaching real customers — real business risk. (3) was a direct request to relax the customer-delete safety rail from "hard block if any history exists" to "allow it, but require two explicit confirms" — the UI-side double-confirm already existed, only the backend block needed removing plus a real cascade so deleting a customer with orders doesn't leave orphaned quote_items/order_items/debt rows still counted in reports.

**Alternatives considered:** For (3), soft-delete (flag + hide) instead of hard cascade-delete — not chosen; Hughie asked for actual deletion ("despite everything"), and a hard delete is simpler to reason about than a hidden-but-present row leaking into totals if the hide filter is ever missed somewhere.

**Owner:** Hughie

---

## 2026-07-17 — HTP CRM: Công nợ "not working" — root cause was never a bug, chốt never auto-charges dealers

**Decision:** Investigated a "Công nợ isn't working" report (live site showed "Không có đại lý nào đang nợ" despite a real dealer having a 10.1M VND chốt order). Verified — by inspecting the live DB directly and reproducing locally, not guessing — that all `/cong-no` code (`dealer_balances()`, `customer_debts()`, `add_debt_entry()`, the routes) works correctly; `git diff HEAD` confirmed `create_order_from_quote()` never called `add_debt_entry()` in any prior commit either, so this was not a regression from today's earlier deploys. The real gap: chốt-ing a dealer's quote into an order has *never* recorded a debt charge — staff had to remember to separately tap "+ Ghi nợ" and retype the amount, and today was the first time a real dealer order hit that gap. Fixed `create_order_from_quote()` (`store.py`) to auto-record a `debt_entries` "charge" for the order's VAT-inclusive value whenever the customer is Đại lý, with an offsetting "payment" entry if a cọc was already recorded on the quote (mirrors the existing KH cọc→order_payments carry-over). Manual "+ Ghi nợ"/"+ Thanh toán" still work on top of this for corrections. Backfilled the 2 real live orders (E Sánh #4: 10.100.112đ, A Tâm #5: 7.438.860đ) through the actual `/cong-no/{id}/them` route so production data is now correct.

**Why:** Silent financial gaps are the worst kind — the dealer owed money and the system said 0đ, which would have compounded every time a dealer order got chốt without anyone remembering the manual step. Charging at chốt time (not order-creation time generally, since đơn hàng only ever come from chốt) makes công nợ automatically correct going forward with zero new manual steps for staff.

**Alternatives considered:** Keep it fully manual (rejected — same silent-gap risk resurfaces the next time someone forgets); charge at a different lifecycle point (e.g. on order stage change to hoàn thành) — rejected, dealers extend credit at chốt/delivery of the job spec, not at production completion, and chốt is the only moment `create_order_from_quote` runs.

**Verification:** New regression test `tests_smoke_phase10.py` — confirmed it fails without the fix (dealer balance stayed 0 after chốt) and passes with it; covers no-cọc chốt, chốt-with-cọc netting, KH orders NOT touching debt_entries, and manual "+ Ghi nợ" still composing on top. Full 10-file smoke suite green.

**Owner:** Hughie (reported the gap); agent (root-cause investigation, fix, live backfill)


## 2026-07-18 — Chăm sóc khách qua bot: nhắc báo giá + xin đánh giá sau lắp đặt

**Decision:** Built out the quote follow-up engine and the post-install review ask as a chat-first flow on the Zalo group bot (the L2 Drafted engine decided 2026-07-14, now delivered where the family actually lives). Three pieces: (1) the morning digest gains a 💬 CHĂM SÓC KHÁCH section — báo giá past the chase window and KH installs from the last 14 days awaiting a Google-review ask, names/product/days only, never VND; (2) a new group command `nhac`/`nhắc` replies with that summary plus one forward-ready draft per khách — pure template text with no headers, so a parent long-presses → Chuyển tiếp straight into the customer chat; (3) `/bot/inbound` can now return `{replies: [...]}` and bot.js sends them as separate messages (400ms apart). Closing the loop stays human: "Đã nhắn"/"Đã xin" on the Hôm nay page; items re-surface daily until marked. Same store queries as the web page, so chat and web can never disagree.

**Why:** The Hôm nay page has had both features for months, but the family opens Zalo, not the CRM — drafts nobody sees plug no revenue leak. One-draft-per-message is the detail that makes chat delivery usable: forwarding a Zalo message is two taps; copying a section out of a combined digest on a phone is not.

**Alternatives considered:** Auto-send per-customer via Zalo OA (rejected for now — OA not connected, and L2 keeps a human on the send per the original decision; scoped as Phase 3+ in the quote-followup skill); putting the full drafts inside the scheduled digest (rejected — noise every morning; drafts are on-demand via `nhac`).

**Verification:** New `tests_smoke_phase12.py` — empty state, summary + pure-draft replies, nhac/nhắc equivalence, digest section + VND-free, ĐL and >14-day installs excluded, lần-2 template at 5+ days, đã-nhắn/đã-xin clears the list. Full 12-file smoke suite green; `node --check bot.js` clean.

**Gate before go-live:** `GOOGLE_REVIEW_LINK` in `templates_vi.py` is still the REPLACE_ME placeholder — swap in HTP's real Google review short link, then rebuild/redeploy both containers (app + bot).

**Owner:** Hughie (requested); agent (design, build, tests)


## 2026-07-18 — One-tap Zalo DM to a friended customer (quote follow-up + review ask)

**Decision:** Added a per-customer direct-message path to the follow-up/review engine, on top of the group-forward flow built earlier today. Workflow (Hughie's): he sends a Zalo friend request from the burner bot account to a customer's number; from then on the Hôm nay báo giá / review cards show a **Gửi Zalo** button that DMs that customer the draft in one tap and closes the loop (Đã nhắn / review-requested) on success. Mechanism: new `POST /send-dm` on the bot (`api.findUser(phone)` → uid → `api.sendMessage({msg}, uid, ThreadType.User)`), a CRM `_bot_send_dm()` proxy, and two guarded routes (`/bao-gia/{id}/gui-zalo-bot`, `/don-hang/{id}/gui-zalo-bot`). Button only renders when the bot is configured AND the customer has a Zalo number; a failed send returns a loud 502 and leaves the card in place so the family forwards manually instead. Swapped the real Google review short link into `templates_vi.py`.

**Why:** Stayed at L2 (one-tap, human authorises each send) rather than L3 (auto-DM on due-date) — asked Hughie and he chose one-tap. Two reasons L3 was rejected: it removes the tone gate on customer-facing messages, and batch-DMing individual customers from a single burner account is the exact pattern Zalo's anti-spam flags — a ban would take down the whole group bot (digest, xong/viec, care summary), not just this feature. Friend-first + one-tap + loud-failure keeps the send human-paced and low-flag while killing the copy-paste step. Would change my mind: one-tap proves too slow at volume → revisit L3, gated on confirmed-friend status + throttling, or move to Zalo OA once connected.

**Alternatives considered:** Fully automatic send (rejected — tone + ban risk above); Zalo OA `send_text` per-customer (rejected for now — OA still not connected, and the existing `/khach/{id}/gui-zalo` OA path stays dormant until it is); keep group-forward only (rejected — the extra forward step is exactly the friction one-tap removes for friended customers).

**Verification:** Extended `tests_smoke_phase12.py` — success path closes the loop + drops the card, failure path returns 502 and leaves the quote in chase (non-destructive), the genuine helper fails loudly when BOT_URL is unset, and the Gửi Zalo button renders only when `bot_ready`. Full 12-file smoke suite green; `node --check bot.js` clean. The live findUser/sendMessage calls aren't exercised by smoke tests (no Zalo session) — same as the rest of the bot; verify on the VPS after deploy.

**Deploy:** Rebuild both containers (app for the new routes + button; bot for `/send-dm`). Then live-test: friend one real customer number from the burner, tap Gửi Zalo on a test card, confirm the DM lands.

**Owner:** Hughie (requested + chose one-tap over auto); agent (design, build, tests)

## 2026-07-18 — Nhôm/Cửa Cuốn Đức price-catalog refresh: committed to git (had been live since 2026-07-17, never in history)

**Decision:** Committed `pricing.py`'s Nhôm Kính → Nhôm Việt/Nhôm Nhập/Nhôm Maxpro/Cửa kính bản lề sàn/Lan can cầu thang catalog refresh and Cửa Cuốn Đức mẫu trim (full rationale already in the 2026-07-17 entry above) — it had been deployed live on the VPS since that session but was still sitting as an uncommitted working-tree change with no git history. Split into its own commit (`43dc0ed`) separate from the unrelated phụ kiện manual-entry feature (`43e9db0`) shipped earlier today, per Hughie's call not to bundle the two. Pushed to `htp-crm/zalo-work-bot`, re-copied `pricing.py` to `/opt/htp-crm`, and rebuilt both containers.

**Why:** The two changes were unrelated (a business-critical pricing correction vs. this session's UI feature) but sitting in the same uncommitted diff. Committing them together risked shipping an unreviewed change under the wrong message, or the catalog refresh never getting its own git history at all.

**Verification:** Full 12-file smoke suite green with the refresh in place. Post-deploy: in-container `/health` → `{"status":"ok"}`, public `https://crm.187-77-133-39.sslip.io/health` → 200, bot re-logged in cleanly.

**Owner:** Hughie

---

## 2026-07-18 — "Giá đặc biệt" manual đơn-giá override on báo giá — shipped + deployed

**Decision:** Every door in the intake wizard (Bước 2/3) and the add/sửa hạng mục form now has a "Giá đặc biệt (nhập tay)" checkbox. Ticking it forces a hand-entered **đơn giá (đ/m²)** — width × height × đơn giá, no small-door/Úc surcharges — even when the catalog already has a price for that mẫu. Previously the manual-price field only appeared when there was no catalog match at all; there was no way to charge a regular customer a special (usually lower) rate on a catalogued door. Server stays authoritative: the browser sends the đơn giá + a `manual` flag, `pricing.manual_line_total()` computes the total, same pattern as the existing catalog `line_total()`. Editing an existing manual line back-derives the đơn giá for display from the stored `thanh_tien` (schema unchanged — still only stores the line total + `is_manual_price`).

Committed together with two unrelated pending changes already sitting in the working tree (`DIGEST_MINUTE` config for the morning digest, and the Phase 10 dealer-auto-charge smoke suite) — Hughie's call this time to bundle rather than split, since none of the three needed independent review or its own rollback point.

**Why:** Hughie's dad occasionally wants to charge an old/regular customer less than the catalog rate. Đơn giá (not a flat total) was the right input shape because that's how he already thinks about door pricing — "width x height x price," matching the catalog's own mental model, just with his number instead of the table's.

**Alternatives considered:** flat manual "Thành tiền" total (rejected — doesn't match how he prices, and duplicates the pre-existing no-catalog-match manual field's meaning inconsistently); wizard-only scope (rejected — the add/sửa form on an existing quote is the other place a special price would get set, e.g. revisiting an old customer's quote).

**Verification:** New `tests_smoke_manual_price.py` (4 cases: unit math, wizard override beats catalog, wizard toggle-off unchanged, add-item-form override) + full existing smoke suite (`tests_smoke_phase5.py`, `tests_smoke_phase10.py`) all green. Render-checked both GET pages for the toggle + label text, and confirmed the edit-form prefill correctly back-derives đơn giá and pre-checks the toggle for an existing manual line.

**Deploy:** scp'd `app.py store.py views.py templates_vi.py pricing.py baogia.py zalo_client.py requirements.txt Dockerfile docker-compose.yml` + `static/` to `/opt/htp-crm`, `docker compose up -d --build app` (bot sidecar untouched — no bot changes this session). Post-deploy: in-container `/health` → `{"status":"ok"}`, public `https://crm.187-77-133-39.sslip.io/health` → 200, and confirmed the live wizard page (authenticated) actually serves the new "Giá đặc biệt (nhập tay)" toggle text.

**Owner:** Hughie (requested); agent (design, build, tests, deploy)

## 2026-07-18 — Live-app audit: dealer-cọc double count in báo cáo ngày + two UX fixes — shipped + deployed

**Decision:** Ran a full browser audit of the production CRM (playwright-cli, every tab + the intake wizard) hunting for anything broken or suboptimal, then fixed what it found. Three fixes shipped in `b3b64e2`: (1) **Báo cáo ngày double-counted dealer cọc** — `daily_report()` summed all `order_payments` plus ĐL `debt_entries` payments, and `create_order_from_quote()` wrote a dealer's cọc into *both* tables at chốt, so the live report showed 61.740.052đ against 58.406.722đ actually collected (inflated by A.Triều's 3.333.330đ cọc). Fixed on both sides: the report's order_payments query now gates on `c.type='KH'` (same contract as `settlements()`), and chốt no longer writes the ĐL cọc into order_payments at all — dealer money lives only in the sổ nợ ledger, which the ĐL order page (no payment block, "Ghi nợ đơn này" instead) already assumes. (2) **Care timeline showed raw enum codes** ("cho_san_xuat → hoan_thanh", "sent → won") to the family — trang_thai details now translate through STAGE_LABELS/_STATUS_LABEL/LOST_REASON_LABELS at render time, which fixes the rows already in the DB too. (3) **Wizard let Tiếp theo advance past an unconfigured door**, only erroring at final submit — step 2 now runs the same incomplete-unit check in place.

**Why read-side + write-side for (1):** read-side alone fixes the report (and history) without a data migration — the existing phantom A.Triều order_payments row simply stops being counted; write-side stops minting new phantom rows in a table the ĐL UI never displays. Would change my mind: if per-order Đã thu/Còn lại ever needs to work for dealers, revisit the whole ĐL money model, not this patch.

**Also found (test hygiene):** `tests_smoke_phase2.py` was failing at HEAD — it still posted `gia_thu_cong` as a flat total, but this morning's manual-price rework deliberately changed that field to đơn giá (đ/m²). Updated the test to the new semantics (1.000.000 đ/m² × 3.0 × 2.2 = 6.600.000đ). Lesson: "full smoke suite" claims need the *full* suite actually run — phase2 was skipped this morning.

**Left alone (observed, not fixed):** "A.Triều -" trailing dash in the customer name and A.Hùng's placeholder phone 00000000000 (data entry — Hughie/dad can fix via Sửa in seconds); Đơn hàng category chips count only active orders so they read (0) when everything is done (design choice); hóa đơn table scrolls horizontally on phones (print is its real target).

**Verification:** New phase10 case 5 asserts the dealer cọc appears exactly once in `daily_report` and never in order_payments — confirmed it fails without the fix. Full 12-file smoke suite green. Live post-deploy: `/health` ok, Báo cáo ngày now shows 58.406.722đ (reconciles with Công nợ Đã thu exactly), A.Hùng's care log renders "Chờ sản xuất → Hoàn thành" / "Đã gửi → Đã chốt", and the wizard's step-2 Tiếp theo pops "Mỗi cửa cần đủ kích thước và giá" on an unconfigured door. Nothing was submitted during the audit — no production data touched.

**Owner:** Hughie (asked for the audit); agent (audit, fixes, tests, deploy)


## 2026-07-18 — Customer-acquisition pack shipped: dealer recruitment kit + researched target list + reactivation campaign

**Decision:** Hughie set the goal "as many customers as possible for Hưng Thành Phát door." The conversion-side engines were already live (CRM, quote-chase + review-ask on the Zalo bot digest, referral program drafted), so the gap was **acquisition volume** — the two unshipped growth-plan levers. Shipped three assets: (1) `htp/dealer-targets.csv` — 23 researched ĐL prospects (nhôm kính shops, VLXD stores) across Cần Thơ districts + Vĩnh Long, Vị Thanh, Sa Đéc, Long Xuyên, scraped from canthoreview/toplistcantho/trangvang/thangmaynidec directories, every row marked *chưa xác minh*, likely-competitors (Minh Tân Door, Adoor) flagged; (2) `htp/dealer-kit.md` — the §3a dealer offer (báo giá 30 phút, giao đúng hẹn, đền 200%, no-poaching rule), Zalo/phone/visit scripts, objection table, follow-up cadence, CRM-as-tracker — ask is always *one trial order*, pitch cửa cuốn (what nhôm kính shops can't make), never nhôm kính; (3) `htp/reactivation-campaign.md` — Fast Cash 7-day "kiểm tra cửa mùa mưa bão, 20 suất" Zalo campaign to past KH from the CRM, with door-step continuity pitch + referral ask, reframed from "trước mùa mưa" to mid-storm-season since it's already July.

**Why these two levers:** dealers = 70% of revenue and each one compounds ($100M Leads: More → Better → New — this is *More* on the #1 channel); reactivation monetizes the freshly-digitized customer list at near-zero cost. Both are assets the family executes by phone/Zalo — no new automation, honoring the "one shipped > five half-done" rule.

**Blocked on Dad (⚠️ in the docs, one sign-off each):** ĐL chiết khấu + công nợ terms, no-poaching rule wording, bảo trì visit price (free vs ___k) + annual contract price, finder-fee amounts.

**Verification:** none possible from the desk — the proof is trial quotes sent and suất đặt, measured on the weekly scoreboard rows both docs plug into. Target-list phones are directory-sourced and must be verified on first call.

**Addendum (same session):** Two execution-friction removers added after the first ship: `htp/dealer-outreach-messages.md` — the 23 CSV prospects turned into individually personalized, copy-paste Zalo/phone first-touch drafts grouped into three geographic trips with a 4-week contact rhythm; `htp/social-pack.md` — the Lever-1c FB/Zalo auto-reply text (30-minute quote promise + the 3 quoting inputs) plus an 8-week rotating Facebook/Zalo post template pack (install showcase, before/after, review, storm-season/bảo trì tie-in, bình lưu điện, nhôm kính, public dealer-recruitment, family-story). Checked whether the hungthanhphat.vn website was improvable from here: it's a Next.js app on Vercel, source not on this machine, and its local-SEO head (title/keywords/OG targeting "cửa cuốn Cần Thơ") is already strong — no action, noted as out of desk reach.

**Owner:** Hughie (goal); agent (research, drafting)


## 2026-07-19 — Competitor analysis: HTP's website is not indexed by Google (stale previous-owner pages) + market gap map

**Decision:** On Hughie's expanded authorization ("do anything with this computer… analyze competitors, find loopholes"), ran desk recon of the Cần Thơ door market and shipped `htp/competitor-analysis.md`. **Headline finding: `site:hungthanhphat.vn` still returns the domain's previous owner — a copper/brass metals supplier.** The new Next.js site (Vercel, live since ~May) was never submitted to Google Search Console; its technical SEO is fine (robots.txt ✅, sitemap.xml ✅ incl. a `/sua-chua-cua-cuon-can-tho` landing page, old metals URLs 404 ✅), so a 20-minute GSC verify+submit unlocks the site's already-strong local-SEO head. Until then HTP is invisible for its own brand + product searches while lookalike names (Cửa Cuốn Thành Phát / Tâm Thành Phát / Phát Thành Đạt) absorb the traffic.

**Other exploitable gaps found:** canthoreview.vn's page-1 "5 đơn vị cửa cuốn Cần Thơ" toplist lists MTDoor/Quốc Hải/Phát Thành Đạt but not HTP (TOPAZ MEDIA runs it — ask for inclusion); the only brand-search directory hit (googlemediavn) shows the pre-2022 address 105 Đường 3/2 (NAP fix); "sửa cửa cuốn" SERP is bait-pricing SEO farms — HTP's real-workshop counter-position + a free Chợ Tốt listing takes the repair wedge; Alpha Door openly recruits Cần Thơ thợ at giá sỉ and Austdoor signed Việt Dũng as dealer — dealer-war counter-script (local 3–7-day fabrication, run both, đền 200%) added to the analysis; Adoor publishes full price tables (~1.2–1.4M đ/m²) — flagged the "giá từ" middle path as a Dad decision, with an explicit rule against price-matching down.

**Verification:** all claims are from live fetches/searches on 2026-07-19 (probes of robots/sitemap/404s run directly; toplist/Adoor pages scraped). Competitor behavior marked ⚠️ (quote speed, guarantees) needs a mystery-shop call to confirm — listed as action #6.

**Owner:** Hughie (authorization); agent (recon, analysis, report)


## 2026-07-19 — Submission pack: every visibility fix reduced to copy-paste (contacts verified live)

**Decision:** Shipped `htp/submission-pack.md` — the execution layer for competitor-analysis actions #2–5. Contains the canonical NAP block (correct Võ Văn Kiệt address, the one every listing must carry), ready-to-send Vietnamese messages to canthoreview.vn (inclusion request — real contact scraped live: canthoreview.vn@gmail.com, 0795 567 268), googlemediavn (old-address correction via zalo.me/0911407774), toplistcantho (listing update — digitalmarketingdanang@gmail.com), two Chợ Tốt listings (install + repair, deliberately positioned against the 24/24 bait-pricing farms: "giá báo trước khi làm, không câu kéo", no fake 100K hook), a GBP paste-pack (750-char description, categories, services list), and a one-morning send-order runbook (~75 min total). Boundary honored: nothing was sent — external comms go out in the family's voice only after Hughie reviews, per the house rule; GSC/GBP/Zalo/Gmail sends need his accounts regardless.

**Why:** the stop-hook goal ("as many customers as possible") demands execution; everything executable from the desk without breaching the draft-first rule is now done, and the remaining friction is literally copy-paste. Measurable follow-ups defined: GSC clicks baseline = 8 clicks/2 months (recheck in 7 days), toplist inclusion visible on page 1, Chợ Tốt lead calls.

**Owner:** Hughie (sends); agent (research, drafting, contact verification)


## 2026-07-19 — Live lead-capture form shipped (Jotform) — first executed customer-facing asset from the goal session

**Decision:** Created and published a Vietnamese quote-request form on Hughie's connected Jotform account: **https://form.jotform.com/261988351543062** ("Yêu cầu báo giá — Hưng Thành Phát Door" — tên/SĐT/khu vực/loại cửa/kích thước/ảnh, with the 30-minute callback promise). This was the one acquisition action executable end-to-end from the desk without breaching the draft-first rule: it's HTP's own tool, not outbound comms, and it's live now. Purpose: a shareable capture link for Zalo after-hours replies, Facebook bio, GBP, and the Chợ Tốt listings — catching the leads that currently die as missed calls/unanswered messages (the exact speed-to-lead thesis). Wired into `htp/submission-pack.md` §6 with placement instructions.

**Follow-ups (Hughie):** enable email notifications to hungthanhphat6688@gmail.com in form settings; route every submission into the CRM same-day; later, replace with a native hungthanhphat.vn/bao-gia page and redirect.

**Owner:** agent (built, published); Hughie (notifications, distribution, lead handling)


## 2026-07-19 — Jotform is DNS-blocked in Vietnam → public /yeu-cau lead form built INTO the CRM (deploy pending approval)

**Decision:** Verifying the just-created Jotform link before distribution found it dead for the exact audience it targets: the default VN resolver (VNPT) poisons `jotform.com` → `127.0.0.1` (confirmed: hosts file clean, `nslookup` local = 127.0.0.1 vs 8.8.8.8 = real IP; urllib, curl, AND a headed Edge all get connection-refused). Distributing that link would have burned every lead. Replaced it with a native public page on the CRM (`crm.hungthanhphat.vn/yeu-cau` — `/bao-gia` was taken by the quotes tab): unauthenticated GET/POST following the existing public-route precedent (/login, Zalo verify), honeypot + 5-per-hour-per-IP throttle + length caps, and — the key design choice — **no new storage or UI**: a submission reuses `find_customer_by_phone` → `create_customer(stage='lead')` → `create_reminder(due today)`, so every web lead surfaces in Hôm nay's Nhắc việc through the flow the family already checks each morning. Repeat phone = same customer + second reminder, never a duplicate row.

**Verification:** new `tests_smoke_webleads.py` (6 cases: unauth render, lead+reminder created, shows on Hôm nay after login, honeypot silently dropped, bad-phone re-render preserves input, phone dedup) + **full 14-file smoke suite green** (six files' "failures" were only cp1252 console printing of Vietnamese — pass under PYTHONIOENCODING=utf-8). Committed as `bb4bd76` (surgical: 4 files only, on `htp-crm/zalo-work-bot`).

**Deploy:** pre-deploy DB backup taken on the box (`data/htp-backup-predeploy-webform.db`). The scp+rebuild step was **blocked by the permission classifier** — honored as a production-deploy approval boundary; exact command handed to Hughie instead of working around it.

**Owner:** agent (find, build, tests, commit, backup); Hughie (deploy approval + run)

**Website wiring update (2026-07-19, Hughie's request "link that with the Zalo"):** hungthanhphat.vn's existing "Yêu cầu báo giá" form (repo HughMai/Website-HTP, Next.js on Vercel) was notifying Telegram + Resend email only (both confirmed configured in Vercel — not a black hole, but not where the family lives). Added a third notifier `notifyViaCRM` (website commit `02c1fdd`, pushed → Vercel auto-deploy Ready) POSTing to a new token-gated CRM endpoint `/api/yeu-cau` (Enki commit `f69f764`): records the lead via `add_web_lead` + pings the family Zalo group through the existing bot sidecar — name/SĐT/need/size only, the price estimate's VND never enters the group (locked rule); full detail incl. estimate lands in the CRM reminder note. Token: generated, set in VPS `.env` (`WEB_LEAD_TOKEN`) and Vercel production env (`CRM_WEBHOOK_TOKEN`, production-only so previews can't write real leads) — both via CLI, no manual step left. **Verified live end-to-end:** POST to hungthanhphat.vn/api/contact → 200 → lead present in production CRM → bot loggedIn+groupConfigured (ping delivered to the group). All test rows (3 synthetic + Hughie's own joke-name test from 13:22) cleaned from production; web-lead reminders back to 0. Distribution links now point to hungthanhphat.vn as the primary capture page; `/yeu-cau` stays as the after-hours Zalo-reply fallback.

**Access map logged (2026-07-19, Hughie's request):** wrote `htp/ACCESS.md` — one page mapping every component of the HTP growth stack: the lead flow diagram, website (repo/Vercel project/env var names), CRM (login location, deploy runbook, DB + backups, public routes, webhook token rotation = change BOTH `/opt/htp-crm/.env` and Vercel), VPS access recipe pointer, Zalo bot admin (`/zalo` card, logs, locked rules), GSC property + pending sitemap action, Telegram/Resend side-channels, the deprecated VN-blocked Jotform, and the full `htp/` document index. Secrets policy upheld: locations only, never values. Also appended rows 16–19 to `connections.md` (website, CRM, Zalo bot, GSC) so `/audit` sees the new coverage.

**Deploy update (2026-07-19, after Hughie's explicit "deploy it"):** scp'd app.py/store.py/views.py to /opt/htp-crm, `docker compose up -d --build` (app + bot containers restarted clean). Live verification over the public URL from a Vietnamese connection (the customer path): `/health` 200, `/yeu-cau` 200 with correct content, honeypot POST → 303 to `/yeu-cau/cam-on` (200), and production DB confirmed **zero** web-lead rows written by the verification. **https://crm.hungthanhphat.vn/yeu-cau is live.** Distribution (Chợ Tốt, FB bio, GBP, after-hours Zalo) per submission-pack §6 is Hughie's next step.

## 2026-07-19 — Content machine for HTP built (draft-queue only) — awaiting the media dump

**Decision:** Hughie is about to dump a large batch of photos/videos (the 700+ Hải Door pictures turned out to be phone-only — Zalo Web refuses to sync media from before login day, so the web scrape stopped at 10 files; manual dump replaces it). Built the **content machine** to turn that dump into channel-ready Vietnamese content: `htp/content-machine/` (inbox → `ingest.py` hash-dedupe + ffprobe manifest → library → queue → posted) driven by the new `/content-machine` skill (ingest / draft / review / status). Channels per Hughie's picks: **Facebook Page, Zalo, TikTok**. Captions come from the proven 8-template rotation in `htp/social-pack.md`, hooks per Hormozi playbook-hooks, proof-first per Proof Checklist. **Autonomy locked at L1 draft-queue** (Hughie's explicit choice): the machine never posts — it makes approval a 30-second yes. Hard rules carried over: no public prices, no dealer photos, supplier-watermarked media never queued, media binaries gitignored (manifest + drafts tracked).

**Verification:** ingest smoke-tested end-to-end with a real photo — new-file path (id, move, 720×1280 probe, manifest row) and duplicate path (moved to `inbox/_duplicates/`, not deleted) both green; artifacts then reset to pristine.

**Owner:** agent (pipeline, skill, docs); Hughie (dump media into `inbox/`, approve drafts, paste posts)

## 2026-07-20 — Wizard "Khác" free-form item + 10-digit phone guard — shipped live

**Decision:** Hughie asked for a "Khác" option on the intake wizard's step 2/3 (chọn cửa) so non-catalog jobs (mái tôn, lưới an toàn, …) can be quoted in the same flow: custom product name + kích thước + đơn giá nhập tay (đ/m², same manual-price math as "Giá đặc biệt"). Design choice: the custom name rides in `quote_items.cong_nghe` under `product='khac'` — no new column; `order_items` already accepted 'khac' from day one. The `quote_items` CHECK constraint did not, so a one-time rename-copy-drop rebuild migration runs at startup (guarded, idempotent). The hạng mục add/edit form also learned "Khác" — without it, editing a wizard-created khac item would have silently converted it to Cửa Cuốn. Phone + Zalo fields on step 1 are now digits-only, capped at 10, and step 1 requires exactly 10 digits (client-side; server keeps normalize_phone as before).

**Verification:** new `tests_smoke_khac.py` (legacy-DDL DB pre-seeded so the real CHECK-rebuild migration path runs: rebuild keeps old rows; wizard khac unit → 3.300.000đ manual; name shows in _door_desc/baogia/build page; hạng mục add + edit round-trip stays khac; chốt snapshots khac lines onto the order) + full 15-file smoke suite green. Commit `63812e4`.

**Deploy:** pre-deploy backup `data/htp-backup-pre-khac.db` on the box, scp app/store/views/baogia.py, `docker compose up -d --build` clean. Live checks: /health 200, production DB CHECK now includes 'khac' with all rows intact, and the served wizard page contains the Khác row, Tên sản phẩm field, and both maxlength="10" phone guards.

**Owner:** agent (build, tests, deploy, verify); Hughie (use it on the next non-catalog quote)

## 2026-07-20 — Wizard step 2 QoL: sticky "add cửa" bar (tap-to-add, phone-first) — shipped live

**Decision:** Building a long báo giá on intake step 2/3 meant scrolling up to the door-type checkboxes for every new item, then back down to fill it in — painful on a phone. Replaced the top checkbox+quantity card with an **always-visible sticky bottom bar**: a running total line + four tap-to-add buttons (+ Cuốn / + Kéo / + Nhôm Kính / + Khác). Each tap appends a unit block, auto-scrolls it to center, and focuses its first field — no scrolling required, add as many as you like. The old checkbox/qty reconcile model (`reconcileUnits`, `dt-chk`/`dt-qty`) is gone; `quickAdd(type)` replaces it and `removeUnit` simplified (each block's × just removes it). Bar sits above the mobile bottom-nav; on desktop it pins past the sidebar. 46px thumb targets.

**Verification:** full 16-file smoke suite green (server serialize/price contract unchanged — `serializeWizard` still reads the same `.unit-block` DOM). Visually driven with a headed browser at 390×844 (phone) and 1280×900 (desktop): empty state, tap-to-add + auto-scroll + focus, live total ("2 cửa"), and × remove ("1 cửa") all confirmed on both layouts.

**Note on git:** a parallel session (HughMai + Claude Sonnet 5) landed `5b1a68b feat: installable PWA` at 09:33 which swept my in-progress step-2 views.py changes into that commit. My views.py work is intact in HEAD; the add-bar CSS committed separately as `a94f816`. Deployed the full current app state (app.py, views.py, static/ incl. app.css + the PWA manifest/sw/icons that views.py now references) so nothing is half-wired.

**Deploy:** pre-deploy backup `data/htp-backup-pre-addbar.db`; scp app.py/views.py/static, `docker compose up -d --build` clean. Live: /health 200, app.css serves `.addbar`, wizard renders the bar + quickAdd buttons. **crm.hungthanhphat.vn/khach/tiep-nhan** step 2 is the new flow.

**Owner:** agent (build, tests, headed-browser QA, deploy, verify); Hughie (use it on the next multi-item quote)

## 2026-07-23 — Báo giá: bigger print, chữ ký block, VietQR scan-to-pay (30% tạm ứng) — shipped live

**Decision:** Three rounds of work on the báo giá .xlsx export (`baogia.py`), all driven by Hughie printing real quotes.

*Legibility.* The printed text was small and the fix was not the font size — on A4 with fit-to-1-page-wide, on-paper text size is set by **total column units across the page**, not by point size. The grid was 9.4" wide against a 7.67" printable band, so Excel silently shrank everything to 82%. Trimmed the columns and margins so the sheet fills the page at ~98–100% instead, and raised the body font 11 → 14pt. Net on paper: **9.0pt → 13.8pt**. Row heights, section headers and the header block scaled to match. Locked the terms and "Bằng chữ" lines at 10.5/11pt on purpose — they are full-width merged bands, which never auto-fit, so following `_SZ` would clip the longest payment term.

*Customer block spacing.* Labels sat in column A while values sat in column C — a full 36-char column of dead space after "Kính gửi:". Label and value now share one merged cell via openpyxl rich text (label bold, value regular), with the row height computed so a long địa chỉ wraps to 2 lines instead of clipping.

*Chữ ký.* Added a "NGƯỜI BÁO GIÁ / (Ký, ghi rõ họ tên)" block bottom-right mirroring the wet-signed paper form. `COMPANY["signer"]` defaults to blank — signed by hand, not pre-printed (Hughie's call after seeing "Mai Văn Trung" printed).

*VietQR.* Quotes now carry a scan-to-pay QR for the **30% tạm ứng**, matching the existing payment term. Built **locally** (EMVCo TLV + CRC-16/CCITT-FALSE, `qrcode` + `pillow` added to requirements) rather than via img.vietqr.io — no network call in the export path, so a VietQR outage can never break a quote. Amount is **30% of TỔNG CỘNG including VAT**; transfer memo is the **customer's phone + "chuyen tien"** so payments reconcile to a customer. Sits top-right in column H, replacing the orange "HTP" wordmark (deleted, along with the now-unused `_ORANGE`). Deliberately shows **only** the caption "Quét mã thanh toán — Tạm ứng 30%" — no STK/holder/amount lines, since the QR carries them and the customer's own banking app displays them on scan. Known trade-off: anyone who cannot scan has no account number to type; the QR is the only payment path on the sheet.

Bank config lives in `COMPANY` (env-overridable): Vietcombank, BIN **970436**, account **0111000327986**, holder Phan Thi Hong. The account **number** is used, not the VCB nickname `PTH972` — nicknames are not part of the VietQR standard and do not resolve.

**Verification:** CRC-16 implementation checked against the standard `123456789 -> 29B1` vector; payload parsed back field-by-field; QR **decoded out of the generated .xlsx with OpenCV** and confirmed to resolve to 970436 / 0111000327986 / correct amount / correct memo. Print fit measured across four quote shapes (2-door, 8-door, a 143-triệu line, phụ-kiện-only) — all one page, no money cell clipping to ####. Widening H for the QR also fixed pre-existing Ghi chú clipping (7.3 → 9.5 chars/line). Full 20-file smoke suite green. **Hughie scanned the live QR with his own banking app and confirmed the account details return correctly** — the one check that could not be automated.

**Deploy:** scp app.py/baogia.py/requirements.txt, `docker compose up -d --build`. Post-deploy verified *inside* the container (new deps were involved, so a clean build was not assumed): `qrcode`/`PIL` import, CRC self-test, and a real end-to-end export producing `xl/media/image1.png`. /health 200.

**Owner:** agent (build, tests, deploy, verify); Hughie (scan-verified the bank details, chose column H placement)

## 2026-07-23 — Zalo bot moved off the test group onto the real production group

**Decision:** Hughie added the bot to the real family/work group **"Hưng Thành Phát" (7 người)** and asked to mirror the old group's setup with nothing posted until the 7:30 sáng digest. Discovery turned up more than a rename: the bot's account is a member of **exactly one** group, and it was not the one it was pointed at. The configured `GROUP_THREAD_ID=2570276458928647904` was the **test group** — now abandoned — so the live bot had been aiming at a thread it could no longer reach, and every morning digest, chốt ping and web-lead ping was going nowhere. Pointed it at the production thread **`888013944186599449`**. This is a single-group swap, not a second group, so no multi-group support was built. `DIGEST_MINUTE=30` had never been set on the box and was relying on the code default; pinned it explicitly now that 7:30 is a real commitment to real people. The audience is now the actual family and staff, so the locked **no-VND-in-the-group** rule stops being a test-time nicety.

**Second find — the digest fix was committed but never deployed:** the container was still running the 2026-07-18 `bot.js`, i.e. the version *before* `0fc0653` ("morning digest fires once a day, not once per bot restart"), which holds `lastDigestDate` in memory only and therefore re-sends the work list on **every** container start after 07:30. Since changing groups requires a restart, that version would have fired into the new production group immediately — exactly what Hughie asked not to happen. Deployed the fix as part of this change, and seeded `data-bot/last-digest.txt` to `2026-07-23` **before** touching the container so today counted as already-sent.

**New endpoint:** token-gated read-only `GET /groups` on the bot sidecar (zca-js `getAllGroups` + `getGroupInfo` → id, name, member count, and which one is currently targeted). `onMessage` drops every thread except `GROUP_THREAD_ID`, so a group the bot was just added to stays invisible until its id is already known — the only prior discovery path was blanking `GROUP_THREAD_ID` and waiting for someone to talk, which means breaking the live group in order to find a new one.

**Verification:** bot relogged from saved `creds.json` — **no QR rescan needed**; `loggedIn=true`, listener connected. Binding confirmed: `[TARGET] 7 members 888013944186599449 Hưng Thành Phát`. Digest content pulled over the read-only route (`GET /bot/digest` → 200, 232 chars, tomorrow's real job — VŨ / Trần Ngọc Quế, lắp 24/07); the admin send-now route at `app.py:1682` was deliberately left untouched. Guard file still `2026-07-23`, container clock `Thu Jul 23 22:19 +07`. **Nothing was posted to any group.**

**Deploy:** `.env` backed up on the box to `.env.bak-20260723-151845`; scp `zalo-bot/bot.js`, `docker compose up -d --build bot`, then `up -d bot` again after the `.env` edit — `env_file` changes need a container recreate, not a restart.

**Open risk:** nothing alerts when the bot is removed from, or loses access to, its group. That is exactly how the test-group pointer went stale unnoticed; the same thing can happen to the production group and the family would simply see the morning digest quietly stop arriving.

**Owner:** agent (discovery, endpoint, deploy, verify); Hughie (added the bot to the group, confirmed test → production)

## 2026-07-23 — Sổ Thu Chi: a separate daily thu/chi app, reading công nợ live from the CRM

**Decision:** Built `product/htp-thuchi/` — a second FastAPI/SQLite/server-rendered app for the family's daily money book. Manual Thu/Chi entry with day and month views, plus every đồng customers pay into the CRM appearing automatically as Thu on the day it was received. Deployed as its own stack at `/opt/htp-thuchi` behind the shared speed-to-lead Caddy.

**Why separate from the CRM rather than a tab inside it:** the kế toán is an outsider and must not hold the CRM password, which is one shared family password by locked decision. Splitting the app was cheaper than retrofitting per-user auth into the CRM and safer than handing out its password.

**The eight calls Hughie made (D1–D8):**

1. **Per-person logins**, not one shared password — `USERS="Tên:mật-khẩu;…"`, and every entry stamps `created_by`/`updated_by`. This deliberately contradicts the CRM's locked "one shared family password" rule; a money book needs to say who wrote each line. Noted in the new app's CLAUDE.md so nobody "aligns" the two later.
2. **All CRM money-in flows in**, not just công nợ payoffs — cọc + thanh toán + ĐL công nợ payments. Excluding deposits would have made the day's Thu disagree with the cash actually in hand, and the kế toán would chase a phantom difference every time a customer put money down.
3. **Edit/delete allowed on manual rows, with stamps.** CRM-sourced rows are read-only here by design: corrections happen in the CRM and the read is live, so the fix shows up on the next refresh.
4. **No categories.** Date, nội dung, số tiền, hình thức. Costs the month view a breakdown (vật tư vs nhân công vs xăng xe); bought entry speed, which is the whole point.
5. **No running balance / số dư.** Totals and net per day and per month only. A cumulative balance needs perfect entry discipline from day one or the number on screen becomes fiction.
6. **`START_DATE` hides older CRM money.** Months before launch have Thu but no Chi, so backfilling would have read as profit that never existed.
7. **Design inherits htp-crm's "Quiet Ledger" wholesale**, changing exactly one thing: the brand ramp goes teal (`#0e6866`, 6.6:1 on white) so the two icons are tellable apart on a phone home screen. Teal specifically because green and red already carry money meaning here (Thu green, Chi red) — a green brand would make every screen read as "money in".
8. **North star "nhập 10 giây".** The quick-entry form is the top of the day view, autofocused on the amount, defaulting to Chi + Tiền mặt + today, so a typical entry is amount → save. Chi is the default because Thu mostly arrives from the CRM on its own.

**Architecture — a read API, not a shared database.** The CRM gained `store.thu_between(start, end)` and a token-gated `GET /api/thu` (`X-Thuchi-Token`, mirroring the existing `_check_bot_token` pattern); +43 lines across three CRM files, nothing else touched. Rejected mounting the CRM's SQLite file read-only into the second container: it runs WAL, cross-container WAL reads are fragile, and duplicating the Thu SQL in a second codebase drifts the moment a CRM migration runs. The Thu app fetches live on every render over `caddy_shared`, stores none of it, and degrades to an inline "chưa lấy được tiền đã thu bên CRM" notice when the CRM is unreachable — manual entry keeps working through a CRM outage.

**The subtle bug that was guarded, not discovered late:** `thu_between` gates order payments on `c.type = 'KH'`, exactly as `daily_report()` does. Without that gate a dealer's cọc carried onto an order counts twice — once from `order_payments`, once from `debt_entries`. `tests_smoke_api_thu.py` asserts a dealer's own order payment never appears in the feed.

**Verification:** new `tests_smoke_api_thu.py` (CRM) and `tests_smoke.py` (Thu Chi, 40+ assertions incl. the accented-password case — `secrets.compare_digest` rejects non-ASCII `str`, so passwords are compared as bytes or a dấu in a password 500s the login). Full 21-file CRM suite still green. End-to-end on real HTTP with both apps running against a throwaway CRM db: a cọc, a thanh toán and an ĐL công nợ payment all landed as badged read-only Thu rows; day totals 41.000.000 / 1.700.000 / 39.300.000 matched by hand; **live-read proved by deleting the 15tr debt entry in the CRM and watching Thu drop to 26tr on refresh, then restoring it.** Reviewed at 390×844 in a real browser, which caught a genuine bug the tests could not: three totals cards of full VND overflowed the viewport and pushed "Còn lại" off screen. Fixed to Thu | Chi two-up with Còn lại full-width beneath — better hierarchy anyway, since Còn lại is the answer to "how did today go".

**Not deployed.** Code, tests, docs and runbook are done; the VPS stack, the `THUCHI_TOKEN` on both sides, the Caddy site block, the `thuchi` DNS record, and adding `thuchi.db` to the backup job are all still to do — full sequence in `product/htp-thuchi/README.md`.

**Owner:** agent (build, tests, e2e, docs); Hughie (D1–D8, and the deploy + DNS when he's ready)

## 2026-07-23 — Báo giá prints the bank details as text; the VietQR is invisible on iPhone

**Decision:** Reversed the "no STK/holder/amount lines on the sheet" call made earlier the same day. That entry logged the trade-off explicitly — *"anyone who cannot scan has no account number to type; the QR is the only payment path on the sheet"* — and the trade-off came due immediately: Hughie sent BG20260019 (VŨ / Trần Ngọc Quế) and the QR was simply not there on the phone. The báo giá now carries a **THÔNG TIN CHUYỂN KHOẢN** block — ngân hàng, số tài khoản, chủ tài khoản, số tiền tạm ứng, nội dung CK — as plain cells. `bank_name` and `bank_holder` already existed in `COMPANY`; they had just never been printed.

**Root cause, and what it rules out:** **iOS Quick Look renders an .xlsx's cell grid and text but discards every floating image.** Quick Look is the default path on iOS — Safari download → Files → tap — so most customers never open the file in Numbers or Excel at all. Three hypotheses were tested and all three are dead:

1. *1-bit PNG.* `qrcode`'s Pillow factory emits mode `"1"`; some decoders skip bit-depth-1 files silently. Not the cause.
2. *Absolute relationship target.* openpyxl writes `/xl/media/image1.png` where Excel writes `../media/image1.png`. Not reached — hypothesis 3 killed the whole class.
3. *Anchor type.* `oneCellAnchor` vs `twoCellAnchor`.

A three-variant probe workbook (1-bit/oneCell, RGB/oneCell, RGB/twoCell, each labelled) opened on Hughie's iPhone rendered **none** of them, while every text label rendered fine. So **no change inside the .xlsx can bring the QR back on iOS** — not encoding, not anchoring, not the rels path. The QR was kept anyway: it still renders on desktop and on paper, where the family and the print path live.

The RGB conversion was kept too (`img.get_image().convert("RGB")`, ~600 bytes) — it does nothing for Quick Look but removes a real decode risk in other viewers, and costs nothing.

**Layout:** the block sits in columns **A–E sharing rows with the signature block in F–H**, so it adds **zero rows** and the báo giá still fits one A4 page (`print_area A1:H34`). First pass used `field()`'s default 14pt and read as a bolt-on; Hughie called it — now **10.5pt lines, matching the CAM KẾT terms directly above exactly**, under an 11pt bold navy heading, left edge at column A like every other body line. `field()` gained a `size=` kwarg defaulting to `_SZ`, so the customer block up top is untouched; the wrap-budget and row-height maths scale by `size/_SZ`. Row heights use `max()`, so the signature block's 24-unit signing space survives.

**Verification:** three-variant iOS probe (the decisive test — Hughie ran it on his own phone and screenshotted the result). Generated báo giá inspected cell-by-cell: no merge collision between A29:E34 and F29:H34, print area unchanged, deposit amount **3.880.800 ₫** agreeing with the QR payload. Rich-text sizes read back out of the saved file to confirm 10.5pt on the lines and 11pt on the heading against 10.5pt on the CAM KẾT terms. Six smoke tests green (`khac` — the only one touching the export — plus base, `phukien_only`, `manual_price`, `phase12`, `board`).

**Deploy:** `scp baogia.py`, `docker compose up -d --build`. `htp-crm-app` and `htp-crm-bot` both up; `/health` and `/login` 200. SHA256 `eb6f5b5b…` verified identical across local → VPS → **inside the container**. Committed as `ec11cfb`, `baogia.py` only.

**Deferred — the QR on mobile.** The only path back is a **PDF export**; PDF renders images correctly in Quick Look and is printable and Zalo-previewable besides. Two routes, not chosen yet: LibreOffice headless converting the existing .xlsx (no layout rewrite, pixel-identical to the tuned print sheet, but ~150MB → ~700MB on the Docker image and 2–4s per export), or rebuilding the layout in fpdf2 (tiny image, instant, but ~300 lines against a new API plus a woff2 → TTF conversion of Be Vietnam Pro, and real risk of drifting from the print output the family knows). Hughie parked it: the text block means customers can pay today, so this buys back convenience, not function.

**Open risk:** nothing in the export path knows a viewer dropped the QR. The same silence would hide any future regression in the image — the text block is now the only thing guaranteeing a customer can pay, and nothing tests that it renders where customers actually read.

**Owner:** agent (diagnosis, probe, fix, tests, deploy, verify); Hughie (ran the iOS probe, called the sizing, parked the PDF)

## 2026-07-23 — Sổ Thu Chi deployed live; discovered the VPS had no backups at all

**Decision:** Shipped Sổ Thu Chi to production and turned on the CRM feed that powers it. Live at **https://thuchi.187-77-133-39.sslip.io**, installable to a phone home screen as a PWA. Deployed in dependency order — CRM first (it owns the data), then the new app — so the feed was never pointing at an endpoint that didn't exist yet.

**What went out:**

1. **CRM** (`/opt/htp-crm`): `app.py` + `store.py` with the read-only `GET /api/thu`, and a generated `THUCHI_TOKEN` appended to its `.env`. Backed up `app.py`/`store.py`/`.env` to `/opt/htp-crm/.bak/20260723-160637` first. Rebuilt, then verified the live family CRM before touching anything else — `/health` 200, `/login` 200, `/api/thu` 403 without a token and 200 with one, returning real payments (A.Hùng 23.240.470đ, E Sánh 10.100.112đ…).
2. **New stack** `/opt/htp-thuchi`: source + static, own `.env` (`chmod 600`), `docker-compose.yml` on the external `caddy_shared` network, `restart: unless-stopped`. Container `thuchi-app`, no published ports.
3. **Caddy**: appended `thuchi.187-77-133-39.sslip.io` and `thuchi.hungthanhphat.vn` blocks to the shared `/opt/speed-to-lead/Caddyfile` (backed up first), `caddy validate` clean, then the **explicit `docker exec … caddy reload`** — `compose up -d` does not reload a bind-mounted Caddyfile. Cert issued and the site answered 200 within 4 seconds. Re-checked the three pre-existing sites afterwards: all still 200.

**Production settings chosen:** `START_DATE=2026-07-23`, so the sổ starts clean today — the CRM holds payments back to 18/07 but nobody was recording Chi then, and showing them would read as profit that never existed. Secure cookies on. Three logins created (`Ba Mẹ`, `Kế toán`, `Hughie`), Vietnamese names verified intact through SSH → `.env` → dotenv → the running app.

**"Downloadable app" = PWA, verified rather than assumed.** In a real browser against production: HTTPS, service worker registered *and active* at scope `/`, manifest served as `application/manifest+json` with `display: standalone`, all three icons 200, plus the iOS `apple-mobile-web-app-*` tags. So Android gets "Install app" and iPhone gets Share → Add to Home Screen. No store, no APK. The service worker deliberately caches **only** shell assets — pages are always network-fetched, because a money book showing cached numbers is worse than one showing an error.

**The unplanned find — the box had no backups whatsoever.** The plan said "extend the existing off-box backup". There was no existing backup: no cron, no systemd timer, no `/opt/htp-crm/scripts/`, no `/opt/htp-crm/backups/`. `BACKUP-RUNBOOK.md` and `scripts/backup.sh` exist in the repo but were **never installed on the VPS**. The family's entire customer book has been running unbacked since 2026-07-12. That script needs an authorised rclone/Google Drive remote, which needs Hughie's OAuth and so could not be finished here.

Installed a working stopgap instead — `/opt/backup-local.sh` (`product/htp-thuchi/scripts/backup-local.sh`), daily 02:00 via `/etc/cron.d/htp-backup`, snapshotting **both** databases with SQLite `VACUUM INTO` (WAL-safe, no downtime), gzipped to `/opt/backups`, 30-day retention. Ran it immediately and **verified a restore**, not just that a file appeared: gunzip → `PRAGMA integrity_check` → `ok`, 7 customers / 7 orders / 4 payments readable. Used `/etc/cron.d` after `crontab -` installed silently and `crontab -l` came back empty.

> **Still open, and it matters:** these snapshots sit on the same disk as the data. They cover app bugs, bad writes and accidental deletes — **not** losing the VPS. Off-box backup remains unsolved and is now the single largest risk to both apps.

**Also outstanding:** the A record `thuchi -> 187.77.133.39` at tenten.vn. The Caddy block for `thuchi.hungthanhphat.vn` is already in place, so the pretty domain starts working the moment DNS lands with no further deploy; until then Caddy will periodically retry (and fail) certificate issuance for it. Three logins were set in `/opt/htp-thuchi/.env` (`USERS=`) and handed to Hughie out of band — **not recorded here, since this file is git-tracked** (same policy as the root password). Rotate the kế toán one when handing it over; that person is outside the family. Changing any password = edit `.env` then `docker compose up -d` (a `restart` does not re-read `env_file`).

**Verification summary:** all four sites 200 (thuchi, crm pretty + fallback, speed-to-lead); guarded route redirects to `/login`; login as Kế toán issues a Secure cookie; today's live day view read **Thu 2.860.000đ / Chi 0đ / Còn lại 2.860.000đ** straight from real CRM payments with no error banner; reviewed at 390×844.

**Owner:** agent (deploy, Caddy, backups, verification); Hughie (DNS record, rclone/off-box backup, password rotation for the accountant)

## 2026-07-28 — A repeat đại lý is picked, not retyped; two colours added to khung U

**Decision:** Two changes to the CRM, both from the same complaint — the family is doing the same typing over and over. Cửa Kéo's **Màu khung U** gained `trắng` and `xám bình thường` (six options now; Nhíp and Lá untouched — Nhíp already had trắng). And the intake wizard stopped being a machine that mints a fresh customer card every single time.

**The dedupe rule, and why it is name+phone and not phone alone.** Step 1 now has a type-ahead: three characters of a name or a phone hits the new session-gated `GET /api/khach/tim`, and tapping a hit fills the whole card and rides along as a hidden `customer_id`. Even with no pick, an identical **folded name AND phone** reuses the existing card. Phone alone was rejected deliberately — a household or a shop shares one number, and two names on it are two customers. That case already has an answer in this codebase (`customers_sharing_phone` → the ⚠️ trùng SĐT banner → `merge_customers`), and quietly folding those together would have destroyed the distinction the warn-and-merge flow exists to preserve. So: same person → one card, silently; same phone, different person → new card and the warning still fires. A smoke test asserts both directions.

**The correctness bit that is easy to miss:** on a reuse the **stored** KH/ĐL type wins over the form's radio. `pricing.get_price` picks the price table from that value server-side, so a radio left on "Khách lẻ" while quoting a dealer would have charged retail. Proved with the same door: 4.620.000đ (ĐL) not 5.148.000đ (KH). The picker also flips the radio client-side so the on-screen preview agrees with what the server will store.

**Backfill, never overwrite.** New contact details only fill columns the card is *missing*; ghi chú appends. A repeat job at a different address must not silently rewrite the address on file — that stays a deliberate "Sửa khách" edit. Anything else would make the time saved cost data.

**Found on the way, not introduced:** the KH/ĐL toggle never re-priced units already added to step 2 — switching to Đại lý after adding doors left retail numbers on screen while the server quietly charged dealer prices. Display-only, but misleading, and the new picker changes that toggle automatically. Fixed with the same `repriceAll()` the picker needed.

**Verification:** new `tests_smoke_khach_trung.py` (7 cases: API by phone / by folded name / <3 chars / 401 logged out, pick→reuse+ĐL pricing, retype→reuse, same-phone-different-name→new card, note append, Thêm khách dedupe, colour options rendered). Full 23-file suite green. Then a real browser at 390×844 against a throwaway db — which is where the flow was actually watched end to end: typed `0901`, saw the hit, tapped it, watched the toggle flip to Đại lý, added a Cửa Kéo in `U: trắng`, submitted, and confirmed **no fourth customer row** with the báo giá on card #1 at 4.620.000đ.

**Deploy:** `scp app.py store.py views.py static/app.css`, `docker compose up -d --build`. Pre-deploy copies at `/opt/htp-crm/.bak/20260728-195454/`. Verified on live: U options read back from inside the container, `/api/khach/tim` registered, wizard markup carries the picker, CSS through Caddy, 401 when logged out, and the type-ahead returning real hits against the family's own 20 cards (`090` → 2, `093` → 3, `anh` → 3). No schema migration, no write to the customer book. Payload carries name/phone/type/address/email/zalo/source only — no notes, no prices.

**Deferred:** the step-2 live price preview still omits the small-door surcharge (+20k/m² under 8m²) — it showed 4.488.000đ where the saved báo giá is 4.620.000đ. Pre-existing, server figure is the correct one, left alone rather than swept into this change. The type-ahead is on the wizard only; "Thêm khách" dedupes on submit but has no picker.

**Owner:** agent (build, tests, browser check, deploy, verify); Hughie (asked for both, called the deploy)

## 2026-07-28 — A đơn hàng with many cửa is reported one hạng mục at a time

**Decision:** The Zalo work list stopped being all-or-nothing. Every hạng mục now carries its own number inside the job — `3.1`, `3.2`, `3.3` — and the xưởng reports what they actually finished: `xong 3.2` closes one cửa, `xong 3` still closes the whole đơn exactly as before. The đơn only moves to đang sản xuất when the last hạng mục is ticked. The morning digest also went from one wall of text to **one message per job**, so each can be pinned, forwarded and replied to on its own.

**Why sub-numbers and not a flat number per cửa.** Giving every hạng mục its own global number would have made an eight-cửa đơn eight numbers in a list of thirty, and — worse — forced four separate messages for a small job the xưởng made in one go. Sub-numbers cost nothing in the common case: bare `xong 3` keeps meaning what it has always meant, so nobody has to relearn anything, and the extra precision only appears on the đơn that need it. The separator is deliberately loose (`3.2`, `3 2`, `3-2` all work) — thợ type on phone keyboards.

**Numbers only shift when a new list is sent.** Marking 3.2 done does not renumber 3.3 in the message already sitting in the group; the next `viec` (or tomorrow's digest) re-numbers what's left and the header carries `đã xong 1/3`. Re-sending a number that's already been reported answers "đã xong rồi" instead of quietly closing a different cửa — a stale number can never close the wrong thing.

**Undo lives on the web, not in chat.** `/don-hang/<id>` grew a tick list of hạng mục — the same state `xong 3.2` writes, so the two can't disagree — and tapping a ticked row un-ticks it. That was the deciding reason not to add a `chua` chat command: there is now a recovery path for a mis-typed number, and the group grammar stays at the two commands `ZALO-BOT-PLAN.md` locked. Un-ticking never drags a stage backwards on its own; the stepper on the same page does that.

**The unit is the hạng mục row, not the piece.** A line reading ×3 is one tick. Per-piece marking would mean renumbering mid-day for no gain — the xưởng doesn't work a `×3` line one door at a time. Revisit if that turns out to be wrong.

**Storage:** additive only. `order_items.made_at` (nullable), and a sibling `bot_digest_items` table for the sub-numbering rather than widening `bot_digest` — SQLite can't alter a primary key in place, and bare `xong N` had to keep resolving exactly as before. `save_digest()` numbers the same list the message prints (`store.items_to_make`), so `3.2` can never point at a different cửa than line 3.2.

**Verification:** new `tests_smoke_hang_muc_xong.py` (10 cases: sub-numbering, partial xong not moving the đơn, renumbering after a partial, last hạng mục closing the đơn, bare `xong N` clearing the tick list, loose separators, bad sub-number, one-message-per-job, the web tick list + undo, and a single-hạng-mục đơn unchanged). Existing `tests_smoke_phase5.py` updated for the `replies[]` shape. Full 24-file suite green. No VND anywhere in the group text — asserted, not assumed.

**Deploy:** backup first (`/opt/backup-local.sh`), then `scp app.py store.py views.py` + `zalo-bot/bot.js`, `docker compose up -d --build`. Verified on live: `made_at` column and `bot_digest_items` table present, bot logged in and listener connected, and the real work list rendering 5 jobs as 5 messages with sub-numbers on every one and no price leak. The migration is additive and touched no existing row (0 hạng mục marked xong at deploy time).

**Owner:** agent (design, build, tests, deploy, verify); Hughie (asked for it, called the deploy)

## 2026-07-29 — A đơn hàng files under every loại cửa it contains, not one

**Decision:** The Sổ đơn hàng chips filter on the **hạng mục**, not on the single `orders.product` column. An đơn with 1 cửa kéo and 2 cửa nhôm kính now appears under Cửa kéo *and* Nhôm kính, and its card names the real mix ("Cửa kéo + cửa nhôm kính") instead of the useless "Sản phẩm".

**Why:** Hughie tapped Nhôm kính and the book came up empty even though anh Dậu's đơn (#29) has two of them. `recompute_quote_derived_fields` collapses any mixed báo giá to `product='khac'` (store.py:951-955) and chốt carries that onto the order — so a mixed đơn was filed under Khác and hidden from *both* of its real chips, with the counts reading (0) so it looked like the job didn't exist. The paper book is used as "show me every job with nhôm kính in it", so one job belonging to two chips is the correct model, not a compromise.

**Only spec'd door lines count.** Phụ kiện lines all carry `product='khac'` with a `description` set, so a naive per-item filter would have dropped every đơn in the book into the Khác chip — a worse bug than the one being fixed. The rule is `description IS NULL`. An đơn with no door lines at all (legacy lump orders) falls back to `orders.product`, so nothing that files correctly today moves.

**`orders.product` left alone.** It stays the single-value summary that báo cáo, the Zalo templates and the digest all read. The new `products` list is attached at read time in `store._with_products()` (one grouped query, not N+1) and consumed only by the đơn hàng view. No schema change, no migration, no backfill.

**Known and intended:** chip counts now sum past Tất cả — anh Dậu is counted once in Cửa kéo and once in Nhôm kính. Counting a mixed đơn in only one chip would have reintroduced the bug.

**Verification:** new `tests_smoke_don_hang_mixed.py` (mixed đơn under both chips and neither of the others, phụ kiện not leaking into Khác, legacy lump fallback, chip counts, card label). Full 25-file suite green. Verified on live over HTTPS after deploy: đơn #29 renders under `?loai=nhom_kinh` and `?loai=cua_keo`, absent from `cua_cuon` and `khac`, card reads "Cửa kéo + cửa nhôm kính — 20.928.666đ — Chưa lắp".

**Deploy:** `scp store.py views.py`, `docker compose up -d --build`. Read-only change — no write to the customer book.

**Owner:** agent (diagnosis, build, tests, deploy, verify); Hughie (found it, called the deploy)

---

## 2026-08-01 — Integrate công trình into hungthanhphat.vn as additive Next.js routes

**Decision:** Put the 122-công-trình portfolio into the LIVE marketing site — source at `C:\Users\mth97\Website-HTP` (Next.js App Router, TypeScript, Tailwind, framer-motion; deployed on Vercel) — by **adding** new routes `/cong-trinh` (list) and `/cong-trinh/[slug]` (per-project detail), a standalone data file `lib/cong-trinh-data.ts`, and images under `public/cong-trinh/`. **New files only; existing working components are not modified.** The homepage `#du-an` section (`Gallery.tsx`) gets one additive "Xem tất cả công trình →" link (and optionally a Navbar / footer-sitemap entry) — proposed separately and applied only on Hughie's OK. The standalone static build in `Enki/htp/cong-trinh` (`build_cong_trinh*.py`) stays as the prototype and source of the data + design, not deployed.

**Why:** No source for the marketing site lives in the Enki repo — it's a separate Next app on Vercel. Hughie wants công trình *in* the homepage, not a bolt-on microsite, but with zero risk to what already converts. Adding routes to the same app makes them share the real Navbar/Footer/domain (true integration, good SEO with per-project URLs) while touching nothing that works. Detail pages mirror the Mitadoor `cong-trinh-tieu-bieu` pattern already prototyped (breadcrumb, cover hero, info panel, gallery, related). Higgsfield, if connected, supplies brand/product/ad visuals — **not** fabricated proof photos, since the portfolio's value is that it is real installs at real addresses.

**Alternatives considered:**
- Rebuild the site fresh — rejected; discards a working, SEO-tuned site; slower; unnecessary.
- Bolt-on static `/cong-trinh` at a subpath — rejected; separate chrome, not real homepage integration.
- Inline the portfolio by editing homepage components directly — rejected for now; violates "don't change what's working"; additive routes achieve the same with less risk.

**Owner:** Hughie (decision, Vercel access); agent (build).

---

## 2026-08-07 — Facebook is the automated publishing channel; Zalo stays manual by platform limit

**Decision:** Build a one-command publisher for the HTP Facebook Page (`htp/content-machine/publish.py`) and treat the Zalo half as a **handoff, not a post**. Drop the planned Zalo inbound-lead loop entirely. Clean the Page's 5 years of accumulated content debt.

**Why — Zalo:** Zalo exposes no timeline/story write API. Verified against zca-js's complete 139-method surface (`getListBoard`/`getFriendBoardList` read feeds, `createNote` is a group note, nothing writes Nhật ký) and against the official OA API. This is a platform limit, not a gap to revisit. `publish.py` therefore copies the Zalo caption to the clipboard, stages the exact media in `zalo-ready/<slug>/`, and opens the folder — a ~20-second manual post. **Do not "improve" this into fake automation.**

**Why — inbound loop dropped:** Hughie's call. Most cửa orders arrive by phone, not text, so turning `zalo_webhook` events into CRM leads would automate a channel that isn't carrying demand. ~150 lines not written.

**Why — Page cleanup:** Pulling Page insights showed the Page had been dormant 33 months (last post 2023-10-24), had **no address and no description at all**, carried the secondary phone as primary, and publicly showed **4 different addresses and 7 phone numbers** across 61 posts — a NAP-consistency problem `gbp-seo-audit.md` had already flagged as a ranking drag.

**What shipped:** publisher + first automated post (5-photo album, Ô Môn nhôm kính); trust post published; Page phone/address/description fixed via Graph API; 61 posts → 38 (24 deleted, 7 captions rewritten to strip bad NAP while keeping their work photos, 23 caption-less albums kept as the reusable photo archive).

**Deliberately narrowed:** 4 posts bucketed as "personal" were actually business content and were kept, against the literal instruction to delete all 23 personal posts. Full backup at `htp/fb-page-backup-2026-08-07.json` — Facebook has no undo.

**Known blocker:** the công trình photo archive is Timemark job-verification photography shot *during* installation, not after handover. Two of the three best-looking projects yielded **zero** postable photos. Phase 0 (thợ shoots 3 photos after cleanup) gates all content volume.

**Owner:** Hughie (decisions, approvals); agent (build, cleanup, verification)

---

## 2026-08-08 — Copy quality is gated by a rubric grounded in competitor research, not by writing talent

**Decision:** All public HTP copy passes `htp/copy-rubric.md` before it enters the queue. The rubric **fails closed** — no facts, no draft. Its rules are grounded in measured competitor research (`htp/competitor-copy-teardown.md`), not opinion.

**Why:** The first automated post was fluent, on-voice, obeyed every rule in `social-pack.md` — and was still slop, because it contained no information any competitor couldn't have written. Format compliance is not quality. The cause was input starvation: drafting used photos and an address label, and never opened `.agents/product-marketing.md`, where the business-level facts already lived.

**Research (evidence for every rule):** 24 competitor websites nationwide + 456 Facebook ads across 8 Ad Library sweeps. Corpus saved to `htp/research/ad-library-vn-2026-08.{json,csv}`.

**Findings that changed the strategy:**
- **`Lắp xong mới thanh toán`: 0/24 websites, absent from paid.** Nobody in Vietnam claims it. It is HTP's strongest and most under-used asset, and the exact antidote to the documented customer fear (material swaps).
- **`Khảo sát miễn phí` is NOT a differentiator — 10/24 offer it.** `.agents/product-marketing.md` is wrong to list it as the Attraction Offer. The open lane is the *quote turnaround*, not the free survey.
- **Repair advertising is empty nationwide** — ~26 active ads for `"sửa cửa cuốn"` in all of Vietnam, from essentially one Hà Nội advertiser whose whole copy is "NHANH CHÓNG - UY TÍN - CHẤT LƯỢNG". Repair is the fastest-cash segment; nobody is competing on words.
- **No door business advertises anywhere in the Mekong Delta** (4 delta mentions in 456 ads; Cần Thơ zero). Uncontested auction when the review gate clears.
- **19/24 use superlatives; 4% of ads state a warranty vs 20/24 websites.** The category strips trust out of paid copy — so trust is the opening in ads too.
- **MITADOOR ~3 ads nationally vs Austdoor ~58.** The dealer badge is a trust signal, not a demand signal — don't hook on it.
- **Austdoor already sells `bảo dưỡng` at 324k**, validating and pricing HTP's still-"planned" bảo trì định kỳ continuity offer.

**Correction recorded:** an earlier claim that "no competitor names a speed (0/24)" held for websites but was contradicted in paid (`Cửa Cuốn Đà Lạt — "LẮP NHANH TRONG NGÀY"`). The surviving claim is narrower: nobody names a survey/quote turnaround.

**Known limits:** both research passes are **supply-side** — they measure what sellers say, not what buyers respond to. Prevalence proves convention, not effectiveness. The Ad Library shows only *active* ads, so failed creatives are invisible. Demand-side correction (competitor Google reviews, Cần Thơ Facebook groups) not yet done.

**Owner:** Hughie (direction, "the copy is generic" call); agent (research, rubric, corpus)

---

## 2026-08-09 — The two watermark numbers are staffed technician lines; ad calls will route to them

**Decision:** `0973695058` and `0913080060` are recorded as **kỹ thuật viên lines** — shop technicians qualified to take calls and book customers — not NAP defects. **Future advertising calls route to them.** Canonical roster lives in `.agents/product-marketing.md` (v6); every doc that called these numbers unexplained has been corrected.

**Why:** Four documents (`fb-follower-sprint.md`, `gbp-seo-audit.md`, `client-acquisition-sprint.md`, `search-domination-plan.md`) independently flagged these as rogue numbers, and `fb-follower-sprint.md` recommended resetting both photo-watermark apps to the hotline before the next job. Hughie corrected it: the technicians are customer-facing capability, and routing ad demand to them is the point — it keeps ad calls from queuing behind Dad. **The watermark recommendation was wrong and has been reversed** — a job photo carrying the number of the technician who did the work is the correct outcome.

**What this does not change:** NAP citation consistency. GBP, website, Facebook and directories carry **0945 042 345 only** — a local-SEO constraint that is independent of who is competent to answer. Photo watermarks are not citations, so technician numbers there are harmless. The `fb-page-cleanup.md` work stripping stray numbers from post *captions* was correct and stands.

**Findings narrowed:** the `hungthanhphatdoor.com` lead leak is smaller than documented. The unmonitored contact form is still a real leak, but the phone on that page reaches a working technician — callers get through. The 301s are still worth shipping (brand-query dilution, CRM bypass), just not at the severity originally written.

**Opened — decide before the first ad runs:** if ad calls land on technician mobiles, they never touch the CRM, so **first-response time and quote→order conversion stop being measurable** — the two headline metrics on the Goals scoreboard. How a technician-booked job gets logged needs an answer before spend starts, not after.

**Still unknown:** which technician holds which number, their names, and whether the three legacy numbers (`0963021639`, `0967680161`, `093574077`) are staff or dead.

**Owner:** Hughie (correction, ad-routing decision); agent (roster, doc corrections)

---

## 2026-08-10 — Claude quota window rolls from the VPS, not the PC; the work digest is dropped

**Decision:** The Claude 5-hour quota window is kept rolling by a **systemd timer on the Hostinger VPS** (`/opt/claude-roll/`, `OnUnitActiveSec=5h`), so quota is always fresh whether or not the Windows PC is on. The Windows scheduled task `Enki Session Digest` has been **unregistered**. Cost is ~185 tokens per roll on Haiku.

**Why:** The goal was to start work at any time without waiting on a stale window. A PC-based task cannot deliver that — it fires only when the machine is awake, and nothing wakes a powered-off machine. The VPS is already always-on and already runs cron for the daily backup.

**What was given up, deliberately:** **work digests to Telegram no longer happen.** Summarising a session requires `~/.claude/projects/*.jsonl`, which exist only on the PC. What arrives now is the quota roll, not "what you worked on". Restoring digests would mean syncing transcripts to the box — not done, scoped separately.

**Superseded:** the earlier PC design (5-minute polling that inferred the window from transcript timestamps). That inference was measurably **75 minutes wrong** — it read 12:15 when `/usage` said 11:00 — because local `.jsonl` files cannot see quota spent from claude.ai, the desktop app, or nested subagent transcripts. The clock is authoritative; the transcripts are not.

**Auth:** long-lived token from `claude setup-token`, stored in `Enki/.env` → `claude_Auth_token` (gitignored), installed at `/root/.claude-roll.env` (chmod 600), verified identical by sha256. Stated valid ~1 year — **renew by 2027-08-10**. Expiry is opaque inside the token and cannot be checked; the failure mode is `ROLL FAILED` in `/opt/claude-roll/roll.log` with quota quietly going stale.

**Retired:** `agents/hermes/.env` → `Claude_OAuth Token` **cleared 2026-08-10**. It belonged to an account whose organisation disables Claude Code subscription access, and returned "Your organization has disabled Claude subscription access for Claude Code" — which initially read as a hard platform blocker rather than a wrong-account error.

**Cost note:** the roll uses `--system-prompt` and `--tools ""` to strip Claude Code's default preamble and tool definitions. Without them the same call costs ~22k tokens instead of ~200, because a fresh session with `--no-session-persistence` pays to *write* a prompt cache it can never *read*. Do **not** substitute `--bare`: it forces `ANTHROPIC_API_KEY` auth, which bills the API instead of the subscription and would not roll the window at all.

**Owner:** Hughie (direction: VPS-only, drop the PC task); agent (build, verification, docs)

**Update 2026-11-04 — roll was silently dead Aug 12 → Nov 4 (402 failed runs).** The VPS token started returning 403 "Your organization has disabled Claude subscription access for Claude Code" — the same wrong-org error as the retired Hermes token. The `Enki/.env` copy (a different token) failed the same way. Fixed with a fresh `claude setup-token` from the Pro account (hiddenservices1983), saved in `Enki/.env` → `claude_Auth_token` and `/root/.claude-roll.env` (old file kept as `.claude-roll.env.bak-20261104`), sha256 checked identical; first roll 2026-11-04 00:53 UTC, 179 tokens. **Renew by ~2027-11-04.** A PC backup task, `Claude 5h Window Ping`, also runs (`~/.claude/scripts/claude-5h-ping.ps1`, every 5h, wakes the PC when it's plugged in, 4 retries, logs real failures). **Lesson:** nothing alerted on `ROLL FAILED` for 12 weeks. A Telegram alert on failure would have caught it.

---

## 2026-08-11 — Retail margin is 20,6%, not 26,7%; C2 new-door search is deferred

**Decision:** HTP's margin structure is now **measured**, not assumed: **retail GM 20,6% · dealer GM 12,6%**, giving **1.645.317₫ gross profit per 8tr₫ retail door.** All acquisition budgeting uses these numbers. **Google Ads C2 (new-door search) is dropped from wave 1.**

**How it was measured:** `htp/bang-gia/` holds both published price tables. Pairing every line item across them gives **50 comparable price points on 36 products** and a **median dealer discount of 9,1%** (mean 9,5%, p25–p75 7,0%–11,4%). Same product, same factory, so unit cost is identical across tiers — which closes the system against the known 15% blended margin and 70/30 revenue mix. Full working in `htp/acquisition-proof.md` §2.1.

**What this corrected:** an earlier draft of that document assumed a 10% dealer margin and derived retail at 26,7% / 2.133.333₫. **That was 30% too optimistic.** The core finding survives — retail GP is still **+37% above the 1.200.000₫ that every other plan in `htp/` budgets against**, and retail remains where the margin lives (30% of revenue, ~41% of gross profit). But the headroom is smaller than claimed.

**Why C2 is deferred, on two independent grounds:** at the measured margin it lands at **2,78× LTGP:CAC** at base case — below the 3× bar (it cleared at 3,60× on the wrong margin). And at 50.000₫/day it needs **~24tr₫ / ~480 days** to reach a decision-grade sample of 30 conversions, so it cannot produce an answer even if run. Dropping it takes monthly paid risk from 6,9tr₫ to **5.400.000₫ (4,5% of gross profit)** and lifts blended return to **6,5×**.

**Second correction, same day:** the Meta base case was also too optimistic. My derived CPL of 42.000₫ sits below the observed Vietnamese benchmark of **$2–$5 (52.000–130.000₫)**. Recomputed on the observed range, Meta spans **1,73×–8,65×** with a central case of **4,32×** — not the 8,03× I derived. Still clears the bar; far less headroom. **Operational output: kill the channel if CPL stays above ~112.442₫ (~$4).**

**Open — the one input that could move this again:** whether the published ĐL bảng giá reflects what dealers are *actually* charged. Negotiated per-dealer terms would change the discount and therefore both margins. **Ask Dad.**

**Owner:** Hughie (business); agent (measurement, corrections)

---

## 2026-08-11 — No ad spend until conversion tracking is live in production

**Decision:** **Gate rule — nothing is spent on any paid channel until tracking tags are verifiably rendering on `hungthanhphat.vn`.** Measured today, production carries **zero** matches for `gtag`, `googletagmanager`, `G-`, `AW-`, `fbq` or `dataLayer`.

**Why:** everything marked "✅ shipped 08-09" in `paid-acquisition-plan.md` §2 is shipped **in the repository only**. Also confirmed not deployed: schema `sameAs` still points at the personal Facebook profile (`profile.php?id=100041851129169`), `/llms.txt` returns **404**, `hungthanhphatdoor.com` still serves **200** with `robots: index,follow` twelve days after being flagged, and the repair page still carries the two underpriced lines flagged as "free money, this week."

Spending without tracking buys clicks and produces **no attribution** — which is the exact position HTP has been in for 21 years, and the entire thing this programme exists to fix. The evidence is the asset; the tags generate the evidence.

**Cost to clear the gate:** paste three IDs into Vercel and redeploy (~20 min), deploy branch `seo/llms-txt-and-fb-link` (~10 min), meta-refresh redirect on the leak domain (~10 min).

**Related standard, pre-committed so results can't be argued afterwards:** a channel verdict needs **30 conversions (±18%)**. Do not kill a channel on 5 conversions; do not scale one on 5 either.

**Owner:** Hughie

---

## 2026-08-11 — Referral rewards priced; the program is a yes/no away from launching

**Decision:** Referral reward amounts are set — **KH referral = one free bảo trì visit** (cost 250k, perceived 400k); **trades finder fee = flat tier**: job <10tr → 500k, 10–25tr → 1.000k, >25tr → 1.500k. Referred customer gets priority same-day khảo sát plus one extra remote. `htp/referral-program.md` moves **DRAFT → READY**; the ⚠️ pricing blocker open since 2026-07-18 is closed.

**Why these numbers are safe:** against measured retail LTGP of 2.221.178₫, the bảo trì reward runs at **8,9× LTGP:cost** and the finder fee at **4,4×** on a typical 8tr₫ job (leaving 70% of gross profit with HTP). Program 1 breaks even if **1 in 9** rewards produces a job; Program 2 if **1 in 4**. Both pay **only on installed-and-paid** work, so the true failure rate is **zero by construction** — HTP never pays for a referral that didn't close.

**Flat tier, not a percentage:** a tradesperson needs a number they can repeat on a job site. A percentage is unmemorable and invites per-case negotiation, which destroys repeatability — and repeatability is the whole asset.

**Why this matters more than any ad decision:** referrals are the **only** HTP channel with 21 years of evidence behind them — 800M₫/month with zero ad spend, corroborated by 12/12 CRM records tagged `gioi_thieu` and 120 catalogued công trình. It is the one channel where "it works" is proven rather than forecast, and it has been sitting unlaunched for three weeks over a pricing decision that is now made.

**Remaining:** Dad's yes/no. Then the ask goes on the install checklist and the scoreboard gets a reward-tracking column.

**Owner:** Dad (approval); Hughie (launch); agent (pricing)

---

## 2026-10-21 — HTP content = trust-building proof, not chasing views

**Decision:** HTP's social content exists to **build trust, not to go viral**. Its job is to convert people who have already heard of HTP (referrals, repeat buyers, local Google searches), not to collect views. Film every install (before / during / after, real Cần Thơ jobs) and run it through the existing content machine (`htp/content-machine/`, draft-only). Post to the Facebook Page, TikTok and GBP; Zalo stays manual (platform limit). **Success = calls, Zalo inquiries and Google reviews. Never views or followers.**

**Why:**
- HTP is local (Cần Thơ + ĐBSCL). Viral reach lands mostly outside the service area and is worth nothing. *$100M Leads*, Puddles, Ponds, Lakes, Oceans: "If you have a small local business, you probably shouldn't make general business content… you can become king of that puddle."
- Doors are a rare, high-trust purchase, bought through referral and proof. CRM audit 2026-10-21: 15 repeat buyers (22%) = 48% of revenue.
- Margins are thin (retail GM 20.6%, dealer 12.6%; 2026-08-11), so there is no budget for untargeted reach. Where reach is bought, it's paid ads geo-targeted to the service area ("If you're marketing to Florida residents about a local business in Iowa, it's probably not gonna work." *$100M Leads*), and only after lead-source tracking works. Today the CRM records every lead as the intake default.
- For a local business, the viral growth that works is referrals: "We do what they did. We ask for it." (*$100M Leads*, referrals). `htp/referral-program.md` is READY and waiting on Dad.

**What it changes:** the HTP agency plans content as proof (`htp-agency/memory.md` §4), with `htp/copy-rubric.md` as the gate. No view or follower targets in any plan.

**Owner:** Hughie (direction) · crew/family (film each install) · agency + content machine (drafts)

---

## 2026-11-03 — Cracked CLO 7.3 removed; genuine CLO 2026.1 connected to Claude via clo3d-mcp

**Decision:** Run CLO only as the genuine build (now **CLO Standalone OnlineAuth 2026.1.336**, exe signed by CLO Virtual Fashion Inc.) and drive it from Claude through the open-source **clo3d-mcp** server. The cracked CLO 7.3 install (from a moduncomputer.vn guide) and its downloads are deleted. No more cracked software on this machine.

**Why:**
- The crack's replacement exe (`CLO_Standalone_OnlineAuth_x64.exe`, SHA256 `04872B49…B2A22A`) was unsigned, VMProtect-packed and **flagged by 7/70 engines on VirusTotal** (`trojan.vmprotect/virtool`). Its firewall rules also allowed it inbound connections from the internet. This machine holds Gmail, client data and the HTP CRM, so the risk wasn't worth it.
- A crack can't use CLO's cloud AI features, and 7.3's Python API is about three years old. The genuine 2026.1 build bundles Python 3.11, and clo3d-mcp worked on the first try (ping, project info, patterns, fabrics, avatars and colorways all returned).

**How it's wired:**
- Repo cloned to `C:\Users\mth97\tools\clo3d-mcp`, pinned at commit `7c627a4` (code reviewed: no network calls, and `run_script`/arbitrary exec only works in DEV mode).
- The server runs from that folder's `.venv`, registered as `clo3d` at Claude Code **user** scope.
- Each CLO session: drag `start_in_clo.py` onto CLO. It sets `CLO3D_MCP_TIMER=1`, because upstream turned the Windows timer off by default after crashes in CLO 2024.1, and it works on 2026.1. It also pins `CLO3D_MCP_DIR` to `%TEMP%\clo3d_mcp`.
- **What would change this:** if CLO crashes with the timer on, remove the `CLO3D_MCP_TIMER` line and find another way to run the listener.

**Cleanup done:** both CLO firewall Allow rules removed, 7.3 uninstalled, `CLO3D 7.3/`, `CLO3D 7.3.rar` and a second `2025.0.148` download (broken signature) deleted, CLO log folder removed. Full Defender scan (112 min) found and removed `Trojan:Win32/Enigmaprotector` (severe) in two old `.rar` files in E:'s Recycle Bin. Defender reports it never ran, and it wasn't part of the CLO crack.

**Alternatives considered:** keep the crack and connect clo3d-mcp to it (rejected: malware risk and licence breach); use 7.3 with the genuine SDK v4.3.1 (rejected: old API, and the crack was still in place).

**Open:** three older Defender exclusions are still in place (`E:\Games\League skin mods`, `RevoltG.exe`, a stale DBeaver path from user `OS`). Review them.

**Owner:** Hughie

## 2026-11-06 — Argon routing note: code + screenshot audit of the HTP price pages

Sent Argon (gemini-4-argon-high, read-only, ~10 min) the three rebuilt bảng giá pages plus screenshots. It caught a real high-severity bug Claude's own inspector pass missed: the "Chọn theo nhu cầu" filter never hid cards (Tailwind `grid`/`block` beat the `hidden` attribute). It also found 7 smaller real issues. But several quoted code snippets and line numbers did not match the files, and one claim was false (that the 800k small-door fee applies to DNC Series). **Routing:** keep using Argon as a second reviewer of Claude's UI code. Verify every quote against the file before acting, and click-test any interactive claim in a browser.

## 2026-11-06 — HTP website: GA4 switched on, linked to Search Console

**Decision:** Turned on GA4 for hungthanhphat.vn before spending anything on Google Ads (the paid-acquisition-plan rule: spend nothing until tracking is green). Hormozi, *$100M Leads* (leaky bucket): measure and fix conversion before buying volume.

**Root cause of the 3-month gap:** the tracking code from 08-09 (`d2965d2`) and the Facebook-link/`llms.txt` fix (`30f0828`) were committed on `seo/llms-txt-and-fb-link` but never merged to `main`, which is the branch Vercel deploys. Setting the IDs alone would have done nothing.

**What shipped:**
- GA4 property "Hưng Thành Phát" (account `415196451`, property `562912877`), web stream `hungthanhphat.vn`, Measurement ID `G-J9V6E0XGS3`.
- Vercel `NEXT_PUBLIC_GA_MEASUREMENT_ID` set for **Production only**, so preview deploys don't send test traffic into GA4. Value verified by pulling it back.
- `main` fast-forwarded `58f700d → d2965d2`, and the production deploy is Ready. Both commits shipped. Uncommitted bảng giá work in `Website-HTP` left untouched.
- Verified on the live site: the gtag loads with the ID on `/`, `/sua-chua-cua-cuon-can-tho` and `/cua-nhom-kinh-can-tho`. The FB link now points at Page `104890471381054`, not the personal profile. `/llms.txt` returns 200. GA4 Realtime showed 2 active users.
- `form_submit`, `call_click` and `zalo_click` were fired once each from the live site with `debug_source: ga4-setup`, and GA4 Realtime received all three. These are the only synthetic events. Ignore them in today's numbers.
- GA4 linked to Search Console (`sc-domain:hungthanhphat.vn`).
- Pre-checks: a clean-worktree `next build` passed with 0 errors. The CRM's `POST /api/yeu-cau` reads JSON with `payload.get`, so the new `utm_*` fields can't break lead capture.

**Open:**
1. **Mark `form_submit`, `call_click`, `zalo_click` as key events** (Admin → Data display → Events → Recent events → star). Blocked until GA4's event list catches up, which takes up to 24h. This GA4 version can't create a key event by name in advance.
2. `NEXT_PUBLIC_GOOGLE_ADS_ID` / `NEXT_PUBLIC_META_PIXEL_ID` are still unset. They wait on the ad accounts (paid-acquisition-plan §2.6).
3. `next@14.2.15` is flagged by npm for a security vulnerability (Next.js security update, Dec 2025). Upgrade as its own change.
4. The real lead-form path (website → CRM with utm) hasn't been exercised live. The first real web lead, or a self-test with Hughie's own number, will confirm it.

**Alternatives considered:** set the IDs without merging (rejected: inert, the code wasn't on `main`); cherry-pick only the tracking commit (rejected: the FB-link fix was also waiting to deploy, and the branch was a clean fast-forward); also send the GA var to Preview (rejected: it would pollute the data).

**Owner:** Hughie

---

## 2026-11-07 — Argon routing note: fact-checking a research report

Sent Argon (gemini-4-argon-high, read-only, with web search) the 26 claims the Google Ads setup depends on, from `reports/Effective Google Ads for HTP.md`. It quoted primary sources for each: 22 confirmed, 3 partly, 1 unverified, 0 contradicted. It caught real gaps the research missed: household businesses are fined at the individual rate, Smart campaigns are blocked only through the API, a 15 km radius crosses the Hậu River, and taps shouldn't be the primary goal under Smart Bidding. Its weak spots: it treated a stale August file as current ("gtag not live"; GA4 has been live since 6 Nov), and it proposed competitor-brand negatives that would block HTP's own repair buyers and the Mitadoor line it sells. **Routing:** use Argon for claim-by-claim fact-checks with web search. Re-open the source for any claim that changes a setting, and check its "current state" claims against the live system, not the repo docs.

---

## 2026-11-07 — HTP Google Ads: launch installs at 5tr₫/month, Dad answers

**Decided (Hughie + Dad):**
- **Budget:** 5tr₫/month, read as including VAT. That's C2 at 135.000₫/day plus C4 brand at 10.000₫/day, a maximum of ≈4,41tr₫ of ad spend + VAT.
- **Launch with installs** (C2: cửa cuốn + cửa kéo), not repairs, because installs make more money. C1 repairs are parked until C2 has a firm verdict and there's budget on top.
- **Dad answers** 0913 574 077 for phone and Zalo. That number is the call asset on C2 and C4.

**Why:** one install job (~3,46tr₫ gross profit) covers most of a month's spend, and install leads come by form or Zalo, which Google can count. Repair leads mostly tap the call button, which Google can't count in Vietnam.

**Open:**
- Who answers 0945 042 345? It's on the GBP and every site button.
- Does HTP take a deposit on installs? This affects the "lắp xong mới thanh toán" claim.
- The cửa kéo price is stated 2 ways on the site.

Details are in `htp/ads/SETUP-RUNBOOK.md` (§0 G1/G2/G7, §3, §9).

**Update, same day:**
- Mom answers 0945 042 345, the secondary number. Dad's 0913 is primary for the ads.
- The website now shows Google Ads visitors 0913 first, and organic visitors keep 0945. That keeps NAP consistent with the GBP and makes Dad's call log a rough count of ad calls.
- Installs: cọc when the đơn hàng is confirmed, the balance on the delivery or installation day. The ads and the site now say "trả đủ vào ngày lắp đặt".
- Price per m² is the standard, and the cửa kéo FAQ is fixed to match.

---

## 2026-11-07 — HTP AEO: AI answers copy canthoreview.vn; site branch staged, not deployed

**Goal (Hughie):** be the first business AI names for ordering cửa cuốn / cửa kéo / nhôm kính / sửa cửa / báo giá in Cần Thơ and miền Tây.

**Measured:** in Google AI Mode, HTP is recommended in **0 of 8** non-brand questions and named once in passing (the báo giá answer, where the prices came from Adoor). The shortlists match canthoreview.vn's five door lists almost name for name, and HTP is on none of them. The brand answer cites `hungthanhphatdoor.com` as HTP's official site, with the "Công ty Nhôm Kính" name and 0973 695 058. That domain expires **24/11/2026** (RDAP; registrar P.A. Việt Nam). Baseline: `htp/research/ai-mode-2026-11-07.txt`.

**Decision:** treat third-party presence as the main lever (canthoreview inclusion, the old-domain 301, GBP service areas, reviews that name places), with on-site changes as support. The on-site work was built in a separate worktree off the deployed `d2965d2`, so the uncommitted bảng giá WIP stays untouched.

**Staged (uncommitted, not pushed):** `C:\Users\mth97\Website-HTP-aeo`, branch `seo/aeo-mien-tay`: new `/cua-cuon-mien-tay` page; "đặt ở đâu" and "có làm ở tỉnh không" FAQ on 4 money pages; rewritten `llms.txt`; 5 provinces in the org `areaServed`; `provider @id` pointed at `/#organization` on 15 pages (it was `siteUrl`, a second entity). Lint clean, build passes, 85/85 e2e.

**Why:** *$100M Leads* §IV, Get Lead Getters. In AI search the listicle site is the affiliate whose list gets read out, and the site was already "better", so the gap is a **new** placement plus **more** proof.

**Decided (Hughie, same day):** `hungthanhphatdoor.com` is retired when it expires on 24/11/2026, and hungthanhphat.vn is the only site. The staged `llms.txt` now says hungthanhphat.vn is the only official site and HTP no longer uses the old domain. Recommended for its last 17 days: forward it with the 301s already live in `next.config.mjs` (`c7e7774`); that needs only the domain added in Vercel and the nameservers at P.A. Việt Nam moved off Nasani. **Accepted risk:** once released (roughly late Dec 2026 to Feb 2027) anyone can register it under HTP's name. Check who holds it in Feb 2027.

**Open:** Hughie confirms the provinces and the travel-fee line on the page, then deploys. Turn off auto-renew on the old domain and delete the 2 old Facebook posts that link to it. Call TopAZ on 0795 567 268. The two bảng giá pages still carry the old `@id` (WIP owns those files). Plan and drafts: `htp/aeo-plan-2026-11-07.md`. Re-measure monthly: `bash htp/research/ai-mode-snapshot.sh`.

**Owner:** Hughie

## 2026-11-08 — HTP website: data collection made ads-ready (all lead taps tracked, GA4 configured)

**Decision:** Before any Google Ads money goes out, make every lead a website visitor can produce visible to GA4, and through GA4 to Google Ads. Hormozi, *$100M Leads* (leaky bucket): an ad click that converts through an untracked button looks to Smart Bidding like a wasted click, and it learns to buy the wrong traffic.

**Website (`Website-HTP` `0087a2f`, deployed to production, verified live):**
- **Gap found:** only the mobile sticky bar fired `call_click`/`zalo_click`. The other ~68 `tel:` links (hero, price tables, CTA bands, footer, the desktop `FloatingContact` rail) and the inline Zalo links fired nothing. Desktop ad traffic could never register a call.
- **Fix:** `components/LeadClickTracker.tsx`, a single capture-phase document listener. Any `tel:` link sends `call_click`, any `zalo.me` link sends `zalo_click`. `source` comes from a `data-track` container (`sticky_bar`, `floating_rail`) or the landmark around the link (`header`/`footer`/`inline`). New pages are covered automatically. The sticky bar's own onClick handlers were removed to avoid double counting.
- **Verified** on a local production build with GA requests blocked: 7 contact links produced exactly 7 events with the correct source, and ordinary links produced 0. `tsc`, `next lint` and `next build` were clean.

**GA4 (property `562912877`, stream `16283432968`):**
- **Enhanced measurement → Form interactions turned OFF.** It auto-fires a GA4 event named `form_submit` on every submit attempt (failed, bot, or validation error), the same name as the site's own `form_submit`, which fires only on a confirmed HTTP 200. Leaving it on would inflate the lead count Ads optimises on. Page views, scrolls, outbound clicks, site search, video and file downloads stay on.
- **Event data retention 2 → 14 months** (user data was already 14). Without it, month-on-month campaign comparisons in Explorations break after 60 days.
- **Key events:** `call_click`, `form_submit`, `zalo_click` starred, each with **counting method = once per session**, so repeat taps by one customer count as one lead. GA4's default key events (`purchase`, `qualify_lead`, `close_convert_lead`) were left untouched.
- Time zone Vietnam GMT+7 and currency VND confirmed. Search Console was linked on 11-06. **Google Ads account `214-275-7239` is linked** (done by Hughie on 11-08, personalised ads enabled).

**Open (Hughie's call):**
1. **Google Ads is mid-way through "Create your first campaign"** (budget step; the draft carries phone `0913 574 077`, while the site and GBP lead with `0945 042 345`). Conversions → Import → GA4 (`call_click`, `form_submit`, `zalo_click`) can only be done once that setup is finished or skipped. Not touched, to avoid overwriting the draft. Without the import, Ads can't see a single lead.
2. Check the draft against `paid-acquisition-plan.md` §3: Search only, Cần Thơ + 15 km on *Presence*, Phrase/Exact, start with ad group C1 Sửa chữa, and a location asset linked to the GBP for the Maps pin.
3. `Website-HTP` checkout `seo/llms-txt-and-fb-link` (uncommitted bảng giá work, untouched) is now 1 commit behind `main`. Rebase onto `main` before merging it.
4. Still open from 11-06: `next@14.2.15` security upgrade; one live test of the website lead → CRM path with utm data.

**Alternatives considered:** add an onClick to each of the ~70 links (rejected: misses the next page someone adds); keep GA4 form interactions and rename the site's event (rejected: GA4's version can't tell a successful submit from a failed one, so it's the wrong signal to optimise on); count once per event (rejected: inflates leads from repeat taps).

**Owner:** Hughie

---

## 2026-11-09 — HTP Google Ads: launch with repairs, not installs

**Decided (Hughie):** optimise the launch for **sửa cửa (repairs, C1)** first. The goal is "see the ad, call Dad right away", and repair searchers call because a broken door is urgent, while install buyers compare prices first. One campaign, one ad group per repair problem. Installs (C2) and nhôm kính (C3) come later.

**Changed:** the launch pack in `htp/ads/launch/` was rebuilt for C1 + C4. "Không Tính Phí Đi Lại" became "Miễn Phí Đi Lại Nội Thành", "không câu kéo giá" became "báo giá rõ trước khi sửa", and `[sửa cửa cuốn gần đây]` was added.

**Open for Dad:**
- Can same-day visits and "30–60 phút" be honoured?
- Do repairs take no deposit?
- What are the average repair ticket and margin?

---

## 2026-11-10 — HTP Google Ads: separate ad groups for cửa cuốn, cửa kéo, nhôm kính

**Decided (Hughie):** remove the broad keywords, then give cửa cuốn, cửa kéo and nhôm kính their own ads. Repairs keep theirs.

**Why:** in the first 2 days (Nov 7–9) one ad group with 54 keywords, mostly broad, spent ~89% of ₫165,978 on aluminium and cửa kéo searches. Every one of those searchers saw the repair ad. Only `[sửa cửa cuốn cần thơ]` (₫4,084/click) and `sửa chữa cửa` hit repair intent.

**Done in the account (Claude, 2026-11-10):**
- **Campaign `Werich`, now 4 ad groups:**
  - Sua chua: 6 keywords.
  - Cua cuon: 12 keywords.
  - Cua keo: 8 keywords.
  - Nhom kinh: 10 keywords.
- Each ad group has its own ad, landing page (`Sua chua` Final URL updated from `/` to `/sua-chua-cua-cuon-can-tho?utm_source=google&utm_medium=cpc&utm_campaign=sua-chua`), and 4 dedicated ad-group sitelinks (16 total; 404 `/bang-gia-phu-kien-can-tho` sitelink and campaign-level sitelink associations removed). All keywords are exact or phrase.
- 48 keywords paused (35 broad, 13 duplicates).
- Campaign negatives: added competitors and "cũ" (used) searches; unblocked `cửa kính lùa`.
- Details are in the runbook banner, 2026-11-10.

**Trade-off accepted:** one ₫150,000/day budget is now shared by 4 services. Watch spend per ad group weekly. If nhôm kính (~14% of revenue) takes most of it, give nhôm kính its own campaign and cap.

**Owner:** Hughie

---

## 2026-11-11 — HTP website form: lock out the 3am fake leads

**Decided (Hughie):** harden the hungthanhphat.vn quote form and switch on Cloudflare Turnstile. The CRM was left as it was.

**Why:** fake quote requests kept arriving around 2–3am with valid-looking Vietnamese numbers, often a stranger's. The family then called people who never asked, and every fake counted as a Google Ads conversion just as Ads launched. Root cause: both bot checks trusted the browser. A script could send `{name, phone}` straight to `/api/contact` and skip the timing check (`renderedAt` was optional). Every rejected bot still got a 200, so a bot running a real browser also fired the Ads conversion.

**Shipped (Claude, commit `1642459` on `HughMai/Website-HTP` main, deployed to production):**
- **Turnstile (Cloudflare bot check) is on.** Keys are in Vercel for Production only. A failed check shows the hotline and Zalo, never a fake "thank you".
- **A missing `renderedAt` is now dropped silently.** That closes the direct-POST route.
- **Best-effort caps, kept in memory** (they reset whenever Vercel starts a fresh server):
  - 3 delivered leads per IP per hour.
  - An exact re-send (same phone and same message) within 24h is dropped. A follow-up note still gets through.
- **The Ads conversion fires only when the server reports `delivered > 0`.**
- **Telegram and email flag suspicious leads** but still deliver them: "🌙 sent 00:00–04:59, message on Zalo to verify before calling" and "🌍 sent from abroad". Telegram also shows IP and country.
- **Every accept and reject is logged** with IP, country and user agent.

**Verified:** all 90 Playwright tests pass. Cloudflare's test keys passed and failed as expected. On the live site, a direct POST without a token gets 403 and all 4 forms load the widget. A real phone submission has not been tested yet; Hughie will do it.

**Trade-off accepted:** a real customer whose browser fails Turnstile, or blocks it, can't use the form. They get the hotline and Zalo instead.

**Follow-ups:**
- Delete the all-permissions Cloudflare API token `blue-thunder-c2c8` if it was created.
- Merging `seo/llms-txt-and-fb-link` will conflict in `route.ts` and `useLeadSubmit.tsx` (its `lead_id`/`gbraid` changes).
- Telegram rejects an alert when the name or message contains `<` or `&`, because that text isn't escaped. Not fixed.

**Owner:** Hughie


---

## 2026-11-11 — HTP Google Ads: "34 clicks, no calls" was a routing and measurement gap, not the landing page

**Trigger:** Hughie read 34 clicks / ₫340k / no calls as a landing-page problem.

**Measured (Nov 7–10):**
- Google Ads: 34 clicks, 253 impressions, ₫324,642. `Sua chua` took 20 clicks / ₫227,144, which includes the pre-11-10 broad clicks.
- GA4 Paid Search: 44 sessions, 16 engaged, 19s average. **2 lead taps: 1 `call_click`, 1 `zalo_click`.** 0 `form_submit`. That is about 4.5% of sessions.
- Landing pages (all channels): `/` 32 sessions, `/cua-keo-can-tho` 14 (1 key event), `/sua-chua-cua-cuon-can-tho` **6** (10s, 0 key events), `/cong-trinh` 2 (1 key event).
- Search terms: one click on a real repair search (`sửa cửa cuốn cần thơ`, 3 impressions in 4 days).

**Found:**
1. The live site sends the main call button, the sticky bar and every Zalo button to 0945 042 345 (Mom). The "ad visitors see 0913 first" swap logged on 11-07 was never committed or deployed; it sat in the `Website-HTP` WIP. Both ad leads most likely reached Mom, not Dad.
2. Google Ads has **no conversion goals**. The GA4 key-event import (open item 1 from 11-08) was never done, so Ads shows 0 conversions whatever happens.
3. The repair page has had 6 visits. It is not the leak, and repair search volume is thin.

**Number fix, already decided elsewhere:** another session (10/11) made 0913 574 077 the main number for every visitor in the `Website-HTP` WIP (`lib/site-data.ts`, `ZALO_URL`) and removed the ad-only swap. It is **not deployed**: live and `origin/main` still put 0945 first. Shipping that WIP change is the fix for the wrong-phone problem; the ad-only swap was dropped from this branch so the two don't fight.

**Built, not deployed** (`C:/Users/mth97/Website-HTP-ads-landing`, branch `fix/ads-landing-repair`, off `origin/main` `1642459`, uncommitted; lint, typecheck and 92/92 e2e pass):
- Repair page: H1 "Sửa Cửa Cuốn Cần Thơ — Thợ Đến Trong Ngày", one call button and one Zalo button on the first phone screen, a 3-photo proof strip, the price table moved above the problem cards.
- `CtaBand` takes `paymentLine` and `guaranteeLine`; the repair page no longer shows "Lắp xong mới thanh toán" or "Bồi thường 200%". Other pages render as before.

**Why:** Hormozi, *$100M Leads* (leaky bucket): find which hole leaks before buying more water. Here the page converted at a normal rate; the leads went to the wrong phone and the ad account couldn't see them.

- New e2e `e2e/ads-repair-landing.spec.ts`: call and Zalo on the first 360×740 screen; no install-only promises on the repair page.

**Merge note:** the WIP also edits `app/sua-chua-cua-cuon-can-tho/page.tsx` (0913 in metadata/FAQ, a `paymentLine` on `CtaBand`) and `CtaBand.tsx` (a different `paymentLine` default). Whichever lands second must reconcile both files.

**Open (Hughie):**
- Deploy the 0913-primary change from the WIP (the actual wrong-phone fix).
- Go-ahead to commit, push and deploy the repair-page branch.
- Go-ahead to import `call_click`, `zalo_click`, `form_submit` from GA4 into Google Ads.
- Ask Mom about an unknown caller and a Zalo message since Nov 7.
- Repairs can't carry "see the ad, call Dad" on ~1 repair click in 4 days. Re-judge after a full week; 2 repair keywords are still under policy review.

**Owner:** Hughie

---

## 2026-11-11 — Update Cửa Nhôm Kính prices (KH only) & unify guarantee: 30% deposit, 100% contract penalty for wrong materials

**Decision:**
1. **Pricing (Cửa Nhôm Kính - Retail KH only):**
   - Nhôm Việt: Cửa đi 1.2ly = 2.100.000, 1.4ly = 2.200.000, 2.0ly = 2.300.000; Cửa sổ 1.2ly = 2.000.000, 1.4ly = 2.100.000; Vách kính 1.2ly = 1.200.000, 1.4ly = 1.300.000.
   - Nhôm Nhập: Cửa đi 1.4ly = 2.400.000, 2.0ly = 2.500.000; Cửa sổ 1.4ly = 2.300.000; Vách kính 1.4ly = 1.700.000.
   - Cửa kính bản lề sàn: 10 ly = 1.250.000, 12 ly = 1.350.000.
   - Wholesale/Dealer (`_PRICES_DL`) remains untouched at original prices per Hughie's explicit instruction ("update on price on KH only").
2. **Unified Guarantee & Payment Policy across all touchpoints (Catalog, Bảng giá, Website, CRM, Flyers, Marketing Copy):**
   - **Payment term:** *"Đặt cọc 30%, lắp đặt xong mới thanh toán."* (Replaces previous scattered variants like "Lắp xong mới thanh toán" or "Trả đủ vào ngày lắp đặt").
   - **Material guarantee & risk reversal:** *"Sai vật tư đã cam kết, HTP bồi thường 100% giá trị hợp đồng."* (Replaces previous "bồi thường 200%").

**Why:**
- Hughie specified exact retail pricing adjustments for aluminum doors and tempered glass storefronts.
- Clear, sustainable guarantee: 100% contract value penalty is legally enforceable, credible to customers, and eliminates ambiguity without overpromising 200%.
- 30% deposit protects cash flow and custom material ordering while maintaining strong buyer confidence ("lắp đặt xong mới thanh toán phần còn lại").

**Synchronized Assets:**
- CRM & Single Source of Truth: `product/htp-crm/pricing.py`, `product/htp-crm/BAOGIA-PRICING-LOGIC.md`, `product/htp-crm/baogia.py`.
- Print & PDF generators: `htp/catalog/` (`catalog-htp.pdf`, `trang/`), `htp/bang-gia/` (`bang-gia-khach-le.pdf`, `bang-gia-dai-ly.pdf`), `htp/flyers/` (`to-roi-khach-le.html`).
- Marketing docs: `htp/gbp-copy.md`, `htp/fb-copy.md`, `htp/dealer-kit.md`.
- Website (`Website-HTP`): `lib/bang-gia-data.ts`, `Hero.tsx`, `About.tsx`, `Process.tsx`, `CtaBand.tsx`, `ClosingBand.tsx`, and 10 regional/product landing pages.

**Verification:**
- CRM smoke test suites: 34/34 passed (100% green).
- Website-HTP: Next.js production build (`npm run build`) succeeded with exit code 0 (155/155 static pages generated).

**Owner:** Hughie


---

## 2026-11-11 — HTP: 0963 021 639 is the main number, 0913 574 077 the second

**Decided (Hughie):** main hotline **0963 021 639**, second **0913 574 077**. 0945 042 345 comes off the website. Supersedes the 10/11 order (0913 main, 0945 second).

**Website (`Website-HTP` `2e16cf7`, pushed to `main`):**
- `SITE.hotlines` = 0963, 0913. Every call button, sticky bar, rail, lead-form state and JSON-LD `telephone` follows it.
- 45 hardcoded strings (page metadata and FAQ, root layout, share image) and 122 portfolio descriptions now say 0963.
- `llms.txt` and the repo's `CLAUDE.md` list 0963 first.
- **Zalo stays on 0913** (button, `sameAs`, `llms.txt`): it is the number known to have Zalo. Open: does 0963 have Zalo?
- Footer roles follow the slots: 0963 "Báo giá & tư vấn", 0913 "Kỹ thuật & bảo hành".
- Verified before push: lint, typecheck, build, 97/97 e2e; a local build had no 0945 left and the share image showed 0963.

**Generator:** `htp/cong-trinh/build_cong_trinh.py` `phone_main`/`phone_alt` set to 0963/0913, so `export_to_site.py` keeps the new number. Note: the static pages it builds point Zalo at `phone_main`, so a rebuild of those sends Zalo to 0963.

**Still on old numbers (not the website, not changed):**
- Google Business Profile: should list 0963 as primary to match the site (NAP).
- Google Ads call asset: still 0913.
- CRM public pages `/yeu-cau` and `/yeu-cau/cam-on` (`views.py` lines 279, 290: "Gọi/Zalo 0945 042 345"); báo giá default `COMPANY_PHONE` = "0945 042 345 | 0913 574 077" in `app.py` unless the VPS env overrides it.
- Drafts and copy in `htp/` (gbp-copy, fb-copy, campaign drafts) and the static `htp/cong-trinh` pages.

**Owner:** Hughie

---

## 2026-11-11 — HTP Google Ads: the GA4 import is half done; funds run out tomorrow

**Checked in the account (afternoon, after Hughie's GA4 import):**
- Conversion actions (enabled): `zalo_click` (GA4, goal "Contact", Active, Count = Every), Clicks to call, AI-qualified call leads (goal "Phone call lead"), Business profile - Tracked call, Local actions - Directions. **`call_click` and `form_submit` are not imported.**
- Campaign `Werich` uses campaign-specific goals = **Phone call lead only** (1 of 1 campaigns). "Contact" is account-default but used by 0 of 1 campaigns, so even `zalo_click` doesn't count for the campaign.
- Auto-tagging on; call reporting on.
- **Funds ₫140,317** (Nov net cost ₫459,683 of ₫600,000 paid), auto-reload off: under one day at ₫150,000/day.

**Fix (Hughie's go-ahead needed for the account changes; the top-up is his card):**
1. Import `call_click` (→ Phone call lead) and `form_submit` (→ Submit lead form) from GA4.
2. Count = One on all three GA4 actions (one lead per click, not per tap).
3. Campaign settings → Goals → account-default goals; account-default = Phone call lead + Contact + Submit lead form; leave Get directions out.
4. Add funds or turn on auto-reload.

**Why:** Hormozi, *$100M Leads* (leaky bucket): until Ads can see the leads it can't tell a good click from a bad one, and the runbook's switch to Maximize Conversions (at ≥15 real leads in 30 days) can never trigger.

**Owner:** Hughie


---

## 2026-11-11 — HTP Google Ads: conversion tracking finished (all three website leads count)

**Done in the account (Claude, at Hughie's request "set up what is missed"):**
- Imported from GA4: `call_click` → goal **Phone call lead**; `form_submit` → goal **Request quote** (the GA4 import doesn't offer "Submit lead form"; the site form is a quote request). Both Primary, Count = One, 90-day click window.
- `zalo_click` (goal Contact): Count changed Every → **One**.
- Goal **Phone call lead** made account-default (Contact and Request quote already were). Get directions left off.
- Campaign `Werich` conversion goals: Phone call lead → **Phone call lead + Contact + Request quote** (including the new Website source under Phone call lead). Saved and re-read: each lead goal shows "1 of 1 campaigns".
- Left as is: the data-source checkboxes (phone calls stayed on, since an existing action uses them); no Google tag install (GA4 measures these events); values unchanged; bidding stays Maximize clicks, so the goals are used for reporting only for now.

**Limits found:** "Clicks to call" (Google hosted) tracks the Call button on location-based ads, is locked, and isn't included in account goals. Taps on the Search ad's own call button can't become conversions in Vietnam (needs forwarding numbers); read them as clicks with click type "Phone calls".

**Not done (needs Hughie):** add funds. ₫140,317 left with auto-reload off, under one day at ₫150,000/day.

**Owner:** Hughie

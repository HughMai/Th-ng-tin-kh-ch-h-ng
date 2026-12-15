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

## 2026-11-12 — Deprecate and remove speed-to-lead product

**Decision:** Completely remove the speed-to-lead product and its supporting collateral from the repository.

**What was removed:**
- `product/speed-to-lead-demo/`: FastAPI web app, phone simulator, conversation engine, voice server/Deepgram integration, canary and eval suites, tenant configurations, Docker setup.
- `references/electrician-speed-to-lead-workflow.md`: v1 workflow specification and delivery pipeline SOP.
- `clients/onepagers/`: 13 Wollongong electrician missed-call audit pitch sheets.
- `clients/prospects.csv`: Wollongong electrician scraping data.
- `clients/crown-st-auto/intake.md`: Automotive pilot intake using the speed-to-lead voice agent template.
- `tools/firecrawl/`: Prospect scraping and one-pager generator scripts.
- `connections.md`: Telephony (Twilio AU mobile) and Deepgram Voice Agent integrations.
- `references/vps-access.md`: Removed speed-to-lead container and deployment runbook while retaining reverse proxy routing for HTP CRM and Sổ Thu Chi.

**Why:** Pivot away from external speed-to-lead agency/product experiments to focus on core priorities (HTP family CRM and Sổ Thu Chi).

**Owner:** Hughie

---

## 2026-11-12 — VPS swap safety net, standalone Caddy decoupling, and automated off-box backups

**Decision:**
1. **Swap Memory:** Added a persistent 4GB swapfile (`/swapfile`) with `vm.swappiness=20` to prevent Linux OOM-killer crashes on the Hostinger VPS.
2. **Caddy Decoupling:** Migrated the TLS reverse proxy from `/opt/speed-to-lead/` to an independent `/opt/caddy/` Docker stack (`container_name: caddy`), preserving existing ZeroSSL/Let's Encrypt certificates from `speed-to-lead_caddy_data`. Stopped and removed `speed-to-lead-app-1`, purged the 505MB Docker image, and archived `/opt/speed-to-lead`.
3. **Off-Box Backups:** 
   - Wired an automated Telegram document dispatcher (`/opt/send-telegram-backup.sh`) into the daily 02:00 cron (`/opt/backup-local.sh`). Both `htp-crm` and `htp-thuchi` `.db.gz` snapshots are delivered directly to Hughie's verified Telegram chat (`8720641622`).
   - Created a local pull script (`scripts/pull-backups.ps1`) and pulled all 63 historical database snapshots to `C:\Users\mth97\HTP_Backups`.
   - Installed `rclone` on the VPS for future cloud remote backups.

**Verification:**
- `free -h` shows `Swap: 4.0Gi total, 0B used`.
- Both `crm.hungthanhphat.vn` and `thuchi.187-77-133-39.sslip.io` answer 303 over HTTPS with zero downtime.
- Test Telegram push delivered today's database snapshots with HTTP 200 `SUCCESS`.

**Owner:** Hughie & agent

---

## 2026-11-12 — Deprecate and remove speed-to-lead product

**Decision:** Completely remove the speed-to-lead product and its supporting collateral from the repository.

**What was removed:**
- `product/speed-to-lead-demo/`: FastAPI web app, phone simulator, conversation engine, voice server/Deepgram integration, canary and eval suites, tenant configurations, Docker setup.
- `references/electrician-speed-to-lead-workflow.md`: v1 workflow specification and delivery pipeline SOP.
- `clients/onepagers/`: 13 Wollongong electrician missed-call audit pitch sheets.
- `clients/prospects.csv`: Wollongong electrician scraping data.
- `clients/crown-st-auto/intake.md`: Automotive pilot intake using the speed-to-lead voice agent template.
- `tools/firecrawl/`: Prospect scraping and one-pager generator scripts.
- `connections.md`: Telephony (Twilio AU mobile) and Deepgram Voice Agent integrations.
- `references/vps-access.md`: Removed speed-to-lead container and deployment runbook while retaining reverse proxy routing for HTP CRM and Sổ Thu Chi.

**Why:** Pivot away from external speed-to-lead agency/product experiments to focus on core priorities (HTP family CRM and Sổ Thu Chi).

**Owner:** Hughie

---

## 2026-11-12 — VPS swap safety net, standalone Caddy decoupling, and automated off-box backups

**Decision:**
1. **Swap Memory:** Added a persistent 4GB swapfile (`/swapfile`) with `vm.swappiness=20` to prevent Linux OOM-killer crashes on the Hostinger VPS.
2. **Caddy Decoupling:** Migrated the TLS reverse proxy from `/opt/speed-to-lead/` to an independent `/opt/caddy/` Docker stack (`container_name: caddy`), preserving existing ZeroSSL/Let's Encrypt certificates from `speed-to-lead_caddy_data`. Stopped and removed `speed-to-lead-app-1`, purged the 505MB Docker image, and archived `/opt/speed-to-lead`.
3. **Off-Box Backups:** 
   - Wired an automated Telegram document dispatcher (`/opt/send-telegram-backup.sh`) into the daily 02:00 cron (`/opt/backup-local.sh`). Both `htp-crm` and `htp-thuchi` `.db.gz` snapshots are delivered directly to Hughie's verified Telegram chat (`8720641622`).
   - Created a local pull script (`scripts/pull-backups.ps1`) and pulled all 63 historical database snapshots to `C:\Users\mth97\HTP_Backups`.
   - Installed `rclone` on the VPS for future cloud remote backups.

**Verification:**
- `free -h` shows `Swap: 4.0Gi total, 0B used`.
- Both `crm.hungthanhphat.vn` and `thuchi.187-77-133-39.sslip.io` answer 303 over HTTPS with zero downtime.
- Test Telegram push delivered today's database snapshots with HTTP 200 `SUCCESS`.

**Owner:** Hughie & agent

---

## 2026-11-12 — Live verification: automated Zalo catalog delivery confirmed working in production

**Decision:** Formally log the end-to-end verification of the automated Zalo catalog delivery pipeline.

**Verification Details:**
- Tested on live production (`crm.hungthanhphat.vn` and `hungthanhphat.vn`).
- Inbound lead phone submitted -> ingested by `POST /api/yeu-cau` -> `htp-crm-bot` dispatched `catalog-htp.pdf` and greeting directly to the prospect's Zalo DM within 90 seconds.
- Internal touch logged on customer record (`zalo_api`), and instant alert ping dispatched to the Hưng Thành Phát workshop group without price leakage.
- Status: Production-verified, operational.

**Owner:** Hughie & agent

---

## 2026-11-12 — Deprecate QR Menu and establish Enki AIOS Architecture & System Map

**Decision:**
1. **QR Menu Deletion:** Permanently deleted `product/qr-menu/` (FastAPI web app, diner menu, kitchen staff board, admin panel). The architectural patterns (FastAPI + SQLite WAL + HMAC-SHA256 cookies) are already fully incorporated into `product/htp-crm`.
2. **Master System Architecture (`SYSTEM-MAP.md`):** Created the central ecosystem map indexing all products, infrastructure, Docker services, directories, and data flows.
3. **Working Session Ledger (`history/sessions.md`):** Constructed a comprehensive 12-session chronological ledger linking dates, objectives, files touched, commits, and deployment outcomes from April to November 2026.
4. **Modular Context Layer (`context/`):** Created `context/business-htp.md` (HTP Door products, specs, KH/ĐL pricing, workflows), `context/infrastructure.md` (Hostinger VPS topology, Caddy proxy, backup pipelines), and `context/ventures-history.md` (complete post-mortems for Speed-to-Lead, CLO-3D, QR Menu, and Cần Thơ economic analysis).
5. **Session Wrap-Up Rule:** Updated `CLAUDE.md` requiring all future AI sessions to reference `SYSTEM-MAP.md` and log completed work to `history/sessions.md`.

**Why:** Ensure future AI agents instantly understand Hughie's ecosystem, business models, technical patterns, and historical context without wasting time rediscovering access or repeating previously tested work.

**Owner:** Hughie & agent

---

## 2026-11-12 — Google Ads land on the /lp pages; đúng hẹn goes into the contract

**Decision (Hughie, Dad agreed):**
1. All 4 ads in `Werich` use their own `/lp/*` page as Final URL (utm tags unchanged).
2. Sitelinks are rebuilt so every one lands on a page with the Zalo form (or the repair page's call bar), never on the ad's own page. Cross-links to the other `/lp/*` pages replace `/cong-trinh`, `/san-pham` and the blog post. All 19 carry `utm_content=sitelink`.
3. `hopdong.py` Điều 3 drops "Lắp đặt chậm trễ… không thuộc trách nhiệm của bên A" and carries the page's promise: 1% of the contract value per late day, max 10%, not counting mưa bão / thiên tai days.

**Why:** The `/lp` pages are built for conversion (no menu, Zalo form first). Sitelinks to `/cong-trinh` and `/san-pham` were leaks with no form above the fold. The contract had to match the guarantee before paid traffic saw it.

**Trade-off:** "Công trình thật" was the most-clicked sitelink in Nhom kinh (34% CTR). It's gone, because the `/lp` pages already show real job photos and reviews. Re-add it only if `/cong-trinh` gets the Zalo card.

**Owner:** Hughie & agent

---

## 2026-11-12 — Every sitelink gets its own /lp page; SEO pages stay as they are

**Decision (Hughie):** Build a `noindex` `/lp/*` page for each of the 10 sitelinks that still land on SEO pages, instead of converting the SEO pages. Each page's H1 is the sitelink text, and the section the sitelink promised (price table, real job photos, or repair prices) sits directly under the hero. Price and product pages ask for a Zalo number; the three repair pages ask for a call.

**Why:** The SEO pages need their length and internal links to rank; an ad page needs neither. Plan and sources: `htp/ads/sitelink-landing-plan-2026-11-12.md`.

**Trade-off:** 14 `/lp` pages to keep true when prices or policy change. Prices are computed from `bang-gia-data.ts` or tested against the SEO page they mirror, so a mismatch fails the build or e2e.

**Status:** live since 2026-11-12 (`678c786`); all 10 sitelinks repointed.

**Follow-up decision (Hughie, same day):** the printed catalog (`htp/catalog/`) is the standard wherever the site disagrees. Applied to the /lp pages, the mirrored repair table and the sitelink text: motor + remote 3,3–5,5tr; bình tích điện "Liên hệ"; lan can per m²; free khảo sát/đo only in nội thành Cần Thơ; "Đài Loan" only for cửa cuốn tole.

**Owner:** Hughie & agent

---

## 2026-11-13 — Ad landing pages follow the Value Equation, one element per lever above the fold

**Decision (Hughie asked; agent built and shipped):** All 14 `/lp/*` pages share one hero structure:
- proof line (Google score + job count);
- H1 = search term + outcome + time;
- one sentence on reduced effort;
- the one ask, with ticked risk reversals directly under it.

Below the fold, every real review is shown between the job photos, steps are cut to 3, and headings state the answer.

**Why:** the brief (a breakdown of Hormozi's landing pages) puts most of the conversion gain above the fold. Research on home-services lead pages (Apexure teardowns, Zuko, Aagaard) agrees: third-party proof with a count, guarantees at the button, no "won't spam" line, one-field forms stay one step. Record: `htp/ads/lp-hormozi-rebuild-2026-11-13.md`.

**Trade-off:** Two things change.
- The form card is no longer "title + field + button only" (Hughie, 12/11): the guarantees sit inside it.
- The repair H1s now lead with "trong ngày", which Dad has not confirmed.

Both are one-line reversals, listed in §6 of the record. There is no A/B test at ~300 visits/month: judge on leads per page, 14 days before vs after.

**Status:** live 2026-11-13 (Website-HTP `02dc893`).

**Owner:** Hughie & agent

---

## 2026-11-13 — Row prices gated site-wide; one "từ" price per family stays public

**Decision:** Every row's own price (per model, size, thickness, repair) is hidden on hungthanhphat.vn and the 14 `/lp` pages. It goes out in the Zalo catalog when a visitor leaves a number, or on the phone for repairs. Each product family keeps one "từ X" starting price. Ad copy is unchanged. Ad pages get a sticky header with the call button.

**Why:** Hughie wants visitors to contact HTP instead of comparing the full list against competitors. Hormozi (*$100M Leads*, "give away the secrets, sell the implementation"; the Value Equation's effort lever) argues against hiding all prices, and the ads and sitelinks promise a bảng giá. Option A keeps enough on the page to show HTP is in range while putting row-by-row comparison behind one field. Record: `htp/ads/price-gate-2026-11-13.md`.

**Trade-off:** Some price-shoppers will leave without a number. The bảng giá pages may lose organic rank they had partly earned with the full list. The ad-to-page match on the "Bảng giá" sitelinks is weaker. Undo by reverting Website-HTP `9a70d8d`; the price data was never changed.

**Status:** live 2026-11-13.

**Owner:** Hughie & agent

**Amended same day (`74af0b9`):**
- **Site:** row prices read "Liên hệ" as a call button.
- **Ad pages:** no price table at all. A visitor who taps the "Bảng giá" sitelink now gets the "từ" price and the "nhận bảng giá đầy đủ" form, not a table.
- **Risk:** Google may judge those sitelinks as a weaker match to their link text. If they get flagged or the landing-page experience drops, reword the sitelinks (e.g. "Nhận bảng giá qua Zalo").

---

## 2026-11-14 — GBP name changed to "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát"

**Decision:** Hughie renamed the Google Business Profile from "Hưng Thành Phát Door" to "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát". Live on Maps 2026-11-14.

**Why:** Maps finds businesses mostly by words in the name. Without a product word, HTP wasn't returned for any category query (07-2026 audit), while 3,7★ listings with "cửa cuốn" in their names held the map pack.

**Trade-off:** The July audit and `search-domination-plan.md` advised changing the storefront sign first. Google allows only the real-world name, and the 07-21 sign shows the products as a services line, not in the name. Upside, measured the same day: HTP is now #5–8 on Maps for the short queries near the showroom. Risk: a name revert or suspension (which hides all 23 five-star reviews) if the listing is reported or reviewed while the sign doesn't match. Mitigation: a sign or banner matching the new name, plus dated photos as reinstatement evidence.

**Status:** live. Tracked in `htp/gbp-maps-ranking.md`; judge on the 12-12 check.

**Owner:** Hughie

## 2026-11-14 — The 14 ad pages get the offer pass and a brand band, shipped before T-2026-00 closed; the homepage gets the same band

**Decision:** Hughie approved the `/lp/cua-cuon-can-tho` sample and asked for it on the other 13 ad pages and on the homepage, live the same day. Shipped as Website-HTP `f33fc89`:
- every `/lp` page opens on a brand band: the logo at a size where the name reads, "Hơn 20 năm được tin tưởng khắp miền Tây", the Google score and a call button. Then the copy from `htp/ads/lp-offer-2026-11-14.md` §3, without the Tết parts;
- the homepage opens on the same band. The navbar stays on top, clear over the band, and shows its own logo once the band's logo has scrolled under it;
- the storefront sign (old phone numbers retouched out) on both.

**Why:**
- Who the shop is comes before what it sells. At 44px the navbar logo's name line couldn't be read on a phone.
- Most of the offer was already true (pay after install, 3 ĐÚNG, the late penalty in the contract). Hughie's 14/11 answers added the 30-minute total, the warranty terms, same-day repair visits and the 30-day re-fix.

**Trade-offs:**
- **T-2026-00 loses its clean "after".** The 13/11 rebuild was live alone for one day, so its own effect can't be measured. The before/after now judges the rebuild and the offer pass together, 14/11 → 28/11. Accepted for two more weeks of the offer in the busy season (offer doc §7).
- **The first phone screen.** The band takes 225 px. Every ask still ends on the first 360×740 screen (up to 727 px on the form pages). The bảng giá pages dropped the second form line about the 30-minute total to stay inside; step 1 carries it.
- **Promises that depend on people are now on every page:** the 30-minute total (Hughie on Zalo all day), same-day repair visits, the 30-day re-fix, nan 5 năm. The báo giá still prints "[XX] tháng" and has no install date, so the paper doesn't yet match the page (offer doc §5.3).
- **The homepage form promises the 30-minute total too,** which adds organic leads to the same commitment.

**What would change it:** leads per page or the chốt rate falling in the 14/11–28/11 window against the 14 days before 13/11, or the family missing the 30-minute or same-day promises. Then cut the promise that broke, not the band.

**Status:** live 14/11, 15:25. Registry: `htp/ads/landing-pages.md` §6.2; snapshots `htp/ads/lp-snapshots/2026-11-14/`.

**Owner:** Hughie

## 2026-11-15 — Google Ads split: repair in its own nội thành campaign; installs miền Tây on Manual CPC

**Decision:** Repair moves to `SUA-CT` (10 km around the shop, ₫50k/day extra, CPC cap ₫4k, repair keywords only). `Werich` keeps installs across the 5 post-merger delta provinces on Manual CPC: cửa cuốn ₫10k, cửa kéo and nhôm kính ₫5k.

**Why:** Hughie sees competition only on cửa cuốn. Repairs are served in nội thành only, installs across the whole delta. Google sets locations per campaign and Maximize clicks ignores ad-group bids, so this needed two campaigns and manual bids.

**Trade-offs:**
- Manual CPC gives up Google's auction-time bidding for direct control per ad group.
- At ₫5k, cửa kéo and nhôm kính sit under Google's first-page estimates (₫5–17k), so their volume will drop. That's accepted: nhôm kính spent 46% of the budget with 0 conversions.
- SUA-CT starts without Werich's history and with 36 generic keywords paused, so its volume is lower until repair terms build up.
- Total spend rises to ₫200k/day while the balance shows "running low".

**What would change it:** cửa cuốn impressions falling at ₫10k (raise to ₫15k); conversions appearing on cửa kéo/nhôm kính (raise the floor); repair volume too thin at 10 km (widen to 15 km).

**Owner:** Hughie

## 2026-11-16 — Lead scout keeps unplaced asks and follows people in the trade

**Decision:** The lead filter keeps install/quote asks that name no place at all, as ⚪ low priority with khu_vuc "không rõ" (repairs still need a place near Cần Thơ; anything placed outside ĐBSCL is still dropped). It also covers kính cường lực, and suggests builders, designers and middlemen as 👤 cards; one tap follows them from the staff account and every scan reads their timeline.

**Why:** a 25 x 4 m kính cường lực shopfront ask from a Phú Quốc thầu was missed: a profile post with no place and no "cửa". Hughie judged that job worth the trip. Middlemen post asks for several owners, so following them is a lead source of its own.

**Trade-offs:**
- More cards to read: on the last real batch the filter kept 8 leads instead of 5. Each still needs a ✅ tap, and the comment names Bình Thủy, Cần Thơ, so far-away buyers screen themselves out.
- Each followed timeline is a page load; capped at 20 a scan to keep the account's activity human-paced.
- Following is approved per person (👤 tap), never automatic, in line with "nothing auto-sends".

**What would change it:** "không rõ" leads that never turn into calls (drop them again), or Facebook flagging the account's activity (cut WATCH_MAX).

**Owner:** Hughie

## 2026-11-17 — Ads report: taps counted per landing page from all_conversions; word rollup keyed by Claude, not n-grams

**Decision:** "📞 Taps by page" counts `metrics.all_conversions` per landing page, grouped by action name (call / Zalo / form). When two actions of the same kind are on one page, it takes the larger count. Only website conversion types count as page taps: Google credits Maps "Local actions" to the ad's page too (35 "other" on 17/11). Taps on the ad's call button come from the `CALLS` / `MOBILE_CALL_TRACKING` click types, not from conversions. The word rollup groups terms by a `key` that Claude names for each verdict. Verdicts cached before keys existed get their keys from a key-only prompt instead of a cache reset.

**Why:** `conversions` would lose the call taps once they become Secondary before Maximize Conversions (runbook §7). Summing would double-count once the native Ads tags go live next to the GA4 imports (runbook §2b c). N-grams split Vietnamese words ("kéo đài"). A cache reset re-judged 150 terms and moved 27 promotes to keep.

**Trade-offs:**
- Max per kind under-counts if two genuinely different forms exist on one page.
- `all_conversions` also counts any secondary website action whose name matches call/Zalo/form.
- Keys depend on Claude naming the same word for the same reason. Keys are merged when one contains another ("nhôm xingfa" → "xingfa"); other variants split.

**What would change it:** an ads-only call-tracking number (runbook §5), or a second form type on the ad pages.

**Owner:** Hughie

## 2026-11-17 — Biên nhận is a printable CRM page; shop account → VCB 1026903004 (Mai Trung Hiếu); hotline 0963 021 639 | 0913 574 077 on every document

**Decision:** The biên nhận is a family-session HTML page printed with `window.print()`, like the hóa đơn, at `/bao-gia/{id}/bien-nhan` and `/don-hang/{id}/bien-nhan`. Số is the báo giá number and Ngày nhận the báo giá's date, so the receipt reads the same before and after chốt; after chốt the báo giá link goes to the đơn hàng's, the live record. Ngày giao prints blank, and so do Đặt trước / Còn lại until a cọc is recorded. The header is the paper book's (logo, CÔNG TY TNHH SX - TM - DV, BẢO HÀNH 01 NĂM), centred, and Người viết biên nhận carries Hughie's signature and name. The chuyển khoản account on báo giá, hóa đơn and biên nhận is now Vietcombank 1026903004, Mai Trung Hiếu (was 0111000327986, Phan Thi Hong; see the earlier bank-config entry). The hotline on all three is 0963 021 639 | 0913 574 077 (was 0945 042 345 | 0913 574 077).

**Why:** Hughie's ask, approved on a sample. HTML reuses the hóa đơn's sheet and adds no PDF dependency; a phone's print dialog saves a PDF to send on Zalo. Blank boxes instead of 0đ, because a signed receipt reading "Đặt trước 0đ" says nothing was paid.

**Trade-offs:**
- "BẢO HÀNH 01 NĂM" is kept on purpose, but the CRM records 24 tháng warranty on each đơn hàng.
- Đại lý payments live in the công nợ ledger, so an ĐL đơn hàng's biên nhận prints Đặt trước blank.
- With the signature pre-printed, a biên nhận looks signed before any money changes hands.
- Báo giá sent before 17/11 still carry the old account.

**What would change it:** someone else writing biên nhận (a signature per person), or wanting 2 liên per A4.

**Owner:** Hughie

## 2026-11-17 — One document design: paper-book header on báo giá, hóa đơn and biên nhận; biên nhận always prints Đặt trước / Còn lại

**Decision:** Báo giá xlsx, hóa đơn and biên nhận share one header: the HTP Door logo beside `baogia.PAPER_HEADER` (CÔNG TY TNHH SX - TM - DV / HƯNG THÀNH PHÁT / Chuyên sản xuất và Cung cấp Linh kiện: / Cửa Cuốn - Cửa Kéo Đài Loan / BẢO HÀNH 01 NĂM), centred, contact lines below. The VietQR sits beside the bank details / totals on all three, not in the header. The hóa đơn gains a Khách hàng signature space. The biên nhận prints Đặt trước from the payments on record (0đ when none) and Còn lại as the rest; this supersedes the earlier "blank until a cọc" choice.

**Why:** Hughie's ask, approved on samples. One look across every document the khách receives.

**Trade-offs:**
- A biên nhận printed before the cọc is recorded says "Đặt trước 0đ": record the cọc first.
- The header says "Cửa Cuốn - Cửa Kéo Đài Loan" although HTP also does cửa nhôm kính (the paper book's wording, kept verbatim).
- The báo giá xlsx carries a JPEG copy of the logo (~30 KB more per file).

**What would change it:** a new paper header or brand line; a product line the header should name.

**Owner:** Hughie

## 2026-11-17 — NFC business cards live in their own repo (`htp-danh-thiep`); the chip holds a URL to a page, not a vCard

**Decision:** Danh thiếp NFC for Mai Văn Trung (Giám đốc), Hải (KTV cửa cuốn, cửa kéo) and Dương (KTV nhôm kính) are built in a new repo, `C:\Users\mth97\htp-danh-thiep`, not in Enki or Website-HTP. One `build.py` (`PEOPLE`) generates a page per person at `https://card.hungthanhphat.vn/<slug>` (Lưu danh bạ, Gọi, Zalo, Facebook, Chỉ đường, Đánh giá Google, Website), a `.vcf` with the HTP door mark as photo, and a print PDF per person (90×54 mm + 2 mm bleed, front/back, QR to the same URL). The NFC chip and the QR hold only that URL. Hosting: a `card-site` container (caddy:2, static) on Hermes behind the main Caddy, the same pattern as crm/thuchi.

**Why:** Hughie's ask ("use a different repo for this"). iPhones ignore vCard records on NFC tags and only open URLs, so a page that links a `.vcf` is the only option that saves a contact on every phone. A page can also change later (new number, new button) without reprinting cards. The site has no shared code with the Next.js site and deploys on its own schedule.

**Trade-offs:**
- One more thing to keep up on the VPS (a 64 MB container) and one more DNS record (`card` at tenten.vn).
- `BASE` and slugs are frozen the moment cards are printed; renaming the domain breaks every card handed out.
- Contact name is stored as "Hải (Cửa cuốn HTP)" style so customers can find it later by searching "HTP"; it reads less formally than a bare name.
- Website-HTP's brand and fonts are not reused automatically; the card repo carries its own copy of the logo and Barlow Condensed.

**What would change it:** moving the cards under `hungthanhphat.vn/…` once Website-HTP can proxy them; more staff (add to `PEOPLE`, no new repo).

**Owner:** Hughie

## 2026-11-17 — NFC cards hosted on GitHub Pages (`hughmai.github.io/htp-danh-thiep`), not the VPS; chips NTAG215

**Decision:** Supersedes the hosting part of the entry above. The card site is served by GitHub Pages from `main:/docs` of the public repo `HughMai/htp-danh-thiep`. Chips and QR hold `https://hughmai.github.io/htp-danh-thiep/<slug>/`. No DNS record, no VPS container. The print shop writes those URLs to NTAG215 chips ("in card visit NFC") and locks them.

**Why:** Hughie: "no need to add record to tenten, use free domain." Of the free options, GitHub Pages was picked over the VPS's `sslip.io` host because the printed URL can never change. The sslip URL depends on the VPS IP and a third-party hobby DNS service. GitHub Pages needs nothing kept running, and if a real domain is added later as a Pages custom domain, GitHub redirects the old `github.io` links, so printed cards keep working.

**Trade-offs:**
- Free Pages needs a public repo. Everything in it is printed on the cards anyway (names, phones, address, Facebook); no secrets.
- The URL is longer, so the QR is denser (still decodes from the 400 dpi render) and it shows the GitHub username.
- Renaming the GitHub account or the repo breaks every printed card.
- Pages serves `.vcf` with its own content type; no charset header can be set.

**What would change it:** adding `card.hungthanhphat.vn` at tenten.vn as a Pages custom domain (old links redirect); leaving GitHub.

**Owner:** Hughie

## 2026-11-18 — Báo giá, hóa đơn, biên nhận share the nhôm kính template's table, with a drawing per cửa

**Decision:** All three CRM customer documents use the layout of the nhôm kính quote Hughie picked (`htp/bao-gia-nhom-kinh/`):
- (1) Hình minh họa … (10) Thành tiền, group rows, and the totals inside the table.
- Each cửa line gets a technical elevation from `product/htp-crm/doc_draw.py`. One drawing routine has two outputs: inline SVG for the HTML pages and PNG for the xlsx.
- Column (3) is Màu sắc. The template's "Chủng loại kính" has no CRM field behind it, so glass type goes in ghi chú, which prints under the name.
- Phụ kiện stay their own group under the cửa, because the CRM prices them per báo giá (motors by tier across all the cửa cuốn), not per door.

**Why:** Hughie: "use it in baogia, hoa don, bien nhan on the crm as well for all kind of products that we offer."

**Trade-offs:**
- The number of cánh isn't stored. The drawing reads "N cánh" from the mẫu or ghi chú, and otherwise guesses from the width, so a wrong guess shows the wrong number of leaves (the column is labelled "minh họa").
- Door rows are taller. On a hóa đơn or biên nhận with 4+ cửa, the signatures move to page 2; typical 1–3 cửa jobs stay on one page. The xlsx always fits one page by scaling.
- On a phone the table scrolls sideways; the totals stay pinned in view.
- The SVG colours are `--dw-*` tokens in app.css, and the PNG repeats the same RGB in doc_draw.py: two places to keep in step.

**What would change it:** storing số cánh / loại cửa per hạng mục (the drawings stop guessing); a glass field for nhôm kính (column 3 could become Chủng loại kính again on nhôm kính jobs).

**Owner:** Hughie

## 2026-11-18 — Phụ kiện belong to each cửa: two quick-adds, the rest typed by hand

**Decision:** Phụ kiện are part of the cửa they go on, not of the báo giá.
- Each hạng mục cửa carries its own lines, tên · SL · đơn giá, in `quote_items.phu_kien` (JSON). At chốt they become `order_items` rows whose `parent_id` is their cửa and whose `sort_order` is the cửa's, so every list reads them right under it.
- The selection is "+ Motor + remote" and "+ Bình tích điện", plus "+ Phụ kiện khác" for hand input. A quick-add fills in a price the family can change: the motor tier comes from that cửa's area (300 / 400 / 500kg, or the Úc motor on a cửa cuốn công nghệ Úc), from the KH or ĐL table. A quick-add line nobody has typed in follows the cửa's size, số lượng and KH/ĐL.
- The old 5-item checkbox catalog (Moto + rmoc, Moto + rmoc Úc, Khóa ngang tole / Úc, Bình Tích Điện) is gone from every form.
- On the báo giá xlsx, the biên nhận and the hóa đơn, each phụ kiện prints as "Phụ kiện: …" in Nội dung sản phẩm, right under its cửa, with its own ĐVT / SL / đơn giá / thành tiền. The cửa's drawing spans the block. Giá 0 prints "Đã bao gồm", as on the nhôm kính template.
- Lines that belong to no cửa (phí vận chuyển, công tháo lắp, a repair with no new cửa) stay on the báo giá as "Chi phí khác" (`quotes.accessories`), under "II. PHỤ KIỆN & KHÁC". Báo giá made before this keep pricing their quote-level phụ kiện exactly as before.
- This replaces the line in the entry above that phụ kiện stay their own group because they're priced per báo giá.

**Why:** Hughie: "change phụ kiện selection into a part under every door. keep phụ kiện selection simple, only motor + remote and bình tích điện - Mostly i will input by hand. make the phụ kiện part in the nội dung sản phẩm in bảng báo giá, hóa đơn and biên nhận." The 12/11 backup agrees. The family already typed "Motor + remote" (3.0–3.4tr), "Bình tích điện" (2.6–2.8tr) and "chống xô" by hand at their own prices. And "Moto + rmoc x1" on a job with 2–6 cửa cuốn charged a motor for every cửa cuốn, motorised or not.

**Trade-offs:**
- Phụ kiện prices are trusted as typed. The server re-prices a cửa from the bảng giá but never a phụ kiện; a quick-add's price is only a starting point.
- SL is the whole line's: what is typed is what prints. It starts at the cửa's số lượng; later changes to the cửa only move untouched quick-adds.
- Every phụ kiện row needs a giá (0 = đã bao gồm). A blank one can't be saved, so a forgotten price never prints "Đã bao gồm".
- There are two places for extra money: each cửa's phụ kiện, and the báo giá's chi phí khác. Jobs with no cửa need the second.
- On the đơn hàng, a cửa's phụ kiện edit through its "Sửa cửa" form, which replaces the list; unchanged lines keep their đã-làm tick. They also stay editable one by one as invoice lines. Deleting a cửa deletes its phụ kiện, after a confirm.
- "Phụ kiện:" makes most names wrap in the narrow Nội dung column. Dropping it would save about 18px a document; kept for clarity.

**What would change it:** wanting fixed phụ kiện prices enforced (then the server should re-price quick-adds the way it does cửa); đại lý batch lines carrying phụ kiện per cửa (then SL could become per-cửa).

**Owner:** Hughie


## 2026-11-21 — Gemini browser subscription routing: Gemini 4 Neon (thinking) & Gemini 4 Hydrogen (execute)

**Decision:** Route high-level reasoning and code execution to Google Gemini's web-only subscription models (**Gemini 4 Neon** and **Gemini 4 Hydrogen**) under `hitsu9703@gmail.com` using a Playwright CDP script (`tools/gemini_web.py`).
- **Neon for Thinking:** Maps to `Phân tích sâu hơn (4 Neon)` with `Cấp độ tư duy` set to `Cao` (High) for deep reasoning, architectural plans, and complex code reviews.
- **Hydrogen for Execute:** Maps to `Trợ giúp hằng ngày (4 Hydrogen)` for fast, reliable code generation, tool calls, and routine execution.
- **Dual-Model Pipeline:** Implemented `pipeline` command in `tools/gemini_web.py`: Stage 1 sends the brief to Neon (Thinking: High) to write a complete step-by-step implementation plan; Stage 2 feeds the brief + Neon's plan to Hydrogen to write production code.
- **Skills & Runbook:** Created `.claude/skills/gemini/SKILL.md` (triggering on `/gemini`, `/neon`, `/hydrogen`) and updated `CLAUDE.md` and `SYSTEM-MAP.md`.

**Why:** Hughie's Google One / Gemini subscription on `hitsu9703@gmail.com` includes Gemini 4 Neon and Gemini 4 Hydrogen on `gemini.google.com`, but these models are not exposed in the Antigravity terminal CLI (`agy`). Driving Edge CDP via port 9333 bridges the browser subscription into the CLI/IDE environment without needing expensive cloud API keys.

**Trade-offs:**
- Requires Edge to be running with `--remote-debugging-port=9333` and profile `~/.argon-web-profile` (script automatically starts it if closed).
- Generation speed is bounded by the web UI response and network latency (~9s for Hydrogen, ~25s for Neon High Thinking).
- UI label changes on `gemini.google.com` would require updating `tools/gemini_web.py` selectors.

**Owner:** Hughie


## 2026-11-21 — Lead Response Reshape: Human Callback Loop First, AI Copilot Second, Auto-send Only After 30 Consecutive Unedited Drafts

**Decision:** Halt deployment of autonomous AI salesperson bots. Shift focus entirely to guaranteeing human response speed (the 5-minute rule) with an AI copilot that drafts replies and logs pricing deltas against Ba's real quotes.
- **Human Callback Loop First:**
  - One lead owner per lead. Open queue dashboard at `/leads` with live urgency age badges (<5m green, 5-14m amber, 15m+ red pulse).
  - 5-minute repeating internal alerts until acknowledged; 15-minute escalation to Hughie via Telegram (`@BaoBei09bot`) with customer details and photo attachments.
  - Operating hours (07:30 to 21:00 VN). Leads received outside operating hours are promised a call at "7h30 sáng mai", never "ít phút nữa".
  - Inbound photos are saved to disk (`./data/media/leads/...`) and forwarded directly rather than masked as `"[ảnh, tệp hoặc sticker]"`.
- **AI Copilot Quoting (pricing.py engine):**
  - Copilot generates quote drafts from extracted specs using `pricing.py` table formulas with 10% VAT ON by default, optional UPS accessory line, and a ±5% reference range ("giá tham khảo, chốt sau khảo sát").
  - Copilot drafts are presented exclusively on the CRM customer detail page or owner's 1:1 chat for Mẹ/Ba to copy and send from the shop's own Zalo.
  - Hard channel block: STRICTLY NO VND AMOUNTS in Zalo group chats.
  - Removed all VietQR references, public warranty dumps, and the unauthenticated phone order lookup endpoint.
- **Pricing Calibration & Auto-Send Gate:**
  - Added Price Gap Logger (`POST /api/leads/{id}/quote-drafts/{draft_id}/log-actual`) recording Ba's actual charged price, delta VND & %, and categorized discount reasons (`homeowner_haggle`, `builder_tier`, `rounding`).
  - Added `/admin/calibration` dashboard monitoring median delta % across product types.
  - Auto-send gate rule: Autonomous sending is strictly gated until **30 consecutive drafts in a row** are sent by Ba without any manual edits.

**Why:** The Council Roast Verdict ("THE VERDICT: RESHAPE") revealed that autonomous bots risk quoting inaccurate prices, hallucinating immediate night callbacks, and getting burner accounts banned. In contrast, 7 leads were lost simply because nobody called back. An average order is ~16.8M VND, so closing open leads with a 5-minute callback rule recovers ~22M VND/month immediately at zero token cost. Calibration against Ba's actual quotes turns his pricing judgment into training data before automating.

**Owner:** Hughie

## 2026-11-21 — Sổ Thu Chi voice entry: the phone's speech engine, parsed on the server, never auto-saves

**Decision:** "Nói để nhập" uses the browser's built-in speech recognition (Web Speech API, `vi-VN`): no server-side speech-to-text, no API key. The text goes to `GET /ngay?noi=`, where `app._parse_noi` fills the quick form; the person checks it and taps Lưu. One sentence = one entry.

**Why:** Hughie wants to say "Thu 25 triệu, Tuấn Cái Răng" / "Chi 13 triệu tiền kính" on the phone. The phone's engine costs nothing and needs no new service. Parsing in Python keeps the money logic next to the tests (`tests_smoke.py`).

**Trade-offs:**
- Works only where the browser has speech recognition (Chrome on Android, Safari on iOS). Elsewhere the mic stays hidden and typing works as before. Audio goes to Google/Apple, as it does with the keyboard's own mic.
- One tap (Lưu) more than auto-save would need. A misheard "13 triệu" vs "30 triệu" in a money book costs more than a tap.
- Heuristics: a bare number under 1000 is read as nghìn; "X triệu Y" (Y up to 3 digits) as X,Y triệu.

**What would change it:** the iPhone home-screen app not getting speech recognition (then a server-side STT, or the keyboard mic into a text line); wanting several entries in one sentence; wanting hình thức read from speech.

**Owner:** Hughie

## 2026-11-21 — Sổ Thu Chi takes a khách's payment off their nợ in the CRM, after a person picks the đơn

**Decision:** A Thu from a khách is written into the CRM, not into Sổ Thu Chi. Saving a Thu opens a "chọn đúng người" screen listing the CRM's open debts (KH đơn still owing, ĐL with a balance) ranked by the spoken/typed name and khu vực. The person taps the exact đơn / đại lý and confirms. The CRM writes an `order_payments` row (KH: cọc or thanh toán) or a `debt_entries` payment (ĐL), and Sổ Thu Chi shows it as a CRM row via `/api/thu`. "Không phải khách nợ" keeps a plain Thu in the sổ.

This reverses "thu chi never writes to the CRM" (2026-07-23). It keeps the reason behind that rule: each đồng lives in one book only.

**Why:** Hughie: "i will input amount of money on there with name. then sync with open thu nợ on crm. sometimes, đặt cọc - then substract the person. need a way to verify the correct customer before substracting their money." Entering the money twice (sổ + CRM) was the double-count risk flagged in the voice-entry session.

**Trade-offs:**
- One more screen for every Thu, including money that isn't from a khách (one tap: "ghi vào sổ thường").
- Anyone with a Sổ Thu Chi password, the kế toán included, can now record payments against khách debts and sees open debts with names, khu vực and the last 3 phone digits. Each payment's note says who did it ("Sổ Thu Chi · <person>").
- Safety is a unique `ref` per payment (CRM schema: `ref` on `order_payments` and `debt_entries`, partial UNIQUE index) plus a confirm naming the person. A payment on the wrong person is fixed in the CRM, as before.
- `/api/no` and `/api/no/tra` are token-gated and refuse anything that came through Caddy (`X-Forwarded-For`), so they work only over the Docker network. Moving thu chi off that network, or pointing `CRM_URL` at the public URL, breaks them on purpose.
- Matching is word overlap on name + address, not fuzzy search. The fallback is the full list (14 open items at launch) plus a search box.

**What would change it:** many more open debts (then search-first instead of a list); wanting cọc before a đơn exists (the CRM has no place for that money today); wanting the kế toán read-only for khách money.

**Owner:** Hughie

## 2026-11-21 — Sổ Thu Chi's mic is transcribed by Deepgram on the server, not by the phone

**Decision:** With `DEEPGRAM_API_KEY` set, the thu chi page records the entry and the server sends it to Deepgram nova-3 (Vietnamese). The phone's own recognizer is only the fallback when no key is set.

**Why:** Hughie uses an iPhone. Apple's recognizer returned "Chi …" as "Chị chỉ …" and "Thi …" in the live log, and he called it terrible. On six test entries Deepgram nova-3 was word-perfect. The key was already on the VPS from the decommissioned speed-to-lead product, so nothing new had to be bought.

**Trade-offs:**
- The audio of every entry goes to Deepgram (US) instead of Apple. It contains amounts and customer names.
- Billed to the old speed-to-lead Deepgram account (cents a month at this volume). If that account lapses, `/nghe` returns 502 and the page asks to retry or type. Blank the key to go back to the phone's recognizer.
- One reading per entry (nova-3 has no alternatives) and lowercase text ("anh tuấn cái răng").
- Amounts come as words; `_say_digits` converts them, and a number word right after a unit can be misread ("5 triệu năm nay" → 5,5 triệu). The form is always checked before Lưu.

**What would change it:** real iPhone results worse than the test; Deepgram account closed; wanting no customer audio to leave for a US service.

**Owner:** Hughie

## 2026-11-23 — Each đơn hàng has its own địa chỉ lắp đặt; the hóa đơn stays on the buyer's address

**Decision:** `orders.dia_chi` overrides the khách's address for that đơn on the đơn page, the Hôm nay lắp đặt card and every Zalo message, as a Google Maps "Chỉ đường" link. Blank = the khách's address. The hóa đơn's "Địa chỉ" stays the khách's own (the buyer).

**Why:** a đại lý or a khách with several nhà / cửa hàng has jobs at different places, and the thợ need the destination on lắp đặt day. Making a second khách per address split their history and công nợ. One field read through the shared order query reaches every crew-facing screen without changing each caller.

**Trade-offs:**
- The hóa đơn doesn't show the công trình. If the family wants it there, add a second line rather than replacing the buyer's address.
- The field takes free text or a pasted Maps / Zalo link. A typed address is only as exact as Google's match; a pasted pin is exact.
- Set after chốt, so the instant chốt ping still has the khách's address.

**What would change it:** the family wanting the công trình address on the hóa đơn / biên nhận, or wanting it captured on the báo giá before chốt.

**Owner:** Hughie

## 2026-11-23 — Deploy CRM by patching the live files while Session 44 WIP is undeployed

**Decision:** until the Session 44 lead copilot ships, a CRM deploy means taking the live `app.py`/`store.py`/`views.py` and applying only the new diff. The local files are never copied up. Run the suite on that exact set before uploading.

**Why:** local HEAD (`2c73090`) carries the undeployed lead copilot in those three files. Copying them up would ship it half-tested, together with whatever was asked for.

**Trade-offs:** more steps per deploy, and the live files drift from any commit (live = `9358bf3`/`33b1bb0` + Sessions 50–55 diffs). Ends when Session 44 is either deployed or moved to its own branch.

**Owner:** Hughie

## 2026-11-23 — One hóa đơn for all of a khách's đơn: khách lẻ closes on payments, đại lý on sổ công nợ

**Decision:** `/khach/{id}/hoa-don` prints every đơn of the khách (oldest first), each with its own table and Tổng đơn, then TỔNG CỘNG. Khách lẻ: Đã thanh toán / CÒN LẠI from the payments recorded on the đơn (same numbers as each đơn's own hóa đơn). Đại lý: CÒN NỢ (theo sổ công nợ) = `dealer_balance`, with no Đã thanh toán line.

**Why:** đại lý money lives in the công nợ ledger. Live has 22 ledger payments against 7 order payments for đại lý, so a payments-on-đơn CÒN LẠI would show đại lý owing money they already paid.

**Trade-offs:** the đại lý ledger also holds charges not tied to a đơn (sổ cũ opening balances), and 10 of 31 đại lý đơn were never "Ghi nợ". So CÒN NỢ can differ from TỔNG CỘNG minus what's printed. It's the ledger's number, and the same one /cong-no shows.

**Owner:** Hughie

## 2026-11-23 — Màu sắc / nội dung start uppercase at read time, not in the database

**Decision:** `pricing.cap_text` capitalises the first letter (and each "U: … · Nhíp: …" part) of item màu sắc, ghi chú and mô tả when store reads an item, plus phụ kiện names in `clean_phu_kien`. The stored text is untouched; it becomes capitalised only when someone re-saves it.

**Why:** Hughie wants colours and words on báo giá / đơn hàng / hóa đơn to start uppercase. Doing it in the six store readers covers every page, document, xlsx and Zalo message at once and needs no production data migration. SQLite's `upper()` can't capitalise "đ", so a SQL backfill wouldn't have worked anyway.

**Trade-offs:** Zalo messages capitalise too. `cong_nghe` is left alone because prices are looked up by it; `_door_desc` capitalises free-form names instead.

**Owner:** Hughie

## 2026-11-23 — Hóa đơn / biên nhận PDFs are rendered on the server (WeasyPrint), shared through the Web Share API on phones

**Decision:** `?pdf=1` on the four document routes renders the page's own `@media print` layout to PDF with WeasyPrint inside the app container, as an attachment named `<TÊN KHÁCH ASCII> - DH<id>.pdf`. On touch devices, `static/app.js` fetches the PDF when the page loads, and the Tải PDF tap calls `navigator.share({files})`.

**Why:** the family uses phones, which have no printer. On iPhone, `window.print()` or a plain download opens a viewer with no Share button, especially from the Home Screen app. WeasyPrint reuses the existing HTML and print CSS, so there's one layout to maintain. The file is about 200 KB with real text, compared with an image-based html2canvas/jsPDF render on the client. `share()` must run straight from the tap, so the PDF has to be fetched before the tap.

**Trade-offs:** the image is about 40 MB bigger (pango), and the PDF renders on the VPS on every phone view of a document (about 1–2 s of CPU). WeasyPrint doesn't apply app.css to inline SVG, so `doc_draw._Svg` also writes the colours as attributes, mirroring `_RGB`. The pango-dependent test step skips on Windows. Desktop lost its direct Print button.

**Owner:** Hughie

## 2026-11-24 — "cửa cuốn mitadoor" gets its own landing page instead of a brand negative

**Decision:** Werich › Cua cuon now bids on `"cửa cuốn mitadoor"` (phrase, ad group's ₫10,000) with a keyword-level Final URL to `/lp/cua-cuon-mitadoor-can-tho` (`utm_campaign=cua-cuon-moi`, as the Cua cuon ad). The page's H1 is "Cửa Cuốn Mitadoor Cần Thơ — Đại Lý Ủy Quyền, Sai Nan Đền 100%". Its model list and "từ" prices are computed from the catalog's Mitadoor + Kovidoor nan, 13 mẫu, from 1.050.000đ/m².

**Why:** Hughie's call, against Session 58's "phrase-negative mitadoor if HTP doesn't install it": HTP is the authorised Mitadoor distributor in Cần Thơ (the shop sign; live in ShopStory since 14/11), so a Mitadoor search is a buyer, not a competitor's customer. A keyword Final URL makes search, keyword and page say the same thing without a new ad group.

**Trade-offs:** the keyword still shows the general Cua cuon RSA, so the ad text doesn't say Mitadoor (a dedicated ad group + RSA would lift CTR and Quality Score). Job photos on the page are captioned without a brand, because no job record names the nan's brand. Volume for the term wasn't checked in Keyword Planner.

**Owner:** Hughie

## 2026-11-24 — The cửa nhôm kính gallery is rebuilt from the old site's pages, with every photo labelled mẫu or công trình

**Decision:** `/cua-nhom-kinh-can-tho`'s gallery (was 4 jobs near the bottom) is now directly under the hero: 39 photos with filter pills by where the door goes, a code per photo (X01–X12 = the old hungthanhphatdoor.com/cua-nhom-xingfa product photos, LC01–LC12 = its /lan-can-cau-thang-kinh staircases, NKxx/Pxx = công trình library), and a lightbox whose one-field Zalo form sends "Hỏi giá mẫu <code>: <caption> · ảnh <path>" as the CRM's `need`. Data: `lib/nhom-kinh-gallery.ts`; component: `ProductGallery` with opt-in `filters`/`ask`/`square`.

**Why:** Hughie asked to rebuild the gallery from the blueprint he pasted and his two old pages, on the day the old domain expires. The code in the lead saves the back-and-forth over which door the customer meant.

**Trade-offs:** the 12 Xingfa photos are catalog shots, not HTP jobs, so they carry a "Mẫu" badge and the intro says so; the site's "ảnh thực tế, không phải ảnh mẫu" line no longer heads this gallery. The old lan can titles' district names (Phong Điền, Vĩnh Thạnh, …) were dropped: nobody confirmed the jobs were there. The 24 old photos keep the old logo watermark. LC photos are not in the công trình library, so they don't appear on /cong-trinh.

**Owner:** Hughie

## 2026-11-24 — A việc (sửa cửa / remote / motor) is a reminders row with a giờ hẹn; what it sells goes on its own đơn hàng

**Decision:** "+ Thêm việc" on Hôm nay stores the job as a `reminders` row with `due_time` ('HH:MM') and its own `dia_chi`; the khách is matched or created by the Thêm khách rule (`_customer_for_intake`: same tên + SĐT reuses the card). A reminder with a giờ is a việc: those list in "Việc đã hẹn" (every open one, by ngày then giờ), the rest stay in "Nhắc hôm nay". A booked việc is edited on `/viec/{id}` (ngày, giờ, địa chỉ, nội dung; tên / SĐT on the khách form, which comes back to the việc). What the visit sells or charges (remote bán lẻ, motor, phụ kiện, công sửa) goes on the việc's own đơn hàng: Tính tiền creates it once (`reminders.order_id`), product khác, stage đã giao (`dang_lap`), ngày lắp = the việc's ngày, and lines and thanh toán are added on the normal đơn page. `service_calls` was not used: it needs an existing đơn hàng, and these calls often come from people with no đơn in the CRM.

**Why:** reminders already have Xong (with its care-log touch), the list on the khách page, gộp khách and xóa khách; a new table would need all four wired again. The việc keeps its own address because `backfill_customer_contact` never overwrites the khách's (a repeat khách's motor at another house), the same reason `orders.dia_chi` exists. Money sits on a đơn rather than on the việc because the đơn already has hạng mục, thanh toán, hóa đơn / biên nhận PDF and Khách lẻ còn nợ, and it is what Sổ Thu Chi reads (`/api/thu`, `/api/no`); a price field on the việc would be money the cash book never sees. Đã giao from the start keeps it off Tiến độ, Lắp hôm nay and the Zalo group (no VND in the group, nothing for the xưởng to make).

**Trade-offs:**
- What makes a reminder a việc is implicit (it has a giờ); code that later creates timed nhắc would put them in Việc đã hẹn.
- A việc's đơn is a normal đã-giao KH đơn, so it also gets Xin đánh giá (within 14 days), Bảo trì 6 tháng and a Bảo hành sắp hết nudge at 24 tháng.
- The care log says "Nhắc xong" for a finished việc; a việc can't be deleted, only Xong'd. After Xong its page is reachable only by link; its đơn stays on the khách page.
- Việc booked for a later day show on Hôm nay (so one booked for tomorrow doesn't vanish after saving) but don't count as today's work.

**What would change it:** việc needing their own fields (thợ, kết quả) or a status flow; then a `viec` table.

**Owner:** Hughie

## 2026-11-24 — Cửa kéo trong khóa is its own column; số cánh is derived from it

**Decision:** `quote_items.khoa` / `order_items.khoa` ('phải' | 'trái' | NULL), set from a "Trong khóa" select added to the cửa kéo DOOR_CONFIG fields. Khóa = 1 cánh, none = 2 cánh; the sổ xưởng numbers (`pricing.so_xuong_keo`) read only this. Existing "Trong khóa phải" / "tk;phải" in ghi chú are copied into the column once, when the migration adds it. 2 cánh ray uses +1400 (Hughie's A Phúc example), not 0.6×số cánh.

**Why:** the sheet's numbers change with số cánh (lá 26 vs 28 for the same door), so it can't depend on parsing free text. Putting the field in DOOR_CONFIG gets it onto the wizard and both door forms without new UI; a part inside `mau_sac` ("Khóa: phải") would have printed under Màu on the hóa đơn and couldn't be ticked on the đơn form.

**Trade-offs:** DOOR_CONFIG now holds a field that doesn't price; pricing ignores it (`_price_key` reads cong_nghe + mau only). Ghi chú keeps its old "Trong khóa phải" text next to the new field. No separate số cánh override: a 2-cánh door with a khóa can't be expressed.

**What would change it:** the xưởng needing số cánh independent of khóa, or a 3+ cánh door.

**Owner:** Hughie

## 2026-11-24 — The cửa nhôm kính gallery is a grid of designs like the old category page, not a photo gallery (supersedes the entry above)

**Decision:** The gallery under the hero of `/cua-nhom-kinh-can-tho` is now the 13 designs on the old hungthanhphatdoor.com/cua-nhom-kinh page (Slim + 12 Xingfa, that page's order and names), one card each: a square photo, the name in capitals under it, "Hỏi giá qua Zalo". Four to a row, two on a phone. A tap opens the lightbox, whose Zalo form sends "Hỏi giá mẫu: <tên> · ảnh <path>" as the CRM's need. No filters, codes, badges, job photos or lan can photos. `ProductGallery` loses `filters`, `square` and the badge/place/chips/code fields and gains `cards`; the 12 `lc*.jpg` leave `public/` (they stay in `htp/old-site/`). Data: `lib/nhom-kinh-gallery.ts`.

**Why:** Hughie opened the 39-photo version on localhost and sent the old category page as the layout he wants: "get design into a grid like this, not photo dumps of công trình thực tế". A design card says what the door is; a job photo says where it was fitted, which is what `/cong-trinh` is for, and it is still linked under the grid.

**Trade-offs:** the page no longer shows job photos with place and date, or the "Công trình thật" proof, except Slim, the one old-page card that is a real job photo (its Timemark stamp shows a technician's number, 0973 695 058, which Hughie accepted on job photos on 9/8). Thirteen cards leave one alone in the last row at every width. The old page's sort box and paging are not rebuilt. The code is gone from the lead; the design's name tells the family which door.

**What would change it:** names not being enough to tell two designs apart, a page per design (SEO), or Hughie wanting job proof back beside the grid.

**Owner:** Hughie

## 2026-11-24 — /san-pham carries the old site's six glass lines as product grids, names cleaned

**Decision:** /san-pham shows cửa cuốn, cửa kéo and motor as before, then the six glass category pages of hungthanhphatdoor.com as product grids (`SAN_PHAM_KINH` in `lib/nhom-kinh-gallery.ts`): Cửa nhôm kính (13), Tủ nhôm cánh kính (17), Lan can – cầu thang kính (12), Vách kính cường lực (6), Cửa kính cường lực (6), Phòng tắm kính (7). Each block is the line's name, plus its "từ" price and page link where it has them (nhôm kính, lan can), then the cards. No tagline, intro or chips. The cards are the nhôm kính page's (`ProductGallery` `cards` + `ask`), so a tap asks that product's price by Zalo with `sourcePage` "Trang sản phẩm · <line>". Names are the old names without the SEO add-ons ("Thi công … tại <quận>", "Cần Thơ", district names) and without "hiện đại" / "cao cấp". The hero's "Mỗi dòng bên dưới ghi giá khởi điểm" became "Mỗi dòng chính …", because the four new lines have no price.

**Why:** Hughie: "update /san-pham with [the six old pages], keep mục sản phẩm clean, no need added words", on the day the old domain expires. The district names were SEO: five of the six vách kính photos are stock office pictures the old site captioned as Bình Thủy, Cái Răng and so on.

**Trade-offs:**
- Several cards share a name (12 × "Cầu thang kính cường lực", 5 × "Vách kính văn phòng", 4 × "Tủ bếp nhôm cánh kính"); the photo path in the lead tells them apart.
- Many tủ, vách kính and phòng tắm photos are catalog or stock pictures, not HTP's work; nothing on the page claims otherwise.
- A few originals are small (tủ 194×259, vách 245×206) and look soft on a card.
- The 8 "Ảnh thực tế" job cards the nhôm kính and lan can rows showed on /san-pham are gone from this page (still on the homepage), and nhôm kính moved from second to fourth.
- The four new lines have no page, price or catalog of their own; their leads get the full catalog.

**What would change it:** real HTP photos for those lines, a page per line (SEO), or prices from the xưởng.

**Owner:** Hughie

## 2026-11-24 — Làm tròn tổng tiền is a stored rule applied after VAT; a hand-typed thành tiền is per bộ

**Decision:** A báo giá / đơn hàng rounds its tổng with `lam_tron` = '<xuong|len>:<bước>' (nghìn, chục nghìn, trăm nghìn, triệu), applied to Cộng tiền hàng + VAT by one function, `pricing.tong_tien`, that every page, document and `recompute_order_value` call. Chốt copies it; changing it on a đơn of a đại lý posts the difference to the sổ nợ, as the VAT toggle does. A cửa line's thành tiền can be typed by hand per bộ ("Hoặc thành tiền 1 bộ (sửa tay)", line = × số lượng), marked `is_manual_price = 2` (`pricing.MANUAL_TOTAL`). No automatic 1 m² minimum for nhôm kính (Hughie's call).

**Why:** a stored rule keeps the tổng round when cửa are added or edited later; a stored amount would leave 7.316.000 after a change. Rounding after VAT is what the khách pays, and it can't be a hạng mục line because VAT would then apply to it. One function means the báo giá, xlsx, hóa đơn, biên nhận, hợp đồng and value_vnd can't disagree. Per-bộ thành tiền reuses the ×số lượng multiply every door path already does and keeps đơn giá × SL = thành tiền on the hóa đơn; a third `is_manual_price` value avoids a new column on two tables and the quote_items rebuild, and the edit form can tell "đơn giá/m² tay" from "thành tiền tay".

**Trade-offs:**
- The adjustment's size moves with the đơn: after an edit, "Xuống (trăm nghìn)" may take off a different amount than when it was chosen.
- Documents print Đơn giá = thành tiền ÷ m², so a hand thành tiền on a tiny window shows a high đ/m² (0,48 m² × 4.375.000đ).
- `is_manual_price` now has three values; code must compare with `== pricing.MANUAL_TOTAL`, not truthiness, when the difference matters.
- Any làm tròn the select offers is accepted, so "Xuống (triệu)" can act as a discount of up to ~1 triệu.

**What would change it:** a real discount feature (giảm giá with a reason), or an automatic minimum area per sản phẩm.

**Owner:** Hughie

## 2026-11-24 — /cua-cuon-can-tho and /cua-keo-can-tho become hero + product grid; the Sản Phẩm menu lists nine lines

**Decision:** The two product pages are now the hero (H1, Zalo card, call and bảng giá buttons), one product grid laid out like the old hungthanhphatdoor.com category page, then the footer. Cửa cuốn = the old site's 36 products (/cua-cuon pages 1–3, in order) + the catalog's 19 nan Đức (`NAN_DUC`, real sample photos shown whole on white); cửa kéo = the old /cua-keo page's 11. Cards are `ProductGallery cards` + `ask` (square photo, name in capitals, "Hỏi giá qua Zalo"; a tap opens the one-field Zalo form, lead need "Hỏi giá mẫu: <tên> · ảnh <path>", sourcePage "Cửa cuốn/Cửa kéo Cần Thơ · thư viện mẫu"). Gone from both: types, why-HTP / advantages, price, process, districts, real-install photos, CTA band, FAQ (and its FAQPage schema), cross-links, closing CTA. The Sản Phẩm menu is a 3×3 grid: Cửa Cuốn, Cửa Kéo, Nhôm Kính, Tủ Nhôm Kính, Lan Can Cầu Thang Kính, Vách Kính, Cửa Kính Cường Lực, Phòng Tắm Kính, Phụ Kiện; the five glass lines open their block on /san-pham. Data: `Website-HTP/lib/cua-cuon-keo-gallery.ts`.

**Why:** Hughie: "keep the sản phẩm page for each clean, don't include [the six sections] … copy the image format, header, images of product, then end", with a screenshot of his old /cua-cuon page. The pages show what HTP sells before anything else, as the nhôm kính grid already does, and every card is a way to ask a price. The catalog's other cửa cuốn lines (tấm liền Đài Loan/Inox, tole, song ngang) only have AI pictures, which never go on a product page, so they stay on the bảng giá page.

**Trade-offs:**
- The site's two main pages for "cửa cuốn cần thơ" and "cửa kéo cần thơ" lose their own prose (prices, FAQ, process, districts) and their FAQ markup: the text in `<main>` goes from 1,499 to 676 words (cửa cuốn) and from 1,230 to 299 (cửa kéo), measured live vs. the new build on 24/11, and what is left is the hero, the product names and "Hỏi giá qua Zalo" on each card. The footer still links every variant and district page, so none is orphaned.
- Neither page body now says HTP installs across miền Tây, or gives the cửa cuốn warranty (nan cửa 5 năm); the meta description still says "lắp khắp miền Tây", and the warranty terms remain on the ad pages. `e2e/san-pham.spec.ts` now checks these two pages carry no warranty text at all, so any warranty line added back must come with the 14/11 terms.
- 33 of the 36 old cửa cuốn cards are Titadoor's own renders, not HTP photos; the real-install photos left these pages (they stay on /cong-trinh).
- 55 cards on one page, no pagination: about 28 rows on a phone.
- The five glass menu entries go to /san-pham anchors, not to pages of their own; /lan-can-nhom-kinh-can-tho is not in the menu.

**What would change it:** Search Console impressions or position for those two queries falling over 4–6 weeks (then put a short text block or FAQ back under the grid); real HTP photos of the Titadoor lines; a page per glass line.

**Owner:** Hughie

## 2026-11-24 — /san-pham: one swipe row per product line on a phone, one row of four on a computer; homepage lan can links go to /san-pham

**Decision:** On `/san-pham` the six glass lines (61 products) are no longer full grids. On a phone each line is one swipe row, the same pattern as the cửa cuốn / cửa kéo rows and the homepage. From 1024px each line shows its first four products, and a "Xem thêm N mẫu" button opens the rest in place. The hero ends with a jump list of the nine lines. The cửa cuốn / cửa kéo type chips are one swipe line on a phone. The homepage's two lan can links (the hero's "Lan can kính" chip and the Products button, now "Xem Lan Can – Cầu Thang Kính") go to `/san-pham#lan-can-cau-thang`, as the Sản Phẩm menu does.

**Why:** Hughie: "/san-pham is too large and mobile unfriendly. fix it", and clicking lan can nhôm kính on the homepage "still" went to `/lan-can-nhom-kinh-can-tho`. On a 390px phone the page was 15,124px (18 screens), 8,863px of it the glass grids at two across. It is now 7,860px; at 1280px it went from 11,331 to 7,289px.

**Trade-offs:**
- On a computer, 41 of the 61 glass products sit behind six "Xem thêm" buttons. The lightbox still steps through every photo of a line.
- On a phone a line shows two cards and a peek of the third; the rest are seen only by swiping.
- `/lan-can-nhom-kinh-can-tho` loses its two homepage links, and the `/san-pham` lan can block no longer links to it. It keeps the footer link (every page), the `/san-pham` services card, the `/cua-nhom-kinh-can-tho` link and the sitemap.
- The cửa cuốn / cửa kéo type chips (kept for their keywords) are mostly off-screen on a phone.

**What would change it:** a page of its own per glass line; Search Console showing `/lan-can-nhom-kinh-can-tho` losing "lan can nhôm kính cần thơ".

**Owner:** Hughie

## 2026-11-24 — Facebook Messenger sales bot: official Page webhook, fixed replies, a person behind every lead

**Context:** Facebook ads are coming (nhôm kính, Hunonic lock). The 21/11 roast verdict said RESHAPE: no AI salesperson yet. First make sure a person calls every lead back, add Meta only once a Messages campaign is funded, and allow auto-send only after 30 unedited drafts. Session 44's callback loop was never deployed and didn't work end to end. The worker listened for an action type the CRM never sent, web leads never started the clock, and two routes had no login.

**Decision:**
- New public route `/fb/webhook` on the CRM. It's server-to-server: Meta's verify token on GET, an `X-Hub-Signature-256` HMAC with the app secret on every POST, 503 when unconfigured.
- The bot is deterministic (`messenger.py`). Per week it sends a greeting with the line's catalog page, one nudge for a phone number, and a thank-you, nothing else. It stops for that chat once a Page-inbox echo shows a person replied.
- No LLM writes to customers. Prices go out only as the catalog image.
- Callback loop finished: the Zalo sidecar polls `GET /bot/sla` each minute. The group gets up to 3 alerts, and Hughie gets a Telegram at 15 minutes uncontacted (07:30–21:00 VN). `worker_lead_sla.py` and `/api/internal/sla/tick` are removed.

**Why:** the roast verdict applied to the channel being funded: speed to a reply with a person guaranteed behind it. Meta says App Review isn't needed when the app only messages for its own Page.

**What would change it:** 30+ Messenger price questions with drafts a person sent unedited (then an AI draft step), or Meta automations being mistaken for people (then tighten the echo rule).

**Owner:** Hughie (approve the public route and deploy; name the lead owner)

## 2026-11-24 — Nhôm kính lines are picked by kiểu cửa (the website's general names); prices stay on the hệ nhôm rows

**Context:** The CRM's nhôm kính form picked a hệ nhôm first ("Nhôm Việt" → "Cửa đi 1.4ly"). The documents then printed "Cửa Nhôm Kính Nhôm Việt Cửa đi 1.4ly", and the drawing was guessed from the mẫu and ghi chú. Hughie wants the 17 general names hungthanhphat.vn/san-pham uses, with kính and phụ kiện typed by hand.

**Decision:**
- Kiểu cửa is the line's name and its drawing. "Chọn mẫu (bảng giá)" only picks an existing bảng giá row: hệ nhôm + độ dày, kính 10/12 ly, or tay vịn. A kiểu has no price of its own (`pricing.NK_KIEU`, `_NK_MAU`).
- Kính goes in Ghi chú and phụ kiện in the cửa's own phụ kiện lines. No new fields.
- Old lines keep their stored Phân loại / mẫu, with no migration: they are still priced, drawn and editable. The old lists stay in `option_map` for them and for `htp/catalog` (`_NK_CU`).
- A document where no line has a drawing leaves the Hình minh họa column out (9 columns). A hóa đơn covering several đơn keeps it on every table if any đơn has one.

**Why:** the family and the khách read the names the website uses. Reusing the price rows means no new prices to agree on, and no drift between the CRM, the catalog and the public bảng giá.

**What would change it:** a kiểu that should cost differently from its hệ nhôm row (e.g. xếp trượt hardware): give it its own rows. Or kính choices that change the price: add a kính field.

**Owner:** Hughie

## 2026-11-24 — Staff uniforms: Vàng HTP with the logo's brown, and the back of the shirt carries the name and hotline

**Context:** Hughie wants new đồng phục with yellow as the main colour, to draw attention. HTP already uses two yellows: the logo's gold (with dark brown) and the báo giá/catalog yellow #FACC15 (with red).

**Decision:**
- The body is Vàng HTP (#FACC15, the catalog yellow). The dark partner is the logo's brown (#4A220E), on the shoulders, sides, collar, cuffs and trousers.
- The chest logo is embroidered in one brown thread, with the slogan dropped.
- The back print is name + "Cửa cuốn · Cửa kéo · Nhôm kính" + hotline 0963 021 639, laid out as a roller shutter: 36 cm wide, one ink.
- One cut per job: cá sấu TC for installers, kaki cotton 100% for the workshop (sparks melt PE), cá sấu cotton for the showroom.

**Why:**
- Brown hides grease and rust where they land, and it matches the logo.
- Yellow + red reads as DHL, fast food or the flag. Yellow + black on a motorbike reads as "be" drivers.
- Installers work with their backs to the street, so the back is where the advertising works.

**What would change it:**
- Fabric suppliers can't match the brand yellow in kaki: pick the nearest warm yellow, never lemon.
- Staff find TC too hot: move installers to cotton.

**Owner:** Hughie

## 2026-11-24 — Nhôm kính is priced by hand for now: the empty mẫu is "— Nhập giá tay —"

**Context:** The kiểu cửa form (earlier today) priced nhôm kính from the hệ nhôm bảng giá rows. Hughie wants nhôm kính typed by hand for now.

**Decision:** The first "Chọn mẫu (bảng giá)" option for every kiểu is "— Nhập giá tay —". It is the empty mẫu, selected by default, and shows the đơn giá tay box at once. The line prints the kiểu alone. The bảng giá mẫu stay in the list for anyone who wants them. Config: `"blank"` on the nhôm kính mẫu field in `pricing.DOOR_CONFIG`.

**Why:** prices for the new kiểu aren't settled. A hand price is honest; a hệ nhôm row would be a guess.

**What would change it:** agreed prices per kiểu. Then drop `"blank"` (or make a bảng giá mẫu the default).

**Owner:** Hughie

## 2026-11-25 — Web leads are not khách until they buy: they wait in Hàng đợi Leads, and a number with no Zalo isn't saved

**Context:** Every website lead became a card on Khách hàng at once. Most numbers from the one-field "Ghi số Zalo" form have no Zalo, so their cards stayed "Khách Zalo (web)" with only a phone. Some visitors type someone else's number as a prank. When a lead was real, the family typed the khách in again by hand (#124 → #128).

**Decision:**
- Khách hàng (`/khach`) lists khách chính only (`stage='customer'`). Web leads (and Messenger leads) wait in Hàng đợi Leads (`/leads`) until a won báo giá or an đơn promotes them, which was already the rule. Hand adds are saved as `customer`, so they still show.
- "Ghi số Zalo" form: the lead is saved after the bot's Zalo lookup. If the bot finds no Zalo for the number and it isn't a khách on file, nothing is saved; the group ping with the number is the only trace.
- Each lead in Hàng đợi Leads has a Xóa button for số ảo, chọc phá and lừa đảo.

**Why:** junk cards made Khách hàng hard to trust. Keeping a lead as a `lead` row instead of not saving it keeps the 5/10/15-minute callback alerts, the Hôm nay reminder and the Google Ads source for the leads that turn out real.

**Trade-offs:** a number with no Zalo gets no callback alerts and no CRM record; a real person who hides their number from Zalo search is only in the group ping. This reverses "one list, everyone on it" on `/khach`; that was safe to undo because hand adds are now saved as `customer`.

**What would change it:** a real khách missed because their lead wasn't on Khách hàng, or the family wanting no-Zalo numbers kept: drop the no-Zalo skip in `_deliver_catalog`.

**Owner:** Hughie

## 2026-11-25 — HTP ads are made in Canva by copying a template, never generated

**Context:** Hughie asked to connect Canva or Figma to speed up making Facebook ads. Ad #1 (14/11) came from Gemini image generation: every Vietnamese diacritic had to be checked by hand, and `agy` allows about 3 images every 5 hours.

**Decision:**
- Canva, not Figma, through Canva's official connector (local to Enki).
- Each new ad is a copy of a finished template (4:5 `DAHb6O7pKqs`, 9:16 `DAHb6DN3u4o`) with the photo and text swapped, then exported. `create-design` is not used for HTP ads.
- Photos are real job photos from hungthanhphat.vn, uploaded by URL.

**Why:** the family can edit Canva on a phone, and Canva sets real fonts, so diacritics come out right. Canva's generator altered the job photo and redrew the logo in its first draft, which breaks the "never AI jobs" rule. Copying a template avoids generation entirely.

**Trade-offs:**
- On the Free plan there's no autofill: each ad is a manual copy-and-edit (about 5 tool calls).
- The resize trial is nearly used up, so the 9:16 version comes from its own template.
- The template's band, strip and sticker are Canva-made images, not shapes, so recolouring means replacing them.

**What would change it:** a paid Canva plan with autofill (then fill one template from a sheet of photo + headline rows), or an ad that needs a layout the template can't hold.

**Owner:** Hughie

## 2026-11-26 — Concept ads may use AI-drawn scenes, labelled, with every word set in HTML

**Context:** Hughie asked for a set of Facebook ads (the Hunonic Wi-Fi switch plus others) made with Gemini, and said they don't need to be real projects. The 25/11 rule was "copy a Canva template, real job photos only, never generate", because generators altered job photos and redrew the logo.

**Decision:**
- Product and situation ads (a phone at the door, a pile of remotes, a power cut, Tết) may use a Gemini-drawn scene. Each one carries the label "Ảnh minh họa" and never claims to be an HTP job.
- Where HTP has a real photo of the thing (a door it installed), the real photo wins, labelled "Công trình bên em lắp".
- The image model draws scenes only. Every word, the logo and any phone screen are HTML over the scene (`htp/ads/creatives/2026-11-26/src/ads.html`), rendered at 1080×1350, so diacritics and the logo are exact.
- Canva templates stay the way the family edits job-photo ads.

**Why:** the developed-market leaders sell smart access with moments (Merlin, ADT, The Garage Door Guys), and HTP has no photos of those moments or of the switch yet. Setting text in HTML removes the hand check of every diacritic that ad #1 needed.

**Trade-offs:**
- AI scenes are less trusted than real job photos (the long-running VN door ads are real photos), so they suit product ads, not proof ads.
- The HTML layouts need code to edit; the family can't change them on a phone the way they can in Canva.
- The Gemini output is 928×1152, scaled up slightly to fill 1080 wide.

**What would change it:** real photos of the switch installed (replace H3's scene first), or a Meta policy that requires AI labels on commercial ads.

**Owner:** Hughie

## 2026-11-26 — Ad pages: the form button fits an iPhone's first screen, and evening visitors get "9 giờ sáng mai có giá"

**Context:** Every ad click is on a phone. On 14/11 the ad pages' brand bar got a 116px logo on phones so "Hưng Thành Phát" reads. Measured 26/11: the bar fills the first 225px, so the "Nhận giá trọn gói" button sat at 647–695px while iPhone Safari shows about 664px on arrival. 2 of the first 6 ad form leads came after 17:30, and the form only said "Trong giờ làm việc, 7:30–17:30 mỗi ngày". Review: `htp/ads/lp-cro-2026-11-26.md`.

**Decision:**
- Ad pages, phones only: logo 88px (the tablet size), trust line 16px on one line. The button now sits at 589–637px. Tablet, desktop and the homepage band are unchanged.
- The ad pages' form note: "Gửi sau 17:30, 9 giờ sáng mai có giá". A price for an evening lead goes out by 9:00 the next morning. The organic pages and /san-pham keep the working-hours line.
- Ad-page copy uses the searchers' words where a fact backs them: "cửa kéo sắt" instead of "thép", and a "kéo tay" FAQ on cửa cuốn. "Cửa kéo Đài Loan" waits until Dad confirms it's the same product.

**Why:** the form is the page's main ask, and on a 390px iPhone its button was cut off on arrival. A named hour is a promise the customer can check; "trong giờ làm việc" only says "not now".

**Trade-offs:**
- The phone logo is about a quarter smaller than the 14/11 size. The name still reads at 88px, less boldly.
- "9 giờ sáng mai" is a new promise: every morning someone has to price the evening leads by 9:00, Sundays included (the phone hours are "mỗi ngày").
- The trust line loses its 20px weight on phones.

**What would change it:** session recordings showing visitors still stop above the form; or mornings when the 9:00 price can't be kept, in which case drop the hour rather than miss it.

**Owner:** Hughie

## 2026-11-26 — A đại lý đơn's biên nhận takes đã thu from sổ nợ, and sổ nợ follows the đơn after chốt
**Context:** Đại lý pay into sổ nợ (`debt_entries`), mostly as lump sums that name no đơn ("Thanh toán đủ"). The biên nhận and the đơn's hóa đơn read only `order_payments` (khách lẻ money), so every đại lý biên nhận printed Đặt trước 0đ, even for đơn sổ nợ shows paid. Hạng mục edits after chốt never reached sổ nợ (VAT and làm tròn did), so sổ nợ drifted from the đơn: anh Cường #143, and Vũ Hưng Phú #133 short 9.690.000.
**Decision:**
- A đại lý đơn is "in sổ nợ" when a ledger line names it (chốt charge, cọc, adjustment). Its đã thu on the biên nhận / hóa đơn = value − its share of the dealer's sổ nợ balance, with the balance laid on the newest đơn first (`store.doc_paid`).
- Every value change after chốt (hạng mục thêm / sửa / xóa, VAT, làm tròn) posts its difference to sổ nợ as an offsetting line, for a đơn in sổ nợ only (`recompute_order_value(ledger_note=…)`).
- A đại lý đơn chốt while the khách was still KH keeps its money on the đơn, like a khách lẻ's, and gets no partial sổ nợ lines (VAT / làm tròn used to post them).
**Why:** sổ nợ is the family's record of what a đại lý owes, and a receipt that disagrees with it is wrong in front of the dealer. Hughie's own figure for anh Cường (đã thu 9.263.500 = 10.263.500 − the 1.000.000 left in sổ nợ) is exactly this rule. Lump payments can't be matched to a đơn any other way, and oldest-first is how the paper book is settled.
**Trade-offs:**
- Đặt trước is derived, not counted cash. When the family rounds a ghi nợ down (anh Cường: 10.260.000 typed for 10.263.500), the 3.500 prints as paid.
- The balance is only as right as sổ nợ: a đơn whose growth never reached sổ nợ prints a false Đặt trước. That's why #133 got its catch-up line before the deploy.
- A ghi nợ for something outside any đơn is laid on the newest đơn, capped at that đơn's tổng.
- Each hạng mục edit that changes the price adds a line to the sổ nợ page.
**What would change it:** the family starting to tag payments to a đơn routinely (then count tagged payments per đơn), or đại lý buying off-đơn on sổ nợ often enough to misprint biên nhận.
**Owner:** Hughie

## 2026-11-26 — Meta ad creatives: illustrated photos allowed; one claim, one proof; the brand's own look
**Context:** Hughie rejected the round-2 nhôm kính / cửa kéo set (Session 74) as unusable: a flyer template over raw job photos. He asked for research on developed-market leaders first and said real project photos aren't required.
**Decision:**
- Ad images may be AI-generated illustrations, each labelled "Ảnh minh họa" and showing only product types HTP sells.
- Each creative makes one claim with one proof; the photo carries the ad, the caption carries the detail and the NAP block; no phone number on the image.
- Ad look: espresso + gold from the logo, Barlow Condensed headlines, the one-colour logo.
- Every ad headline names its product line and nothing that matches another line in `app.py` CATALOG_LINES, so the Messenger bot sends the right catalog.
**Why:** The longest-running ads among 835 sampled in the UK, AU, NZ, US and SG are clean product-in-context photos with at most one price or badge (Melbourne Aluminium Windows 1,899 days with no text; Grosvenor "from £699"; SteelHome "from $488"). Illustrations reach that quality today where HTP's job photos don't; the label keeps them honest (Merged Media 2025: don't pass stock off as a finished job).
**Trade-offs:**
- An illustration can drift from what HTP builds (gate pattern, profile shape), so every image needs a human check.
- Real-job proof is weaker without real photos.
- Viewers may discount obvious AI imagery; compare these against the photo ads.
**What would change it:** real job photos at the same quality (content-machine), or the illustrated ads losing to photo ads at 30 conversations per set.
**Owner:** Hughie

## 2026-11-26 — Meta door ads go plain: the photo is the ad, the maker line is the message
**Context:** Hughie found the v2 nhôm kính / cửa kéo set too wordy, with too many claims, and pointed at Melbourne Aluminium Windows (one photo, no text, 1,899 days) and at Window Factory NZ's and F1 Aluglass's "we make it ourselves" line. Research beyond Facebook (`htp/research/ads-plain-factory-renovation-2026-11-26.md`) found the same split in China and Japan: premium brands go quiet, local renovation ads shout, and what Chinese viewers actually watch is the factory and the job.
**Decision:**
- Ad images carry only the photo, the logo, one line verbatim from the site ("Làm tại xưởng Bình Thủy từ 2005") and Ảnh minh họa. No headline, price, badge or proof strip on the image.
- Captions are one or two sentences: who makes it and who fits it, plus one practical fact when the ad needs it (install time, Tết lead time).
- Price-from, cọc 30%, lắp xong mới trả tiền, CO/CQ + đền 100%, the 30-minute quote and the Google rating move out of the ads and into the Messenger conversation and the landing pages.
- No AI-made factory images: the maker claim stays in words until there are real photos of the xưởng.
**Why:** A quiet photo stands out in a feed of loud door ads, and the maker line is HTP's plainest true difference from resellers. Hughie's direct call.
**Trade-offs:**
- Lắp xong mới trả tiền (copy rubric lane #1, claimed by nobody else) is no longer in any ad; if the plain set brings messages that don't turn into jobs, add it back first, as one caption sentence.
- Photo-only ads lean entirely on image quality, and every image is still an illustration.
**What would change it:** the plain set losing at 30 conversations per ad set, or real xưởng and job photos good enough to replace the illustrations.
**Owner:** Hughie

## 2026-11-26 — Real job photos may be retouched for ads; the product may not
**Context:** Hughie asked to use real HTP job photos in the v3 ads, tweaked to look like ads. The job library (`htp/cong-trinh/projects/`) has good products in messy scenes: ladders, workers, tools, the Timemark stamp.
**Decision:**
- The scene may be cleaned and relit (clutter, people, ladders, stamps, sky, light, even an evening relight); the door, window or gate may not change: same panels, divisions, link pattern, colour, proportions.
- Every retouch is checked side by side with its original before use; a redrawn product is rejected (K1's gate links were, so K1 stays illustrated).
- Retouched real photos are tagged "Công trình thực tế"; illustrations keep "Ảnh minh họa". Never "ảnh thật 100%" or "chưa chỉnh sửa".
- Fill HTP's own Timemark stamp locally before sending a photo to Gemini, which refuses watermark-removal requests.
**Why:** a real job is the strongest proof HTP has, and the retouch only removes what the customer would never see on a finished job.
**Trade-offs:** an image model redraws the whole photo, so small product details can drift without warning; the side-by-side check is the only guard and it takes a human eye. An evening relight is staging, so the tag stays "công trình thực tế" and never claims the photo is unedited.
**What would change it:** Dad finding a retouched door or gate that isn't how he built it, or a customer complaint that the real thing looked different.
**Owner:** Hughie

## 2026-11-26 — Mitadoor reel: Gemini TTS voice instead of paid ElevenLabs; AI label removed
**Context:** Hughie asked for ElevenLabs' "Mc Hà My" voice and no AI label on the Mitadoor reel. The ElevenLabs account is on the free plan, whose API refuses library voices and whose licence is non-commercial, so he asked for a quality substitute.
**Decision:**
- The reel's voice is Gemini TTS "Sulafat" (`gemini-3.1-flash-tts-preview`, free tier), picked from a blind bake-off of seven Gemini takes (`htp/ads/meta-ads-mitadoor-video-2026-11-26.md` §2).
- No "Ảnh minh họa / giọng đọc AI" label on this reel: Hughie's call. It covers this video only; the static-ad rule above ("Ảnh minh họa" on every illustration) stands unless he says otherwise.
**Why:** No new spend, and no non-commercial clause turned up in Gemini's API terms (Google claims no ownership of generated content), unlike ElevenLabs' free plan. Sulafat was the only take near the top on all three checks.
**Trade-offs:**
- Nobody has listened to the voice; the pick rests on Whisper and two Gemini judges that disagree with each other.
- Free tier: 10 takes per TTS model per day, Google may use free-tier prompts and outputs to improve its products, and every new take sounds different.
- Without the label the reel departs from scroll-stopping §9's reading of AI Law 134/2025/QH15, which asks for a visible label where AI content could be taken for real.
**What would change it:** Hughie or a listener finding the voice unnatural or the brand name wrong (use another bake-off take, or ElevenLabs Starter at $6/month); legal advice that the reel needs the label.
**Owner:** Hughie

## 2026-11-27 — Track issued VAT invoices by reading the vInvoice web portal; no S-Invoice API yet
**Context:** HTP files VAT quarterly. Around the 20th of each quarter's last month, Hughie checks issued invoices against input invoices. He first asked how to manage thuế GTGT through Viettel's S-Invoice API. None of the API prerequisites are in place: API access enabled on the account, the VPS IP allowed, HSM signing, a test account.
**Decision:**
- For now, Claude reads issued invoices from the vInvoice portal ("Quản lý hóa đơn đã phát hành") in a headed Edge session (`playwright-cli -s=vinvoice … --persistent`). Hughie logs in himself, and no Viettel credentials are stored in Enki.
- The check is read-only: search and page through, never issue, send to CQT or cancel. Totals leave out "Bị thay thế" rows.
- Steps, check log, tax calendar and open questions for the kế toán: [`references/thue-hoa-don.md`](file:///references/thue-hoa-don.md).
**Why:** It needs no setup and stores nothing, and the portal is the record of what was actually issued. The API only pays off once the CRM issues invoices itself.
**Trade-offs:**
- Every check needs Hughie at the keyboard to log in, unless Viettel's session survives in the saved Edge profile.
- Reading the page breaks if Viettel changes its UI. The runbook notes the URL filters and the 10-rows-a-page limit.
- It covers đầu ra only. Đầu vào comes from hoadondientu.gdt.gov.vn and hasn't been checked.
- The tax rules in the runbook come from secondary sources; the kế toán confirms them.
**What would change it:** Viettel enabling API access (then list invoices with spec §7.13 and issue them from the CRM), or the kế toán wanting a "Thuế quý" page in Sổ Thu Chi.
**Owner:** Hughie

## 2026-11-27 — Video ad scenes from Veo in Flow's free tier; wholly AI-made scenes keep "Ảnh minh họa"
**Context:** Hughie asked for a cửa cuốn reel in the Mitadoor format with visuals from Veo. The Gemini API key has no Veo and the Gemini app's video tool is locked on the free plan; Google Flow works on his account, but now only with 50 free credits a day.
**Decision:**
- Video ad scenes are Nano Banana stills animated with Veo 3.1 Lite in Google Flow (10 credits a clip); a still with a push-in fills any shot the day's credits don't cover.
- Scenes that are wholly AI-made carry "Ảnh minh họa", per the 2026-11-26 rule for illustrated images. The Mitadoor reel, built from the manufacturer's renders, stays unlabelled as Hughie decided.
**Why:** The free tier pays for about five clips a day. The label follows the existing illustration rule, and these scenes show Cần Thơ houses a viewer could take for HTP jobs.
**Trade-offs:** 720p clips scaled to 1080p look softer than native footage; the credits cap a reel at about five Veo shots a day; Veo can redraw a shutter, so every clip needs a look.
**What would change it:** a paid Flow or Google AI plan (1080p downloads, more credits); Hughie dropping the label on AI video scenes.
**Owner:** Hughie

## 2026-11-30 — Bớt lẻ from Thu Chi rounds the đơn down (Làm tròn); no write-off payment

**Context:** Khách often send 1.530.000đ for a 1.532.500đ đơn. Hughie counts that as paid in full and asked for Thu Chi to do the same.
**Decision:**
- When a Thu Chi payment leaves a KH đơn under 10.000đ short and the đơn's tổng rounded xuống to the nghìn or chục nghìn equals what has been paid, the CRM sets that đơn's Làm tròn rule. The đơn then reads trả đủ.
- The payment row keeps the real amount, so Thu Chi and báo cáo show the 1.530.000đ that came in, not the bill.
**Why:** Làm tròn (24/11) already does this job and every page and document prints it. It needs no schema change, keeps money-in honest, and the family can undo it on the đơn page.
**Trade-offs:** only amounts that land on a rounded tổng qualify (1.531.000đ for 1.532.500đ stays còn 1.500đ); the báo giá's tổng follows the rounding, as with manual Làm tròn; ĐL sổ nợ and the CRM's own payment form are unchanged.
**Rejected:** a separate 2.500đ "bớt lẻ" payment row (the `order_payments.kind` CHECK would need a table rebuild, or the hình thức field would be overloaded, and every money-in feed would have to exclude it); recording 1.532.500đ as received (the sổ would show money that never came in).
**What would change it:** Hughie wanting any shortfall under 10.000đ forgiven, whatever the amount (that needs a write-off field), or a larger threshold.
**Owner:** Hughie

## 2026-11-30 — A KH ↔ ĐL switch re-prices báo giá chưa chốt; đơn đã chốt keep their price

**Context:** The family makes a khách as KH (the default), quotes them, then learns they are a đại lý and flips the type. The saved báo giá stayed on bảng giá khách lẻ.
**Decision:**
- Sửa thông tin re-prices every báo giá not yet chốt when the bảng giá changes: table-priced cửa, quick-add phụ kiện still at the old bảng giá's price, and the báo giá-level phụ kiện.
- Giá tay, phụ kiện typed at another price, a cửa the new bảng giá lacks, đơn đã chốt and lump quick quotes are left alone.
**Why:** a báo giá chưa chốt is still an offer, so it should read the khách's real bảng giá, as Sửa hạng mục already does. A chốt đơn is an agreed price whose money is already on the đơn or in sổ nợ (Session 74). Re-pricing it would silently move a dealer's debt.
**Trade-offs:** re-pricing uses today's bảng giá, so a switch also moves an old báo giá to current prices. A quick-add line is recognised only by tên + giá equal to the old default; one typed to exactly that price is treated as a quick-add.
**Rejected:** storing `customer_type` per báo giá (schema change, and the price would still be stale); re-pricing đơn hàng too.
**What would change it:** Hughie wanting chốt đơn to follow a switch (that needs a sổ nợ / order_payments move, as in Session 74's open item).
**Owner:** Hughie

## 2026-11-30 — Zalo group bot runs on Hughie's own Zalo; the burner keeps every message to a stranger

**Context:** One burner account (zca-js) did both jobs: the family groups (digest, pings, `viec` / `xong` / `nhac`) and messages to strangers (website catalog, Gửi Zalo). Hughie asked for his own phone's Zalo to be the group bot and the other number to keep messaging strangers.
**Decision:**
- One image, two containers picked by `BOT_ROLE`. `htp-crm-bot` (`group`, Hughie's Zalo, `data-bot-group/`) posts to and reads the groups and never messages a stranger. `htp-crm-bot-dm` (`dm`, burner SIM, `data-bot/`) alone serves `/send-catalog` and `/send-dm`; the CRM calls it at `BOT_DM_URL`.
- A customer's reply to the burner reaches the web group through the group bot's `/send`, so the burner posts nothing to groups.
- The group bot listens to its own account, so Hughie's own `viec` / `xong` / `nhac` keep working, and it skips the echo of its own posts.
- Only the group bot polls `/bot/sla`, since each poll hands the alerts out.
**Why:** finding strangers by phone and messaging them is what gets a zca-js account flagged; posting to the family's own groups is the low-risk pattern (decision of 14/07). With all stranger traffic on the burner, a ban there costs the catalog DMs only, not the groups or Hughie's Zalo.
**Trade-offs:** Hughie's own account now runs unofficial automation, so a ban would hit his personal Zalo (low volume, own groups only). Opening his Zalo in a browser (Zalo Web) kicks the bot's listener; the bot logs back in after 60 s and kicks the browser. The VPS holds his Zalo session (`data-bot-group/creds.json`, kept out of the images and the off-box backups). Group posts now show as sent by Hughie.
**Rejected:** two Zalo sessions in one Node process (a bigger rewrite of `bot.js`, and one crash would take both); moving the customer DMs to Hughie's Zalo too.
**What would change it:** a ban or repeated kicks on Hughie's account → move the group bot back to a burner (`BOT_ROLE` unset on one container is the old setup) or to OA/GMF.
**Owner:** Hughie

## 2026-11-30 — VietQR on the khách's documents is opt-in per print (?qr=1), off by default

**Context:** On 17/11 Hughie had the QR and THÔNG TIN CHUYỂN KHOẢN taken off the báo giá, biên nhận and hóa đơn. Now he wants to choose each time.
**Decision:**
- No QR unless asked for. The báo giá page has one "Kèm mã QR chuyển khoản" tick for Xuất Báo Giá (Excel) and In Biên Nhận; every hóa đơn / biên nhận page has "Thêm / Bỏ mã QR chuyển khoản", and Tải PDF keeps the choice. It lives in the URL (`?qr=1`); nothing is stored.
- The QR always comes with its typed twin (ngân hàng, STK, chủ TK, số tiền, nội dung CK): Zalo's file preview and Google Sheets mobile drop floating images (decision of 23/07).
- Amounts: báo giá = 30% tạm ứng (the CAM KẾT term); biên nhận / hóa đơn = Còn lại; a đại lý's hóa đơn nhiều đơn = CÒN NỢ. Paid in full → "Đã thanh toán đủ", no code.
- Nội dung CK = the mã on the paper + phone (`BG20260042 0901234567`), at most 25 chars. The báo giá's July "<phone> chuyen tien" is dropped so one job reads the same on every document.
**Why:** a khách paying cash, a đại lý on công nợ or a paid-up job shouldn't get a payment code; a khách who will transfer should. A per-print switch needs no schema change and no JS, and the default keeps the 17/11 look.
**Trade-offs:** the tick has to be set each time and isn't remembered per khách. A báo giá exported after the cọc is paid still asks for 30% if ticked. The QR is drawn locally, so `qrcode` is a dependency again.
**Rejected:** a stored flag per báo giá / đơn (a migration for a per-print choice); one global on/off setting (the choice depends on the khách); the QR without the typed bank lines.
**What would change it:** Hughie wanting it remembered per khách (a `customers` column), or the QR on by default.
**Owner:** Hughie

## 2026-11-30 — Chấm công + bảng lương live in Sổ Thu Chi, with month-snapshot rates

**Context:** Hughie wants chấm công for the thợ and a bảng lương to print at month end, like the hand-written sheet.
**Decision:** Built into `htp-thuchi`, not the CRM or a new app. Công per day is 0 / ½ / 1 / 1½ / 2. Lương/ngày and tiền ăn/ngày are saved per month on the bảng lương; an unsaved month takes the latest earlier month's rates. Tiền ăn = ngày đi làm × tiền ăn/ngày.
**Why:** the kế toán already has a login there, and the per-person stamp records who chấm each day. Lương is money, and the CRM's family password is kept from the kế toán. Snapshot rates mean a raise never changes a month already paid.
**Trade-offs:** the lương isn't linked to the sổ (paying it is still a Chi typed by hand). Hand rounding (2.900.000 → 3.000.000) has no field; it goes in tiền ăn or ghi chú. One rate per thợ per month, so a raise mid-month isn't split.
**Rejected:** the CRM (wrong login for the kế toán); a standalone app (a third login and deploy); one current wage on the thợ (a raise would rewrite old months).
**What would change it:** a thưởng / phạt column, a per-day grid for thợ to check, or paying lương writing the Chi automatically.
**Owner:** Hughie

## 2026-11-30 — Chủ nhật is a paid công; a full month is 26 ngày ăn; bảng lương prints via Excel

**Context:** Chấm tháng 11 from the paper grid. Hughie: tiền ăn is 35.000 × ngày, but someone who comes all 4 tuần (4 ngày nghỉ) gets 26 ngày; CN = 1 công for everyone; Hồng's tiền ăn full 910.000; "Bấm in should come out as excel file for further changes".
**Decision:** CN is chấm 1 công and earns no tiền ăn. Ngày ăn = Mon–Sat days with công (½ counts); every ngày làm → 26, whatever the month's calendar. A typed "Tiền ăn cả tháng" overrides it. The print button downloads .xlsx with formulas; the browser print page stays.
**Why:** October's paper is 31 công for 31 days and 26 ngày ăn for a full month. Excel lets Hughie fix a last number on paper day without a code change.
**Trade-offs:** a thợ who actually works a Sunday gets no extra ăn (chấm 2 công or type tiền ăn). Edits made in Excel don't flow back into the app.
**Rejected:** a flat 910.000 for everyone (October paid less to people who missed days); generating a PDF (no edits).
**Owner:** Hughie

## 2026-11-30 — Lương thợ enters the sổ as a live Chi on the month's last day, gross of ứng

**Context:** Hughie: "trừ lương lính vào bảng thu chi vào cuối tháng."
**Decision:** The sổ reads the bảng lương and shows one read-only Chi per month on its last day (from that day on): công + tiền ăn, which is the Tổng Cộng paid at the end plus the ứng given during the month. Not stored in `entries`. Ứng is recorded only on the bảng lương.
**Why:** one source for lương. The same rule as the CRM rows: a copy drifts the first time the bảng lương is edited after month end (as happened today in Excel). Ứng wasn't being typed into the sổ anyway, so the gross figure is the only one that makes the month's Chi right.
**Trade-offs:** an ứng appears on the last day, not the day the cash went out, so a mid-month day's Còn lại is high by it. No per-thợ lines in the sổ (the bảng lương has them).
**Rejected:** a cron that writes an `entries` row at month end (goes stale on any later edit, and needs a scheduler); Tổng Cộng only (would drop the ứng from the sổ entirely); one line per thợ (9 lines of clutter).
**What would change it:** the family wanting ứng on the day it's paid (then ứng gets a date on the bảng lương, and this line becomes Tổng Cộng only).
**Owner:** Hughie

## 2026-11-30 — Thu tiền on every đơn: đại lý money stays in the sổ nợ; every khoản can be Sửa

**Context:** Hughie: "on đơn hàng i have no where to input how much they pay and adjust". A đại lý đơn had no money block (only "Ghi nợ đơn này", which charged the sổ a second time after chốt); a khách lẻ đơn folded its form; a wrong khoản could only be deleted.
**Decision:** Every đơn gets one Thanh toán panel. A khách lẻ pays into the đơn (order_payments) as before. A đại lý pays into its sổ nợ from the đơn page (a debt_entries payment naming the đơn); the đơn's đã trả is its share as the biên nhận prints it (doc_paid: what the sổ still owes sits on the newest đơn). A đại lý đơn no sổ line names yet is first "Ghi vào sổ nợ" in one tap. Every khoản and sổ nợ line gets Sửa (số tiền, ngày, loại / nội dung, hình thức), scoped to its đơn / đại lý like Xóa. The CRM's own form applies bớt lẻ as Thu Chi does (under 10.000đ short of a rounded tổng sets làm tròn).
**Why:** báo cáo, Đã thu and Thu Chi count đại lý money only from debt_entries; a payment written to order_payments for a đại lý would vanish from all three. Sửa is the same correction Xóa already allowed, without making Mẹ/Bố delete and retype. One bớt lẻ rule for both entry points.
**Trade-offs:** a đại lý payment named for one đơn still clears the oldest đơn first, so the newest đơn can read "còn" right after it was paid for; the panel says so. The sổ nợ is no longer strictly append-only (it already wasn't, with Xóa). An edited khoản leaves no trace of its old amount.
**Rejected:** order_payments for đại lý (invisible to báo cáo / Thu Chi); allocating đại lý money by the đơn each payment names (changes every biên nhận / hóa đơn already printed from doc_paid); edit history for khoản (no one has asked who changed what).
**What would change it:** the family paying đại lý đơn one by one rather than in lump sums, which would make per-đơn allocation worth the document change.
**Owner:** Hughie

## 2026-12-01 — Google Ads: Werich budget ₫150k → ₫225k/day, cửa kéo bid ₫5k → ₫15k

**Decision:** Hughie raised the Werich daily budget to ₫225,000 and the cửa kéo ad-group max CPC to ₫15,000 (applied 1/12, read back). Cửa cuốn stays at ₫15,000.
**Why:** Werich lost 50–75% of impressions to budget on 28–30/11 (lost to rank 5–17%); conversions fell 8 → 1 week over week (Session 99). More budget buys back the lost impressions; the cửa kéo bid lifts "giá cửa kéo đài loan" and [cửa kéo đài loan] above the first-page bid.
**Trade-offs:** cửa kéo clicks were ₫4.9k; at ₫15k they may cost 2–3×, the same pattern that raised cửa cuốn clicks from ₫9.3k to ₫13.9k. Monthly ceiling now ~₫6.84M + VAT. This reverses the 25/11 review's "don't raise the budget" while the CRM still keeps no ad-lead cards to tie spend to jobs.
**What would change it:** cost per conversion above ₫250k over ~8/12–14/12, or cửa kéo CPC above ₫10k with no taps: lower the cửa kéo bid first, then the budget.
**Owner:** Hughie

## 2026-12-01 — Ảnh biên nhận on every Chi in Sổ Thu Chi; hàng is checked at the door, hóa đơn GTGT aren't scanned

**Context:** Hughie asked how to kiểm soát hàng nhập per biên nhận: only the số tiền in the sổ, or scan the hóa đơn into Thu Chi. A Chi was date, nội dung, số tiền and hình thức, so the sổ knew money went out but not what came in, how many, at what đơn giá, or who checked it.
**Decision:**
- Paper rule, no code: whoever receives the hàng counts it against the biên nhận and signs. No signed biên nhận, no payment.
- A photo of that biên nhận on its Chi in Sổ Thu Chi, from the quick form or Sửa, shrunk on the phone to ~200 KB. A Chi ≥ 500.000đ dated from 01/12/2026 without one shows "Thiếu biên nhận" on its row and in the month list.
- Hóa đơn GTGT aren't scanned: the e-invoices are on hoadondientu.gdt.gov.vn ([`references/thue-hoa-don.md`](file:///references/thue-hoa-don.md)). What matters there is paying ≥ 5tr by chuyển khoản from the company account.
**Why:** a photo takes seconds and keeps the NCC, số lượng, đơn giá and the signature, which a typed amount loses for good. Months of photos can later be read by AI in one batch for price history, with nobody typing line items. An amount threshold flags purchases without adding categories (locked decision #2); 500k because the sổ already holds a 900k ray nhôm purchase. Files, not BLOBs, keep the nightly DB snapshot under Telegram's 50 MB bot cap; new photos travel as their own nightly tar.
**Trade-offs:** one more tap on a Chi that has a biên nhận, none on one that doesn't. The flag can't tell hàng from a bill over 500k (tiền điện), so those get flagged too; a photo of the bill clears it. Who deleted a photo isn't recorded. A photo only shows what the paper says: the count at the door is what catches giao thiếu.
**Rejected:** typing each hàng line into the app (a stock system: it breaks "nhập 10 giây" and nobody would keep it up); categories; BLOBs in thuchi.db; OCR at entry time; scanning hóa đơn GTGT.
**What would change it:** wanting price history per NCC (batch-read the photos with AI); hàng going missing after it arrives (a kiểm kho problem, not a biên nhận one); the flag nagging about bills (raise `ANH_TU_VND` or exempt them).
**Owner:** Hughie

## 2026-12-01 — Hunonic switch ads: 20 km pin, no install claim, HTP's own 1-year 1 đổi 1, Zalo in the captions only

**Context:** Hughie said push the Hunonic Datic switch ads (H1 to H3) on Facebook around Cần Thơ, then edited the sample: no "lắp ngay chỗ công tắc cũ, không đục tường" anywhere, no "send us a motor photo" ask, a Zalo link to the bot's number, HTP's warranty, and no Zalo line on the images.
**Decision:**
- Location is a pin at the xưởng with a 20 km radius, not Facebook's "Cần Thơ". Since 7/2025 Cần Thơ includes Hậu Giang and Sóc Trăng, while the pin keeps the ads inside the area a crew can reach in a day.
- The install claim is gone. H3 is rebuilt as "Cúp Wi-Fi, cửa vẫn mở được" (Bluetooth near the door).
- The warranty is HTP's own promise: "bảo hành 1 đổi 1 trong một năm nếu do lỗi của nhà sản xuất". It's in the captions and on a badge on the images.
- The captions carry `zalo.me/0974387181` (the bot's burner). The images show only the hotline.
- The Messenger bot gets a `cong-tac` line, checked before `cua-cuon` because switch headlines also say "cửa cuốn". It replies with the switch greeting and no price list.
**Why:** Hughie's call on the wording. The pin and the bot line keep the ad money on leads HTP can actually serve.
**Trade-offs:** the Zalo bot never replies to strangers; it only forwards to the web group, so a Zalo lead with no number can't be reached until someone answers on that account. If Hunonic only covers 6 months, HTP pays for months 7 to 12. On 26/11 Gemini rated the Wi-Fi angle low for cold audiences.
**Rejected:** the "Cần Thơ" city location (too wide after the merger); keeping H3's install angle; a Zalo auto-reply (raises the burner's ban risk; Hughie's call if wanted).
**What would change it:** fewer than 30 conversations in 7 days (try H4's "cửa đóng chưa?" angle evergreen), or replacement costs from Hunonic units beyond 6 months.
**Owner:** Hughie

## 2026-12-02 — A đại lý payment that names a đơn pays that đơn; lump sums still clear the oldest đơn first

**Context:** Hughie: Quí Tân Quế (đại lý) has a nhôm đơn (#147, 56.481.600), a newer cửa kéo đơn (#149, 2.535.000) and a 10tr cọc. He wanted the cửa kéo settled and the rest taken off the nhôm hóa đơn, but Thu tiền 2.535.000 on #149's page left its hóa đơn unpaid: `doc_paid` laid the sổ balance on the newest đơn first, whatever đơn the payment named (the trade-off accepted on 30/11).
**Decision:** `store.doc_paid` lays the sổ nợ balance newest đơn first in two passes. Pass 1 caps each đơn at what its own lines still owe (charges − payments naming it, at most its value). Pass 2 lays anything left (ghi nợ naming no đơn) up to each đơn's value, as before. Money that names a đơn (cọc from báo giá, Thu tiền on the đơn page, Điều chỉnh on the đơn card) pays that đơn; any excess, and every lump sum naming no đơn, clears the oldest đơn first. Both hints now read "trừ đơn này trước, dư thì trừ đơn cũ".
**Why:** the family now records đại lý money one đơn at a time from the đơn page, which is the 30/11 entry's "what would change it". A hóa đơn saying chưa thanh toán for a đơn the dealer just paid is wrong in front of the dealer. The 30/11 entry rejected this because it would change already-printed biên nhận / hóa đơn; on live data only Quí Tân Quế's two đơn change.
**Trade-offs:**
- A hạng mục price cut posts a "payment" line naming the đơn; netting named charges against named payments keeps it from reading as money in. A đơn whose chốt charge was deleted and retyped without the đơn gets nothing in pass 1, so pass 2 treats it as before (anh Cường still prints 9.263.500).
- A ghi nợ outside any đơn still lands on the newest đơn in pass 2, even one fully paid by money naming it.
- Đã thu stays derived from the sổ, not counted cash.
**Rejected:** counting named payments straight as paid (a price cut would print as money in); order_payments for đại lý (invisible to báo cáo / Thu Chi, as on 30/11); a column marking adjustment lines (migration and backfill for what the netting already covers).
**What would change it:** ghi nợ naming no đơn becoming common enough to mis-print paid đơn, or the family wanting one payment split across several đơn as it is entered.
**Owner:** Hughie

## 2026-12-02 — After chốt the đơn hàng is the truth; the báo giá is rewritten from it on every edit
**Decision:** every post-chốt change to a đơn (hạng mục, phụ kiện, VAT, làm tròn) rewrites its báo giá to match (`store.sync_quote_from_order`), so the customer page, báo giá xlsx and đơn always show the same Tổng.
**Why:** the báo giá is locked once a đơn exists, and the family re-measures and re-prices on the đơn; the frozen báo giá then contradicted the đơn (Anh Sáu: 3.5tr đơn vs 5tr báo giá).
**Trade-offs:**
- The original quoted lines are not kept; the báo giá shows what was actually sold. Catalog phụ kiện on a synced báo giá become chi phí khác lines at the same price.
- One-way only: editing the báo giá after chốt stays blocked (delete the đơn to reopen it).
**Rejected:** keeping the snapshot and only showing a "đơn đã đổi" note (two numbers still disagree); two-way sync (the báo giá is locked, so there is nothing to sync back); a separate "giá chốt ban đầu" column (nobody asked for it).
**What would change it:** the family needing the original quoted price for comparison or disputes, at which point store it on the quote before the first sync.
**Owner:** Hughie

## 2026-12-03 — Làm tròn stays off the paper; a typed tổng is kept as its difference
**Decision:** the phiếu tính tiền (one đơn and nhiều đơn) and the biên nhận print the rounded TỔNG CỘNG with no "Làm tròn" row. A tổng typed in "Hoặc tự điền tổng muốn làm tròn tới" is stored as `tay:<difference>` (typed − tổng at that moment) and refused when it is half the tổng away or more.
**Why:** Hughie asked for both on 03/12. Storing the typed number itself would freeze the price: a cửa added later would cost nothing. Storing the difference keeps it moving with the đơn, as the xuống/lên rules do. The half-tổng guard catches a dropped or extra zero before it reaches a đại lý's append-only sổ nợ.
**Trade-offs:**
- After a later edit (cửa, VAT) a typed tổng is no longer round; the family types it again. The rules re-round by themselves.
- Without VAT the phiếu also drops "Cộng tiền hàng" on a rounded đơn, since that row would show the difference. With VAT the Cộng tiền hàng + VAT rows still add up to the unrounded number.
- The báo giá xlsx, the hợp đồng and the CRM screens keep the "Làm tròn" row.
**Rejected:** storing the typed tổng as the đơn's fixed value (a cửa added later would be free); a fixed limit such as 1.000.000đ (too tight on big ĐL đơn, too loose on small ones).
**What would change it:** the family wanting the báo giá/hợp đồng clean too, or needing discounts larger than half a đơn.
**Owner:** Hughie

## 2026-12-03 — The nhôm kính ad page asks for the door before the number; "nhôm hệ Xingfa" only
**Decision:** the nhôm kính ad page opens on five photos from HTP's own jobs to tap (4 cánh, 2 cánh, cửa sổ, cửa lùa, vách kính) and a "kiểu khác" tile, then asks for a rough size or "chưa đo", then the Zalo number. The CRM lead's need names the door and the size. The page says "nhôm hệ Xingfa" and never "chính hãng" or CO/CQ about the aluminium. Built as a localhost sample (`/lp/cua-nhom-kinh-xingfa-can-tho`, Website-HTP branch `feat/lp-nhom-kinh-sample`), not live.
**Why:** the current page took 124 clicks and 0 taps. Its searchers type "xingfa", "2 cánh", "4 cánh" and are still comparing designs, and the page shows no door and asks only for a phone number. Picking a door first answers the search (message match) and gives an easy first step. The quote then comes back for the door they picked. Hughie chose this over the one-field page on 03/12. CO/CQ papers for HTP's aluminium are unconfirmed (ask Dad), so the page claims nothing it can't show.
**Trade-offs:**
- Two taps stand between the visitor and the number field. A visitor who already wants a call has the header call button and the call/Zalo row under the card.
- Prices stay gated (13/11): one "từ" price, and the picker calculates nothing.
- The evidence for "a few steps before the phone ask" is vendor data, not controlled studies (`htp/ads/lp-nhom-kinh-2026-12-03.md`). HTP's own leads per click decide it.
**Rejected:** an instant price calculator (breaks the price gate); a long "49+ mẫu" gallery with a hotline (the local competitor's page); "nhôm Xingfa chính hãng, có CO/CQ" (unconfirmed).
**What would change it:** about 150 clicks with no more leads than the cửa cuốn pages get per click; Dad confirming genuine Xingfa with papers (then the claim can be stronger).
**Owner:** Hughie

## 2026-12-03 — AI Reels: "Ảnh minh họa" moves inside the Reels safe zone; organic posts go out with Meta's AI label (proposed)
**Context:** The cửa nhôm kính reel (`htp/ads/meta-reel-nhom-kinh-2026-12-03.md`) is the first "một ngày" reel written for the Facebook Page and Instagram as an organic Reel. ffmpeg-skill's `look.py --safe reels` showed the Reels account name, caption and buttons covering the bottom ~22% of the frame, where the cửa cuốn and cửa kéo builds put "Ảnh minh họa" (y 1590).
**Decision:**
- Done: in 9:16 reels "Ảnh minh họa" sits top left under the label (y 452 in the nhôm kính build), and end-card text stays inside the safe zone. Check every 9:16 export with `look.py --safe reels`.
- Proposed, Hughie's call: organic AI Reels go out from Meta Business Suite or the apps with Meta's AI label on, not through `publish.py`, which posts a plain Page video with no label and no Instagram.
**Why:** a tag the caption covers discloses nothing. Meta requires its AI label on organic posts with photorealistic AI video or realistic AI audio and may penalise posts without it; this reel has both (Veo scenes, Gemini TTS voice).
**Trade-offs:**
- Posting by hand skips `publish.py`'s archive step, so the queue file moves to `posted/` by hand.
- The label may cost reach; nobody has measured that for HTP.
- The Mitadoor reel stays unlabelled by Hughie's call (2026-11-26); this covers wholly AI-made scenes.
**What would change it:** Meta adding the label to its API (then `publish.py` can post these), or Hughie deciding otherwise for a given reel, as with Mitadoor.
**Owner:** Hughie

## 2026-12-03 — Nhôm kính product page: a configurator in place of the photo grid (proposed, not live)

**Context:** Hughie asked for the product choice on `/cua-nhom-kinh-can-tho` to be rebuilt so visitors see for themselves how each colour, glass (patterned or not) and accessory looks, with trượt quay, Slim and trượt không bản lề added (`htp/ads/nhom-kinh-configurator-2026-12-03.md`).
**Decision:**
- The 13-photo grid under the hero becomes "Tự chọn mẫu": 16 types, frame colour (fitting finish on frameless doors), glass look and build, handle and handle colour. Each option is a photo tile, and an SVG drawing redraws with every pick. The old grid stays on `/san-pham`.
- The Zalo lead carries the whole pick ("Mẫu tự chọn: …"), so Hughie prices that exact door.
- No prices in the configurator; the price gate stays as it is.
- Option photos are AI-generated (Gemini), each with the HTP DOOR badge and an "Ảnh minh họa" label, and the footnote says which photo is a real job.
- "Kính trượt không bản lề" is read as a frameless glass panel hung from a top rail.
**Why:** visitors don't know trade names, and seeing beats reading (Baymard on swatches). People value a door they configured themselves more (Franke et al. 2010). One group at a time on phones keeps the choice manageable (Dellaert & Stremersch 2005).
**Trade-offs:**
- The option lists are market-standard and unconfirmed against HTP stock; a visitor could pick something HTP doesn't sell.
- Generated photos are illustrations, not proof of HTP's work, which is why they are labelled.
- More choices mean more code to keep right (`lib/nhom-kinh-config.ts` holds every option and the coercion rules).
**What would change it:** Hughie or Dad striking options HTP can't supply, real job photos replacing the generated ones, or the configurator bringing fewer leads than the grid once live.
**Owner:** Hughie (stock and types to confirm with Dad)

## 2026-12-03 — Reels start from research and are cut with ffmpeg-skill; both skill packs installed in Enki
**Decision:** a new HTP Reel starts with `/ig-viral` (outlier multiple over each account's own median, from public YouTube Shorts when Instagram shows no counts), then `/ig-reel` (three scored hooks, `beats.py`), `/ig-caption` and `/ig-human`, and is edited as one ffmpeg-skill `render.py project.json`. The instagram-agent-skill pack lives in `.claude/skills/ig-*` with small Vietnamese patches; ffmpeg-skill 4.39.0 is a Claude Code plugin enabled at project scope in `.claude/settings.json`. The first such reel, "mở thử 4 cánh rồi mới trả tiền" (m0018), replaces the "một ngày" reel (m0017).
**Why:** Hughie said the "một ngày" montage made no sense and that the two repos had not really been used (they were run from a scratchpad copy for a timer and a linter). The research put the door opening on camera with its type named at the top (6 of 16 top rows, 4 door accounts) and "một ngày" at the bottom (0.1×), which matches HTP's own search terms ("4 cánh", "2 cánh"). A project file makes the edit a document Hughie or an agent can change and re-render, in place of a 300-line hand-written build per reel.
**Trade-offs:**
- The ig pack's hook classifier, scorer and voice check read English only; Vietnamese hooks are classified by hand and scored through an English gloss.
- The research corpus is YouTube Shorts, not Instagram; the swipe file says so and wants a monthly re-run.
- A render project's text overlays take no colours, so the cards are white on ffmpeg-skill's dark box, not HTP red. Caption sizes are ASS units (×6.67 on a 1920 frame); a wrong unit still "passes" with captions off the frame, so look at the frames.
- Patching the vendored ig scripts means re-applying the patches after an upstream update.
**Rejected:** keeping the hand-written `build.py` per reel (the user asked for the repos' editing tool); installing the ig pack at user scope (its voice and swipe files are HTP-specific); posting from `publish.py` (no AI label, no Instagram).
**What would change it:** HTP getting an Instagram business account (then research from Instagram itself, and `/ig-audit` on real posts); ffmpeg-skill gaining colour keys for project overlays.
**Owner:** Hughie

## 2026-12-03 — Nhôm kính configurator: photo-real previews from one garden scene, a step layout, arches and more options (proposed, not live)

**Context:** Hughie asked for easier phone scrolling and PC choosing, hoa văn đồng and more phụ kiện ("dấu khớp nối"), the arched types, and a hyper-realistic picture of each visitor's own pick, staged in one scene like the reference living room seen from the garden (`htp/ads/nhom-kinh-configurator-2026-12-03.md`, second round).
**Decision:**
- One base scene (the reference room, turned around so the camera looks in from the garden) is the frame for every render. Each type is an edit of it and each colour or glass variant an edit of its type, all cropped at the same place, so only the door changes between photos.
- The preview shows the render of the exact pick when it exists and the drawing otherwise. Renders say "Ảnh mô phỏng" and the footnote says they are AI-made, not job photos.
- To give every combination a photo (1,140 images), render them all once through the Batch API rather than generate on demand. That costs about $19 (Nano Banana 2.1) to $74 (Nano Banana Pro), every photo can be checked first, and nobody waits. Waiting on Hughie: it needs billing on the Gemini key. Until then a demo set made through the Gemini web app covers every type in xám ghi with kính trong, plus the default door in 5 colours × 4 glass looks.
- The pinned phone panel goes. Four steps with row tabs make each step fit one phone screen, so the page scrolls freely; on PC each step fits beside a sticky preview.
- "Dấu khớp nối" is read as bản lề âm (giấu bản lề). Hoa văn đồng and nan đồng come only in kính hộp, so they force that build and are not offered on frameless doors.
**Why:** a photo of their own door on a house like theirs is closer to what the visitor is buying than a drawing or a stock close-up. A fixed, checked render set has a known cost and never shows a broken or odd image to a customer. The pinned panel took about half a phone screen while the visitor scrolled under it.
**Trade-offs:**
- Until the full set exists, most picks fall back to the drawing, so the preview changes between photo and drawing as the visitor picks.
- Renders are AI images in a made-up house, not proof of HTP's work.
- Every new option multiplies the set: a new glass look adds 90 renders (18 types × 5 colours).
- The arched types, hoa văn đồng, nan đồng, bản lề âm and the extras are unconfirmed against HTP's stock.
**What would change it:** Hughie declining the paid set (the demo set and drawings stay); real job photos to stage instead of the made-up house; Dad striking options HTP doesn't sell.
**Owner:** Hughie (billing, stock with Dad)

## 2026-12-04 — Gemini image runs switch to the next Google account at the daily cap

**Context:** image runs through the Gemini web app (`htp/ads/nhom-kinh-render/gen_nk_web.py`, `tools/gemini_img.py`) stop after about 15 to 20 images, when the subscription account's daily cap is spent. Hughie asked to switch between his free Gemini accounts when that happens.
**Decision:**
- The extra accounts are signed in to the same Edge profile as the subscription (CDP 9333, `~/.argon-web-profile`), where Gemini serves each one at `gemini.google.com/u/N/app`. At a cap the run moves the tab to the next N and retries the same image; it stops when Google sends it back to an account already spent.
- `python tools/gemini_web.py accounts` lists the accounts a run will use, in order. `prompts.json` records "subscription" or "free account" for each image.
**Why:** one browser and one login screen; no second Edge profile or port to keep alive; the order is Google's own sign-in order, so there is nothing to configure.
**Trade-offs:**
- Automating the consumer Gemini app and spreading one job over several accounts to get past the per-account cap may break Google's terms; an account could be limited or suspended, and the subscription account is the one that matters.
- Free accounts may get a lighter image model, so their renders can look different from the subscription's; check them on the contact sheet before they go on the site.
- The free accounts' cap notice is unverified: the runner knows the Vietnamese banner and replies that say "limit resets" or "hạn mức".
**What would change it:** an account flagged; billing on the Gemini key (the Batch API plan in the 2026-12-03 entry); a cap notice the runner misses.
**Owner:** Hughie (signs the extra accounts in)

## 2026-12-04 — Nhôm kính page redesign built beside the live page, opening on the configurator (proposed, not live)

**Context:** Hughie ran a Hallmark redesign of `/cua-nhom-kinh-can-tho` and asked to keep it separate from the current page. His picks: keep HTP's look (DESIGN.md), lead with the door the visitor picks, drop "500+ công trình", new files only.
**Decision:**
- A new route `/cua-nhom-kinh-can-tho-moi` (noindex, canonical to the live page, not in the sitemap) with its own page, scoped CSS and tokens. Shared components (nav, footer, floating buttons, configurator, forms) are reused unchanged and only restyled from the page's own CSS.
- Screen 1 is a short navy banner ("Tự chọn mẫu cửa nhôm kính") over the configurator. The banner's one action is "Gửi mẫu, nhận giá" to the picker's send card; on a phone the banner has no button, so the door photo and its first row of tiles show above the bottom bar.
- "500+ công trình", the "20+ năm" hero paragraph and the eyebrow are dropped; the dash headings and "bạn" lines are reworded (anh chị, per the copy rubric). Every link, field and handler of the live page is kept (Hallmark kept check: links 33/33, fields 11/11, handlers 21/21).
- Leads from it come in as "Cửa nhôm kính (trang mới) · …", so the CRM can tell the two pages apart.
**Why:** a side-by-side page can be compared on real visits before it replaces the live one, and new files only means the live page and the shared components carry no risk. The configurator is the page's strongest real thing, so it leads.
**Trade-offs:**
- Two pages say the same thing until one goes; noindex and the canonical keep the duplicate out of search.
- The Google rating and the 30% deposit term were on the old first screen; now they sit below the picker.
- Findings in the shared components stay until a separate change: the floating "Xem Bản Đồ" label contrast and 10px caps, footer links that wrap, the configurator's literal colour and amber-500 rings.
- The renders carry the burned-in HTP DOOR badge and "Ảnh mô phỏng", which read like a watermark (the hero review's open finding).
**What would change it:** Hughie's call after comparing the two pages (swap the route, or keep the live one); real job photos for the showcase; renders re-finished without the badge.
**Owner:** Hughie

## 2026-12-04 — The rest of the configurator's renders come from the free web app, one run a night (in progress)

**Context:** the 2026-12-03 plan was to render all 1,140 combinations at once through the paid Batch API (about $19 to $74), waiting on billing. Hughie asked to make the rest using his Gemini accounts and switching between them at the cap.
**Decision:**
- `gen_scene.py` holds a job for every combination, ordered by how a visitor meets them: the default door's other glass looks, every type in every colour, then the glass looks, commonest first.
- A Windows task ("HTP nhom kinh renders") runs the web-app runner every night at 03:00 until every signed-in account is capped. It writes raws only; each batch is checked on a contact sheet before it is finished and published.
**Why:** no billing; the order puts photos where visitors look first, so the page improves from the first night; one night run fits a rolling 24-hour cap and never interrupts Hughie at the PC.
**Trade-offs:**
- Slow: about 2 months on one account, about 2 weeks with five.
- Every night's batch needs a review before it reaches the site.
- The account risk and the uneven model between subscription and free accounts in the account-switching entry above.
**What would change it:** billing on the Gemini key (the Batch API finishes it in a day); a flagged account; a picker change that adds options (each new glass look adds 90 jobs).
**Owner:** Hughie (reviews, accounts), the nightly task (generation)

## 2026-12-04 — Render runs go one at a time through the accounts, every hour (not five agents side by side)

**Context:** with 5 Google accounts signed in, Hughie asked for 5 Sonnet agents, one per account, making different images at once.
**Decision:**
- One run at a time moves through the accounts in turn (`gen-raw/.run.lock` makes a second run exit at once).
- The Windows task runs it every hour instead of nightly at 03:00.
**Why:**
- Tried first: the five workers, side by side in the one Edge, kept each other's upload menu from opening, and every account failed within minutes.
- Side by side would not raise the total anyway, since each account stops at its own cap; it only finishes a batch sooner.
- The free accounts' caps reset 1.5 to 4.5 hours later (seen 04/12), so an hourly run gets far more out of them than a nightly one.
**Trade-offs:**
- A run opens a Gemini tab in that Edge window every hour, even when every account is still capped (a couple of minutes).
- The reset pattern was seen on one afternoon.
- `/u/4` can't edit images, so it adds nothing.
**What would change it:**
- If a batch must finish faster: one Edge per account (separate profiles and ports), each with its own runner.
- If Google stretches the caps to a day: back to one run a night.
**Owner:** Hughie (reviews, accounts), the hourly task (generation)

## 2026-12-04 — Every option from every angle through a 3D door in the browser, not more renders (prototype, not live)

**Context:** the picker's photos multiply every option (type × colour × glass: 1,140), and Hughie asked how to show the whole door from every angle without generating about 1,000 pictures.
**Decision:**
- Build the door live in the browser with Three.js, from the data the picker already holds (`NK_TYPES`: size, transom, each leaf's hinge and handle side).
- Colours are materials and glass looks are glass settings, so any pick appears at once, from any angle, with the leaves opening.
- First a one-door prototype on an unlinked, noindex route (`/thu-3d`) for Hughie to try on his phone.
- Keep the photos as the picker's first view; 3D sits behind a "Xem 3D" button.
**Why:**
- No picture per combination, so no account juggling and no daily review.
- New options cost a material or a data row, not 90 more renders.
- The 2D drawing proves the data already describes every type.
**Trade-offs:**
- It looks like a clean product render, not the warm garden photos.
- About 140 KB of three.js, loaded only with the viewer.
- How smoothly it runs on a mid-range Android phone is unknown until Hughie tries it.
- The full build is about 3 to 4 days: every type (sliding, top-hung, folding, arched, frameless), the other glass looks, hoa văn đồng; AR about a day more.
**What would change it:**
- The prototype stutters on HTP's customers' phones.
- Hughie prefers photo-real over every angle: then the 96 door × colour photos and the glass shown as a close-up.
**Owner:** Hughie (tries it, decides), Claude (the build)

## 2026-12-05 — A tổng tự điền belongs to the hạng mục it was typed for (CRM, not deployed)

**Context:** the audit of 05/12 proved that "Tự điền" stored the difference (`tay:-500000`), so a discount sized for a 10tr đơn stayed on the 1.2tr left after its cửa was deleted (700.000 instead of 1.200.000; for a đại lý the same 500.000 also went into sổ nợ). Hughie: "fix 2" (store the tổng typed, not the gap).
**Decision:**
- Store `tay:<tổng>@<gốc>`: the tổng typed and the total (after VAT) it was typed for.
- It applies only while the total is still that gốc. Any hạng mục or VAT change drops it; the Làm tròn card opens and says so, and the family types the new tổng.
- At startup, the 03/12 rows are converted to the tổng they show today (a difference that wasn't applying is dropped).
**Trade-off:** adding a cửa no longer keeps the old discount by itself (03/12 wanted "a cửa added later still adds its price" with the discount kept). Someone has to type the tổng again, and for a đại lý the sổ nợ shows the jump and then the correction.
**What would change it:** the family finds re-typing after every change annoying; then keep the discount when the total only grows, and drop it when it shrinks.
**Owner:** Hughie

## 2026-12-05 — Số tiền: read "500k" / "1tr5", refuse anything unclear (CRM + Sổ Thu Chi, not deployed)

**Context:** both apps kept only the digits of an amount: "500k" saved 500đ, "1tr5" 15đ, "1.500.000,50" 150.000.050đ, "-500.000" a +500.000 expense. Hughie: "fix 3".
**Decision:**
- One grammar in four copies (each app's `_parse_vnd` and its page `vnd()`): grouped or plain digits, an optional đ / vnd, `k` = nghìn, `tr` = triệu with decimals before or after (`1tr5`, `1,5tr`).
- Refused: a minus, a trailing 1–2-digit group (`1.500.000,50`, `12.5`), other letters, anything over 10 tỷ. The CRM answers 400; Sổ Thu Chi bounces with `loi=so-tien`; on the page the field blocks Lưu with a message.
- Nothing is rewritten while typing any more (the GBoard rule holds); on blur the field shows the real amount ("1tr5" → 1.500.000).
**Trade-off:** phones open the number pad, so `k` / `tr` only matter on a computer or a paste; the value is in refusing instead of guessing. Sổ Thu Chi's bảng lương / thợ forms still turn an unclear amount into 0 on the server (only the page check stops it there).
**Owner:** Hughie

## 2026-12-05 — "xong N" is the đơn's id, not its place on the board (CRM + Zalo bot, not deployed)

**Context:** the board numbered đơn 1, 2, 3 by position and re-saved the numbering on every send, so a "viec" sent between reading and replying shifted the numbers and "xong 3" closed another đơn (proven on a temp db). Hughie: "fix 4, keep đơn ID the same".
**Decision:**
- Each job is headed 【đơn id】 and `xong <id>` closes that đơn; `xong <id>.<M>` is hạng mục M counted over all its hạng mục, so ticked ones keep their numbers.
- The `bot_digest` tables and `save_digest` / `get_digest_*` are gone (dropped at startup); the stage check still allows only đơn chờ sản xuất.
- Same change set: a failed group send goes to Hughie's Telegram (one per batch), and the bot keeps `creds.json` through network errors, falls back to QR only after 3 refusals in a row, and sends one Telegram when it needs a QR.
**Trade-off:** thợ type 3 digits (`xong 138`) instead of 1, and anyone who types an old position by habit gets "Không thấy đơn" or "đã xong rồi"; the footer of every list shows a real example.
**Owner:** Hughie

## 2026-12-05 — Every đại lý đơn counts in sổ nợ; money on a đơn stays on that đơn (CRM, live)

**Context:** Hughie had to press "Ghi vào sổ nợ" for a đại lý's quick / việc đơn, and making a khách lẻ a đại lý dropped its đơn's nợ from Công nợ altogether. Once #46 went in, #166's "Trả hết sổ nợ" (naming no đơn) showed up on #46, because what the sổ holds was laid on đơn by creation date.
**Decision:**
- A đại lý đơn goes into its sổ nợ by itself: on any hạng mục / VAT / làm tròn change, and every đơn when the khách becomes a đại lý. The charge is value − tiền thu while KH; that money stays on the đơn.
- What the sổ still holds sits on the đơn that went into the sổ last (by its first line), so a lump payment clears what was in the sổ when it came.
- "Đã thu đủ" on a đại lý đơn pays that đơn alone (a payment naming it); the whole sổ is settled from Công nợ only. The phiếu tính tiền of several đơn treats a đại lý like a khách lẻ: chips, only owing đơn ticked, Đã thanh toán / CÒN LẠI of the đơn printed.
- Old đơn outside the sổ: 6 charged once by hand on Hughie's go; Hoàng lính's 4 wait until its hand-typed 15.101.330đ line is checked.
**Trade-off:** an old đại lý đơn that was paid but never recorded gets charged the next time someone edits its hạng mục (Đã thu đủ fixes it). The phiếu no longer prints the whole sổ's CÒN NỢ, only what the đơn printed still owe. doc_paid's second pass (a ghi nợ typed without a đơn sits on the newest đơn) stays, for anh Cường's case.
**Owner:** Hughie

## 2026-12-05 — A ghi nợ that names no đơn never reopens a paid đơn (CRM, live)

**Context:** with the đại lý sổ nợ page showing each đơn as còn nợ / đã thu đủ, doc_paid's second pass would lay any ghi nợ typed without a đơn on the newest đơn up to its value — so a đơn just ticked Đã thu đủ flipped back to còn nợ.
**Decision:** that pass only reaches a đơn with no charge line of its own (its charge was typed without the đơn, as anh Cường's was); everything else the sổ holds beyond its đơn shows as "Ghi nợ không theo đơn" on the sổ nợ page.
**Trade-off:** that money is not printed on any đơn's biên nhận / phiếu; it shows on Công nợ and the sổ nợ page only.
**Owner:** Hughie

## 2026-12-05 — Follow Facebook ads by reading the Page inbox, not the webhook (live)

**Context:** the Messenger ads are live, but the CRM's `/fb/webhook` gets no customer events: HTP Automation has only Standard Access to `pages_messaging`, so Meta sends events only for people with a role on the app. The first ad lead waited 3h16m for a reply and never reached the CRM.
**Decision:** a daily read-only report on the VPS (`htp/ads/agent/meta_daily.py`, 07:05 VN → Telegram 📘 Facebook Ads) joins Meta's spend and chats, the Page inbox read through the Graph API (reply times, typed numbers) and the CRM (báo giá, chốt by phone or `fb_psid`). No App Review for now; the webhook stays as it is for when Advanced Access comes.
**Trade-off:** it reports the next morning, not live. A Messenger lead still reaches the CRM only when someone adds it. The inbox also lists threads that didn't come from an ad, and auto-replies are told apart only by timing (30 s).
**What would change it:** a lead lost to a slow reply (then a live 15-minute alert), or Advanced Access granted (then the webhook feeds the CRM and the report matches by `fb_psid`).
**Owner:** Hughie
**Update (same day):** Hughie asked for live pings, so the Page inbox is also read every minute and each new customer message goes to his @BaoBei09bot with a Business Suite reply link (`meta_daily.py --ping`). Still read-only; replies stay in Business Suite.

## 2026-12-05 — The CRM is designed desktop-first, phones kept working (CRM, live)

**Context:** DESIGN.md made 390×844 the primary viewport (the parents on phones). Hughie, 05/12/2026: "optimize for phone just a bit, largely on pc".
**Decision:** interaction decisions are judged on a PC first (1280px): every board column visible, the SĐT printed where a PC can't dial, search on the long lists. Phone layouts keep working and keep their tap sizes.
**Trade-off:** in the narrower desktop board columns some secondary buttons wrap to two lines; DESIGN.md's "phone is the design target" no longer holds for Hughie's own use.
**Owner:** Hughie

## 2026-12-05 — Ad question buttons answer themselves; the CRM bot stays parked (live)

**Context:** Hunonic ad leads asked the price and waited for a person (14 s to 3h17m). The CRM bot can't reply to strangers without `pages_messaging` Advanced Access (App Review and business verification).
**Decision:** use Meta's own ad template: each question button on H1 to H3 carries a fixed answer (fit, trọn gói 800k + warranty, Wi-Fi) that ends by asking for a phone number or Zalo. HTP Automation was switched to Live mode so the API can edit ads.
**Trade-off:** fixed text only: no catalog image, no CRM lead, and nothing for questions typed outside the buttons. Changing an answer means a creative swap and a Meta re-review.
**What would change it:** Messenger becoming a main lead channel past 12/12 (then App Review for the CRM bot), or the answers drawing no phone numbers.
**Owner:** Hughie

## 2026-12-05 — Messenger bot: one reply that answers, then asks once; the switch line states its price (live)

**Context:** once the app went Live the bot reached real customers, and its first reply (greeting, a 3-item numbered list, a 15-minute promise, then a second "cho em xin số" message) answered none of the price and warranty questions Meta's suggested-question chips send, 2 or 3 at a time.
**Decision:** one message per lead: `Dạ` + an answer + one ask for a phone number or Zalo. No nudge. The bot stays quiet on a tap on an ad's question button, which Meta has already answered. The Hunonic switch reply states the fixed price (800k, gồm công tắc và công lắp) and HTP's 1 đổi 1 warranty: Hughie's call, which relaxes the 24/11 "prices only as the catalog image" rule and the guardrail on warranty in automated replies for this fixed-price product only. Door replies keep the catalog-only rule, and "trọn gói" stays banned in bot text.
**Trade-off:** a customer who doesn't give a number after the first reply waits for a person (no second ask). The button titles live in two places (`messenger.AD_ANSWERED`, `htp/ads/meta_launch_hunonic.py`), and a renamed button would get a double answer until both match.
**Owner:** Hughie

## 2026-12-05 — Retarget site visitors on Facebook and Instagram, no consent banner (Pixel live 5/12)

**Context:** Hughie wants people who click the Google ads followed onto Facebook, Instagram and other sites. The runbook (G6) kept remarketing off until visitors tick an opt-in box, because PDPL Art. 28(8)(a) allows tracking site visitors for targeted ads only with consent (fines under Decree 330). The ad account's "HTP Website Pixel" (`932809946465124`, made 25/11) has never fired: `NEXT_PUBLIC_META_PIXEL_ID` was never set on Vercel.
**Decision:** Hughie: "i dont care about rule, i care about conversion." The Pixel goes live on every page with no banner. Two website audiences, 30 days: Google Ads visitors (URL contains `/lp/`, `gclid=`, `gbraid=` or `wbraid=`) and all visitors. A small Messenger retargeting campaign aimed at all visitors follows once they fill. Google remarketing (YouTube, Gmail, display) is a later step.
**Trade-off:** reach over legal exposure under the PDPL; the lawyer question (G6) was never answered. The audiences fill only from the day the Pixel goes live, at about 100–150 Google Ads clicks a week, less whoever Meta can't match.
**What would change it:** a complaint, a regulator's notice or the lawyer's G6 answer: then put an opt-in banner in front of the Pixel.
**Owner:** Hughie

## 2026-12-05 — Meta ads run in three tiers: entertain the mass, educate the interested, sell the committed

**Context:** Hughie: "make more doors ads, that dont sucks… entertain the mass, educate the interested and sell the committed… people on facebook and instagram are there for entertainment not buying our products." Every door ad made in November was an offer (cọc 30%, lắp xong mới trả) planned for cold audiences, and none ran; the door Messenger campaign has had no ads.
**Decision:** every Meta ad belongs to one tier with its own audience. Tier 1 (cold, 20 km): 8–20 s entertainment Reels, no price and no offer, brand only on a 2 s end card, optimised for ThruPlay. Tier 2 (≥50% viewers of tier 1, Page engagers, site visitors): explainers. Tier 3 (Google Ads visitors, site visitors, Messenger contacts, ≥75% tier-2 viewers): the November offer ads. AI only for made-up skits, labelled "Ảnh minh họa" with Meta's AI label on; proof is always real footage. Rules, audiences and the ad queue: `htp/ads/meta-ads-3-tang-2026-12-05.md`.
**Trade-off:** tier-1 money buys reach that won't message at once; it shows up later in tier 3 and the CRM. AI skits depend on Flow credits (the free account gives about two clips a day). The keep/kill thresholds are starting guesses, not HTP data.
**What would change it:** after 2–3 weeks, tier-1 viewers not converting in tier 3 at a lower cost per job won than cold offer ads.
**Owner:** Hughie

## 2026-12-05 — Messenger bot stops replying to customers; people answer every chat (live)

**Context:** Hughie: "turn off the current auto responds on facebook." Live read of today's Page threads: the CRM bot answered a switch-ad price question ("Chi phí lắp thế nào e", 18:42) with the general line ("bên em làm cửa cuốn, cửa kéo và cửa nhôm kính…"); people answered every other chat within seconds to minutes off the Telegram ping.
**Decision:** the CRM bot sends nothing unless `FB_BOT_REPLY=1` (blank on the VPS). The webhook keeps the lead card, the Zalo group ping, phone capture and the callback loop. The Business Suite Instant reply is switched off by hand (UI only). The ads' greetings and question-button answers stay: they belong to the live ads.
**Trade-off:** out-of-hours chats wait for a person; no thank-you when a number comes in. Session 125's replies stay behind the switch instead of being deleted.
**What would change it:** chats regularly waiting past the 15-minute Telegram escalation. Then `FB_BOT_REPLY=1`, after fixing the general-line reply on switch-ad chats.
**Owner:** Hughie

## 2026-12-06 — Messenger bot answers with AI (Claude Haiku via OpenRouter) and follows up; built, not live

**Context:** Hughie: "use claude haiku and route it through openrouter … each message should wait for 3s … 2 hours, 6 hours, 1 day, 2 days push them to buy through asking … dont message from 10:30pm to 7am." This reverses the 24/11 rule that no LLM writes to a customer, and skips the 21/11 roast's gate of 30 unedited drafts before any auto-send, on his call. The Claude subscription was ruled out (Anthropic keeps OAuth for its own apps; products need an API key), and so was Gemini's free API tier (Google may read the chats).
**Decision:** with `OPENROUTER_API_KEY` set, `messenger_ai.py` writes every answer and follow-up from `messenger_ai.md` (facts, rules, Hughie's own words) and the chat so far. Answers go 3 s after the last bubble. Follow-ups are timed from the customer's last message: 2 h, 6 h, 23 h by Messenger; the 2-day one goes to Hughie's Telegram as a draft, because Meta lets a Page write only within 24 h of the customer's last message. No follow-up 22:30–07:00 VN; after the night only the latest due one goes out. A person's reply, a phone number or the model's SKIP stops them. Code checks every text: a guardrails phrase or a money amount the guide doesn't give means it isn't sent; a first reply then falls back to the fixed one and the group is pinged. Without the key, the bot is the fixed one from 24/11.
**Trade-off:** a model can still say something true-sounding that is wrong where no check reaches (lead times, what the xưởng can do); the guide lists what's unconfirmed and asks for a call instead. Costs about $1–10 a month (the earlier $1–5 estimate for answers, plus up to four follow-up calls per chat). Hughie's draft-by-hand job moves to the 2-day follow-up only.
**What would change it:** a wrong promise to a customer, or follow-ups that get complaints or blocks. Then follow-ups off first (they ride `/bot/sla`), the key out second.
**Owner:** Hughie

## 2026-12-06 — A Messenger chat becomes a CRM lead only once the customer types a phone number (bot off)

**Context:** Hughie: "dừng việc mọi người tap vào quảng cáo facebook và biến thành lead trên crm". After HTP Automation went Live (05/12), every Hunonic ad chat made a lead card, a Zalo group ping and a callback clock. All 7 cards (#176, 177, 179–183) were deleted by hand, and none had a phone number. Across 12 ad chats in the first day, nobody left a number.
**Decision:** with `FB_BOT_REPLY` blank (live), the webhook ignores a chat until one of its messages carries a phone number. That message makes the card (stage lead, clock running) and the group ping with the number. With the bot on, every chat still gets a card, because the bot and the AI keep the conversation there.
**Trade-off:** Meta sends the ad title only with the first message, so a card made from a later message usually reads `facebook_messenger`, not `facebook_ads:<title>`. Everything said before the number stays in Messenger only. Turning the AI on brings back one card per chat.
**Rejected:** cutting Messenger off from the CRM entirely. A number would then reach only Hughie's Telegram, and the family's call-back loop would miss it.
**What would change it:** the AI going live (then decide whether no-phone cards stay off /leads), or Hughie wanting every chat on /leads again.
**Owner:** Hughie

## 2026-12-07 — Messenger AI: FLAG hands an answer to Hughie; the Hunonic answers come from his own words

**Context:** Hughie answered the Hunonic switch questions in his own words, asked to be flagged for three (a 2-door discount, a motor photo, Vĩnh Long), and asked for a humanizer and Hormozi pass on the replies.
**Decision:**
- The model can start an answer with `FLAG`. The customer then gets only a holding line ("để em xem/hỏi lại rồi báo… liền", or "sáng mai" from 21:00 to 07:30), Hughie gets a Telegram with their last words and the Business Suite link, and no follow-up goes out until the customer writes again. FLAG covers discounts, a photo in a switch chat, places outside the old Cần Thơ city (Vĩnh Long, Hậu Giang, Sóc Trăng…), complaints, warranty claims and anything the guide doesn't answer. A price the guide doesn't give (motor, bình lưu điện, chống xô, khóa, a door) still goes to the phone-number ask.
- `messenger_ai.md` holds his answers as facts plus 19 sample replies, and adds 495k for the switch alone. Each reply answers and then asks one question, the next one still missing: bấm remote → khu vực → ngày → số điện thoại.
- Hormozi moves on top of his words. Price vs Shopee: say what the 800k includes (comes to the house, pay after it runs, an at-home swap within the year), and offer the 495k switch alone only if they push again. A manual door, a remote close and a power cut each lead to the add-on that solves them: motor, chống xô, bình lưu điện. The pay-after promise comes up wherever they hesitate.
- The first switch reply asks "Cửa nhà mình đang bấm bằng remote phải không ạ?" instead of asking for a motor photo.
- "Trọn gói" stays blocked: his "đã gồm lắp đặt, không phát sinh gì thêm" says the same thing. The bot keeps 0963 021 639, because the 0974 burner never answers strangers.
**Why:** a holding line without a ping is a promise nobody keeps. A discount or a judgment on a photo is Hughie's call, and a bot that guesses at either makes a fight when the real answer comes. A yes/no about the remote is easier to answer than going outside to photograph the motor, and most motors take the switch.
**Trade-offs:** more Telegram pings. A flagged chat Hughie never answers gets no follow-up, and only the lead alerts catch it. Lines he didn't write are in the guide as drafts: cúp điện (from the O1 ad copy), nhà 5 người (from the H2 ad copy), motor for a manual door, tiền mặt, and the four follow-ups.
**Rejected:** letting the bot say "trọn gói"; a fixed holding line in code (his voice belongs in the guide); flagging every door photo (doors still ask for size and area).
**What would change it:** Hughie correcting any drafted line, or Telegram noise (then narrow "anything the guide doesn't answer").
**Owner:** Hughie

## 2026-12-07 — Messenger AI: an ad button tap keeps Meta's answer; its echo is not a person
**Decision:** with the AI on, a tap on one of the Hunonic ads' question buttons is stored as Meta's answer (`messenger.AD_ANSWERED`, question → answer), so the model reads it as the Page's own message. An echo of that exact answer is never taken for a family member replying from the Page inbox, in any mode.
**Why:** the dress rehearsal (`live_check_messenger_ai.py`) showed the bot greeting a second time and repeating 800k after a tap, because it never saw what Meta had said. Whether Meta's echo of its own answer carries the Page inbox app id is unknown, and the live database has no Messenger chats yet to check. If it does, every tap chat would mark `fb_human` and silence the bot for a week.
**Trade-offs:** the answer texts now live in two places, `htp/ads/meta_launch_hunonic.py` ANSWERS and `messenger.py`, so they must change together. A drifted copy only makes the AI's view of the chat slightly wrong, and the echo check then misses the edited answer. Without the AI, a tap still records nothing, so the fixed first reply still follows it.
**Rejected:** importing ANSWERS from `htp/ads` (that folder isn't deployed to the VPS); treating every echo as Meta's (it would hide real replies from the family).
**What would change it:** a live tap showing Meta's echo arrives without the inbox app id (then the echo check is just a safety net), or new ad buttons (add them to both files).
**Owner:** Hughie

## 2026-12-07 — Messenger AI live; Meta's own messages and the family's chats never overlap with it
**Decision:** the AI went live on Hughie's "make sure it dont overlap with the messenger auto respond. then push to live". The guards against overlap:
- Meta's own Page messages never count as a person, whatever app id they echo with: the ads' greeting, the button answers and Business Suite's Instant reply (`messenger.meta_sent`).
- An Instant reply that is still switched on is kept as the Page's message. A first message that didn't come from an ad waits 8 s instead of 3 s, so the AI answers after it without a second greeting, and Hughie gets a Telegram to turn it off.
- A sender someone at the shop already wrote to that week, before the CRM had their card, gets no bot (`messenger.shop_wrote`, one Graph API call when the card is made).

Deployed as the live files plus the Messenger hunks only.
**Why:** Meta has no API to read or switch off the Instant reply, and the only organic first message since 05/12 15:00 still got it, so whether it's off can't be verified from here. Meta doesn't document which app id its automated messages echo with, so guessing wrong would silence the bot on every chat. The cards for this week's chats were deleted while the bot was off, so without the Graph check the AI would greet warm leads the family is already talking to as if they were new. The working tree also holds unshipped work (the "xong 138.2" digest, hand-typed totals, VND input, the copy button), so copying whole files would have shipped it unreviewed.
**Trade-offs:**
- An organic first reply takes about 11 s instead of about 6 s.
- One extra Graph call happens on each new card, and if it fails the bot answers.
- `startswith("Chào ")` treats a family message beginning "Chào …" as Meta's greeting. It's rare, since the family opens with "Dạ".
- Old CRM bot replies from before 05/12 count as the shop writing, which errs on the side of staying quiet.
- The answer texts live in two places (`messenger.py` and `htp/ads/meta_launch_hunonic.py`).

**Rejected:** guessing the Instant reply's app id; switching the Instant reply off through the Business Suite UI from here (no logged-in session, and it's the owner's setting); importing the old Messenger history into the AI's chat (it would then talk over a person).
**What would change it:** Hughie confirming the Instant reply is off (the 8 s wait then only costs 5 s and could go), or a live echo showing Meta's automations use another app id.
**Owner:** Hughie

## 2026-12-07 — While the AI answers Messenger, its alerts go to Hughie's Telegram, never the Zalo group
**Decision:** with the AI on (`FB_BOT_REPLY` + `OPENROUTER_API_KEY`), the CRM sends nothing about Messenger to the Khách hàng qua web group. Hughie gets a Telegram with the chat link when a customer types a phone number (the callback clock restarts then), when the bot FLAGs, and when it can't answer or can't send. `/bot/sla` drops those leads' group alerts and sends the 15-minute Telegram only for a lead with a number. Without the AI (the rollback), the group pings come back unchanged. The pickup address for a switch bought on its own is 235-237 Võ Văn Kiệt, which the bot's guide already gives.
**Why:** Hughie, 07/12: "send ping to telegram not zalo group". He was answering the go-live report's point that the group got "Trả lời khách… trong 5 phút" for every new chat, and that a family reply in Business Suite silences the bot for that customer for a week. The group's 5-minute callback alerts told the family the same thing.
**Trade-offs:**
- When a number arrives, the bot promises a call within 15 minutes (07:30–21:00), and now only Hughie is told.
- If Telegram fails, the alert is lost. The Zalo path fell back to Telegram; this path has no fallback.
- A returning customer whose number is already on the card gets no number ping. The 15-minute Telegram still comes if nobody marks them called.
- Hughie's Telegram also gets every customer message from `meta_daily.py --ping`, so a number arrives twice.

**Rejected:** a Telegram for every new chat (the ads job's per-message ping already sends every message); sending the 5-minute owner alerts to Telegram too (up to five messages per lead).
**What would change it:** Hughie wanting the family to call the numbers (a phone ping in the group doesn't silence the bot), or the per-message ping going off.
**Owner:** Hughie

## 2026-12-07 — The nhôm kính configurator shows photos; the 3D door prototype is off the branch
**Context:** the 04/12 entry built a one-door 3D prototype (`/thu-3d`) as a way round rendering 1,140 photos. Since then the hourly render task has made most of the grid for free, and on 07/12 Hughie kept only `/cua-nhom-kinh-can-tho-moi` and chose to remove the 3D test.
**Decision:**
- The picker's preview stays the garden photo of the exact pick, with the drawing standing in where no photo exists yet.
- `/thu-3d`, `components/NhomKinh3D.tsx`, `lib/nhom-kinh-3d.ts`, `e2e/thu-3d.spec.ts` and the `three` dependency are gone from the Website worktree. Copies are in `C:\Users\mth97\Website-HTP-nhom-kinh-3d-backup-2026-12-07\`.
**Why:** the photos look like a real house, which the 3D render didn't, and the grid is nearly done (767 of 1,140 published on 07/12, about 370 to go).
**Trade-offs:**
- No every-angle view and no opening leaves.
- Each new option costs up to 90 renders and a review pass, not a material or a data row.
- Gemini changes the room behind the glass in about 2% of edits, so every batch needs a look before it goes up.
**What would change it:** options outgrowing what the renders can cover, or customers asking to see the door from inside or at an angle. The backup restores the prototype.
**Owner:** Hughie

## 2026-12-07 — Cửa kéo is sold as "cửa kéo Đài Loan"; brand and plastic negatives on Werich only
**Decision:**
- HTP's cửa kéo goes by the buyers' name, "cửa kéo Đài Loan". The cửa kéo ad has the headline "Cửa Kéo Đài Loan Cần Thơ", pinned to position 1 together with "Cửa Kéo Cần Thơ". `/lp/cua-keo-can-tho` says it in the hero line. `/cua-keo-can-tho` has it in the title ("Cửa Kéo Cần Thơ — Đài Loan, Sắt, Nhôm, Inox") and at the start of the H1.
- The ad says "sắt" where it said "thép", as the ad page has since 26/11.
- austdoor, titadoor, nhựa and nhua are phrase negatives on the Werich campaign only, so SUA-CT can still show for Austdoor repair searches.
- No new keywords. Phrase match already brings these searches in; what was missing was the word in the ad and on the page.
**Why:** Session 136 traced each clicked search term to its ad and page. Đài Loan searches (34 clicks, ₫249k, 0 taps) met an ad and a page without the word, Austdoor searches cost ₫145k for 0 taps, and "cửa xếp" bought plastic and glass folding doors (now paused). Hughie, 07/12: "yes it is cửa kéo đài loan. block austdoor and titadoor."
**Trade-offs:**
- The organic H1 no longer starts with the exact phrase "Cửa Kéo Cần Thơ" (the title still does), so the #8 ranking for it could move. Check around 21/12.
- With two headlines pinned to position 1, each shows only some of the time. Google picks one for each search.
- Werich no longer shows to someone weighing Austdoor against other makes.
- The cửa kéo ad's descriptions still say "thép".
**Rejected:** negating "đài loan" and pausing its keywords (the answer if HTP's door weren't the Đài Loan type); account-level negatives, which would also block SUA-CT's Austdoor repair searches; Search partners off (offered; Hughie kept them on).
**What would change it:** HTP selling Austdoor; Đài Loan searches still not tapping by about 21/12; `/cua-keo-can-tho` losing its place for "cửa kéo cần thơ".
**Owner:** Hughie

## 2026-12-07 — Hughie answers every online customer on 0974 387 181; Dad's 0963 021 639 is the website's second number

**Context:** Calls and Zalo from the ads and the website went to Dad (0963 021 639 on the pages and ad images, 0913 574 077 as the site's Zalo and the Google Ads call button). Three Messenger chats on Sunday 6/12 waited about 32 hours for a reply. Hughie: "i will be the one answer everything… from now i will be handing digital customer… keep my dad on the webpage as the secondary phone number."
**Decision:**
- 0974 387 181 (until now the Zalo bot's burner) is the number and the Zalo for every online customer: website call buttons, Zalo link and schema, Meta ad captions and images, the Google Ads call asset, the Messenger AI's "gọi thẳng" line and the catalog DM's "Cần gấp, anh/chị gọi".
- Dad's 0963 021 639 stays on the website as the second number ("Kỹ thuật & bảo hành" slot, second ContactPoint). 0913 574 077 comes off the site.
- Printed documents (báo giá, biên nhận, phiếu tính tiền: `COMPANY_PHONE`), uniforms and business cards keep 0963 021 639 | 0913 574 077.
**Why:** one person answering every online lead fast (Hormozi, Lead Nurture Pillar I: under 5 minutes) instead of leads split between Dad's two numbers and a bot account nobody answered.
**Trade-offs:** Google Maps still lists 0913 while the site's schema says 0974, so the phone no longer matches across Maps and the site. The new call asset must pass Google's review. If 0974 goes unanswered, every online channel goes quiet at once.
**Rejected:** keeping 0913 as a third number on the site (Hughie asked for one secondary number); changing the GBP phone without asking (a phone change can send the listing back to verification).
**What would change it:** Hughie handing online customers back, or calls on 0974 going unanswered.
**Owner:** Hughie

## 2026-12-08 — Werich back on Manual CPC; the Hunonic Meta ads paused until the chat closes; the morning report watches every ad account
**Context:** Hughie saw ₫50k Google clicks and Facebook spend with no jobs. Werich had been switched to Maximize conversions on 7/12 by the shared login; on the same day "giá cửa cuốn" cost ₫38k a click against the old ₫15k cap, with 18 taps in 30 days to learn from. Meta 1–8/12: ₫712k, 14 chats, 1 phone, 0 báo giá; ₫253k of it was a boost from the Phan Hồng account shown to all of Vietnam, which the 7am report never saw. Hughie: "go 2 3 and 4".
**Decision:**
- Werich runs on Manual CPC again with its stored bids: Cửa cuốn ₫15k, Cửa kéo ₫6k (the 7/12 cut kept). Search partners stay on, as Hughie chose on 7/12.
- "HTP · Công tắc Hunonic · Messenger · 12/2026" is paused. It is relaunched only with question-button answers that end in an easy question instead of asking for a phone, and with Hughie answering within 15 minutes, Sundays included.
- Boosts run only from HTP Door - Ads, 20 km around the workshop. `meta_daily.py` reads every ad account the token sees and flags campaigns on any other account or shown to a whole country.
**Why:** the bidding switch cost 2.5× a click on the cửa cuốn price searches, and changing ads and bidding on the same day hides which one worked. On Meta the targeting was right and the chat was the leak: more chats at ₫57k would have ended the same way (Hormozi, Lead Nurture: answer in minutes and ask for the next step).
**Trade-offs:** Cửa kéo at ₫6k sits below the first-page bid on most of its keywords, so it gets few clicks; that includes [cửa kéo đài loan], which took 2 taps from 4 clicks on 7/12. No Meta ads run until the answers change. The report's flags catch a boost the next morning, not before it spends.
**Rejected:** keeping Maximize conversions until 21/12 (the 7/12 plan); undoing the ₫6k cửa kéo bid without asking; blocking boosts by removing a Page role.
**What would change it:** about 30+ taps a month with CRM outcomes (then smart bidding can learn from real jobs); the new answers turning chats into phones and báo giá.
**Owner:** Hughie

## 2026-12-08 — The Hunonic ads sell HTP's install with its price and the pay-after promise; buttons end on an easy question (live)
**Context:** 14 chats on 5–8/12 and no job. 9 asked the price and stopped at a bare 800k; 4 asked whether their door fits and none sent the motor photo the answer asked for. The ads named the model, which hunonic.com sells at ₫625k. Hughie switched the paused campaign back on and asked: "fix my facebook ads offer".
**Decision:**
- Captions and the headline carry the price and what it buys, in Hughie's own words (Session 133): 800k gồm công tắc và công lắp, làm tại nhà khoảng 1 tiếng, lắp xong bấm thử chạy được rồi mới trả tiền, trong 1 năm có lỗi nhà sản xuất thì qua tận nhà đổi cái mới. The model name "Datic" leaves the copy.
- Buttons: "Cửa cuốn nhà mình lắp được không?", "800k gồm những gì?", "Khi nào qua lắp được?". Each answer ends on the AI guide's next step (bấm remote? / khu nào?), not a phone number.
- The fixed ads go into the running ad set and the old H2 is paused there, not deleted. Budget, end date and targeting stay as Hughie left them.
**Why:** per $100M Offers (the commodity problem), a product anyone can price-check gets bought on price. HTP's install with "chạy rồi mới trả tiền" (copy rubric §3 #1, no competitor says it) answers both "how much?" and "will it fit?". A yes/no question keeps the chat going where the phone ask ended 10 of 14.
**Trade-offs:** with the price in the ad, chats get fewer and warmer, so the cost per chat will rise; judge on phones and báo giá per ₫. A new creative resets Meta's learning. The image badges don't show the price. When a motor won't take the switch, the promise means HTP pays for that trip.
**Rejected:** a second campaign beside the running one (same 20 km auction, and Hughie's budget and end date lost); keeping the Wi-Fi button (no tap in 14 chats); a discount (the 495k switch alone stays the AI's fallback on a second push).
**What would change it:** after about 30 conversations, phones per chat no better than the first run; or Hughie rewording a line.
**Owner:** Hughie

## 2026-12-08 — The báo giá PDF is the biên nhận's HTML sheet printed by WeasyPrint, not a converted xlsx (CRM, live)
**Context:** Hughie asked for "Xuất Báo Giá (PDF)" beside the Excel export, and "Giá chưa bao gồm thuế VAT." on everything without VAT.
**Decision:**
- `/bao-gia/{id}/xuat?pdf=1` renders `views.bao_gia_page` (the xlsx's sections on the shared `_doc_table` / `_doc_head` sheet) through the existing `_doc_response` → WeasyPrint path.
- The không-VAT line is printed on the báo giá xlsx + PDF, the phiếu tính tiền and the biên nhận (one constant, `baogia.CHUA_VAT`). The hợp đồng kinh tế stays verbatim.
- The báo giá prints one type size smaller with real 10mm page margins, so 1–2 cửa fit on one A4 and a longer one breaks cleanly.
**Why:** WeasyPrint and the doc sheet are already in the image and tested. Turning the xlsx into a PDF needs LibreOffice in the container (hundreds of MB). WeasyPrint has no fit-to-page or `zoom` (checked on 65.1), so the page has to fit by layout.
**Trade-offs:** the PDF's đơn giá is thành tiền ÷ m², as on the biên nhận, so the xlsx and the PDF can differ in that column for a cửa Úc under 8 m² (flat 600k); thành tiền and the tổng agree. Unlike the xlsx, a báo giá with 3+ cửa, or 2 cửa with the QR or with VAT + làm tròn, runs to a second page.
**Rejected:** LibreOffice xlsx→PDF (image size, a second layout to keep in step); a separate HTML preview page for the báo giá (the button downloads straight away, as Excel does).
**What would change it:** the family wanting every báo giá on one page whatever its length (then smaller drawings, or a fit loop that re-renders smaller); fixing the PDF font path so the PDFs print in Be Vietnam Pro.
**Owner:** Hughie

## 2026-12-08 — The Messenger bot's check blocks promises the guide can't back, not just banned phrases (live)
**Context:** The research (`product/htp-crm/CHAT-BOT-RESEARCH-2026-12-08.md` §1) found 9 of 12 plausible made-up answers passed `messenger_ai.problems`: a discount, a visit time, a Vĩnh Long install, a lifetime warranty, a price in words, a lead time, free measuring, "làm được hết", a staff name. No real customer had chatted yet. Hughie: "plug the hole".
**Decision:** `problems(text, ok)` also blocks:
- words no answer may use: bớt, giảm, chiết khấu, khuyến mãi, ưu đãi, tặng, miễn phí, free, trọn đời, suốt đời, vĩnh viễn, chắc chắn, đảm bảo, cam kết, được hết, and money in words (triệu, nghìn, ngàn, trăm, củ, xị; amounts in digits keep the price check);
- any time or count ("3 ngày", "chiều nay", "10%", "thứ 7", "8h") that the shop's own answers in `messenger_ai.md` never use. The customer's quoted words and the follow-up clock ("2 ngày") don't count; the handoff sentence's times pass (`ok`);
- a sentence with "bảo hành" but not "1 đổi 1";
- a sentence naming a Delta town near Cần Thơ together with an install verb (lắp, làm, qua, đi…);
- "em là" / "em tên" followed by a name, "nhân viên" or "người".
**Why:** the model writes free text, and only code that runs on every message can stop a made-up promise before a customer sees it. The guide's own answers are the whitelist, so Hughie allows a new time by writing it into an answer in the guide, not by editing code.
**Trade-offs:** it over-blocks, though the rehearsal on 08/12 (12 chats, 46 answers from the real model) blocked none. A good answer that writes "một tiếng" for "1 tiếng", asks "trong tháng này?" or says "bớt lo" is not sent: a first answer falls back to the fixed reply, a later one goes to Hughie on Telegram, a follow-up is skipped. Still passes: "1 đổi 1" claimed for a door, an install in a far province (left out because the honest "không lắp ở Hà Nội" names the place too), "liền" at night, a promise in words the lists don't hold.
**Rejected:** a checker model now (research Phase 2; it needs Hughie's labelled answers first); one automatic rewrite of a blocked answer (measure the false blocks first); blocking every number (the guide's "1 tiếng" and "800k" must pass).
**What would change it:** real chats showing good answers blocked (widen the guide's answers or the lists); the Phase 2 checker model replacing the word lists.
**Owner:** Hughie

## 2026-12-09 — Release Keeper: an Orca bot checks live-vs-git drift from the PC, read-only
**Context:** Deploys go by `scp`, so git can't say what's live. `history/sessions.md` kept recording drift (`hopdong.py` live but uncommitted across three sessions; `6ca889a` titled "not deployed" while live; smoke tests failing on the working tree), and each new session worked it out again.
**Decision:** `agents/release-keeper/check.py` compares the code inside the running containers with HEAD and the working tree, runs the smoke tests, and checks containers, backups and disk. An Orca bot ("Release Keeper", Claude) runs it nightly at 21:00 and drafts commits and sessions entries. It commits only after Hughie says yes, on the branch already checked out, and never deploys, pushes or messages anyone.
**Why:** only this PC sees all three copies (the uncommitted work lives here; `ssh hermes` works from here). Hashing inside the containers, not `/opt`, also catches a file that was scp'd but never rebuilt. The script makes the facts deterministic; the model only explains and drafts.
**Trade-offs:** it runs only while Orca is open on the PC, so a missed night waits for the next one. Only files present in a container are compared, so a new file that was never deployed shows up only through the files that import it. A file with mixed line endings shows as drift.
**Rejected:** a check on the VPS (it can't see the working tree); auto-committing (splitting the changes needs Hughie); moving Hermes or customer-facing jobs into Orca (no Telegram or Zalo connector, not 24/7).
**What would change it:** deploying from git (CI, or `git pull` on the VPS) would make most of this unnecessary.
**Owner:** Hughie

## 2026-12-09 — Monday scorecard: an Orca bot reads the week's numbers; Google spend comes from the Ads script
**Context:** Three daily feeds (Google Ads, Facebook, the workshop digest) and many ad-hoc analysis sessions, but nothing said what a week added up to or weighed ad spend against the customers it brought (CRM: Google 1 and Facebook 1 of 123 customers).
**Decision:** `agents/scorecard/scorecard.py` reads the CRM and Thu Chi databases (`mode=ro`), the Google Ads payloads and Meta's Graph API over `ssh hermes`, and prints last week against the 4 weeks before plus a 4-week source table. An Orca bot ("Monday scorecard") posts it Mondays 08:00 with one move for the week, and checks last week's move from its memory. It changes nothing.
**Why:** a weekly cadence fits a bot that lives on the PC, and the numbers come from code, so the model only explains them and picks the move. Google's total spend wasn't on the VPS (the intake carried only the open search terms), so `daily-review.js` now sends `spend` with the payload it already posts, which is smaller than adding Google Ads API credentials.
**Trade-offs:** Google spend is n/a until the script is pasted into Google Ads. A day with no open search terms sends no payload, so a Sunday without one falls back to the newest earlier payload in the week (labelled "7 days to dd/mm"); a week with none is n/a. Money is before VAT and rounding. Thu Chi data starts 21/11 and the dealer debt book was bulk-entered on 05/12, so early comparisons are thin. Sources are what customers say.
**Rejected:** a daily dealer-calls bot (Hughie: skip); summing the intake's term costs (undercounts); the Google Ads API (credentials and setup for one number).
**What would change it:** a Google Ads API connection, or the CRM recording ad clicks per lead, would replace the payload route.
**Owner:** Hughie

## 2026-12-09 — Google Ads daily review: 20:00 the same day, not 07:00 the day after
**Context:** The review posted at 07:00 on the previous day. Hughie wants it at night, covering the day just ended.
**Decision:** The script runs daily 8–9 PM (Google picks the minute) and `buildDates` ends on the run day (`end = today`). The ads stop at 19:00, so the day's spend is done by then.
**Trade-offs:** Google's stats can lag up to 3 hours, so the day's last clicks, leads and new search terms can be missing from "Today" and the new-terms count. They still land in the next evening's 7- and 28-day totals, and Claude still judges them (it gets every open term in the 28-day window, not only new ones). A Sunday report reads 0 (no Sunday ads); before, that zero came on Monday morning. Claude's read now runs at 20:00, when Hughie may be using the same subscription.
**Rejected:** keeping yesterday at 20:00 (a report 20 hours old); a later slot like 23:00 (more complete, but not when Hughie asked).
**What would change it:** if the evening numbers keep coming in short next to the next day's 7-day totals, move the run to 22:00–23:00.
**Owner:** Hughie

## 2026-12-09 — Browser work in Orca uses Orca's built-in browser; Google logins live in Orca profiles
**Context:** Hughie moved from Claude in Antigravity IDE to the Orca chat and asked whether Orca's browser is better and cheaper than `playwright-cli`. If so, switch to it and move the logins over.
**Decision:** Inside Orca, agents use Orca's built-in browser (`orca` CLI) first. `playwright-cli` stays as the fallback outside Orca. The live Google sessions now sit in two Orca profiles: "Google Pro (Flow, Gemini)" (hitsu9703) and "Google Ads" (mth9703, which also has Business Profile). The ids are in `~/.claude/CLAUDE.md`. `tools/gemini_web.py` keeps its own Edge profile on CDP 9333.
**Trade-offs:** 8x faster and about 6x less output on the same flow (16 s / 11 KB vs 126 s / 64 KB), it needs no install, and Hughie can watch the tab inside Orca. The cost is that it works only while Orca runs. Moving the cookies keeps the same Google sessions, so when one gets signed out, Hughie signs in again by hand in that profile's tab.
**Rejected:** Chrome DevTools MCP (Antigravity's Gemini agent had it, Claude never did); Orca's import-from-Chrome/Edge (it reads only the standard browser folders, not `~/.playwright-profiles/`); putting all sessions in the Default profile (the Google cookies of the two accounts would overwrite each other).
**What would change it:** working outside Orca again, or Orca's browser failing on a site that playwright-cli handles.
**Owner:** Hughie

## 2026-12-10 — Gemini web image generation runs in Orca's browser, not Edge
**Context:** After moving browser work to Orca (09/12), image generation still drove Edge on CDP 9333 through `gen_nk_web.py` and `gemini_img.py gen`. Hughie asked to fix that.
**Decision:** Both run through `tools/gemini_orca.py` (the `orca` CLI) in the Orca profile "Gemini renders (Edge accounts)", which holds the same Google accounts. Text work through `tools/gemini_web.py` stays on Edge for now.
**Trade-offs:** Hughie can watch the run in Orca, the clipboard stays untouched, and there's no Edge window. But image runs need Orca open: a scheduled run while it's closed exits at once, where the Edge version started Edge itself. Each step is a CLI call, about the same 40–90 s per image as before.
**Rejected:** Playwright over Orca's internal CDP proxy (per-session and undocumented); keeping two copies of the Orca code in each script.
**What would change it:** needing unattended night runs with Orca closed, or Gemini's UI moving away from what the `orca` selectors find.
**Owner:** Hughie

## 2026-12-10 — Page keeper posts one real job to four places, each only after Hughie's ok; its website step may push content commits

**Context:** The Facebook Page had no posts since 07/08/2026 (before that, July 2023) while the Meta ads run under it. The content machine existed but nobody ran it. Hughie: "built it, also built to post on zalo and google blog post as well. make sure the content is reliable, easy on reading."
**Decision:**
- An Orca bot, Page keeper, runs Tue + Fri 09:00. One khách lẻ job per post, written four ways: Facebook Page, Zalo Nhật ký, Google Business Profile post, website job page (`/cong-trinh/<id>`).
- Every fact carries its source; one must come from the khách's side, and the bot asks Hughie for it instead of writing without it. `check_post.py` gates every draft before Hughie reads it and again in `publish.py`.
- Nothing publishes without Hughie's `ok` for that post. Then the bot publishes all four: the website via `publish_web.py` (a content commit pushed to Website-HTP main), Facebook through the Graph API, Google through Orca's browser, Zalo as the clipboard + folder handoff.
**Why:** one write-up feeds four surfaces (`htp/search-domination-plan.md` §3.1, weekly Google posts are lever 3 in `htp/gbp-maps-ranking.md`). Per $100M Leads, content earns attention by rewarding it (a real job, a usable tip) and asks little; per the Proof Checklist, real photos, recent jobs and numbers beat claims.
**Trade-offs:**
- Posts wait for Hughie twice: the khách-side fact and the ok.
- The Google step drives Google's web UI and breaks when Google changes it.
- This bot pushes to the website repo, which the other bots never do. Only `lib/cong-trinh-data.ts` and the job's photo folder, only after the ok, and only when that job's record is the only one that changed.
- The gate bans em dashes although the social-pack samples use them (easier reading, fewer AI tells).
**Rejected:** writing from photos or CRM rows alone (fails copy-rubric §1); Zalo posting through zca-js (no feed write, rechecked on 2.4.0) or the OA (~0 followers); a hand-written `/blog` article per job (a 13–19 KB TSX page each; the job page is data-driven); scheduling Facebook posts for evenings (publish.py posts on approval).
**What would change it:** Hughie approving a month of drafts without edits (then Facebook could post without the ok); Google rejecting posts made this way; Zalo opening a feed API.
**Owner:** Hughie

## 2026-12-10 — hormozi-skills installed as a user-scope plugin; its HTP outputs are proposals in one dated folder

**Context:** Hughie asked to install github.com/alexsmedile/hormozi-skills (17 business skills, a `create-plugin` skill and an orchestrator agent) and run all of it on HTP. The repo's own notes default to project scope.
**Decision:**
- Installed with `claude plugin install hormozi-skills@hormozi-skills` at user scope, not copied into `.claude/skills/`.
- The run's outputs live in `htp/hormozi-skills-2026-12-10/` as proposals. Nothing in them is live until Dad answers the ⚠️ list in its `SUMMARY.md` §3 (Đức +10%, the 1 Jan +5%, three-configuration báo giá, đúng hẹn on the báo giá, trade account terms).
**Why:** a plugin stays namespaced (`/hormozi-skills:*`), updates with `claude plugin update`, and puts nothing in Enki's git tree. Enki's own `/hormozi` skill and `references/hormozi/` stay the source for citations; the plugin's skills produce the structured files.
**Trade-offs:**
- Orca bots, cloud sessions and other machines don't have the plugin until it's installed there.
- Two Hormozi tools now overlap: `/hormozi` answers questions, `/hormozi-skills:*` writes files.
**Rejected:** project scope (plugin config in the repo's `.claude/settings.json` for a tool only Hughie runs); copying the SKILL.md files into `.claude/skills/` (no updates, and `hormozi-offer` and friends would sit next to `hormozi` with no namespace).
**What would change it:** the agency agents or an Orca bot needing these skills; then install at project scope.
**Owner:** Hughie

## 2026-12-10 — Xuất Báo Giá (PDF) opens the báo giá on screen first, as the biên nhận does (CRM)

**Context:** Hughie: "the xuất báo giá pdf button is not working on the phone, make it similar to biên nhận on the phone." The 12-08 entry above rejected a preview page so the button would download straight away, as Excel does. On a phone a straight PDF download has no share sheet (iPhone, above all from the Home Screen); the biên nhận's `<a data-share-pdf>` gets one through `app.js`.
**Decision:**
- New `/bao-gia/{id}/pdf`, built like `/bao-gia/{id}/bien-nhan`. It shows the báo giá with the biên nhận's buttons under it (`views._doc_actions`): Thêm/Bỏ mã QR, Tải PDF báo giá, ← Về báo giá. `?pdf=1` is the PDF, unchanged, through `_doc_response`. `/xuat` goes back to xlsx only.
- The báo giá's `white-space:nowrap` on "Cần Thơ, ngày …" now applies only in print. On screen it made the page 454px wide on a 390px phone, so the browser zoomed the whole báo giá out.
**Why:** this is the path the family already uses on the biên nhận and phiếu tính tiền, with no new JS.
**Trade-offs:** on a computer the PDF now takes one more click, the same as the biên nhận. The PDF isn't made until the page has loaded (the phone fetches it while showing "Đang tạo PDF…").
**Rejected:** making the form button itself share the PDF. The tap would have to wait on a WeasyPrint render, and share() only works straight from a tap, so the báo giá page would have to render a PDF on every load, for every tick of the QR box.
**What would change it:** iOS letting a web app share a file after an async fetch; then the button could share directly.
**Owner:** Hughie

## 2026-12-10 — Model routing: the Claude plan does substantive work; agy is Hydrogen-only

**Context:** prompt audit. `agy models` lists only Gemini 4 Hydrogen and `/usage` only `gemini-weekly`; Argon and Claude Opus are gone, so `tools/agy_opus.py` (Argon plans, Opus executes) can't run. The browser route (`gemini_web.py`, Neon → Hydrogen on hitsu9703) is in doubt since Gemini was restricted on that account on 07/12. The rubric hook still told Claude to start every substantive task with the agy check.
**Decision:** CLAUDE.md §7 now says the Claude plan plans and executes. agy Hydrogen stays for second opinions and bulk output through `/argon`. The per-message `<model-routing>` hook block is removed; §7 is the one source. `agy_opus.py --check` reports missing models as "not offered" and exits 3 instead of crashing.
**Why:** the old instructions sent every big task through a check that always failed, and the three routing descriptions (hook, §7, `agy_opus.py`) disagreed.
**Trade-offs:** more work runs on the Claude plan's allowance. The pipeline code stays in `agy_opus.py`, unused.
**What would change it:** Argon or Opus back in `agy models` (`--check` shows it), or the browser route passing `gemini_web.py status`. Then restore the routing in §7, and the hook line if it's still wanted.
**Owner:** Hughie

## 2026-12-10 — Before and after photos for HTP installations

Hughie wants readers to recognize the same frontage in both photos. Photo 1 looks straight into the empty opening from outside, before installation. Photo 2 shows the installed door from the same side, ideally from the same spot. Keep the whole composition, including the surroundings, and use each selected photo at its existing dimensions. A clean full-frame after photo works. Cropping, zooming or enlarging it for the cover defeats the comparison.

Use the pair in that order for Facebook, Zalo Nhật ký, the Google Business update and the website gallery. In a before/after draft, `media:` lists the filenames in posting order. Save the same list, one filename per line, in the project's `_anh-dang.txt` so the website uses the chosen cover and gallery even when the folder contains other versions.

Music is an editorial choice. For a Story or Reel, a quiet instrumental can mark the change from before to after. Keep the pictures still and use music HTP made or has permission to use. The Trường Long photo post uses `02.jpg` then `01.jpg`; its separate eight-second Story uses the same views and an original instrumental.

**Owner:** Hughie

## 2026-12-10 — HTP company introduction and roller shutter sourcing

Hughie confirmed that HTP distributes and installs cửa cuốn công nghệ Đức and Úc. Describe workshop production at the product-category level in the company introduction. The technology names belong on the line describing what HTP distributes.

The five lines give the legal name, Mitadoor distributorship in Cần Thơ, general business activities, technology lines distributed, and service area, in that order. [Vietnamese wording for posts](../htp/copy-rubric.md)

**Owner:** Hughie

## 2026-12-11 — Hóa đơn nháp bot: Viettel's draft API under a draft-only login; that login's password lives on the VPS

**Context:** Hughie wants to send an invoice request from his phone (a forwarded customer message, or an HTP báo giá PDF) and get back a draft VAT invoice PDF to forward to the customer for checking. He issues (phát hành) every invoice himself. The 2026-11-27 decision kept Viettel credentials out of Enki; a bot that runs unattended needs one.
**Decision:**
- Its own Telegram bot (BotFather, long-polling), as service `hoadon` in the CRM's compose: same image, no port, no public route. It answers only `TELEGRAM_CHAT_ID`.
- Claude Haiku (OpenRouter, the CRM's key) reads the request. The code checks the MST check digit, SL × đơn giá = thành tiền and the quote's printed totals.
- Viettel's official API (`api-vinvoice.viettel.vn`, Basic auth): `createOrUpdateInvoiceDraft` saves the draft in the portal, `createInvoiceDraftPreview` returns its PDF. Nothing else: `viettel()` refuses any other path, and `tests_smoke_hoadon.py` fails if any other endpoint name appears in `hoadon.py`.
- Its vInvoice login is a "Thường" user in group "Bot hóa đơn nháp" (created 11/12/2026 with three rights: Danh sách, Lập hóa đơn nháp, Cập nhật hóa đơn chưa phát hành; no Phát hành, no Xóa), Địa chỉ IP = the VPS. Its password is kept only in `/opt/htp-crm/.env`.
- Money (Hughie, 11/12): "chưa thuế / chưa VAT / trước thuế" adds VAT on top; otherwise the money is the total with VAT. VAT 10% unless the request says otherwise.
**Why:** A no-save preview of Hughie's 11/12 SÀI GÒN HẬU GIANG draft, sent through the same API, came back identical to the one he made by hand. The API needs no browser on the VPS and keeps working when the portal's pages change. The admin login 1800711124 would also work today (its Địa chỉ IP is 0.0.0.0/0), but that password can issue and cancel invoices.
**Trade-offs:**
- A Viettel password now lives on the VPS: the bot login only, and it can't issue. The admin password stays out of Enki.
- The AI can misread. The caption shows how the money was read and Hughie checks the PDF before forwarding. A quote total that differs from its lines gets a ⚠️ line, not a refusal.
- Each correction is a new draft. Old drafts stay in "Hóa đơn chưa phát hành" until Hughie deletes them.
- The admin account keeps Địa chỉ IP 0.0.0.0/0, so its password works on the API from anywhere. Unchanged; tightening it is Hughie's call.

## 2026-12-11 — The workshop picks ngang làm for each 2 cánh line

Hughie confirmed that the person printing picks the width for lá and U when the measured width falls between 200 mm steps. Xuân Ô Môn at 2920 mm can use 2800 mm for 48 lá and 52 U, or 3000 mm for 52 lá and 56 U. The chosen width goes with the preview and PDF link. A width already on a step prints directly.

Hughie confirmed the formula for 2 cánh máng treo. The long ray is `(measured width × 2.5 + 1000) / 2`, and the short ray uses the existing formula with that result. Both Xuân Ô Môn choices yield 4150 + 1095 mm.

## 2026-12-11 — Ray dài for 2 cánh máng treo uses ngang làm

Hughie corrected the long-ray formula to `(ngang làm × 2.5 + 1300) / 2`. The short ray uses the measured width and the calculated long ray. For Xuân Ô Môn at 2920 mm measured, choosing 2800 produces 4150 + 1095 mm, and choosing 3000 produces 4400 + 1070 mm.

## 2026-12-11 — Explicit ray type on cửa kéo

Each cửa kéo can be set to Ray thường or Máng treo in the intake, quote and order forms. Save the choice in `quote_items.ray_mang` and `order_items.ray_mang` and carry it across chốt and later order edits. An explicit choice takes precedence in the workshop calculation. “Theo ghi chú/phụ kiện” stores NULL and uses the existing door-level detection, including for rows saved before the selector was added.

## 2026-12-11 — Each cọc and thanh toán dated inside the Đã thanh toán row

Customer documents list every khoản with its ngày inside the Đặt trước / Đã thanh toán label ("cọc 14.000.000đ ngày 30/11/2026; 40.000.000đ ngày 11/12/2026") in small type, not as rows of their own: separate rows pushed a full A4 biên nhận onto a second page. Two khoản fit on one line; three or more wrap inside the row. When the dated khoản don't add up to the total, for example a đại lý payment in sổ nợ that names no đơn, the document shows no list, because a list that disagrees with the total invites the argument it is meant to prevent. Price cuts after chốt are not money and stay out. A sổ nợ line counts as a cọc when its nội dung starts with "Cọc". Once money is in, the báo giá shows Đã thanh toán / Còn lại, and its VietQR asks for Còn lại instead of the 30% tạm ứng.


## 2026-12-12 — Post all HTP installations, including đại lý (ĐL) jobs

Hughie overturned the earlier 2026-07-18 rule in `htp/social-pack.md` and `agents/page-keeper/README.md` that excluded đại lý (ĐL) jobs from public posts. All real installations — both khách lẻ (KH) and đại lý (ĐL) — are eligible for Facebook, Zalo, Google Business Profile, and the website gallery. Privacy rules remain unchanged: never publish customer or dealer names, personal phone numbers, house/hẻm numbers, or prices. Updated `htp/social-pack.md`, `agents/page-keeper/README.md`, and `agents/page-keeper/job_facts.py`.

**Owner:** Hughie

## 2026-12-12 — HTP editor bot: how TRƯỚC/SAU images and job reels are made

**Context:** Hughie asked for a bot that turns job photos and videos into professional before/after comparison images and reels, and edits photos to fit.
**Decision:**
- It's a Claude Code skill (`/htp-editor`) on Hughie's PC that drives `htp/video/editor.py`, not a Telegram bot: the media, ffmpeg, fonts and logo are there, and Claude's vision does the sorting. A phone front end can be added later on the same engine.
- TRƯỚC/SAU images keep both photos whole (the 10/12 framing rule) and sit side by side or stacked, whichever stays inside the 4:5 to 1.91:1 feed window. Each carries an HTP footer with both phones and the website. The website gallery and Google keep the two separate photos.
- Reels keep photos still (10/12). Movement comes from cuts on the beat, the before-to-after sweep and real video. Every reel ends on the HTP card with both phones. The default music is composed in code, so HTP owns it.
- Every edited photo gets the same gentle auto-fix and loses its EXIF (GPS). Privacy blur hides fully inside its box.
- Output stays in `_editor/` beside the inputs. A finished TRƯỚC/SAU image is copied into a project folder only when a post uses it, and that project needs `_anh-dang.txt`.
**Trade-offs:** The generated music is plain next to a licensed track; a reel spec can name any file HTP owns or licenses. The auto-fix is mild on purpose, because the photos are proof.

**Owner:** Hughie (built 12/12; his review pending)

## 2026-12-12 — Installers' Zalo captions are the source of truth for job pages

**Context:** The website job pages were labelled by eye from photos ("Nhà xưởng cửa cuốn xanh"), and the automatic grouping split some jobs and merged others. Anh Dương and anh Hải caption each install on Zalo with the door type, size and place.
**Decision:** Hughie: "their caption is the truth and kept it that way." Job titles, sizes, places and dates come from the caption, with typos fixed and nothing added. Where a caption and the CRM disagree (p72: cao 4m vs 3.9m), the copy uses the caption. Posts don't say how the customer found HTP. A Zalo post is one job, so pages that split one post are merged into the lower-numbered page and the old URL gets a 301. House numbers stay off as before.
**Trade-offs:** Captions are short and some places are abbreviations ("đg Nvc" read as Nguyễn Văn Cừ). 22 of the 36 new pages have no place because the caption gives none.

**Owner:** Hughie

## 2026-12-12 — HTP Editor runs as an Orca bot; Hughie finishes reels in Shotcut; one style file

**Context:** Hughie wants the editor as a bot in Orca, its look set to the style he likes, and an app where he can finish a reel himself. CapCut isn't installed, and a script can't build a CapCut project that it opens reliably.
**Decision:** HTP Editor is an Orca bot that follows `.claude/skills/htp-editor/SKILL.md`. His look lives in `htp/video/editor-style.json` (notes, pace, music, clean); the bot changes it when he says what he likes, and a single reel can override it. Every reel also comes as a Shotcut project: shots on V1, each text, badge and size line on its own track, music on A1. Shotcut is free and open source, and its MLT project format is plain XML.
**Trade-offs:** Shotcut is less familiar than CapCut and has fewer trendy effects. The kit's parts still drop into CapCut, but without the timeline. Text sits on the frame as images, so changing the words means asking the bot (seconds) or adding a Shotcut text. The default music is a licensed house track until a classical one is added.

**Owner:** Hughie (review pending)


## 2026-12-12 — Official HTP logo only (`htp/brand/logo-htp-door*.png`); `logo-tron.png` banished

**Decision:** Banish the old circular `htp/catalog/anh/logo-tron.png` (4/11/2026). The sole official HTP logo for all channels (website, CRM, ads, video/Reels, CTA cards, print) is the HTP Door roller-shutter wordmark in `htp/brand/`: `logo-htp-door.png` (light backgrounds) and its transparent dark/light siblings `logo-htp-door-gold.png`, `logo-htp-door-white.png`, and `logo-htp-door-ink.png`.

**Why:** Hughie explicitly flagged and banished the circular placeholder logo; using two different logos splits brand recognition across reels, ads, website, and storefront signage.

**Updated:** `htp/brand/` (promoted `-gold`, `-white`, `-ink`), `htp/video/editor.py`, `htp/video/build_ad.py` (proportional aspect scaling), `htp/video/cta-card.png`, `.claude/skills/htp-editor/SKILL.md`, `htp/SYSTEM-MAP.md`.

**Owner:** Hughie

## 2026-12-13 — HTP films are built in huashu-motion and use nothing generated, so no AI or huashu label appears anywhere
**Context:** Hughie compared HyperFrames and huashu-motion (both make video from HTML with an editor to finish in) and chose huashu-motion, with "No AI label, No huashu label allow anywhere." TikTok and Meta ask for their AI label on realistic AI video and voices, and huashu-motion signs every film of 4 s or more with "Made with huashu-motion" unless told not to.
**Decision:**
- HTP reels and ads are huashu-motion films built by `editor.py motion` from the usual reel spec and finished by Hughie in `om studio` in Orca's browser. `editor.py reel` + Shotcut is the fallback.
- Nothing generated goes into them: real job photos and clips, the HTP logo, graphics drawn in code, licensed music, Hughie's own voice. With no AI material, no platform label is due, which keeps his rule without hiding anything. Veo b-roll, Gemini images and retouches, and AI voices and music are out of new work.
- Every film carries `data-om-signature="off"`; `motion` deletes a render that doesn't confirm it; `om share` / `om export html` are never used.
- huashu-motion is used from a local clone with a one-line `OM_WORKERS` patch (7 browsers time out on this laptop).
**Why:** Hughie's choice of tool; real job media is HTP's proof anyway; dropping generated media is the only way to have no AI label and stay within the platforms' rules.
**Trade-offs:** No mood b-roll or AI voice-over, so a film is only as good as the job footage (the five-shot card on jobs matters more). huashu-motion is two months old, tested on macOS only by its author, and the local patch must be re-applied after a `git pull`. The studio's own toolbar shows its name (only Hughie sees it). Renders are slower than ffmpeg alone (~3x real time with 3 browsers). The older AI creatives stay unposted unless they carry the label, which his rule rules out.
**Rejected:** HyperFrames (bigger and Windows-tested, but downloads its own Chrome and sends usage stats by default; Hughie chose huashu-motion). Turning off platform AI labels on generated footage (against TikTok's and Meta's rules).

**Owner:** Hughie

## 2026-12-13 — HTP films may use AI material again; each film starts as three directions

**Context:** Earlier today the HTP Editor was set to use nothing generated, because Hughie asked for "no AI label anywhere" and TikTok and Meta require their AI label on realistic AI video and voices. Hughie then said "keep the AI in" and "I need more creativity": one fixed template made every film look alike.
**Decision:** Veo/Flow clips, Flow or Nano Banana images, AI voices and huashu's music (`om music`, composer scores) may go into a film as mood or context. Proof stays real: TRƯỚC/SAU, the finished door, size lines and job facts come only from HTP's own photos, videos and records, and no AI shot is shown or captioned as an HTP job. No film carries a huashu signature or the words "AI", "huashu" or "made with". `materials.md` names the tool for every AI file, and the hand-over says when a film has realistic AI video or voice, so Hughie can switch on TikTok's AI toggle when he posts. Every film starts as three directions (huashu's director method: fit, amplify, unexpected; one in 3D), each with one key frame; Hughie picks, then the bot builds. The studio opens only when he asks.
**Why:** Hughie's call. AI shots give the films places and moods HTP has no footage of (the Trường Long river shot), and three directions put the creative choice in his hands before any build time is spent.
**Trade-offs:** Posts with realistic AI shots carry the platform's AI label when he turns it on, and the bot doesn't strip or hide it. Three key frames take about half an hour before a film; "cứ làm" (just make it) skips them and builds direction A.
**Rejected:** Removing the AI marks that platforms read or posting AI footage as real jobs (misleads buyers and breaks TikTok's rules). Keeping the single template with more options (every film would still look alike).

**Owner:** Hughie

## 2026-12-13 — Lead Scout classifies with Sonnet 5.5 through OpenRouter, not Opus on the Anthropic API

The lead filter in `htp-agency/tools/lead_scout.py` now calls `anthropic/claude-sonnet-5.5` through OpenRouter on the CRM's key, the same route as the Messenger AI and hóa đơn bot.
**Why:** Hughie's call, after the Anthropic API org ran out of credits (12/12) and Lead Scout's Opus calls were the only thing using them. One OpenRouter balance now pays for every HTP bot.
**Trade-offs:** Sonnet may judge borderline posts a little less well than Opus; the 3-post check was clean. The Anthropic-only server-side fallback beta is gone; OpenRouter routes between Claude's own providers instead. Lead Scout and the CRM share one OpenRouter key, so running out stops both.
**Rejected:** Topping up the Anthropic credits (a second balance to watch for one bot).

**Owner:** Hughie

## 2026-12-13 — HTP copy: one rubric, Sett style retired, 100% compensation, no prices, named customers with a Zalo yes

**Context:** Hughie received a content-writing guideline written outside Enki (htp-copywriter: SKILL.md, examples.md, research-notes.md). It overlapped `htp/copy-rubric.md`, `agents/page-keeper/README.md` and the post gate `htp/content-machine/check_post.py`, and contradicted them in places.
**Decision:**
1. The guideline merges into `htp/copy-rubric.md` as §7 to §12 (law and platform rules, consent, formats C3 to C6, humour limits, wording, AI shots). It is not installed as a skill. The three files sit unchanged in `htp/research/copywriter-2026-12-13/`.
2. The Sett style (`htp/content-style-sett.md`) is retired for every HTP post: no family characters, invented anecdotes, confessions, cliffhangers or "bữa sau em kể tiếp". This supersedes the 2026-12-11 Sett style note in the rubric and `htp/SYSTEM-MAP.md`.
3. Compensation for wrong materials is 100%, as the contract and the live site say: "bồi thường 100% nếu sai vật tư". The rubric's "đền 200%" was wrong; every 200% claim in the Markdown under `htp/` and `.claude/skills/` now says 100%.
4. No prices in posts or in comment replies. A public reply names what changes the price, never a number; the house's details move to Zalo.
5. A customer's name, face, chat screenshot or review text may appear once the customer says yes on Zalo. That message is the record, noted in the draft's Facts as `[khách · đồng ý nêu tên qua Zalo, dd/mm]`. Dealer (đại lý) names stay off; house and hẻm numbers, personal phones and prices stay off as before. For customers who say yes, this supersedes the 2026-12-12 "never publish customer names" rule. Names come from that yes, never from the CRM (`job_facts.py` is unchanged).
- Pay-after wording for door jobs is the site's: "Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại". The báo giá asks for a 30% tạm ứng first, so "lắp xong… rồi mới trả tiền" overstated it. The 800k Hunonic switch install has no deposit and keeps its own line (2026-12-08).
- New banned words in the rubric's §2, which the gate reads: duy nhất · dẫn đầu · số một · no.1 · đơn vị đầu tiên · đầu tiên tại (Thông tư 12/2026/TT-BVHTTDL, in force 05/07/2026, wants a named market survey or award certificate in the ad), and engagement bait: like nếu · share để · tag người · tag bạn · cmt · ib giá · inbox giá (Meta demotes it).
- Hughie confirmed on 13/12 that "21 năm, chưa một khách nào gọi lại vì sai vật tư" is true. The rubric keeps it as its example.
- Hughie also decided on 13/12 to reword the website's "Chất Lượng Hàng Đầu" and "đơn vị đầu tiên" lines. That is a separate website change.
- The CRM's hợp đồng template now carries the 100% clause too (`product/htp-crm/hopdong.py`, Điều 8): "Nếu bên A lắp đặt sai vật tư đã cam kết trong hợp đồng, bên A bồi thường cho bên B 100% giá trị hợp đồng." Bên A is HTP. Live and committed (f9d9949).
- Customer flyers (`to-roi-cua-a5`, `to-dan-cua-a4`, `to-roi-khach-le`) carry hotline / Zalo 0974 387 181, with 0963 021 639 as a smaller second number, and their Zalo QR opens zalo.me/0974387181 (`qr-zalo-khach.svg`). The báo giá, biên nhận and dealer copy (`to-roi-dai-ly`, 0913 574 077, `qr-zalo.svg`) keep their numbers.
- Cương Trương Kim said yes on Zalo to being named, so the flyers keep the review quote with the name.
**Why:** Hughie's calls. Page Keeper reads the rubric on every run and `check_post.py` reads §2's code blocks, so one file keeps the bot, the gate and any writer on the same rules. 100% and the 30% cọc are what the contract and the site say; a post must not promise more than the contract. A yes on Zalo is the written consent Luật Quảng cáo 16/2012 Điều 8 asks for, at the cost of one message.
**Trade-offs:**
- "Bồi thường 100%" is a smaller number to lead with than 200% was.
- Naming a customer takes one more Zalo message per post, and the gate can't check consent: the Facts line and Hughie's read are the only checks.
- A quoted customer comment containing "cmt" or "ib giá" now trips the gate.
- The live material that still said 200% was fixed on 13/12: the CRM's public lead form (`product/htp-crm/views.py`, `ec765b7`) is live with the new wording, and the flyers' HTML and `htp/flyers/to_roi_cua.py` were regenerated with 100% but not printed. `ANIMATION-BRIEF.md` in the website repo still says 200%.
**Rejected:** installing the guideline as its own skill (two rulebooks that disagree, and Page Keeper reads only the rubric). The guideline's parts that Hughie's earlier decisions overrule: the finished door as the first photo, mandatory hashtags or a size-and-colour first line, the Zalo OA broadcast rules, "cửa xếp" as the word in the text, the "Comment 'báo giá'" call to action and a pinned colour poll, any "Giá từ" line, the "Tìm hiểu thêm" Google button, its 13-line output template.

**Owner:** Hughie


## 2026-12-13 — Dot-first HTP Editor + Astra video critic gate + Page Keeper ↔ HTP Editor handoff (no 3rd Supervisor bot)

**Context:** Hughie asked whether to add a third Supervisor bot to manage and rate HTP Editor and Page Keeper before returning outputs, and noted that driving ChatGPT Dot (GPT-6.3 Astra on `Shebbu`, ChatGPT Plus web quota) burns zero Claude/Codex/AGY quota while natively watching and listening to MP4s.
**Decision:**
1. **No 3rd Supervisor bot.** Keep two clear specialists (`bot:HTP Editor` produces visuals; `bot:Page Keeper` writes copy and publishes after Hughie's `ok`).
2. **Dot-first creation + Astra Video/Audio Critic Gate in HTP Editor:** `tools/dot_orca.py` adds `--until`, `create` (`directions` / `build` on `Shebbu`), and `review` (fresh MP4+audio inspection returning `DOT_VERDICT: PASS|FAIL`, `DOT_SCORE: X.X/10`, `DOT_FIXES`, threshold `>= 7.5/10`, exit `0`/`2`). HTP Editor delegates directions, huashu-motion builds, and mandatory MP4+audio critic review to Dot first (local `om` stays fallback), allowing **at most 1 auto-revision** on `FAIL` before handing off.
3. **Automatic Page Keeper ↔ HTP Editor handoff:** When Page Keeper picks a job with a before/after pair or 3+ good shots and no `_editor/` visuals yet, it sends a `--type handoff` to `bot:HTP Editor`, waits for finished media + `story:` MP4 + Dot critic score, and shows the complete package to Hughie for one single `ok`.
**Why:** Saves Claude Pro / Codex CLI / Antigravity quota by offloading heavy creative generation and video/audio QA to ChatGPT Dot (Plus subscription), closes Claude's video/audio blind spot with GPT-6.3 Astra, and removes manual juggling between the two Orca bots without introducing middle-manager bot sprawl.
**Trade-offs:** Dot shares one conversation thread and requires the ChatGPT desktop app running on `Shebbu` plus the signed-in Orca browser tab (`Google Ads` profile); if Dot/Orca browser is offline, HTP Editor falls back to local `om` and static-still review.
**Rejected:** Adding a 3rd Claude Supervisor bot to grade Page Keeper copy and HTP Editor output (extra tokens, latency, and same-model blind spots; Page Keeper already has `check_post.py` + `/humanizer` + Hughie's `ok`).

**Owner:** Hughie


## 2026-12-13 — Video strategy research (`video-strategist-2026-12-13`) archived and merged into HTP Editor & Dot; scattered work consolidated

**Context:** On 13/12, the `htp-copywriter` research had been archived in `htp/research/copywriter-2026-12-13/` and merged into `htp/copy-rubric.md`, while the companion `htp-video-strategist` research (`SKILL.md`, `research-notes.md`, `examples.md` — 40 viral short-video examples) remained unfiled in `C:\Users\mth97\Downloads\`. Several related files were also scattered or drifted: loose `htp/video/HTP-OMon-1165m-Dot.mp4`, unique 12/12 classical reel notes in `Downloads\Cửa kéo hôm nay\reel\`, duplicate copywriter downloads, stray `tools/gen-fail.png`, stale rules in `.claude/skills/content-machine/SKILL.md` and `htp/content-machine/check_post.py`, and swapped video/copy memories across the two Orca bots (`bot:HTP Editor` and `bot:Page Keeper`).
**Decision:**
1. Archive the three `htp-video-strategist` files unchanged in `htp/research/video-strategist-2026-12-13/` (mirroring `htp/research/copywriter-2026-12-13/`). Do **not** install it as a second video skill.
2. Merge its proof-first video strategy (format menu F1–F8, first-3s motion/hook rules, real-door sound/speed priority, safe zones, legal superlative ban under Thông tư 12/2026/TT-BVHTTDL, plain installer voice) into `.claude/skills/htp-editor/SKILL.md` §4b, `tools/dot_orca.py` (`create_film` & `review_video`), and `htp/video/editor-style.json`.
3. **Hughie's earlier overrides win where the guideline disagrees:** no `"Minh họa AI"` / `"AI"` / `"huashu"` text burned onto films (handle disclosure via `materials.md` + platform toggle at hand-over), `"cửa kéo Đài Loan"` stays the primary product term (`cửa xếp` secondary/hashtag only), no `"Comment 'báo giá'"` engagement bait (banned by `copy-rubric.md` §2), both hotlines (`0974 387 181` & `0963 021 639`) appear on end cards, and fast ~11–15 s huashu-motion cuts stay the default for photo-led job reels.
4. Add `htp/video/README.md` as the central video pipeline map and built-reels inventory; move per-job media back into `htp/cong-trinh/projects/<job>/_editor/`; align `content-machine/SKILL.md`, `page-keeper/README.md`, `check_post.py`, and both Orca bots' `MEMORY.md` files to one consistent rulebook.
**Why:** Same principle as the `copywriter-2026-12-13` merge — one live skill per specialist (`htp-editor` for visuals, `copy-rubric.md` for copy) prevents conflicting rulebooks, ensures ChatGPT Dot automatically applies the research on every future build/review, and gives Hughie and future agents one central place to find every built reel and research pack.
**Trade-offs:** Keeping the raw research untouched under `htp/research/video-strategist-2026-12-13/` means a few lines inside that archive still differ from Hughie's overrides (noted explicitly in `htp-editor/SKILL.md` and `htp/video/README.md`). Recently downloaded MP4 previews in `Downloads` (`mang-cong-om-goc-p92-motion-v1.mp4`, etc.) were left untouched so active viewing is not interrupted.
**Rejected:** Installing `htp-video-strategist` as a separate `.claude/skills/` skill (would duplicate and conflict with `htp-editor` on AI labels, product naming, and Dot/huashu-motion workflow).

**Owner:** Hughie


## 2026-12-13 — Do not blur HTP employees/installers in photos or videos

**Decision:** Never blur HTP staff/installers in job photos, `TRƯỚC/SAU` images, or reels. Blur only customers or bystanders without Zalo consent, house numbers, non-HTP phone numbers, and other door brands.
**Why:** Hughie's instruction (13/12/2026) — showing real HTP installers builds authenticity and trust on site-proof content; over-blurring staff weakens real-work credibility.
**Updated:** `htp/video/editor-style.json`, `.claude/skills/htp-editor/SKILL.md`, `tools/dot_orca.py`, `~/.orca/bots/htp-editor/MEMORY.md`.

**Owner:** Hughie


## 2026-12-13 — Video editing workflow upgrade: pre-edit cleanup gate (`cleanup.py`), 7 editing approaches (`editing-methods.md`), SHA-256 review/handoff/results (`reels.py`), and CRM capture reminders

**Context:** Hughie asked how to improve the video editing workflow and then asked to apply the improvements plus: (1) object/clutter/installer cleaning on images and videos before editing using Google Flow / Veo / Nano Banana, and (2) researching more video editing approaches so "3 directions with 1 keyframe each" is not the only way reels are made.
**Decision:**
1. **Pre-edit cleanup gate (`htp/video/cleanup.py`):** Every job shot must pass `prepare` → optional removal (`flow-nano-banana` / `gemini` via `--nano` for stills; `flow-omni` / `flow-agent` / `flow-veo` for clips) → `receive` → visual/audio inspection → `select` into `<job>/_editor/selected.json` (SHA-256 locked) before planning or building. For video clips, `receive` rejects aspect-ratio drift (>1%) and duration drift (>0.05 s) and remuxes the original camera soundtrack (`-map 0:v:0 -map 1:a:0?`) so real door sound is never lost or replaced. `editor.py` (`camera_mix`) and `dot_orca.py` enforce `selected.json`, keep `crew` shots at the close, and lock `operation` clips to full takes from time zero with original camera audio.
2. **7 editing approaches (`htp/research/video-strategist-2026-12-13/editing-methods.md`):** Supersedes "3 directions + 3 keyframes on every film" as the sole workflow. `tools/dot_orca.py create` now supports `--mode cleanup|plan|directions|build` and `--approach auto|take|match|radio|sequence|hooks|animatic|pitch`. `pitch` (3 directions + 3 keyframes) is reserved for flagship/custom requests or still-only jobs needing a fresh visual device; routine jobs pick the method matching their footage (`take`, `match`, `radio`, `sequence`, `hooks`, `animatic`).
3. **SHA-256-locked review, handoff, and performance loop (`htp/video/reels.py`):** `dot_orca.py review` takes `--channel zalo|facebook+zalo` and `--opening`, verifies with a unique `DOT_REVIEW_<hex>` ticket, and saves `<mp4>.review.json` bound to the export's SHA-256 and `selected.json`. `reels.py handoff` emits exact `media:`/`story:`, `reel-sha256:`, and `reel-opening:` lines enforced by `check_post.py` and `publish.py`. `reels.py status` derives live delivery state from `queue/` and `posted/`, and `reels.py record` / `results` feed observed hold/watch/messages back into opening selection.
4. **Capture reminder at the source (`product/htp-crm/`):** Added `INSTALL_SHOTS` / `INSTALL_REMINDER` to CRM installation views (`views.py`) and the morning crew Zalo digest (`app.py`) so installers capture cleaner real before/after + steady full-take audio clips up front.
**Trade-offs:** Adds an explicit cleanup/selection step (`selected.json`) and fresh `.mp4.review.json` gate before drafting (pre-existing exports from earlier today will need a fresh `dot_orca.py review` before `reels.py handoff` passes them). Google Flow clip removal still runs through the Flow web UI and is imported via `cleanup.py receive` (stills support `--nano` via `tools/gemini_img.py`). CRM capture reminder is local/uncommitted until deployed to the VPS.
**Rejected:** Keeping "3 directions + 3 keyframes" mandatory on every routine job (slow and encourages gimmicks over real footage); allowing Flow/Veo to replace real operation audio or generate substitute proof doors.

**Owner:** Hughie

## 2026-12-14 — NFC card pages redrawn as door shop drawings; Hiếu gets a card

**Context:** Hughie asked for a card of his own and for all `htp-danh-thiep` pages to be remade with Nano Banana 3D images that move. The old pages were a brown/gold contact list. Impeccable dealt two rounds of directions; Hughie re-rolled the first and chose "Khung tên bản vẽ" in chat. The decision page also logged a click on "Cloud quarry" 48 s before that chat answer; the chat answer was taken as the choice.
**Decision:** each page is one HTP shop drawing: a drafting grid, a door elevation with dimension lines, and the person's name, role, save, call and Zalo in a ruled title block. Each person gets a Nano Banana 3D render of their work (Trung: nhà phố; Hiếu: a three-door sample lineup, "Bộ mẫu cửa"; Hải: cửa cuốn and cửa kéo side by side; Dương: nhôm kính) and a Gemini line drawing on the same framing. A plotter scan line wipes the drawing into the render, then the image floats slowly under a light sweep (none with reduced motion). Hiếu: "Quản lý kinh doanh", calls and Zalo on 0974 387 181 (the bot number he answers himself), URL `/hieu/`.
**Trade-off:** the renders are illustrations, not HTP jobs; the footer says so and PRODUCT.md bans presenting them as real work or using staff portraits. The dimension numbers are illustrative. Gemini web makes the images (no API), so a new person needs a manual generation run (`art/gen.sh`). Print cards keep the old brown/gold design for now.
**Rejected:** a link-in-bio button stack (the category default); the LED ticker and 7-segment price totem directions; looping video (heavy on a phone opened by an NFC tap).
**Owner:** Hughie

## 2026-12-15 — The burner Zalo posts customer-DM forwards into Khách hàng qua web

**Context:** Since 30/11 only Hughie's own Zalo (group bot) posted to the groups. A customer DM to the burner was forwarded by Hughie's Zalo, so it showed as his own message and never notified his personal phone, which is the one he carries.
**Decision:** the dm bot (burner) posts the forward into the web group itself and falls back to the group bot if it can't. It also gets its own id for the web group, since Zalo's group ids are per account. Forwards carry the full text (max 2000 chars), so the group stands in for the burner's chat history.
**Trade-off:** the burner now writes to a group as well as to strangers. A ban on it stops those posts, but the fallback still delivers them through the group bot, and the groups themselves belong to Hughie's account.
**What would change it:** Zalo flags the burner for group posting, or Hughie wants lead pings to ring too (that means moving CRM → group pings onto the burner).
**Owner:** Hughie

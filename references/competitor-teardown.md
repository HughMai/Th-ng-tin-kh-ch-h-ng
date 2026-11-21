# AI Service Operator Teardown

Seven operators in the AI automation service space, broken down across structure, pricing, outreach, and workflow build. Picked for direct relevance to a solo operator selling speed-to-lead into dental/med spa/real estate.

The seven:

| # | Operator | Why study them |
|---|---|---|
| 1 | **Liam Ottley / Morningside AI** | Canonical AAA playbook. Audit-first model. |
| 2 | **Nick Saraev** | $400k/mo solo with cold email + Upwork. n8n-heavy. |
| 3 | **Nate Herk / Uppit AI** | Solo → $1M/yr on $5–20k retainers. 3Ms framework. |
| 4 | **Smith.ai** | Productized speed-to-lead. Direct ceiling on what you sell. |
| 5 | **Stammer.ai** | White-label engine. The "don't build from scratch" lever. |
| 6 | **Leadmate** (getleadmate.com.au) | AI speed-to-lead SaaS, already shipping. Your direct product competitor. |
| 7 | **Lead Mate** (leadmate.io) | Old-school cold-email agency. The "before" your product disrupts. |

Entries 6 and 7 share a name by coincidence — unrelated companies, opposite models. Studied together they're a clean contrast: the AI product vs. the human agency it makes obsolete.

---

## 1. Liam Ottley — Morningside AI (UK → Dubai)

**Structure**
- 3-phase service ladder: **Audit → Build → Retainer**.
- Phase 1 audit is the wedge: discovery interviews → process mapping → opportunity report.
- Phase 2 build uses low-code (Voiceflow, n8n, Make) — chatbots, lead nurture, internal AI assistants.
- Phase 3 is the ongoing strategic partner relationship. Retainer + change requests.

**Pricing**
- Entry audits productized at **$10k** (his teaching benchmark).
- Mid-market: **$60k four-week audit** → leads to **$250k build** engagement.
- Enterprise: **$100k minimum** retainer.
- His own AAA Accelerator course: **$5k–$7.15k** (you don't need this — he gives away the playbook free on YouTube).

**Outreach**
- **Content moat**: YouTube + free Skool community (AAA Hub, 280k+ members). Content is the lead magnet.
- Audit framework itself is an outbound asset — frame a free "AI opportunity audit" call instead of "let me sell you a bot."
- Inbound-heavy. Not a cold email guy.

**Workflow build stack**
- Voiceflow for chatbots
- Make/n8n for automation
- OpenAI Assistants / custom GPTs for knowledge work
- Airtable for client-facing dashboards

**Copy these moves:** the audit-first ladder, the framing ("opportunity audit" not "AI consultant"), the free Skool community as lead source.

---

## 2. Nick Saraev — Solo Operator, n8n Power-User

**Structure**
- Two products: **fixed-fee automations** ($1.5k–$10k each) + **Maker School community** ($184/mo).
- No long delivery cycles. Sells the workflow, builds it, ships it, moves on.
- 90% margins because there's no team — just him and the AI.

**Pricing**
- Specific automations: **$1.5k–$5k** fixed.
- Higher complexity (multi-step lead-gen systems, custom integrations): **$5k–$10k**.
- Hits $400k/mo on volume of small deals, not whales.

**Outreach**
- **Two channels:** Upwork + AI-personalized cold email at volume.
- Cold email uses AI to generate per-lead personalization on thousands of contacts.
- Hook: specific automation that solves one named pain (e.g., "I'll build you a lead-scoring agent that ranks every inbound by fit").
- Upwork = warm intent, low CAC for a starter pipeline.

**Workflow build stack**
- **n8n** as the primary engine
- OpenAI / Claude API for the LLM calls
- Apify or Phantombuster for scraping
- Clay-style data enrichment for cold email targeting

**Copy these moves:** AI-personalized cold email playbook, productized fixed-fee menu, Upwork as a warm-start channel for first 5 clients.

---

## 3. Nate Herk — Uppit AI (3Ms framework — already in your repo)

**Structure**
- Sells **monthly retainers, not one-shots**. $5k–$20k/mo per client.
- 5-step build process: Foundations → Process Mapping → Workflow vs Agent decision → Build & Validate → Ship.
- Education brand (AI Automation Society) doubles as lead pipeline.

**Pricing**
- Retainers: **$5k–$20k/mo**.
- AAS+ community: **$99/mo**.
- Hit $1M/yr solo with this model.

**Outreach**
- YouTube as the top-of-funnel.
- Community → consult call → retainer.
- 3Ms framework is the diagnostic he uses on calls — same one you have in `references/3ms-framework.md`.

**Workflow build stack**
- n8n (primary)
- Custom GPTs + Assistants API
- 100+ prebuilt templates as the delivery accelerant — he doesn't build from zero, ever.

**Copy these moves:** retainer pricing over one-shot, build a template library so each new client is 70% pre-built, use the 3Ms as a sales diagnostic on discovery calls.

---

## 4. Smith.ai — Productized AI Receptionist (your direct ceiling)

**Why this matters:** Smith.ai is the well-funded SaaS version of what you're building. Their pricing is the ceiling for what an SMB will pay for a speed-to-lead solution before they expect a polished, multi-channel product.

**Structure**
- Pure SaaS subscription, no custom build.
- Two tiers of service: AI-only receptionist and hybrid AI + live human.
- Integrations with CRMs (HubSpot, Salesforce, Clio) and Zapier.

**Pricing**
- **AI Receptionist:** $95/mo entry, $255/mo for 30 calls, then $2.10–$2.40/call over volume.
- **Live human receptionist:** $292.50/mo per user.
- No setup fee. No contract. 30-day money-back.

**Outreach**
- SEO + paid search on "virtual receptionist" / "AI receptionist for [niche]".
- Comparison-page SEO (they show up on every "X vs Y" article).
- They don't cold email — they let intent come to them.

**Workflow build stack**
- Proprietary, but core stack is: voice AI (likely Vapi or Retell tier) + CRM webhooks + Zapier for handoff.

**Copy these moves:** pricing anchored to call volume (not "build cost"), no-contract / money-back to remove friction, integration-first pitch (it goes INTO their CRM, doesn't replace it).

**What you do differently (your wedge):** Smith.ai is generalist. You go vertical — dental-specific or med-spa-specific, with the language, integrations (Dentrix, Eaglesoft), and follow-up sequences pre-built for that niche.

---

## 5. Stammer.ai — White-Label Engine

**Why this matters:** Don't build the chatbot. Resell it under your brand. Stammer is one of several engines (others: Voiceflow, Chatbase, Botpress) you can white-label.

**Structure**
- Platform sells to agencies; agency sells to end clients.
- You get sub-accounts under your brand, your client never sees Stammer.
- Wallet-based usage billing — you mark up the underlying LLM cost.

**Pricing (your cost as the agency)**
- **Startup:** $97/mo (5 agents, 5 sub-accounts)
- **Agency:** $297/mo (30 agents, 30 sub-accounts)
- **Full SaaS Mode:** $497/mo (unlimited)

**Pricing (what you charge clients)**
- Setup fee: **$500–$2,000** one-time per agent
- Monthly: **$300–$500/mo per agent**
- Usage markup: **3–5x** the underlying LLM cost

**Economics example (their own pitch):** $499/mo client × 20 clients = $9,980/mo at ~$12/mo platform cost = **~$9,740/mo margin**.

**Outreach**
- Stammer doesn't do your outreach — that's still on you.
- But the speed-to-launch means you can pitch + deliver in days, not weeks.

**Copy these moves:** start on a white-label engine for v1 to get a client live in a week, build custom only when a client's needs justify it. Use the platform margin to fund your cold email tooling.

---

## 6. Leadmate — getleadmate.com.au (AI Speed-to-Lead SaaS — your direct product competitor)

**Why this matters:** This is the closest thing to your product idea already shipping in the wild — an AI speed-to-lead SaaS, live and self-serve. Different vertical (Australian tradies), identical core mechanic: instant reply → qualify → quote → book, 24/7. Study it as the product you're racing.

**Structure**
- Pure self-serve SaaS. No custom build, no onboarding calls — "setup in 5 minutes," visual builder, no coding.
- Vertical-locked: "AI Lead Management for Australian Tradies." Not "for SMBs."
- Industry templates (Flooring, Landscaping, HVAC) — pre-built agents so a client launches from a proven setup, then customises FAQs/pricing.
- Company: Leadmate Pty Ltd. ~6 months old (legal docs dated Dec 2024, © 2026). No testimonials or customer logos yet — the impressive on-site stats are illustrative mockups.

**Pricing** (public, transparent, two tiers — likely AUD, ≈ $95–$160 USD)
- **Pro — $149/mo:** 1 AI agent, 1,000 conversations/mo, 5,000 contacts, 1 Facebook page. "Perfect for solo tradies."
- **Business — $249/mo:** unlimited agents / conversations / contacts, priority support. Flagged "Most Popular."
- 14-day free trial (full access), $0 today, cancel anytime, no contract, no setup fee. No enterprise tier.

**Outreach**
- Product-led / self-serve. The marketing site is built to convert cold traffic straight to a free trial.
- No cold email, no audit funnel — the 14-day trial *is* the sales process.

**Workflow build stack**
- OpenAI for conversation; embeddings-based training ("upload FAQs or CSV, click Train").
- Supabase (DB + auth, row-level security), Stripe (billing), Meta (messaging).
- Channels: Facebook Messenger live; Instagram DM, WhatsApp, website chat "coming soon." Google Calendar + Gmail for booking and email.

**Copy these moves:** vertical-locked positioning, per-vertical templates as the onboarding accelerant, transparent two-tier pricing, the free trial as the entire funnel.

**What you do differently (your wedge):** They're Messenger-first and have zero proof after ~6 months. For dental/med spa the channels that convert are SMS + missed-call-text-back + web chat — exactly where they're weak. Land one local client, capture one real before/after stat, and you out-credential them immediately.

---

## 7. Lead Mate — leadmate.io (Old-School B2B Lead-Gen Agency — the contrast)

**Why this matters:** Same name, opposite model — and a useful "before" picture. This is the human, non-AI version of the speed-to-lead promise. It shows exactly what your AI product disrupts.

**Structure**
- Done-for-you outbound agency. Their team prospects, your team takes the meetings — "we prospect so you can sell."
- 3-step service: define Ideal Client Profile → personalise messages → deliver leads to the client's inbox.
- White-labelled cold email sent on the client's behalf (the prospect thinks it came straight from the client).
- Distributed human team (Melbourne, Lausanne, Barcelona, Paris + campaign managers in Ukraine/Morocco). Lead-gen agency since 2019.

**Pricing**
- Not published — "ask us for package and pricing options."
- Three tiers by lead volume: **Hunter** (15+ leads/mo), **Farmer** (30+/mo), and a third (~50+/mo).
- No subscription, no lock-in contract, 1-month minimum.
- Risk-reversal guarantee: miss the lead count and they keep working at no further cost until they hit it.

**Outreach**
- White-labelled cold email at volume, plus a referral program (€150 Amazon gift card per referral).
- Their own site is the lead capture — everything routes to "Schedule My Consultation."

**Workflow build stack**
- Human-run. No AI. Manual prospecting + cold-email tooling + a dedicated campaign manager per client.

**Copy these moves:** the risk-reversal guarantee ("we deliver X or keep working free") and white-labelled outreach — both translate directly to an AI offer.

**What this proves for you:** the site is visibly aging — WordPress 5.4, © 2022, blog dead since 2020, the default "Hello world" post still live. A manual cold-email agency can't match an AI agent on speed, cost, or 24/7 coverage. That gap is the entire reason your product exists.

---

# Cross-Cutting Patterns

What all five do (or what the survivors do):

1. **Niche before you scale.** Liam, Nick, Nate all preach this. Smith.ai is the exception — they have funding. You don't.
2. **Audit / discovery is the front door, not a build proposal.** Always.
3. **Retainer > one-shot.** Nick is the exception and he's working harder than Nate for similar revenue.
4. **n8n is the de facto build layer** for AAA-style operators. Not Zapier (too limited), not custom code (too slow).
5. **AI-personalized cold email + content** is the two-channel default. YouTube/Skool for inbound. Cold email for outbound.
6. **White-label the commodity layer.** Chatbots are commodities now. Voice receptionists are getting there. Don't build what you can rent.
7. **Productize the deliverable, not the time.** Nobody sells hours. Everyone sells a named outcome.

---

# What to Copy First — Ranked by Leverage for Your Speed-to-Lead Demo

Top of list = highest ROI for the next 30 days.

| # | Move | Time | Source |
|---|---|---|---|
| 1 | **Pick one vertical and freeze it.** Dental OR med spa OR real estate. Don't sell to "SMBs." | 1 hr (a decision) | Liam, Nate |
| 2 | **Build the speed-to-lead demo on n8n** with a template you can clone per client. | 1 week | Nate |
| 3 | **Productize the offer:** $X setup + $Y/mo retainer. Anchor monthly to call/lead volume like Smith.ai does. | 2 hr | Smith.ai |
| 4 | **Frame outbound as a free "AI opportunity audit,"** not "let me sell you a bot." | 1 hr (a script) | Liam |
| 5 | **AI-personalized cold email** to 200 niched prospects/week. One pain, one offer, one CTA. | 1 week setup, ongoing | Nick |
| 6 | **Start a public build log** (YouTube short or LinkedIn). Content is the moat once cold email saturates. | Ongoing | Liam, Nate |
| 7 | **For client #1 only:** consider white-labeling the chatbot/receptionist layer (Stammer or similar) to ship in days. Build custom from client #3. | 1 day | Stammer |

---

# Pricing Anchors for Your Niches

Cross-referenced from the research:

- **Dental:** $2k–$5k/mo retainers are the sweet spot. CAC for a new patient is $200–$400, but reactivating a lapsed patient via automation is $15–$40. That's your ROI story.
- **Med spa:** similar economics, slightly higher AOV per booking — supports $3k–$7k/mo retainers.
- **Real estate:** lead follow-up automation has "undeniable" ROI per the niche reviews. Pricing is more variable — agents will pay $500–$2k/mo per agent, brokerages $5k–$15k/mo.

Starter offer to test: **$2,000 setup + $1,500/mo retainer**, 30-day money-back. Below Smith.ai's enterprise tier, above Stammer's reseller commodity tier. Profitable on a white-labeled v1.

---

# Sources

- [AAA Accelerator (Liam Ottley)](https://www.aaaaccelerator.com/)
- [Liam Ottley personal site](https://www.liamottley.com/)
- [3 Phases of an AI Agency — Triad Digital](https://triadng.com/beyond-automation-the-3-phases-of-an-ai-agency-insights-from-liam-ottley/)
- [Nick Saraev](https://nicksaraev.com/)
- [Nick Saraev — 5 More Automations You Can Sell Today](https://nicksaraev.com/5-more-automations-you-can-sell-today-for-1-500-or-10-000/)
- [Maker School review](https://communityhunter.com/reviews/maker-school-nick-saraev/)
- [Nate Herk personal site](https://www.nateherk.com/)
- [AI Automation Society Plus review](https://ippei.com/ai-automation-society-plus/)
- [Smith.ai AI Receptionist pricing](https://smith.ai/pricing/ai-receptionist)
- [Smith.ai full receptionist pricing](https://smith.ai/pricing/receptionists)
- [Stammer.ai pricing](https://stammer.ai/pricing)
- [Stammer.ai white-label SaaS](https://stammer.ai/white-label-SaaS)
- [Leadmate — getleadmate.com.au (pricing)](https://www.getleadmate.com.au/#pricing)
- [Lead Mate — leadmate.io](https://leadmate.io/en/)
- [Best AI Automation Agency Niches 2026](https://outlierkit.com/resources/ai-automation-agency-niches/)
- [Dental & MedSpa Automation Tools 2026](https://ustechautomations.com/resources/blog/best-marketing-automation-software-dental-medspa-2026)

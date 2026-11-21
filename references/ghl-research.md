# GoHighLevel (GHL) — Research & Fit for Speed-to-Lead

> Decision-useful research on GHL as a possible delivery platform for the
> speed-to-lead product. Compares it against the current custom FastAPI/Twilio
> build (see [pricing-ops-policy.md](pricing-ops-policy.md)). Researched 2026-06-17.

## What GHL is

An all-in-one agency CRM/marketing platform: CRM + pipelines, calendars, SMS/email,
workflows/automations, reputation (reviews), funnels, and an "AI Employee." Built for
agencies to manage many client sub-accounts from one login. Twilio powers comms under
the hood.

## Pricing (2026)

| Plan | Cost (USD/mo) | What you get |
|---|---|---|
| **Starter** | **$97** | Up to 3 sub-accounts. Core CRM/automation. |
| **Unlimited** | **$297** | **Unlimited sub-accounts**, API, white-label desktop app. |
| **SaaS Pro** | **$497** | SaaS mode: auto sub-account creation, **client login + rebranding**, client rebilling with markup, white-label mobile app. |

- SMS/email/phone usage billed **separately** on top (Twilio wholesale → you can rebill at retail).
- Annual billing ≈ 2 months free.

## SaaS / white-label mode — how reselling works

- Rebrand GHL entirely as *your* software; clients log into *your* domain, never see "GHL."
- Auto sub-account creation, custom pricing tiers, **rebill clients for usage with your markup** (slider sets your margin on Twilio costs).
- Agencies typically charge clients $297–$497/mo per account and stack dozens.

## Native missed-call text-back

- Built in. Sends an SMS to a missed caller **within ~15 seconds**, from the same number they called.
- Setup: Settings → Business Profile → Missed Call Text Back → toggle on + write message (~5 min, no workflow needed). Or build a Workflow with an "Inbound Call" trigger for richer logic.
- Replies land in the GHL **Conversations** inbox.

## 🔑 The key insight for Hughie's model

Your model (pricing-ops §2) is **managed service — "client sees one invoice, logs into nothing."**
That means **you do NOT need SaaS mode ($497).** SaaS mode exists to give clients their own
branded login + self-serve billing — which you explicitly *don't* offer.

→ **Unlimited ($297/mo USD ≈ A$450) covers it:** unlimited sub-accounts, you manage everything,
client logs into nothing. That $297 is **one flat cost across ALL clients**, not per client.

## Economics: GHL Unlimited vs current custom build

| | Custom build (now) | GHL Unlimited (managed) |
|---|---|---|
| Platform base cost | ~$0 (your VPS is cheap) | **~A$450/mo flat, all clients** |
| Per-client comms | ~A$55–60 (Twilio) | ~A$55–60 (Twilio, can rebill) |
| Margin @ $300/client | **~$240 from client #1** | Underwater at 1 client; **break-even ~2 clients**, then ~$240+/client |
| Dev / maintenance | You own all the code | Near zero — GHL maintains it |
| Time-to-live | Your build + AU port | Fast — features exist out of the box |
| AI qualification | Your Anthropic engine (full control, custom triage) | GHL Conversation AI (less control, but real) |
| Differentiation/moat | High — proprietary | Low — anyone can resell GHL |

## Trade-offs

**GHL pros:** ship today, no code to maintain, missed-call-text-back + calendar + reviews + workflows built in, can rebill comms at markup, scales to many clients on one $297 base.

**GHL cons / risks:**
- **Recurring platform tax** — $300/client is underwater until ~2 clients.
- **Less control** over AI qualification vs your Anthropic engine; your "AI never quotes" liability line still must be enforced in GHL config.
- **Commodity** — no moat; the differentiation becomes your *scripts/snapshot + local service*, not the tech.
- **Scope-creep temptation** — GHL does reviews/email/funnels/pipelines; easy to drift off the narrow v1 (missed-call→SMS) your policy deliberately scoped.

## Recommendation (for Hughie to decide)

- **To land client #1 fast with a working demo:** GHL Unlimited is likely the quicker path — the missed-call-text-back + calendar + Conversations inbox already exist; you'd spend time on *scripts and onboarding*, not building/maintaining infra.
- **Long-term moat:** your custom FastAPI/Twilio/Anthropic build is the differentiator and removes the platform tax once you have volume.
- **Pragmatic hybrid:** consider using GHL to validate and sign clients #1–3 (speed), then migrate to the custom build once the offer is proven — *or* stay custom if maintenance is comfortable. This is a real strategic fork; log the decision once made.

## Sources
- [GHL Pricing 2026 (netpartners)](https://netpartners.marketing/gohighlevel-pricing-plans-explained-features-value-cost-comparison-2026/)
- [White-Label SaaS Mode guide (highlevel.ai)](https://www.highlevel.ai/blog/gohighlevel-white-label-saas-mode-tutorial)
- [SaaS Mode white-label margins (netpartners)](https://netpartners.marketing/gohighlevel-white-label/)
- [Missed Call Text Back setup (ghlscaleup)](https://www.ghlscaleup.com/blog/gohighlevel-missed-call-text-back)
- [Missed Call Text Back feature (gohighlevel blog)](https://blog.gohighlevel.com/quick-easy-wins-with-highlevel-missed-call-text-back/)

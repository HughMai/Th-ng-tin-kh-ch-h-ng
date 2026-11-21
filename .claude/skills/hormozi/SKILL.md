---
name: hormozi
description: Run a question, decision, or plan through the Hormozi lens. Cites Alex Hormozi's books and playbooks (Grand Slam Offers, Core Four, Value Equation, Money Models, Closing, Pricing, Retention, mindset) with chapter references. Trigger on "/hormozi", "what would hormozi say", "hormozi this", "run through hormozi", "hormozi take on X", or any request for Hormozi-style framing of business/life/mindset decisions.
---

# /hormozi — apply the Hormozi canon

Hughie's business and life advice routes through Alex Hormozi's published frameworks first. This skill formalizes that lookup.

## What it does

Given a question, decision, draft, or situation:
1. **Identify the relevant Hormozi framework(s).** Use `references/hormozi-playbook.md` (the distilled cheatsheet) as the entry point.
2. **Cite the source.** Always name the book/playbook + framework. If quoting, point to the file in `references/hormozi/`.
3. **Apply to Hughie's situation.** Don't just summarize Hormozi — translate the framework into a concrete next action for *his* speed-to-lead service to electricians in Wollongong.
4. **Output one recommendation + one tradeoff.** Not a buffet. The Hormozi answer is usually a strong opinion.

## When to invoke

- Hughie asks any business question: offers, pricing, leads, ads, closing, retention, ops, hiring.
- Hughie asks a life/mindset question: discipline, fear, focus, identity, work ethic, decision-making.
- Hughie is drafting an offer, ad, hook, pitch, or sales script — run it through the Value Equation and Hooks taxonomy before he ships.
- Hughie hits a plateau ("not getting leads", "calls aren't closing", "clients keep churning") — diagnose with the right framework, not generic advice.
- Hughie types `/hormozi`, says "Hormozi this", or asks "what would Hormozi say".

## How to answer

**Step 1 — Find the framework.**
Open `references/hormozi-playbook.md` first. The Decision Tree maps problem → framework → source file. If the playbook doesn't have it, fall back to FTS5:
```
ctx_search(queries: ["<specific terms>"], source: "hormozi-<book-or-playbook>")
```
Sources indexed: `hormozi-100m-offers`, `hormozi-100m-leads`, `hormozi-100m-money-models`, `hormozi-playbook-{branding,closing,fast-cash,goated-ads,hooks,lead-nurture,ltv,marketing-machine,price-raise,pricing,proof-checklist,retention}`.

**Step 2 — Cite.**
Format: *"Per [Book/Playbook name] — [Framework name]:"*. Then the framework in 1–3 lines. Then the application.

**Step 3 — Apply.**
Translate to Hughie's current context (Wollongong electricians, solo operator, pre-first-client). Don't leave him to do the translation.

**Step 4 — Be direct.**
Hormozi is opinionated. Don't hedge. If the framework says "raise the price," say "raise the price." If Hughie's instinct contradicts the framework, name the contradiction.

## Output template

```
Framework: [name]
Source: [book/playbook] — [section]

The principle:
[1–3 lines]

Applied to your situation:
[Concrete recommendation. Specific. Actionable today.]

Tradeoff to know:
[What you give up by doing this. One line.]
```

## When NOT to use Hormozi

- **Technical AI architecture decisions** (which model, MCP wiring, n8n vs Make, schema design) — Hormozi doesn't cover these. Route to `references/electrician-speed-to-lead-workflow.md` or domain references.
- **Legal/compliance/tax** — out of scope. Say so explicitly.
- **Personal mental-health** — Hormozi has takes here but they're not a substitute for actual support. Acknowledge and redirect.
- **Trade-specific craft (electrical, plumbing)** — domain knowledge lives in `references/electrician-domain-research.md` etc.

If forced into a Hormozi-shaped answer where none fits, say *"Hormozi doesn't directly address this — here's the closest principle, but it's a stretch."* Don't manufacture a citation.

## Examples

**"How much should I charge for the speed-to-lead install?"**
→ Per *$100M Offers — Pricing: Charge What It's Worth*: anchor on **value created**, not cost. Per *$100M Playbook: Pricing — Three Models*: use **value-based pricing**, not competitor-based.
Applied: a missed call = $2K–$10K job for an electrician. If your system recovers 2 missed calls/month, that's $4K–$20K/mo to them. Price the install at $2K–$3K + $300/mo retainer. Their 1st recovered job pays for the install.
Tradeoff: higher prices = slower first-yes but better clients and faster economics. Hormozi: "no strategic benefit to being the second-lowest priced player."

**"Should I post on LinkedIn or just cold-call electricians?"**
→ Per *$100M Leads — Core Four*: both are valid (Content vs. Cold Outreach). Per *Core Four On Steroids — More Better New*: pick the channel with the **shortest distance to first dollar**, do MORE of it, then add the other.
Applied: cold outreach to Wollongong sparkies wins this round — direct, measurable, you can hit 100 touches/day. LinkedIn content is slower compounding; add it after you have 2 case studies to post about.
Tradeoff: cold outreach is high-friction emotionally. Per "Pay the Price": this is the cost of leverage. Pay it.

**"I'm afraid of being on camera for ads."**
→ Per *$100M Leads — How Building an Audience Works*: *"If getting weird messages and hate is the price I pay for the impact I want, I'd pay that price any day of the week."* Per the Marketing Machine playbook: eventually your customers do the talking — but you need the first 5 case studies to *have* customers.
Applied: skip personal-brand video for the first 6 months. Lean on Marketing Machine — record clients on their installs, get their permission, use their faces and voices. Your reluctance becomes irrelevant.
Tradeoff: slower personal-authority build vs. faster first revenue. Per Hormozi's priority order — revenue first.

## Source files

- **Distilled playbook (start here):** `references/hormozi-playbook.md`
- **Full mirrored corpus:** `references/hormozi/` (15 files, ~1.6 MB)
- **Source repo:** https://github.com/jabjab42/hormozi-books

## Attribution

All frameworks, examples, and quotes are © Alex Hormozi (Acquisition.com). This skill cites his work — it does not republish it. Long-form excerpts and verbatim chapters live in `references/hormozi/` for personal study; do not redistribute.

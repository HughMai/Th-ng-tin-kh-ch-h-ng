# Dealers: personalised outreach for every target

Read `BRIEF.md` first. Output to `output/dealers/`.

`context/growth-plan.md` Lever 3a calls dealers **"the #1 scale channel"** — one
recruited ĐL is a compounding stream of orders, not a single sale. The kit and the
target list already exist (`context/dealer-kit.md`, `context/dealer-targets.csv`,
`context/dealer-outreach-messages.md`); what is missing is a personalised message
per target, which is the part that takes a human all day.

## Do

Read `context/dealer-targets.csv`, `context/dealer-kit.md`,
`context/dealer-outreach-messages.md`, `context/growth-plan.md` (Lever 3a),
`context/competitor-analysis.md` and `context/copy-rubric.md`.

For **every row** in `dealer-targets.csv`, produce a personalised first-contact Zalo
message that:
- opens with something specific to that business (its trade, its area, what it
  likely sells now) — not a mail-merge name swap,
- leads with what a dealer actually cares about per the growth plan: **quotes back
  in 30 minutes, delivery on the promised date** — speed and reliability, not
  discounts,
- uses Dad's twenty-year reputation as the door-opener where it fits naturally,
- ends with one low-friction ask (a visit, or the ĐL price sheet).

Also produce:
1. **A follow-up ladder** — messages 2 and 3 for no-response, spaced sensibly, each
   adding a new reason to reply rather than repeating the first.
2. **A prioritised call order** — rank the targets by likely payoff using what the
   CSV and `context/competitor-analysis.md` tell you, with one line of reasoning
   each. Hughie has limited days; tell him who to visit first.
3. **A one-page objection sheet** for the objections a shop owner raises when asked
   to switch supplier.

## Done when

- `output/dealers/messages/` has one file per target, named after the target.
- `output/dealers/README.md` holds the prioritised call order and the reasoning.
- The follow-up ladder and objection sheet exist.
- No invented facts about any target beyond what the CSV supports — where you are
  inferring, say so in the message file, not in the message itself.
- Committed in `output/`.

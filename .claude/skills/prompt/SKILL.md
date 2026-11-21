---
name: prompt
description: Rewrite any rough prompt into a sharp, technique-optimized version using the 2026 prompting cheatsheet — then show Hughie the improved version (so he learns) and act on it. Trigger on "/prompt", "improve this prompt", "sharpen this prompt", "rewrite my prompt", "make this prompt better", or when Hughie hands over a vague/high-stakes ask he wants tightened before running.
---

# /prompt — sharpen a prompt, then run it

Hughie's a learning companion case, not a vending machine: this skill doesn't just answer — it shows him a better way to have asked, then does the work. Over time he internalizes the techniques.

## What it does

Given a rough prompt or ask:
1. **Read the cheatsheet.** `references/prompting-techniques.md` is the source of truth for techniques, the rewrite recipe, and anti-patterns.
2. **Diagnose.** Spot what's weak in the raw prompt (missing intent? no success criteria? no output format? vague?).
3. **Rewrite.** Produce a sharpened version applying the **2–4 highest-leverage techniques** — not all eleven. Most prompts only need Context-first, Structure, Output format, and (if multi-step) Chain-of-Thought.
4. **Teach in one line.** Name which techniques you applied and why — this is the learning payload.
5. **Act.** Proceed to answer/run the *improved* prompt. Don't make Hughie copy-paste it back.

## When to invoke

- Hughie types `/prompt …` or says "improve/sharpen/rewrite this prompt".
- Hughie hands over a vague ask ("help me with the cold email", "fix this") and the result matters.
- Before any reusable prompt goes into an automation — tighten it first.

## Output template

```
Sharpened prompt:
> [the rewritten prompt — copy-pasteable]

Applied: [technique] ([why]); [technique] ([why]).  ← 1 line, max 4 techniques

---
[Then actually do the work on the sharpened prompt.]
```

## Rules

- **Surgical.** Apply only the techniques the prompt actually needs. A clear prompt needs no rewrite — say "this is already sharp" and just answer.
- **Don't pad.** The teaching note is one line, not a lecture.
- **Match voice.** If the prompt produces external content (emails, DMs, ads), the rewrite should pull in `references/voice.md` and show a draft before sending.
- **Single source of truth.** Techniques live in `references/prompting-techniques.md`. If a technique is missing or wrong, fix it *there*, not here.

## Example

**Hughie:** `/prompt help me write a cold email to a Wollongong electrician`

**Response:**
```
Sharpened prompt:
> Write a cold email to a Wollongong electrician (solo/small operator) pitching
> a speed-to-lead system that auto-texts missed callers within 60s. Goal: book a
> 10-min call. Tone: direct, peer-to-peer, no fluff (match references/voice.md).
> Lead with the cost of a missed call ($2K–$10K job). 90 words max. Output: subject
> line + body + one-line CTA.

Applied: Context-first (who/why/the pain), Constraints (length+tone), Output format (subject/body/CTA).

---
[drafts the email]
```

## Relationship to the every-turn rubric

`.claude/prompt-rubric.md` (injected on every message via the UserPromptSubmit hook) is the lightweight always-on version — it nudges Claude to self-apply techniques silently. This skill is the **deep, explicit** version Hughie invokes when he wants the rewrite shown and explained.
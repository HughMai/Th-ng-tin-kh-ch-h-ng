# Prompting Techniques — 2026 Cheatsheet

Source of truth for the `/prompt` skill and the every-turn prompt rubric. Edit techniques **here** — the skill and `.claude/prompt-rubric.md` reference this file rather than copying it.

## The 2026 shift

Frontier models (Opus 4.x, GPT-5, Gemini 3) absorb vague intent without complaint, so most 2023 "prompt magic" gives diminishing returns:

- ❌ "You are a world-class expert…" — minimal effect on capable models.
- ❌ "Take a deep breath" / "I'll tip you $200" — noise.
- ❌ Long polite preambles before the actual ask.

The real levers now are **precision, structure, and measurement**: say exactly what you want, organize the prompt so the instruction is unmissable, and check the output against reality.

## The techniques — ranked by leverage

| # | Technique | When to use |
|---|-----------|-------------|
| 1 | **Context & intent first** — state *why*, give the facts/data, define what "done" looks like | Almost always. The single biggest quality lever. |
| 2 | **Structured prompt** — sections (Task / Context / Constraints / Output), instruction *before* data, delimiters/tags around inputs | Any non-trivial ask, especially with pasted text/data |
| 3 | **Explicit output format** — define the exact shape, "return only that" | When you need a specific structure (JSON, table, email, list) — ~90% compliance |
| 4 | **Chain-of-Thought** — "think step by step" / "plan first, then answer" | Multi-step reasoning, math, debugging, decisions with tradeoffs |
| 5 | **Few-shot examples** — 2–3 worked examples of input→output | Tasks with a clear pattern or a specific style to match |
| 6 | **Role / system framing** — set persona + tone | When register/voice matters (e.g. matching Hughie's voice) |
| 7 | **ARQ — structured reasoning checkpoints** — make the model answer sub-questions in order before concluding | Multi-turn agent tasks / high instruction-adherence needs (90.2% vs 86.1% plain CoT) |
| 8 | **Verbalized Sampling** — "give me 3 distinct options with a confidence on each" | Brainstorming, avoiding generic/mode-collapsed answers |
| 9 | **RAG / grounding** — embed source passages inline with tags, or cite a tool result; "answer only from the sources" | Factual tasks where being right matters; reduces hallucination |
| 10 | **Self-critique / reflection** — "critique your draft against [criteria], then revise" | High-stakes output (client-facing copy, code) |
| 11 | **Measurement** — score the prompt on a few real cases before trusting it | Any prompt you'll reuse (an automation, a template) |

## Anti-patterns (flag and fix)

- Vague asks ("make it better", "help with this") with no success criteria.
- Burying the instruction in the middle of a wall of text.
- Long polite preambles ("I was wondering if you could possibly…").
- Conflicting instructions ("be concise" + "explain everything").
- Asking for output without saying what shape it should take.

## The rewrite recipe

Turn any rough ask into a sharp prompt:

```
TASK:        One sentence — what you want done.
CONTEXT:     Why, plus the facts/data the model needs.
CONSTRAINTS: Length, tone, must-dos, must-not-dos.
OUTPUT:      Exact format you want back.
REASONING:   "Think step by step" (only if multi-step).
EXAMPLES:    1–3 if there's a pattern to match (optional).
```

Apply the **2–4 highest-leverage** techniques for the task — not all eleven. Most prompts only need #1–4.

## Sources

- [Lakera — Ultimate Guide to Prompt Engineering 2026](https://www.lakera.ai/blog/prompt-engineering-guide)
- [FutureAGI — AI Prompting for LLMs 2026](https://futureagi.com/blog/ai-prompting-llm-2025/)
- [K2view — Top 6 Prompt Engineering Techniques 2026](https://www.k2view.com/blog/prompt-engineering-techniques/)
- [Anthropic — Prompt engineering overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)

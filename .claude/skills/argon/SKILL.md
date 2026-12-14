---
name: argon
description: Delegate a task to Gemini through the Antigravity CLI (agy), which since 10 Dec 2026 offers only Gemini 4 Hydrogen, and bring the result back for Claude to verify. Use for second-opinion code review, reading a whole folder or long document, bulk/long-output generation, and image/video/PDF analysis. Trigger on "/argon", "ask argon", "send this to argon", "get gemini's take", "second opinion from argon".
---

# /argon — send work to Gemini 4 Argon, Claude verifies

Argon itself was gone from agy by 10 Dec 2026, so this skill now runs Gemini 4 Hydrogen. Below, "Argon" means whichever Gemini model `agy models` offers.

Claude is the orchestrator. Argon is a worker. Claude writes the brief, runs Argon headless, reads the result, checks it against the code, and reports. Never paste Argon's output to Hughie unverified.

## When to route to Argon (starting hypothesis — tune from results)

| Send to Argon | Keep in Claude |
|---|---|
| Second-opinion review of a diff Claude wrote (different model, different blind spots) | Editing code in this repo (Claude has CLAUDE.md, skills, hooks, tests) |
| Reading a whole folder / long PDF / transcript dump at once | Orchestration, planning, decisions with Hughie |
| Long bulk output (e.g. 50 copy variants, test-data generation) | Anything that sends, publishes, commits, or touches clients |
| Image / screenshot / video analysis | Final review of whatever Argon produced |

If unsure, don't delegate — a round trip costs ~1 min.

## How to call it

1. Write the brief to a file — goal, files to look at, exact output format, and "Do not edit any files" for read-only jobs:
   `$TEMP/argon/<slug>.brief.md`
2. Run from the repo root with the Bash tool:

```bash
mkdir -p "$TEMP/argon"
agy -p "$(cat "$TEMP/argon/<slug>.brief.md")" \
  --model gemini-4-hydrogen-high \
  --sandbox --dangerously-skip-permissions \
  --print-timeout 600s > "$TEMP/argon/<slug>.out.md" 2>&1
```

- Models: `gemini-4-hydrogen-low|medium|high|xhigh` (`agy models` lists all; on 10 Dec 2026 that was the whole list). Use `medium` for reading/summaries, `high` for review/reasoning.
- `--sandbox` restricts its terminal; `--dangerously-skip-permissions` is required headless (otherwise every shell call is auto-denied). For read-only jobs, run `git status --porcelain` before and after and flag any file it changed.
- Long jobs: add `run_in_background: true` on the Bash call and keep working.
- Don't use `--mode plan` — headless it only prints a plan and stops.
- The old `gemini` CLI no longer works on personal accounts — always use `agy`.
- Images: Argon calls its `image-generator` subagent (`gemini-3.1-flash-image`). The subscription quota is small (2026-11-06: 3 images, then `429 RESOURCE_EXHAUSTED`, ~5h reset). Ask for images one at a time, best first, and tell it not to run them in parallel. Always open each image and check it before showing Hughie.
- Video/audio IN works (2026-11-06 test: 9s mp4, ~33s round trip, scenes + on-screen text + speech transcript all exact). Prompt: "Open and WATCH <abs path> including its audio". Vietnamese speech not yet tested.
- Video OUT does not exist in `agy` (no Veo tool) — only `image-generator`.

## After it returns

1. Read `$TEMP/argon/<slug>.out.md`.
2. Check each claim against the actual code or file. Drop anything false.
3. Report to Hughie: what Argon found, what Claude confirmed or rejected, and what to do next.
4. If Argon was clearly better or worse than Claude at this kind of task, add a one-line note to `decisions/log.md` so the routing table improves.

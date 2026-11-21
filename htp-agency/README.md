# HTP Agency

AI marketing team for Hưng Thành Phát. One goal per campaign. Every agent writes its **own file** and posts to its **own Telegram topic**, so you can follow each one's work and see the handoffs.

## The team
| Agent | Model | Does | Writes |
|---|---|---|---|
| Researcher | Sonnet | CRM segments, market facts, existing `htp/` assets | `01-researcher.md` |
| Fact-checker | Haiku | Re-checks every number against the live CRM before the plan uses it; privacy scan | `01b-fact-check.md` |
| Strategist | Opus | One campaign plan with measurable targets; reviews the copy | `02-strategist.md`, `04-strategist-review.md` |
| Writer | Sonnet | Vietnamese Zalo / Facebook / Google copy, checked against `htp/copy-rubric.md` | `03-writer.md`, `05-writer-v2.md` |
| Analyst | Sonnet | After sending: what actually happened vs. the targets | `06-results.md` |

Definitions: `.claude/agents/htp-*.md`. Orchestrator: [.claude/skills/htp-agency/SKILL.md](../.claude/skills/htp-agency/SKILL.md).

## Run it
| Command | What happens | Time |
|---|---|---|
| `/htp-agency <goal>` | Full campaign: research → fact-check → plan → copy → review | ~20 min |
| `/htp-agency quick <task>` | Copy only: Writer → Strategist review | ~5 min |
| `/htp-agency results <campaign> <your counts>` | Analyst measures it; learnings go to memory | ~5 min |

## How it gets better each run
```
memory.md ──read first──▶ every agent ──"Notes for memory"──▶ orchestrator ──updates──▶ memory.md
                                                    ▲
06-results.md (what actually sold) ─────────────────┘
```
- [memory.md](memory.md): verified data traps, numbers, decisions in force, an index of existing `htp/` work, lessons, results.
- [tools/crm_stats.py](tools/crm_stats.py): the standard CRM numbers in 0.2 s (`--since` measures a campaign). [tools/pull_snapshot.sh](tools/pull_snapshot.sh) pulls a fresh read-only copy of the live CRM first.

Status of every campaign: [BOARD.md](BOARD.md). Progress also posts to the **HTP Agency** Telegram group (@HTPAgencyBot) via [notify.py](notify.py). The token is in `htp-agency/.env` (gitignored); topic IDs are in `telegram.json`.

Nothing is sent to customers or posted publicly automatically. You approve and send.

# Session digest

Keeps the Claude Code 5-hour window rolling and sends a work log to Telegram
each time one closes.

## What it does

A scheduled task runs `digest.py --roll` at 11:00 local, then every 5 hours.
Each run:

1. Checks the last recorded roll. If it was under 4 hours ago it exits without
   spending anything, so a task retry cannot double-charge the budget.
2. Extracts what happened **in Enki** since the last roll: your prompts,
   Claude's replies, tool calls, and git commits.
3. Makes one `claude -p --model haiku` call to summarise it. That call is the
   point: running over OAuth it counts against the subscription, so it opens a
   fresh 5-hour window.
4. Records the roll, then sends the summary to Telegram — silently between
   22:00 and 07:00. A send failure never re-rolls the window.

**The clock is authoritative, not the transcripts.** `--roll` deliberately does
not consult the inferred window, because local `.jsonl` files cannot see quota
spent from claude.ai, the desktop app, or nested subagent transcripts. Measured
drift between the inferred reset and the real one was 75 minutes.

Because 24 is not divisible by 5, the wall-clock time shifts an hour each day:
11:00, 16:00, 21:00, 02:00, 07:00, 12:00, 17:00 …

Net effect: windows advance on a fixed 5-hour cadence whether or not you're at
the keyboard, so quota is always refreshing and you never lose boundary time by
starting work late.

## Setup

`agents/hermes/.env` declares `TELEGRAM_BOT_TOKEN` and
`TELEGRAM_ALLOWED_CHAT_IDS` but both are empty — hermes was never wired to
Telegram. Fill them in there (this script reads them) or set them in a local
`.env` here.

1. Message [@BotFather](https://t.me/BotFather), send `/newbot`, copy the token.
2. Send your new bot any message, then read your chat id from:
   `https://api.telegram.org/bot<TOKEN>/getUpdates` — it is `result[0].message.chat.id`.
3. Put the token in `TELEGRAM_BOT_TOKEN` and the id in `SESSION_DIGEST_CHAT_ID`.

```powershell
python agents/session-digest/digest.py --force --dry-run   # preview, no send
python agents/session-digest/digest.py --force             # real send
powershell -File agents/session-digest/install-task.ps1    # schedule it
```

## Flags

| Flag | Effect |
|---|---|
| `--roll` | Clock-driven mode used by the scheduler: always rolls, subject only to the 4-hour floor |
| `--force` | Override the floor, the window check, and the already-reported guard |
| `--dry-run` | Print the message instead of sending it |

## Notes

- `state.json` tracks reported windows and ping times. Ping times are fed back
  into window detection, since the ping runs with `--no-session-persistence`
  and so leaves no transcript of its own.
- The Claude call runs from a scratch directory so it does not load Enki's
  `CLAUDE.md` into the prompt.
- `--bare` looks like the right flag for a minimal call but is not: it forces
  `ANTHROPIC_API_KEY` auth, which bills the API instead of the subscription and
  would not roll the window.
- Cost per roll, measured on real digests: **~7k tokens on Haiku**, down from
  ~30k. The saving comes from `--system-prompt` (replacing Claude Code's default
  preamble) and `--tools ""` (dropping every tool definition), neither of which
  a pure summarisation call needs. On a minimal control prompt the same flags
  gave 2,134 tokens vs 21,881, and eliminated `cache_creation` entirely.
- The remaining `cache_creation` is unavoidable: each run is a fresh session, so
  a written cache is never read back. It cannot be reused anyway, since the
  digest content differs every time.
- Token counts are logged and appended to each Telegram message, so cost stays
  visible. The quota *percentage* is only in `/usage` in the app; nothing on
  disk exposes it.
- Keep `ANTHROPIC_API_KEY` out of the environment. If it is set, the CLI bills
  the API instead of the subscription, and the window never rolls.
- The window rolls 24/7. The task uses `-WakeToRun`, and the installer enables
  wake timers on AC, so the machine wakes from sleep to hit the boundary — the
  02:04 roll fires whether or not you are up.
- **Leave the PC sleeping, not shut down.** Nothing can wake a powered-off
  machine. A missed roll fires late on the next wake via `StartWhenAvailable`,
  which shifts the whole cadence forward by however long the machine was off.
- Every run logs the exact billed token count, cache included, and appends it to
  the Telegram message so the per-window cost stays visible.
- On Pro the pings also draw from the weekly cap. At ~1k tokens per roll and
  4.8 rolls a day, that is a rounding error against a weekly allowance.

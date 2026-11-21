#!/usr/bin/env python3
"""Roll the Claude 5-hour window and send an Enki work digest to Telegram.

Runs every few minutes from Task Scheduler. When the current 5-hour window
expires it summarises what happened in Enki during that window, fires one small
Haiku call (which both writes the summary and opens the next window), and sends
the result to Telegram.

The window is account-wide, so boundaries are derived from every project's
transcripts. Only Enki activity is summarised.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

WINDOW = timedelta(hours=5)
# Floor between rolls in --roll mode, so a task retry or a double-fire cannot
# burn quota twice in one cycle.
MIN_ROLL_GAP = timedelta(hours=4)
HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PROJECTS = Path.home() / ".claude" / "projects"
ENKI_DIR = PROJECTS / "c--Users-mth97-Enki"
STATE_FILE = HERE / "state.json"
LOG_FILE = HERE / "digest.log"

# Scratch cwd for the Claude call so it does not pick up Enki's CLAUDE.md.
SCRATCH = Path(os.environ.get("TEMP", "/tmp")) / "enki-session-digest"

MAX_DIGEST_CHARS = 20000
SLEEP_IF_RESET_WITHIN = 330  # seconds; nap rather than miss the boundary

# Enki content is largely Vietnamese; the default Windows console codec is not.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def log(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


CREDENTIALS = Path.home() / ".enki" / "credentials.env"


def load_env():
    """Read KEY=VALUE pairs, later files winning. Blank values never overwrite
    a real one — hermes' .env declares empty Telegram keys that would otherwise
    wipe the consolidated credentials."""
    env = {}
    for path in (CREDENTIALS, REPO / "agents" / "hermes" / ".env", HERE / ".env"):
        if not path.exists():
            continue
        for raw in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if v:
                env[k.strip()] = v
    return env


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"reported": [], "pings": []}


def save_state(state):
    state["reported"] = state["reported"][-40:]
    state["pings"] = state["pings"][-40:]
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def iter_entries(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def all_timestamps(extra):
    """Every conversational timestamp across all projects, plus recorded pings."""
    stamps = list(extra)
    cutoff = time.time() - 21 * 86400
    for path in PROJECTS.glob("*/*.jsonl"):
        if path.stat().st_mtime < cutoff:
            continue
        for entry in iter_entries(path):
            ts = entry.get("timestamp")
            if ts and entry.get("type") in ("user", "assistant"):
                stamps.append(parse_ts(ts))
    return sorted(stamps)


def windows(stamps):
    """Split timestamps into 5-hour windows. A window opens on the first
    message, and the next opens on the first message >= 5h after that."""
    result = []
    for ts in stamps:
        if not result or ts - result[-1]["start"] >= WINDOW:
            result.append({"start": ts, "last": ts, "n": 0})
        result[-1]["last"] = ts
        result[-1]["n"] += 1
    return result


def text_of(content):
    if isinstance(content, str):
        return content
    parts = []
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
    return "\n".join(parts)


def enki_digest(start, end):
    """Prompts, assistant replies and tool activity in Enki during the window."""
    events = []
    for path in ENKI_DIR.glob("*.jsonl"):
        if datetime.fromtimestamp(path.stat().st_mtime, timezone.utc) < start:
            continue
        for entry in iter_entries(path):
            ts = entry.get("timestamp")
            if not ts:
                continue
            when = parse_ts(ts)
            if not (start <= when < end) or entry.get("isSidechain"):
                continue
            msg = entry.get("message")
            if not isinstance(msg, dict):
                continue

            if entry.get("type") == "user":
                body = text_of(msg.get("content")).strip()
                # Skip hook output and tool results injected as user turns.
                if body and not body.startswith("<"):
                    events.append((when, "YOU", body[:1500]))
            elif entry.get("type") == "assistant":
                body = text_of(msg.get("content")).strip()
                if body:
                    events.append((when, "CLAUDE", body[:900]))
                for block in msg.get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        events.append(
                            (when, "TOOL", summarise_tool(block))
                        )

    events.sort(key=lambda e: e[0])
    lines = [f"{w.astimezone():%H:%M} {kind}: {body}" for w, kind, body in events]
    digest = "\n".join(lines)
    if len(digest) > MAX_DIGEST_CHARS:
        digest = digest[:MAX_DIGEST_CHARS] + "\n[...truncated...]"
    return digest, sum(1 for e in events if e[1] == "YOU")


def summarise_tool(block):
    name = block.get("name", "?")
    inp = block.get("input") or {}
    for key in ("file_path", "command", "pattern", "path", "prompt"):
        if key in inp:
            return f"{name} {str(inp[key])[:160]}"
    return name


def git_commits(start, end):
    try:
        out = subprocess.run(
            ["git", "log", f"--since={start.isoformat()}",
             f"--until={end.isoformat()}", "--format=%h %s"],
            cwd=REPO, capture_output=True, text=True, timeout=30,
            encoding="utf-8", errors="replace",
        )
        return out.stdout.strip()
    except Exception as exc:  # noqa: BLE001 - git absence should not break the run
        log(f"git log failed: {exc}")
        return ""


PROMPT = """You are writing a short work log for Hughie about the Claude Code \
session window that just ended, in his Enki repo.

Below is a raw trace of that window: his prompts (YOU), Claude's replies \
(CLAUDE), and tool calls (TOOL). Write a Telegram message, plain text, no \
markdown, under 2500 characters, in this shape:

What you worked on
- 2 to 5 bullets, concrete. Name files and features, not activities.

Where it landed
- What is finished vs still open.

Pick up here
- The single most useful next action.

Be blunt and specific. If the window was mostly exploration with nothing \
shipped, say that plainly. Do not use any tools. Output only the message.

--- TRACE ---
"""


SYSTEM_PROMPT = (
    "You write short, blunt work logs for a solo developer. "
    "Output only the message itself, with no preamble or sign-off."
)


def run_claude(prompt_text, model="haiku"):
    """One headless call. This both writes the summary and opens the next
    5-hour window, since --print over OAuth counts against the subscription.

    --system-prompt replaces Claude Code's default preamble and --tools ""
    drops every tool definition. Together they cut the call from ~22k tokens to
    ~2k, and stop it paying to write a prompt cache that a fresh session with
    --no-session-persistence can never read back. Do NOT swap these for --bare:
    that flag forces ANTHROPIC_API_KEY auth, which bills the API instead of the
    subscription and so would not roll the window at all."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    cmd = [
        "claude", "-p",
        "--model", model,
        "--output-format", "json",
        "--system-prompt", SYSTEM_PROMPT,
        "--tools", "",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
    ]
    proc = subprocess.run(
        cmd, input=prompt_text, capture_output=True, text=True,
        cwd=SCRATCH, timeout=300, shell=(os.name == "nt"),
        encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"claude exited {proc.returncode}: {proc.stderr[:500]}")

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return proc.stdout.strip(), {}
    return payload.get("result", "").strip(), payload.get("usage", {})


def send_telegram(env, text, quiet):
    token = env.get("TELEGRAM_BOT_TOKEN")
    chat = env.get("SESSION_DIGEST_CHAT_ID") or next(
        (c.strip() for c in env.get("TELEGRAM_ALLOWED_CHAT_IDS", "").split(",") if c.strip()),
        None,
    )
    if not token or not chat:
        raise RuntimeError("missing TELEGRAM_BOT_TOKEN or a chat id")

    for i in range(0, len(text), 3900):
        body = json.dumps({
            "chat_id": chat,
            "text": text[i:i + 3900],
            "disable_notification": quiet,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=body, headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            resp.read()


def main():
    roll = "--roll" in sys.argv
    force = "--force" in sys.argv
    dry = "--dry-run" in sys.argv
    env = load_env()
    state = load_state()

    pings = [parse_ts(p) for p in state["pings"]]
    now = datetime.now(timezone.utc)

    if roll:
        # The clock is authoritative, not the transcripts. Local files cannot
        # see quota spent from claude.ai, the desktop app, or nested subagent
        # transcripts, so the inferred reset drifts. A fixed cadence does not.
        last = max(pings) if pings else None
        if last and now - last < MIN_ROLL_GAP and not force:
            mins = int((now - last).total_seconds() / 60)
            log(f"last roll was {mins}m ago, under the {MIN_ROLL_GAP} floor; skipping")
            return
        period_start = last or (now - WINDOW)
        period_end = now
        key = period_end.isoformat()
    else:
        wins = windows(all_timestamps(pings))
        if not wins:
            log("no activity found at all; nothing to do")
            return
        current = wins[-1]
        period_start = current["start"]
        period_end = current["start"] + WINDOW
        key = current["start"].isoformat()

        if not force:
            remaining = (period_end - now).total_seconds()
            if 0 < remaining <= SLEEP_IF_RESET_WITHIN:
                log(f"reset in {int(remaining)}s, napping to hit the boundary")
                time.sleep(remaining + 2)
            elif remaining > 0:
                log(f"window open until {period_end.astimezone():%H:%M}, "
                    f"{int(remaining / 60)}m left")
                return

        if key in state["reported"] and not force:
            log("this window was already reported")
            return

    digest, prompt_count = enki_digest(period_start, period_end)
    commits = git_commits(period_start, period_end)

    header = (
        f"Claude window {period_start.astimezone():%a %d %b %H:%M}"
        f" - {period_end.astimezone():%H:%M}\n"
        f"Quota is fresh now.\n"
    )

    if prompt_count == 0:
        # Nothing to summarise, but still roll the window.
        body, usage = run_claude("Reply with exactly: ok")
        message = header + "\nNo Enki work in that window."
    else:
        prompt = PROMPT + digest
        if commits:
            prompt += "\n--- GIT COMMITS ---\n" + commits
        body, usage = run_claude(prompt)
        message = header + "\n" + body

    ping_at = datetime.now(timezone.utc)
    # Sum every token field the CLI reports, including cache, so the real cost
    # of the ping is visible rather than estimated.
    billed = {k: v for k, v in usage.items() if isinstance(v, int)}
    total = sum(billed.values())
    breakdown = " ".join(f"{k.replace('_tokens', '').replace('_input', '')}={v}"
                         for k, v in sorted(billed.items()) if v)
    log(f"window {key} reported; {prompt_count} prompts; {total} tokens ({breakdown})")
    message += f"\n\nPing cost: {total} tokens on haiku ({breakdown})"

    if dry:
        print("\n--- would send ---\n" + message)
        return

    # Record the ping BEFORE attempting delivery. The quota is already spent at
    # this point, and the ping leaves no transcript of its own. If a send
    # failure aborted the run before saving, the next poll would see the window
    # as still expired and ping again — every 5 minutes, forever.
    state["reported"].append(key)
    state["pings"].append(ping_at.isoformat())
    save_state(state)

    local_hour = ping_at.astimezone().hour
    try:
        send_telegram(env, message, quiet=local_hour >= 22 or local_hour < 7)
    except Exception as exc:  # noqa: BLE001 - delivery is not worth re-rolling
        log(f"telegram send failed, window still rolled: {exc}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - scheduled task must never hang
        log(f"ERROR {type(exc).__name__}: {exc}")
        sys.exit(1)

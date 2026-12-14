"""Run a substantive task through the Antigravity CLI (agy), on the Gemini plan's allowances:
Gemini 4 Argon (high) plans it read-only, then Claude Opus 5.5 (high) executes brief + plan.

CLAUDE.md "Model routing" says when to use this.
  python tools/agy_opus.py --check       # allowances, and which phases would run
  python tools/agy_opus.py <x.brief.md>  # plan -> x.plan.md, then execute -> report in x.out.md
Exit: 0 Opus finished | 3 Opus allowance low or used up: execute on the Claude plan, following x.plan.md
      if it was written (from --check: neither allowance is usable) | 4 Opus timed out, partial | 1 other error
"""
import json
import subprocess
import sys
import time
from pathlib import Path

PLANNER = "gemini-4-argon-high"
EXECUTOR = "claude-opus-5-5-high"  # agy offers Opus 5.5 at low/medium/high only, no "max"
MIN_PCT = 10                       # don't start a phase below this % of its allowance
TIMEOUT_S = 1800
REPO = Path(__file__).resolve().parent.parent
LABELS = {"gemini-argon-wtu-weekly": "Argon week", "3p-5h": "Opus 5h", "3p-weekly": "Opus week"}

PLAN_ASK = """You are the planner. Claude Opus will execute your plan in this repo.
Don't edit, create or delete any files. Read whatever you need first, and base every step on files you
opened in this run: check the code's current state, not what docs say it is. Write the plan as:
1. Goal and done-criteria
2. Numbered steps, naming the exact files and functions to change (no line numbers)
3. How to verify: tests or commands to run
4. Risks and edge cases
5. Open questions only Hughie can answer, or "None"

The task:

"""
EXEC_NOTE = """

## Plan from Gemini 4 Argon
Another model wrote this plan from the brief above. Follow it, but check each step against the actual
files before acting. Where a step is wrong, stale or unnecessary, do the right thing instead and say why
in your report. If an open question blocks the task, stop and list it in your report instead of guessing.

"""


def run(*cmd, timeout=120):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)


def last_json(stdout):
    return json.loads(next((l for l in reversed(stdout.splitlines()) if l.startswith("{")), "{}"))


def allowance():
    """{bucket id: % left} for Argon and Claude+GPT, plus a one-line summary, from agy's /usage."""
    groups = last_json(run("agy", "-p", "/usage", "--output-format", "json").stdout)["command"]["data"]["groups"]
    b = {x["id"]: x for g in groups for x in g["buckets"]}
    # A bucket agy stopped reporting counts as 0%. On 10 Dec /usage had only gemini-weekly, and `agy models` had dropped Argon and Opus.
    pct = {i: b[i]["remaining_fraction"] * 100 if i in b else 0 for i in LABELS}
    return pct, " | ".join(f"{LABELS[i]} {pct[i]:.0f}% (resets {b[i]['reset_time']})" if i in b
                           else f"{LABELS[i]} not offered" for i in LABELS)


def snapshot():
    """mtime of every tracked or untracked-but-not-ignored file, to see what a run touched."""
    files = run("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z").stdout.split("\0")
    return {f: (REPO / f).stat().st_mtime_ns if (REPO / f).exists() else None for f in files if f}


def changed(before, after):
    return ", ".join(sorted(f for f in before.keys() | after.keys() if before.get(f) != after.get(f)))


def agy(prompt, model, *extra):
    """One headless agy turn; returns its JSON result."""
    try:
        return last_json(run("agy", "-p", prompt, "--model", model, *extra, "--sandbox",
                             "--dangerously-skip-permissions", "--print-timeout", f"{TIMEOUT_S}s",
                             "--output-format", "json", timeout=TIMEOUT_S + 120).stdout)
    except subprocess.TimeoutExpired:
        return {"status": "ERROR", "finished_reason": "print_timeout", "error": "agy never returned"}


def report(phase, res, started, path):
    tokens = (res.get("usage") or {}).get("total_tokens")
    print(f"{phase} {res.get('status')} {res.get('finished_reason') or ''} | {time.time() - started:.0f}s"
          f" | {res.get('num_turns')} turns | {tokens} tokens | {path}")
    if res.get("error"):
        print(f"{phase} ERROR", res["error"])


def exit_code(res):
    if res.get("status") == "SUCCESS" and not res.get("finished_reason"):
        return 0
    if any(k in (res.get("error") or "").lower() for k in ("quota", "credit", "resource_exhausted", "429")):
        return 3
    return 4 if res.get("finished_reason") in ("print_timeout", "interrupted") else 1


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        pct, summary = allowance()
    except Exception as e:  # agy missing, signed out, or /usage changed shape
        print(f"FALLBACK can't read the agy allowance ({e!r}): plan and execute on the Claude plan")
        sys.exit(3)
    print("ALLOWANCE", summary)
    can_plan = pct["gemini-argon-wtu-weekly"] >= MIN_PCT
    can_exec = min(pct["3p-5h"], pct["3p-weekly"]) >= MIN_PCT
    if sys.argv[1] == "--check":
        print(f"PLAN {'Argon' if can_plan else 'skipped'} | EXECUTE {'Opus on agy' if can_exec else 'Claude plan'}")
        sys.exit(0 if can_plan or can_exec else 3)

    brief = Path(sys.argv[1])
    slug = brief.name.removesuffix(".brief.md").removesuffix(".md")
    plan_path, out = brief.with_name(slug + ".plan.md"), brief.with_name(slug + ".out.md")
    task, plan = brief.read_text(encoding="utf-8"), ""

    if can_plan:
        before, started = snapshot(), time.time()
        res = agy(PLAN_ASK + task, PLANNER, "--mode", "plan")
        report("PLAN", res, started, plan_path)
        if exit_code(res) == 0 and res.get("response"):
            plan = res["response"]
            plan_path.write_text(plan, encoding="utf-8")
        if touched := changed(before, snapshot()):
            print("WARNING changed while Argon planned (it must not edit; could be Hughie's sessions):", touched)
    else:
        print(f"PLAN skipped: Argon allowance under {MIN_PCT}%, so the executor plans for itself")

    following = f", following {plan_path}" if plan else ""
    if not can_exec:
        print(f"FALLBACK Opus allowance under {MIN_PCT}%: execute on the Claude plan{following}")
        sys.exit(3)

    head = run("git", "rev-parse", "HEAD").stdout.strip()
    stash = run("git", "stash", "create").stdout.strip()  # snapshot of tracked edits; touches nothing
    before, started = snapshot(), time.time()
    res = agy(task + (EXEC_NOTE + plan if plan else ""), EXECUTOR)
    touched = changed(before, snapshot())
    out.write_text(res.get("response") or "", encoding="utf-8")
    report("EXECUTE", res, started, out)
    print("CHANGED during the run, by any process (Hughie's own agy/IDE sessions too):", touched or "nothing")
    base = stash or head
    print(f"BASELINE {base}: `git diff {base} -- <file>` shows exactly what the run changed in a tracked file"
          + (f"; `git stash apply {stash}` restores the tracked edits from before the run" if stash else ""))
    if run("git", "rev-parse", "HEAD").stdout.strip() != head:
        print(f"WARNING HEAD moved from {head[:8]}: agy committed, which it must not do")
    try:
        print("ALLOWANCE AFTER", allowance()[1])
    except Exception:
        pass
    code = exit_code(res)
    if code == 3:
        print(f"FALLBACK Opus ran out mid-task: finish on the Claude plan{following}")
    sys.exit(code)


if __name__ == "__main__":
    main()

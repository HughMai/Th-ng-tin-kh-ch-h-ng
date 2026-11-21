# claude-worker — autonomous task queue on the VPS

Drains a queue of bounded tasks by running Claude Code headless, in parallel,
until the quota is gone. When the 5-hour window is exhausted it parks, probes
until the window rolls, and picks up exactly where it stopped. Built
2026-08-11 to spend a subscription's remaining weekly allowance before it
lapsed, so it is tuned for **throughput, not economy**.

Companion to `/opt/claude-roll` (which does the opposite — ~185 tokens every 5h
to keep the window fresh). Both read the same OAuth token.

## Layout on the box

| Path | What |
|---|---|
| `/opt/claude-worker/worker.sh` | Supervisor — requeues orphans, fans out runners |
| `/opt/claude-worker/runner.sh` | One runner: claim → run → file result → repeat |
| `/opt/claude-worker/parse.py` | Classifies a run as `OK` / `LIMIT` / `FAIL` |
| `/opt/claude-worker/worker.env` | Model, parallelism, timeouts, workspace, Telegram |
| `/opt/claude-worker/queue/*.md` | Pending tasks — **you fill this** |
| `/opt/claude-worker/running/` | In flight (requeued automatically on restart) |
| `/opt/claude-worker/done/`, `failed/` | Finished tasks |
| `/opt/claude-worker/logs/*.json` | Raw CLI output per attempt |
| `/opt/claude-worker/worker.log` | Single timeline for everything |
| `/opt/claude-worker/workspace/` | Where the agent actually works |
| `/etc/systemd/system/claude-worker.service` | Unit |

## Operating it

```bash
systemctl start claude-worker      # begin draining the queue
systemctl stop claude-worker       # stop after in-flight tasks are killed
systemctl status claude-worker
tail -f /opt/claude-worker/worker.log
ls /opt/claude-worker/{queue,done,failed}
```

Add work by dropping markdown files into `queue/`. They are claimed in
filename order, so prefix with numbers (`010-…`, `020-…`) to sequence them.
The **entire file is the prompt** — no frontmatter parsing.

A good task is bounded and self-verifying:

```markdown
# Add tests for pricing.py

In `product/htp-crm/pricing.py`, write pytest coverage for every branch of
`quote_for_door()`, including the "xám thường" colour path.

Done when: `pytest tests/test_pricing.py` passes with no failures, and the
new tests fail if you revert the pricing logic. Commit when green.
```

Vague goals ("improve the CRM") make the agent loop and burn quota without
shipping. Bounded + verifiable is the whole game.

## How the quota wait works

`parse.py` classifies each run. On `LIMIT` the runner does **not** consume a
retry attempt — it calls `wait_for_quota`, which sends a ~185-token haiku probe
every `PROBE_INTERVAL` seconds until one succeeds, then resumes the same task.

This deliberately avoids parsing a reset timestamp out of the CLI's error text:
that string has changed between releases, whereas "does a trivial call succeed
yet" is stable. Cost of waiting a full 5h window is ~27k tokens.

## Knobs (`worker.env`)

| Var | Default | Notes |
|---|---|---|
| `MODEL` | `opus` | Most capable, spends fastest. `sonnet` stretches the allowance |
| `PARALLEL` | `3` | Box is 1 core / 3.9GB; runners are API-bound so RAM (~400MB each) is the ceiling |
| `TASK_TIMEOUT` | `1800` | Per-attempt wall clock |
| `MAX_ATTEMPTS` | `2` | Real failures only — quota waits are free |
| `PROBE_INTERVAL` | `120` | Seconds between quota probes |
| `WORKSPACE` | `/opt/claude-worker/workspace` | Agent's working directory |

## ⚠️ Risk notes

- Tasks run with `--dangerously-skip-permissions` **as root**. That is what
  makes unattended operation possible and it is the main hazard.
- The system prompt tells the agent to stay out of `/opt/htp-crm`,
  `/opt/htp-thuchi`, `/opt/speed-to-lead`, `/docker` and the containers. That is
  a *prompt*, not a sandbox — it is not a security boundary.
- The off-box backup is still not configured (`references/vps-access.md`), so
  the on-box nightly SQLite snapshots in `/opt/backups` are the only safety net
  for the family CRM and money book.
- Keep `WORKSPACE` pointed at a scratch git checkout. If a task needs to touch
  production code, review the diff and deploy it yourself.
- Hardened option not taken (time constraint): run the worker in a Docker
  container with only the workspace volume mounted. That would make the
  exclusion list real rather than advisory.

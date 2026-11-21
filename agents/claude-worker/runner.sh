#!/usr/bin/env bash
# One task runner. Several of these run in parallel against a shared queue.
# Claims a task, runs it, and either files the result or waits out the quota.
set -uo pipefail

ROOT=/opt/claude-worker
# shellcheck disable=SC1091
. "$ROOT/worker.env"
# Shared copy of the native binary: /root is 0700, so the unprivileged worker
# user cannot use root's install.
export PATH="/usr/local/bin:$PATH"

ID="${1:-0}"
MODEL="${MODEL:-opus}"
TASK_TIMEOUT="${TASK_TIMEOUT:-1800}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-2}"
PROBE_INTERVAL="${PROBE_INTERVAL:-120}"
WORKSPACE="${WORKSPACE:-$ROOT/workspace}"

log() { printf '%s [r%s] %s\n' "$(date -Is)" "$ID" "$*" >> "$ROOT/worker.log"; }

notify() {
  [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ] || return 0
  python3 - "$TELEGRAM_BOT_TOKEN" "$TELEGRAM_CHAT_ID" "$1" <<'PY' >/dev/null 2>&1 || true
import json, sys, urllib.request
token, chat, text = sys.argv[1], sys.argv[2], sys.argv[3]
body = json.dumps({"chat_id": chat, "text": text, "disable_notification": True}).encode()
req = urllib.request.Request(
    "https://api.telegram.org/bot%s/sendMessage" % token,
    data=body, headers={"Content-Type": "application/json"},
)
urllib.request.urlopen(req, timeout=30).read()
PY
}

# Atomically take the oldest queued task. Echoes its new path, or nothing.
claim() {
  exec 9>"$ROOT/.queue.lock"
  flock 9
  local t
  t=$(find "$ROOT/queue" -maxdepth 1 -name '*.md' -type f 2>/dev/null | sort | head -1)
  if [ -n "$t" ] && mv "$t" "$ROOT/running/" 2>/dev/null; then
    echo "$ROOT/running/$(basename "$t")"
  fi
  flock -u 9
  exec 9>&-
}

# Block until a cheap probe succeeds, i.e. the 5-hour window has rolled over.
# Format-independent: we ask the API rather than parsing a reset time out of an
# error string that may change between releases.
wait_for_quota() {
  local n=0 out st
  log "quota exhausted; probing every ${PROBE_INTERVAL}s"
  notify "Claude worker: quota exhausted, waiting for reset."
  while :; do
    n=$((n + 1))
    out=$(echo "ok" | timeout 120 claude -p \
            --model haiku \
            --output-format json \
            --system-prompt "Reply exactly: ok" \
            --tools "" \
            --strict-mcp-config \
            --no-session-persistence 2>&1)
    st=$(printf '%s' "$out" | python3 "$ROOT/parse.py" | cut -d' ' -f1)
    if [ "$st" = "OK" ]; then
      log "quota restored after $n probe(s)"
      notify "Claude worker: quota restored, resuming."
      return 0
    fi
    sleep "$PROBE_INTERVAL"
  done
}

mkdir -p "$WORKSPACE" "$ROOT/logs"

idle=0
while :; do
  task=$(claim)
  if [ -z "$task" ]; then
    # IDLE_POLL>0 keeps the runner alive so tasks dropped into queue/ later are
    # picked up without a restart. 0 means exit as soon as the queue drains.
    if [ "${IDLE_POLL:-0}" -gt 0 ]; then
      [ "$idle" -eq 0 ] && log "queue empty; idling (poll ${IDLE_POLL}s)"
      idle=1
      sleep "$IDLE_POLL"
      continue
    fi
    log "queue empty; runner exiting"
    exit 0
  fi
  idle=0

  name=$(basename "$task" .md)
  attempt=0
  outcome=failed

  while [ "$attempt" -lt "$MAX_ATTEMPTS" ]; do
    log "start $name (attempt $((attempt + 1))/$MAX_ATTEMPTS, model=$MODEL)"
    started=$(date +%s)

    out=$(cd "$WORKSPACE" && timeout "$TASK_TIMEOUT" claude -p "$(cat "$task")" \
            --model "$MODEL" \
            --output-format json \
            --dangerously-skip-permissions \
            --add-dir "$WORKSPACE" \
            --append-system-prompt "You are running unattended with no human to ask. Finish the task end to end. If the workspace is a git repo, commit your work with a clear message when done." \
            < /dev/null 2>&1)

    printf '%s' "$out" > "$ROOT/logs/${name}.attempt$((attempt + 1)).json"
    res=$(printf '%s' "$out" | python3 "$ROOT/parse.py")
    st=${res%% *}
    elapsed=$(( $(date +%s) - started ))

    case "$st" in
      OK)
        log "done $name in ${elapsed}s — ${res#OK }"
        notify "Claude worker: finished $name (${elapsed}s, ${res#OK })"
        outcome=done
        break
        ;;
      LIMIT)
        # Not the task's fault — wait it out without spending an attempt.
        wait_for_quota
        ;;
      *)
        attempt=$((attempt + 1))
        log "fail $name after ${elapsed}s — ${res#FAIL }"
        ;;
    esac
  done

  mv "$task" "$ROOT/$outcome/" 2>/dev/null
  if [ "$outcome" = failed ]; then
    log "giving up on $name"
    notify "Claude worker: FAILED $name (see logs/${name}.attempt*.json)"
  fi
done

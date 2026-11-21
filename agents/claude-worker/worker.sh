#!/usr/bin/env bash
# Supervisor: requeues orphaned tasks, then fans out PARALLEL runners over the
# shared queue. Exits 0 once the queue is drained and every runner has stopped.
set -uo pipefail

ROOT=/opt/claude-worker
# shellcheck disable=SC1091
. "$ROOT/worker.env"

mkdir -p "$ROOT"/{queue,running,done,failed,logs} "${WORKSPACE:-$ROOT/workspace}"

log() { printf '%s [sup] %s\n' "$(date -Is)" "$*" >> "$ROOT/worker.log"; }

# A crash or a restart leaves tasks stranded in running/ — put them back.
orphans=$(find "$ROOT/running" -maxdepth 1 -name '*.md' -type f 2>/dev/null | wc -l)
if [ "$orphans" -gt 0 ]; then
  find "$ROOT/running" -maxdepth 1 -name '*.md' -type f -exec mv -t "$ROOT/queue/" {} +
  log "requeued $orphans orphaned task(s)"
fi

pending=$(find "$ROOT/queue" -maxdepth 1 -name '*.md' -type f 2>/dev/null | wc -l)
log "starting ${PARALLEL:-3} runner(s) on $pending queued task(s), model=${MODEL:-opus}"

for i in $(seq 1 "${PARALLEL:-3}"); do
  "$ROOT/runner.sh" "$i" &
  # Stagger startup so the runners do not race for the same first task.
  sleep 3
done

wait
log "all runners exited; queue drained"

# Explicit: a failed log() write must not become the unit's exit status and
# trigger Restart=on-failure.
exit 0

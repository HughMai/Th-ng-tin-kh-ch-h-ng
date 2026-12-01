#!/usr/bin/env bash
#
# On-box daily SQLite snapshots for BOTH family apps (htp-crm + htp-thuchi).
#
# Why this exists separately from htp-crm/scripts/backup.sh: that script pushes
# off-box to Google Drive via rclone, which needs an authorised rclone remote.
# Until that's set up, this gives the databases *some* protection — consistent
# daily snapshots with retention, on the same box.
#
# WHAT THIS DOES NOT PROTECT AGAINST: losing the VPS. Same disk, same machine.
# It covers app bugs, bad writes and accidental deletes, not disk/host loss.
# Finish the job by configuring rclone and running htp-crm/scripts/backup.sh.
#
# Snapshots use SQLite VACUUM INTO — WAL-safe and consistent, no downtime.
#
# Install on the VPS:
#   scp this file to /opt/backup-local.sh ; chmod +x /opt/backup-local.sh
#   crontab -e ->  0 2 * * * /opt/backup-local.sh >> /var/log/htp-backup.log 2>&1
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/opt/backups}"
RETAIN_DAYS="${RETAIN_DAYS:-30}"
SEND_TG="${SEND_TG:-/opt/send-telegram-backup.sh}"
ANH_DIR="${ANH_DIR:-/opt/htp-thuchi/data/anh}"
TS="$(date +%F)"

log() { echo "[$(date +'%F %T')] $*"; }

snapshot() {
  container="$1"; db_in_container="$2"; label="$3"
  if ! docker ps --format '{{.Names}}' | grep -qx "$container"; then
    log "SKIP $label — container '$container' is not running"
    return 0
  fi
  tmp="/tmp/${label}-${TS}.db"
  docker exec "$container" rm -f "/tmp/snap.db"
  docker exec "$container" python -c \
    "import sqlite3; sqlite3.connect('${db_in_container}').execute(\"VACUUM INTO '/tmp/snap.db'\")"
  docker cp "$container:/tmp/snap.db" "$tmp"
  docker exec "$container" rm -f "/tmp/snap.db"
  gzip -f "$tmp"
  mv -f "${tmp}.gz" "$BACKUP_DIR/${label}-${TS}.db.gz"
  log "$label -> $BACKUP_DIR/${label}-${TS}.db.gz ($(du -h "$BACKUP_DIR/${label}-${TS}.db.gz" | cut -f1))"
}

# Ảnh biên nhận (Sổ Thu Chi) are files, not rows, so the snapshots above don't
# hold them. Send the ones added since the last good push as one tar; the marker
# only moves once Telegram has it, so a failed night is resent the next.
# shortcut: one tar must fit Telegram's 50 MB bot cap (~150 phone-shrunk photos);
# split it if the family ever photographs more than that between two runs.
push_anh() {
  [ -d "$ANH_DIR" ] || return 0
  local mark="$BACKUP_DIR/.anh-sent" tarball="$BACKUP_DIR/htp-thuchi-anh-$(date +%F-%H%M).tar" n
  [ -f "$mark" ] || touch -d @0 "$mark"
  touch "$mark.next"
  n=$(find "$ANH_DIR" -type f -newer "$mark" ! -newer "$mark.next" | wc -l)
  if [ "$n" -gt 0 ]; then
    (cd "$ANH_DIR" && find . -type f -newer "$mark" ! -newer "$mark.next" -print0 \
      | tar --null -cf "$tarball" -T -) || return 1
    "$SEND_TG" "$tarball" "🧾 HTP Thu Chi — ${n} ảnh biên nhận (${TS})" || return 1
    log "anh: ${n} photo(s) -> Telegram"
  fi
  mv -f "$mark.next" "$mark"
}

mkdir -p "$BACKUP_DIR"
log "backup start"
snapshot htp-crm-app  data/htp.db     htp-crm
snapshot thuchi-app   data/thuchi.db  htp-thuchi

# Off-box push to Telegram
if [ -x "$SEND_TG" ]; then
  log "pushing off-box snapshots to Telegram..."
  "$SEND_TG" "$BACKUP_DIR/htp-crm-${TS}.db.gz" "🛡️ HTP CRM Backup (${TS})" || true
  "$SEND_TG" "$BACKUP_DIR/htp-thuchi-${TS}.db.gz" "💰 HTP Thu Chi Backup (${TS})" || true
  push_anh || log "anh: push failed, the same photos go again next run"
  log "off-box push complete"
fi

find "$BACKUP_DIR" -maxdepth 1 \( -name '*.db.gz' -o -name '*.tar' \) -mtime "+$RETAIN_DAYS" -delete
log "pruned snapshots older than ${RETAIN_DAYS}d"
log "backup done"

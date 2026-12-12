#!/usr/bin/env bash
#
# HTP: nightly encrypted off-box backup of both family DBs + the non-DB files
# (.env, signature, catalog, Zalo sessions, compose, Caddyfile) to Google Drive.
# Plan, one-time setup and restore drill: references/backup-drive-sync-plan.md.
# NOT installed anywhere yet. Test: bash product/htp-crm/scripts/test-backup-drive.sh
#
# Usage: backup-drive.sh [--dry-run]
#   --dry-run does the real snapshot + integrity check locally, then prints the
#   rclone and Telegram calls instead of making them.
# Cron (VPS is UTC): 30 2 * * * root /opt/backup-drive.sh >> /var/log/htp-backup-drive.log 2>&1
set -Eeuo pipefail   # -E: the ERR trap below also fires inside functions

DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1

REMOTE="${REMOTE:-gdrive-crypt:}"                    # rclone crypt remote over gdrive:htp-backups
WORK="${WORK:-/opt/backups/drive}"
DBS="${DBS:-htp-crm=/opt/htp-crm/data/htp.db htp-thuchi=/opt/htp-thuchi/data/thuchi.db}"
FILES="${FILES:-/opt/htp-crm/.env /opt/htp-thuchi/.env /opt/htp-crm/docker-compose.yml /opt/htp-thuchi/docker-compose.yml /opt/htp-crm/Dockerfile /opt/htp-thuchi/Dockerfile /opt/caddy/Caddyfile /opt/htp-crm/data /opt/htp-thuchi/data /opt/htp-crm/data-bot /opt/htp-crm/data-bot-group}"
ENV_FILE="${ENV_FILE:-/docker/hermes-agent-5c1k/data/.env}"   # same bot vars as send-telegram-backup.sh
TS="$(date +%F)"

log() { echo "[$(date +'%F %T')] $*"; }
run() { if [ "$DRY" = 1 ]; then echo "DRY: $*"; else "$@"; fi; }

alert() {
  local msg="❌ HTP Drive backup FAILED ($TS): $1" token chat
  log "$msg"
  if [ "$DRY" = 1 ]; then echo "DRY: would alert Telegram: $msg"; return 0; fi
  token=$(grep -E '^TELEGRAM_BOT_TOKEN=' "$ENV_FILE" 2>/dev/null | head -n1 | cut -d= -f2- | tr -d '"\r') || true
  chat=$(grep -E '^TELEGRAM_ALLOWED_USERS=' "$ENV_FILE" 2>/dev/null | head -n1 | cut -d= -f2- | tr -d '"\r' | cut -d, -f1) || true
  if [ -z "$token" ] || [ -z "$chat" ]; then log "no Telegram vars in $ENV_FILE, alert NOT sent"; return 0; fi
  curl -s --max-time 20 --form-string "chat_id=$chat" --form-string "text=$msg" \
    "https://api.telegram.org/bot$token/sendMessage" >/dev/null || log "Telegram alert failed to send"
}
fail() { trap - ERR; alert "$1"; exit 1; }
trap 'rc=$?; trap - ERR; alert "line $LINENO exited $rc"; exit 1' ERR

log "drive backup start (dry=$DRY remote=$REMOTE)"
command -v sqlite3 >/dev/null || fail "sqlite3 CLI missing (apt-get install -y sqlite3)"
[ "$DRY" = 1 ] || command -v rclone >/dev/null || fail "rclone missing"
mkdir -p "$WORK"

# 1. Consistent snapshot per DB + integrity check before anything leaves the box.
out=()
for pair in $DBS; do
  label="${pair%%=*}"; db="${pair#*=}"
  [ -f "$db" ] || fail "$label: $db not found"   # sqlite3 would silently create an empty DB
  snap="$WORK/$label-$TS.db"
  rm -f "$snap" "$snap.gz"
  sqlite3 "$db" ".backup '$snap'"                 # online backup API: consistent under WAL, no downtime
  check=$(sqlite3 "$snap" "PRAGMA integrity_check;")
  [ "$check" = "ok" ] || fail "$label integrity_check: $(echo "$check" | head -c 200)"
  gzip -f "$snap"
  out+=("$snap.gz")
  log "$label ok ($(du -h "$snap.gz" | cut -f1))"
done

# 2. Non-DB state. DB files are excluded: live ones are snapshotted above, the rest are old copies.
files=()
for p in $FILES; do if [ -e "$p" ]; then files+=("$p"); fi; done
if [ "${#files[@]}" -gt 0 ]; then
  tarball="$WORK/htp-files-$TS.tar.gz"
  # tar exit 1 = "file changed as we read it" (Zalo session writes); anything worse is fatal
  tar --force-local -czf "$tarball" --exclude='*.db' --exclude='*.db-wal' --exclude='*.db-shm' --exclude='*.db.gz' \
    --exclude='*.bak*' "${files[@]}" || [ $? -eq 1 ] || fail "tar of files failed"
  out+=("$tarball")
  log "files ok ($(du -h "$tarball" | cut -f1))"
fi

# 3. Upload: daily always, weekly on Sundays, monthly on the 1st.
dest="daily"
if [ "$(date +%u)" = 7 ]; then dest+=" weekly"; fi
if [ "$(date +%d)" = 01 ]; then dest+=" monthly"; fi
for d in daily weekly monthly; do run rclone mkdir "$REMOTE$d"; done   # rclone delete errors on a missing dir
for d in $dest; do
  for f in "${out[@]}"; do run rclone copy "$f" "$REMOTE$d/"; done
done
log "uploaded to: $dest"

# 4. Retention: 14 daily / 8 weekly / 12 monthly.
run rclone delete --min-age 14d "${REMOTE}daily/"
run rclone delete --min-age 56d "${REMOTE}weekly/"
run rclone delete --min-age 365d "${REMOTE}monthly/"
log "pruned remote (14d / 56d / 365d)"

if [ "$DRY" = 0 ]; then rm -f "${out[@]}"; fi   # the plaintext copies on the box are /opt/backups' job
log "drive backup done"

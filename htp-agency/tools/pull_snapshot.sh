#!/usr/bin/env bash
# Pull a read-only snapshot of the live HTP CRM (VPS) into product/htp-crm/data/ (gitignored).
# Keeps only the newest snapshot: each one holds real customer data.
set -euo pipefail
cd "$(dirname "$0")/../.."
SSH=(-i ~/.ssh/vps_key -o BatchMode=yes -o ConnectTimeout=15)
HOST=root@187.77.133.39
OUT=product/htp-crm/data/prod-snapshot-$(date +%F).db

ssh "${SSH[@]}" "$HOST" 'python3 -c "
import sqlite3
src = sqlite3.connect(\"file:/opt/htp-crm/data/htp.db?mode=ro\", uri=True)
dst = sqlite3.connect(\"/tmp/htp-snap.db\")
src.backup(dst)
dst.close()"'
rm -f "$OUT" "$OUT-shm" "$OUT-wal"   # a stale -wal would be replayed onto the fresh copy
scp "${SSH[@]}" "$HOST:/tmp/htp-snap.db" "$OUT"
ssh "${SSH[@]}" "$HOST" 'rm -f /tmp/htp-snap.db'
ls -1t product/htp-crm/data/prod-snapshot-*.db | tail -n +2 | while read -r f; do rm -f -- "$f" "$f-shm" "$f-wal"; done
echo "snapshot: $OUT"

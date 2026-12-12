#!/usr/bin/env bash
# Local test of backup-drive.sh --dry-run with a temp DB: no rclone, no Telegram, no VPS.
# Run: bash product/htp-crm/scripts/test-backup-drive.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
tu="$(mktemp -d)"; t="$tu"; trap 'rm -rf "$tu"' EXIT
command -v cygpath >/dev/null && t="$(cygpath -m "$tu")"   # Windows Python needs C:/ paths (PATH keeps $tu)
PY="$(command -v python || command -v python3)"
ok() { echo "PASS: $*"; }
die() { echo "FAIL: $*"; echo "$out"; exit 1; }

# No sqlite3 CLI (e.g. Windows): shim the two calls the script makes with Python's sqlite3.
if ! command -v sqlite3 >/dev/null; then
  mkdir "$t/bin"
  cat > "$t/bin/shim.py" <<'EOF'
import sqlite3, sys
con = sqlite3.connect(sys.argv[1])
if sys.argv[2].startswith(".backup"):
    con.backup(sqlite3.connect(sys.argv[2].split(None, 1)[1].strip("'\"")))
else:
    for row in con.execute(sys.argv[2]): print("|".join(map(str, row)))
EOF
  printf '#!/usr/bin/env bash\nexec "%s" "%s" "$@"\n' "$PY" "$t/bin/shim.py" > "$t/bin/sqlite3"
  chmod +x "$t/bin/sqlite3"; export PATH="$tu/bin:$PATH"
fi

"$PY" -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute('pragma journal_mode=wal'); c.execute('create table k(id integer primary key, ten text)'); c.executemany('insert into k(ten) values (?)', [('Khách %d' % i,) for i in range(500)]); c.commit()" "$t/src.db"
mkdir "$t/files"; echo "FAMILY_PASSWORD=x" > "$t/files/.env"; echo "old" > "$t/files/old.db"
export WORK="$t/work" FILES="$t/files" ENV_FILE="$t/none.env" REMOTE="gdrive-crypt:"
day="$(date +%F)"

# 1. Happy path
out=$(DBS="test=$t/src.db" bash "$here/backup-drive.sh" --dry-run 2>&1) || die "dry run exited non-zero"
echo "$out" | grep -q "DRY: rclone copy .*test-$day.db.gz gdrive-crypt:daily/" || die "no daily upload of the DB"
echo "$out" | grep -q "DRY: rclone copy .*htp-files-$day.tar.gz gdrive-crypt:daily/" || die "no daily upload of files tar"
echo "$out" | grep -q "DRY: rclone delete --min-age 14d gdrive-crypt:daily/" || die "no daily pruning"
echo "$out" | grep -q "DRY: rclone delete --min-age 365d gdrive-crypt:monthly/" || die "no monthly pruning"
echo "$out" | grep -q "would alert" && die "alert on a good run"
n=$("$PY" -c "import gzip,sqlite3,sys,shutil; shutil.copyfileobj(gzip.open(sys.argv[1]), open(sys.argv[2],'wb')); c=sqlite3.connect(sys.argv[2]); print(c.execute('pragma integrity_check').fetchone()[0], c.execute('select count(*) from k').fetchone()[0])" "$t/work/test-$day.db.gz" "$t/restored.db")
[ "$n" = "ok 500" ] || die "snapshot restore gave '$n'"
tar --force-local -tzf "$t/work/htp-files-$day.tar.gz" | grep -q "files/.env" || die ".env not in files tar"
tar --force-local -tzf "$t/work/htp-files-$day.tar.gz" | grep -q "old.db" && die "*.db leaked into files tar"
ok "dry run: snapshot restores (integrity ok, 500 rows), uploads + pruning planned, .env tarred, .db excluded"

# 2. Missing DB -> non-zero + alert
if out=$(DBS="test=$t/missing.db" bash "$here/backup-drive.sh" --dry-run 2>&1); then die "missing DB exited 0"; fi
echo "$out" | grep -q "DRY: would alert Telegram: .*not found" || die "no alert for missing DB"
[ -e "$t/missing.db" ] && die "script created the missing DB"
ok "missing DB: exit non-zero + alert, nothing created"

# 3. Garbage DB -> non-zero + alert, nothing uploaded
echo "this is not a database" > "$t/bad.db"
if out=$(DBS="test=$t/bad.db" bash "$here/backup-drive.sh" --dry-run 2>&1); then die "garbage DB exited 0"; fi
echo "$out" | grep -q "DRY: would alert Telegram" || die "no alert for garbage DB"
echo "$out" | grep -q "rclone copy" && die "uploaded despite failure"
ok "garbage DB: exit non-zero + alert, no upload"
echo "ALL PASS"

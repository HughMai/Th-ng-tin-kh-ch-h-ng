# Off-box backups to Google Drive: plan

Written 2026-12-05 from read-only checks on `hermes` (02:47 UTC) and the repo.
Nothing here is installed yet. Script: `product/htp-crm/scripts/backup-drive.sh`.
Its test: `product/htp-crm/scripts/test-backup-drive.sh`.

## 1. Current state, as found

**What runs, and when**
- `/etc/cron.d/htp-backup`: `0 2 * * * root /opt/backup-local.sh >> /var/log/htp-backup.log 2>&1`. The server clock is UTC, so this is 09:00 in Cần Thơ. Root's own crontab is empty.
- `/opt/backup-local.sh` (repo copy: `product/htp-thuchi/scripts/backup-local.sh`):
  1. Runs `VACUUM INTO` through `docker exec <container> python` for `htp-crm-app:data/htp.db` and `thuchi-app:data/thuchi.db`, then `docker cp` + gzip into `/opt/backups/<app>-YYYY-MM-DD.db.gz`.
  2. Sends both files to Telegram via `/opt/send-telegram-backup.sh`, which reads `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS` from `/docker/hermes-agent-5c1k/data/.env` (the Hostinger Hermes agent's env file).
  3. Tars the Thu Chi receipt photos (`/opt/htp-thuchi/data/anh`) added since the `.anh-sent` marker and sends them too.
  4. Deletes `*.db.gz` and `*.tar` older than 30 days.
- Last run: 2026-12-05 02:00:07, `backup done`, both Telegram sends succeeded.
- `product/htp-crm/scripts/backup.sh` (rclone to Drive) and section 2 of `BACKUP-RUNBOOK.md` exist but were never set up. rclone v1.60.1 is installed at `/usr/bin/rclone`, but there is no `rclone.conf`. The host has `python3` but no `sqlite3` CLI.

**Sizes and growth**

| Item | Now | Trend |
|---|---|---|
| `htp.db` (CRM), raw | 438 KB | |
| CRM daily `.db.gz` | 80.7 KB (Dec 5) | 53.3 KB on Nov 5: about +50% a month, roughly +0.9 KB/day |
| `thuchi.db`, raw / gz | 77 KB / 6.8 KB | in real use since Nov 30 |
| Photo tar per batch | ~650 KB | grows with each receipt photo |
| `/opt/backups` total | 3.4 MB | 30 days kept |
| Disk | 23 GB free of 48 GB | |

**Retention**: 30 days on the VPS. The Telegram chat keeps everything, with no structure. The PC copy (`scripts/pull-backups.ps1`, run by hand) keeps 30 days.

**Not covered by any off-box copy**
- `/opt/htp-crm/data/chu-ky.png` (the signature printed on quotes), `data/catalog/`, `data/zalo_tokens.json`.
- `.env` for `htp-crm` and `htp-thuchi`: `FAMILY_PASSWORD`, `SESSION_SECRET`, `WEB_LEAD_TOKEN` (has to match Vercel's `CRM_WEBHOOK_TOKEN`), the FB/Messenger secrets, the Thu Chi token.
- `docker-compose.yml` and `Dockerfile` for both apps, and `/opt/caddy/Caddyfile`.
- The Zalo bot sessions: `/opt/htp-crm/data-bot` (13 MB, DM bot) and `data-bot-group` (32 KB, group bot). Lose them and someone has to log in again by QR on the family's phone.
- The Caddy certificates and ACME account, in the docker volume `speed-to-lead_caddy_data`. That volume is named after a project that has been shut down, so a `docker volume prune` or `compose down -v` would delete it. Caddy issues new certificates by itself, so this is low risk.
- `/docker/hermes-agent-5c1k/data/.env`, which the backup's own Telegram step depends on.
- Code on the VPS is assumed to match git (deploys go out by scp). Nobody has checked; there are dozens of `*.bak-*` files next to the live code.

## 2. Gaps and risks, ranked

1. **Failures are silent.** Both Telegram sends end in `|| true`. `send-telegram-backup.sh` also exits 0 without sending anything when the token or chat id comes back empty (there is no `else`). Nothing alerts anyone. The only sign of trouble is a message that never arrives, and someone has to notice that. The off-box copy also depends on the env file path of a third-party container (`hermes-agent-5c1k`). If Hostinger redeploys that agent under a new name, off-box backups stop and nobody hears about it.
2. **No backup has ever been restored, and no snapshot is checked.** Neither `history/sessions.md` nor `decisions/log.md` records a restore. No script runs `PRAGMA integrity_check`. A corrupted live DB would keep producing corrupted backups, and after 30 days the last good one would be deleted.
3. **Rebuilding after losing the VPS is slow.** The DB comes back in minutes, but the `.env` secrets, the signature, the catalog, the Zalo sessions and the compose files are all gone. Website lead capture also stays broken until a new `WEB_LEAD_TOKEN` is set on both sides.
4. **The only off-box copy is unencrypted and sits in a chat.** Every customer name, phone number and price goes in plain text to a Telegram bot whose token is shared with an AI agent. Restoring means scrolling the chat and downloading by hand.
5. **The Telegram 50 MB cap does not threaten the databases soon.** At the current growth the CRM file would take years to reach it. The photo tar is what will hit it first: the script's own comment puts the limit at about 150 photos between two runs.
6. **The WAL question is settled.** Every scheduled snapshot uses `VACUUM INTO` through Python inside the container, which is consistent under WAL. None is a raw file copy. Same-day re-runs overwrite that day's file (the Nov 12, 17, 18, 21 and 23 timestamps show this happened), which is minor.

## 3. Drive sync design

**OAuth, not a service account.** Service accounts have no Drive storage of their own. On a personal Gmail they can only upload into a Shared Drive, and Shared Drives need Google Workspace, so with the account used here the uploads would fail with `storageQuotaExceeded`. Use OAuth with your own client ID and the `drive.file` scope, so rclone can only see files it created.
- Gotcha: if the OAuth app stays in **Testing**, Google expires its refresh token after 7 days and the backup dies on day 8. Click **Publish app**. `drive.file` is a non-sensitive scope, so publishing needs no Google review.
- Fallback: leave `client_id` blank to use rclone's shared client. It works, but it is shared and sometimes rate-limited.

**Encryption.** An rclone `crypt` remote called `gdrive-crypt` wraps `gdrive:htp-backups`, with file names encrypted too. Keep the two crypt passwords in your password manager, and keep a copy of `rclone.conf` on your PC. If you lose them, the backups cannot be read.

**What gets uploaded each night**
- `htp-crm-YYYY-MM-DD.db.gz` and `htp-thuchi-YYYY-MM-DD.db.gz`: made with `sqlite3 .backup` on the host against the bind-mounted files (same inode, same locks as the container), checked with `PRAGMA integrity_check`, then gzipped.
- `htp-files-YYYY-MM-DD.tar.gz`: everything in the "not covered" list above that lives on the box, minus DB files. It is about 15 MB and is encrypted by crypt.

**Retention**: 14 daily, 8 weekly (Sundays), 12 monthly (the 1st), kept in `daily/`, `weekly/` and `monthly/` and pruned by age with `rclone delete --min-age 14d / 56d / 365d`. About 34 sets × ~15 MB, roughly 0.5 GB, which fits the free 15 GB.

**Alerts**: any failing step sends a Telegram message with `sendMessage`, using the same two variables from the same env file, and exits 1. If the env file is missing or empty, the script still exits 1 (cron logs it) and does not pretend to succeed.

**Cron line** (`/etc/cron.d/htp-backup-drive`). It runs 30 minutes after the Telegram job so the two never overlap:

```
30 2 * * * root /opt/backup-drive.sh >> /var/log/htp-backup-drive.log 2>&1
```

Keep the Telegram job running alongside it for 2 weeks. Then decide whether Telegram keeps only the failure alerts.

This replaces `product/htp-crm/scripts/backup.sh` and section 2 of `BACKUP-RUNBOOK.md`. Those were never installed, covered only the CRM, and uploaded without encryption. Once this one is live, delete them, or point them here.

Tested locally: `bash product/htp-crm/scripts/test-backup-drive.sh` covers a dry run on a temp WAL DB (the snapshot restores with integrity `ok` and all rows present, uploads and pruning are planned, `.env` is in the tar, `*.db` is left out), plus a missing DB and a garbage DB (both exit non-zero, both alert, nothing is uploaded). Without the `sqlite3` CLI (Windows), the test swaps in a small Python stand-in.

### One-time steps (Hughie does these; nothing has been done yet)

1. On the PC: `winget install Rclone.Rclone`
2. Go to https://console.cloud.google.com, signed in with the Google account that should own the backups. Create a new project `htp-backup`. Under **APIs & Services → Library**, enable **Google Drive API**.
3. Open **OAuth consent screen**: user type **External**, app name `htp-backup`, your email in both email fields, add the scope `.../auth/drive.file`, add yourself as a test user, save. Then click **Publish app → Confirm** (status should read *In production*).
4. Under **Credentials → Create credentials → OAuth client ID**, choose type **Desktop app**, name it `rclone`. Copy the client ID and secret into your password manager.
5. On the PC: `rclone authorize "drive" "<CLIENT_ID>" "<CLIENT_SECRET>"`. A browser opens; approve it. If Google warns that the app is unverified, choose **Advanced → Go to htp-backup**. Copy the whole `{"access_token":...}` blob it prints.
6. On the VPS: `ssh hermes`, then `apt-get install -y sqlite3`.
7. On the VPS: `rclone config`:
   - `n` → name `gdrive` → storage `drive` → paste the client_id and client_secret → scope `drive.file` → root_folder_id blank → service_account_file blank → advanced `n` → auto config `n` → paste the token blob from step 5 → shared drive `n` → `y`.
   - `n` → name `gdrive-crypt` → storage `crypt` → remote `gdrive:htp-backups` → filename_encryption `standard` → directory_name_encryption `true` → password `g` (generate, 128 bits), **write it down** → password2 `g`, **write it down** → `y`.
   - `q`. Then `chmod 600 /root/.config/rclone/rclone.conf`.
8. Check it: `rclone mkdir gdrive-crypt:daily && rclone lsd gdrive-crypt:` (should show `daily`, no error).
9. Copy the config to the PC for restores: `scp hermes:/root/.config/rclone/rclone.conf "$env:APPDATA\rclone\rclone.conf"`
10. Deploy the script (repo root):
    `scp product/htp-crm/scripts/backup-drive.sh hermes:/opt/backup-drive.sh`
    `ssh hermes "chmod 700 /opt/backup-drive.sh && /opt/backup-drive.sh --dry-run && /opt/backup-drive.sh"`
    Then `ssh hermes "rclone lsl gdrive-crypt:daily"` should list three files dated today.
11. Schedule it: `ssh hermes "echo '30 2 * * * root /opt/backup-drive.sh >> /var/log/htp-backup-drive.log 2>&1' > /etc/cron.d/htp-backup-drive"`
12. Test the alert once: `ssh hermes "DBS=htp-crm=/nonexistent.db /opt/backup-drive.sh"` should exit 1 and send a Telegram message starting with `❌ HTP Drive backup FAILED`.
13. Do the restore drill in section 4, then put it on the calendar every month.

## 4. Restore drill (Windows PC, PowerShell, from the repo root)

Proves the newest Drive backup decrypts, passes integrity, and boots the CRM. It does not touch your dev `data/htp.db`, because the app reads `DB_PATH`.

```powershell
$d = "$env:TEMP\htp-restore"; New-Item -ItemType Directory -Force $d | Out-Null
rclone lsl gdrive-crypt:daily                                   # pick the newest date
$day = (Get-Date).ToString("yyyy-MM-dd")                         # or the date you picked
rclone copy "gdrive-crypt:daily/htp-crm-$day.db.gz"    $d
rclone copy "gdrive-crypt:daily/htp-thuchi-$day.db.gz" $d
rclone copy "gdrive-crypt:daily/htp-files-$day.tar.gz" $d
python -c "import gzip,shutil,sys; [shutil.copyfileobj(gzip.open(f), open(f[:-3],'wb')) for f in sys.argv[1:]]" "$d\htp-crm-$day.db.gz" "$d\htp-thuchi-$day.db.gz"
python -c "import sqlite3,sys; [print(f, sqlite3.connect(f).execute('pragma integrity_check').fetchone()[0], sqlite3.connect(f).execute('select count(*) from sqlite_master').fetchone()[0], 'tables') for f in sys.argv[1:]]" "$d\htp-crm-$day.db" "$d\htp-thuchi-$day.db"
tar -tzf "$d\htp-files-$day.tar.gz" | Select-Object -First 20     # .env, chu-ky.png, zalo session present?

# Boot the CRM on the restored copy
cd product\htp-crm
$env:DB_PATH = "$d\htp-crm-$day.db"; $env:COOKIE_INSECURE = "1"
.venv\Scripts\python.exe -m uvicorn app:app --port 8011
# second window:
curl.exe -s http://localhost:8011/health                         # expect OK
# browser: http://localhost:8011/login, log in, check that yesterday's báo giá / đơn hàng are there
```

Pass means: integrity says `ok` for both, `/health` answers, and the newest real order is visible. Stop uvicorn, then `Remove-Item -Recurse $d` (it holds customer data). Log the date and the result in `history/sessions.md`.

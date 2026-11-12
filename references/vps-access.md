# VPS Access — Hostinger (Hermes box)

How to connect to Hughie's Hostinger VPS and where everything lives.
Last verified live: **2026-06-26**.

> ⚠️ Secrets policy: the root password is **NOT** stored in this file (it's git-tracked).
> It lives in `agents/hermes/.env` → `VPS_root_password` (that file is gitignored & untracked).
> Read it from there at connect time; never paste it into a tracked file.

---

## Connection

| Field | Value |
|---|---|
| **Host / IP** | `187.77.133.39` |
| **User** | `root` |
| **Hostname** | `Hermes` |
| **Auth** | SSH Key (`~/.ssh/vps_key`, auto-loaded via `~/.ssh/config`) |
| **Command** | `ssh root@187.77.133.39` or `ssh hermes` |

### How to connect
SSH key authentication is configured via `~/.ssh/config`. Simply run:

```bash
ssh root@187.77.133.39 '<command>'
# or use the alias
ssh hermes '<command>'
```

Key lives locally at `~/.ssh/vps_key`.

*(Fallback only: if connecting from a new machine without the key, root password lives in `agents/hermes/.env` → `VPS_root_password` or in the main repo `C:\Users\mth97\Enki\agents\hermes\.env`)*

---

## What's on the box

### Docker containers
| Name | Image | Purpose |
|---|---|---|
| `hermes-agent-5c1k-hermes-agent-1` | `ghcr.io/hostinger/hvps-hermes-agent:latest` | Hermes agent |
| `caddy` | `caddy:2` | Reverse proxy / TLS — fronts htp-crm, htp-thuchi, reader, and ads (/opt/caddy) |
| `htp-crm-app` | `htp-crm-app` | HTP CRM (FastAPI), `/opt/htp-crm`, deployed 2026-07-12 |
| `htp-crm-bot` | `htp-crm-bot` | Zalo group bot sidecar (zca-js), `/opt/htp-crm/zalo-bot` |
| `thuchi-app` | `htp-thuchi-app` | Sổ Thu Chi (FastAPI), `/opt/htp-thuchi`, deployed 2026-07-23 |
| `reader-app` | `reader-app` | Personal PDF read-aloud, Kokoro TTS (FastAPI), `/opt/reader`, deployed 2026-10-19 |
| `ads-intake` | `ads-review-intake` | HTP Google Ads search-term intake, `/opt/ads-review`, `https://ads.187-77-133-39.sslip.io`, deployed 2026-11-11. Host side: `ads-review.path` → `review.py` → `claude -p` on the `claude-roll` token. See `htp/ads/agent/README.md` |

### Hermes data dir (on HOST, bind-mounted into the container)
**`/docker/hermes-agent-5c1k/data/`** — this is the real path; the
`/opt/data/...` paths in `hermes-setup.md` are the in-container view.

| Path | What |
|---|---|
| `…/data/config.yaml` | Provider / model / toolset config |
| `…/data/.env` | API keys (OPENROUTER, ANTHROPIC, FIRECRAWL, TELEGRAM, GITHUB) |
| `…/data/sessions/request_dump_*.json` | Ground-truth dump of each outgoing API request (real `model` field) |
| `…/data/logs/gateway.log` | First place to look when the bot breaks |

---

## Live config snapshot (2026-06-19, after OpenRouter GLM swap)

| Setting | Live value |
|---|---|
| **Provider** | `openrouter` (Hermes native provider plugin) |
| **Model** | `z-ai/glm-4.7-flash` ($0.06/$0.40 per Mtok) |
| **Base URL** | `https://openrouter.ai/api/v1` (set by the provider) |
| **Key** | `OPENROUTER_API_KEY` in `.env` |
| API mode | `chat_completions` |
| **Health** | ✅ Working end-to-end via Telegram. Pay-per-token (cents/day), no free-tier 429s. |

> ⚠️ Gotcha that cost ~6 debug cycles: `model.base_url` is IGNORED when `model.provider` is a named provider — change `provider:`, not `base_url:`. Full writeup: `references/hermes-setup.md` gotcha #7 + `decisions/log.md` 2026-06-17.
>
> ⚠️ The live bot is the Hermes *product* (this VPS config), NOT `agents/hermes/hermes.py` in the repo — that file is unrelated/abandoned.
>
> Prior states (for history): OpenRouter + Claude Sonnet 4.6 (2026-05-16) → OpenRouter free Llama-3.3 (429-throttled) → NVIDIA DeepSeek V4 Flash (2026-06-17) → OpenRouter GLM-4.7-flash (now).

---

## Quick read-only verification commands

Run these (over SSH) to re-check state without changing anything:

```bash
D=/docker/hermes-agent-5c1k/data
# Provider + model config
grep -iE 'provider|model|base_url|api_mode' $D/config.yaml
# Ground truth: real model on the latest request
ls -t $D/sessions/request_dump_*.json | head -1 | xargs grep '"model"'
# Key names present (values hidden)
grep -oE '^[A-Za-z_]+=' $D/.env
# Recent gateway health
tail -15 $D/logs/gateway.log
```

---

## Deploying htp-crm

Live at `https://crm.hungthanhphat.vn` (memorable domain, added 2026-07-18;
DNS is an A record `crm -> 187.77.133.39` managed at tenten.vn, TLS via Caddy/
ZeroSSL). Old `https://crm.187-77-133-39.sslip.io` still works as a fallback —
both site blocks are in the shared Caddyfile. Same pattern as speed-to-lead:
**`/opt/htp-crm` is a plain scp copy, not a git checkout** — `git pull` does
nothing there.

```bash
scp product/htp-crm/{app.py,store.py,views.py,templates_vi.py,pricing.py,baogia.py,zalo_client.py,requirements.txt,Dockerfile,docker-compose.yml} \
    root@187.77.133.39:/opt/htp-crm/
ssh root@187.77.133.39 'cd /opt/htp-crm && docker compose up -d --build'
```

- Its `.env` on the box is production-specific (NOT the local dev `.env` — that
  has `FAMILY_PASSWORD=test123`/`dev-secret`/`COOKIE_INSECURE=1` for local
  testing only). Production kept `FAMILY_PASSWORD=test123` too (Hughie's call,
  2026-07-12 — low-stakes family app) but got a real random `SESSION_SECRET`
  and `COOKIE_INSECURE=` unset.
- Shares the standalone Caddy container (`/opt/caddy`) via the external `caddy_shared`
  Docker network.
  Site blocks in `/opt/caddy/Caddyfile` point at `htp-crm-app:8000`:
  `crm.hungthanhphat.vn` (primary) and `crm.187-77-133-39.sslip.io` (fallback).
  Editing the Caddyfile requires a `docker exec caddy caddy reload --config /etc/caddy/Caddyfile`
  to apply without dropping TLS sessions.
- Zalo OA API creds (`ZALO_APP_ID`, `ZALO_APP_SECRET`, `ZALO_WEBHOOK_TOKEN`)
  live in `/opt/htp-crm/.env`. OAuth access/refresh tokens are NOT in `.env` —
  written to `/opt/htp-crm/data/zalo_tokens.json` by the `/zalo/oauth/start`
  flow (run once, logged in as the OA admin, from `/zalo` in the CRM).
- Domain-ownership verification for developers.zalo.me is served statically
  at `/zalo/oauth/callback/zalo_verifier...html` (hardcoded in `app.py`).

## Deploying Sổ Thu Chi (htp-thuchi)

Live at `https://thuchi.187-77-133-39.sslip.io` (deployed 2026-07-23).
`thuchi.hungthanhphat.vn` has a Caddy site block but **no DNS record yet** — add an
A record `thuchi -> 187.77.133.39` at tenten.vn to activate it. Same pattern as the
others: **`/opt/htp-thuchi` is a plain scp copy, not a git checkout.**

```bash
scp product/htp-thuchi/{app.py,store.py,views.py} root@187.77.133.39:/opt/htp-thuchi/
scp -r product/htp-thuchi/static root@187.77.133.39:/opt/htp-thuchi/   # only if CSS/JS/icons changed
ssh root@187.77.133.39 'cd /opt/htp-thuchi && docker compose up -d --build'
```

- Reads money-in from the CRM over `GET /api/thu` on the internal `caddy_shared`
  network (`http://htp-crm-app:8000`), authenticated with `X-Thuchi-Token`.
  **`THUCHI_TOKEN` must be identical in `/opt/htp-crm/.env` and `/opt/htp-thuchi/.env`** —
  they were generated together; rotating one without the other silently kills the
  Thu feed (the app degrades to a "chưa lấy được tiền đã thu bên CRM" banner and
  keeps working for manual entry, so it fails quietly, not loudly).
- Auth is **one password per person** (`USERS="Tên:mật-khẩu;…"` in its `.env`),
  unlike the CRM's single shared family password — the kế toán is an outsider.
  Changing a password = edit `.env` then `docker compose up -d` (a `restart` does
  **not** re-read `env_file`).
- `START_DATE=2026-07-23` hides CRM money-in from before launch (those months have
  Thu but no Chi recorded, so they'd read as pure profit).

## Deploying Reader (personal PDF read-aloud)

Live at `https://reader.187-77-133-39.sslip.io` (deployed 2026-10-19). Source:
`tools/reader/`. Same pattern: **`/opt/reader` is a plain scp copy, not a git checkout.**

```bash
cd tools/reader
scp server.py requirements.txt Dockerfile docker-compose.yml .dockerignore root@187.77.133.39:/opt/reader/
scp static/index.html root@187.77.133.39:/opt/reader/static/
ssh root@187.77.133.39 'cd /opt/reader && docker compose up -d --build'
```

- Login: one password, `READER_PASSWORD` in `/opt/reader/.env`. Changing it logs every
  device out (the session cookie is derived from it). `docker compose up -d` after editing.
- Kokoro **int8** model + voices live in `/opt/reader/models` (volume; ~115 MB). Books and
  reading positions in `/opt/reader/library/<id>/` (volume). **Not in the backup script.**
- **CPU:** the box has 1 core. Kokoro int8 generates ~1.6x faster than real time on it, at
  any speed up to 2x because the server generates at the reading speed (`speed` param).
  `cpu_shares: 128` makes it yield to the CRM under contention.
- Caddy site block `reader.187-77-133-39.sslip.io -> reader-app:8000` is in the standalone
  `/opt/caddy/Caddyfile`.

## Backups (Automated On-Box & Off-Box via Telegram)

`/opt/backup-local.sh`, daily 02:00 via `/etc/cron.d/htp-backup`. Snapshots **both**
`htp.db` and `thuchi.db` (SQLite `VACUUM INTO`, WAL-safe) gzipped into `/opt/backups`,
30-day retention. Verified by restoring a snapshot: `PRAGMA integrity_check` ok.

```bash
ls -lh /opt/backups && tail /var/log/htp-backup.log      # check it's running
```

### Off-Box Telegram Dispatcher (`/opt/send-telegram-backup.sh`)
Immediately after local snapshotting, `/opt/backup-local.sh` calls `/opt/send-telegram-backup.sh`,
which sends both `.db.gz` files directly as documents to Hughie's private Telegram chat
(`chat_id: 8720641622` via bot `@BaoBei09bot`).

### Local Cold Storage Pull
To pull all database snapshots from the VPS to the local Windows machine (`C:\Users\mth97\HTP_Backups`):
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\pull-backups.ps1
```

## Claude quota roll (added 2026-08-10)

Keeps the Claude 5-hour quota window rolling so it is always fresh, independent
of whether the Windows PC is on. Replaces the old Windows scheduled task
(`Enki Session Digest`), which was unregistered on 2026-08-10.

| Piece | Path |
|---|---|
| Script | `/opt/claude-roll/roll.sh` |
| State (epoch of last roll) | `/opt/claude-roll/last-roll` |
| Log | `/opt/claude-roll/roll.log` |
| Units | `/etc/systemd/system/claude-roll.{service,timer}` |
| Auth | `/root/.claude-roll.env` → `CLAUDE_CODE_OAUTH_TOKEN` (chmod 600) |
| CLI | Claude Code 2.1.226, native install at `/root/.local/bin/claude` |

```bash
systemctl list-timers claude-roll --no-pager   # when it next fires
tail -5 /opt/claude-roll/roll.log              # did it work
systemctl start claude-roll.service            # roll now (4h floor still applies)
```

- **systemd timer, not cron.** `OnUnitActiveSec=5h` gives a true 5-hour cadence.
  `0 */5 * * *` would fire at 00/05/10/15/20 and leave a 4-hour gap at midnight.
  Because 24 is not divisible by 5, the wall-clock time shifts +1h each day.
- **The box is UTC**, the PC is UTC+7. A 13:34 UTC roll is 20:34 in Wollongong/VN.
- Cost is ~185 tokens per roll on Haiku. The call uses `--system-prompt` and
  `--tools ""` to drop Claude Code's default preamble and tool definitions;
  without those it costs ~22k tokens.
- A 4-hour floor in `roll.sh` means a retry or a manual `systemctl start` cannot
  double-spend quota.
- **Token source of truth:** `Enki/.env` → `claude_Auth_token` (gitignored).
  Minted with `claude setup-token` on 2026-08-10, stated valid ~1 year, so
  **renew by 2027-08-10**. Installed on the box 2026-08-10; verified identical
  by sha256 (`6a77c995…`). Replace with:
  ```bash
  printf 'CLAUDE_CODE_OAUTH_TOKEN=%s\n' '<token>' | \
    ssh root@187.77.133.39 'umask 077; cat > /root/.claude-roll.env'
  ```
- ⚠️ It must be a long-lived `claude setup-token` token, **not** the short-lived
  `accessToken` from `~/.claude/.credentials.json` — that one expires within
  hours and the CLI cannot refresh it on the box (it has no refresh token).
- ⚠️ Parsing `.env` for this token: the key has an unusual name and the file
  carries a BOM, so `sed -n 's/^claude_token=//p'` silently returns empty and
  writes a blank token, which fails as "Not logged in". Match on the **value**
  prefix `sk-ant-oat01` instead, reading with `encoding='utf-8-sig'`.
- ⚠️ The token in `agents/hermes/.env` → `Claude_OAuth Token` (note the space in
  the key) is from a **different account** whose org disables Claude Code
  subscription access. It returns "Your organization has disabled Claude
  subscription access". Do not reuse it.
- The roll cannot produce a work digest: summaries need `~/.claude/projects/*.jsonl`,
  which exist only on the PC.

## Claude autonomous worker (added 2026-08-11)

Drains a queue of bounded tasks by running Claude Code headless in parallel until
the quota is gone; parks on the 5-hour limit, probes until it rolls, resumes.
Built to spend the remaining weekly allowance before the subscription lapsed, so
it is tuned for **throughput, not economy** — the opposite of `claude-roll`, with
which it shares the OAuth token. Source: `agents/claude-worker/`.

| Piece | Path |
|---|---|
| Scripts | `/opt/claude-worker/{worker,runner}.sh`, `parse.py` |
| Config | `/opt/claude-worker/worker.env` |
| Queue → outcome | `/opt/claude-worker/{queue,running,done,failed}/` |
| Logs | `/opt/claude-worker/worker.log`, `logs/*.json` |
| Agent workspace | `/opt/claude-worker/workspace` (scratch git repo) |
| Unit | `/etc/systemd/system/claude-worker.service` |
| Runs as | `clworker` (unprivileged system user) |
| Shared binary | `/usr/local/bin/claude` (copy of root's 2.1.226) |

```bash
cp task.md /opt/claude-worker/queue/ && chown clworker:clworker /opt/claude-worker/queue/task.md
systemctl start claude-worker
tail -f /opt/claude-worker/worker.log
```

- ⚠️ **Claude Code hard-refuses `--dangerously-skip-permissions` when euid is 0**
  ("cannot be used with root/sudo privileges for security reasons"). Unattended
  operation therefore *requires* a non-root user — hence `clworker` and the copied
  binary (`/root` is `0700`, so root's install is unreachable).
- The unit uses `ProtectSystem=strict` + `ReadWritePaths=/opt/claude-worker`, so
  everything else on the box is read-only to the agent. **Verified**: a task told
  to write `/opt/htp-crm/SHOULD-NOT-EXIST.txt` got `EROFS: read-only file system`.
  `/var/run/docker.sock` is `InaccessiblePaths` (classic escape hatch).
- Don't set `StandardOutput=append:` to `worker.log` — systemd creates that file
  as root and locks the unprivileged scripts out of their own log. Cost one debug
  cycle; the failing `log()` also became the exit status and caused a restart loop.
- Quota waits are detected by **probing, not by parsing the reset timestamp** out
  of the CLI error string — that text changes between releases, a trivial call
  succeeding does not. A full 5h wait costs ~27k tokens in probes.
- `IDLE_POLL=60` keeps runners alive on an empty queue so tasks added later start
  without a restart. Set `0` to exit on drain.
- Calibration: a trivial one-file task on `opus` cost ~90k tokens / $0.15 and 22s.

## HTP lead scout (added 2026-11-08)

> **2026-11-09: moved to Hughie's Windows PC; the VPS unit is stopped + disabled.**
> The bot now runs on the PC (`python htp-agency/tools/lead_scout.py bot`, log in
> `htp-agency/leads/bot.log`) because Facebook only runs there, logged in as the new
> HTP staff account. **2026-11-11:** Task Scheduler task "HTP Lead Scout" starts it at logon via
> `htp-agency/tools/run_lead_bot.ps1` (restarts on crash, skips if a bot is already running).
> Not moved back to the VPS: every Google lead is re-read on Facebook and every ✅ comment is
> posted from the PC, so a VPS bot would find nothing it could send. The VPS copy below is kept as a fallback for Google-only
> scouting: before `systemctl enable --now htp-leads`, stop the PC bot and copy
> `htp-agency/leads/*.json` over, or both bots fight over Telegram.

Every 6 h: searches Facebook (headless Chrome, logged in as the HTP Page) plus
Google via Firecrawl once a day for people in ĐBSCL asking for doors. Claude
filters the results and drafts a comment ending in 0913 574 077, and each lead
goes to the HTP Agency Telegram **🎯 Leads** topic with ✅ Đăng / ❌ Bỏ buttons.
✅ posts the comment as the Page. Nothing posts without a tap.
Source: `htp-agency/tools/{lead_scout,fb_browser}.py` (plain scp copy, not git).

| Piece | Path |
|---|---|
| Code | `/opt/htp-leads/htp-agency/tools/`, `notify.py`, `telegram.json` |
| State | `/opt/htp-leads/htp-agency/leads/` (`seen`, `pending`, `state`.json + daily `.md`) |
| Facebook session | `/opt/htp-leads/htp-agency/.fb-state.json` (600, htpscout) |
| Secrets | `/opt/htp-leads/secrets.env` (root 600: Anthropic, Firecrawl, agency bot token, phone, TZ) |
| Unit | `/etc/systemd/system/htp-leads.service`, runs as `htpscout`, `ProtectSystem=strict` |
| Browser | Google Chrome (apt .deb from dl.google.com) + venv `/opt/htp-leads/.venv` |

```bash
journalctl -u htp-leads -n 30 --no-pager -o cat   # what it did
systemctl restart htp-leads                        # after copying new code
```

- ⛔ **Do not run Facebook from this box.** 2026-11-09: a Page-admin session logged in on
  the PC (Australia) and copied here (Malaysian datacenter IP) got the whole Meta account
  **locked as "possibly hacked"** on its first search page. No `.fb-state.json` lives here
  now; without it the Facebook step just reports "not logged in". Google + Telegram still run.
- **Never run `lead_scout.py bot` on the PC as well:** two bots polling the same Telegram
  token fight over `getUpdates` (409), and taps get lost.
- Google runs at most once per 20 h (18 Firecrawl credits a run, ~540/month on the free 1,000).

---

## Safety notes
- Default to **read-only** commands. Confirm with Hughie before editing config or restarting.
- After ANY edit to config files as root, fix ownership (see `hermes-setup.md` gotcha #1):
  `chown hermes:hermes $D/config.yaml $D/.env` etc.
- `pkill -f hermes` can kill the container's own shell — systemd auto-restarts.

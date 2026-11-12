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
| **Auth** | password (in `agents/hermes/.env` → `VPS_root_password`) |
| **Command** | `ssh root@187.77.133.39` |

### How to connect non-interactively from this Windows box
No `sshpass`, `plink`, or `setsid` available. Use OpenSSH's `SSH_ASKPASS_REQUIRE=force`
(works without a TTY). Run via the Bash tool:

```bash
cat > /tmp/askpass.sh <<'EOF'
#!/bin/sh
printf '%s\n' "$SSH_PW"
EOF
chmod +x /tmp/askpass.sh
export SSH_PW='<paste VPS_root_password from agents/hermes/.env>'
export SSH_ASKPASS=/tmp/askpass.sh
export SSH_ASKPASS_REQUIRE=force
ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 \
    -o PreferredAuthentications=password -o PubkeyAuthentication=no \
    root@187.77.133.39 '<command>'
```

> TODO (better): add an SSH key to the box (`~/.ssh/authorized_keys`) so future
> logins are keyed, not password-based. Then rotate the root password.

---

## What's on the box

### Docker containers
| Name | Image | Purpose |
|---|---|---|
| `hermes-agent-5c1k-hermes-agent-1` | `ghcr.io/hostinger/hvps-hermes-agent:latest` | Hermes agent |
| `speed-to-lead-app-1` | `speed-to-lead-app` | Speed-to-lead demo (FastAPI) |
| `speed-to-lead-caddy-1` | `caddy:2` | Reverse proxy / TLS — fronts both speed-to-lead AND htp-crm (shared, see below) |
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

## Speed-to-lead live voice snapshot (2026-06-27)

The live speed-to-lead app is deployed at `https://stl.187-77-133-39.sslip.io`
and runs inside Docker service `app` / container `speed-to-lead-app-1`.

Current live Deepgram Voice Agent config verified inside the restarted container:

| Layer | Live value |
|---|---|
| Listen | Deepgram `flux-general-en`, `version=v2`, `eot_threshold=0.65`, `eager_eot_threshold=0.45`, `eot_timeout_ms=1500` |
| Think | Anthropic hosted via Deepgram, `claude-haiku-4-5`, `temperature=0.3` |
| Speak | Deepgram Aura `aura-2-thalia-en` (female, American, clear; env `DEEPGRAM_VOICE`). Was `aura-2-theia-en` (the only female AU voice in Aura-2) — swapped 2026-06-27 after Hughie found it unclear on calls. Code default `aura-2-hyperion-en`. |
| Pre-connect | Deepgram WebSocket handshake pre-opened during Twilio's ring (env `VOICE_PRECONNECT=1`); latency log carries `preconnect=hit\|miss`. Kill switch: set `0` + recreate |
| Tool policy | `alert_owner` and `book_job` queue during the call; one consolidated owner SMS/Telegram summary sends after call end |
| Call close | Agent asks "Anything else I can help you with?"; if caller says no, short goodbye, wait about 2s, hang up, then flush owner actions |

Verification notes:
- Public `/health` returned `{"status":"ok"}` through Caddy.
- Inside-container `/health` returned `{"status":"ok"}`.
- `/voice/probe?key=$DASHBOARD_TOKEN` showed `Welcome` + `SettingsApplied` + greeting audio. Its JSON `ok:false` is expected until the probe stops looking for the older `Ready` event.
- Last deploy backups: `/opt/speed-to-lead/.bak/20260626-113123/`, `/opt/speed-to-lead/.bak/20260626-113803/`, and `/opt/speed-to-lead/.bak/preconnect/` (2026-06-27).
- `VOICE_DEBUG_EVENTS=0` (left at `1` during 2026-06-26 debugging — turned off 2026-06-27).

---

## Live tenant routing — read the on-box STATE.md first

**Authoritative live state lives on the box at `/opt/speed-to-lead/STATE.md`** — a timestamped state + changelog updated on every deploy. **Read it first next session** (`ssh root@187.77.133.39 'cat /opt/speed-to-lead/STATE.md'`) instead of re-running the full verification suite. The local repo's `tenants/*.json` are NOT authoritative — they go stale vs the box (that's how 224's real owner got misread on 2026-06-27: handoff said dave, box had rapidflow-plumbing).

Snapshot as of 2026-06-27 (always verify against STATE.md):

| Number | Routed to | voice | owner_mobile | quotes | calendar |
|---|---|---|---|---|---|
| `+61468089224` ("224") | **crown-st-auto** (Crown Street Auto) | yes | +61402129328 | never | pending OAuth |
| — | rapidflow-plumbing (demo) | yes | +61426601862 | ranges | yes |
| — | dave (Dave's Electrical, demo) | yes | env `ELECTRICIAN_MOBILE` | never | yes |

Routing = `find_by_number(To) or DEFAULT_TENANT` (`app.py:_resolve_tenant`) — whoever holds `twilio_number` in their tenant config gets the call. Webhook URLs are shared/global (`/twilio/voice`, `/twilio/sms`), so repointing a number is a tenant-config data change + rebuild, **not** a Twilio-console change.

**Convention (do this every deploy):** append a timestamped entry to `/opt/speed-to-lead/STATE.md` and refresh its current-state tables. Include what changed + verification state.

---

## Deploying the speed-to-lead app

⚠️ **`/opt/speed-to-lead` is NOT a git checkout** — it's a plain copy of `product/speed-to-lead-demo/`. `git pull` does nothing there. Deploy by copying source over SSH, then rebuilding:

```bash
# from the local product dir — copy env-agnostic SOURCE only.
# NEVER overwrite the VPS's own .env, ./data (sqlite volume), or ./Caddyfile.
scp voice_server.py voice_engine.py app.py twilio_io.py store.py workflow.py \
    report.py canary.py evals.py goal_loop.py requirements.txt pytest.ini \
    root@187.77.133.39:/opt/speed-to-lead/
# on the box: rebuild (a plain `restart` won't install new deps in requirements.txt)
ssh root@187.77.133.39 'cd /opt/speed-to-lead && docker compose up -d --build app'
```

- **Rebuild, don't restart**, whenever `requirements.txt` changed (`build: .` bakes deps at build time).
- **Tenant configs live only on the box** and can be stale vs local — e.g. `voice_answer` was missing from the VPS `tenants/dave.json` even though local had it. Check tenant flags after a deploy.
- Container is `speed-to-lead-app-1`; secrets are read from `/opt/speed-to-lead/.env` via compose `env_file`.
- Quick health from inside the container: `docker compose exec -T app python -c "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:8000/health').read())"`. Deepgram check (no call): `GET /voice/probe?key=$DASHBOARD_TOKEN` — a working connection shows `Welcome` + `SettingsApplied` + audio even though the JSON `ok` field reads false (the probe greps for a `Ready` event this API version doesn't send).
- *Future improvement:* make `/opt/speed-to-lead` a sparse/real git checkout of `AIS-OS` so deploys become `git pull && docker compose up -d --build`.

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
- Shares the speed-to-lead Caddy container via the external `caddy_shared`
  Docker network (created once: `docker network create caddy_shared`).
  `/opt/speed-to-lead/Caddyfile` has two added site blocks pointing at
  `htp-crm-app:8000`: `crm.hungthanhphat.vn` (primary) and
  `crm.187-77-133-39.sslip.io` (fallback), and
  `/opt/speed-to-lead/docker-compose.yml`'s `caddy` service has
  `networks: [default, caddy_shared]`. Editing the Caddyfile requires a
  `docker exec speed-to-lead-caddy-1 caddy reload --config /etc/caddy/Caddyfile`
  to actually apply — `docker compose up -d` alone does NOT reload it since the
  Caddyfile is bind-mounted and compose sees no config change (learned
  2026-07-18: `up -d` silently no-opped, had to reload explicitly inside the
  container).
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
  `cpu_shares: 128` makes it yield to speed-to-lead and the CRM under contention.
- Caddy site block `reader.187-77-133-39.sslip.io -> reader-app:8000` is in the shared
  `/opt/speed-to-lead/Caddyfile` (backup `Caddyfile.bak-20261019-*` from before it was added).

## Backups (added 2026-07-23 — there were NONE before)

`/opt/backup-local.sh`, daily 02:00 via `/etc/cron.d/htp-backup`. Snapshots **both**
`htp.db` and `thuchi.db` (SQLite `VACUUM INTO`, WAL-safe) gzipped into `/opt/backups`,
30-day retention. Verified by restoring a snapshot: `PRAGMA integrity_check` ok.

```bash
ls -lh /opt/backups && tail /var/log/htp-backup.log      # check it's running
```

> ⚠️ **On-box only.** Protects against app bugs and bad writes, **not** loss of the VPS.
> The off-box half (`/opt/htp-crm/scripts/backup.sh` → Google Drive via rclone) is
> **still not set up** — it needs an authorised rclone remote. Until then a dead box
> means a dead customer book and a dead money book.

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

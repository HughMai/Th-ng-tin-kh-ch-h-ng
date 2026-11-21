# Gmail + Calendar on Hermes — Setup Reference

Last working setup: **2026-06-19** (Google Workspace MCP → Hermes, Gmail read+send + Calendar read/write, working end-to-end via Telegram).

> ⚠️ Secrets policy: this file is git-tracked. **No client secret / tokens here.** The OAuth client_id + secret live in the project `.env` files (gitignored) and in the live MCP config on the VPS. Read them from there.

---

## What this is

Hermes (the product on the VPS) gains Gmail + Calendar by connecting — as an **MCP client** — to the **Google Workspace MCP server** ([taylorwilsdon/google_workspace_mcp](https://github.com/taylorwilsdon/google_workspace_mcp), PyPI `workspace-mcp`, run via `uvx`). The server speaks Google's APIs using **your own OAuth client**; no third party sees the data.

| Setting | Value |
|---|---|
| **MCP server name** | `google-workspace` (in Hermes `config.yaml`) |
| **Transport** | stdio (Hermes spawns it per the gateway lifetime) |
| **Launch wrapper** | `/opt/data/google-workspace-mcp.sh` → `exec /usr/local/bin/uvx workspace-mcp --single-user --permissions gmail:send calendar:full` |
| **Package** | `workspace-mcp` 1.21.3 (genuine Taylor Wilsdon pkg — the README "abandoned pkg" warning is stale; verified author on PyPI) |
| **Permissions** | `gmail:send` (cumulative: readonly+organize+drafts+**send**) + `calendar:full` (read+write) |
| **OAuth client** | **Desktop app**, project `hermes-gmail`, account `mth9703@gmail.com`. client_id/secret in project `.env` (`GOOGLE_OAUTH_*`) |
| **Token store** | `/opt/data/google_creds/mth9703@gmail.com.json` — on the **bind-mounted volume** (`/docker/hermes-agent-5c1k/data/google_creds/` on host), so it **survives container restarts**. Owned uid `10000`. |
| **APIs enabled** | Gmail API + Google Calendar API (in the Google Cloud project) |

### Env passed to the MCP server (set via `hermes mcp add --env`)
`GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_MCP_CREDENTIALS_DIR=/opt/data/google_creds`, `OAUTHLIB_INSECURE_TRANSPORT=1`, `USER_GOOGLE_EMAIL=mth9703@gmail.com`, `WORKSPACE_MCP_PORT=8000`, `WORKSPACE_MCP_HOST=0.0.0.0`.

### Enabled tools (10 of 20 — trimmed to cut per-message token overhead)
`start_google_auth`, `search_gmail_messages`, `get_gmail_message_content`, `get_gmail_thread_content`, `send_gmail_message`, `draft_gmail_message`, `modify_gmail_message_labels`, `list_calendars`, `get_events`, `manage_event`.

**Disabled** (re-enable with `hermes tools enable google-workspace:<tool>`): `get_gmail_messages_content_batch`, `get_gmail_attachment_content`, `get_gmail_threads_content_batch`, `list_gmail_labels`, `manage_gmail_label`, `batch_modify_gmail_message_labels`, `manage_out_of_office`, `manage_focus_time`, `query_freebusy`, `create_calendar`.

> **Why MCP, not a CLI:** a CLI through Hermes's terminal tool has lower *idle* token cost but is far less reliable (model hand-writes shell + parses text). MCP overhead is ~5k tokens/msg ≈ $0.0003 on GLM-4.7-flash — negligible. Trimming to 10 tools cuts ~half of that while keeping structured reliability.

---

## ⚠️ Gotchas (read before touching anything)

### 1. The creds dir must be owned by uid 10000 (the gateway/MCP user)
The gateway, the `uvx` launcher, and the `workspace-mcp` subprocess all run as **uid 10000**. If anything (e.g. a `./hermes -z` test run via `docker exec`, which defaults to **root**) writes into `/opt/data/google_creds` as root, the MCP server then gets `[Errno 13] Permission denied: oauth_states.json` and **can't start the auth flow**. Fix:
```bash
docker exec hermes-agent-5c1k-hermes-agent-1 sh -c 'chown -R 10000:10000 /opt/data/google_creds; chmod 700 /opt/data/google_creds'
```

### 2. Headless OAuth callback needs a bridge into the container
The OAuth redirect is `http://localhost:8000/oauth2callback`; the callback server runs **inside** the container (port 8000), which isn't published to the host. To complete consent from your laptop browser, run a temporary in-container TCP forwarder (`0.0.0.0:8765 → 127.0.0.1:8000`) and an SSH tunnel:
```bash
# on the VPS: start forwarder (container IP was 172.16.1.2)
#   a small python socket forwarder at /opt/data/fwd.py, run via: docker exec -d <C> /opt/hermes/.venv/bin/python3 /opt/data/fwd.py
# on your laptop: forward local 8000 -> container forwarder
ssh -L 8000:172.16.1.2:8765 root@187.77.133.39
```
Remove the forwarder after consent (`pkill -f fwd.py`).

### 3. `python3` is not on PATH in the container
Use the full path `/opt/hermes/.venv/bin/python3`. Background processes need `docker exec -d` (not `setsid ... &`, which didn't persist).

### 4. `hermes mcp add` prompts "Enable all N tools?" — pipe `Y` for non-interactive
```bash
printf 'Y\n' | docker exec -i -w /opt/hermes <C> ./hermes mcp add ...
```

### 5. Testing-mode token expires every 7 days
A personal Gmail app left in "testing" expires the refresh token weekly → re-consent. **Publish app** on the OAuth consent screen to make it permanent (no Google verification needed for personal use). If it expires, just re-run the consent flow below.

---

## Re-authenticate (when token expires / is revoked)

1. Ensure the creds dir is uid-10000-owned (gotcha #1).
2. Start the in-container forwarder + SSH tunnel (gotcha #2).
3. In Telegram, message `@BaoBei09bot`: *"Use the start_google_auth tool to connect my Gmail (mth9703@gmail.com)"* → it returns a `https://accounts.google.com/...` link.
4. Open the link → sign in as `mth9703@gmail.com` → **Advanced → Go to hermes (unsafe)** → Allow.
5. Verify: `docker exec <C> ls -lan /opt/data/google_creds` shows `mth9703@gmail.com.json` (uid 10000).
6. Remove the forwarder.

## Quick verification (read-only)
```bash
C=hermes-agent-5c1k-hermes-agent-1
docker exec <C> ls -lan /opt/data/google_creds                 # token present?
docker exec -w /opt/hermes <C> ./hermes mcp list               # google-workspace enabled?
docker exec -w /opt/hermes <C> ./hermes tools list | grep google-workspace   # excluded tools list
# Live test (uses a token; runs an LLM turn):
docker exec -w /opt/hermes <C> ./hermes -z 'Use search_gmail_messages for my 3 latest emails; output sender|subject|date' --yolo
```

---

## Cost
- MCP inference runs on whatever Hermes's primary model is (currently OpenRouter GLM-4.7-flash). Gmail/Calendar calls add tool round-trips (more tokens per task) but no separate Google charge — Gmail + Calendar APIs are free at personal volume.
- See `references/hermes-setup.md` for the LLM provider/cost picture.

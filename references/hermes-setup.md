# Hermes Agent Setup Reference

Last working setup: **2026-06-19** (OpenRouter GLM-4.7-flash + Telegram, working end-to-end)

> ⚠️ **The live bot is the Hermes *product* on the VPS — NOT `agents/hermes/hermes.py` in the repo.** That repo file is an unrelated/abandoned custom FastAPI script; editing it changes nothing live. All real config lives in `config.yaml` on the VPS (paths below). If Telegram shows retry/"trying fallback" text, that's the *product's* built-in handling.

---

## Current working config

| Setting | Value |
|---|---|
| **VPS** | Hostinger, Docker container `hermes-agent-5c1k-hermes-agent-1` |
| **Install path** | `/opt/hermes/` (binary, in-container) |
| **Config path** | `/opt/data/config.yaml` (in-container) = **`/docker/hermes-agent-5c1k/data/config.yaml` on host** |
| **Secrets path** | `/opt/data/.env` (in-container) = **`/docker/hermes-agent-5c1k/data/.env` on host** |
| **Provider** | **`openrouter`** (Hermes native provider plugin) |
| **Model** | **`z-ai/glm-4.7-flash`** ($0.06/$0.40 per Mtok — cheap execution tier) |
| **Base URL** | `https://openrouter.ai/api/v1` (set by the `openrouter` provider, not by `model.base_url`) |
| **API key** | `OPENROUTER_API_KEY` in `.env` (the `openrouter` provider reads this) |
| **API mode** | `chat_completions` (OpenAI-compatible) |
| **Messaging** | Telegram — bot `@BaoBei09bot` (display name: Hermes101) |
| **Telegram user ID** | 8720641622 |
| **Cost** | Pay-per-token via OpenRouter (cents/day at current volume). VPS hosting is the other fixed cost. Watch usage at [openrouter.ai/activity](https://openrouter.ai/activity). |

> **Switch the model:** one line in `config.yaml` → `model.default`. Cheap→strong: `z-ai/glm-4.7-flash` ($0.06/$0.40) → `z-ai/glm-4.6` ($0.43/$1.74) → `z-ai/glm-5.2` ($1.20/$4.10, frontier 1M-context, *priciest* GLM). Then `docker restart hermes-agent-5c1k-hermes-agent-1`.

> **History:** OpenRouter + `anthropic/claude-sonnet-4.6` (2026-05-16) → OpenRouter free `meta-llama/llama-3.3-70b-instruct:free` (429-throttled) → NVIDIA DeepSeek V4 Flash (2026-06-17, free but ~40 req/min 429s) → OpenRouter GLM-4.7-flash (2026-06-19). Rationale: `decisions/log.md` 2026-06-19.

---

## ⚠️ Gotchas (read before touching anything)

### 1. File ownership — the #1 cause of silent failures
The gateway runs as the **`hermes`** Linux user. The TUI and `./hermes` commands often run as **`root`**. When root edits config files, the gateway can't read them and **silently falls back to default config** — which has no model set → OpenRouter rejects requests with `"No models provided"`.

**After ANY edit to config files as root, fix ownership:**
```bash
chown hermes:hermes /opt/data/config.yaml /opt/data/auth.json /opt/data/.env
chmod 644 /opt/data/config.yaml /opt/data/.env
chmod 600 /opt/data/auth.json
```

How to spot it: `tail /opt/data/logs/gateway.log` → look for `Permission denied` warnings.

### 2. Provider must be configured via the wizard, not piecemeal
`./hermes config set model.provider openrouter` alone leaves `providers: {}` empty in config.yaml. The wizard (`./hermes setup`) populates the full provider block including `base_url` and `api_mode` — both required.

**Always reconfigure providers via `./hermes setup`, not via individual `config set` commands.**

### 3. Anthropic provider in Hermes is broken (as of May 2026)
Sends OpenAI-format requests (`Bearer` + `/chat/completions`) to Anthropic's URL → 400 errors. **Use OpenRouter as the provider instead** — same Claude models, just routed differently.

### 4. Telegram display name ≠ username
Bot can have a display name like "Hermes101" but the username (`@BaoBei09bot`) is what identifies it. Always message via the username, not the display name.

### 5. `pkill -f hermes` kills your terminal session
The Hostinger container terminal is itself a Hermes-spawned process. Killing all hermes processes drops you back to the host shell. Systemd auto-restarts the gateway, so this is fine — just re-enter the container.

### 6. The bot only works while Hermes is running
The agent process and the Telegram gateway are coupled. If `./hermes` exits, the bot stops responding. For 24/7 operation, the container's systemd handles restarts automatically.

### 7. ⚠️ `model.provider` decides the URL — `model.base_url` is IGNORED for named providers
This is the #1 cause of `HTTP 401 Missing Authentication header`. When `model.provider` is a named provider (`openrouter`, `nvidia`, `deepseek`, …), the provider **plugin hardcodes its own base URL** and **ignores the `model.base_url` field in config.yaml**. So `provider: openrouter` + `base_url: https://integrate.api.nvidia.com/v1` sends your NVIDIA key to **openrouter.ai** → 401.

**To point at a different endpoint, change `provider:` — not `base_url:`.** Use the matching native provider name; it supplies the correct URL and reads the correct key env var:

| Provider value | Base URL (automatic) | Key env var |
|---|---|---|
| `nvidia` | `https://integrate.api.nvidia.com/v1` | `NVIDIA_API_KEY` |
| `openrouter` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` |
| `deepseek` | `https://api.deepseek.com` | `DEEPSEEK_API_KEY` |
| `openai` / `custom` | honors `base_url` (OpenAI-compatible) | `OPENAI_API_KEY` (+ `OPENAI_BASE_URL`) |

Full list of native providers: `ls /opt/hermes/plugins/model-providers/`. Host→provider map: `_URL_TO_PROVIDER` in `/opt/hermes/agent/model_metadata.py`. For a truly custom endpoint with no native plugin, use `provider: openai` (or `custom`) — those honor `base_url`.

### 8. Debug dumps are written ONLY on errors
`/opt/data/sessions/request_dump_*.json` appears only when an API call fails. **No fresh dump after a message = the call succeeded.** Don't read a stale dump and think it's the latest request.

### 9. Live files are on the HOST, not just in-container
The `/opt/data/...` paths are the container's view. On the host they're bind-mounted at **`/docker/hermes-agent-5c1k/data/`**. Editing there + `docker restart hermes-agent-5c1k-hermes-agent-1` reloads config. `chown hermes:hermes` run on the *host* fails ("invalid user") — harmless; the gateway still reads the bind-mounted files.

---

## First-time setup (fresh container)

```bash
./hermes setup
```

Wizard prompts → answers:
1. **Provider** → OpenRouter
2. **API key** → paste `sk-or-v1-...` from openrouter.ai/keys
3. **Model** → `anthropic/claude-sonnet-4.6` (or `anthropic/claude-haiku-4.5` for cheaper)
4. **Terminal backend** → Docker
5. **Persistent filesystem** → yes
6. **CPU cores** → 1
7. **Max iterations** → 90
8. **Tool progress** → all
9. **Session reset** → Inactivity + daily reset
10. **TTS** → Keep current (Edge TTS)

Then wire Telegram:
```bash
./hermes gateway setup
```
- Pick **Telegram**
- Paste bot token from [@BotFather](https://t.me/botfather) (`/newbot`)
- Paste your Telegram user ID from [@userinfobot](https://t.me/userinfobot)

**Fix permissions** (always do this after setup):
```bash
chown hermes:hermes /opt/data/config.yaml /opt/data/auth.json /opt/data/.env
chmod 644 /opt/data/config.yaml /opt/data/.env
chmod 600 /opt/data/auth.json
```

Launch:
```bash
./hermes
```

Test by messaging the bot in Telegram.

---

## Debugging checklist when bot doesn't respond

1. **Is Hermes running?** `ps aux | grep hermes` — should see the gateway process
2. **Permission errors?** `tail -30 /opt/data/logs/gateway.log` → look for `Permission denied` → fix with chown above
3. **Empty model field?** `cat /opt/data/sessions/request_dump_*.json | head -15` → if `"model": ""`, the gateway can't read config.yaml (permissions issue)
4. **Right bot?** Check the bot's **username** (`@BaoBei09bot`), not the display name
5. **Right token?** Compare `cat /opt/data/.env | grep TELEGRAM` against what BotFather gave you

---

## Active API keys (in /opt/data/.env)

| Key | Status | Notes |
|---|---|---|
| `OPENROUTER_API_KEY` | ✓ | **Primary LLM provider** (GLM-4.7-flash). `sk-or-` key. |
| `NVIDIA_API_KEY` | ✓ | Was primary (DeepSeek V4 Flash, free); now free fallback. Rotate — exposed in chat 2026-06-17. |
| `ANTHROPIC_API_KEY` | ✓ | Set but unused |
| `FIRECRAWL_API_KEY` | ✓ | Web scraping |
| `TELEGRAM_BOT_TOKEN` | ✓ | `@BaoBei09bot` |

---

## Tools enabled (CLI)

Web Search & Scraping, Browser Automation, Terminal, File Ops, Code Execution, Vision, TTS (Edge), Skills, Todo, Memory, Session Search, Clarify, Delegation, Cron, Cross-Platform Messaging.

**Disabled** (missing keys): Image Generation (`FAL_KEY` or `OPENAI_API_KEY`), Skills Hub (`GITHUB_TOKEN`), Spotify, Home Assistant.

---

## Key commands

```bash
./hermes                  # Start chatting (also starts gateway)
./hermes setup            # Re-run full wizard
./hermes gateway setup    # Configure Telegram/Discord/etc.
./hermes config show      # View current settings
./hermes config edit      # Open config.yaml in nano
./hermes config set <key> <value>   # Set single value (gotcha: needs chown after if run as root)
./hermes config check     # Validate config
tail -30 /opt/data/logs/gateway.log   # First place to look when something breaks
```

---

## Cost notes

**Current (OpenRouter GLM-4.7-flash):**
- **Pay-per-token:** $0.06 in / $0.40 out per M tokens. At demo/testing volume this is cents/day. No more 429s under normal use (paid tier, not the free throttle).
- Monitor spend at [openrouter.ai/activity](https://openrouter.ai/activity). Top up credits at [openrouter.ai/credits](https://openrouter.ai/credits).
- Fixed costs: Hostinger VPS. Other metered tools: Firecrawl (free allowance), Telegram (free).

**Model options on OpenRouter (cheap → strong):**
- `z-ai/glm-4.7-flash` — $0.06/$0.40 (current, execution tier)
- `z-ai/glm-4.6` — $0.43/$1.74 (stronger general reasoning)
- `z-ai/glm-5.2` — $1.20/$4.10 (frontier, 1M context; despite the version number it's the *priciest* GLM, not a budget pick)
- Claude via OpenRouter still available: `anthropic/claude-haiku-4.5` (~$1/$5), `anthropic/claude-sonnet-4.6` (~$3/$15).

**Free fallback:** revert to NVIDIA DeepSeek V4 Flash ($0, ~40 req/min) by setting `provider: nvidia` + `model.default: deepseek-ai/deepseek-v4-flash` (key `NVIDIA_API_KEY` still on the box).

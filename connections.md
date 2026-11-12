# Connections

Registry of every system your AIOS can reach. Expanded over time as you wire new tools. `/audit` checks this file for domain coverage and freshness.

| # | Domain | Tool | Mechanism | Auth | Last checked |
|---|---|---|---|---|---|
| 1 | Revenue / Financials | Stripe | mcp | API key (live) | 2026-05-07 |
| 2 | Revenue tracking | Google Sheets (planned) | not yet connected | — | — |
| 3 | Customer interactions | Gmail | mcp | OAuth (Google) | 2026-05-07 |
| 4 | Customer interactions | Instagram DMs | not yet connected | — | — |
| 5 | Calendar | Google Calendar | mcp | OAuth (Google) | 2026-05-07 |
| 6 | Project / task tracking | Notion | mcp | OAuth (Notion) | 2026-05-07 |
| 9 | Project / task tracking | ClickUp | mcp | API key | 2026-05-08 |
| 7 | Meeting intelligence | Fireflies.ai | mcp | API key | 2026-05-07 |
| 8 | Knowledge / files | Notion | mcp | OAuth (Notion) | 2026-05-07 |
| 10 | AI Agent | Hermes Agent (Nous Research) | container on Hostinger VPS | NVIDIA NIM key (was OpenRouter) | 2026-06-17 |
| 11 | Messaging | Telegram (@BaoBei09bot) | via Hermes gateway | bot token | 2026-05-16 |
| 12 | LLM Routing | NVIDIA NIM (DeepSeek V4 Flash, free) | provider `nvidia` in Hermes config | `NVIDIA_API_KEY` | 2026-06-17 |
| 13 | Google Workspace (Hermes) | Gmail + Calendar + Drive + Sheets + Docs + Contacts | `google-workspace` skill on the VPS | OAuth (Google), token in `/opt/data/google_token.json` | 2026-06-17 |
| 14 | Telephony / Messaging | Twilio | REST API + signed voice/SMS webhooks | Account SID + auth token in gitignored env | 2026-06-29 (US dev number + AU mobile **+61468089224** live, wired to crown-st-auto + rapidflow; also the caller ID for the website "get a demo call" callback) |
| 15 | Voice agent (STT + TTS + hosted LLM) | Deepgram Voice Agent API | `wss://agent.deepgram.com/v1/agent/converse`, bridged from Twilio Media Streams in `voice_server.py` | `DEEPGRAM_API_KEY` (env; legacy `Deepgram_API` read as fallback) | 2026-06-26 (**live on VPS**: Flux v2 listen, `claude-haiku-4-5` think, Aura Hyperion speak, post-call owner summary queue deployed; public `/health` ok and prod probe shows `SettingsApplied` + greeting audio; next live-call check should confirm the consolidated SMS/Telegram flush after hangup) |

| 16 | HTP website + lead capture | hungthanhphat.vn (Next.js, Vercel `website-htp`) | repo `HughMai/Website-HTP` main → Vercel auto-deploy; `vercel` CLI authed | Vercel env (Telegram, Resend, `CRM_WEBHOOK_TOKEN`) | 2026-07-19 (form → CRM + Zalo verified E2E) |
| 17 | HTP CRM + public lead form | crm.hungthanhphat.vn (`/yeu-cau`, `/api/yeu-cau`) | FastAPI+SQLite `/opt/htp-crm` on VPS; code `product/htp-crm/` | `FAMILY_PASSWORD` + `WEB_LEAD_TOKEN` in `/opt/htp-crm/.env` | 2026-07-19 |
| 18 | HTP Zalo group bot | `htp-crm-bot` (zca-js sidecar) | `/zalo` card in CRM; digest + work commands + lead pings | burner Zalo + `BOT_TOKEN` in VPS .env | 2026-07-19 (loggedIn, group configured) |
| 19 | Local SEO | Google Search Console — property hungthanhphat.vn | web UI | OAuth (Hughie's Google) | 2026-07-19 (verified; sitemap submit pending) |
| 20 | HTP content pipeline | Content machine — `htp/content-machine/` + `/content-machine` skill | local: `ingest.py` (SHA1 dedupe + ffprobe manifest) → Claude drafts VN captions from social-pack templates → draft queue, Hughie pastes to FB/Zalo/TikTok | none (local files) | 2026-07-19 (built + smoke-tested; awaiting first media dump) |
| 21 | Claude quota | Claude quota roll — `/opt/claude-roll/` on VPS, `claude-roll.timer` | systemd timer, `OnUnitActiveSec=5h`; one `claude -p --model haiku` call over OAuth keeps the 5-hour window rolling 24/7 | `CLAUDE_CODE_OAUTH_TOKEN` in `/root/.claude-roll.env` (600); source of truth `Enki/.env` → `claude_Auth_token` | 2026-08-10 (live, 185 tokens/roll; **token renew by 2027-08-10**) |

Full HTP access map (URLs, deploy runbooks, secret locations): `htp/ACCESS.md`.

**Mechanism options:** `mcp` (MCP server), `script` (Python/Bash hitting an API, in `scripts/`), `export` (CSV/JSON dump pipeline), `key+ref` (`.env` key + `references/{tool}-api.md` guide), `not yet connected`.

When you wire a new tool, also save `references/{tool}-api.md` capturing endpoints, auth flow, and common queries — researched-once-saved-forever.

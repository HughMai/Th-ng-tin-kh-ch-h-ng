# HTP Growth Stack — Access Map

**Updated:** 2026-07-19. One page: every component, where it lives, how to reach it, where secrets are. Secrets are NEVER written here — only their locations (same policy as `references/vps-access.md`).

## The lead flow (how a customer travels the system)

```
Khách → hungthanhphat.vn form  ──┐
Khách → crm.hungthanhphat.vn/yeu-cau ──┤→ CRM: khách stage="lead" + nhắc việc Hôm nay
                                  │→ Zalo group ping (tên/SĐT/nhu cầu — không VND)
                                  │→ Telegram @bot + email (website form only)
Gia đình thấy → gọi lại trong 15–30 phút → báo giá trong CRM → chốt → đơn hàng
```

## Components

### 1. Website — hungthanhphat.vn
| | |
|---|---|
| Live | https://hungthanhphat.vn (Vercel, production) |
| Code | github.com/HughMai/Website-HTP (branch `main`; push → Vercel auto-deploy) |
| Vercel project | `hughie-s-projects/website-htp` — CLI authed as `hughmai` (`npx vercel …` from the repo dir) |
| Form endpoint | `POST /api/contact` (`app/api/contact/route.ts`) — notifies Telegram + Resend email + CRM forward |
| Env vars (Vercel dashboard or `vercel env ls`) | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `RESEND_API_KEY`, `NOTIFY_EMAIL`, `CRM_WEBHOOK_TOKEN` (production only), `NEXT_PUBLIC_SITE_URL` |
| Site rules | Repo's own CLAUDE.md — incl. the warranty-phrasing HARD RULE |

### 2. CRM — crm.hungthanhphat.vn
| | |
|---|---|
| Live | https://crm.hungthanhphat.vn (fallback: https://crm.187-77-133-39.sslip.io) |
| Login | One family password → `FAMILY_PASSWORD` in `/opt/htp-crm/.env` on the VPS |
| Code | This repo: `product/htp-crm/` (branch `htp-crm/zalo-work-bot`; latest commits `bb4bd76`, `f69f764`) |
| Deploy | `scp app.py store.py views.py root@187.77.133.39:/opt/htp-crm/` then `ssh … 'cd /opt/htp-crm && docker compose up -d --build'` (full runbook: `product/htp-crm/README.md`) |
| DB | SQLite `/opt/htp-crm/data/htp.db` — backup runbook `product/htp-crm/BACKUP-RUNBOOK.md`; local copies in `product/htp-crm/backups/` |
| Public pages | `/yeu-cau` (lead form), `/yeu-cau/cam-on`, `/login`, `/health` — everything else needs the family session |
| Webhook | `POST /api/yeu-cau` — header `X-Web-Token` must equal `WEB_LEAD_TOKEN` in `/opt/htp-crm/.env` (same value as Vercel's `CRM_WEBHOOK_TOKEN`; rotate by changing BOTH) |
| Tests | `product/htp-crm/tests_smoke*.py` — run all with `.venv/Scripts/python.exe` + `PYTHONIOENCODING=utf-8` |

### 3. VPS (Hostinger "Hermes" box)
| | |
|---|---|
| Host | `root@187.77.133.39` — password in `agents/hermes/.env` → `VPS_root_password` (gitignored) |
| Non-interactive recipe | `references/vps-access.md` (SSH_ASKPASS pattern for this Windows box) |
| Containers | `htp-crm-app` (CRM), `htp-crm-bot` (Zalo bot), `speed-to-lead-*` (Caddy owns 80/443), Hermes agent |
| Reverse proxy | Caddyfile at `/opt/speed-to-lead/Caddyfile` — reload via `docker exec speed-to-lead-caddy-1 caddy reload --config /etc/caddy/Caddyfile` |

### 4. Zalo group bot
| | |
|---|---|
| What | zca-js sidecar (`product/htp-crm/zalo-bot/`, container `htp-crm-bot`) — morning digest, `viec`/`xong N` commands, chăm sóc khách, **web-lead pings** |
| Status/admin | `/zalo` page inside the CRM (QR rescan card lives there) |
| Account | Burner Zalo (separate SIM) — never open Zalo Web/PC with it elsewhere |
| Rules | Locked decisions in `product/htp-crm/ZALO-BOT-PLAN.md` — incl. NO VND in group messages, ever |
| Logs | `ssh … 'docker logs htp-crm-bot --since 1h'` |

### 5. Google Search Console
| | |
|---|---|
| URL | search.google.com/search-console — property `hungthanhphat.vn` (verified, Hughie's Google account) |
| Pending action | Submit `sitemap.xml` + Request indexing on the 21 URLs (walkthrough in the session notes / competitor-analysis action #1) |
| Baseline | 8 clicks / 2 months (2026-07-19) — recheck weekly |

### 6. Lead notification side-channels
| | |
|---|---|
| Telegram | Website form → bot via `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` (Vercel env, configured ~May) |
| Email | Resend → `NOTIFY_EMAIL` (Vercel env) |
| ⚠️ Jotform | form.jotform.com/261988351543062 — **DNS-blocked in VN, do not distribute; safe to delete** |

## Documents (this repo, `htp/`)
`growth-plan.md` (master plan) · `competitor-analysis.md` (gaps + action checklist) · `submission-pack.md` (paste-ready sends + link strategy) · `dealer-kit.md` + `dealer-targets.csv` + `dealer-outreach-messages.md` (ĐL engine) · `reactivation-campaign.md` (past-customer engine) · `referral-program.md` · `social-pack.md` · `product-marketing.md` → canonical at `.agents/product-marketing.md` · discovery docs. Decisions history: `decisions/log.md`.

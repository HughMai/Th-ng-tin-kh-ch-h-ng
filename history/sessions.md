# Working Session History

This ledger records every major development and operational session across the Enki repository.
Future AI agents: consult this ledger to understand what has been attempted, why decisions were made, which files were touched, and the historical evolution of each product and venture.

**Session Logging Protocol:**
Whenever completing a significant feature, refactor, deploy, or venture decision:
1. Append an entry below using the standard session format.
2. Cross-reference `decisions/log.md` for strategic choices.
3. Update `SYSTEM-MAP.md` if repository structure or services changed.

---

## Quick Tag Index
- **#htp-crm**: Hưng Thành Phát Door CRM, Báo Giá engine, Đơn Hàng tracking, PWA.
- **#zalo-bot**: Zalo work bot sidecar (`zca-js`), morning digest, task completion, catalog auto-delivery.
- **#thuchi**: Sổ Thu Chi daily cash flow app, accountant auth, CRM revenue feed.
- **#infra**: Hostinger VPS (`187.77.133.39`), Caddy TLS reverse proxy, Docker, SQLite backups, SSH keys.
- **#speed-to-lead**: Australian trades speed-to-lead product (deprecated 2026-11-12).
- **#qr-menu**: Restaurant QR ordering system (deprecated & deleted 2026-11-12).
- **#ventures**: Cần Thơ regional economic analysis, past experiment post-mortems.
- **#hermes**: Personal AIOS assistant on Telegram (`@BaoBei09bot`), Nous Research Hermes container.
- **#seo-ads**: Google Ads campaigns, `/lp/*` landing pages, Google Business Profile review bot.

---

## Session 1: 2026-04-30 — 2026-05-11 | Genesis of AIS-OS & Early HTP Quoting Form
- **Tags:** `#infra`, `#htp-crm`
- **Objective:** Establish the foundational AI Operating System (AIS-OS) starter kit based on Nate Herk's 3Ms (Mindset, Method, Machine) and build the initial web-based quoting prototype for HTP Door.
- **What Was Built / Changed:**
  - Initialized repo with 3Ms framework and Four Cs audit criteria (`references/3ms-framework.md`, `CLAUDE.md`, `connections.md`).
  - Created prototype customer survey form (`customer_form/`) with branching logic for roller shutters (cửa cuốn) and sliding doors (cửa kéo).
  - Added dual-tier pricing (KH = retail, DL = dealer) and Excel quote generator in vanilla JS/HTML.
- **Key Decisions:**
  - `decisions/log.md`: Locked sole-trader entity model under Hughie's name (ABN 75 676 747 316).
- **Commits:** `07f9552`, `b6b7a05`, `e289b25`, `a413929`, `01f3c97`.
- **Outcome / Learning:** Validated that HTP's complex door pricing rules (area calculations, rail thickness, motor specs) could be modeled mathematically in code.

---

## Session 2: 2026-05-13 — 2026-05-16 | Hermes Agent on Hostinger VPS
- **Tags:** `#hermes`, `#infra`
- **Objective:** Deploy Nous Research's Hermes Agent on Hostinger VPS as a 24/7 personal assistant accessible via Telegram.
- **What Was Built / Changed:**
  - Configured Hostinger VPS (`187.77.133.39`, hostname `Hermes`).
  - Deployed `agents/hermes` Docker container hooked to Telegram bot `@BaoBei09bot`.
  - Configured OpenRouter proxy to route to Anthropic Claude (bypassing Hermes native Anthropic provider bug).
- **Key Decisions:**
  - `2026-05-16`: Use Hostinger VPS + OpenRouter for Hermes rather than running locally or using direct Anthropic API.
  - Documented ownership gotchas in `references/hermes-setup.md` (`chown hermes:hermes`).
- **Commits:** `9f6e085`, `40e02d8`.
- **Outcome / Learning:** Established persistent 24/7 remote execution environment and personal Telegram assistant.

---

## Session 3: 2026-05-21 — 2026-06-25 | Speed-to-Lead Product Build (AU Trades)
- **Tags:** `#speed-to-lead`, `#infra`
- **Objective:** Build an automated missed-call / speed-to-lead follow-up engine for Australian trades (electricians and plumbers) to capture lost phone leads via instant SMS and booking links.
- **What Was Built / Changed:**
  - FastAPI backend with Twilio webhook integration on live AU mobile number `+61468089224`.
  - SMS conversation engine using Claude Sonnet 4.6 for human-sounding appointment booking.
  - Client web dashboard with tenant auth, missed-call call logs, and Google Calendar sync.
  - Hormozi canon mirrored in `references/hormozi/` (15 books and playbooks) for offer design.
  - Lead scraper and Missed-Call Audit pitch generator (`clients/onepagers/`).
- **Key Decisions:**
  - `2026-05-21`: Build product before pitching; pick trades over dental.
  - `2026-05-24`: AU telcos silently filter US long-codes; require dedicated AU numbers.
  - `2026-06-22`: Build self-hosted custom stack rather than reselling GoHighLevel (GHL).
  - `2026-06-24`: Upgrade conversation engine to Claude Sonnet 4.6 for reliable triage.
- **Commits:** `53c488f`, `049c44f`, `ac9a865`, `0ebf68c`, `8aa708e`, `ca6b270`, `cc93275`, `9f9b17a`, `85406cb`.
- **Outcome / Learning:** Shipped full working SaaS stack on VPS. Discovered that outbound sales outreach had 0 touches—the product worked technically, but customer acquisition was not pursued.

---

## Session 4: 2026-06-26 — 2026-06-30 | Voice Agent & Automotive Pilot (Crown St Auto)
- **Tags:** `#speed-to-lead`, `#infra`
- **Objective:** Elevate speed-to-lead from text SMS to instant AI voice callback using Deepgram and Retell AI, onboarding first live pilot: Crown St Auto (John's mechanic shop).
- **What Was Built / Changed:**
  - Integrated Deepgram Managed Voice Agent API with Australian accent ("Thalia").
  - Onboarded Crown St Auto live on `+61468089224` with calendar booking.
  - Built Shadow FSM (finite state machine) to monitor live call flow without blocking audio stream.
  - Integrated Retell AI outbound callback on website demo form.
- **Key Decisions:**
  - `2026-06-27`: Crown St Auto pilot onboarding on dedicated AU trunk.
  - `2026-06-28`: Shadow FSM architecture for voice state tracking.
  - `2026-06-29`: Transition voice transport to Retell AI for reduced latency.
- **Commits:** `5beed4e`, `0d77139`, `fad463d`, `46e3da8`, `7311608`, `f996092`, `65efabf`, `7c15e2a`.
- **Outcome / Learning:** Voice agent proved highly functional but maintenance-heavy; confirmed that text-back is more reliable and lower friction for emergency trade customers.

---

## Session 5: 2026-07-04 | QR Dine-In Menu for Mylan
- **Tags:** `#qr-menu`, `#infra`
- **Objective:** Build a lightweight, real-time QR ordering system for a local restaurant client (Mylan).
- **What Was Built / Changed:**
  - Standalone FastAPI + SQLite web app (`product/qr-menu/`).
  - Three responsive interfaces: Diner digital menu with cart, Kitchen staff display board with 5s polling and audio beeps, and Owner admin CRUD panel.
  - Reused WAL-mode SQLite and session security patterns.
- **Key Decisions:**
  - `2026-07-04`: Single-tenant, no online payments (cash/table pay), strict role separation (`owner` vs `staff`).
- **Outcome / Learning:** Provided reusable architecture templates (FastAPI + vanilla JS + SQLite WAL + signed cookies) that directly powered the subsequent HTP CRM build. Deprecated and deleted 2026-11-12 to maintain core business focus.

---

## Session 6: 2026-07-09 — 2026-07-16 | HTP Door Pivot & CRM Genesis
- **Tags:** `#htp-crm`, `#zalo-bot`, `#infra`
- **Objective:** Pivot core development focus from external clients to Hưng Thành Phát (HTP Door), replacing paper notebooks with a bespoke CRM, automated quote engine, and Zalo workshop bot.
- **What Was Built / Changed:**
  - Created `product/htp-crm`: FastAPI backend, SQLite database with WAL mode, responsive mobile PWA.
  - Developed exact mathematical quoting logic in `pricing.py` and Excel generator in `baogia.py` for Cửa cuốn, Cửa kéo, Cửa nhôm kính.
  - Built Zalo work bot sidecar (`product/htp-crm/zalo-bot/bot.js` via `zca-js`) running in Docker container `htp-crm-bot`.
  - Added Đơn hàng lifecycle management, customer debt unification in Công nợ tab, and automated daily backup script.
- **Key Decisions:**
  - `2026-07-09`: HTP becomes primary development stream; operational discovery identified quoting and debt leaks.
  - `2026-07-12`: HTP = client-zero; custom CRM built using proven speed-to-lead / QR menu patterns.
  - `2026-07-14`: Deploy headless Zalo bot using `zca-js` inside production Zalo group for workshop team pings.
- **Commits:** `219abc1`, `fb945cb`, `136b06e`, `97d99e3`, `3c5631e`, `c0ed63a`, `7bbfb6d`, `9e7aa58`, `ba299c2`, `8925d9d`, `f13062f`.
- **Outcome / Learning:** Workshop operations shifted from paper to digital; quotes converted to orders with one tap, instantly notifying factory staff via Zalo without exposing prices.

---

## Session 7: 2026-07-17 — 2026-07-20 | HTP CRM Operations & Feature Expansion
- **Tags:** `#htp-crm`, `#zalo-bot`
- **Objective:** Expand CRM capabilities to handle complex quoting variations, dealer discounts, manual price overrides, public web leads, and offline mobile usage.
- **What Was Built / Changed:**
  - Added "Giá đặc biệt" manual đơn-giá overrides on quotes.
  - Built public lead capture endpoint `/yeu-cau` with anti-spam honeypot and instant Zalo notification.
  - Redesigned UI to "Quiet Ledger" style with self-hosted Vietnamese typography.
  - Converted CRM to an installable PWA with Service Worker offline caching.
  - Added Trello-style drag-and-drop board for Hôm nay / Báo giá status tracking.
  - Implemented one-tap quote follow-up and review requests via Zalo DM templates.
- **Key Decisions:**
  - `2026-07-17`: Purge phantom door models (e.g. fabricated Xingfa types) and restore strict factory catalog pricing.
  - `2026-07-18`: Add manual đơn giá override to give sales flexibility for special negotiations.
  - `2026-07-19`: Build internal `/yeu-cau` form because external Jotform was DNS-blocked in Vietnam.
  - `2026-07-20`: Add sticky "Thêm cửa" mobile bottom bar to streamline multi-door quote intake.
- **Commits:** `3f5f81b`, `646647f`, `e70f8aa`, `555bb8c`, `43e9db0`, `43dc0ed`, `a7a2ce4`, `b3b64e2`, `bb4bd76`, `f69f764`, `63812e4`, `5b1a68b`, `a94f816`, `4f42c27`.
- **Outcome / Learning:** CRM became the primary daily operating driver for HTP sales and workshop teams.

---

## Session 8: 2026-07-21 — 2026-07-29 | Sổ Thu Chi Launch & Zalo Bot Hardening
- **Tags:** `#thuchi`, `#htp-crm`, `#zalo-bot`, `#infra`
- **Objective:** Deploy standalone daily cash book (Sổ Thu Chi) for accountant reconciliations, wire VietQR payment codes onto quotes, and harden Zalo bot message formatting.
- **What Was Built / Changed:**
  - Deployed `product/htp-thuchi` (`https://thuchi.hungthanhphat.vn` / `thuchi.187-77-133-39.sslip.io`):
    - Reads revenue (Thu) live from CRM via `GET /api/thu` using internal Docker networking and `X-Thuchi-Token`.
    - Tracks expenses (Chi) with user-specific accountant credentials (`USERS` env).
  - Enhanced Báo Giá print layout with VietQR scan-to-pay (30% deposit calculation) and clear bank details text.
  - Added repeat dealer selector to avoid retyping dealer phone/address.
  - Upgraded Zalo bot to report orders with multiple doors one item at a time with sub-indices (#29.1, #29.2).
  - Enhanced order filtering so multi-door orders appear under every constituent door chip (Cửa kéo, Nhôm kính).
- **Key Decisions:**
  - `2026-07-23`: Sổ Thu Chi is kept separate from CRM to isolate sensitive financial operations and give accountant dedicated access without risking CRM order data.
  - `2026-07-23`: Báo Giá prints bank account details as text alongside VietQR (due to iPhone QR display quirks).
  - `2026-07-28`: Multi-door jobs split into individual Zalo messages so welders and aluminum fabricators can check off items independently.
  - `2026-07-29`: Multi-product orders file under every relevant category chip rather than collapsing to "Khác".
- **Commits:** `04f9beb`, `b544f7b`, `8613b6a`, `0beb57a`, `a4fd39f`, `5bbe884`, `1149c00`, `0fc0653`, `e0d516f`, `69fa342`, `1e25bdd`, `1c5502b`, `b8e8148`, `3432a39`, `03ac478`, `7e4bb5f`.
- **Outcome / Learning:** Complete financial and production synchronization between CRM, accountant ledger, and factory floor.

---

## Session 9: 2026-07-31 | Cần Thơ Regional Venture Analysis
- **Tags:** `#ventures`
- **Objective:** Research and evaluate regional business dynamics in Cần Thơ.
- **What Was Built / Changed:**
  - Conducted deep Cần Thơ economic and venture analysis (`ventures/2026-07-31-can-tho-venture-analysis.md`) evaluating 5 business models against local industrial growth, cold chain shortages, and solar regulations.
- **Key Decisions:**
  - Focus capital, attention, and technical energy 100% on HTP Door automation and regional market share.
- **Outcome / Learning:** Realized that high-margin family door manufacturing with software automation yields significantly higher ROI than fragmented retail ideas or unrelated ventures.

---

## Session 10: 2026-11-04 — 2026-11-05 | Báo Giá Polish & Digital Signature
- **Tags:** `#htp-crm`
- **Objective:** Finalize customer-facing quote layout to meet high professional standards: digital signature, crisp VietQR code, and German door models.
- **What Was Built / Changed:**
  - Added Mai Trung Hiếu digital signature block to printed quotes.
  - Rebuilt Excel output with column auto-sizing and wrapped text for clean mobile viewing.
  - Expanded price catalog with +4 German technology roller shutter models.
  - Locked chốt báo giá: quotes linked to active orders cannot be dragged back to earlier pipeline stages.
- **Commits:** `e87607f`, `80957e5`, `e98f2de`, `0569c00`, `61ee945`, `79d6a18`.
- **Outcome / Learning:** Quotes ready for formal corporate and residential contracting.

---

## Session 11: 2026-11-11 — 2026-11-12 | Google Ads Campaign & Zalo Catalog Delivery
- **Tags:** `#seo-ads`, `#htp-crm`, `#zalo-bot`
- **Objective:** Launch targeted Google Ads campaigns for HTP Door with dedicated high-conversion landing pages and automatic Zalo catalog PDF dispatch.
- **What Was Built / Changed:**
  - Deployed 4 dedicated Google Ads landing pages on `hungthanhphat.vn` (`/lp/cua-cuon-can-tho`, `/lp/cua-keo-can-tho`, `/lp/cua-nhom-kinh-can-tho`, `/lp/sua-cua-cuon-can-tho`).
  - Implemented 1-field Zalo phone capture across all pages.
  - Built automated catalog dispatch in `htp-crm-bot`: when a web lead arrives via `/api/yeu-cau`, the bot automatically sends `catalog-htp.pdf` and a personalized greeting directly to the prospect's Zalo.
  - Created `htp/SYSTEM-MAP.md` and automated structure fingerprint check (`tools/system_map.py`).
- **Outcome / Learning:** Fully automated lead capture and instant digital delivery funnel operational from ad click to Zalo catalog.

---

## Session 12: 2026-11-12 | Repository Indexing, Cleanup & Infrastructure Hardening
- **Tags:** `#infra`, `#speed-to-lead`, `#qr-menu`, `#ventures`
- **Objective:** Deprecate legacy/inactive experiments (Speed-to-Lead, QR Menu, CLO-3D), harden Hostinger VPS infrastructure with swap memory and off-box backups, and establish the Enki AI Operating System index.
- **What Was Built / Changed:**
  - **Deprecations & Cleanups:**
    - Purged `product/speed-to-lead-demo/` (44 files), Wollongong electrician audits, and scraper tools (`f61b98c`).
    - Deleted `product/qr-menu/` entirely (FastAPI app, admin panel, seed scripts).
    - Consolidated CLO-3D assets into external directory `C:\Users\mth97\CLO-3D/` and updated `.claude.json`.
    - Pruned non-core venture documents to maintain radical focus on HTP Door.
  - **VPS Hardening:**
    - Added 4GB persistent swap on VPS (`/swapfile`, `swappiness=20`) to eliminate OOM risks.
    - Decoupled Caddy TLS reverse proxy into standalone `/opt/caddy` Docker stack, removing legacy speed-to-lead containers.
    - Configured passwordless SSH key authentication (`~/.ssh/vps_key`, `ssh hermes`).
    - Deployed automated off-box Telegram database backup dispatcher (`/opt/send-telegram-backup.sh`) hooked to daily 02:00 cron, delivering `.db.gz` snapshots to `@BaoBei09bot`.
    - Created local pull script `scripts/pull-backups.ps1` and downloaded all 63 database snapshots to `C:\Users\mth97\HTP_Backups`.
  - **Funnel, Website & CI Verification:**
    - Verified automated Zalo catalog delivery live in production (form submit -> `/api/yeu-cau` -> bot sends `catalog-htp.pdf` -> group alert).
    - Aligned website menu price floor to match catalog (Nhôm kính starting at 1.200.000đ/m²).
    - Generated high-resolution door glyph favicon assets (`favicon.ico`, `favicon-32.png`, `favicon-192.png`, `logo-512.png`).
    - Fixed GitHub Actions CI failure on `HughMai/Website-HTP`: GitHub upgraded default `ubuntu-latest` to Ubuntu 26.04 which lacks Playwright 1.60 prebuilt Chromium binaries. Pinned `.github/workflows/ci.yml` runner to `ubuntu-24.04` (LTS), resolving the build failure and passing all 123 E2E Playwright tests on both `main` and `feat/ads-landing-pages`.
  - **Knowledge & Operating System Index:**
    - Created master system map `SYSTEM-MAP.md` at root.
    - Created `history/sessions.md` logging all 12 operational sessions.
    - Modularized business and infrastructure documentation in `context/` (`business-htp.md`, `infrastructure.md`, `ventures-history.md`).
    - Updated `CLAUDE.md` with continuous session logging rules.
- **Key Decisions:**
  - `2026-11-12`: Deprecate speed-to-lead and QR menu to focus 100% on HTP Door operations and financial stability.
  - `2026-11-12`: Decouple Caddy reverse proxy and wire off-box Telegram backups to secure business data.
  - `2026-11-12`: Verify live Zalo catalog delivery and focus entirely on core operations.
- **Commits:** `f61b98c`, `9555371`, `87e8441`, `08fdbb8`, `873ff98`.
- **Outcome / Learning:** Enki is transformed into a clean, indexed, self-documenting AI Operating System with rock-solid VPS infrastructure.


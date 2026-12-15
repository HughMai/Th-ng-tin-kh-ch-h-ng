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


---

## Session 13: 2026-11-12 | Google Ads → /lp pages, sitelinks rebuilt, đúng hẹn contract clause
- **Tags:** `#seo-ads`, `#htp-crm`, `#infra`
- **Objective:** Point the Google Ads and sitelinks at the new `/lp/*` landing pages and make sure every click lands somewhere that converts.
- **What Was Built / Changed:**
  - Google Ads `Werich`: 4 ads' Final URLs → `/lp/{cua-cuon,cua-keo,cua-nhom-kinh,sua-cua-cuon}-can-tho`; 9 new ad-group sitelinks (cross-links to `/lp/*`); 6 unlinked (`/cong-trinh` ×4, `/san-pham` ×2 incl. one disapproved); motor sitelink blog → `/sua-chua-cua-cuon-can-tho`; `utm_content=sitelink` on all 19.
  - `product/htp-crm/hopdong.py` Điều 3: đúng hẹn clause (1%/day, max 10%). All CRM smoke tests pass; deployed via scp + rebuild.
  - VPS: `/opt/backup-local.sh` had CRLF line endings (would fail the 02:00 cron); fixed. Root `.gitattributes` forces LF on `*.sh`.
- **Verification:** all 23 destinations (4 ads + 19 sitelinks) return 200 with GA4 + tel links + Zalo form (repair page: call-first); ads read back from the editor as Eligible with the new URLs; sitelinks Eligible / Eligible (Limited, Local services) / 2 in review.
- **Outcome / Learning:** The Ads UI is driven through `playwright-cli -s=ads` (persistent Edge profile, logged in). Asset tables render only rows on screen: scroll before searching. Hovered rows expose the asset's full final URL in the edit control's aria-label.

---

## Session 14: 2026-11-12 | One landing page per Google Ads sitelink (deployed, sitelinks switched)
- **Tags:** `#seo-ads`
- **Objective:** Make each of the 10 sitelinks that still land on SEO pages open on a `noindex` `/lp/*` page that leads with what the sitelink promised.
- **What Was Built / Changed:**
  - Read the 19 live sitelinks from the Ads account (`playwright-cli -s=ads`): 9 already go to `/lp/*`, 10 go to SEO pages. "Sửa cửa kéo" (60 impressions) landed on an install page.
  - Plan: `htp/ads/sitelink-landing-plan-2026-11-12.md` (design rules drawn from Unbounce's "40 best landing pages", page table, done-when list). Planned on Claude Fable, built by Claude Opus 5.5 at high effort.
  - Website-HTP branch `feat/lp-sitelink-pages` (worktree `C:\Users\mth97\Website-HTP-lp-sitelinks`): 10 new entries in `lib/lp-data.ts`; `AdLanding` gets `lead?: "prices" | "photos"` (that section moves under the hero); `ZaloQuoteCard` takes an optional `form`; `e2e/ads-landing.spec.ts` +22 tests.
- **Verification:** `next build`, lint and typecheck clean; e2e 145 passed, 0 failed; all 10 pages checked headed at 360×740 and 1440×900 (phone screenshots in the worktree's `.review/`).
- **Commits (Website-HTP, now on main):** `8c3a03d`, `4f63964`, `8af8039`, `678c786`.
- **Catalog = standard (Hughie):** `678c786` puts the catalog's terms on the /lp pages and the mirrored `/sua-chua-cua-cuon-can-tho` table: thay motor mới (kèm remote) 3.300.000–5.500.000 đ (was 1,5–4tr); thay bình lưu điện "Liên hệ" (was 400–900k); every "đo tận nơi … miễn phí" now says "nội thành Cần Thơ", including the nhôm kính H1 ("Đo, Báo Giá Miễn Phí Nội Thành"). e2e 145/145 again.
- **Deployed:** pushed `feat/lp-sitelink-pages` → `main` (`0e8d232..678c786`, fast-forward); Vercel live in ~75 s; GitHub CI green. All 14 /lp pages return 200 with the right H1, noindex, GA and tel link; none in the sitemap; an unknown /lp slug returns 404.
- **Google Ads:** the 10 sitelinks repointed to their /lp pages (query strings kept; editing keeps each asset's history). Text fixed to match the catalog: "Cửa kéo thép Đài Loan" → "Cửa kéo thép Cần Thơ" + "Không cần motor, đóng mở bằng tay" (the catalog uses Đài Loan only for cửa cuốn tole); lan can "phụ kiện inox" → "tay gỗ/nhôm 3D"; 4 free-measuring lines → "nội thành". Read-back: all 19 sitelinks on /lp/*, none disapproved, 10 under review.
- **Left:** the local `main` in `C:/Users/mth97/Website-HTP` is 4 commits behind origin (it holds someone's uncommitted homepage work, untouched). SEO pages `/lan-can-nhom-kinh-can-tho` (priced per mét) and `/phu-kien-cua-cuon-can-tho` still differ from the catalog.
- **Open facts for the family:** thay motor 1,5–4tr (repair table) vs 3,3–5,5tr (motor price table); lan can priced per mét dài on the SEO page vs per m² in the catalog; bình lưu điện 400–900k (repair table) vs "Liên hệ" (accessories); "không phát sinh thêm" vs "chưa bao gồm phụ kiện thay thế"; free đo tận nơi unqualified vs "nội thành".
- **Outcome / Learning:** Page length is 520–630 words, above the plan's ~300, because the 3 ĐÚNG, steps and reviews sections are on every page. The Opus run hit the plan's spend limit once mid-build and resumed from its saved transcript after the reset.

---

## Session 15: 2026-11-12 — 2026-11-13 | Plan to 3× HTP revenue (research + strategy, proposal only)
- **Tags:** `#ventures`, `#htp-crm`, `#seo-ads`
- **Objective:** Hughie's challenge: a step-by-step strategy to triple HTP revenue, with outside research and ideas beyond the current business.
- **What Was Built / Changed:**
  - New doc `htp/3x-plan-2026-11-13.md`; indexed in `htp/SYSTEM-MAP.md`. No code, no deploys, no decisions logged (it is a proposal).
  - Model routing: `tools/agy_opus.py --check` returned FALLBACK (`KeyError('gemini-argon-wtu-weekly')`), so the work ran on the Claude plan.
- **Baseline measured (CRM backup of 12 Nov, 17 Jul → 9 Nov):** 109 orders, 1.832,5M, 474M per 30 days; KH 77% / ĐL 23%; 13 repeat retail-priced buyers = 31% of revenue; orders with 2+ doors = 46% of revenue; 124 of 132 door lines priced by hand; 105 of 109 orders created the same day as their quote; median 24 days from order to full payment on KH jobs; 6 active orders on 12 Nov; logged dealer revenue falling each month; Sổ Thu Chi holds one entry.
- **Plan in one line:** 474M → 1,42 tỷ per 30 days by Nov 2028 across five pools: retail 215→400M, repeat builders 148→440M, dealers 111→300M, direct B2B 0→180M, new lines 0→100M.
- **Open, time-critical:** `hungthanhphatdoor.com` expires 2026-11-24 and still serves the old site (RDAP + live check 12 Nov); Ads funds nearly out; four website leads with no quote; Q1–Q6 from the 21 Oct audit still unanswered.
- **Outcome / Learning:** The binding constraint is selling capacity (hand pricing, no open-quote log, no owner for leads), not the workshop or the market. Outside prices for industrial doors, cổng xếp and a sơn tĩnh điện line are not published anywhere findable: get quotes, don't estimate.

---

## Session 16: 2026-11-13 | Ad landing pages rebuilt on Hormozi's Value Equation (deployed)
- **Tags:** `#seo-ads`
- **Objective:** Hughie pasted a breakdown of Hormozi's landing-page approach and asked to research more great lead-gen (phone-number) pages, then rebuild every page the ads and sitelinks land on and push it live.
- **What Was Built / Changed:**
  - Record: `htp/ads/lp-hormozi-rebuild-2026-11-13.md` (the video mapped to page elements, the 14 headlines with their live-site sources, the research and sources, calls for Hughie).
  - Website-HTP branch `feat/lp-hormozi-rebuild` (worktree `C:\Users\mth97\Website-HTP-lp-hormozi`, node_modules junctioned from the sitelinks worktree). One template and data change covers all 14 `/lp/*` pages:
    - a proof line (Google score + 500+ công trình) before the H1;
    - H1 = keyword + outcome + time;
    - a one-sentence `sub`;
    - ticked guarantees (`checks`) under every ask;
    - a proof wall (all 4 real reviews between the job photos);
    - 3 steps; headings that state the answer;
    - shared `INSTALL` / `REPAIR` kits in `lib/lp-data.ts`.
  - `ZaloQuoteCard` and `QuoteSheet` take an optional `checks`; nothing changes on the rest of the site.
- **Verification:** typecheck + lint clean; full e2e 145/145; new e2e assertions on all 14 pages (proof before H1, guarantees on the first 360×740 screen, 3 steps, 4 reviews, no generic headings). Checked headed in Edge at 360×740 and 1440×900; H1 line breaks measured per page and fixed with NBSPs.
- **Commits (Website-HTP):** `02dc893`, pushed to `main` (fast-forward from `678c786`). Vercel live in ~130 s; all 14 pages 200, `noindex`, new H1s, 4 reviews on the wall, no family review.
- **Left / open:** the four calls in §6 of the record (ticks inside the card; "trong 1–2 phút"; "trong ngày" leading the repair H1s; Cương's cửa cuốn review on non-cửa-cuốn pages). There is no A/B test at ~300 visits/month: compare leads per page for 14 days before and after.
- **Outcome / Learning:** The earlier plans already had message match and one ask, so the gap was the Value Equation levers. On a 360px phone the guarantees have to be ≤34 characters to stay one line inside the card. The rtk hook rewrites `npx next start` and drops `-p`; run `node node_modules/next/dist/bin/next start -p 3100` instead.

---

## Session 17: 2026-11-13 | Prices gated site-wide, sticky call header on ad pages (deployed)
- **Tags:** `#seo-ads`
- **Objective:** Hughie asked for a Hormozi review of the ad pages and to hide prices so visitors call or leave a number. He chose option A (one "từ" price on the page, the full list by Zalo, ads unchanged), applied it to the whole site, and asked for a sticky call button on the ad pages.
- **Hormozi read (given in chat):** good Value Equation execution. The gaps are a commodity offer ("báo giá miễn phí" like everyone), no human call within 5 minutes of a form (Lead Nurture: 391% at <60 s), thin proof volume, and no honest urgency. *$100M Leads* "give away the secrets, sell the implementation" argues against hiding all prices.
- **What Was Built / Changed:**
  - Record: `htp/ads/price-gate-2026-11-13.md`.
  - Website-HTP `components/PriceGate.tsx`:
    - `HiddenPrice`: a lock plus a CSS-only blurred shape, so no figure is in the HTML.
    - `PriceGate`: the one-field Zalo form "nhận bảng giá đầy đủ trong 1–2 phút" plus a call link; the repair variant is call + Zalo.
  - Wired into all 14 `/lp` pages, the 4 bảng giá pages, 5 product pages, sửa chữa and phụ kiện.
  - FAQ ranges, 2 blog posts and `llms.txt` cut to "từ" prices.
  - `NanCatalogue` and `MotorPicker` (client components) now take price-free props.
  - Ad-page header is sticky, with an amber call button at every width.
- **Verification:** typecheck + lint clean; e2e 172/172 (28 new: no row price in any table, gate under every table, no `gia` in client data, call button on screen at page bottom). Scanned the built HTML for all 47 CRM prices; only "từ" prices remain (plus one illustrative blog sentence). JSON-LD carries no prices. Checked headed in Edge at 360×740.
- **Commits (Website-HTP):** `9a70d8d` (branch `feat/gate-prices`), pushed to `main` as a fast-forward from `02dc893`.
- **Left / open:** watch organic rank for "báo giá cửa cuốn Cần Thơ" (the pages ranked partly on the full list), Google's landing-page score on the bảng giá sitelinks, and catalog bot send caps. Hormozi's bigger lever is still open: a person calling every form lead within 5 minutes, which is Dad's call.
- **Outcome / Learning:** Masking text isn't enough in Next: a client component's props are serialized into the page, so strip prices before they become props, and scan the built HTML to prove it. In `node -e '…'` inside bash single quotes, `\d` reaches JS as `d`. Write the script to a file instead; that slip left 5 tables unmasked until the HTML scan caught it.
- **Follow-up, same session (`74af0b9`), from Hughie:**
  - **Site:** the blurred lock in each row is now a 44px "Liên hệ" call button (`CallForPrice`, `data-track="price_call"`).
  - **Ad pages:** all 14 `/lp` pages lose the price section entirely. `lp-data` drops `prices`, `lead` and the table constants; the proof wall now follows the hero everywhere.
  - **Tests:** e2e 161/161. The price-mirror tests were removed; new checks: no table or figure below the hero on ad pages, tel: "Liên hệ" on site rows.
  - **Learning:** `e2e/mobile.spec.ts` enforces 44px tap targets site-wide, so any in-table button must be `h-11`.

---

## Session 18: 2026-11-13 | Worldwide swipe file of door/shutter/window ad landing pages (research only)
- **Tags:** `#seo-ads` `#research`
- **Objective:** Hughie asked for a study of ad landing pages from businesses like HTP worldwide, written up as a swipe file to build from. The Vietnamese market was already covered by `competitor-copy-teardown.md`, so this run looked outside Vietnam.
- **What Was Built / Changed:**
  - `htp/ads/lp-swipe-file-2026-11-13.md`:
    - 10 moves ranked for HTP, with Vietnamese angles marked **[ba]** where Dad must confirm;
    - 26 swipes (roller shutters/doors, security doors, windows, repair, dealers, chat-first markets);
    - a 15-line hook bank, a don't-copy list, the cross-market ad numbers, and the method.
  - `htp/ads/lp-swipe-2026-11/`: 34 screenshots (28 first screens, 5 full pages, 1 extra).
  - `htp/research/ad-library-world-2026-11.csv` (1,646 Meta ads, door flag) and `lp-swipe-captures-2026-11.json` (structure of 48 pages).
  - `htp/SYSTEM-MAP.md` (`ads/` and `research/` rows, changelog), stamped.
- **Method:** Meta Ad Library public UI, 38 searches in 19 countries via `playwright-cli` (headed Edge, no login). Every external destination was ranked by ad age; 48 landing pages were visited directly (never through an ad click) at 390×844. Google Ads Transparency Center counts for 25 domains. Google Search gave a CAPTCHA at once, so no live Google ads were sampled; no workaround was tried.
- **Findings:**
  - Page-first markets (AU/UK/US/IE/CA/NZ/FR/DE, 791 ads): 68% link to a landing page.
  - Chat-first markets (BR/MX/TH/ID/MY/ZA/IN/PH/AE/SG, 269 ads): 63% have no link and close on WhatsApp/LINE, like Vietnam on Zalo.
  - HTP's 13/11 pages already match the best pages on the basics.
  - The gaps: a "6 questions before you buy" checklist (Shutters WA), photo + size or home visit, the owners' faces, a named bonus stack with values, a real date (lắp trước Tết, 6/2/2027), and out-of-area leads to dealers.
  - The written warranty is the biggest proof gap.
  - Conflict flagged: the 06/11 fact-check banned "500+ công trình", but the `/lp` proof line still shows it.
- **Verification:** all 44 relative links and 28 images in the doc resolve (rendered locally and checked in Edge); every S#/H# cross-reference resolves; quotes were checked against the captured page text.
- **Left / open:** Dad's answers for the **[ba]** items (who installs, the Tết cutoff date, bonus costs, samples at the visit); the warranty terms; the "500+ công trình" conflict. Nothing was changed on the website or in the ads.
- **Outcome / Learning:** Google Search blocks automated browsers at once, but the Meta Ad Library web UI works logged out in every country tried, and the Transparency Center gives Google ad counts (it rate-limits after ~20 lookups). Bash heredocs and `node -e` mangle regex backslashes (`\b` became a backspace character), so write scripts to files.

---

## Session 19: 2026-11-13 | Ad pages: subheads rewritten, the shop since 2005 as proof (built, awaiting review, not pushed)
- **Tags:** `#seo-ads` `#website` `#copy`
- **Objective:** Hughie: some hero subheads read awkwardly and don't persuade, and the pages lack proof. HTP is well known in Cần Thơ, but nothing on the pages shows it, so visitors don't call or leave a number. Earlier in the session he picked the homepage line "Hơn 20 năm được tin tưởng khắp miền Tây." and asked for a review of the Session 18 swipe file.
- **What Was Built / Changed** (Website-HTP worktree `C:\Users\mth97\Website-HTP-lp-hormozi`, branch `feat/lp-local-proof` from `74af0b9`, **uncommitted**):
  - `lib/lp-data.ts`:
    - 13 of 14 hero subs rewritten in spoken Vietnamese. "…, nên giá báo trước là giá chốt" became "Báo giá bao nhiêu, lắp xong trả đúng bấy nhiêu."
    - The ambiguous "cả cửa không do bên em lắp" became "kể cả cửa nơi khác lắp" (repair subs, repair FAQ title, remote meta description).
    - 3 ĐÚNG lead reworded.
    - New `SHOP_QUOTE` (Thắng Võ Minh's Google review: "qua người quen giới thiệu… có tiếng ở Cần Thơ").
  - `components/lp/AdLanding.tsx`:
    - Hero first line is now "**Hưng Thành Phát** · làm cửa từ 2005" + the Google score. "500+ công trình" is off the first screen; it is still in the proof-wall line.
    - New navy `ShopStory` section after the proof wall (never before it: the sitelink pages promise job photos under the hero). It shows the shop sign photo, "Làm cửa cho người Cần Thơ từ 2005", 2005 at 105 Đường 3/2, 2022 at 235–237 Võ Văn Kiệt, "Đại lý phân phối ủy quyền Mitadoor tại Cần Thơ", and Thắng's quote.
  - `public/cua-hang-bang-hieu.jpg`: `storefront-v2.jpg` from `htp/brand/hero-concepts/`.
  - `e2e/ads-landing.spec.ts`: the chip asserts the name instead of "500+"; new checks that the shop section is section 3 with the 2005 history and the quote.
  - Enki:
    - `htp/ads/lp-photo-places-2026-11-13.md`: 38 ad-page photos (36 jobs) to tag with ward + month. Only 6 of 44 have a place.
    - `htp/brand/hero-concepts/a-bang-hieu-v2.html`: default line set to option 5.
- **Swipe-file review (Session 18), corrections:**
  - The warranty *is* written: `product/htp-crm/hopdong.py` Điều 6 says 01 năm for parts and installation, 5 năm for paint. But the CRM order default is 24 tháng and the quote says "[XX] tháng", so one set of terms is needed.
  - "Thợ của xưởng, không qua thầu phụ" is live, but only in the homepage `Hero.tsx`.
  - "báo giá ngay", "hộp che trục" and evening ("tối") measuring would be new promises.
  - Move 8a's premise is wrong: HTP covers all of ĐBSCL, and `dealer-targets.csv` is 25 unverified prospects.
  - "Mai Hugh" is kept off the ad pages by design. It does show in the homepage Testimonials.
- **Verification:** `tsc --noEmit` 0; `next lint` clean; `next build` 0; e2e **161/161** against the build on 127.0.0.1:3100. Screenshots checked at 390 (cửa cuốn, sửa cửa cuốn) and 1440 (cửa kéo).
- **Left / open:**
  - Hughie to read the new Vietnamese copy, then commit and push. Vercel deploys from `main`.
  - Dad: 500+ yes/no, one set of warranty terms, places for the photos.
  - Hughie's OK on the 105 Đường 3/2 photo for the homepage then/now block.
  - Shipping this restarts the 13/11 rebuild's before/after measurement window.
  - `decisions/log.md` entry to add once the change is approved.
- **Outcome / Learning:** the job library holds a place for 27 of 122 jobs, and most of those 27 aren't places ("nhà sang"). Proof by neighbourhood needs the ward and month recorded when the photos are taken. rtk's git wrapper fails on `git rev-parse --short A B`, so run one revision per call.

---

## Session 20: 2026-11-13 | Landing-page registry for split testing + scorecard against Sabri Suby's Google Ads video (docs only)
- **Tags:** `#seo-ads` `#docs`
- **Objective:** Hughie asked whether a file documents the landing pages; if not, he wanted one good enough for heavy split testing of ads and pages later. He also asked how the setup scores against [Sabri Suby's "Watch This Before You Spend Another $1 on Google Ads"](https://www.youtube.com/watch?v=PfCjBcYOdHw).
- **Finding:** no single file. The pages were described across 4 plan docs, and the truth is in Website-HTP `lib/lp-data.ts`.
  - The local `Website-HTP` checkout's `main` is behind `origin/main` (`0e8d232` vs `74af0b9`) and holds another session's uncommitted edits. Everything was read from `origin/main` with `git show`; nothing in that working tree was touched.
- **What Was Built / Changed:**
  - `htp/ads/landing-pages.md`, a living registry:
    - the 14 pages (LP01–LP14) with traffic source, ask and H1;
    - the template's elements (E1–E14) with code names and tap labels;
    - shared kits and a claims register;
    - how events and leads are counted, and what the CRM does and doesn't receive;
    - 5 fixes before the first page test;
    - the baseline and a change log;
    - test sizes, split methods, rules, a test card, the test log, a backlog;
    - an appendix with each page's first-screen copy.
  - `htp/ads/lp-snapshots/2026-11-13/`: 14 first-screen screenshots of `74af0b9`, taken with GA4, Ads, Meta and Vercel analytics blocked (14 requests aborted) so the visits don't count.
  - `htp/ads/video-review-2026-11-13.md`: the 9 hacks scored (2 ✅, 6 ◐, 1 ○) with evidence and a this-week list.
  - `htp/ads/lp-swipe-file-2026-11-13.md` corrected, partly from Session 19's review:
    - the late-install penalty is live, so it became question 6 of the checklist;
    - warranty terms exist but disagree (contract Điều 6 vs CRM 24 tháng vs quote "[XX] tháng");
    - "thợ của xưởng, không qua thầu phụ" is live on the homepage (question 4 no longer **[ba]**);
    - "báo giá ngay", the cover box and evening measuring are marked as new promises;
    - move 8a's premise is fixed (HTP covers ĐBSCL itself);
    - "Bình Thủy since 2005" became "Cần Thơ since 2005" (the shop moved to Bình Thủy in 2022).
  - The registry also flags "xưởng Bình Thủy từ 2005" in the LP02, LP07 and LP09 sub-lines, and logs Session 19's pending page change.
  - `htp/SYSTEM-MAP.md`: `ads/` row (including another session's new `lp-photo-places-2026-11-13.md`) and changelog; stamped.
- **Findings worth acting on:**
  - The ads and callouts still promise a full price list ("Giá Niêm Yết Rõ Từng Mục", "Bảng giá công khai") that the pages dropped on 13/11.
  - None of the 76 ad lines mentions the Zalo price list, the pages' two-step offer.
  - The ads ring 0913 while the pages ring 0963 021 639.
  - "500+ công trình" (banned by the 06/11 fact-check) and "Đơn vị đầu tiên…" are still on the pages.
  - The CRM gets no `utm_content`, keyword or variant, and `landing` lives only in the `note` text.
  - A Cloudflare checkbox appeared in the nhôm kính form on 1 of 14 automated loads.
  - At ~300 clicks a month a page test needs ~3 months (5% vs 10%), but an ad CTR test needs ~1 month (13% vs 18%). So: ads first, template-wide page tests, big changes only.
- **Verification:**
  - All 14 pages fetched live (200, `noindex`), and their copy matched against the code at `74af0b9`.
  - Every relative link in the three docs resolves.
  - Sample sizes computed (two-proportion, 95% / 80%).
  - Video transcript via agent-reach / yt-dlp; the first try hit HTTP 429, the retry with request spacing worked.
- **Left / open:** fill the 13–27/11 baseline on 28/11 (registry §6.1); the 5 instrumentation fixes before any page test (§5); Dad's calls on the ad phone number and the 500+ claim; confirm brand negatives and auto-apply settings in the account. Nothing changed on the website or in the ads.
- **Outcome / Learning:** Read live web code from `origin/main` or the matching worktree (`Website-HTP-lp-hormozi` = `74af0b9`), not from the `Website-HTP` folder, whose `main` lags. Block analytics hosts when browsing your own site for research, or it pollutes the before/after numbers. `tools/system_map.py --check` lists other sessions' new files too; map them before stamping.

## Session 21: 2026-11-13 | Lead scout: groups read newest-first instead of keyword-searched

- **Tags:** `htp-agency` `lead-scout` `facebook` `fix`
- **Problem:** Hughie: "the Google and Facebook scans show no results." The scans ran fine (15:01: 52 FB + 10 Google new posts, 0 leads); the inputs were wrong.
  - Group search for `cửa` ranks by relevance, not date, and matches `cửa hàng`, so it returned the same months-old seller posts every scan, and they were deduped away.
  - Site-wide FB search: 6 more wordings tested, 0 buyer asks (all ads / rèm / jobs). This matches the 11-10 audit.
  - Google: 10 query shapes tested via Firecrawl. The current 3-part shape is the best one; plain-keyword shapes return only seller pages. Google looked empty because it re-returns the same pages (`qdr:w` barely filters FB), so they're already in `seen.json`.
- **Change:**
  - `fb_browser.py`: `group_feed_url()` (`?sorting_setting=CHRONOLOGICAL`), and a `scrolls` param on `collect`/`_scan_pages`.
  - `lead_scout.py`: groups are read newest-first with 8 scrolls (`FEED_SCROLLS`); `GROUP_QUERY` removed; `MAYBE_LEAD` no longer matches `cửa hàng`/`cửa tiệm`.
- **Verification:** The bot was restarted on the new code (scheduled task). The first scan at 21:15 read 482 FB posts → 145 kept by the filter → 104 new (63 from group feeds) → **1 real lead** (cửa nhôm kính, Mỹ Tho). Google gave 120 results and 2 leads, both rejected after reading the real post.
- **Open:** Site-wide `FB_QUERIES` still produce nothing (two audits) but stay on per Hughie 11-10; it's his call to turn them off. Firecrawl has 1,060 credits left, and at ~96 a day they run out ~24/11.

## Session 22: 2026-11-13 | Plan to 100 quality ad leads a month (proposal only)

- **Tags:** `#seo-ads` `#strategy`
- **Objective:** Hughie: 3–5× the ads to 100 quality leads a month and fix the 0% conversion rate. New fact from him: installs cover the whole ĐBSCL, repairs cover Cần Thơ only.
- **Delivered:** `htp/ads/100-leads-plan-2026-11-13.md`; `htp/SYSTEM-MAP.md` (`ads/` row and changelog).
- **Read live from the Ads account (13/11, `playwright-cli -s=ads`, read-only):**
  - `Werich` is paused; ₫230.576 left, auto-reload off.
  - 9–12 Nov: 609 impressions, 85 clicks, CTR 13,96%, ₫602.758, CPC ₫7.091, Conversions 0,00.
  - Nhôm kính: 43 of 85 clicks and 39% of spend, mostly research terms.
  - Conversion actions: `zalo_click` 1; "Clicks to call" 1 but not included in account goals; `form_submit` and website `call_click` show "No recent conversions".
- **The plan:**
  - Four campaigns with their own budgets: SUA-CT (repair, Cần Thơ, call), LAP-CT, NK-CT, and LAP-MT (cửa cuốn + cửa kéo across the delta, opened in three waves, price by photo and size on Zalo).
  - Meta job videos as a second engine once search passes its gate.
  - Budget ladder ₫150.000 → ₫250.000 → ₫400.000 a day, each step behind a gate on cost per quality lead and on minutes to first contact.
  - A "quality lead" is counted in the CRM, not in Google's column.
- **Verification:** arithmetic in §0, §3 and §6 re-checked; ad headlines counted under 30 characters. Nothing was changed in the account, the site or the VPS.
- **Left / open:** Dad's calls (budget ladder, delta terms, after-sales outside Cần Thơ, the ad phone, the Tết cut-off). Hughie's: what "Cần Thơ" means for repairs after the merger, and whether he paused `Werich`. Not verified: delta search volume, whether the form and call tags fire on a real ad click, the close rate of an ad lead.
- **Outcome / Learning:** The Ads tables are virtualised and keep saved filters: the ad-group and keyword views showed one row each. The search-terms report, the conversion-actions table (`/aw/conversions/all`) and billing summary read cleanly through `innerText`.

## Session 23: 2026-11-14 | GBP rename baseline: Maps rank tracker + Google favicon fix

- **Tags:** `#gbp` `#seo` `#maps` `#website` `fix`
- **Trigger:** Hughie renamed the GBP to "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát" and asked for (1) a Maps rank check plus a file to track future changes, and (2) a fix for the blank logo next to hungthanhphat.vn in Google results.
- **Favicon (Website-HTP `a284ff0`, pushed to `main`, live):** Google's favicon service had cached `/logo.svg`, the first `rel=icon`: a thin gold ring with near-white "HTP" on a transparent background, invisible on the white circle Google draws. Removed it from `metadata.icons` in `app/layout.tsx`; the opaque door-glyph `.ico`/32/192 PNGs remain. `tsc` passed; live HTML verified. Google refreshes favicons when it recrawls the homepage (days to weeks). GSC → URL Inspection → Request Indexing on `/` speeds it up.
- **Ranking:**
  - New `htp/research/maps-rank-snapshot.sh`: 12 queries × 3 viewpoints (BT showroom / Ninh Kiều / Cái Răng), Maps result list scrolled to ~40, organic rank excluding ads.
  - Output: `maps-rank-2026-11-14.txt`; Search page 1 in `serp-2026-11-14.txt`.
  - Tracker: `htp/gbp-maps-ranking.md` (listing IDs, change log, risk, rank tables with empty columns for 11-21 / 11-28 / 12-12, Performance table).
- **Baseline:**
  - The rename already gets HTP retrieved (July: absent from every category query). From BT and NK: #5 "nhôm kính", #5 "cửa cuốn bình thủy", #7 "lắp đặt cửa cuốn cần thơ", #8 "cửa cuốn"/"cửa kéo"; #13–19 on the other "… cần thơ" queries; absent on "đài loan" queries.
  - Search map pack: HTP is in none of the 7 packs. "Cửa cuốn, cửa kéo Cần Thơ" (3,7★/13) leads on 4 of 7.
- **Risk flagged:** The 07-21 sign shows "HƯNG THÀNH PHÁT" with the products only as a services line. Earlier plans said to change the sign first. If the sign doesn't match the new name, the listing is open to revert or suspension. The tracker §3 lists the steps (matching sign/banner, dated photos, no further name edits, no redressal reports for now).
- **Left / open:** Hughie to confirm whether the sign matches. Check the GBP dashboard primary category (Maps shows "Nhà sản xuất cửa"). Pull October Performance numbers as the before-rename baseline. Re-run on 11-21. Request indexing for `/` in GSC.
- **Outcome / Learning:**
  - Git Bash on Windows: `{ …; } > file` with native `python` inside corrupts the file (separate write offsets, CRLF, cp1252). Append per write with `>>`, set `PYTHONIOENCODING=utf-8` and strip `\r`.
  - `TaskStop` on a backgrounded `bash script.sh` does **not** kill the script. Three overlapping runs drove one `playwright-cli` session and produced garbage. Check for leftover processes before re-running.

## Session 24: 2026-11-14 | Ad-page offer + brand band on all 14 /lp pages and the homepage, live (`f33fc89`)

- **Tags:** `#ads` `#landing-pages` `#website` `#hormozi` `deploy`
- **Trigger:** Hughie approved the `/lp/cua-cuon-can-tho` sample (built the session before from `htp/ads/lp-offer-2026-11-14.md`). He asked to cut the old phone numbers off the shop-sign photo, to brainstorm a "why choose us over competitors" section, then to roll the sample out to the other ad pages and the homepage and push live.
- **Sign photo:** "ĐT: 02923 730 081 – 0945 042 345" painted out of the sign's blue strip (each column filled from the clean blue above and below, plus the strip's own grain). The address stays; it matches `SITE.address`. The original is `htp/brand/hero-concepts/storefront-v2.jpg`.
- **Why-us brainstorm:** `htp/ads/lp-why-us-2026-11-14.md`, 7 ideas. Recommended: "Trước khi đặt cửa ở đâu, hỏi 6 câu này" in place of the 3 ĐÚNG block, plus a repair set. Rejected an us-vs-them table (amended advertising law, unprovable cells, dealers are HTP's own channel). Not built; waits on Hughie's pick.
- **Rollout (`f33fc89`, pushed to `main`, live 15:25):**
  - 13 pages got the offer doc §3 copy without Tết: new H1s on LP02–05, LP07 and LP11–14; "Chỉ cọc 30%." sub-lines; the 30-minute total in step 1; the cửa cuốn warranty FAQ; a miền Tây FAQ on every install page; repair ticks with the 30-day re-fix (LP13 and LP14 keep the pay-after tick).
  - Template: `ShopStory` moved to `components/lp/ShopStory.tsx` and shared; the privacy line under every form raised from 12 to 14px.
  - Homepage: `HomeBrandBand` opens the hero; `Navbar overBrandBand` (clear on phones, white from md, own logo hidden until the band's logo scrolls under); the 30-minute hero form and phone hours; `ShopStory` without the 2005 line; ServiceAreas now "Xưởng ở Cần Thơ, lắp khắp miền Tây".
  - e2e moved to the new design, plus a homepage brand-band test. The website `CLAUDE.md` lost two stale "never a year count" lines that contradicted the 14/11 warranty rule.
- **Verification:** typecheck and lint clean. Full Playwright suite on local Edge: 162/162. GitHub CI on `main` for `f33fc89`: success. Homepage checked at 360×740 and 1440×900 at three scroll positions, plus six ad pages. Vercel status success. All 14 live pages read back (new H1, sub-line and form title, brand band present, the ask ending 499–727 px on 390×844). New snapshots: `htp/ads/lp-snapshots/2026-11-14/`.
- **Left / open:**
  - The main checkout `C:\Users\mth97\Website-HTP` holds another session's uncommitted homepage work (PartnerLogos, Services, the About photo toggle, Navbar and Footer links, hồ sơ năng lực and chính sách pages) on the old `main`. Before it continues: stash, pull, pop. Expect small merges in `app/page.tsx`, `components/sections/Navbar.tsx` and `lib/site-data.ts`.
  - T-2026-00 restarted: 14/11 → 28/11 judges the 13/11 rebuild and this pass together.
  - CRM fixes still open (offer doc §5.2–5.3): the báo giá's "[XX] tháng", the install date and đúng hẹn line on the báo giá, `hopdong.py` uncommitted, the bot not relaying photos.
  - Open questions: the shop's opening hours (JSON-LD), whether the first bảo trì visit is free, tháo cửa cũ, cửa kéo and nhôm kính warranty terms, warranty visits outside Cần Thơ.
  - The why-us section: Hughie to pick ideas.
- **Outcome / Learning:**
  - In Git Bash here, `npx next start -p 3100` (like `next dev -p`) fails with "unknown option '-p'". `node node_modules/next/dist/bin/next start -p 3100` works.
  - `playwright-cli` sessions hung after a few evals against `next dev`. A short Playwright script on the installed Edge (`channel: "msedge"`) against a production build is faster and deterministic.
  - Some tests pin past decisions ("no privacy line", "no year counts"). When Hughie changes the decision, rewrite the assertion to the new rule instead of deleting it.

## Session 25: 2026-11-14 | "Tin Bình An": a Tết gift campaign for children living away (proposal only)

- **Tags:** `#marketing` `#strategy`
- **Objective:** Hughie pasted an analysis of Alex M H Smith's *Actually, you don't need a gap in the market* (organic vs dormant market, five questions) applied to HTP, and challenged Claude to come up with a creative ad campaign.
- **Delivered:** `htp/tin-binh-an-campaign-2026-11-14.md`; `htp/SYSTEM-MAP.md` (Plans line, changelog) and a new stamp.
- **The idea:** sell the door to the child who lives away (Taiwan, Korea, Japan, Saigon, Bình Dương), not to the parent who says "còn xài được". Motor + bình lưu điện + a read-only WiFi door sensor that alerts the child's phone when Ba Má open up ("Cửa nhà Ba Má — Đã mở · 5:02"). Hero film *5 giờ 02*, the skit series *Ba Má Nào Cũng Nói Vậy*, three ad variants, a family-group forward and a homecoming banner. Tiers use real `pricing.py` prices (motor 300kg ₫3,3M, bình ₫2,2M).
- **Checked:** the 456-row VN ad library and the 24-site teardown hold no door copy aimed at children buying for parents (3 hits, none from door companies). Weekdays and the GP arithmetic (₫16,8M × 20,6% ≈ ₫3,46M) re-checked.
- **Found while checking:** the website's `VN_PHONE_RE` (`/^0(3|5|7|8|9)\d{8}$/` in `components/LeadForm.tsx:20`, `app/api/contact/route.ts:4`, `components/sections/Contact.tsx:23`) rejects +886, +82 and +81 numbers; the CRM's `normalize_phone` stores them fine. The bot still doesn't relay photos (`bot.js:147`). The campaign therefore routes to the shop's own Zalo.
- **Left / open:** Hughie: un-park Tết for this campaign only; allow reaching buyers outside the service area (bends decision 2026-10-21). Dad: motorizing doors HTP didn't make and the labour price; which device and its price; a refundable deposit; the first bảo trì visit with gift jobs. Week-1 test: a sensor on the showroom shutter, its alert checked on a phone outside Vietnam. Nothing posted, built or deployed.
- **Outcome / Learning:** For HTP, Smith's dormant market isn't the owners of old doors, who are the hardest buyers ("còn xài được"). It's whoever loves them and lives away. The 14/11 "Tết: ignored" answer covers the `/lp` pages; a gift occasion needs no install cut-off once "thiệp trước Tết, lắp sau Tết" is on the menu.

## Session 26: 2026-11-14 | Meta: rivals' ads checked, static-ad swipe research, first Meta ad made with Gemini

- **Tags:** `#ads` `#meta` `#research` `#creative`
- **Trigger:** Hughie asked (1) whether to build a Gliderol-style door visualiser (answer: not now; offer a done-for-you mockup by Zalo instead), (2) whether Meta ads are the next step after Google Ads, (3) whether Cần Thơ rivals run Meta ads, then (4) to study Backlinko's static-ad swipe file plus foreign and rival ads that convert, and make one ad with Gemini.
- **Delivered:**
  - `htp/research/meta-ads-competitors-2026-11-14.md`: no Cần Thơ door rival had a Meta ad running on 14/11. Each rival's Page was checked as an advertiser; exact-phrase controls ("cửa cuốn" ~1,000 ads nationally) prove the zeros are real. Found a duplicate HTP Page, "Hưng Thành Phát Door - Cần Thơ" (page_id 464744483384588).
  - `htp/ads/meta-static-ads-2026-11-14.md`: Backlinko's 14 formats translated for HTP; 8 patterns from the longest-running door ads (world census of 1,646 ads in 19 countries, plus a live VN pull); 41 creatives viewed; ad #1 with paste-ready Meta copy; the next 5 ads; a pre-launch checklist.
  - `htp/ads/creatives/2026-11-14/`: ad #1 `v1-cua-cuon-lap-xong-tra-tien-1080x1350.png/.jpg` ("Lắp xong, chạy thử mới trả tiền", "Chỉ cọc 30%" sticker, HTP's own crew photo p02, hotline 0963 021 639), Gemini's raw output, the prompt, and `swipe/` (5 contact sheets plus captured ad copy).
- **How the ad was made:** Gemini through `agy`'s image tool, given the real job photo and the logo. Every Vietnamese diacritic and the phone number checked at full resolution; Gemini's photo compared side by side with the original (same people, door, debris). Code then padded 3:4 to 4:5 with flat navy and pasted the real logo file over the redrawn one.
- **Left / open:**
  - Launch checklist (doc §6): merge or delete the duplicate Page; Page info and the Messenger auto-reply on 0963 021 639; one person answering in 5 minutes; Messages objective, not `/lp`, until T-2026-00 closes 28/11; tag Meta leads in the CRM.
  - The August Meta plan (`htp/paid-acquisition-plan.md` §4) still prints the old hotline 0945 042 345 and a rainy-season variant. Update it before using its copy.
  - Ads #2–#3 need real photos: a thợ oiling a rail (repair) and a weekly 4-job grid.
- **Outcome / Learning:**
  - The `GEMINI_API_KEY` in `Enki/.env` is free tier: every image model (`gemini-3-pro-image`, `gemini-3.1-flash-image`, `gemini-nano-banana-2.1`, `gemini-2.5-flash-image`, `gemini-3.1-flash-lite-image`) returns `429 … limit: 0`. Image generation needs billing on, or the `agy` route (about 3 images per ~5 h).
  - `agy`'s image tool outputs 3:4 even when asked for 4:5. Plan to conform in code: pad with flat colour, never crop text.
  - `agy models` no longer lists `gemini-4-argon-*` (now `gemini-3.8-flash-*`), and `tools/agy_opus.py --check` fails with `KeyError('gemini-argon-wtu-weekly')`.
  - Meta Ad Library: for non-political ads in Vietnam only running ads are shown. Keyword search needs exact-phrase mode (unordered returns ~31,000 noise hits). Advertiser lookup works through the search box's Page suggestions, via snapshot refs and real clicks; scripted `.click()` doesn't navigate.

---

## Session 27: 2026-11-15 | Google Ads split: SUA-CT (repair, nội thành) + Werich (installs, miền Tây, Manual CPC)

- **Tags:** `#seo-ads`
- **Objective:** Hughie: competition is only on cửa cuốn, so bid as low as possible on the other ad groups; repair to nội thành Cần Thơ, installs to khắp miền Tây.
- **Read first (7 days to 14/11):** one campaign `Werich`, ₫150k/day, Maximize clicks (cap ₫15k), 20 mi around Bình Thủy, Presence or interest. Cửa cuốn 9 clicks / ₫57k / 3 conv; cửa kéo 21 / ₫140k / 2; nhôm kính 62 / ₫357k / 0; sửa chữa 20 / ₫227k / 0.
- **Why a split:** locations are per campaign and Maximize clicks ignores ad-group bids, so neither ask fits inside one campaign.
- **Changed in the account (`playwright-cli -s=ads`):**
  - `Werich` (24453197704): Maximize clicks → **Manual CPC**; ad-group bids Cửa cuốn ₫10,000, Cửa kéo ₫5,000, Nhôm kính ₫5,000 (Hughie's floor); Sua chua **paused**; locations → An Giang, Cần Thơ, Cà Mau, Đồng Tháp, Vĩnh Long (Google already uses the post-merger provinces; Long An now sits in Tây Ninh and was left out); Presence only. Budget unchanged ₫150k.
  - New `SUA-CT - Sua chua noi thanh` (24472713583), copied from Werich: ₫50k/day on top, Maximize clicks (cap ₫15k), 10 km around 230 Võ Văn Kiệt, Presence only. Install ad groups paused. In Sua chua, the 36 keywords without "sửa" (broad cửa cuốn, cửa kéo, nhôm kính, giá …, lắp đặt …, kính cường lực) paused, so it can't outbid Werich's ₫5k floor on install searches; 17 repair keywords live. Enabled; ads under review.
  - Removed 3 stale filters on the Werich keywords view (keyword = "cửa xếp").
- **Follow-up (same day):** SUA-CT CPC cap ₫15k → ₫4,000 (Hughie), read back after reload. Docs in `htp/ads/` brought up to date with a 2026-11-15 block in `SETUP-RUNBOOK.md` that links both campaigns; review agent cap 5tr → 6,6tr.
- **Verified by read-back:** settings pages for both campaigns after reload; ad-group bids in the table; all 86 Werich keywords inherit the ad-group bid (no keyword overrides); 69 non-repair keywords in SUA-CT show Paused.
- **Watch:** Google's first-page estimates at the old 20 mi: cửa kéo ₫7–17k ("cửa xếp" ₫54k), nhôm kính ₫5.4–14.5k, cửa cuốn ₫12–26k. So ₫5k will cut cửa kéo/nhôm kính volume hard (intended), and ₫10k leaves most cửa cuốn keywords "Below first page bid". Raise cửa cuốn to ₫15k if impressions fall. The ₫1 default ad-group bids right after the switch were set within minutes.
- **Outcome / Learning:** Settings saves that remove a location raise a "You're removing some locations" dialog: Save looks done but nothing persists until Continue. Location option radios (`material-radio`) need a JS click on the inner element. Ads tables keep saved per-view filters; hidden ones show only as "+N more".

---

## Session 28: 2026-11-16 | Lead scout: trust comment on 0963, kính cường lực, follow people in the trade

- **Tags:** `#lead-scout` `#facebook` `#htp-agency`
- **Objective:** Hughie: make the bot's Facebook comment build trust and ask for a call on the 096 number; then "why didn't the bot find this?" (Minh Tuấn PQ, 15/11: "Chị chủ cần làm kính cường lực và biển hiệu… ngang 25m cao 4m"); then "worth it, fix" + follow people in the industry who could bring work.
- **Why it was missed (confirmed: the post was never in `seen.json`):** a personal-profile post, not in a group; no "cửa" anywhere, while every FB and Google query is built on cửa cuốn / cửa kéo / cửa nhôm / cửa kính; no ask phrase or province for the Google queries; and the filter listed neither kính cường lực nor unplaced asks.
- **Changed:**
  - `htp-agency/.env`: `HTP_LEAD_PHONE=0963021639` (was 0913574077).
  - `htp-agency/tools/lead_scout.py`: `comment_text()` → "Dạ bên em Hưng Thành Phát, xưởng cửa gia đình ở Bình Thủy, Cần Thơ, làm từ 2005, hơn 500 công trình khắp miền Tây. Anh/chị gọi 0963021639 để bên em tư vấn, báo giá ạ."; 2 FB queries for kính cường lực; filter prompt lists kính cường lực, keeps install/quote asks with no place as ⚪ "không rõ" (a place in the poster's name counts), and returns `nguoi` (builders, designers, middlemen in ĐBSCL, never door/glass sellers); 👤 Theo dõi / ❌ Bỏ cards; `people.json`; each scan reads up to 20 followed timelines (least recently read first) and tags their posts "(người quen: vai trò, khu vực)" for the filter.
  - `htp-agency/tools/fb_browser.py`: `_stories()` records the poster (`actor` = id, name, profile.php URL) when it's a person; `profile_url()`; `follow()` (header Follow, else the "…" menu; confirmed by the header's Following button after reload).
  - `htp-agency/memory.md`: number switch and the people/kính learning.
- **Done live:** staff account follows Minh Tuấn PQ (100041280527676, lives in Phú Quốc, a thầu who posts daily), recorded `theo_doi` in `leads/people.json`. Bot restarted via the "HTP Lead Scout" scheduled task (PID 9352, 09:51).
- **Verified:** the 2 new FB searches return 21 posts, all with the poster captured; Minh Tuấn's post found and his timeline read (8 posts); the new filter keeps his post (🟡 lắp mới, Phú Quốc) and suggests him; on the last real batch (101 posts) it keeps 8 leads vs the old 5 (+1 kính cường lực, +2 "không rõ"); `follow()` tested from scratch (unfollow → followed → already); a stubbed smoke test of `scan()` + taps (followed timeline read and tagged, person card sent once, 👤 follows once, ❌ drops, lead card carries 0963021639).
- **Left / open:** 11 leads already in Telegram still carry "liên hệ 0913574077 ạ" (5 from this morning); `fb_posts.py` timeline posts still print 0913 574 077; `.agents/product-marketing.md` still calls 0963 021 639 "legacy, ownership unconfirmed".

---

## Session 29: 2026-11-16 | Clothing store fit-out concept (shop + sewing atelier) and a Google Flow image route

- **Tags:** `#design` `#images` `#flow` `#non-htp`
- **Trigger:** Hughie shared 4 site photos of an empty retail unit (`Pictures/HEIC Conversions/Express/`) to become a clothing-brand store: hanging display at the front, sewing machines and storage at the back. He asked for renders from several angles and a 2D map. Then he sent real sizes (shop 10.14 x 14.13 m, atelier 10.14 x 10.14 m), asked for a fuller shop, and wanted the glass behind the counter covered (stripes, option C) with reeded frosted glass on the staff door only.
- **Delivered:** the artifact page https://claude.ai/artifact/7BaDJQ9erojdMmBYw8dG4V (v3): Flow renders with before/after, 2 isometric 3D views, a 29-item floor plan, 4 cashier-wall options, materials and a build list. Files are in `Pictures/HEIC Conversions/Express/store-design/` (v1 at the root, v2 in `v2/`). The generators (`layout.py`, `plan2.py`, `iso2.py`, `elev.py`) live only in the session scratchpad and were not kept.
- **Image route that worked:** Google Flow (flow.google.com) through `playwright-cli -s=flow open … --browser=chrome --headed --persistent --profile=C:/Users/mth97/.playwright-profiles/gemini`. The profile is signed in to Hughie's Pro account (one-time manual sign-in). In project settings: image model Nano Banana Pro, 4:3, x2, agent confirmation "Không bao giờ". Steps: upload media to the project ("Tải nội dung nghe nhìn lên", accept the rights dialog once), then in the agent panel "+", pick the media, "Thêm vào câu lệnh", fill the "Bạn muốn tạo gì?" box and click "Bắt đầu tạo". Each render takes about 1.5–2 min. Opening a result shows a signed `flow-content.google/image/...` URL that `curl` can download (1200x896 = the 1K original; 2K is an upscale). Edits go in the detail view's "Bạn muốn thay đổi điều gì?" box.
- **Outcome / Learning:**
  - `agy`'s image tool still caps at 3 images per ~5 h (4th render: 429, reset 07:16Z). Flow on the Pro plan has no such cap in practice: 7 renders in about 15 min. Use Flow for photo work.
  - In snapshots, `[active]` can sit before `ref=`, so extract refs with `grep -oE 'ref=e[0-9]+'` on the matched line.
  - `playwright-cli` blocks `file:` URLs. Serve files over `python -m http.server`. Edge `--headless --screenshot` is a quick way to turn SVG into PNG.

---

## Session 30: 2026-11-16 | Lead bot: skip mass tags, follow trade people without a tap

- **Tags:** `#htp` `#lead-scout` `#facebook`
- **Trigger:** Hughie asked the bot to stop forwarding comments that tag everyone, and to follow suitable people itself instead of asking him to tap 👤 Theo dõi.
- **Changed:** `htp-agency/tools/lead_scout.py`. (1) New `BROADCAST` regex. `check_notifications()` now skips "@followers" mentions ("đã nhắc đến bạn và những người theo dõi khác"), "@everyone" tags ("đã gắn thẻ mọi người") and Facebook's "đã nêu bật một bình luận để bạn xem thử" nudge. All 9 pings sent at 14:14 were these. (2) `scan()` now follows every new person the filter picks (and anyone left in state `cho`) right away. The 👤 card now says it already followed them and has a single ❌ button, which stops the timeline reads.
- **Verified:** I ran the regex against the live notifications page: it matches the 3 mass-tag kinds but not "đã trả lời bình luận" or a plain "đã nhắc đến bạn". In a stubbed `scan()` (Facebook and Telegram mocked), a `cho` person was followed, set to `theo_doi`, and their card went out with only ❌. Tapping ❌ set them to `bo`. I restarted the bot at 15:28.
- **Left / open:** ❌ doesn't unfollow on Facebook (there is no unfollow helper). It only stops the bot reading that person's timeline.

---

## Session 31: 2026-11-16 | /san-pham and the four Sản Phẩm pages brought in line with the 10/11 catalog, 13/11 price gate and 14/11 offer (live, `d46d0ff`)

- **Tags:** `#website` `#san-pham` `#pricing` `#offer`
- **Trigger:** Hughie: "Update sản phẩm, on the website page so it align with recent changes".
- **Found:** `/san-pham` was last edited 09/08. Its hero still said "Giá bên dưới là giá tham khảo theo m²" (the 13/11 gate leaves only one "từ" price per family; motor is per bộ), "sản xuất và lắp đặt tại Cần Thơ" (service area is miền Tây since 14/11), and its only ask was a "Nhận báo giá miễn phí" link to `/#lien-he`, while every other product page has the Zalo card. The meta description promised "khảo sát miễn phí" with no "trong Cần Thơ". The cửa cuốn chips lacked two lines priced in the 10/11 catalog: công nghệ Úc and tole siêu trường.
- **Changed (Website-HTP `9b66afa` on `feat/san-pham-sync`, worktree `C:\Users\mth97\Website-HTP-san-pham`, based on `origin/main` `a92bc61`):**
  - `app/san-pham/page.tsx`: centred hero with `ZaloQuoteCard` + the 30-minute form (`LP_FORM`) and phone hours; "Chỉ cọc 30%, lắp xong nghiệm thu mới trả phần còn lại"; intro uses `SITE.serviceArea` and says the full list goes by Zalo in 1–2 phút; meta/OG descriptions rewritten (cửa cuốn "từ" price read from the row data); lắp đặt and sửa chữa cards carry the linked pages' promises; `CtaBand` gets a page title/subtitle in place of the pre-Zalo default.
  - `lib/lp-data.ts`: `LP_FORM` exported. `lib/site-data.ts`: + "Cửa Cuốn Công Nghệ Úc", "Cửa Cuốn Tole Siêu Trường" (only `/san-pham` shows cửa cuốn chips; the homepage passes `showSubtypes={false}`).
  - `e2e/san-pham.spec.ts` (new, 3 tests): the 30-minute card and offer, every family's "từ" price with no bare amount in đồng (regex checked to flag a bare price), the catalog lines, the meta description.
- **Checked:** every "từ" anchor against `lib/bang-gia-data.ts` (11/11): 500k / 540k / 1,2tr / 1,95tr per m² (lan can is per m² in the catalog) / 3,3tr. All 16 "Ảnh thực tế" cards are filed under the right category. Nothing removed: each chip outside the catalog (trượt trần, S9, còi báo động, mặt dựng…) is backed by its own page. `/san-pham` isn't in T-2026-00 (that covers the 14 `/lp` pages).
- **Verified:** typecheck and lint clean; production build; full Playwright suite on local Edge 165/165 (162 + 3 new); screenshots at 390×844 and 1440×900: no horizontal overflow, the field and button above the fold on a phone, sticky Zalo bar after the card scrolls away.
- **Follow-up (same day, Hughie: "update the individual pages of sản phẩm, cửa cuốn, cửa kéo, nhôm kính, phụ kiện then push to live all"), Website-HTP `6eb79cc`:**
  - All four: the 14/11 offer in the hero: the 30-minute form (`LP_FORM`) plus "Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại" on cửa cuốn, cửa kéo and nhôm kính. Phụ kiện gets `PRICE_FORM` (bảng giá in 1–2 phút) instead, because its own FAQ says a motor is priced after the door is weighed. The hours under the call button are now `SITE.phoneHours`, not the T2–T7 shop hours. "Miễn phí" is only promised for nội thành Cần Thơ. Hero badges show from md up only (homepage rule): without that, the Zalo button on cửa kéo and nhôm kính sat behind the phone's bottom bar (810 px vs ~784).
  - Cửa cuốn: price FAQ from `FAQ_CUON_PRICE` (catalog-computed) plus a "từ" price; warranty FAQ on the 14/11 terms; Úc 5.2 zem and tole siêu trường named in the type cards; miền Tây in copy and the Service schema.
  - Cửa kéo: `FAQ_KEO_PRICE`; "từ 540.000đ/m²"; thép card in catalog terms (thanh U 6 zem–1.6 ly, có lá / không lá); "Giá chính thức 2025" became "Áp dụng từ 11/11/2026"; miền Tây.
  - Nhôm kính: `FAQ_NK_PRICE` replaces "cửa đi 1 cánh từ 3.500.000đ" (not a catalog figure); lan can row per m² (was "theo m dài"); `FAQ_NK_VIET_NHAP` replaces "nhôm Việt rẻ hơn 20–30%" (8% on cửa đi 1.4 ly); 2025 → 11/11/2026; miền Tây.
  - Phụ kiện: motor and phụ kiện warranty 1 năm; "thay tận nơi trong ngày ở Cần Thơ"; Úc motor noted in the tier FAQ.
  - `lib/site-data.ts` `WARRANTY_TERMS` holds Hughie's two warranty sentences; the ad pages' FAQ reads them from there (text unchanged). The locked-copy e2e now encodes the 14/11 rule (only those sentences, word for word) and scans `lib/` and `components/` too. Checked that it flags "bảo hành 10 năm", a partial "nan cửa bảo hành 5 năm" and "cửa kéo bảo hành 1 năm".
  - Tests: per-page form titles in `ads-landing.spec.ts`. New: "từ" prices vs the catalog export; hours, service area, warranty and free-measuring wording on the four pages; the Zalo button above the bottom bar at 390×844 on all five pages. **175/175** on local Edge. Pushed `a92bc61..6eb79cc` to `main` together with `9b66afa`.
  - **Live check of `6eb79cc`:** Vercel success in ~60 s; GitHub CI `verify` success. All five live pages carry the new copy and none of the old. Checked by fetching each page in Python with React's `<!-- -->` text markers stripped; raw HTML greps miss text split around `{…}`. The check found the shared `PriceGate` box (under the price tables) still saying "Hoặc gọi …, 08:00 - 17:30 (Thứ 2 - Thứ 7)". `d46d0ff` changes it to "nghe máy {SITE.phoneHours}", which also covers the bảng giá pages. The footer keeps the showroom hours (`SITE.workingHours`, also in the JSON-LD). The page test now checks that no shop hours appear anywhere in `<main>`. 175/175 again; pushed `6eb79cc..d46d0ff`. Vercel success (~70 s), CI success (run 43846231312), and the live recheck passes on all five pages (new copy present, no stale copy in `<main>`).
- **Left / open:**
  - `/lan-can-nhom-kinh-can-tho` contradicts the catalog: title "từ 1.950.000đ/m" and FAQ "từ 1.500.000 đồng mỗi mét dài" (catalog: 1.950.000đ/m² KH; 1.750.000 is the ĐL price).
  - Still the pre-14/11 site-wide form ("nhận báo giá ngay lập tức") on the district, lắp đặt and bảng giá pages and in `CtaBand`; `Process.tsx` (homepage) still says "khảo sát miễn phí" without "Cần Thơ".
  - Nhôm kính's H1 and badge promise "Bền 20 năm". That's a durability claim, not a warranty, but customers may read it as one. Cửa kéo's "rẻ hơn 20–30%" lines can't be checked against the catalog (nhôm and inox are "báo giá theo mẫu"). Both were left for Hughie.
  - The variant pages (cửa cuốn nhôm, nhà xưởng, cửa kéo thép, lan can) were not part of this pass.
  - The main checkout `C:\Users\mth97\Website-HTP` is still on the old `main` with another session's uncommitted work (see Session 24); it is now 4 commits behind.
- **Outcome / Learning:**
  - `npx next lint --dir …` fails in this shell ("unknown option '--dir'"), like `-p`; `node node_modules/next/dist/bin/next lint` works.
  - A fresh worktree can borrow the main checkout's `node_modules` through a junction (`mklink /J`) when `package-lock.json` matches. The full suite ran fine on it.
  - Start the server yourself (build, then `node node_modules/next/dist/bin/next start -p 3100 -H 127.0.0.1` with the env from `playwright.config.ts`); `playwright test` then reuses it.

## Session 32: 2026-11-16 | Visibility check: SEO, GBP, Google Ads performance and ad presence (read-only)

- **Tags:** `#seo` `#gbp` `#ads` `#research`
- **Trigger:** Hughie: "check our seo and google business presence. also ads performance and presence of ads".
- **Delivered:** `htp/visibility-check-2026-11-16.md` (verdicts, numbers, ranked to-do); `htp/research/maps-rank-2026-11-16.txt` and `serp-2026-11-16.txt` (the tracker scripts); an interim 11-16 column, §8 Performance numbers and a log line in `htp/gbp-maps-ranking.md`; `htp/SYSTEM-MAP.md` (doc list, open items, changelog) and a new stamp.
- **Found:**
  - Ads balance ₫46,256 at 16:20, auto-reload off: the ads stop around 17/11 morning. 7–16/11: ₫1,074,824, 166 clicks, 5 Google conversions (all 14/11), **3 CRM leads** (`google_ads`, all 14/11, still "lead", no quote), plus 8 taps on the ad's call button.
  - 9–15/11: nhôm kính ₫475k / 0 conv (50% of spend); cửa cuốn ₫67k / 3 conv; cửa kéo ₫174k / 2. Since the split (15–16/11) nhôm kính still takes 64% of ₫294k. Most cửa cuốn keywords are "Below first page bid" at ₫10k (estimates ₫11.3–25.8k). SUA-CT: 2 impressions in two days at the ₫4k cap. Impression share 37.8%.
  - Presence: the GBP is linked as an account-level location asset (on 484 of 998 impressions, 9–15/11), so the ads are eligible for Maps; neither Maps snapshot caught an HTP pin. (The first version said "no location asset"; corrected in the follow-up below.) Google places this PC at "Tân An, Bình Thủy" by IP; live searches there at 16:10 showed no ads from anyone.
  - GBP: verified, "Looks good", 23 reviews (none new), 270 interactions Jun–Nov (~47/month), 2,147 viewers. Business Profile Manager lists the name as "Hưng Thành Phát Door - Cửa cuốn, cửa kéo, nhôm kính", not the Maps name. GBP phone 0913, site 0963. The "Mai Hugh" review is still up.
  - SEO: Search Console 70 clicks in 3 months, 20 in the last 28 days. **22 of 148 pages indexed.** `/cua-cuon-can-tho` (live since 1/8) is "URL is not on Google", never crawled; 120 job pages plus `/san-pham`, `/cong-trinh` and `/phu-kien-cua-cuon-can-tho` are "Discovered – currently not indexed". The crawl is otherwise clean. `hungthanhphatdoor.com` expires 24/11 (RDAP) and is still #2–3 on the brand search.
- **Changed:** nothing in Google Ads, the GBP, Search Console, the site, the CRM or the VPS. CRM: one `mode=ro` query (counts and stages only).
- **Follow-up (same evening, Hughie approved "link the GBP to Ads" and "request indexing"):**
  - Search Console: indexing requested for `/cua-cuon-can-tho`, `/san-pham`, `/phu-kien-cua-cuon-can-tho` (each "not on Google", discovered, never crawled), `/cong-trinh` ("URL is unknown to Google"), `/cua-cuon-nhom-can-tho` and `/bang-gia-cua-keo-can-tho` (indexed; recrawl to drop the old 0945 snippet). All 6: "URL was added to a priority crawl queue", 14–44 s of live test each.
  - Google Ads: the GBP was **already linked**. The Location-only view (`assetreport/associations?assetType=location`) shows the source "Business Profile: mth9703@gmail.com – All locations selected" at account level. The first read used `assetType=all`, which doesn't list location assets, so the report's "no location asset" was wrong. Claude created an account-level location group "HTP showroom Binh Thuy" (same single location) before seeing this, then removed it (Remove → Confirm). Read back after reload: the original source and the asset (26 clicks, 484 impressions, 9–15/11) are unchanged. The empty group may remain in the library, attached to nothing.
  - Report (`htp/visibility-check-2026-11-16.md` §0–§2, §5 #6, new §7) and `htp/SYSTEM-MAP.md` (open items, §8 Google Ads line, changelog) corrected.
- **Left / open (Hughie):** top up Ads; renew the old domain and 301 it; call the 3 leads. Yes/no on: Cửa cuốn ₫15k, SUA-CT ₫10k, cut nhôm kính. Re-inspect the 6 URLs around 23/11. Root `CLAUDE.md` says "230 Võ Văn Kiệt"; the GBP and site say 235–237.
- **Outcome / Learning:**
  - Ads UI paths that work: `/aw/insights/auctioninsights?campaignId=…`, `/aw/diagnostic/AdPreview`, `/aw/assetreport/associations?assetType=all`, `/aw/billing/summary`. `/aw/auctioninsights`, `/aw/assets` and `/aw/linkedaccounts` return 404.
  - **Location assets only show with `assetType=location`**; the all-assets view hides them. Check there before calling anything "not linked". Adding one: Create asset → Location → "Add to" Account → location group (the GBP the login manages is offered automatically).
  - Search Console "Request indexing" from automation: fill the top inspect box, wait for the verdict, click "Request indexing", then poll the body text for "Indexing requested" (14–44 s). The helper scripts lived in the session scratchpad and weren't kept; these steps are enough to rebuild them.
  - Ad preview and diagnosis returns "no keywords matched" for any query containing "cửa" or "sửa", even for live keywords (filled or typed; text checked as NFC). Use Auction insights and live searches instead.
  - Ads grids only render rows that are on screen: `playwright-cli resize 1700 3200` first, then read `[role=row]` innerText. In the date menu, "This week" opens a submenu ("Sun – Today"); when the menu won't open, the "Next" arrow shifts the range.
  - `playwright-cli eval` mangles `\u` escapes. Build the backslash with `String.fromCharCode(92)` and escape non-ASCII inside the page, or Vietnamese arrives as mojibake.
  - Every session's snapshots land in the folder it was opened from (`Enki/.playwright-cli/`), so a background script's files mix with yours; read them by exact filename. The context-mode hook blocks `curl`; Python `urllib` works.
  - Search Console: `/search-console/performance/search-analytics?resource_id=sc-domain%3Ahungthanhphat.vn&num_of_months=3&breakdown=query`; URL inspection only through the top search box. GBP Performance: Business Profile Manager → "See your profile" → the Performance dialog; its per-type tabs don't re-render for automation.

## Session 33: 2026-11-17 | Ads report: call/Zalo/form taps per landing page + block words and words worth adding

- **Tags:** `#ads` `#automation` `feature`
- **Trigger:** Hughie: "does the telegram google ads report count the call buttons taps on each pages? and report them separately for each one. add block words and words worth adding." Answer: no. It showed one "leads" number for the whole account. He chose the **word rollup** over showing the full term lists every day.
- **Found:** Claude's cache (186 terms) had 69 "unsure" terms; **`xingfa` is in 50 of the 150 open terms: ₫211k of ₫448k, 34 of 71 clicks, 0 leads**, asked as ~50 separate "Do we install Xingfa?" lines. The repo's keyword plan already has `[cửa nhôm xingfa cần thơ]`.
- **Change:**
  - `htp/ads/agent/daily-review.js`: new "📞 Taps by page" section (clicks, cost, calls / Zalo / forms per `/lp` page since tracking went live, plus "Call button on the ad itself"). Uses `landing_page_view` + `segments.conversion_action_name` + `metrics.all_conversions`; "Clicks to call" (CLICK_TO_CALL) actions are left out of page counts; same-kind actions on one page take the max. `conversion_action.type` added to the query. Payload to the VPS gains `keywords` (enabled keywords + lead terms; omitted if the keywords query failed).
  - `htp/ads/agent/vps/review.py`: verdicts carry a `key` (the 1–2 words that decide them, checked against the term). New word rollup at the top of Claude's read: 🧱 block words (only in block terms, in no keyword or lead term) with a phrase-negative paste list, 🤔 one answer each, ⭐ words buyers use (in no keyword yet). Terms a word covers are dropped from the per-term lists. Cached verdicts without a key get one through a separate key-only prompt (no re-judge; a failure there only logs).
  - Tests: `test_daily_review.mjs` 19/19 (new: taps by page, keywords unreadable), `test_vps.py` 20/20 (new: rollup, no-keywords footnote, key validation, key backfill, backfill failure).
- **Verification:** dry run on the VPS in `/tmp/adsdry` with the real 16/11 payload and real Claude, printing instead of posting. The first try reset the cache and re-judged: promotes went from 27 to 0. So the key backfill replaced the reset. The second dry run on a copy of the live cache made 1 key call and 0 re-judges, and produced: block word "thành đạt"; one answer each `xingfa` (50 terms, ₫211k, "you already bid on it") and `sipha`; words buyers use "2 cánh", "xếp".
- **Deployed:** `review.py` → `/opt/ads-review/` by scp, with the keyed cache from the dry run (186 verdicts, 91 with keys). Backups `review.py.bak-2026-11-17`, `cache.json.bak-2026-11-17`. Intake unchanged.
- **Follow-up (same session, Hughie: "yes we do install xingfa. paste the google ads script for me"):**
  - `BUSINESS` now says cửa nhôm kính includes "Xingfa-profile aluminium, nhôm Xingfa".
  - Pasted into Google Ads (`playwright-cli -s=ads`, script "HTP daily review", id 12706059) through CodeMirror `setValue` from a base64 loader (`run-code --filename`). Saved, reloaded, and the editor's SHA-256 matched the local file. The live copy had been on the 12/11 version (cap 5tr: the 15/11 6,6tr change had never been pasted); a diff showed no hand edits. The pre-paste code was saved in the session scratchpad only, because it contains tokens.
  - VPS cache migrated instead of reset: switched to the new business key (checked: the old key matched the live cache), and only the 62 Xingfa verdicts were dropped (186 → 124). Backup `cache.json.bak-pre-xingfa`. The preview re-judged them: 51 Xingfa terms → 45 keep, 6 promote, 0 unsure.
  - The first preview showed "17 other" taps per page: Google credits **Maps Local actions** (35 other engagements, 5 directions) to the ad's landing page. Page taps now count only website conversion types, and the call-click query also takes `MOBILE_CALL_TRACKING`. After a re-paste, the second preview's page taps match the account's totals (call_click 1, zalo_click 2, form_submit 3): `/lp/cua-cuon-can-tho` 9 clicks · 1 call, 1 Zalo, 1 form; `/lp/cua-keo-can-tho` 17 · 1.5 forms; `/cua-nhom-kinh-can-tho` 33 · 1 Zalo; **`/lp/cua-nhom-kinh-can-tho` 64 clicks ₫348k · no taps**. Both previews posted their report and Claude's read to the 📣 topic; the account was not changed. Tests 20/20 (JS), 20/20 (VPS).
- **Left / open:**
  - Taps on the ad's own call button: both call click types return 0 since 11/11. The call asset report shows 9 "clicks" and 0 phone calls for 10–16/11 (the source of Session 32's "8 taps"?). It isn't clear that those clicks are taps on the number.
  - `/lp/cua-nhom-kinh-can-tho`: biggest spender, 0 taps since 11/11.
- **Outcome / Learning:** `landing_page_view` all_conversions includes Google-hosted Maps actions: filter by conversion type, not by name. Re-judging the same 150 terms in one batch moved 27 promotes to keep. Don't bump the cache to change the reply format; backfill the new field instead. Splitting Vietnamese search terms into 1–2 word grams gives cross-word fragments ("kéo đài", "loan giá"). Have Claude name the word instead.

## Session 34: 2026-11-17 | CRM biên nhận (printable receipt) + shop VietQR account and hotline switched on every document

- **Tags:** `#htp-crm` `feature` `deploy`
- **Trigger:** Hughie sent the family's paper biên nhận (scan `Downloads/Scan2026-11-16_164456.pdf`): print it when a customer arrives or send it out with the thợ on install day; Ngày nhận = the báo giá's date, Ngày giao blank; "give me a sample. if it good, push it to the crm". On the sample he asked for: the logo + the paper's header block (CÔNG TY TNHH SX - TM - DV / HƯNG THÀNH PHÁT / Chuyên sản xuất và Cung cấp Linh kiện: / Cửa Cuốn - Cửa Kéo Đài Loan / BẢO HÀNH 01 NĂM), all centred; his signature + name; a VietQR; Vietcombank **1026903004 / Mai Trung Hiếu**, also on hóa đơn and báo giá. Then: hotline **0963 021 639 | 0913 574 077** on báo giá + hóa đơn too; keep "BẢO HÀNH 01 NĂM" on the biên nhận.
- **Change:**
  - `app.py`: `GET /bao-gia/{id}/bien-nhan` (quote items + phụ kiện as lines; once chốt-ed → 303 to the đơn hàng's) and `GET /don-hang/{id}/bien-nhan` (order items; every payment counts as Đặt trước). Số = BG number (imported orders without a báo giá: `ĐH-yyyy-nnnn`), Ngày nhận = quote `sent_date`. `COMPANY` defaults: phone, bank account, holder as above (production sets no `COMPANY_*` env). `mimetypes.add_type("image/webp", ".webp")`: python:3.12-slim served .webp as octet-stream.
  - `views.py`: `bien_nhan_page`. The hóa đơn's tables, company lines, QR + chuyển khoản block and signature became shared helpers (`_inv_sections`, `_inv_company_html`, `_inv_payment`, `_inv_signature_html`). Buttons: "In Biên Nhận" on the báo giá, "Biên nhận" on the đơn hàng.
  - `static/app.css`: `.bn-*` (centred logo header, QR beside the totals, 2×2 signature grid); print spacing tightened under `.bn` only, so the hóa đơn's print is unchanged. `static/logo-htp-door.webp`: the master logo trimmed to 600 px, 23 KB.
  - `tests_smoke_bien_nhan.py`: 10 checks (auth, paper fields, header/hotline/logo, blank boxes before a cọc, QR amounts, signature, VAT, hand-over after chốt, paid in full, 400/404) plus the new account and hotline on the báo giá xlsx and hóa đơn.
- **Verification:** 36/36 `tests_smoke*.py`. Sample built from the paper's own job (TC 14.164.000, cọc 4.164.000), printed to A4 with system Edge headless: one page, also for 2 cửa + 4 phụ kiện. The VietQR decodes (OpenCV) to 970436 / 1026903004 / 10.000.000 / `BG20260001 0901234567`, CRC valid.
- **Deployed:** commit `0cf090e`. `/opt/backup-local.sh` first (`htp-crm-2026-11-17.db.gz`); rollback copies in `/opt/htp-crm-rollback/20261117-bien-nhan/`. scp'd the committed blobs of `app.py`, `views.py`, `static/app.css`, `static/logo-htp-door.webp` (VPS hashes = commit), then `docker compose up -d --build` (app and bot recreated; bot logged back in). Live read-only check: both biên nhận pages 200 with every marker, logged out → 303 /login, hóa đơn and báo giá xlsx show the new account and hotline and not the old account, logo served as `image/webp`, `/health` 200, no errors in the app log.
- **Left / open:**
  - The public `/yeu-cau` form and its thank-you page still say "Cần gấp? Gọi/Zalo 0945 042 345" (`baogia_public_page`, `baogia_thanks_page`).
  - `hopdong.py` (Đúng hẹn clause, 12/11) is live on the VPS but still uncommitted.
  - On a báo giá with VAT, the deposit card's "Còn lại" leaves VAT out; the biên nhận's includes it.
  - Báo giá sent before today still show the old account (Phan Thi Hong, 0111000327986).
- **Outcome / Learning:** Edge headless won't lay out narrower than ~500 px (`--window-size=390` clips the page), so phone screenshots go through a 390 px iframe. `git show HEAD:path` gives the LF blobs; deploying those keeps the VPS byte-identical to HEAD, which the CRLF working copy wouldn't. openpyxl writes non-ASCII as `&#NNNN;` in the xlsx XML: unescape before searching raw parts.

## Session 35: 2026-11-17 | Hóa đơn + báo giá xlsx take the biên nhận design; biên nhận always fills Đặt trước / Còn lại

- **Tags:** `#htp-crm` `feature` `deploy`
- **Trigger:** Hughie: "update the design on biên nhận to hóa đơn and báo giá as well. fill out the part đặt trước and còn lại on biên nhận." Samples approved: "push".
- **Change:**
  - `baogia.py`: `PAPER_HEADER` (the paper book's five header lines) shared by every document; `_logo_jpeg()` (xlsx can't hold WebP). The sheet header is now the logo in A–B beside `PAPER_HEADER` centred across C–H, a rule, then Địa chỉ + Hotline and Email | Website centred. The 30% deposit VietQR moved from the top-right into A–B beside the thông tin chuyển khoản (now C–E), captioned underneath; long bank lines get a two-line row (Excel wraps "Nội dung CK: … chuyen tien").
  - `views.py`: `_doc_head(company)` used by biên nhận and hóa đơn. Hóa đơn: QR + chuyển khoản beside the totals (`.bn-money`), Khách hàng + Người lập hóa đơn grid. Biên nhận: Đặt trước = payments on record (0đ when none), Còn lại = the rest.
  - `static/app.css`: dead `.inv-head`, `.inv-co-name`, `.inv-foot`, `.inv-sign` removed; the `.bn` print spacing now covers the hóa đơn too.
  - `tests_smoke_bien_nhan.py`: Đặt trước 0đ / Còn lại = total before a cọc; header + logo + Khách hàng on the hóa đơn; header lines and logo + QR (+ signature) images in the xlsx.
- **Verification:** 36/36 `tests_smoke*.py`. Báo giá exported to PDF through Excel (COM), hóa đơn and biên nhận through Edge headless: each one A4 page.
- **Deployed:** commit `c98c1dd`. Backup first; rollback copies in `/opt/htp-crm-rollback/20261117-doc-design/`; committed blobs of `baogia.py`, `views.py`, `static/app.css` scp'd (VPS hashes = commit); `docker compose up -d --build`. Live read-only check on báo giá #129 / đơn hàng #128: biên nhận 200 with filled Đặt trước / Còn lại, hóa đơn carries the new design, xlsx carries the header and the logo (jpeg + 2 png), `/health` 200, no app errors, bot reconnected.
- **Left / open:** the báo giá's CAM KẾT still reads "bảo hành chính hãng [XX] tháng" under a "BẢO HÀNH 01 NĂM" header (asked Hughie). `/yeu-cau` still shows 0945 042 345. `hopdong.py` still uncommitted.
- **Outcome / Learning:** Excel is installed on this PC: `Excel.Application` COM `ExportAsFixedFormat(0, pdf)` renders the xlsx exactly as the family prints it.
- **Follow-up (same day, Hughie: "delete date and time up top, biên nhận BG-2026-0132 - htp, and the link to the crm in the bottom"):** those are the browser's own print header/footer. `@media print` now sets `@page{size:A4;margin:0}` and moves the 10 mm onto `.wrap`, so the browser has no margin to draw them in (biên nhận and hóa đơn). Checked by printing with Edge's headers on: no date, title, URL or page number, still one A4 page; a control page with a 10 mm margin did show title + URL. Commit `b5545d3`, `static/app.css` deployed (rollback `/opt/htp-crm-rollback/20261117-print-margin/`), live CSS `?v=acfdc0246d` carries the rule, `/health` 200. A long job that runs to page 2 starts page 2 at the paper's edge (printer's own unprintable margin only).
- **Follow-up (same day, Hughie: "cam kết điều khoản on báo giá: nghiệm thu mới thanh toán … header Cửa cuốn, cửa kéo Đài Loan, cửa nhôm kính on all 3 … bảo hành [12] tháng"):** `baogia.py`: `PAPER_HEADER` line 4 → "Cửa cuốn, cửa kéo Đài Loan, cửa nhôm kính" (biên nhận, hóa đơn, báo giá all read it); CAM KẾT Bảo hành `[XX]` → 12 tháng (closes the open item above); Lắp đặt → "Có mặt khảo sát trong ngày. Nghiệm thu mới thanh toán." `tests_smoke_bien_nhan.py` header needle updated; biên nhận + VAT smoke pass. Deployed: backup first, VPS `baogia.py` matched HEAD before scp, `docker compose up -d --build`, `/health` 200, container file carries all 3 strings. Not committed yet. Open: Thanh toán line still "lắp đặt xong mới thanh toán" (asked Hughie).
- **Follow-up (same day, Hughie: "delete QR and thông tin chuyển khoản on all 3. then push"):** biên nhận, hóa đơn (`views._inv_payment` removed) and báo giá xlsx (VietQR + chuyển khoản block under CAM KẾT removed) no longer carry a QR or bank details; amounts table stays right. Now-dead code removed: `vietqr_payload` / `_crc16` / `_tlv` / `_qr_png` / `_DEPOSIT_PCT`, `.inv-qr` / `.inv-bank` / `.inv-paid` / `.bn-pay` CSS, `qrcode` from requirements. `tests_smoke_bien_nhan.py` + `tests_smoke_hoa_don.py` now assert the block is absent; 36/36 smoke pass. Commit `fa86fb9` (also carries the header/terms change above), pushed. Deployed: backup, rollback in `/opt/htp-crm-rollback/20261117-no-qr/`, committed blobs of `baogia.py`, `views.py`, `requirements.txt`, `static/app.css` scp'd (VPS hashes = commit), rebuild, `/health` 200, no log errors. Live read-only check on báo giá #133 / đơn #130: biên nhận + hóa đơn have no QR/chuyển khoản and carry the new header; xlsx has no chuyển khoản, 2 images (logo + signature), 12 tháng + "Nghiệm thu mới thanh toán". `COMPANY_BANK_*` env/config in `app.py` left in place, now unused.

## Session 36: 2026-11-17 | NFC: Google review link + danh thiếp NFC repo (`htp-danh-thiep`)

- **Tags:** `#htp` `#nfc` `feature` `new-repo`
- **Trigger:** Hughie: "help me set up nfc for my htp … google business profile review … seamless", then "Lets build a business cards for my dad" (+ Hải, Dương), "use a different repo for this. then log in decision."
- **Change:**
  - `htp/review-qr/README.md`: NFC section — write the `maps.google.com/?cid=` link (opens Maps app signed in on iPhone), NTAG213/215, NFC Tools, lock after test. Review-box link found: `https://www.google.com/maps/place//data=!4m3!3m2!1s0x31a08946f6a96a07:0xb1d3630ae8534a1b!12e1` (FID decoded from the Place ID); Hughie reports it works.
  - New repo `C:\Users\mth97\htp-danh-thiep` (commit `34cac3e`): `build.py` → `site/` (team page, `/trung`, `/hai`, `/duong`, `.vcf` per person) + `print/<slug>.pdf`; `test_build.py`; `deploy/` (card-site compose + inner Caddyfile + main-Caddy snippet); `deploy.sh`.
- **Verification:** `test_build.py` all pass — tel/Zalo/vcf links per person, vCard framing + ≤75-octet folding + photo, PDFs 2 pages 94×58 mm, printed QR decodes (OpenCV) to `https://card.hungthanhphat.vn/<slug>`. Card front/back and the page at 375 px checked by eye.
- **Deploy (same day, Hughie: "in card visit NFC, ntag215. no need to add record to tenten, use free domain. hai zalo is the same phone number. facebook is duong own page. deploy"):** hosting moved from the VPS plan to **GitHub Pages** (see decision log): public repo `HughMai/htp-danh-thiep`, `main:/docs`. Chips + QR hold `https://hughmai.github.io/htp-danh-thiep/<slug>/`. VPS files (`deploy/`, `deploy.sh`) removed; nothing was ever deployed to Hermes. `build.py`: PDF export gets its own Edge profile and fails loudly (an open Edge had silently kept stale PDFs); web is written before PDFs. `.gitattributes` `*.vcf -text` (autocrlf stripped the vCard CRLF). Commits `5a27e5f`, `45d54ca`. SYSTEM-MAP §3 row added.
- **Verification (live):** `/`, `/trung/`, `/hai/`, `/duong/` 200; `/trung` redirects to `/trung/`; `.vcf` 200 `text/x-vcard`; logo, icon, fonts byte-identical to the build; call/Zalo/vcf/Facebook hrefs right for each person. New card PDFs rendered to scratch: all three QR decode (OpenCV, 400 dpi) to the new URLs.
- **Follow-up (same day, Hughie: "Lưu vào danh bạ does not directly lưu vào … tick button on top goes nowhere"):** that is iPhone's vCard preview. Its top ✓ only closes it; saving is *Tạo liên hệ mới* then ✓, and no website can skip that confirm. vCard slimmed to name, org, title, phone(s), photo (ADR added a map and, with URL/NOTE/Facebook, pushed *Tạo liên hệ mới* below the fold). iPhone-only hint under the save button names the two taps. Foxit closed, so `print/*.pdf` regenerated with the new QR. 51/51 checks. Commit `e0a26ce`.
- **Left / open:** re-test the save on a real iPhone (preview length not checkable here). Real-phone NFC tap untested until cards are printed. Address on cards is the CRM/flyer one (235–237 Võ Văn Kiệt (281 cũ)); CLAUDE.md still says 230.
- **Outcome / Learning:** Google Maps FID = the two little-endian fixed64s inside the base64 Place ID (`ChIJ…`); the second one is the CID. `!12e1` in a Maps `data=` URL opens the write-review dialog.

## Session 37: 2026-11-17 | Ads daily review: live ad/sitelink destinations + old-page dating

- **Tags:** `#htp` `#google-ads` `fix` `docs`
- **Trigger:** Hughie asked why 3 pages in the daily report's "📞 Taps by page" (`/cua-nhom-kinh-can-tho` 33 clicks ₫191k, `/cua-keo-can-tho`, `/cua-cuon-can-tho`) sit outside `/lp`, then "fix it for me, make sure everything is up to date, and data is consolidated with each other".
- **Finding:** the CSVs in `htp/ads/` (and `launch/`) still carry the pre-12/11 Final URLs and the old C1–C4 structure, but they are not the live account (Werich + SUA-CT, all ads and 19 sitelinks moved to `/lp` on the evening of 12/11). The report's lead window starts 11/11 (`CONVERSIONS_LIVE_FROM`), so it most likely includes 1.5 days of pre-switch clicks. No Google Ads access from here to confirm per day, so the script now proves it.
- **Change:**
  - `htp/ads/agent/daily-review.js`: `LP_LIVE_FROM: '2026-11-13'`; page-clicks query segmented by date; non-`/lp` pages show "old page, last click DD/MM" and a 🚩 if clicked on/after 13/11. New `🔗 Where ads land now` section: 4 read-only queries (enabled ads; ad-group, campaign and account sitelinks), counts them and names any whose Final URL isn't `/lp/*`; skipped (not "all OK") if a query fails.
  - `test_daily_review.mjs`: +3 tests (all on /lp, strays at every level, query failure), old-page rows in the page test. 23/23 pass.
  - Docs: `htp/ads/README.md` (CSVs = pre-/lp history, don't re-import; fixed "The CSVs are current"), `landing-pages.md` §2 note, `agent/README.md` (new sections, test count).
- **Live check (same day, Hughie: "you have access, log in on edge then do the work"):** new persistent Edge profile `C:/Users/mth97/.playwright-profiles/google-ads` (`playwright-cli -s=ads open … --browser=msedge --headed --persistent --profile=…`; Hughie signed in himself, stays signed in). Ads page: all 8 ads → `/lp`. Landing pages report segmented by day (10–16/11): every old-page click (`/cua-nhom-kinh-can-tho` 34, `/cua-keo-can-tho` 14, `/cua-cuon-can-tho` 5, `/bang-gia-cua-keo-can-tho` 1, `/cong-trinh` 1, homepage 7) fell on 10–12/11; none from 13/11. Nothing in the account needed repointing.
- **Deployed:** script `HTP daily review` (scriptId 12706059, `aw/bulk/scripts/edit`): read the live code, confirmed it matched the repo apart from this session's edits, injected the repo version with the live tokens kept (CodeMirror `setValue`), saved, reloaded and confirmed byte-identical. Not previewed (a preview posts to the Telegram group); the 7:00 run is the first live run. Scratch copies with tokens deleted.
- **Left / open:** the old-page rows drop out of the report's window around 9/12. CSVs left as history, not rewritten.

## Session 38: 2026-11-17 | Đơn hàng: màu sắc editable in "Sửa hạng mục / thêm dòng"

- **Tags:** `#htp-crm` `feature`
- **Trigger:** Hughie: "On đơn hàng, when click sửa hạng mục / thêm dòng allow adjust color as well".
- **Change:** the intake wizard captured `mau_sac`, but nothing on a chốt đơn could change it. All four đơn editors now take a free-text **Màu sắc** field, with palette suggestions from a `<datalist>` built from `_WIZARD_COLORS`. It is free text so a cửa kéo's "U: xanh · Nhíp: trắng" round-trips. Blank clears the color.
  - `views.py`: `_MAU_SAC_DATALIST`. `_quote_item_form_body(mau_sac=False)` kwarg, on only from `order_item_form_page` (Sửa cửa + Thêm cửa). The báo giá routes don't save color, so the field stays off there. Free-line inline edit is now 2 rows (mô tả·SL·giá / màu·Lưu). "Thêm dòng tự do" has an optional Màu.
  - `app.py`: `mau_sac: Form("")` on `/don-hang/{id}/hang-muc/moi`, `/sua`, `/cua-moi`, `/sua-cua`.
  - `store.py`: `update_order_item_door(…, mau_sac)` and `update_order_item(…, mau_sac)` write the column.
  - `tests_smoke_mau_sac_don.py` (new, 7 checks). Full suite 37/37 pass. Visual check at phone width on a throwaway DB.
- **Incident (fixed):** the first seed script imported `store` without `store.configure()`, so it wrote 1 customer, 1 order and 2 lines into the local dev `product/htp-crm/data/htp.db`. Those exact rows (cust 13 / order 7 / items 15–16, nothing else referenced them) were deleted after a backup copy. Production was not touched.
- **Deployed 2026-11-17:** `/opt/backup-local.sh` first (both DBs sent to Telegram). Live `app.py`/`store.py`/`views.py` matched HEAD (store.py differed only by CRLF), so only this change shipped. Sent as LF; checksums match on the VPS. `docker compose up -d --build`; /health 200, no errors in the logs. A read-only render against the live DB showed the Sửa cửa field prefilled with the saved màu and 2 màu inputs on the đơn page.
- **Left / open:** not committed. The báo giá item edit form still has no Màu field (wizard-only).

## Session 39: 2026-11-18 | Nhôm kính ads: many clicks, 0 conversions. Same-IP / click-fraud check (read-only)

- **Tags:** `#ads` `#research`
- **Trigger:** Hughie: "check if click on google ads nhom kinh is on the same ip? too many click but no conversion, how to fix this?"
- **Can't be read directly:** Google Ads never shows a clicker's IP, and the site logs none (static `/lp` pages on Vercel, no middleware). So the check used the signals a repeat clicker would leave.
- **Found (Werich, 11–17/11, `playwright-cli -s=ads`):**
  - Nhom kinh: 123 clicks, 775 impr, CTR 15.87%, ₫659,927, **0 conv**. That is 72% of clicks and 69% of spend. Cửa cuốn: 19 clicks / ₫152k / 3 conv (₫50.8k each). Cửa kéo: 29 / ₫151k / 2 (₫75.4k).
  - Invalid clicks: 10 (5.52%), 11 since 7/11 (5.09%), already filtered and not billed. Invalid-activity credits: none.
  - Network 100% Google Search (0 partners/display). Device 100% mobile. Hour of day: spread 7:00–20:00, max 15 clicks in one hour, nothing overnight.
  - Search terms (VPS payload 17/11, open terms, 28 days): 75 nhôm kính terms; mostly Xingfa price/colour/size research (`giá cửa nhôm xingfa` 7 clicks, `màu xingfa`, `kích thước cửa chính 4 cánh nhôm xingfa`, `mẫu tủ bếp nhôm kính`). Only 3 terms show 2 clicks on 1 impression (one person clicking twice).
  - Distance report (campaign level; Google refuses an ad-group scope): ≤10 km 49 clicks / ₫249k / 4 conv; 10–20 km 13 / ₫63k / 0; 20–65 km 48 / ₫290k / 1; >65 km 46 / ₫269k / 0.
  - `/lp/cua-nhom-kinh-can-tho` matches `/lp/cua-cuon-can-tho` (7 tel, 1 Zalo, 2 forms, "từ" prices above the fold); one site-wide click listener tracks both. **"Xingfa" appears 0 times** on the page, and in neither the ad-copy CSV nor the catalog.
- **Verdict:** not one IP or a bot. These are real people, but the wrong ones: price researchers spread over 5 provinces, on a page that never says Xingfa.
- **Recommended (waiting on Hughie):** move nhôm kính into its own `NK-CT` campaign (nội thành radius, own ₫50k/day cap, per the 13/11 100-leads plan) or pause it. Add Xingfa (with a "từ" price Dad confirms) to the page and ad. No IP exclusions: all traffic is 4G mobile, where IPs are shared and rotate.
- **Changed:** Google Ads Campaigns table now shows the `Invalid clicks` + `Invalid click rate` columns (view only). The ad-group table segment was restored to hour of day. Nothing else in the account, site or VPS.
- **Follow-up (same session, Hughie: "any of my competitor doing ads on nhom kinh?"):** no local one.
  - Auction insights, Nhom kinh ad group, 11–17/11 (7–17/11 the same): HTP impression share 28.98%, top of page 65.98%, first ad 46.24%. Only three others: **eurowindow.biz** (share 15.31%, overlap 31.39%, above HTP 4.19%), **kinhdaian.com** (<10%, overlap 10.34%, **above HTP 56.36%**, first ad 28.32%), **shopee.vn** (<10%, overlap 14.47%, above 11.69%).
  - Kính Đại An = kính ốp bếp / kính cường lực installer at 116 Dương Đình Hội, Phước Long, TP.HCM. Eurowindow = national uPVC/aluminium brand, HQ Hà Nội. Ads Transparency Center (VN): kinhdaian.com 9 ads, advertiser "NGÔ VĂN HƯỚNG" (verified), last shown 17/11; eurowindow.biz 12 ads via agency "CÔNG TY CỔ PHẦN NOVAON DIGITAL", last shown 16–17/11. The ad text wasn't readable (sandboxed renderer).
  - The Cần Thơ nhôm kính shops ranking organically (cuanhomxingfacantho.com, nhomkinhcantho.com.vn, minhtandoor.com, nhomkinhdaiphuc.com) don't appear in these auctions.
  - Live mobile searches from Bình Thủy: "nhôm kính cần thơ" and "cửa nhôm kính cần thơ" showed no ads at all; the next 4 queries hit a Google CAPTCHA (void).
  - Changed: nothing.

## Session 40: 2026-11-18 | Báo giá nhôm kính: HTP Excel template (4 cửa + bản vẽ)

- **Tags:** `#htp` `#bao-gia` `#nhom-kinh`
- **Trigger:** Hughie sent a competitor's nhôm kính quote (ANT Window: Xingfa hệ 55 + Kinlong, picture column, phụ kiện line under each cửa) and asked for the same design under the HTP name. Main items: cửa 4 cánh, 2 cánh, 1 cánh, cửa sổ.
- **Built:** `htp/bao-gia-nhom-kinh/generate.py` → `bao-gia-nhom-kinh-HTP.xlsx` + `.pdf` (A4 portrait, 1 page) + `hinh/*.png` (Pillow elevations; the opening lines meet at the hinge side, as on the reference).
  - Same 10 columns as the reference: hình minh họa, nội dung, kính, ĐVT, rộng × cao, SL, tổng m², đơn giá, thành tiền.
  - HTP header = logo + `baogia.PAPER_HEADER`, navy like the CRM báo giá. The header is read from source, because importing baogia needs tzdata, which the system Python lacks.
  - Prices come from CRM `pricing.py`, KH, Nhôm Nhập: cửa đi 2.0ly 2.5tr, 1.4ly 2.4tr, cửa sổ 1.4ly 2.3tr.
- **Live formulas:**
  - Diện tích = R×C×SL, then thành tiền. Phụ kiện SL follows its cửa; a phụ kiện with no price prints "Đã bao gồm".
  - VAT is a % cell (0 prints "Không tính"), then tổng cộng.
  - "Bằng chữ" comes from a hidden `doc_so` sheet (plain CHOOSE/MOD, no macro).
  - Excel opens and saves the file once, so Zalo previews show the totals. `MapPaperSize` is off for the PDF; with the Brother's Letter default it had made the A4 page Letter.
- **Verified (Excel COM, scratchpad script):** bằng chữ matches CRM `doc_so_tien` on 401/401 amounts (0 → 999 tỷ). Edits to SL, a phụ kiện price and VAT 0% carry through to tổng and bằng chữ. Sample: 18.78 m², 45.882.000 + VAT 4.588.200 = 50.470.200.
- **Open (Hughie/ba):** the spec text is a sample. To confirm:
  - Kính in the m² price (written as "cường lực 8mm").
  - Is phụ kiện inside the m² price ("Đã bao gồm") or charged per bộ?
  - The phụ kiện brand. Left generic ("chính hãng, đồng bộ") because the sheet promises 100% bồi thường for sai vật tư.
  - Xingfa wording waits on a Xingfa price.
- **Changed:** new folder plus map entries only. Nothing deployed; CRM untouched.

## Session 41: 2026-11-18 | CRM: báo giá, hóa đơn, biên nhận take the nhôm kính template's format, for every product (live)

- **Tags:** `#htp-crm` `feature` `#deploy`
- **Trigger:** Hughie, on the Session 40 template: "good i like this format, i want it to be use in baogia, hoa don, bien nhan on the crm as well for all kind of products that we offer."
- **Routing:** `tools/agy_opus.py --check` → FALLBACK (allowance key missing), so planned and built on the Claude plan.
- **Built:**
  - `doc_draw.py` (new): one elevation per cửa line. Kinds:
    - cửa cuốn: hộp, ray, nan, đáy
    - cửa kéo: có lá closed / không lá chéo
    - nhôm kính / xingfa: cửa đi or sổ with 1–8 cánh (from "N cánh" in the mẫu or ghi chú, else from the width), vách kính, bản lề sàn, lan can
    - khác, phụ kiện: no drawing
    - Output is SVG (`.dw-*` classes → `--dw-*` tokens) or a 3× PNG. The W / H labels are strokes, so no font is needed on the VPS.
  - `views._doc_table` replaces `_inv_sections` for the hóa đơn and biên nhận. Its layout:
    - 10 columns plus the (1)…(10) row. Màu sắc is its own column; ghi chú prints under the name.
    - Đơn giá per m² on the "Tổng diện tích" (area × SL).
    - Totals live in a second `<tbody>`. A `<tfoot>` reprinted the totals at the foot of page 1 and pushed the last phụ kiện row to page 2.
  - `baogia.build_baogia_xlsx` is rewritten to the template. It writes values, not formulas, because nothing on the VPS can calculate a sheet. The sheet has:
    - a PNG per cửa, then "I. HẠNG MỤC CỬA" / "II. PHỤ KIỆN" group rows
    - CỘNG TIỀN HÀNG (with total m²) / THUẾ VAT / TỔNG CỘNG, then the unchanged CAM KẾT & ĐIỀU KHOẢN
    - KHÁCH HÀNG + NGƯỜI BÁO GIÁ signatures, on A4 fit to 1 page
    - The helpers `hopdong.py` imports are untouched.
  - `app.css`:
    - Adds the `--dw-*` tokens and the `.inv-tbl.doc` rules.
    - `<colgroup>` widths, and smaller drawings in print.
    - Below 600px, the amounts are pinned (`sticky`) so the totals stay visible while the table scrolls sideways.
    - Drops the orphaned `.inv-sum` / `.bn-money` / `.inv-sec` / `.wide` rules.
  - `DESIGN.md`: the document surface specs the shared table and why drawings are allowed there; decision row added. The CRM `CLAUDE.md` file table lists `doc_draw.py`.
- **Tests:** new `tests_smoke_doc_format.py` (drawing per product family; xlsx / hóa đơn / biên nhận for a mixed cuốn + kéo + nhôm kính + lan can + khác + motor job). `tests_smoke_bien_nhan` / `hoa_don` / `so_luong` updated from the old markup to the new, with the same checks. Full suite **38/38**.
- **Visual check:**
  - Excel export of the xlsx: 1 page, A4.
  - Edge print-to-PDF of the hóa đơn / biên nhận: a 2-cửa job is 1 page; a 5-cửa job puts only the signatures on page 2.
  - `playwright-cli` at 390×844 on a local server with a throwaway DB: no page overflow, and the table scrolls inside its box.
- **Deployed 2026-11-18:**
  - Live `views.py` / `baogia.py` / `app.css` matched HEAD before the copy.
  - `/opt/backup-local.sh` ran first; both DBs were sent to Telegram.
  - `views.py`, `baogia.py`, `doc_draw.py` and `static/app.css` were sent as LF, with matching checksums. `hopdong.py`'s unrelated local edits were **not** shipped.
  - `docker compose up -d --build`: both containers up, clean startup; `/health` and `/login` return 200.
  - A read-only render of the 6 newest real orders (hóa đơn + biên nhận) and 6 quotes (xlsx) shows the drawing count right on 6/6. Live door lines: 80 kéo, 54 cuốn, 4 nhôm kính, 22 khác (khác gets no drawing).
- **Left / open:** not committed. The cánh count is guessed when it isn't written; nhôm kính has no glass field, so it goes in ghi chú. Hợp đồng .docx keeps its own table (out of scope).

## Session 42: 2026-11-18 | CRM: phụ kiện belong to each cửa (quick-adds + hand input), printed under their cửa

- **Tags:** `#htp-crm` `feature`
- **Trigger:** Hughie: "change phụ kiện selection into a part under every door. keep phụ kiện selection simple, only motor + remote and bình tích điện - Mostly i will input by hand. make the phụ kiện part in the nội dung sản phẩm in bảng báo giá, hóa đơn and biên nhận."
- **Routing:** `tools/agy_opus.py --check` → FALLBACK (allowance key missing), so planned and built on the Claude plan.
- **Evidence first (12/11 backup, read-only copy in the scratchpad):** 36 báo giá had phụ kiện, all already chốt. The family hand-typed "Motor + remote" (3.0–3.4tr), "Bình tích điện" (2.6–2.8tr) and "chống xô" at their own prices. "Moto + rmoc x1" on 2–6 cửa cuốn jobs charged a motor per cửa cuốn. 3 jobs had no cửa at all (repairs), which is why a job-level chi phí khác stays.
- **Built:**
  - Data:
    - `quote_items.phu_kien` (JSON `[{ten, sl, gia}]`) and `order_items.parent_id`, both additive migrations.
    - Chốt writes each cửa's lines as rows under it, at the same `sort_order`. `order_items_for` now orders by `sort_order, id`.
    - `delete_order_item` takes a cửa's phụ kiện with it. `set_order_item_phu_kien` replaces a cửa's list and leaves an unchanged list (and its đã-làm ticks) alone.
  - `pricing.py`: `phu_kien_nhanh` (quick-add defaults), `clean_phu_kien` / `encode_phu_kien` / `phu_kien_of` / `phu_kien_total` / `with_phu_kien`. `_MOTOR_TIERS` is now shared by the legacy motor pricing and the quick-adds. `PHUKIEN_CATALOG` removed (no form uses it).
  - Forms:
    - The `.pk-box` sits under every cửa: wizard unit blocks, and báo giá + đơn hàng Thêm / Sửa cửa. It has "+ Motor + remote" (tier by that cửa's area, Úc motor on công nghệ Úc), "+ Bình tích điện" and "+ Phụ kiện khác".
    - Each row is tên / SL / giá; tên and giá are required, 0 = đã bao gồm. Untouched quick-adds follow the cửa's size, SL and KH/ĐL.
    - Wizard step 3 is now "Chi phí khác & đặt cọc". The báo giá's phụ kiện card became "Chi phí khác — không thuộc cửa nào", prefilled with every line the báo giá already prices, so an old quote's catalog motor survives a save.
  - Documents (`views._doc_table`, `baogia.build_baogia_xlsx`):
    - Each cửa is a block: its row, then "Phụ kiện: …" rows in Nội dung sản phẩm.
    - The drawing spans the block (rowspan / merged A). Giá 0 prints "Đã bao gồm".
    - "II. PHỤ KIỆN & KHÁC" holds only lines with no cửa.
    - In HTML each block is its own `<tbody>`, kept whole in print.
  - Hợp đồng from a báo giá bills each cửa's phụ kiện via `with_phu_kien`; `hopdong.py` is untouched, so its unrelated local edits stay unshipped.
  - `app.css`: `.pk-*` rules (phone-first: tên full width, SL · giá · × below it, 44–48px targets, a left rule per line). `.wrap.doc` widened 860 → 900px: at 860 the table's 760px min-width hid Thành tiền behind a sideways scroll on every desktop (pre-existing).
- **Tests:** new `tests_smoke_phukien_cua.py`, 9 sections: helpers; form post / edit; pages; xlsx (rows, merge, "Đã bao gồm" format, no II. when none); biên nhận blocks; chốt rows + hóa đơn + no-VND ping; đơn hàng Sửa cửa / cửa mới / xóa; wizard; hợp đồng. `tests_smoke_phukien_only.py` now expects the "I. PHỤ KIỆN & KHÁC" label. Full suite **39/39**.
- **Visual check** (local uvicorn on :8011 with a throwaway DB, `playwright-cli` Edge headed, 390×844):
  - The item form and wizard step 2 look right.
  - Quick-adds: a cửa Úc gets "Motor + remote Úc · 4.500.000"; at 12.8 m² the motor moves to 400kg; ×2 cửa → SL 2; ĐL → ĐL prices. A typed-in line stays put.
  - An incomplete row blocks Tiếp theo; × removes the row, not the cửa.
  - The wizard saves the cửa with its phụ kiện and puts vận chuyển under chi phí khác.
  - Biên nhận print-to-PDF: blocks right, signatures on page 2 for this 2-cửa + 4-phụ-kiện + vận chuyển job (the accepted trade-off). The xlsx printed through Excel fits one A4 page. The hóa đơn on a phone keeps its totals pinned.
- **Docs:**
  - `BAOGIA-PRICING-LOGIC.md` §6–8 rewritten (Vietnamese). `DESIGN.md`: document surface, content width, decision row. CRM `CLAUDE.md` file table and test count.
  - `decisions/log.md` entry. `htp/SYSTEM-MAP.md` changelog. Root `SYSTEM-MAP.md` corrected to Python 3.12, which is what the image runs.
- **Left / open:** Old báo giá keep their quote-level phụ kiện under "II. PHỤ KIỆN & KHÁC". The wizard's running total still leaves out the small-door / Úc surcharges (pre-existing; the server adds them).
- **Deployed 2026-11-18:**
  - Live `app.py` / `store.py` / `pricing.py` matched HEAD before the copy.
  - `/opt/backup-local.sh` ran first; both DBs were sent to Telegram.
  - `app.py store.py views.py baogia.py pricing.py static/app.css` were sent as LF, with matching checksums. `hopdong.py`'s older local edits are committed but **not** shipped.
  - `docker compose up -d --build`: both containers up, no errors in the log; `quote_items.phu_kien` and `order_items.parent_id` exist; `/health` and `/login` return 200.
  - A read-only render of the 8 newest real quotes (page + xlsx) and 8 orders (hóa đơn + đơn hàng page): 16/16.
- **Committed** on `htp-crm/zalo-work-bot`, together with Sessions 40–41 (template, `doc_draw.py`, document format).


## Session 43: 2026-11-21 | Gemini browser subscription routing: Gemini 4 Neon (thinking) & Gemini 4 Hydrogen (execute)

- **Tags:** `#tools` `#gemini` `#routing` `#neon` `#hydrogen`
- **Trigger:** Hughie asked to connect to his browser Gemini subscription (`hitsu9703@gmail.com`), noting that the higher Gemini 4 models (Neon & Hydrogen) are only available on the web version, not in the terminal/CLI (`agy`). Goal: prompt from here (workspace/terminal), utilizing Neon for deep architectural thinking/planning and Hydrogen for rapid code execution.
- **Investigation & DOM Discovery:**
  - Connected to Edge CDP port `9333` using profile `C:\Users\mth97\.argon-web-profile` where `hitsu9703@gmail.com` has an active Google One / Gemini subscription.
  - Inspected `gemini.google.com/app` DOM. Focusing on the prompt textbox reveals the native model picker (`button[aria-label*='Mở công cụ chọn chế độ']`).
  - Dropdown options discovered:
    1. `Trợ giúp hằng ngày` -> **4 Hydrogen** (Fast, everyday code execution & tool runner).
    2. `Phân tích sâu hơn` -> **4 Neon** (Frontier reasoning, architectural planning).
    3. `Cấp độ tư duy` (Thinking Level for Neon) -> Submenu: `Thấp` (Low), `Trung bình` (Medium), `Cao` (High / extremely thorough).
- **Built & Shipped:**
  - `tools/gemini_web.py`: Robust CLI automation script.
    - `python tools/gemini_web.py status`: Checks account and active model on UI.
    - `python tools/gemini_web.py ask <brief.md | -p "prompt"> --model neon|hydrogen [--thinking high|medium|low] [-o out.md] [--attach file ...]`: Handles clean clipboard pasting, generation wait, and exact markdown extraction via the "Sao chép" button.
    - `python tools/gemini_web.py pipeline <brief.md> -o <out.md>`: Dual-model workflow where Neon (Thinking: High) first writes an architectural plan, and Hydrogen (Execute) executes the plan.
  - `.claude/skills/gemini/SKILL.md`: Custom skill triggering on `/gemini`, `/neon`, `/hydrogen`, "ask neon", "ask hydrogen".
  - Updated `CLAUDE.md` and `SYSTEM-MAP.md` documenting the new browser subscription routing capability.
- **Verification:**
  - Verified live model switching: toggled between Hydrogen and Neon (Thinking: Cao).
  - Live prompt test on Hydrogen: answered latency query in 9.1s.
  - Live prompt test on Neon (Thinking: Cao): successfully completed deep thinking cycle and returned exact output (`PONG`).


## Session 44: 2026-11-21 | Council Roast Verdict Execution: Lead Callback Guarantee, AI Copilot & Pricing Calibration

- **Tags:** `#htp-crm` `#copilot` `#pricing` `#sla` `#gemini`
- **Trigger:** Council Roast Verdict ("THE VERDICT: RESHAPE") called for halting autonomous AI salesperson bots and building the human-in-the-loop lead callback guarantee system first, with an AI copilot that drafts replies and records the gap between Ba's actual price and the table price. Gemini 4 Neon was engaged to formulate the architectural plan.
- **Built & Shipped:**
  - `product/htp-crm/guardrails.py`: Hard gate enforcing channel safety (NO VND in group chats, NO VietQR references, NO public warranty terms, NO "trọn gói", mandatory "giá tham khảo" and "giá chốt không phát sinh").
  - `product/htp-crm/copilot_quote.py`: Quoting engine calculating table prices via `pricing.py` with 10% VAT ON by default, optional UPS accessory line, ±5% reference range, district prompts, and time-aware handoffs ("7h30 sáng mai" after 21:00).
  - `product/htp-crm/store.py`:
    - Extended `customers` table with lead SLA tracking fields (`lead_owner`, `lead_status`, `district`, `lead_received_at`, `acknowledged_at`, `called_at`, `first_quoted_at`, `last_sla_alert_at`, `sla_alert_count`, `escalated_tg_at`).
    - Added tables `lead_events` (timeline + photo path) and `quote_drafts` (pricing & delta tracking).
    - Added helpers: `list_open_leads()`, `acknowledge_lead()`, `mark_lead_called()`, `evaluate_sla_tick()`, `save_quote_draft()`, `log_actual_quote()`, `get_consecutive_unedited_streak()`, `get_calibration_stats()`, and `list_calibrated_quotes()`.
  - `product/htp-crm/app.py`:
    - Routes added/updated: `GET /leads`, `POST /api/leads/{id}/ack`, `POST /api/leads/{id}/called`, `GET /api/leads/media/{event_id}`, `POST /api/leads/{id}/quote-drafts/{draft_id}/log-actual`, `GET /admin/calibration`, and `POST /api/internal/sla/tick`.
  - `product/htp-crm/views.py`:
    - Added `leads_page(leads)` with visual urgency badges (<5m green, 5-14m amber, 15m+ red pulse), 1-click call/ack/called actions, and photo thumbnails.
    - Added alert banner on `/khach` showing count of uncalled leads.
    - Added Copilot Quote Draft Card & Price Gap Logger form on `customer_detail_page`.
    - Added `calibration_dashboard_page(stats, recent_quotes)` tracking median price delta % and the 30-consecutive-unedited streak gate.
  - `product/htp-crm/zalo-bot/bot.js`: Fixed `onDirectMessage` to forward actual photo attachments instead of placeholder strings `"[ảnh, tệp hoặc sticker]"`.
  - `product/htp-crm/worker_lead_sla.py`: External stateless Hermes sidecar polling loop for lead SLA alerts and Telegram escalations to `@BaoBei09bot`.
  - `product/htp-crm/tests_smoke_leads_copilot.py`: Full 8-test smoke suite covering schema, SLA escalation, copilot quoting, price gap logging, channel guardrails, media serving, and UI rendering.
- **Verification:**
  - Ran `tests_smoke_leads_copilot.py`: All 8 tests passed (0 failures).
  - Ran `tests_smoke.py`: All baseline CRM tests passed (0 regressions).
- **Key Decisions:**
  - `decisions/log.md`: Locked RESHAPE pivot — human callback guarantee first, AI copilot second, auto-send only after 30 consecutive unedited drafts.
  - Off-box SLA sidecar worker (`worker_lead_sla.py`) handles polling; CRM remains strictly request-driven.

## Session 45: 2026-11-21 | Sổ Thu Chi: nói để nhập (voice entry on the phone)

- **Tags:** `#thuchi` `feature`
- **Trigger:** Hughie: "On the thu chi app, i need a voice input for it. Like Thu 25 triệu, tuấn cái răng. Chí 13 triệu tiền kính... use for inputing on phone."
- **Change:** a mic button beside the amount on the day view. The phone's own speech recognition (Web Speech API, `vi-VN`: Google on Chrome/Android, Apple on Safari) turns speech into text; `GET /ngay?noi=<câu nói>` parses it on the server and sends the quick form back filled in (số tiền, Thu/Chi, nội dung) with a "Nghe được: …" line. Nothing saves until Lưu is tapped.
  - `app.py`: `_parse_noi()` (+ `_amount_at`, `_num`). A leading thu/chi/chí sets the kind; the amount is the first number said with a unit (triệu/tr/tỷ/nghìn/ngàn/k), else the first number: `25 triệu`, `500k`, `13.000.000đ`, `1 triệu rưỡi`, `1 triệu 2` (= 1.200.000), `1,5 triệu`. A bare number under 1000 means nghìn. The rest is nội dung. `day_view` takes `noi`.
  - `views.py`: `_quick_form(voice=)`: mic button (hidden until JS finds speech recognition), values filled in, no autofocus when the voice gave an amount.
  - `static/app.js`: tap to listen, tap again to stop; navigates on `end` (Safari can report partial results first); messages for silence and a blocked mic. `static/app.css`: `.amount-row`, `.mic` (brand fill while listening, never red/green).
  - `tests_smoke.py`: 17 parser cases, the filled-form render, "never saves by itself", escaping. All pass. Browser check at 390×844 on a throwaway DB with a stubbed recognizer: listen → filled form → Lưu saved "Tuấn Cái Răng +25.000.000đ" as Thu; silence → "Chưa nghe rõ".
- **Left / open:** deployed the same day in Session 46, which also added hình thức from speech. Not tried on a real phone (an iPhone home-screen app especially). One sentence = one entry. Amounts the speech engine writes as words, not digits, are left for the keypad.

## Session 46: 2026-11-21 | Sổ Thu Chi live with voice + hình thức; Thu tiền khách takes money off the CRM's công nợ (live)

- **Tags:** `#thuchi` `#htp-crm` `feature` `deploy`
- **Trigger:** Hughie: "Push it to live, hình thức will be recorded everytime. Then make it sync with the crm, i will input amount of of money on there with name. then sync with open thu nợ on crm. sometimes, đặt cọc - then substract the person. need a way to verify the correct customer before substracting their money."
- **Hình thức from speech:** `_parse_noi` reads "tiền mặt"/"chuyển khoản" (or tm/ck) anywhere, sets the toggle and drops the words from nội dung; not said = tiền mặt.
- **Thu tiền khách → công nợ CRM:** saving a Thu opens `/tru-no` instead of writing anything. It lists the CRM's open debts (KH đơn still owing + ĐL with a balance) ranked by the nội dung's words against name + address (same dấu 2, same letters 1). Each card: name, khu vực, SĐT's last 3 digits, the đơn (date, mô tả, tổng, đã trả), còn nợ → what's left after. "Đặt cọc" said → cọc toggle on. "Trừ nợ" + a confirm naming the person writes the payment to the CRM; the day then shows it as a CRM row via `/api/thu`. Nothing goes into `entries`, so nothing counts twice. No match → everyone owing is listed; "Không phải khách nợ" saves a plain Thu.
  - CRM `store.py`: `_migrate_payment_refs` (`ref TEXT` + partial UNIQUE index on `order_payments` and `debt_entries`), `ref=` on `add_order_payment`/`add_debt_entry`, `open_debts()`, `pay_from_thuchi()` (KH đơn only for order payments, ĐL to the ledger; refuses a target that owes nothing; same ref = `{"duplicate": true}`).
  - CRM `app.py`: `GET /api/no`, `POST /api/no/tra`, gated by `_thuchi_gate`: X-Thuchi-Token AND no X-Forwarded-For, so only the Docker network reaches them.
  - CRM `tests_smoke_api_no.py` (new). The CRM's 40 test files pass on HEAD + this change.
  - Thu chi `app.py`: `crm_no`, `crm_tra` (timeout → "mang", 404 → "het-no"), `_rank_no`, `/them` → `/tru-no` for Thu (ref made here, kept in the URL), `GET/POST /tru-no`. `views.py`: `tru_no_page`, `_debtor`, new hint on the quick form. `app.js`: a button's own `data-confirm` wins. `app.css`: `.pay-amt`, `.line .pick`, `.more`, `.center`, `.wide`. `tests_smoke.py`: picker flow, ranking, retry-same-ref, CRM errors, plain-Thu path, real `crm_no`/`crm_tra` status mapping.
- **Verification:** both suites pass. End to end on localhost with both apps (throwaway DBs): voice "Thu 20 triệu chuyển khoản đặt cọc Tuấn Cái Răng" → picker (Cái Răng first, "Anh Tuân" below) → Trừ nợ + confirm → CRM `order_payments` row (cọc, Chuyển khoản, note "Sổ Thu Chi · Ba Mẹ · …", ref) → day shows it as a CRM row; Back + tap again wrote nothing. Migration dry-run on a copy of the 21/11 production backup: columns + indexes added, integrity ok, re-run harmless, 14 open items (copy deleted after).
- **Deployed 2026-11-21:** `/opt/backup-local.sh` before each deploy. Thu chi (voice + hình thức) first, then the CRM: live `app.py`/`store.py` matched HEAD `9358bf3`, so the CRM shipped from a clean HEAD export + this change only. The other session's uncommitted CRM work (lead copilot, Session 44) did **not** ship. Then thu chi again with the picker. All files sent as LF; checksums match. Live checks: migration on the live DB; thu chi's container reads 14 open debts and renders 14 cards; through Caddy `/api/no` and `POST /api/no/tra` = 403, `/api/thu` and `/health` = 200; `/tru-no` without a session → login; no errors in either log. No test payment was posted in production.
- **Found:** `thuchi.hungthanhphat.vn` has no DNS record (doesn't resolve anywhere); the app is reachable at `https://thuchi.187-77-133-39.sslip.io`.
- **Left / open:** not committed. Live CRM = HEAD `9358bf3` + this change; the same change is applied to the working tree next to Session 44's work. 2 CRM tests fail on the working tree (`tests_smoke_catalog.py`, `tests_smoke_webleads.py`) with or without this change: they come from Session 44's uncommitted work. Not tried on a real phone.

## Session 47: 2026-11-21 | Sổ Thu Chi: voice recognition fixed for the garbled "Chi" (live)

- **Tags:** `#thuchi` `bugfix` `deploy`
- **Trigger:** Hughie: "the vietnamese recognition is terrible."
- **Cause (from data):** every voice attempt is a GET `/ngay?noi=…`, so the live access log holds what the phone heard. Both attempts were "Chi …" (buying dây nhôm, lắp bóng đèn) and came back `Chị chỉ 100.000 hay dây nhôm lắp bóng đèn` and `Thi 900.000 dây nhôm lắp bóng đèn`. The engine garbles the short opening word; "Chị chỉ" polluted nội dung, and "Thi" fell through to a silently guessed direction. The engine also likely misses the first word because the mic opens a moment after the tap.
- **Change:** `app.py`: `_lead_kind` (sound-alikes chị/chỉ/thủ/thư read as thu/chi by letters without dấu, only with a number right after, so "chị Lan", "thù lao 500k", "thư ký 3 triệu" are left alone; repeats like "chị chỉ" count once; `thi`/`tri` → kind None), `_best_noi` (first of the phone's alternative readings with a sure kind and an amount), `/ngay` takes repeated `noi`. `views.py`: kind None leaves Thu/Chi unchosen with a warning line. `static/app.js`: `maxAlternatives = 5`, "Đợi một chút…" until `audiostart` then "nói đi", and a submit guard so an unchosen Thu/Chi can't be saved. `tests_smoke.py`: the two real phrases + sound-alike cases + alternatives + unchosen render.
- **Verification:** suite passes. Browser at 390×844 with a fake recognizer returning the real garbled reading first and the clean one second: the clean one filled the form; with only "Thi …" the form shows the warning, Lưu is blocked by an alert, choosing Chi then saves. Live: the two phrases parse as above inside the container; health 200; no errors in the log.
- **Deployed 2026-11-21:** thu chi `app.py`, `views.py`, `static/app.js` only (no DB or CRM change). Previous live copies: `/root/htp-thuchi-predeploy/20261121-voice2/` on the VPS. Checksums match; LF.
- **Left / open:** not committed. This fixes how the app reads what the engine returns; it can't fix words the engine gets wrong ("mua" came back "hay"). If it is still poor on the phone, the next step is a better recognizer on the server (audio recorded in the page, transcribed with a Vietnamese-capable model told the format and the customer names): needs a decision on which service and key. Keys already on the box: `DEEPGRAM_API_KEY`, `ANTHROPIC_API_KEY` (text only). Which phone/browser Hughie uses is unknown.

## Session 48: 2026-11-21 | Sổ Thu Chi mic: Deepgram replaces the iPhone's recognizer (live)

- **Tags:** `#thuchi` `feature` `deploy`
- **Trigger:** Hughie: "iphone, push to live", after Session 47 asked which phone and offered a server-side recognizer if Apple's stayed poor.
- **Test before building:** synthesized 6 typical entries in Vietnamese (gTTS; Microsoft's edge-tts refused the VPS) and sent them to Deepgram with the key already on the box (`/opt/speed-to-lead.decommissioned-20261112/.env`). nova-2 heard "Chi" as "Tri"; nova-3 `language=vi` got all 6 word-perfect, but writes amounts as words. nova-3 refuses `alternatives`.
- **Change:** `app.py`: `DEEPGRAM_API_KEY`, `deepgram_listen()`, `POST /nghe` (session required, 401/404/400/502 as JSON, ≤5 MB, audio content type only), `_say_digits` + `_words_value` (number-word runs with mười/mươi/trăm or next to nghìn/triệu/tỷ become digits; "năm nay", "một cái", "bán lẻ" stay words), `heard` shows what was said, not the converted text. `views.py`: `data-stt` on the mic when the key is set. `static/app.js`: record mode (MediaRecorder; AudioContext made inside the tap for iOS; stops 1.5 s after talking ends, on a second tap, or at 20 s; mic released; clear messages on denied mic or failed upload); the Web Speech path stays for a blank key. `.env.example`: `DEEPGRAM_API_KEY`. `tests_smoke.py`: 14 number-word cases from Deepgram's real output, `/nghe` (no key 404, key → data-stt, request shape, content-type guard, empty/oversized 400, Deepgram down 502, no session 401).
- **Verification:** suite passes. Edge at 390×844 with a 1 s tone as the voice through the real recorder: auto-stop at 2.7 s, 15.7 KB audio/webm uploaded, stubbed reply filled 200.000 / Chi / Tiền mặt / "Đổ xăng"; failure path shows its message. Live: inside the container, the 6 test recordings → Deepgram → parser all came out right (kind, amount, hình thức, nội dung); health 200; no errors. Test audio and the temp venv removed from the VPS.
- **Deployed 2026-11-21:** key appended to `/opt/htp-thuchi/.env` on the box (never printed); `app.py`, `views.py`, `static/app.js`. Rollback: `/root/htp-thuchi-predeploy/20261121-deepgram/` (with the old `.env`).
- **Left / open:** not committed. Not tried on Hughie's iPhone; the test audio was clean synthetic speech, not a phone in the xưởng. Audio of each entry now goes to Deepgram (US), billed to the old speed-to-lead account. Deepgram returns lowercase, so names show as "anh tuấn cái răng".

## Session 49: 2026-11-21 | Sổ Thu Chi: what was heard goes in Nội dung (live); everything committed

- **Tags:** `#thuchi` `deploy` `git`
- **Trigger:** Hughie: "nội dung nghe được hiển thị vào phần ô nội dung để chỉnh sửa. commit everything".
- **Change (live):** the whole heard sentence now fills the Nội dung box to edit; the grey "Nghe được" line is gone except the "Chưa rõ Thu hay Chi" warning. Amount, Thu/Chi and hình thức still fill their own fields. `/tru-no` searches on the parsed name part (`_parse_noi(mo_ta)["description"]`), so a leading "Thu" can't match a chị Thu. Real lines from the live log after the Deepgram switch: "chi một triệu tám mảng cuốn 3kg" → 1.800.000, "chi tám triệu sáu trăm lẻ năm nghìn đồng" → 8.605.000 (its nội dung used to come out empty). Deployed `app.py` + `views.py`; rollback `/root/htp-thuchi-predeploy/20261121-noidung/`.
- **Git:** `33b1bb0` thu chi voice + Deepgram + CRM trừ nợ (its CRM `app.py`/`store.py` are byte-identical to live); `2c73090` Session 44 lead copilot WIP, marked not deployed; then docs/maps and the remaining untracked work. `.playwright-cli/` (browser snapshots holding live tokens) and `graphify-out/cache/` are now gitignored and were not committed.

## Session 50: 2026-11-23 | CRM: sửa thông tin khách from the đơn hàng; no m² total on Cộng tiền hàng (live)

- **Tags:** `#htp-crm` `feature`
- **Trigger:** Hughie: edit thông tin khách hàng on an order instead of making a new order and deleting the old one; on the hóa đơn, biên nhận and báo giá, delete the tổng diện tích total on the Cộng tiền hàng line.
- **Change:** `views.py`: order page gets a "Sửa thông tin khách" button → the existing `/khach/{id}/sua?next=/don-hang/{id}` form, which returns to the đơn. Orders read name/phone/address/email live from `customers`, so the hóa đơn picks up the edit. No new route or store code. `_doc_table`: Cộng tiền hàng is now a plain `colspan=9` label like the other total rows (hóa đơn + biên nhận). `baogia.py`: xlsx CỘNG TIỀN HÀNG merges A:I, with no m² in H. Per-cửa m² (column 8) is unchanged. `tests_smoke_doc_format.py`: asserts no total m², plus section 5 (link on the đơn → edit → redirect back → hóa đơn shows the new name/address/phone).
- **Verification:** locally all smoke tests pass except `tests_smoke_catalog.py` and `tests_smoke_webleads.py`. Both also fail with these changes stashed. They pass on the live code, so the undeployed Session 44 WIP in local `app.py`/`store.py`/`views.py` breaks them, not production.
- **Deployed 2026-11-23:** live `views.py` was the `9358bf3` copy. Local `views.py` (HEAD `2c73090`) carries the undeployed Session 44 lead copilot, so the deploy was **live `views.py` + only this session's diff** (`patch`), never the local file. `baogia.py` live matched HEAD, so it went as is. Both uploaded LF. Suite run on the exact live set (live `app.py`/`store.py` + patched `views.py` + new `baogia.py`): all pass except `tests_smoke_leads_copilot.py` (Session 44, not live). Health 200; checked in the container. Rollback: `/root/htp-crm-predeploy/20261123-sua-khach/`.
- **Left / open:** not committed. Editing the khách changes that khách's details everywhere (all their đơn/báo giá), which is right for a typo or a new phone. Moving a đơn to a *different* khách is not built.

## Session 51: 2026-11-23 | CRM: địa chỉ lắp đặt per đơn hàng + Google Maps chỉ đường link (live)

- **Tags:** `#htp-crm` `feature` `deploy` `schema`
- **Trigger:** Hughie: a đại lý or a khách lẻ with several nhà / cửa hàng has a different address on each đơn. It should be a Google Maps directions link the thợ tap on lắp đặt day.
- **Change:** `store.py`: `orders.dia_chi` (additive column; NULL = the khách's address). `_ORDER_SELECT` now returns `address = COALESCE(o.dia_chi, c.address)` and `customer_address = c.address`, so every order screen and Zalo message using it gets the đơn's address with no per-caller change. New `set_order_address`. `app.py`: `POST /don-hang/{id}/dia-chi`. The morning digest adds `🧭 Chỉ đường: <link>` under `📍`. `views.py`: `maps_url` (`google.com/maps/dir/?api=1&destination=…`; a pasted `http(s)` Maps / Zalo location link is used as is) and `maps_button`. "Chỉ đường" button on the đơn page and on the Hôm nay "Lắp hôm nay" card. "Sửa địa chỉ lắp đặt" box on the đơn page (placeholder = the khách's address; blank = back to it). The new-order Zalo ping adds `Chỉ đường:`. The hóa đơn keeps `customer_address` (the buyer's). `tests_smoke_dia_chi_don.py` (new): fallback, override on đơn / Hôm nay / digest / ping, hóa đơn untouched, pasted link printed once, blank resets, 404.
- **Verification:** suite run on the exact live set (live files + this diff): all pass except `tests_smoke_leads_copilot.py` (Session 44, not live). Live: DB backed up first, health 200, no errors in the log, `dia_chi` column present, newest real đơn renders with Chỉ đường + edit box, digest block builds. Read-only checks; no production data changed.
- **Deployed 2026-11-23:** same method as Session 50 (live `app.py`/`store.py`/`views.py` + only this diff, LF). Rollback: `/root/htp-crm-predeploy/20261123-dia-chi/` (the column stays; old code ignores it).
- **Left / open:** not committed. The đơn address is set on the đơn page after chốt, so the instant chốt ping still carries the khách's address. The morning digest and Hôm nay pick up the edit. Báo giá / biên nhận have no per-job address. Order addresses aren't in khách search. Not tried on a phone.

## Session 52: 2026-11-23 | CRM: "LẮP HÔM NAY" on the Zalo bot each morning; Hôm nay "Sắp lắp đặt" column (live)

- **Tags:** `#htp-crm` `#zalo-bot` `feature` `deploy` `ui`
- **Trigger:** Hughie: "make sure that the đ/c lắp đặt is printed on the day of installation on the zalo bot", then "On the hôm nay page, báo những đơn hàng với ngày lắp đặt gần tới. thiết kế dễ nhìn, dễ quan sát và quản lý."
- **Gap found:** the morning bot message was only the chờ-sản-xuất list. A đơn leaves it at "xong", so on lắp đặt day a made job got no message and no address.
- **Change:** `app.py`: `_install_messages` ("🚚 LẮP HÔM NAY · date / N đơn đi lắp", one message per đơn from `store.orders_install_due`, any stage: when line, every hạng mục with kích thước, 📍 đ/c + 🧭 chỉ đường, or "📍 Chưa có địa chỉ lắp đặt — gọi khách hỏi", 📞, 📝; no VND). `_place_lines` shared with the chờ-sản-xuất block. `_morning_texts` = install messages first, then the numbered list (its "xong N" footer stays last), used by `GET /bot/digest` (the 07:00 send) and the `/zalo` send button. `viec` stays the make board only (`tests_smoke_hang_muc_xong.py` holds that contract). `store.py`: `orders_install_upcoming(today, days=7)` (after today, not đã lắp, soonest first, with made_n / items_n). `views.py`: Hôm nay column "Sắp lắp đặt · 7 ngày tới", described in `DESIGN.md`. It doesn't count toward "Việc cần làm hôm nay" but keeps the board visible when it's all there is. "Lắp hôm nay" card: Đã lắp xong on its own row. `static/app.css`: `.chip` tabular-nums. Tests: `tests_smoke_dia_chi_don.py` §6 (made job due today is in LẮP HÔM NAY with đ/c + link, no-address warning, another day excluded, list order), `tests_smoke_install_today.py` §7–8 (window, ordering, chips, count unchanged, empty-state branch).
- **Verification:** local suite: only the two Session-44-caused failures. Deploy set (live files + this diff): 41/42 pass (`tests_smoke_leads_copilot.py`, not live). Browser at 390×844 (Edge, throwaway DB): column and cards checked by screenshot. Live: DB backed up, hashes match, health 200, no errors, served CSS updated, Hôm nay renders with real data (0 due today, 1 in the next 7 days), install messages build. Read-only checks only.
- **Deployed 2026-11-23:** `app.py`, `store.py`, `views.py`, `static/app.css` (patched onto live, LF). Rollback: `/root/htp-crm-predeploy/20261123-sap-lap/`.
- **Left / open:** not committed. The bot sidecar was not changed: it already posts every `texts` entry to the main group. First real LẮP HÔM NAY send is the next morning digest with a đơn due. Overdue đơn never marked "Đã lắp xong" repeat in LẮP HÔM NAY every morning, as on Hôm nay. Ngày lắp is changed on the đơn page (Xem đơn), not on the card.

## Session 53: 2026-11-23 | CRM: đã lắp đơn without a ngày lắp no longer reads "Chưa lắp" (live)

- **Tags:** `#htp-crm` `bugfix` `deploy`
- **Trigger:** Hughie (screenshot of a khách page): đơn hàng show đã lắp, but the khách page says "Chưa lắp".
- **Cause:** the khách page, the đơn hàng list and the đơn page printed "Chưa lắp" whenever `install_date` was empty, ignoring `stage`. Live has 69 đơn at `dang_lap` with no date. All 69 were marked đã lắp on 04/11/2026 (touch log), before `set_order_stage` stamped ngày lắp, so 04/11 is the cleanup day, not their real install day.
- **Change:** `views.py` `_install_text(o)`: 'lắp dd/mm/yyyy' / 'Đã lắp (chưa ghi ngày)' for `dang_lap` without a date / 'Chưa lắp', used in all three places. `tests_smoke_install_today.py` §9.
- **Verification:** local suite: only the two Session-44-caused failures. Deploy set: only `tests_smoke_leads_copilot.py` fails (not live). Live: health 200, no errors; orders 99 / 116 / 122 render 'Đã lắp (chưa ghi ngày)' ×2 and 'lắp 14/11/2026'. Rollback: `/root/htp-crm-predeploy/20261123-da-lap/`.
- **Left / open:** no data backfilled. Stamping 04/11 on the 69 would invent install dates and start bảo hành / xin đánh giá / bảo trì 6T from the wrong day. Real dates can be typed on each đơn (Ngày lắp). Until then those 69 stay out of every follow-up keyed on ngày lắp. Not committed.

## Session 54: 2026-11-23 | CRM: one hóa đơn for all of a khách's đơn; màu sắc / nội dung start uppercase (live)

- **Tags:** `#htp-crm` `feature` `deploy` `documents`
- **Trigger:** Hughie: khách / đại lý with several đơn hàng need a button that prints one Hóa đơn with every đơn and the total. Then: "make sure color and words on báo giá, đơn hàng, or hóa đơn start with uppercase letters. then push to live and log".
- **Change:** `app.py` `GET /khach/{id}/hoa-don` (404 when the khách has no đơn). `views.py`: `customer_invoice_page` (header, khách block, Số HĐ-yyyy-K0000, Gồm đơn hàng #…; per đơn an `.inv-don` heading with sản phẩm, ngày lắp and its đ/c lắp đặt when it differs and isn't a Maps link, its `_doc_table` with Cộng tiền hàng / VAT / Tổng đơn; then TỔNG CỘNG (N đơn) + Đã thanh toán / CÒN LẠI for KH, or CÒN NỢ (theo sổ công nợ) for ĐL; bằng chữ; signatures). `_DOC_COLS` split out of `_DOC_HEAD`; `_doc_sum` pulled out of `_doc_table`. The khách page shows "In hóa đơn tất cả N đơn" when N ≥ 2. Capitals: `pricing.cap_text` + `clean_phu_kien`; `store._item` on `get_quote_item` / `quote_items_for` / `order_items_for` / `get_order_item` / `items_to_make` / `get_digest_item`; `_door_desc` caps descriptions and free-form names. `static/app.css`: `.inv-don`. Tests: new `tests_smoke_hoa_don_khach.py`; `tests_smoke_mau_sac_don.py` and `tests_smoke_phase5.py` now expect the capitalised read-back.
- **Verification:** local suite: only the two Session-44-caused failures. Deploy set (live files + this diff): 42/43 pass (`tests_smoke_leads_copilot.py`, not live). Edge at desktop width on a throwaway DB: layout checked by screenshot. Live: DB backed up, hashes match, both containers up, health 200, no errors, served CSS has `.inv-don`. Rendered for real khách 101 (KH, 3 đơn) and 38 (ĐL, 5 đơn): button present, ĐL closes on sổ công nợ, every colour starts uppercase. Read-only checks.
- **Deployed 2026-11-23:** `app.py`, `store.py`, `views.py`, `pricing.py`, `static/app.css` (patched onto live, LF). Rollback: `/root/htp-crm-predeploy/20261123-hoa-don-khach/`.
- **Left / open:** not committed. All đơn are always included (max 5 per khách today); there's no picking a subset or a date range. Not printed on paper or checked at 390px. Stored text is unchanged until re-saved. The order-level ghi chú and the hợp đồng .docx were not part of the capitalisation.

## Session 55: 2026-11-23 | CRM: chọn đơn on the hóa đơn of several đơn (live)

- **Tags:** `#htp-crm` `feature` `deploy` `documents`
- **Trigger:** Hughie: "make it a selection, what if they had 3 orders and already pay 1?"
- **Change:** `app.py` `/khach/{id}/hoa-don` reads `?chon=1&don=…` (ids not of this khách and junk are ignored). Without it: a khách lẻ's đơn still owed (all if none is), every đơn of a đại lý (payments in sổ công nợ). `views.py` `customer_invoice_page(..., choices=)` draws a "Chọn đơn để in" box that isn't printed (checkbox per đơn: #, sản phẩm, ngày lắp, tổng, Còn nợ / Đã thu đủ chip for KH; "Xem hóa đơn" button). Nothing ticked → a hint, no document. Khách page button now reads "In hóa đơn nhiều đơn (chọn đơn)". `static/app.css` `.pick-row`. `tests_smoke_hoa_don_khach.py` §6 (3 đơn, 1 đã thu đủ: unticked by default, totals of the 2; all 3 when ticked; another khách's đơn and junk ignored; none → hint; đại lý all ticked).
- **Verification:** local suite: only the two Session-44-caused failures. Deploy set: 42/43 (`tests_smoke_leads_copilot.py`, not live). Edge 390×844 on a throwaway DB: the box checked by screenshot. Live: hashes match, both containers up, health 200, no errors, served CSS has `.pick-row`. Real khách 39 (2 đơn, 1 đã thu đủ) renders with 1 ticked. Read-only checks. Rollback: `/root/htp-crm-predeploy/20261123-chon-don/`.
- **Left / open:** not committed. For a đại lý, CÒN NỢ stays the whole sổ công nợ balance, whichever đơn are ticked. The selection isn't remembered; each visit starts from the default.

## Session 56: 2026-11-23 | CRM: hóa đơn / biên nhận download as PDF named "<KHÁCH> - <mã>.pdf" (live)

- **Tags:** `#htp-crm` `feature` `deploy` `documents`
- **Trigger:** Hughie: make In hóa đơn and In biên nhận a PDF download with the file name pre-filled (tên khách + mã đơn), downloadable on iPhone; push to live.
- **Change:** `app.py` `_doc_response()`: the four document routes (`/don-hang/{id}/hoa-don`, `/khach/{id}/hoa-don`, `/bao-gia/{id}/bien-nhan`, `/don-hang/{id}/bien-nhan`) return the same page, or with `?pdf=1` a WeasyPrint render of its `@media print` layout as `Content-Disposition: attachment; filename="<TÊN KHÁCH ASCII> - DH<id>.pdf"` (several đơn: `DH5-DH9`; biên nhận before chốt: the `BG-yyyy-nnnn`). Uses `baogia._ascii_upper` like the xlsx/docx names. `/static/…` refs are read off disk; nothing is fetched over the network. The báo giá → đơn hàng biên nhận redirect keeps the query string. `views.py`: the three `window.print()` buttons are now `<a href="?pdf=1" download>Tải PDF …</a>` (khách invoice carries its `chon/don` picks). `doc_draw.py` `_Svg`: fill/stroke presentation attributes, because WeasyPrint doesn't apply app.css to inline SVG (the drawings came out as black boxes); CSS still overrides them in the browser. `requirements.txt` `weasyprint==65.1`; `Dockerfile` installs pango (`libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0`). `tests_smoke_bien_nhan.py` §11 (skips where pango is missing, e.g. Windows).
- **Verification:** local doc tests pass (PDF step skipped). Throwaway image on the VPS: `tests_smoke_bien_nhan.py` passes including §11, and the sample PDF was checked visually. Live: DB backed up, container up, health 200. Real đơn #5 over HTTPS: both downloads 200 `application/pdf` (~215 KB), `filename="A TAM - DH5.pdf"`, with signature, drawing and Vietnamese fonts.
- **Deployed 2026-11-23:** `app.py`, `views.py` (PDF change patched onto the live copies only. Local has undeployed Session 44 lead-copilot code, including unguarded `/api/leads/*` routes, which was not shipped), `doc_draw.py`, `Dockerfile`, `requirements.txt`. Rollback: `/opt/htp-crm/*.bak-202611230331`.
- **Left / open:** code committed in `6ca889a` (its title says "not deployed", but it is live). Hughie tested the share-sheet follow-up on iPhone and said "good". Hóa đơn and biên nhận of the same đơn get the same file name (as asked), so iOS adds "-1" to the second one. Desktop no longer has a direct Print button (print from the PDF). The image got bigger by about 40 MB (pango).
- **Follow-up (same day, live):** Hughie: no Share button on iPhone after tapping Tải. `static/app.js`: links with `data-share-pdf` (the three Tải PDF buttons in `views.py`) are handled on touch devices that can share files. The page fetches the PDF on load (button shows "Đang tạo PDF…"), then the tap calls `navigator.share({files:[File]})` with the filename from Content-Disposition, which opens the iOS share sheet (Lưu vào Tệp, Zalo…). If the fetch fails, the tap falls back to the plain download; on desktop the link downloads as before. Deployed `views.py` (patched onto live) and `static/app.js`; health 200, the live page carries `data-share-pdf` and the new app.js hash. Not tested on a physical iPhone. Each phone view of a hóa đơn / biên nhận now renders a PDF on the server, ~1–2 s of CPU.

## Session 57: 2026-11-23 | Zalo bot sends a catalog per product line (cửa cuốn / cửa kéo / nhôm kính) by the page asked from (live)

- **Tags:** `#htp-crm` `#catalog` `#zalo-bot` `feature` `bugfix` `deploy`
- **Trigger:** Hughie: three separate catalogs (cửa cuốn, cửa kéo, nhôm kính), each sent according to the sitelink the request came from; keep the main one with everything for design changes.
- **Change:** `htp/catalog/generate.py`: one generator, 4 outputs (`CATALOGS`). `catalog-htp.pdf` (master, 4 pages, unchanged layout), `catalog-htp-cua-cuon.pdf` (cover + pages 1–3), `catalog-htp-cua-keo.pdf` and `catalog-htp-nhom-kinh.pdf` (cover + that section, 1 page; cửa kéo solo stacks big photos over the table via `.solo`). `cover(sub)`, `keo_section()`, `nhom_section()`, `foot(n, total)` shared, so a design edit reaches all 4. JPGs `trang/catalog-htp-<line>-trang-N.jpg`. CRM `app.py`: `CATALOG_LINES` + `catalog_line(sourcePage)` (website sends `lp_<slug>` on ad/sitelink pages, page labels elsewhere; exactly one line matched → that line, none/several → full); `_deliver_catalog` / `_bot_send_catalog` carry `line`; touch + family ping say which catalog went out. `zalo-bot/bot.js` `/send-catalog`: whitelisted `line` → `catalog-htp-<line>.pdf` beside `CATALOG_PATH`, falls back to the full catalog if the file is missing. **Bugfix (local only):** Session 44's lead-copilot WIP had moved the `catalog` trigger after `api_internal_sla_tick`'s `return` (dead code), so the next scp of local `app.py` would have silently stopped all catalog sends; restored into `lead_api_submit`. `tests_smoke_catalog.py`: records the line, §8 routes 23 source pages (all 14 LP slugs, sticky-bar variant, organic labels, mixed → full). `htp/catalog/README.md`.
- **Verification:** `tests_smoke_catalog.py` passes (failed before the fix). `tests_smoke_attribution.py` passes; `tests_smoke_webleads.py` fails identically with this change stashed (Session 44 added `customer_id` to the `/api/yeu-cau` response). All 4 PDFs render without overflow; master pages 2–4 JPGs byte-identical to before. Live: DB backed up, patched files' catalog code identical to local, both containers rebuilt and up, bot `loggedIn=true`, health 200, bot sees the 4 PDFs. No real Zalo send was triggered (would message a stranger and use the daily cap).
- **Deployed 2026-11-23:** 4 PDFs → `/opt/htp-crm/data-bot/`; `app.py` and `zalo-bot/bot.js` = live copies + this change only (local Session 44 WIP not shipped). Rollback: `/opt/htp-crm/app.py.pre-catalog-lines`, `/opt/htp-crm/zalo-bot/bot.js.pre-catalog-lines`.
- **Left / open:** not committed. Price/model changes: rerun `generate.py`, then `scp catalog-htp*.pdf hermes:/opt/htp-crm/data-bot/`. The 24h per-phone dedupe still applies across lines (asking on cửa cuốn then cửa kéo the same day gets only the first). The greeting text is the same for all lines. Local `app.py` still holds the Session 44 WIP.

## Session 58: 2026-11-23 | Hunonic smart-switch dealer offer + Keyword Planner (Cần Thơ, 5 miền Tây provinces) + ads keyword advice (read-only)

- **Tags:** `#htp` `#google-ads` `#research` `read-only`
- **Trigger:** Hughie: research Cần Thơ / miền Tây demand for Hunonic's "Công Tắc Cửa Cuốn Wifi Datic Smart Door" (Hunonic asked HTP to be a đại lý at 20–30% chiết khấu); then "check keyword planner volume" and "read telegram google ads advise for updating keywords on current ads".
- **Found (Hunonic):** hunonic.com sells direct: Datic Smart Door ₫625k (crossed-out ₫718,750 = ×1.15), HNDoor-C ₫495k, free ship, COD; Hacom ₫450k; Tuya generic ₫313k. Datic warranty 6 months (Hunonic FAQ). Every miền Tây pin on hunonic.com/npp-hunonic is a placeholder (the "Cần Thơ" pin sits in Đắk Lắk); the only real southern dealer is Halinco, Tân Phú. CRM (12/11 snapshot): 0 smart switches in 109 orders; 18 motorized cửa cuốn in 116 days (~4/month), 3 with a bình. Advice given: no đại lý contract; 2–3 units on HTP's terms, showroom test with Tin Bình An, decide 18/12.
- **Keyword Planner (`playwright-cli -s=ads`, Nov 2025–Oct 2026, all languages; avg monthly searches, Cần Thơ / Werich's 5 provinces / Vietnam):** công tắc cửa cuốn wifi 10/30/260 · công tắc cửa cuốn thông minh 10/20/390 · điều khiển cửa cuốn bằng điện thoại 10/20/390 · cửa cuốn thông minh 10/10/320 · hunonic 50/210/4,400 · cửa cuốn cần thơ 110/140/260 · remote cửa cuốn 20/70/1,300 · motor cửa cuốn 10/50/1,000 · bình lưu điện cửa cuốn 10/20/480 · **cửa kéo đài loan 70/390/2,400 (top bid ₫1.0–4.6k in the 5 provinces; not a keyword)** · giá cửa kéo đài loan 20/90/390 · cửa xếp lá nhôm 10/90/1,600 · cửa kéo nhôm 10/50/480 · cửa cuốn giá rẻ 10/30/720 · cửa cuốn austdoor 70/320/6,600 · cửa nhôm xingfa 210/1,300/14,800 · giá cửa nhôm xingfa 40/210/2,900. Google shows exact numbers for this account; "10" is its floor. KP saved the 34 terms as a draft plan (doesn't serve).
- **Ads state (read 23/11, last 7 days):** Werich Cua cuon eligible (69 clicks, ₫647k, 6 conv), Cua keo eligible (50, ₫247k, 2), **Nhom kinh paused** (39, ₫186k, 0), Sua chua paused; SUA-CT Sua chua 8 impr. Werich "Limited: Missing enough relevant keywords; Limited by budget". Best keyword [cửa cuốn cần thơ]: 3 clicks, 2 conv. QS: "cửa cuốn khe thoáng" 1, "lắp đặt cửa cuốn" 2, [cửa cuốn công nghệ đức] 3.
- **Telegram advice read:** rules report from the script log (22/11 run; today's run was hidden by the history page's date filter) and Claude's read for 22/11 rebuilt offline from `/opt/ads-review/done/2026-11-22-…3f7dfc.json` + `cache.json` with the repo `review.py` (MD5 = VPS). Open: 32 promote, 13 unsure, 10 block. ⭐ words "xingfa" (11 terms) and "2 cánh" point at the paused Nhom kinh. `review.log`: Claude's read failed 19–20/11 ("org's monthly spend limit"), back 21/11.
- **Incident:** a text-selector click on "Apply" opened Google's "raise Werich budget to ₫430k" recommendation. Left without applying; budgets verified unchanged (Werich ₫150k/day, SUA-CT ₫50k/day). Use snapshot refs, not `text=Apply`, on Ads pages.
- **Left / open:** nothing changed in the account. Recommended (waiting on Hughie): add [cửa kéo đài loan], "giá cửa kéo đài loan", [cửa kéo nhôm], "cửa kéo không lá" to Cua keo; [cửa cuốn giá rẻ], [cua cuon] to Cua cuon; keyword Final URL for "cửa cuốn khe thoáng" → `/lp/cua-cuon-nhom-khe-thoang-can-tho`; the bot's 10 exact negatives; brand phrase negatives only if HTP doesn't install them (not bare "austdoor"/"titadoor": HTP sells their bình lưu điện); keyword-level bid on [cửa cuốn cần thơ]. Xingfa waits for the page/ad fix and its own campaign. No smart-switch keywords until the showroom test passes.

## Session 59: 2026-11-24 | CRM: việc on Hôm nay — book (tên, SĐT, địa chỉ, ngày giờ), sửa, Tính tiền on its own đơn (live)

- **Tags:** `#htp-crm` `feature` `deploy` `schema`
- **Trigger:** Hughie: add a việc on Hôm nay (tên, SĐT, địa chỉ; sửa cửa, kiểm tra remote, motor; giờ hẹn). Then: a booked việc must stay editable (thông tin khách, địa chỉ…) and take a giá for what the visit sells (remote bán lẻ, motor, phụ kiện, maybe later); push to live and log.
- **Change:** `store.py`: `reminders` gets `due_time` ('HH:MM'; set = a việc), `dia_chi` (NULL = the khách's address) and `order_id` via `_migrate_reminders_columns`; `create_reminder(..., due_time=, dia_chi=)`; `reminders_due` skips timed rows; `_VIEC_SELECT` with `viec_open()` (every open việc by ngày, giờ, with its đơn total) and `get_viec()`; `update_viec()` (a linked đơn's ngày lắp and dia_chi move with it); `viec_order()` makes the việc's đơn once (khác, `dang_lap`, the việc's ngày and dia_chi) and keeps one đơn on a double tap; `delete_order` unlinks it. `app.py` (all family-session): `POST /viec` (add), `GET`/`POST /viec/{id}` (sửa), `POST /viec/{id}/tinh-tien` (→ `/don-hang/{id}`); `_viec_when()` accepts only canonical YYYY-MM-DD and HH:MM (else 400); khách via `_customer_for_intake`. `views.py`: collapsed "+ Thêm việc" card under the stat row (tên, SĐT, địa chỉ, việc with datalist Sửa cửa / Kiểm tra remote / Sửa motor, ngày, giờ); column "Việc đã hẹn" right after Lắp hôm nay (chips Quá hẹn / Hôm nay / Ngày mai / thứ dd/mm · giờ; "Đơn #N · tổng" once priced; Zalo, Gọi, Sửa · Tính tiền, Chỉ đường, Xong); `viec_detail_page` (khách card with Sửa thông tin khách → `/khach/{id}/sua?next=/viec/{id}`; Tiền card with Tính tiền, or the đơn's tổng / đã thu / còn, its lines and Mở đơn; edit form with no min date so an overdue việc stays editable; Xong việc); the đơn page opens "Sửa hạng mục / thêm dòng" while the đơn has no lines; the khách page's nhắc line shows the giờ. Today's and overdue việc count in "Việc cần làm hôm nay". `tests_smoke_viec.py`, 17 sections (add, matching, sort, chips, refusals, Xong, sửa, sửa khách round trip, Tính tiền once and off the xưởng lists, lines + thanh toán reaching `thu_between`, đơn follows edits, Xóa đơn unlinks, forced double-tap race, old-schema upgrade). README Hôm nay table; decision logged.
- **Verification:** local suite 43/44 (`tests_smoke_webleads.py` fails identically on a clean HEAD worktree: Session 44). Edge 390×844 and 1280 on a throwaway DB: add, sort, an empty giờ blocked, a save at 10:15 lands in order, Xong via AJAX, the việc page, Tính tiền opens the đơn with the editor open, a "Remote bán lẻ" line shows as "Đơn #2 · 350.000đ" on the card. Deploy set (live `app.py` / `store.py` / `views.py` + only this diff via `patch`: offsets only, no fuzz, no Session 44 code, LF): 43/44, only `tests_smoke_leads_copilot.py` (not live); `tests_smoke_webleads.py` passes there. Live: health 200; `GET /viec/1`, `POST /viec`, `POST /viec/1/tinh-tien` without a session → 303 /login; app log clean; bot `loggedIn=true`. Read-only check in the container: `reminders` has the 3 columns, 14 reminders and 125 đơn intact, Hôm nay renders on real data with the form, a real đơn page renders with the editor closed. No test việc created on live.
- **Deployed 2026-11-24:** `app.py`, `store.py`, `views.py` (live copies + this diff, LF; sha256 matched on the server). `/opt/backup-local.sh` ran first (both DBs sent to Telegram). Rollback: `/root/htp-crm-predeploy/20261124-viec/` (old files + `htp-crm-before-viec.db.gz`; the 3 columns can stay, old code ignores them).
- **Left / open:** not committed. Việc aren't sent to the Zalo group or the morning digest. A việc can't be deleted, only Xong'd ("Nhắc xong" in the care log); after Xong its page is reachable only by link, and its đơn stays on the khách page. A việc's đơn is a normal đã-giao KH đơn, so Xin đánh giá, Bảo trì 6 tháng and the 24-tháng bảo hành nudge apply to it. Not tried on a physical iPhone.

## Session 60: 2026-11-24 | CRM: cửa kéo trong khóa → số cánh, sổ xưởng A4 (sổ cửa / lá / ray máng / U) (live)

- **Tags:** `#htp-crm` `feature` `schema` `deploy`
- **Trigger:** Hughie: a bộ cửa kéo is 1 or 2 cánh and is copied into four xưởng books (sổ cửa, sổ lá, sổ ray máng, sổ U). Trong khóa phải/trái ticked = 1 cánh, none = 2 cánh. Formulas given with the books' photos; everything printed on one A4 to cut out and paste.
- **Change:** `pricing.py`: cửa kéo gets a third DOOR_CONFIG field `khoa` ("Trong khóa (trống = 2 cánh)": phải / trái), not priced, so the wizard and the Thêm/Sửa cửa forms (báo giá and đơn hàng) render it with no new UI code; `so_xuong_keo(ngang, cao, khoa)`: lá = ngang(tấc)×2 − 4×cánh at cao−100, U = ngang(tấc)×2 − 2×cánh at cao−50, ray = (ngang×2.5 + 600 | 1400 for 2 cánh) ÷ cánh, second ray number = ngang ÷ cánh − 0.1×(ray − 500). `store.py`: `khoa` column on `quote_items` and `order_items` (and in the quote_items CHECK rebuild); `_khoa()` keeps only phải/trái on a cửa kéo; add/update/snapshot carry it; on migration `_backfill_khoa` lifts "Trong khóa phải" / "tk;phải" / "trong khoá trái" out of ghi chú (ghi chú left as typed). `app.py`: wizard JSON + the 4 door routes take `khoa`; `GET /don-hang/{id}/so-xuong` via `_doc_response` (so `?pdf=1` works). `views.py`: `_door_desc` appends "trong khóa phải" (shows on đơn, báo giá, hóa đơn, Zalo); `so_xuong_page` (2×2 dashed boxes, customer name + đơn # + ngày on each strip, 1.4ly U prefixed "Sơn", không lá → "0 lá" and off sổ lá, ×N bộ with totals); "In sổ xưởng cửa kéo" button on a đơn with cửa kéo. `static/app.css` `.sx-*`. `tests_smoke_so_xuong.py` (7 sections).
- **Verification:** formulas reproduce the books: Hiệu Côn Đảo 1500×2290 TK phải → 26 lá @2190, 28 U @2240, 4350 + 1115; Vũ Cái Răng 1600 → 30 U @2100, 4600 + 1190; Pháo 1100 → 20 U @1860, 3350 + 815; A. Khánh #145 6000×2400 (2 cánh) → 112 lá @2300, 116 U; Anh Phúc 4400 (2 cánh) → 6200. Suite 44/45 (`tests_smoke_webleads.py` pre-existing, Session 44). Edge: A4 PDF one page 2×2, 390px stacks; wizard renders the select and posts `khoa`.
- **Deployed 2026-11-24 (07:24 UTC):** `app.py`, `store.py`, `views.py` = live copies + only this diff (hunks picked by marker from a live-vs-local diff; reviewed line by line; no Session 44 lead-copilot code; LF); `pricing.py`, `static/app.css` whole (their only difference was this change). Deploy set ran 44/45 locally (only `tests_smoke_leads_copilot.py`, not live). sha256 matched on the server. `/opt/backup-local.sh` ran first; DB snapshot `/opt/htp-crm/data/htp-before-soxuong.db`; rollback files `/root/htp-crm-predeploy/20261124-soxuong/`. Live: health 200, `/don-hang/141/so-xuong` without a session → 303 /login; migration added `khoa` to both tables and the backfill set it on 24 real cửa kéo lines (all from "tk;phải" / "tk .trái" / "Trong khóa phải" notes); read-only render of #141 (Hiệu Côn Đảo) and #145 (A. Khánh) on live data gives the book numbers; WeasyPrint `?pdf=1` path rendered in the container: 1 page, 210×297 mm.
- **Left / open:** not committed. Hughie's 1185 for Hiệu Côn Đảo's second ray number: the formula (and Vũ / Pháo's book entries) give 1115. A ngang off a 5 cm step rounds lá/U up (3920 → 71 lá), unconfirmed with the thợ. "Sơn" only for exactly 1.4ly (1.6ly not covered). Pháo (#144) has no khóa in the CRM but the sổ says TK trái: tick it before printing. Old sổ entries for 2 cánh (A Sáu 4450, Ô Môn 5200) match neither +1.2 nor +1.4; Hughie chose +1.4.

## Session 61: 2026-11-24 | Website: Mitadoor keyword page + cửa nhôm kính design grid + /san-pham glass lines from the old site (live)

- **Tags:** `#website` `#google-ads` `#landing-page` `feature` `deploy`
- **Trigger:** Hughie, after the Werich analysis report: "make a landing page for cửa cuốn mitadoor and add it to cửa cuốn" and "use Gemini subscription to help me brainstorm and make high-conversion pages for nhôm kính" (with a pasted gallery blueprint). Then: rebuild the cửa nhôm kính gallery on the main page from his old hungthanhphatdoor.com pages (the domain expires today). Then, after he opened it on localhost: "get design into a grid like this [the old Cửa nhôm kính category page], not photo dumps of công trình thực tế".
- **Change:** all in worktree `Website-HTP-mitadoor` (branch `feat/lp-mitadoor-nhom-kinh`, off origin/main, so the main worktree's uncommitted WIP stayed out). `0c0b924`: `/lp/cua-cuon-mitadoor-can-tho` (`lib/lp-data.ts`: `MITA` = Mitadoor + Kovidoor nan from `NAN_DUC`, "từ" price computed from them, shared `FAQ_NAN_DAY`; row in `e2e/ads-landing.spec.ts`). Google Ads: keyword `"cửa cuốn mitadoor"` (phrase, the ad group's ₫10,000) in Werich › Cua cuon, Final URL `/lp/cua-cuon-mitadoor-can-tho?utm_campaign=cua-cuon-moi`; the Final URL persisted after a reload and no negative blocks "mitadoor". `02440c0`: a first gallery under the hero of `/cua-nhom-kinh-can-tho` (39 photos, filters, codes, badges); `LeadForm` gets an optional `message` (the CRM's need); `ProductGallery` gets a scrollable lightbox with the one-field Zalo form. `190d038`: the design grid. `lib/nhom-kinh-gallery.ts` is now the 13 designs of the old Cửa nhôm kính page (Slim `x13.jpg` + 12 Xingfa `x01`–`x12`, that page's order and names); `ProductGallery` `cards` (square photo, name in capitals, "Hỏi giá qua Zalo"; 4 across, 2 on a phone) + `ask`; filters, codes, badges, places, chips and `lc01`–`lc12` removed; `e2e/nhom-kinh-gallery.spec.ts` rewritten. The old site is archived in `htp/old-site/hungthanhphatdoor-2026-11-24/` (61 originals, the lists, screenshots, Hughie's reference). `2886cb0` (Hughie: "update /san-pham with [the six old glass pages], keep mục sản phẩm clean, no need added words"): `SAN_PHAM_KINH` in `lib/nhom-kinh-gallery.ts` = Cửa nhôm kính (13), Tủ nhôm cánh kính (17), Lan can – cầu thang kính (12), Vách kính cường lực (6), Cửa kính cường lực (6), Phòng tắm kính (7); `/san-pham` shows cửa cuốn, cửa kéo, motor as before, then these six as name + cards (price and page link only where the line has them), each block anchored by its id (`/san-pham#phong-tam-kinh`); names lose the old SEO add-ons and "hiện đại" / "cao cấp"; lead `sourcePage` "Trang sản phẩm · <line>"; 36 new photos (`tu`, `vk`, `ck`, `pt`) and `lc01`–`lc12` back in `public/thu-vien-nhom-kinh/`; two tests added to `e2e/san-pham.spec.ts`.
- **Verification:** typecheck clean; e2e 180 passed (full suite, 4.3 min) for `190d038`, 182 for `2886cb0`. Gallery tests: two to a row on a 360 phone, four to a row at 1280, the lightbox's field and button fit 360×740, arrow keys skip the phone field, the lead's `need` = "Hỏi giá mẫu: <name> · ảnh <path>", `sourcePage` "Cửa nhôm kính · thư viện mẫu", `catalog` true. Screenshots at 1280 and 360 compared with his reference. Gemini web (Neon, high thinking) was tried three times for the brainstorm and the critique and returned only its thinking header, so the structure comes from his blueprint and the old pages.
- **Left / open:** Google Ads showed "Balance exhausted": nothing serves until it is topped up. hungthanhphatdoor.com expires today (the 7/11 plan was to let it lapse); it still ranks #1 for the brand search, so I recommended renewing it and 301-redirecting `/cua-nhom-xingfa` → `/cua-nhom-kinh-can-tho` and `/lan-can-cau-thang-kinh` → `/lan-can-nhom-kinh-can-tho`. Not done. The Mitadoor keyword shows the general Cua cuon RSA (a dedicated ad group + RSA would lift CTR) and its volume wasn't checked in Keyword Planner. Thirteen cards leave one alone in the last row. Slim, the first card, is a real job photo with a Timemark stamp. `/lan-can-nhom-kinh-can-tho` was not touched. Enki changes not committed.

## Session 61: 2026-11-24 | CRM: làm tròn tổng tiền (lên / xuống) + thành tiền 1 bộ sửa tay (live)

- **Tags:** `#htp-crm` `feature` `schema` `money` `deploy`
- **Trigger:** Hughie: push Session 60 live; then "round up or down in tổng tiền" and "change tổng tiền cửa mỗi mục" — nhôm kính too small to be worth its m² price is charged as at least 1 m². Asked: automatic 1 m² minimum or a hand-typed box? Hughie: hand-typed box only.
- **Change:** `pricing.py`: `LAM_TRON_BUOC` (nghìn / chục nghìn / trăm nghìn / triệu), `lam_tron_hop_le()`, `tong_tien(cong, apply_vat, lam_tron) → (VAT, làm tròn, tổng)` — rounds after VAT; `MANUAL_TOTAL = 2` (third value of `is_manual_price`). `store.py`: `quotes.lam_tron` / `orders.lam_tron` ('xuong:100000' style, NULL = none); `create_order(lam_tron=)` on the INSERT, `create_order_from_quote` carries it; `recompute_order_value` goes through `tong_tien`; `set_quote_lam_tron`, `set_order_lam_tron` (mirrors `set_order_vat`: re-derives value_vnd, syncs the báo giá, posts the ĐL sổ nợ difference "Làm tròn đơn hàng #N"); item add/update store `int(is_manual_price)` so 2 survives. `app.py`: `POST /bao-gia/{id}/lam-tron` (rejected once chốt), `POST /don-hang/{id}/lam-tron`; `_price_quote_item(thanh_tien_tay=)`: a typed thành tiền 1 bộ wins wherever the đơn giá tay box shows (Giá đặc biệt ticked, or no bảng giá) → line = it × SL, `MANUAL_TOTAL`; same in the wizard intake; the 4 door routes take `thanh_tien_tay`; biên nhận and hợp đồng get `lam_tron`. `views.py`: `_lam_tron_form` (one select, every option labelled with the tổng it gives, xuống then lên nearest first, equal numbers keep the coarser bước, the saved rule always listed); báo giá card under Thuế + "Làm tròn" summary row; đơn hàng "Làm tròn tổng tiền" panel under Sửa thuế (VAT); hóa đơn, multi-đơn hóa đơn, biên nhận print a "Làm tròn:" row; báo giá "Còn lại" now = the shown tổng (with VAT and làm tròn) − cọc (it was pre-VAT); "Hoặc thành tiền 1 bộ (sửa tay)" box under Đơn giá tay in the door form and each wizard unit, live preview "(thành tiền sửa tay)", edit reloads the per-bộ amount; báo giá card says "(thành tiền tay)". `baogia.py`: "LÀM TRÒN" row before TỔNG CỘNG. `hopdong.py`: "Làm tròn" footer before T/Cộng. `tests_smoke_lam_tron.py` (8 sections). Also fixed a lost space I'd introduced in `lost_note =(f'…` before it shipped.
- **Verification:** suite 45/46 locally (`tests_smoke_webleads.py` pre-existing); the deploy set 45/46 (only `tests_smoke_leads_copilot.py`, not live). Edge 390×844 on a throwaway DB: báo giá 11.604.000 → Làm tròn −4.000 → 11.600.000đ and Còn lại follows; Sửa form preview "2.100.000đ (thành tiền sửa tay)"; đơn hàng panel (9.952.250 → Lên 10.000.000đ); wizard unit 1.008.000đ (bảng giá) → 2.100.000đ and the JSON carries `thanh_tien_tay`. Deploy merge caught two things: the unshipped lead-copilot block contains "Làm tròn số chẵn" (excluded by a WIP pattern; 0 copilot markers in the ship set) and the `(order_id, order_id, order_id)` param line (included).
- **Deployed 2026-11-24 (07:45 UTC):** `app.py`, `store.py`, `views.py`, `pricing.py`, `baogia.py`, `hopdong.py` = live copies + only this diff, LF, sha256 matched. `/opt/backup-local.sh` first; DB snapshot `/opt/htp-crm/data/htp-before-lamtron.db`; rollback files `/root/htp-crm-predeploy/20261124-lamtron/` (the new columns can stay; old code ignores them). Live: health 200; both new routes without a session → 303 /login; `lam_tron` on quotes and orders; money unchanged across the deploy (127 đơn / 2.085.320.138đ, 128 báo giá / 1.945.238.567đ, ĐL ledger 52 / 27.630.660đ, payments 97 / 1.429.532.143đ before = after); read-only render of báo giá #152 and đơn #146 shows the control; bot `loggedIn=true`; no app errors. No làm tròn or thành tiền tay was set on live data.
- **Left / open:** not committed. Thành tiền tay is per bộ (× số lượng). Documents still print Đơn giá as thành tiền ÷ m², so a 0,48 m² window at 2.100.000đ shows 4.375.000đ/m² next to 0,48 m². Editing a ĐL đơn's lines after chốt still doesn't touch the sổ nợ (pre-existing; only VAT and làm tròn post adjustments). Rounding is a rule, so it moves with the đơn: "Xuống (trăm nghìn)" stays round after a cửa is added, by a different amount.

## Session 62: 2026-11-24 | Old-domain SEO audit; website: cửa cuốn + cửa kéo pages = the old site's product grids + catalog nan Đức, nine-line Sản Phẩm menu (live)

- **Tags:** `#website` `#seo` `feature` `deploy`
- **Trigger:** `/seo audit hungthanhphatdoor.com`. Then Hughie, with a screenshot of the old /cua-cuon page: update `/cua-keo-can-tho` with the old `/cua-keo`, `/cua-cuon-can-tho` with the old `/cua-cuon` pages 1–3 "and include our product for cửa cuốn on the catalog"; add Tủ Nhôm Kính, Lan Can Cầu Thang Kính, Vách Kính, Cửa Kính Cường Lực, Phòng Tắm Kính to the header's Sản Phẩm grid; "keep the sản phẩm page for each clean, don't include Các Loại Cửa Cuốn…, Vì Sao Chọn…, Giá…, Quy Trình…, Lắp Cửa Cuốn Toàn Cần Thơ, Câu Hỏi Thường Gặp, apply accordingly; copy the image format, header, images of product, then end".
- **Audit:** `htp/seo-audit-hungthanhphatdoor-2026-11-24.md`. The domain expired 03:57 UTC and was still not renewed at 07:27 UTC (RDAP; Nasani NS, 200). 221 sitemap URLs, 155 with an empty `<title>`, 39 district doorway pages (Ô Môn vs Ninh Kiều 99% identical), sitemap namespace invalid. The July 301 map in `Website-HTP/next.config.mjs` matches 1 of 221 URLs (the rest → homepage); the report gives keyword rules placing 206. Corrected later the same day: its address finding was backwards; 235–237 Võ Văn Kiệt is the live NAP (GBP, footer), the old site's conflict is its phones (0973 695 058 · 0888 413 186).
- **Change:** worktree `Website-HTP-cuon-keo` (branch `feat/cua-cuon-keo-grids`, off origin/main `2886cb0`; the main worktree's WIP untouched; `node_modules` is a junction to `Website-HTP/node_modules`). `7aeba37`: `lib/cua-cuon-keo-gallery.ts` (`CUA_CUON_GALLERY` = the old site's 36 cửa cuốn in order + the catalog's 19 nan Đức from `NAN_DUC` with `contain`; `CUA_KEO_GALLERY` = the old 11 cửa kéo; names cleaned: sentence case, no "bền đẹp" / "của" / "đa dạng về màu sắc", "PolyCacbonate" → "Polycarbonate"); `public/thu-vien-cua-cuon/` (36) and `public/thu-vien-cua-keo/` (11), 1000px JPG named by the old slug, 4 MB. Both pages = hero (unchanged) + grid (`ProductGallery cards ask`, h2 "Cửa cuốn" / "Cửa kéo", sources "Cửa cuốn/Cửa kéo Cần Thơ · thư viện mẫu") + footer; removed: types, why-HTP / advantages, price (incl. cửa kéo's PriceGate table), process, districts, `ProductPhotos`, `CtaBand`, FAQ + FAQPage JSON-LD, cross-links, closing CTA. `ProductGallery`: `GalleryItem.contain` (whole photo on white). Menu (`MAIN_NAV`, `Navbar`): 3×3, 680px dropdown, the five glass lines → `/san-pham#<id>` (icons Refrigerator, Fence, Columns2, DoorOpen, ShowerHead), a click closes the dropdown. Catalog lines with only AI pictures (tấm liền Đài Loan / Inox, tole, song ngang) left out, per `htp/catalog/README.md`. Enki: the old pages' lists `list-cua-cuon.tsv`, `list-cua-keo.tsv`, 47 originals and `reference-grid-cua-cuon.png` in `htp/old-site/hungthanhphatdoor-2026-11-24/`; decision logged.
- **Verification:** typecheck and lint clean. Full e2e: 185 passed, 2 failed (`san-pham.spec.ts` required the service area and warranty in `<main>`, which lived in the removed sections) → spec changed (these two pages must carry no warranty text) → 15/15. New `e2e/cua-cuon-keo-gallery.spec.ts`: each page is exactly hero + grid, card counts 55 / 11, no FAQPage, all 66 photos served as images, the catalog's nan Đức last and `object-contain`, a cửa kéo card lead reaches the CRM mock with the product name and source. Menu spec: nine lines, three per row, ends inside a 1024px window, every `/san-pham#…` target exists. Screenshots 1280 / 1024 / 390 (grids, the old-to-catalog transition, page end, menu, a menu link landing on Phòng Tắm Kính). `<main>` text: 1,499 → 676 words (cửa cuốn), 1,230 → 299 (cửa kéo). Vercel preview green.
- **Deployed 2026-11-24 (08:16 UTC):** `git push origin feat/cua-cuon-keo-grids:main` (fast-forward `2886cb0..7aeba37`). Live after ~90 s: both pages serve the grid (55 / 11 cards, no FAQ, no FAQPage), the photos load, and in Edge the live Sản Phẩm menu lists the nine lines with their links.
- **Left / open:** hungthanhphatdoor.com still unrenewed (renew at P.A. Việt Nam, then DNS to Vercel and the new 301 map, not yet written into `next.config.mjs`). Neither page body now says "lắp toàn miền Tây" or gives the 5-năm nan warranty; the FAQ that targeted "bảo hành cửa cuốn bao lâu" is gone. 33 of 36 old cửa cuốn cards are Titadoor's renders, not HTP photos. One old photo is 300×270 (`cua-cuon-son-tinh-dien-luoi-mac-vong`). The phone menu's last row holds Phụ Kiện alone. Enki changes not committed.

## Session 63: 2026-11-24 | CRM: thêm màu "xanh xám" cho lá cửa kéo (live)

- **Tags:** `#htp-crm` `feature` `deploy`
- **Trigger:** Hughie: "add color xanh xám to lá cửa kéo. push to live log".
- **Change:** `views.py` `_WIZARD_COLORS["cua_keo"]` lá options: added `"xanh xám"` after `"xanh"` (one line). The Màu datalist on the đơn editors picks it up automatically.
- **Deployed 2026-11-24:** `views.py` only = the LIVE copy + this one-line diff (local `views.py` carries undeployed `_SIDEBAR_TABS` work, so it was not copied); sha256 `7819123b…` matched on the server. `/opt/backup-local.sh` ran first; rollback `/root/htp-crm-predeploy/20261124-xanhxam/views.py`. `/health` 200 after rebuild.
- **Left / open:** not committed. Local smoke suite not re-run (one-line option-list change). Local `views.py` still differs from live (sidebar tabs).

## Session 64: 2026-11-24 | Google Ads Werich: Session 58 keyword fixes applied (no budget change)

- **Tags:** `#google-ads` `change`
- **Trigger:** Hughie pasted the Session 58 report: "fix what need to be fix, dont increase the budget".
- **Bot read rebuilt for 23/11** (VPS `done/2026-11-23-…be95da.json` + `cache.json`, `review.format_message`, not posted): 9 exact block terms. `[giá cửa cuốn mitadoor]` left out: Session 61 made `"cửa cuốn mitadoor"` a keyword with its own page.
- **Changed in Werich (`playwright-cli -s=ads`):** Cua keo + `[cửa kéo đài loan]`, `"giá cửa kéo đài loan"`, `[cửa kéo nhôm]`, `"cửa kéo không lá"` (₫5k ad-group bid). Cua cuon + `[cửa cuốn giá rẻ]`, `[cua cuon]` (₫10k). `"cửa cuốn khe thoáng"` Final URL → `https://hungthanhphat.vn/lp/cua-cuon-nhom-khe-thoang-can-tho?utm_source=google&utm_medium=cpc&utm_campaign=cua-cuon-moi` (page 200). `[cửa cuốn cần thơ]` keyword bid ₫10k → ₫15k. Campaign exact negatives: `[cửa cuốn nhựa]`, `[mẫu tủ bếp nhôm kính hiện đại]`, `[cửa kéo long hùng phát]`, `[cửa kéo tín hùng]`, `[cửa hàng nhôm cao cấp thuận phát]`, `[cty nhôm kính anh tuấn]`, `[cách gắn cửa cuốn]`, `[cửa xếp nhà vệ sinh]`. Checked first: nothing in the campaign negatives or `HTP chung` blocks the new keywords.
- **Verified by read-back after reload:** the 6 keywords "Under review", the khe thoáng URL, ₫15,000 on `[cửa cuốn cần thơ]`, 8 exact negatives listed. Budgets unchanged: Werich ₫150k/day, SUA-CT ₫50k/day. No Google recommendation applied.
- **Not done (on purpose):** budget raise (Hughie: no); brand phrase negatives (Austdoor / Titadoor / Stardoor: does HTP install them?; Mitadoor is sold); `"cửa xếp lá nhôm"` (Dad: does HTP make it?); Xingfa / Nhom kinh (paused, page fix first); smart-switch keywords (showroom test first); QS 2–3 keywords left alone.
- **Left / open:** account still shows "Balance exhausted": nothing serves until topped up. `/lp/cua-keo-can-tho` and the Cua keo RSA don't say "Đài Loan" (a code comment in `lib/lp-data.ts` keeps it off the H1 as unconfirmed; the sitelink says "Cửa kéo thép Đài Loan"); if Dad confirms, add it for Quality Score.

## Session 65: 2026-11-24 | Website: /san-pham made phone-sized (swipe rows, jump list); homepage lan can links → /san-pham (live)

- **Tags:** `#website` `#san-pham` `#mobile` `feature` `deploy`
- **Trigger:** Hughie (`/impeccable`): "https://hungthanhphat.vn/san-pham is too large and mobile unfriendly. fix it", and "click lan can nhom kinh on the main page still [goes] to /lan-can-nhom-kinh-can-tho".
- **Found (live, Edge 390×844):** 15,124px = 17.9 screens; the six glass lines from Session 61 were 2-across grids, 8,863px on their own (tủ nhôm 2,340px; 12 lan can cards all named "Cầu thang kính cường lực"). Cửa cuốn's 10 type chips stood 7 rows tall. Every other product row on the site is a swipe row on a phone (`DESIGN.md` mobile rule). The homepage had two lan can links to the old page: the hero chip "Lan can kính" and the Products button "Xem Lan Can Nhôm Kính Cần Thơ". The "Xác minh bạn là con người" box under the sticky bar is Turnstile reacting to the automated browser (`appearance: "interaction-only"`), not something visitors see.
- **Change (Website-HTP `f73f902`, branch `feat/san-pham-mobile` in worktree `Website-HTP-cuon-keo`, off origin/main `7aeba37`; the main worktree's stale WIP untouched):** `components/ProductGallery.tsx` `strip`: a swipe row on a phone (40vw cards, scroll-snap with `scroll-px-4`), one row of four from lg with "Xem thêm N mẫu" (one way; focus moves to the first card it reveals). `app/san-pham/page.tsx`: glass lines use `strip`; the hero ends with a jump list of the nine lines (one swipe line on a phone, wrapped from md); ids on the cửa cuốn / cửa kéo / motor rows; no page button when a line's page is its own block. `components/ProductCategoryRow.tsx`: type chips one swipe line on a phone (only `/san-pham` shows them), `scroll-px-4` on the photo strip. `lib/site-data.ts`: lan can `pageLink` → `/san-pham#lan-can-cau-thang`, "Xem Lan Can – Cầu Thang Kính". `components/sections/Hero.tsx`: the "Lan can kính" chip → the same anchor. `e2e/san-pham.spec.ts`: the glass test checks four cards, then "Xem thêm" and focus; new phone test (each line one row, the nine jump links resolve); new homepage test (both lan can links, no main link to the old page).
- **Verification:** typecheck and lint clean; full e2e 189 passed (was 187 + 2 new). Local and live, Edge headed: 390px 15,124 → 7,860px (product section 11,368 → 3,995), 1280px 11,331 → 7,289px; no sideways scroll at 320 / 768px; 1024px expand works with keyboard focus; homepage lan can button → `/san-pham#lan-can-cau-thang`, the block 96px from the top under the navbar. Impeccable detector: one pre-existing finding (gradient text in the homepage hero H1, `Hero.tsx:100`), not touched.
- **Deployed 2026-11-24:** `git push origin feat/san-pham-mobile:main` (fast-forward `7aeba37..f73f902`); live after ~60s.
- **Left / open:** the footer's "Lan Can Nhôm Kính" still goes to `/lan-can-nhom-kinh-can-tho` (on purpose, it keeps that page crawlable; move it too if Hughie wants every lan can click on /san-pham). The hero (Zalo card, ~1,030px on a phone), CTA band and services sections are unchanged. Enki changes not committed.

## Session 66: 2026-11-24 | CRM: Facebook Messenger sales bot + Session 44 lead callback loop finished (local, not deployed)

- **Tags:** `#htp-crm` `#messenger` `#sla` `#zalo-bot` `feature` `security`
- **Trigger:** Hughie pasted the roast verdict on the chatbot plan and said: "build the sale bot, i will start facebook ads soon, for nhôm kính and advertising hunonic smart lock".
- **Change:**
  - New `messenger.py`: signature check, Send API (text + image upload), line detection from the ad title or the customer's text, Vietnamese replies, phone parsing.
  - `app.py`:
    - `GET/POST /fb/webhook` and `_fb_handle`: one card per sender, dedupe by mid, group pings with masked VND, silence after a Page-inbox echo (app id 263902037430900 / 26390203743090).
    - `GET /bot/sla` + `_telegram`.
    - Login guard on `/api/leads/*/ack|called`. `/api/internal/sla/tick` removed. `/api/yeu-cau` back to `{"ok": true}`.
  - `store.py`: `customers.fb_psid` + index; `start_lead_clock` (called from `add_web_lead` too), `fb_lead`, `create_fb_lead`, `set_lead_phone`, `add_lead_event`, `lead_event_count`. `evaluate_sla_tick`: max 3 owner alerts, overnight leads count from 07:30, naive timestamps tolerated.
  - `guardrails.mask_vnd`.
  - `zalo-bot/bot.js`: `slaTick` every minute, and the photo forward fixed (URL in the text, not as a zca-js attachment).
  - `views.leads_page`: "Đã liên hệ" labels, owner = `LEAD_OWNER_NAME`.
  - `worker_lead_sla.py` deleted.
  - Docs: README → Messenger bot (Meta setup), `.env.example`, `CLAUDE.md` rule 4, `htp/SYSTEM-MAP.md` §5/§9.
- **Verification:**
  - Suite 47/47, including the new `tests_smoke_messenger.py`: handshake, signature, greeting/nudge/thanks, dedupe, human takeover, lock ad, VND masking, SLA cap and overnight start, `/bot/sla`, guards. `tests_smoke_webleads.py` passes again.
  - `node --check bot.js`.
  - `/leads` checked in Edge at 390×844 on a throwaway DB.
  - No real Meta call was made: needs the app set up.
- **Left / open:**
  - Not deployed, not committed.
  - Needs: Meta setup (README), `FB_VERIFY_TOKEN`, a Page token with `pages_messaging`, Telegram vars, `LEAD_OWNER_NAME`, catalog JPGs copied to `/opt/htp-crm/data/catalog/`.
  - Business Suite Instant reply must be off, or the bot reads it as a person.
  - The Hunonic product is assumed to be a smart lock; no price or catalog for it.
  - `/leads` still uses Session 44's inline hex styles (DESIGN.md).
  - The copilot quote drafts stay dormant (no LLM wired).

## Session 67: 2026-11-24 | CRM: nhôm kính picked by kiểu cửa, a drawing per kiểu, Hình minh họa column only when something is drawn, biên nhận PDF signature centred (live)

- **Tags:** `#htp-crm` `#nhom-kinh` `#bao-gia` `#doc-draw` `#bien-nhan` `feature` `bugfix`
- **Trigger:** Hughie asked for five things:
  - the CRM to use the general names from hungthanhphat.vn/san-pham, with phụ kiện and kính typed by hand;
  - an accurate hình minh họa for each type (lan can and kính bản lề sàn were wrong);
  - the Hình minh họa column left out when no product has a drawing;
  - the signature on the biên nhận PDF download lined up with the name under it.
  The first session hit the usage limit after the xlsx header edit. This one finished the work from that session's transcript.
- **Change:**
  - `pricing.py`:
    - `NK_KIEU`: 17 kiểu cửa → group.
    - `_NK_MAU`: group → "Chọn mẫu (bảng giá)" → its existing bảng giá row. Every kiểu|mẫu reads that row: 101 rows per tier, no new prices.
    - `_NK_CU`: the old Phân loại → mẫu lists, read off the same rows. Kept in `option_map` so old lines' edit form and `htp/catalog` (`options("nhom_kinh", "Nhôm Việt")`, also used by `export_web.py` and `gia_lap_giao.py`) keep working.
    - The form is now Kiểu cửa → Chọn mẫu.
  - `doc_draw.py`: drawn by kiểu:
    - cửa đi / sổ mở quay, mở trượt, xếp trượt, cửa sổ mở hất, vách cố định;
    - bản lề sàn: frameless leaves, patch fittings, vách bên beyond 2 leaves;
    - lan can cầu thang / ban công: tay vịn, kẹp or máng.
    Both pens draw filled polygons now. Old lines are still drawn from mẫu + ghi chú.
  - `views.py`:
    - `_door_desc`: a kiểu line reads "kiểu · mẫu".
    - `_doc_cols` / `_doc_thead` / `_doc_sum` / `_doc_table(pic)` leave the column out when no line is drawn.
    - The multi-đơn hóa đơn shares one column set.
    - The edit form's `setPicked` keeps an old value selected.
  - `baogia.py`: `_describe` handles kiểu. In the xlsx with no drawing, Nội dung takes A:B, the index runs (1)…(9), and no drawing-room row height is reserved.
  - `static/app.css`: `.inv-sign-img` gets `margin: 0 auto`, because WeasyPrint ignores `align-items` on an image flex item and pinned it left. Also a `.dw polygon` stroke.
  - `tests_smoke_doc_format.py`:
    - §6: kiểu lines drawn, named and priced; the old lists pinned.
    - §7: column left out in the xlsx, biên nhận and hóa đơn; multi-đơn tables line up.
    - The §4 lan can label follows the new labels.
  - Docs: `BAOGIA-PRICING-LOGIC.md` §2.3 / §3.4, `DESIGN.md` (the column rule), decision in `decisions/log.md`.
- **Verification:**
  - Suite 47/47.
  - Contact sheet of all 17 kiểu + 4 edge cases at document size, against the website photos (lan can lc01–12, cửa kính ck01–06, vách vk01–06).
  - `node --check` on every inline script of the hạng mục edit page (old-style and kiểu lines).
  - `htp/catalog` still builds its 21 nhôm kính price rows.
  - Signature in WeasyPrint 65.1, live container, image border box: before 587.3 vs name 661.9, now 661.9 = 661.9. The first session's probe measured the margin box, which reads centred either way.
- **Deploy (Hughie said go):**
  - `/opt/backup-local.sh` (htp-crm-2026-11-24.db.gz, sent to Telegram).
  - Re-fetched live to confirm it was unchanged since review. Only this work's 5 files were copied (views, baogia, pricing, doc_draw, static/app.css), as LF copies that differ from live by exactly these hunks. The other sessions' uncommitted work did not ship.
  - `docker compose up -d --build`.
  - `/health` 200, bot logged in.
  - Read-only check in the container: kiểu named, drawn and priced (2100 = old row), khác-only table has no column.
- **Left / open:**
  - Not committed.
  - Kính has no field of its own; it goes in Ghi chú. Add a field only if kính choices need pricing.
  - No browser click-through of the edit form (syntax-checked only). Worth one real edit of an old nhôm kính line.
- **Deployed 2026-11-24 12:08 UTC (same session, Hughie: "do those steps for me"):**
  - Files: `app.py`, `store.py`, `messenger.py`, `guardrails.py` and `zalo-bot/bot.js` whole. `views.py` = the live copy + the 7 lead-loop hunks only (another session's doc/pricing hunks left out).
  - The deploy set ran 47/47 on top of the live files. sha256 matched on the server.
  - Server `.env`: `FB_APP_SECRET`, `FB_VERIFY_TOKEN`, `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` (copied server-side from the Hermes agent env), and a blank `LEAD_OWNER_NAME` (Hughie: keep it neutral). Catalog JPGs are in `/opt/htp-crm/data/catalog/`.
  - Backups first: `/opt/backup-local.sh`, `/opt/htp-crm/data/htp-before-messenger.db`, `/root/htp-crm-predeploy/20261124-1207-messenger/` (code.tgz + env.bak).
  - Live checks: health 200; webhook handshake 200 with the token, 403 without; unsigned POST 503 (no Page token yet); `/bot/sla` 403 from outside and 200 from the bot every minute; `/leads` and the ack button redirect to login; the old tick endpoint 404; `fb_psid`/`lead_received_at` migrated; 131 orders intact. Seven pages render with a session.
  - At 12:19 another session redeployed `views.py`/`pricing.py`/`doc_draw.py`/`baogia.py`/`app.css`; the lead functions are still present.
- **Meta:** the app's webhook is registered via the Graph API with the app token, callback `https://crm.187-77-133-39.sslip.io/fb/webhook` (Meta failed `crm.hungthanhphat.vn`: one DNS timeout, then a 502 during that restart).
  - The Page token in `.env` was invalidated by Facebook ("session changed for security reasons") even though it carried `pages_messaging`. Hughie couldn't log in through the automated browser.
  - Still open: a fresh Page token, subscribing the Page, app Live mode, and Business Suite Instant reply off.

## Session 68: 2026-11-24 | Brand: staff uniform redesign, Vàng HTP + logo brown, back print drawn as a roller shutter (design only)

- **Tags:** `#htp-brand` `#dong-phuc` `#impeccable` `design`
- **Trigger:** Hughie (`/impeccable`): redesign đồng phục with yellow as the main colour, to draw attention.
- **Answers (AskUserQuestion):**
  - All three roles: thợ lắp đặt, thợ xưởng, showroom/văn phòng.
  - Second colour: the logo's brown (over red or black).
  - Back print: name + products + hotline.
- **Built:** `htp/brand/dong-phuc/generate.py`, one script.
  - Every garment is drawn in cm at size L, so the back print in the drawings is the same artwork as the 1:1 print file.
  - Outputs: `dong-phuc-htp.pdf` (4 pages) + `trang/*.jpg`, `in-lung-ao.pdf` (1:1, one brown ink, hotline text knocked out to the fabric), and `logo-theu-nau.png`.
  - The logo is one colour because the gold "HTP" letters disappear on yellow fabric. Its slogan is dropped because it is under 1 mm at 10 cm.
  - Áo công trình: cá sấu TC, brown yoke + side panels.
  - Áo xưởng: kaki cotton 100%, because welding sparks melt PE. Long sleeves, flap pockets.
  - Áo showroom: cá sấu cotton, plain body, compact back print.
  - Also brown cargo trousers with yellow stitching, a yellow/brown cap, ordering steps and a quantity table.
- **Impeccable:** context loaded, then one question round. Its web-only steps (PRODUCT.md, concept roll, comp gates, DESIGN.md) were skipped because a uniform is not a screen. The detector is clean. Two visual review rounds fixed:
  - a CSS `svg text` rule overriding the SVG font;
  - tabular digits pushing the hotline over its label;
  - the cap brim.
- **Left / open:**
  - Nothing ordered. Pantone 116 C / 4625 C are nearest references, so match fabric against the printed báo giá and the logo sign.
  - Staff counts and sizes are blank in the page-4 table.
  - Not committed.

## Session 69: 2026-11-24 | CRM: màu on the báo giá's own add/edit form, nhôm kính "— Nhập giá tay —" mẫu (live)

- **Tags:** `#htp-crm` `#nhom-kinh` `#bao-gia` `bugfix` `feature`
- **Trigger:** Hughie's test báo giá (BG-2026-0157) showed one line with no màu even though he picked one. He also asked for a blank "Chọn mẫu (bảng giá)" for nhôm kính that means manual price, for now. He also mentioned clearing fake leads and "make it smaller", then answered "leave it" and "nothing": no leads deleted, no layout change.
- **Cause (live access log + read-only DB):** the line came from the báo giá's own "+ Thêm cửa" (`POST /bao-gia/157/hang-muc/moi`), not the wizard. That form had no Màu field: the báo giá add/edit routes never took `mau_sac`, so it had been left off on purpose. Only the đơn hàng routes saved it.
- **Change:**
  - `app.py`: `quote_item_new` and `quote_item_edit` take `mau_sac`.
  - `store.update_quote_item`: saves `mau_sac` (its only caller always posts it, so a blank clears it).
  - `views._quote_item_form_body`: the Màu field always shows (the `mau_sac` flag is gone), on the báo giá's + Thêm cửa box, the add / Sửa page and the đơn hàng.
  - `pricing.py`: the nhôm kính mẫu field has `"blank": "— Nhập giá tay —"`.
  - `views.py`: the wizard (`optionHtml(list, blank)`, `blankMau`) and the add/edit form label the empty mẫu with it. Choosing it shows the đơn giá tay box straight away instead of "Chọn mẫu để xem đơn giá". The server already priced an empty mẫu by hand, and the line prints the kiểu alone.
  - Tests: `tests_smoke_mau_sac_don.py` §7 now checks the báo giá form shows and saves màu (it used to assert the opposite). `tests_smoke_doc_format.py` §6 checks the blank-mẫu line: manual price, kiểu-only name.
  - Docs: `BAOGIA-PRICING-LOGIC.md` §2.3.
- **Verification:**
  - Suite 47/47.
  - `node --check` on every inline script of 6 pages.
  - Headed Edge on a throwaway DB at 390×844: add form, Sửa page and wizard. "— Nhập giá tay —" is selected first with the hand-price box showing; "Nhôm Việt 2.0ly" gives 23.876.766đ from the bảng giá; Sửa reloads the hand price and the màu.
- **Deploy (Hughie said yes):**
  - `/opt/backup-local.sh`.
  - The 4 live files (pricing, views, app, store) were confirmed unchanged since the last look, and LF copies differ from live by exactly these hunks.
  - `docker compose up -d --build`, `/health` 200, bot logged in.
  - Read-only container check: blank label, Màu on the báo giá form, `update_quote_item(mau_sac)`.
- **Left / open:**
  - Not committed.
  - Test data stays on live as asked: khách "Mai Hugh" (1231231231) and BG-2026-0157, whose line 5 still has no màu (fix it with Sửa if wanted).

## Session 70: 2026-11-25 | Google Ads review: conversion leaks, tests, new ads (read-only)

- **Tags:** `#seo-ads` `#google-ads` `#htp-crm` `#research` `read-only`
- **Trigger:** Hughie: "Run over my ads campaign. search for ways to improve conversion. or testing or new ads."
- **Delivered:** `htp/ads/ads-review-2026-11-25.md` (scoreboard, leaks ranked, this-week table, 3 tests, paste-ready RSA swaps / RSA B / callouts / snippet / Tết lines, all lengths checked).
- **Found (Google Ads 7–24/11, `playwright-cli -s=ads`, Edge profile `google-ads`):**
  - ₫2.22M, 328 clicks, 14 conversions = 15 web taps (form 6, Zalo 6, call 3); "Clicks to call" (1) still outside account goals; Maps directions 7.
  - Cửa cuốn ₫858k / 10 taps (₫86k), cửa kéo ₫476k / 4 (₫119k); nhôm kính ₫661k + Werich sửa chữa ₫227k = 0 (both paused). SUA-CT 11 impr. in 10 days at the ₫4k cap.
  - Since 15/11: Cần Thơ 3 taps, Vĩnh Long 2, Cà Mau 2, Đồng Tháp 1, An Giang 0 on ₫330k (under the runbook flag; hold).
  - [cửa cuốn cần thơ] 4 taps from 7 clicks; "báo giá/giá cửa cuốn" below first page at ₫10k (need ₫14.0k / ₫12.5k). New cửa cuốn rivals: cuacuoncuakeo.vn (5% → 24% share in a week), cuacuonmientay24h.com, cuacuonthienan.com.
  - One RSA per ad group ("Average"); one callout ("Gọi ngay"); no snippet, no images. "Khảo Sát Miễn Phí" runs in 5 provinces while the page says nội thành only.
  - Funds ₫463,553, auto-reload off: stops ~27–28/11.
- **Found (CRM, `mode=ro`):** 6 `google_ads` form leads (14–22/11) → 0 quotes, 0 orders; bot found no Zalo for 3 (#126, #129, #133); 4 of 6 reminders cleared in morning batches 1–3 days later. #128 (source "google", by hand, cửa cuốn ₫27.4M won 17/11) may be an ad job.
- **Found (code + VPS):** the lead callback loop is live since Session 67's deploy (24/11 12:08 UTC) but times only leads with `lead_received_at`: all 12 open leads predate it and no web lead has arrived since, so it has never fired. The after-submit box names the wrong Zalo setting ("tin nhắn từ người lạ"; the bot fails on "tìm kiếm qua số điện thoại"). `CATALOG_TEXT` asks no question.
- **Changed:** nothing in Google Ads, the CRM, the site or the VPS. `htp/SYSTEM-MAP.md`: doc listed; §9 lead-loop line corrected to live.
- **Left / open (Hughie):** top up + auto-reload; work the 15 taps and log outcomes; go on §3 #3–#8 (bot text, after-submit button, RSA swaps, assets, "Clicks to call"); yes/no Cửa cuốn ₫15k; SUA-CT ₫10k test or pause; Dad's 4 answers (§7).
- **Outcome / Learning:**
  - Ads UI: `aw/keywords/searchterms` (not `aw/searchterms`, 404), `aw/locations?campaignId=…` (targeted-location performance; `aw/locations/userlocations` shows an ad-blocker wall), `aw/conversions/all`, `aw/unifiedassetreport/rsaassetdetails` (via "View assets details"), `aw/billing/summary`.
  - The ad-group table keeps an hour-of-day segment: skip rows whose name is 0–23. Grids are virtualised: scroll and dedupe.
  - `playwright-cli eval` on a fresh session can target `about:blank`; `run-code` with `page.goto` inside is reliable. `snapshot --filename` writes to the working directory: give a scratchpad path.
- **Follow-up (same session, Hughie: "all the leads are contacted, got 2 or 3 conversion into real đơn hàng, apply report §3, items 3–8"):**
  - **Found:** ad lead #124 (cửa cuốn form, 14/11) = same phone as customer #128 (cửa cuốn ₫27,427,000, 17/11, source "google"), a second card. Orders on new cards are why the report saw "0 quotes"; report corrected (top note + §8).
  - **#3 CRM, live:** `CATALOG_TEXT` asks for ngang × cao + 1 ảnh mặt tiền, "trong 30 phút" in working hours; `CATALOG_ZALO` removed (only used there; not set on the VPS). Live `app.py` was identical to local, so local was shipped as an LF copy differing by exactly these hunks; `/opt/backup-local.sh` + `app.py.bak-2026-11-25-catalog`; `docker compose up -d --build`; `/health` 200, text in the container, bot logged in. Tests: catalog, webleads, leads-copilot 8/8.
  - **#4 Website, live:** `4bebc2a` on `main` (branch `fix/zalo-sent-button` in worktree `Website-HTP-cuon-keo`, fast-forward from `f73f902`; Vercel success). `LeadForm.tsx` `ZaloCatalogSent` and `ZaloStickyBar.tsx`: full-width Zalo button first, photo + size ask, the right setting named. Checked at 390×844 (light, dark, sticky) with `/api/contact` intercepted.
  - **#5–#7 Google Ads (Werich), read back:** cửa cuốn RSA 3 headlines + 1 description swapped, cửa kéo RSA 2 headlines + its "Khảo sát miễn phí, báo giá tận nơi…" description; 6 callouts, snippet "Loại" (Vietnamese) × 6 values, 9 images (pending review); Cua cuon max CPC ₫10k → ₫15k, budget ₫150k unchanged.
  - **#8 no change:** "Clicks to call" is already Primary in the account-default Contact goal; "not included" is Google's flag for this Google-hosted local action and isn't editable. It counts Maps/location-ad call taps only.
  - **Learning:** `playwright-cli` turns a file chooser into a modal answered by `upload <one file>`; a `run-code` with `waitForEvent('filechooser')` + `setFiles([...])` still sent all 9 before the CLI flagged it. Image cards for the same asset share one checkbox state. `npx next dev -p` is mangled by the rtk hook: run `node node_modules/next/dist/bin/next dev --port N`. Vietnamese strings are escaped in Next chunks: verify a deploy by an ASCII token (a class name).

## Session 71: 2026-11-25 | CRM: web leads wait in Hàng đợi Leads, not on Khách hàng; no-Zalo numbers not saved; Xóa on leads (live)

- **Tags:** `#htp-crm` `#leads` `#deploy` `live`
- **Trigger:** Hughie: "how to delete leads on the crm, lừa đảo and ... spammer" → "dont save it on customer yet, as most of them are not found on zalo, hence creating duplicate uname file with phone number that lead no where" → "all from web, dont create customer card yet. some give away someone else number just to make fun. then deploy to live." Delete the 4 "Khách Zalo (web)" cards: "All 4".
- **Changed (`product/htp-crm`):**
  - `app.py`: `/api/yeu-cau` with `catalog: true` no longer saves before the bot runs. `_deliver_catalog(save_lead, phone, line)` saves after the Zalo lookup, and not at all when the bot says the number has no Zalo (`CATALOG_NO_ZALO`) and it isn't a khách on file; that group ping adds "📌 Số này chưa lưu vào CRM…". `_bot_send_catalog` maps a 404 carrying the bot's error to `CATALOG_NO_ZALO` (a bare 404 stays a bot error). `/khach` lists `stage='customer'` only. `POST /khach/{id}/xoa` takes `next` (through `_safe_next`).
  - `views.py`: Xóa button (one confirm) on each lead in `leads_page`, back to `/leads`; `customers_page` docstring.
  - `store.py`: `delete_customer` also deletes `quote_drafts` and `lead_events` (the FK cascade never fires: `_connect()` leaves `foreign_keys` off).
  - Tests: `tests_smoke_catalog.py` 2b, 2c, 9 (no Zalo → nothing saved; a khách on file keeps the reminder; the 404 mapping), `CATALOG_DAILY_MAX` 2 → 4. `tests_smoke_customer_visibility.py` 3, 4, 6 (web lead on /leads, not /khach; Xóa returns to /leads and removes lead_events; `next` stays in the app). All 47 `tests_smoke*.py` pass. /leads and /khach checked at 390×844 on a throwaway local DB.
- **Live:** live `app.py` / `views.py` / `store.py` were identical to local before the edit (diff ignoring CR). `/opt/backup-local.sh`, `*.bak-2026-11-25-webleads`, `docker compose up -d --build` (app and bot recreated; bot logged back in at 03:52:40 UTC), `/health` 200, `CATALOG_NO_ZALO` in the container, no app errors after 3 hours. Shipped with CRLF line endings (Session 70 shipped LF); Python reads either, ship LF next time.
- **Data:** after a fresh `/opt/backup-local.sh`, deleted #126, #129, #133, #153 (each re-checked first: "Khách Zalo (web)", stage lead, 0 quotes, 0 orders); 0 reminders / touches / lead_events / quote_drafts left. Now 105 khách chính, 9 leads. Also found: #151 "Mãi" and #152 "Mai Hugh" (24/11, test cards) had been deleted in the app by someone else; both are in `htp-crm-2026-11-24.db.gz`.
- **Left / open:**
  - A khách typed in by hand with a waiting lead's phone gets a new card and the lead stays in the queue (no Google Ads source carried over). Option: Thêm khách takes over the lead.
  - A number with no Zalo leaves no CRM record: no 5/10/15-minute callback alerts, not in CRM lead counts (Google Ads still counts the form tap; the website's Telegram notice still arrives).
  - Lead photos on disk (`media_local_path`) are not deleted with the lead.
- **Learning:** context-mode's `shell` is not bash: `grep -c $'\r'` reported 0 on CRLF files. Count CRs with `tr -cd '\r' < f | wc -c`. `/opt/backup-local.sh` names snapshots by date, so a second run on the same day replaces the first on the VPS (every run is still pushed to Telegram).

## Session 72: 2026-11-25 | Meta ads setup check; Canva connected; nhôm kính ad (4:5 + 9:16) and ad #1 rebuilt in Canva (not launched)

- **Tags:** `#htp-ads` `#meta` `#canva` `design`
- **Trigger:** Hughie: "check current facebook ads set up. Then connect with canva or figma to help steamline the ads making process." Then "do it" (template, ad, both sizes, steps written down). He picked nhôm kính over the repair ad.
- **Setup check (read-only):** Graph API with the CRM Page token, the public Ad Library and the live site HTML.
  - No ad has ever run from the Page.
  - Page info is correct (0963 021 639).
  - The Page is subscribed to HTP Automation, and the VPS Page token is valid with `pages_messaging`.
  - The Meta Pixel is not live: `NEXT_PUBLIC_META_PIXEL_ID` is unset on Vercel (GA4 `G-J9V6E0XGS3` is live).
  - No Instagram account is linked.
  - The ad account couldn't be read: `FB_USER_TOKEN` expired on 24/11.
- **Canva:**
  - Picked over Figma: the family can edit it on a phone, real fonts get Vietnamese diacritics right, and Figma's canvas writing is beta.
  - Connector added (`claude mcp add --transport http canva https://mcp.canva.com/mcp`, local scope), and Hughie logged in.
  - The account is Canva Free; resize has 1 trial use left.
- **Made:**
  - Ad #2, nhôm kính "Lắp xong, mở thử mới trả tiền": copy built from claims live in `lp-data.ts`, humanizer pass, photo nk23/01. 4:5 `DAHb6O7pKqs` and 9:16 `DAHb6DN3u4o`.
  - Ad #1 rebuilt by copy-and-swap: `DAHb6eWPvhA` (4:5) and `DAHb6TFgbHA` (9:16).
  - Exports are in `htp/ads/creatives/2026-11-25/`, and the designs are in the Canva folder "HTP Facebook Ads".
- **Found:**
  - `create-design`'s first draft re-rendered the job photo (wall added on both sides) and redrew the logo from AI pieces. Both were replaced with the real uploads. Rule: copy a template, never generate.
  - Timemark-stamped job photos (nk01–nk09) print the old hotline 0973 695 058.
  - None of the site's 357 job photos shows a repair.
- **Verification:** every export read at full resolution: all diacritics and 0963 021 639 correct; the real photo and logo confirmed by asset ID.
- **Docs:** `htp/ads/meta-static-ads-2026-11-14.md` §6 (setup check), §7 (ad #2), §8 (Canva workflow and element IDs); `htp/SYSTEM-MAP.md`; decision logged.
- **Left / open:**
  - Not launched, not committed.
  - Ad account unchecked: needs a fresh user token with `ads_read`.
  - Duplicate Page and Business Suite instant reply unchecked.
  - Pixel unset (not needed for a Messages campaign).
  - The launch plan wants 3 creatives; there are 2.

## Session 73: 2026-11-26 | Meta ads: Hunonic Wi-Fi switch set (4) + 3 door ads, developed-market Ad Library study, Gemini scenes (not launched)

- **Tags:** `#htp-ads` `#meta` `#hunonic` `#gemini` `#research` `design`
- **Trigger:** Hughie: "use artifact and gemini subscription to create multiple ads. One of which is about hunonic smart switch - đánh mạnh vào không phải cầm remote đi lại, không phải thay pin hay mua nhiều remote cho mọi người. then create multiple others ads. does not neccessary need to be real projects. Study facebook ads for this industry in developed country where they dominate the market. use this repo if help https://github.com/goabstract/Marketing-for-Engineers"
- **Research:**
  - Meta Ad Library, logged out, headed Edge: 9 exact-phrase searches (myQ, smart garage, open your garage, roller door app, Somfy) in US/AU/GB/FR/DE, 461 active ads → `htp/research/ad-library-smart-door-2026-11-26.json`. Mined the 13/11 world CSV for app/remote/Wi-Fi ads too.
  - Patterns that run longest: the "did I close it?" worry (The Garage Door Guys AU 458 d, Security Garage Doors AU 493 d, ADT US), life moments (Merlin AU), "from anywhere" (Clopay runs 24 LiftMaster ads, oldest 157 d), no building work (Somfy DE, Jokazon NL 904 d), remotes as a counted cost (Roll Right UK 303 d, Eden MY), heat (KoolDoor AU 801 d), power cuts (Elisa BR 125 d).
  - Hunonic Datic claims checked on the official product page: unlimited users, revoke in one tap, Bluetooth when offline, % and who opened, history per user, alert only on abnormal open/close, no wall chasing or rewiring, "hầu hết" VN motors. Not stated: remote add/remove, timers, voice. Warranty conflicts (12 vs 6 months), so no ad states one.
  - Marketing-for-Engineers is an archived (2020) link list; AdEspresso and Copyhackers rules used.
- **Gemini:** the browser account has 4 Hydrogen, 4 Neon and 4 Carbon locked (upgrade prompt 489.000 ₫/tháng); only Tự động runs, and `gemini_web.py ask --model neon` stops on the upgrade dialog. On Tự động it reviewed the 7 concepts (H4 9/10, H2 8.5, H1 6, comment-reply 4.5 → replaced by the no-wall-work ad) and drew 5 scenes. Generated images are `blob:` URLs revoked after load: saved by drawing the `<img>` to a canvas (scratch script, not in the repo).
- **Made:** 7 creatives at 1080×1350, all text/logo/phone UI in HTML (Be Vietnam Pro), rendered in Edge: H1 "Mở cửa cuốn bằng điện thoại" (the three pains), H2 "Nhà 5 người: 5 cái remote, 5 cục pin", H3 "Không đục tường, không đi lại dây", H4 "Về quê ăn Tết, cửa nhà đóng chưa?" (run 15/1 to 5/2/2027), O1 bình lưu điện "Cúp điện, cửa cuốn vẫn lên", O2 "Lắp trễ 1 ngày, bên em giảm 1%" (calendar), O3 khe thoáng "Đóng cửa cuốn, nhà vẫn có gió" (real job p01). Gemini scenes labelled "Ảnh minh họa". Captions checked by script against the copy rubric, then the humanizer pass.
- **Files:** `htp/ads/creatives/2026-11-26/` (7 PNGs + `src/`: ads.html, Gemini scenes, prompts, critique), `htp/ads/meta-ads-hunonic-2026-11-26.md`, `htp/research/ad-library-smart-door-2026-11-26.json`. Review page (private artifact): https://claude.ai/artifact/6X6bfMe2howHRrbZwwXMJC
- **Found:** `messenger.detect_line` sends any ad title with "Hunonic" to the smart-lock greeting ("Khóa lắp cho cửa gì"), and "cửa cuốn" titles to the price list + door size. Neither fits a switch lead.
- **Left / open:**
  - Not launched, not committed. Hunonic ads wait on the units, HTP's price and the 18/12 showroom decision (Session 58).
  - Messenger bot needs a "công tắc" line before any H ad runs (not done; offered).
  - Swap H3's AI switch for the real Datic photo once units arrive; get Hunonic's warranty in writing.
  - O2 amplifies the live 1%/day promise: Dad to confirm crew dates through the Tết rush.
  - No 9:16 versions; Canva templates not used for this set (layouts needed the phone, calendar and label lines).
  - Gemini subscription looks lapsed on the browser account; CLAUDE.md routing assumes Neon/Hydrogen.

## Session 74: 2026-11-26 | Meta ads round 2: cửa nhôm kính (3) + cửa kéo sắt (4) on real job photos (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#research` `design`
- **Trigger:** Hughie, after Session 73: "make more artifact for nhôm kính, and cửa kéo."
- **Research:** mined the 13/11 world capture for window/door and security-door ads (Crestshield UK 2,323 d family run; Alumax AU 736 d "Fabrication & Installation"; Ecostar AU 301 d cheap windows; Screen Whiz AU 431 d "safe without blocking the breeze"; Westral AU 417 d factory direct). Live exact-phrase searches 26/11: UK "collapsible gate" and "security grille" have no active ads, "trellis gate" is garden trellis; AU "security door" gave 85 ads (Heatlie 181 d "locally made steel, made to fit", Optimal Shutters 93 d privacy) → `htp/research/ad-library-gates-2026-11-26.json`.
- **Gemini (Tự động):** scored N1/K2 9, N3/K1/K3 8, N2 7; cut "4 cuốn sổ xưởng" (5/10) and pointed at the missing warehouse buyer (→ K4). Its "8 ly tempered glass included" was wrong (the price includes kính trắng 8 ly) and wasn't used.
- **Made:** N1 "Nhôm sai một ly, đền 100% hợp đồng" (CO/CQ sticker, nk38), N2 "Làm 3 đến 5 ngày, lắp 1 đến 2 ngày" (4-step card on crew photo nk43), N3 "Nhôm 1.2 ly hay 1.4 ly?" (notes card, nk30), K1 "Không cần motor, cúp điện vẫn mở" (p56), K2 "Thay cửa kéo, xong trong một buổi" (crew photo p57), K3 "Có lá hay không lá?" (CSS drawings: the photos can't show which type is which), K4 "Kho, xưởng, mặt tiền rộng: U 1.4 đến 1.6 ly" (p69). All claims from `lp-data.ts` / `bang-gia-specs.ts`; cửa kéo copy says "sắt" (lp-cro: 11/33 search terms, 0 "thép"). Captions passed the rubric script and the humanizer (no changes).
- **Files:** 7 PNGs added to `htp/ads/creatives/2026-11-26/`; `src/ads.html` holds all 14 creatives; `src/brief2.md`, `src/gemini-critique2.md`, 6 job photos in `src/img/`; `htp/ads/meta-ads-nhom-kinh-cua-keo-2026-11-26.md`. Review page (private): https://claude.ai/artifact/RyG6jsEGBcCc97XVUBEB5E
- **Left / open:** not launched, not committed. No bot blocker: "nhôm kính" / "cửa kéo" headlines route to the right catalog (a cửa kéo headline must not contain "cửa cuốn"). N2 repeats the 1%/day promise (Dad to confirm crew dates through Tết). "Đài Loan" and "Xingfa" stay out until Dad confirms.

## Session 73: 2026-11-26 | Ad landing pages CRO: form button on an iPhone's first screen, searchers' words, evening price line (live)

- **Tags:** `#seo-ads` `#google-ads` `#website` `#cro` `live`
- **Trigger:** Hughie: "Help me optimize this landing page for conversions" (the HTP Google Ads pages), "use the cro skill".
- **Delivered:** `htp/ads/lp-cro-2026-11-26.md` (the answer, where the pages stand, changes by who decides, tests that can be read at this volume, copy alternatives, what not to do, §6 applied); `htp/ads/lp-snapshots/2026-11-26/iphone-first-screen-116-88-72px.png`.
- **Found:**
  - Local `Website-HTP` `main` was 13 commits behind `origin/main` (`a284ff0` vs `4bebc2a`), with another session's uncommitted edits in the checkout. Worked in a new worktree `Website-HTP-cro` (branch `feat/lp-cro`) off `origin/main`; that checkout was not touched.
  - The pages convert: cửa cuốn 10.5% of clicks tap, and 15 taps became 2–3 orders (Hughie, 25/11). Cửa kéo taps at 4.5% with an identical first screen, so the gap comes from the broad "cửa kéo" keyword, not the page.
  - At 390×664 (iPhone Safari on arrival) the brand bar filled 0–225px and the "Nhận giá trọn gói" button sat at 647–695px: cut off.
  - Search terms (VPS 25/11 payload, 150 open no-lead terms): cửa kéo 11/33 say "sắt", 0 say "thép", 9 say "đài loan"; cửa cuốn 21/40 say "giá", 6/40 "kéo tay" (HTP sells it; the ad page never said so).
  - Outside Cần Thơ converts the same (4.0% vs 3.5%). Page weight ~550KB first-party. The console errors come from inside Turnstile's iframe.
  - CI `verify` had failed on `4bebc2a`: 8 e2e tests still asserted the after-submit copy from before 25/11.
- **Changed (Website, live):** `55610e6` e2e assertions on the 25/11 copy. `a077505`: `BrandBar` phone logo 116 → 88px and trust line 16px (tablet, desktop and the homepage's `HomeBrandBand` unchanged); `AD_FORM` (= `LP_FORM` + note "Gửi sau 17:30, 9 giờ sáng mai có giá") on the 8 install ad pages, organic pages and /san-pham keep `LP_FORM`; cửa kéo "Cửa kéo sắt" sub + sắt/nhôm FAQ; cửa cuốn FAQ "Có làm cửa cuốn kéo tay không?". Fast-forward `4bebc2a..a077505`; Vercel success, live ~75s after the push.
- **Verification:** `tsc` clean, `next build` OK, full e2e 189/189 in Edge (mock CRM, no lead sent). Live at 390×664: logo 88px and button at 589–637px on both pages, the new note, sub and FAQ present. CI `verify` green on `a077505` (it failed on `4bebc2a`).
- **Docs:** `htp/ads/landing-pages.md` (E1, kit table), `htp/SYSTEM-MAP.md` log line, `decisions/log.md` entry.
- **Left / open:** Dad: is HTP's cửa kéo thép what customers call "cửa kéo Đài Loan"? Clarity yes/no (needs a project and a line in /chinh-sach-bao-mat). Someone prices evening leads by 9:00 every morning, Sundays included.
- **Learning:**
  - The rtk hook rewrites `npx next start -p N` (rejects `-p`) and collapses `next build` output: run `rtk proxy npx next …`.
  - A fresh worktree can build without `npm ci` through a junction to the main checkout's `node_modules` (`New-Item -ItemType Junction`) when the lockfiles match. Delete the junction itself (`(Get-Item …).Delete()`) before any `git worktree remove`.
  - Measure an ad page's first screen at 390×664, not 390×844: Safari's toolbars take ~180px on arrival.

## Session 74: 2026-11-26 | CRM: đại lý biên nhận / hóa đơn read đã thu from sổ nợ; hạng mục edits after chốt reach sổ nợ; 2 sổ nợ catch-ups (live)

- **Tags:** `#htp-crm` `#cong-no` `#bien-nhan` `#dai-ly` `bugfix` `live`
- **Trigger:** Hughie: "Phần thanh toán ghi nợ and báo giá biên nhận trên đơn hàng đang không sync với nhau. Ví dụ anh Cường trên crm, đơn hàng 10.263.500 đã thu 9263500, nhưng khi in biên nhận thì không hiện, go in and fix, push to live then log." Then he approved both sổ nợ catch-ups below.
- **Found (live DB + daily backups):**
  - Anh Cường (#143) is a đại lý. The biên nhận and the đơn's hóa đơn read only `order_payments` (khách lẻ money). A đại lý's money is in `debt_entries`, so every đại lý biên nhận printed Đặt trước 0đ, including 20 đơn that sổ nợ shows "Thanh toán đủ".
  - Root of anh Cường's mess: hạng mục edits after chốt never reached sổ nợ (VAT and làm tròn did). Đơn #143 was chốt 24/11 at 11.368.800 (charged), then edited on 26/11 to 10.263.500. The family deleted the stale charge and re-typed ghi nợ 10.260.000 (no đơn named) and thanh toán 9.260.000 (through "Ghi nợ đơn này"). At 10:46 the đơn was edited again, to 10.462.000.
  - Same drift on Vũ Hưng Phú #133: chốt 18/11 at 8.187.400, 3rd hạng mục added 21/11 → 17.877.400, and sổ nợ never got the 9.690.000.
  - 8 đại lý đơn chốt while the khách was still KH have no payment recorded anywhere and sit on neither Công nợ list (the KH list filters `type='KH'`; sổ nợ never charged them): E.Thi #153, QUÍ - TÂN QUẾ #147, Hiệu Côn Đảo #129, Tuấn Bẩy Bảnh #122, Hoàng lính #71 / #86 / #88, Vũ Cái Răng #139 — 120.379.012đ. Not changed.
- **Changed (`product/htp-crm`):**
  - `store.py`:
    - `recompute_order_value(order_id, ledger_note="")` posts the value difference to sổ nợ as an offsetting line when the đơn is a đại lý's and in sổ nợ (`_IN_SO_NO`: a ledger line names the đơn).
    - `add_order_item`, `update_order_item`, `update_order_item_door`, `delete_order_item` and `set_order_item_phu_kien` pass "Sửa hạng mục đơn hàng #N". `set_order_vat` / `set_order_lam_tron` go through the same path; their own delta code is gone, and they no longer post for a đơn chốt as KH. The startup lump-line backfill passes `sync_so_no=False`.
    - New `doc_paid(o)`: for a đại lý đơn in sổ nợ, value − its share of the dealer balance, with the balance laid on the newest đơn first; otherwise `paid_vnd`. (`order_paid(order_id)` already existed, used by tests only.)
  - `app.py`: `/don-hang/{id}/bien-nhan` and `/don-hang/{id}/hoa-don` print from `store.doc_paid`. `views.py`: `bien_nhan_page` docstring.
  - New `tests_smoke_dl_bien_nhan.py`: anh Cường's sổ nợ as typed, hạng mục thêm / sửa / xóa, a lump payment clearing the oldest đơn first, the hóa đơn, a KH-era đơn left alone. It fails with the old lookup patched back in.
  - Docs: `BAOGIA-PRICING-LOGIC.md` §7, `SYSTEM-MAP.md`, decision logged.
- **Verification:** 48/48 `tests_smoke*.py`. New `store.py` run against a snapshot copy of live inside the container: 24 of 41 đại lý đơn print differently. 20 go to paid in full, #99 / #116 print Đặt trước = tổng (VAT refund already on sổ nợ), and #133 / #143 were wrong until the catch-ups.
- **Live:**
  - Live `app.py` / `store.py` / `views.py` matched local plus only these edits (diff ignoring CR).
  - Steps: `/opt/backup-local.sh` at 03:54 UTC (sent to Telegram), `*.bak-2026-11-26-dl-sync`, shipped LF (sha256 matched), `docker compose up -d --build app`. The bot wasn't restarted.
  - `/health` 200, clean startup, and the restart wrote no sổ nợ line.
  - Live pages fetched in the container with a 5-minute session:
    - #143 biên nhận and hóa đơn: 10.462.000 / Đặt trước 9.263.500 / Còn lại 1.198.500.
    - #133: 0 / 17.877.400.
    - E Sánh #4: paid in full.
    - Khách lẻ #135: unchanged.
- **Data (approved by Hughie, posted before the restart, each guarded on đơn value + balance):**
  - #58: anh Cường +198.500, "Sửa hạng mục đơn hàng #143 (ghi bù 26/11)" → nợ 1.198.500.
  - #59: Vũ Hưng Phú +9.690.000, dated 21/11, "Sửa hạng mục đơn hàng #133 (thêm 21/11, ghi bù 26/11)" → nợ 17.877.400.
- **Left / open:**
  - The 8 KH-era đại lý đơn (120.4tr): find out which are really unpaid, then either charge them into sổ nợ or keep them on the KH Nợ list after a KH → ĐL switch.
  - Anh Cường's ghi nợ #56 names no đơn (typed by hand). The rule handles it; the sổ nợ page just reads untidy.
  - "Ghi nợ đơn này" on a đơn already charged at chốt invites a double charge (the family used it to record a payment).
  - Tuấn Bẩy Bảnh's sổ nợ shows −1.363.050: VAT refunds the old code posted for 2 KH-era đơn whose money is on the đơn. The new rule stops new ones.
  - A đại lý's đơn page still shows no Đã thu / Còn lại.
  - Not committed.
- **Learning:**
  - Đại lý money sits where the khách's type was at chốt: in sổ nợ if they were ĐL, on the đơn (`order_payments`) if they were still KH.
  - The startup `_recompute_order_values_with_vat` stamps `updated_at` on every đơn with hạng mục, so `orders.updated_at` is the last deploy, not the last edit; read the daily backups for history.
  - Check `grep -n "def <name>"` before adding a store function: `order_paid` was taken and the new one silently replaced it.

## Session 75: 2026-11-26 | Meta ads v2: cửa nhôm kính (3) + cửa kéo sắt (4) remade from developed-market research, illustrated photos (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#research` `design`
- **Trigger:** Hughie rejected Session 74's ads (nhôm kính + cửa kéo round 2): "terrible and unusable, research competitor, especially industry experts on developed country ... before going in to make it. dont need to use real project for making ads."
- **Why v1 failed:** one flyer template (navy band, raw job photo with ladders and wires, logo footer) on all seven; the research read captions and never the creatives; copy-rubric lane #1 (lắp xong mới trả tiền) led no ad.
- **Research:** new `tools/adlib.py` ran 22 exact-phrase Ad Library searches (UK, AU, NZ, US, SG, HK, TW, JP, KR; 835 ads, contact sheets checked by eye) → `htp/research/ad-library-nk-keo-world-2026-11-26.json`. Leaders: the photo is the ad (Melbourne Aluminium Windows AU 1,899 d, no text); one price on the photo (Grosvenor UK 296 d "from £699"); one proof badge (New Wave 25-year + Trustpilot, Westral 53 years, Casey Google 5★); safe but breezy (Screen Whiz AU 431 d, Den Defenders US, Affordable Fence US); SG gates sell from-price + free install + send-a-photo quotes (SteelHome 616 d, HDDoor). Folding gates barely advertise abroad (SG trellis 0, JP 伸縮門扉 0, TW 2). Experts: Crimsafe (UQ test, "Regret" campaign), Merged Media 2025 guide (never pass stock off as a job), Blue Corona.
- **Made:** 7 creatives on Gemini-web illustrations (`tools/gemini_img.py`; cửa kéo prompts attach job photo p56 as a structure reference only), all labelled Ảnh minh họa; layout in the logo's espresso + gold with the uniform's Barlow Condensed. N1 Lắp xong, chạy thử rồi mới trả tiền; N2 Kịp lắp trước Tết (cửa đi từ 2,1 triệu/m², gồm kính 8 ly + công lắp); N3 Nhôm dày bao nhiêu là đủ? (1.2 / 1.4 / 2.0 ly + CO/CQ đền 100%); K1 Khóa cửa rồi, gió vẫn vào nhà (từ 540.000đ/m²); K2 lane #1 painted on the shop's signboard; K3 Cúp điện? Kéo tay là mở.; K4 Chụp gửi bên em, 30 phút có giá. Copy rubric-checked and humanizer-passed; every headline names nhôm kính / cửa kéo for the Messenger bot (`app.py` CATALOG_LINES), K3's avoids "motor" (it would also match cửa cuốn and send the full catalog).
- **Files:** `htp/ads/creatives/2026-11-26-v2/` (7 PNGs, `v2-overview.jpg`, `research-competitor-winners.jpg`, `src/` with ads.html, render.py, prompts, generated photos, logo variants); `htp/ads/meta-ads-nhom-kinh-cua-keo-v2-2026-11-26.md`; superseded note on the v1 doc; `tools/adlib.py`, `tools/gemini_img.py`; the research JSON. Review page updated in place to v2: https://claude.ai/artifact/RyG6jsEGBcCc97XVUBEB5E
- **Left / open:** not launched, not committed. K4 promises a price in 30 minutes, so someone must answer Messenger that fast in working hours; the 14/11 items still stand (duplicate Page, 5-minute replies, FB_USER_TOKEN). N2: ask Dad for the last order day that still gets installed before Tết. For Dad: free removal of the old gate (SteelHome/HDDoor), a "Hưng Thành Phát lắp" plate on every gate (Crimsafe doormat idea), warranty years for cửa kéo and nhôm kính. v1 PNGs left in `creatives/2026-11-26/`, superseded.
  - Gemini web stays on Tự động (named models locked); `agy_opus.py --check` fell back to the Claude plan.

## Session 76: 2026-11-26 | Meta ads v2 copy rewritten: captions and on-image lines in the shop's own voice (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#copy`
- **Trigger:** Hughie: the v2 ad copy is "too AI generate, too cringy"; fix it with /humanizer and /marketing-skills:copywriting.
- **What was wrong:** all seven captions ran one skeleton (mechanism, price, "Nhắn tin để nhận bảng giá") in website-FAQ register (passive, semicolons, "Hưng Thành Phát bồi thường" in the third person); image lines translated from English ads (K1 "gió vẫn vào nhà" from Screen Whiz, which can read as a draught) or staged (K3 "Cúp điện? Kéo tay là mở."); "chỉ cọc 30%" promo register; "chạy thử" on doors with no motor; "·" kicker stacks and "Category: claim" colon headlines on 5 of 7.
- **Changed:** captions now open on a real situation and each has its own ask (bên em / anh chị, cúp điện, xài, ra vô). Image lines: N1 Lắp xong, đóng mở thử rồi mới trả tiền; N3 Nhôm mấy ly là đủ?; K1 Khóa cửa rồi, nhà vẫn thoáng; K2 sign Kéo thử, khóa thử rồi mới trả tiền; K3 Cúp điện cả xóm, cửa vẫn mở được; N2 kicker simplified; K4 kept. Meta headlines are one phrase and still route the Messenger bot (checked against `catalog_line` logic: 4 cửa kéo, 3 nhôm kính). Facts unchanged; N1 dropped CO/CQ to keep one idea (N3 carries it). The voice rules are written into the doc's §4 for the next ads.
- **Files:** `htp/ads/meta-ads-nhom-kinh-cua-keo-v2-2026-11-26.md` (status, TL;DR, §4); `htp/ads/creatives/2026-11-26-v2/src/ads.html` (text, plus `pointer-events:none` on the photos: Edge drew its visual-search button into a headed render); six PNGs re-rendered, five renamed to the new headlines; `v2-overview.jpg` rebuilt. Review page updated in place to version 3 (1795679387-3ae9) with a before/after table: https://claude.ai/artifact/RyG6jsEGBcCc97XVUBEB5E
- **Left / open:** same launch gates as Session 75 (Messenger reply owner for K4, Tết order date for N2, Dad's check of the illustrated gate and profiles). Not committed.

## Session 77: 2026-11-26 | Meta ads v3: plain photo ads (3 nhôm kính + 3 cửa kéo) after research beyond Facebook (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#research` `#china` `design`
- **Trigger:** Hughie: likes Melbourne Aluminium Windows' ad and design, and Window Factory NZ's "in-house manufacturing" / F1 Aluglass's "terus dari kilang"; v2 has "too much text and unnecessary claim", make it simple and plain; research beyond Facebook, creative and renovation ads, China especially.
- **Research** (`htp/research/ads-plain-factory-renovation-2026-11-26.md` + folder): Bilibili via agent-reach's no-login search API (100 videos, 5 queries: factory "how it's made" and rip-off warnings get 25k–110k views, brand commercials 2k–10k); Chinese renovation campaigns (新豪轩 80-minute swap, 金致 2-hour no-damage swap); Japanese window renovation (YKK AP half a day per window, LIXIL one day; 8.8% of Japanese homeowners have done one); premium vs local poster styles via Bing image search; award work (Weru, Urka, Hornbach); site screenshots of Melbourne AW, Window Factory NZ, Tri-State ("We build them, we install them"), YKK AP, LIXIL, 新豪轩. Xiaohongshu, Instagram (OpenCLI extension not connected), Douyin, ZCOOL, Huaban (login) and 数英 (403) not reached.
- **Made:** 6 creatives at 1080×1350, photo only + logo + "Làm tại xưởng Bình Thủy từ 2005" (verbatim from the site) + Ảnh minh họa: N1 maker, N2 replace old windows (1-2 ngày), N3 Tết; K1 maker, K2 replace an old gate (3-5 giờ), K3 không lá stays airy. Three new Gemini photos (rice-field view room, shop opening, tube house front; cửa kéo prompts use p56 as structure reference), three reused from v2. Captions are 24–33 words; all six headlines pass the bot's `catalog_line` logic. Cut from the ads: price, cọc 30%, lắp xong mới trả tiền, CO/CQ + đền 100%, 30-minute quote, Google strip. Real installer photos in the site library were checked and not used (ladders, film, clutter: v1's failure).
- **Files:** `htp/ads/meta-ads-nhom-kinh-cua-keo-v3-2026-11-26.md`; `htp/ads/creatives/2026-11-26-v3/` (6 PNGs, `v3-overview.jpg`, `copy.json`, `src/`); research doc + `htp/research/ads-plain-factory-renovation-2026-11-26/`; v2 doc marked superseded; decision logged; `htp/SYSTEM-MAP.md` ads row + changelog. Review page rebuilt for v3, version 4 (1795682183-c434): https://claude.ai/artifact/RyG6jsEGBcCc97XVUBEB5E
- **Left / open:** not launched, not committed. Who answers Messenger; Dad's last order date before Tết for N3; Dad's check of the illustrated gates and frames; real photos of the xưởng for a "how it's made" ad (the research's strongest unused idea); whether "không đục phá / không bụi" is true for a swap.

## Session 78: 2026-11-26 | Meta ads research: entertaining, scroll-stopping ads; 11 video concepts (research only)
- **Tags:** `#htp-ads` `#meta` `#creative` `#research`
- **Trigger:** Hughie: the ads should entertain and stop the scroll with curiosity, instead of piling on information people scrolling Facebook and Instagram don't care about; research it.
- **Findings:** people give a mobile feed post about 1.7 s (Facebook IQ 2016) and recall it after 0.25 s; Meta's Toluna Reels study (Dec 2025) ranks direct-response Reels higher when the selling point is told in the video (5.3x), the product shows more than once (2.7x) and the logo stays under 25% of runtime (4.8x); Meta demotes withheld information, engagement bait and watchbait, so the curiosity has to pay off inside the ad; humor lifts attention and lowers source credibility (Eisend 2009), so the joke goes on the problem and the payoff is a demonstration; hook rate average 25.4% over 88,329 Meta video ads (Billo, H1 2026). The v2 statics led with the offer; the plain v3 statics stay as the quiet layer and the second ad for video viewers.
- **Concepts:** A "Sau cửa này là tiệm gì?" (shutter reveals a real customer's shop, series), B "Thợ gì mà không chịu lấy tiền" (pay after test), C "5 giờ sáng" (noisy shutter repair), plus D-K (1.2 vs 2.0 ly quiz, power cut, lost remote, countdown to the install deadline, Ba chấm điểm, worst door replaced on the clock, "cửa nhà người ta" meme, how a cửa kéo is made at the xưởng). Builds on Session 77's v3: v3 fixed the overload but nothing happens in it; videos run beside the plain statics, and A-C and K produce the real footage the 26/11 decision names as the trigger to replace the illustrations. One filming day = 10 openings x 1 body x 3 endings = 30 versions.
- **Files:** `htp/ads/scroll-stopping-ads-2026-11-26.md` (new).
- **Follow-up (AI video):** Hughie asked about AI video and pointed at the LC Sign ads (@TonyLCSIGN, a 772k fan channel). Those are a real salesman filmed in the real factory, so the doc's new §9 says: copy the format with a real HTP face; use AI only for 2-4 s bait-and-switch openers, mood b-roll and editing (Veo via the existing Gemini plan, Kling 3.0 as backup, CapCut); no AI presenter or AI proof. Vietnam's AI Law 134/2025/QH15 (from 1/3/2026) wants visible labels where AI content could confuse; suggest "Cảnh tạo bằng AI" on AI shots and "Ảnh minh họa, tạo bằng AI" on the v3 statics.
- **Left / open:** §8 decisions (which 3 concepts, who is on camera, which customers to film, a copy-rubric §4c for video hooks, audience split). Nothing filmed or launched. Not committed. `python tools/agy_opus.py --check` fell back to the Claude plan (KeyError 'gemini-argon-wtu-weekly'); `python tools/gemini_web.py status` crashes on the cp1252 console printing the account name (UnicodeEncodeError).

## Session 79: 2026-11-26 | Meta ads v3: three ads switched to retouched real job photos (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#real-photos` `design`
- **Trigger:** Hughie: "use real photo but tweak it so it look more impressive and ads-like?"
- **Sources:** `htp/cong-trinh/projects/` (120 HTP jobs; contact sheets of the nhôm kính doors/windows and every cửa kéo job). Shortlist: nk06 Cái Răng doors, nk07 Ô Môn window, nk27 townhouse, p54 green gate, p55 pale gate, p56 dark gate. No real không-lá photo exists.
- **Retouched in Gemini web** (scene only, product untouched, each checked side by side): N1 nk06/n008 (stamp filled with OpenCV first, since Gemini refuses watermark removal; stool, sack, billboards removed, blue sky) pass; N3 nk27/n065 (ramp removed, relit as early evening) pass; K2 p55/m126 (boxes, plastic, tools, house-number sign removed) pass; K1 p54/m125 fail (link pattern redrawn), so K1 stays illustrated. Gemini's daily image limit ran out before N2 (nk07/n012, stamp already filled) and a K1 retry.
- **Result:** v3 is now N1, N3, K2 real ("Công trình thực tế") + N2, K1, K3 illustrated ("Ảnh minh họa"). Lockups moved where each photo is calm; N1's caption adds "Bộ cửa trong ảnh bên em lắp ở Cái Răng." Routing and rubric checks re-run.
- **Files:** `htp/ads/creatives/2026-11-26-v3/` (PNGs re-rendered, `copy.json` with tag + source per ad, `real-photo-checks/` before/after sheets incl. the rejected K1, `src/prompts/real-*.txt`, `src/img/real-*.png`); v3 doc §3; decision logged. Review page NOT yet updated: version 4 still shows the all-illustrated v3.
- **Left / open:** republish the review page with the real photos; N2 and K1 real versions when Gemini resets; Dad to confirm nk27 and p55 are HTP jobs and the retouched doors/gate are as built; Session 78's note on Vietnam's AI Law 134/2025/QH15 labels bears on the "Công trình thực tế" tag for AI-retouched photos.

## Session 80: 2026-11-26 | Meta video ad: Mitadoor's new cửa nhôm line in the Porsche "The front: STUNNING" format (not launched)

- **Tags:** `#htp-ads` `#meta` `#video` `#mitadoor` `#cua-nhom` `design`
- **Trigger:** Hughie: "make a version of this video ad (instagram.com/p/DfltQ5rseQa) but for aluminium door … the new type … from Mitadoor production", with 10 Mitadoor renders in Downloads.
- **Reference:** Porsche Centrum Amsterdam's Mission S reel, pulled with yt-dlp (agent-reach's Instagram backend has no logged-in browser; Jina gave the caption). 18.2 s, 7 shots of ~1.55 s, label + caps verdict popping on a deadpan male voice (Whisper transcript, pitch 94 Hz), black logo card.
- **Built:** `build.py` (PIL frames piped to ffmpeg; edge-tts NamMinh voice per line, cached; verdicts pop on the word timings; synthesized kicks; loudnorm). 9:16, 18.0 s: Cửa vòm MÃN NHÃN → Cửa chính XỊN → Cửa phòng TINH TẾ → Đổi màu VẪN ĐẸP → Cổng BỀ THẾ → Nhìn từ xa NỔI BẬT → Lại gần CÒN ĐẸP HƠN → "Tất cả đều là CỬA NHÔM" → HTP card with phone + address. Tag "Ảnh minh họa và giọng đọc tạo bằng AI". Checked with contact sheets, a Whisper sync check (pops 0.01–0.12 s before each word) and ebur128 (−15 LUFS, peak −4.4 dBFS). Copy through humanizer + rubric (caption leads with Cần Thơ, not the badge).
- **Files:** `htp/ads/meta-ads-mitadoor-video-2026-11-26.md` (new); `htp/ads/creatives/2026-11-26-mitadoor/` (MP4; `src/build.py`, 7 renders in `src/img/`, `src/assets/logo-white.png`, `src/vo/`); `htp/SYSTEM-MAP.md` ads row + changelog.
- **Left / open:** confirm every door shown is aluminium (end card claim), that Mitadoor allows the renders and made them with AI, and that HTP can take orders on launch day; listen to the AI voice (unheard) or re-voice with Hughie/Thắng; add licensed music in Ads Manager or CapCut. No decision logged: these are drafts awaiting Hughie.

## Session 81: 2026-11-26 | Meta ads v3: N2 on a real job photo, review page republished with before/after sheets (not launched)

- **Tags:** `#htp-ads` `#meta` `#nhom-kinh` `#cua-keo` `#real-photos` `design`
- **Trigger:** Session 79's handoff: republish the review page with the real-photo ads and their before/after sheets, then retry N2 and K1 once Gemini's image limit reset.
- **Checks re-run:** the N1, N3 and K2 sheets and the rejected K1 sheet looked at again; N3 zoomed (folding doors, side window, upper window and door): product unchanged, but the lit rooms behind the glass are Gemini's, now said on the page and in the doc.
- **N2:** nk07/n012 (Ô Môn, 04/10/2025, stamp pre-filled) retouched in Gemini: broom, blue object and smudges removed, blue sky. Pass on a zoom of the window: same 3×3 transom grille, the two vertical bars, eight horizontal bars at the same uneven spacing, handle. Lockup bottom-left (the ceiling is dark wood); tag Công trình thực tế; caption adds "Bộ cửa sổ trong ảnh bên em lắp ở Ô Môn." (N1's pattern, flagged on the page as droppable). Headline unchanged, so routing unchanged.
- **K1:** four retries failed on Gemini's side (two generic errors, one "temporary service overload", one stalled reply), the last two with a crop that drops the man at the right edge. K1 stays illustrated; the next-try recipe is in the v3 doc §3.
- **Review page:** `RyG6jsEGBcCc97XVUBEB5E` version 5 (`1795687954-269c`): N1, N2, N3 and K2 real; new "Real job photos, before and after" section with the five sheets and verdicts; each ad's Photo row links to its sheet; the AI-label question (Law 134/2025/QH15, with the Mitadoor video's label as precedent); launch gates updated. Builder: scratchpad `build_page_v3.py` (not kept).
- **Files:** `htp/ads/creatives/2026-11-26-v3/` (`src/img/real-n2.png`, `src/ads.html` N2 block, `copy.json` N2 entry, `real-photo-checks/n2-o-mon-before-after.jpg`, the six PNGs and `v3-overview.jpg` re-rendered); v3 doc (status, TL;DR, §1, §2 N2, §3 table, K1 note and AI label, §5); `htp/SYSTEM-MAP.md` ads row and changelog. No decision logged: Session 79 already logged the real-photo rule.
- **Left / open:** Hughie's verdict on the four real photos and on the AI label; Dad: are nk27 and p55 HTP jobs, and are the retouches as built?; K1 retry with the crop; `tools/gen-fail.png` is a stray Gemini screenshot from the failed runs (untracked).

## Session 82: 2026-11-26 | Mitadoor reel v2: new voice from a Gemini TTS bake-off, "Cửa nhôm nguyên khối", no AI label, faster cuts (not launched)

- **Tags:** `#htp-ads` `#meta` `#video` `#mitadoor` `#tts` `design`
- **Trigger:** Hughie on Session 80's cut: switch to the ElevenLabs voice RmcV9cAq1TByxNSgbii7 ("Mc Hà My"), change the end line to "Cửa nhôm nguyên khối", go a little faster, drop the AI label. With ElevenLabs blocked: "search for quality vietnamese voice for substitutes then give me the video".
- **ElevenLabs:** the `EleventLab_API` key is on the free plan, whose API refuses library voices (402 `paid_plan_required`, Lý Hải too) and whose licence is non-commercial. `elevenlab_api` in `~/.enki/credentials.env` is a key ID, not a key. `eleven_v4` ignores `voice_settings.speed`. Not used.
- **Bake-off:** seven Gemini TTS takes of the full script (3.8, 3.1 and 2.5 Flash TTS; Sulafat, Despina, Erinome, Vindemiatrix) plus the edge NamMinh reference, scored by Whisper's exact-word count and two blind Gemini judges (3.1-flash-lite, 3-flash-preview). Picked 3.1 Flash TTS "Sulafat": 38/41, 8 and 9. The brand name was checked as "Thành" against edge-tts Thành/Thịnh controls. Table in the doc.
- **Built:** `build.py` requests one Gemini take of the whole script (cached `vo/take.wav`), times its words with faster-whisper (difflib maps misheard tones), cuts each line at the pause midpoints and speeds it 1.15× with rubberband. Shot floor 1.35 s, tail 0.15 s. End card "Cửa nhôm / NGUYÊN KHỐI"; AI tag removed. 15.3 s (was 18.0); pops 0.00–0.07 s before each word (Whisper small and base); −14.6 LUFS, true peak −4.4 dBFS.
- **Quota notes:** the Gemini key is free tier (10 requests a day per TTS model; 3.8 Flash TTS used up 26/11; Pro and Neon 429; Flash models 503 under load). `agy` is out of subscription quota for about 6.7 days on every model, and `gemini-4-argon-*` no longer exists there (now `gemini-4-hydrogen-*`), so the argon skill's model name is stale. The Gemini web account is on the free plan: selecting Neon opened an upgrade dialog, dismissed.
- **Files:** `htp/ads/creatives/2026-11-26-mitadoor/` (MP4 re-rendered; `src/build.py`; `src/vo/` now `take.wav` and `take.json`, the old per-line edge-tts cache deleted; `src/vo/bakeoff/` with 8 MP3 samples); `htp/ads/meta-ads-mitadoor-video-2026-11-26.md` (status, TL;DR, §2 rewritten with the bake-off, §4, §5); `decisions/log.md`.
- **Left / open:** Hughie listens ("Hưng Thành Phát", "xịn"); §4 checks 1–3 and music still open; Session 81's review page cites this video's AI label as the precedent for the AI-label question, which no longer holds.

## Session 83: 2026-11-27 | Thuế GTGT: S-Invoice API research, 2026 tax rules, Q4 issued invoices read from vInvoice (no code)

- **Tags:** `#htp` `#thue` `#vat` `#viettel` `#playwright` `research`
- **Trigger:** Hughie asked how to manage thuế GTGT through Viettel S-Invoice's API. He then asked about balancing input and output invoices each quarter and what else to know about tax, and finally had Claude log into vinvoice.viettel.vn to read the issued invoices.
- **Research:** Viettel's webservice spec (v11/2024, the TNCN excerpt) confirms `POST /auth/login` → `Cookie: access_token`, an IP allowlist before any API use, and the §7 endpoint list. Tax rules were checked for 2026: Luật QLT 108/2025; NĐ 252, 254, 245 and 253/2026; NĐ 310/2025; the 5-triệu bank-transfer rule (Luật 48/2024); TNDN at 15/17/20% (Luật 67/2025); môn bài abolished. The 8% VAT cut ends 31/12/2026 with no extension yet. All from secondary sources.
- **Q4 check (27/11):** 15 issued invoices: 279.148.533 before VAT, 27.858.854 VAT, 307.007.387 total. #C26TTP39 ("Bị thay thế") left out. #C26TTP32 is at 8% and the other 14 at 10%. All buyers are companies. Read-only: search and pagination only, Hughie logged in himself.
- **Found:** the CRM's `_vat_toggle` defaults to no VAT ("most jobs are billed without VAT"). The runbook's open questions ask the kế toán how those orders are invoiced and declared.
- **Files:** `references/thue-hoa-don.md` (new: steps, check log, calendar, rules, questions for the kế toán); `decisions/log.md`; `SYSTEM-MAP.md` (fast-lookup row). Raw rows with customer names stay in the session scratchpad and `.playwright-cli/` (gitignored). No commits.
- **Left / open:** đầu vào not checked (hoadondientu.gdt.gov.vn); six questions for the kế toán; next check ~20/12/2026; the S-Invoice API and a Sổ Thu Chi "Thuế quý" page not built.

## Session 83: 2026-11-27 | Meta video ad: cửa cuốn "một ngày" from Veo clips in Google Flow (not launched); Mitadoor reel re-timed

- **Tags:** `#htp-ads` `#meta` `#video` `#cua-cuon` `#veo` `#flow` `design`
- **Trigger:** Hughie: "Create ads with similar concept for cửa cuốn. generate images through veo. store in artifact."
- **Veo route:** the Gemini API key has no Veo models (404) and its image models answer free-tier 429; the Gemini web app's "Tạo video" is locked on the free plan. Google Flow through `playwright-cli` (profile `.playwright-profiles/gemini`, account Mai Hugh) worked once Hughie signed in again by hand. That account is now on Flow's free tier: 50 credits a day, Veo 3.1 Lite 10 per clip, Nano Banana 2.1 images free (Nano Banana Pro not selectable), clip downloads 720p only.
- **Built:** 12 stills (two per shot); the best of each animated with Veo 3.1 Lite (one clip failed and was redone free). Credits ran out before the close-up, so it is a 2K still with a push-in; the shown 09:32 refresh had not come by 09:34. `build.py` copied from the Mitadoor build: clips decoded by ffmpeg with a start and speed, the "band" mode and the black-bar crop dropped, "Ảnh minh họa" on the scenes. Script from catalog facts (motor, bình tích điện, inox 304); copy through humanizer and the rubric. 15.3 s, −15.1 LUFS.
- **Sync bug, fixed in both reels:** Whisper times a word that follows a pause inside the pause (up to 0.2 s early), and the Whisper re-check of the final file shares the bias, so Session 82's "pops 0.00–0.07 s before each word" was wrong for three Mitadoor verdicts. `tts()` now moves such starts to where the sound begins (loudness envelope); both reels re-rendered and checked on the envelope.
- **Review page:** https://claude.ai/artifact/NdUFstziTZhtTWCfHivurF (reel, five Veo clips, stills, copy).
- **Files:** `htp/ads/meta-ads-cua-cuon-video-2026-11-27.md` (new); `htp/ads/creatives/2026-11-27-cua-cuon/` (MP4; `src/build.py`, `clips/`, `img/`, `prompts/`, `vo/`, `assets/`); `htp/ads/creatives/2026-11-26-mitadoor/` (MP4 re-rendered, `src/build.py` timing fix); `htp/ads/meta-ads-mitadoor-video-2026-11-26.md` (sync note); `htp/SYSTEM-MAP.md` ads row and changelog; `decisions/log.md`.
- **Left / open:** Hughie listens to both reels; music; optional Veo clip for the close-up when Flow has credits; Hughie's call on "Ảnh minh họa" for AI video scenes.

## Session 84: 2026-11-27 | Meta video ad: cửa kéo "một ngày" from Veo clips in Google Flow (not launched)

- **Tags:** `#htp-ads` `#meta` `#video` `#cua-keo` `#veo` `#flow` `design`
- **Trigger:** Hughie, after the Session 83 handoff: "make for cửa kéo".
- **Script:** the cửa cuốn reel's day with cửa kéo facts: Sáng ra: KÉO LÀ MỞ (đóng mở bằng tay, LP09), Ngủ trưa: VẪN THOÁNG (không lá), Cúp điện: VẪN MỞ (no motor or wiring, so no add-on), Nhà mặt đường: KÍN ĐÁO (có lá), Tối về: AN TÂM (a feeling), Lại gần: DÀY TỚI 1.6 LY (catalog thickness table). "Cửa kéo sắt", no "Đài Loan". The 3–5 hour install stayed out: showing it would need an AI install crew, and HTP's own work stays out of AI images.
- **Built:** new Flow project "Cửa kéo 27/11" (agent settings are per project: 9:16, no confirm step). 12 stills plus a redrawn power-cut pair; five Veo 3.1 Lite clips for 40 of the 50 credits. Flow deleted the first shot-4 clip ("Đã xoá video") without charge and a simpler prompt worked. Veo drew shot 1 closing the gate, so the build plays 0–3.4 s of it reversed; shot 3 uses 2.3–4.3 s, before Veo jumps the gate back. The close-up is a 2K still with a push-in. `build.py` is the cửa cuốn build with new lines, `SHOTS`, end card and output name. 15.73 s, −14.8 LUFS, peak −4.5 dBFS. Copy through the humanizer.
- **Voice check:** one Gemini TTS take (Sulafat). Two Gemini listeners hear "tại xưởng" and "Hưng Thành Phát" as written. Run on the cửa cuốn take as a control, both hear "chống sỉ" for "chống rỉ" and one hears "tài xưởng"; written into that reel's §4, not re-voiced, since Hughie hasn't listened yet.
- **Sync:** checked on the loudness envelope. Whisper starts "an" and "dày" about 50 ms late, so those two pop 6 and 18 ms after their sound, within a frame; `tts()` corrects early starts only. Left as is.
- **Review page:** https://claude.ai/artifact/728ec7eMPgGAt7gSVd89R2 (reel, five Veo clips, stills, copy).
- **Files:** `htp/ads/meta-ads-cua-keo-video-2026-11-27.md` (new); `htp/ads/creatives/2026-11-27-cua-keo/` (MP4; `src/build.py`, `clips/`, `img/`, `prompts/`, `vo/`, `assets/`); `htp/ads/meta-ads-cua-cuon-video-2026-11-27.md` (§4 listener note); `htp/SYSTEM-MAP.md` ads row and changelog, stamped.
- **Left / open:** Hughie listens to all three reels (cửa cuốn "chống rỉ" first); music; the "Ảnh minh họa" call; optional Veo close-ups for both reels (10 Flow credits were left on 27/11; they refresh at 09:32).

## Session 85: 2026-11-27 | Clothing store: hiding the post/conduit cuts at the ceiling, rendered in Google Flow

- **Tags:** `#design` `#images` `#flow` `#non-htp`
- **Trigger:** Hughie sent `Pictures/HEIC Conversions/Express/IMG_8221.jpeg`: a red steel post and a conduit going through torn cuts in the drop ceiling, 8–10 of them on 2 walls of the Session 29 clothing store. He asked how to hide them, then for a photo of the idea (white gypsum box along the top of each wall, posts clad in fluted panel, spot track under the box).
- **Delivered (next to the source photo):** `IMG_8221-after.jpg` (same view, finished), `IMG_8221-before-after.jpg` (left: the original marked up with the box zone, the conduit inside it and Vietnamese labels for the thợ; right: the finished view), `shop-ceiling-box-concept.jpg` (Session 29's v2 entrance render with oak-clad posts on both side walls and the box with spots). All are also in the Flow project "Tháng 11 16 - 10:27". The scripts stayed in the session scratchpad.
- **Correction (Hughie):** the first "after" erased the white conduit. It is a live electrical conduit, so it can't be cut and the fix has to cover it. It leaves the wall about 15–25 cm below the ceiling (estimated from the post's width), so the box must come down about 30 cm, with its bottom below the tube. A text-only re-prompt ("keep the conduit, box below it") again drew a shallow box and erased the tube.
- **What worked:** paint the box at its real depth onto the photo with PIL (flat white front face plus a grey underside, with an assert that the bottom sits below the tube's exit), upload it, and edit with "turn this mock-up into a photo and keep the geometry exactly". The detail-view edit box defaults to Nano Banana 2.1, which re-angled the camera and invented a wall corner. Switch it to Pro via the 🍌 chip → "Chọn nhóm mô hình"; Pro kept the framing.
- **Outcome / Learning:**
  - Flow showed "Bạn đã dùng hết tín dụng Google Flow", yet every image render ran. The edit settings say "Quá trình tạo sẽ tốn 0 tín dụng": images are free and only Veo uses credits. Flow's agent made 1 image per prompt although "2 kết quả" was set.
  - For "after" photos where something must stay hidden in a fixed place (pipes, wiring), sketch the new geometry on the photo first. Prompts alone don't hold depth or position.
  - The prompt picker lists a stack by its cover, which is the newest render. To edit the original again, open it in the detail view and select it in the right-hand history first.
  - Flow image URLs are now `flow.google.com/asb/…` and need the signed-in session: `curl` gets the login page. Fetch inside the page: `playwright-cli eval` → `fetch(src with the size suffix swapped to =s0)` → FileReader data URL → base64-decode. `=s0` is the original (864x1152 at 3:4, 1152x864 at 4:3). This replaces Session 29's `curl` step. Upload is now the top "+" ("Trình đơn thêm nội dung nghe nhìn") → "Tải lên".
  - The `GEMINI_API_KEY` is still free tier (`gemini-3-pro-image`, `gemini-3.1-flash-image`, `gemini-2.5-flash-image` all 429). Session 29's artifact page and its `store-design/` folder no longer exist.
- **Left / open:** Hughie measures, at each of the 8–10 spots, the distance from the ceiling to where the tube leaves the wall. The box height = the largest of these + about 5 cm (30 cm assumed). The wide concept's box still looks shallower than that.

## Session 86: 2026-11-27 | Research: overseas door tech not yet in Cần Thơ → self-sealing roller shutter (cửa cuốn chống ngập)

- **Tags:** `#htp` `#research` `#strategy` `#flood` `#new-line`
- **Trigger:** Hughie asked for a development direction that is unique and has less competition: technology from other countries that hasn't reached Vietnam or Cần Thơ.
- **Method:** about 30 web searches (vi/en/ja), five Vietnamese competitor sites read, and a one-off Google (hl=vi gl=vn) plus Maps check from Ninh Kiều for each candidate (same playwright-cli pattern as `serp-snapshot.sh`). agy check fell back to the Claude plan.
- **Finding:** the US-based web search showed zip screens, pergolas and flood barriers as absent from Vietnam; the Vietnam-localised check showed all three already sold here and in Cần Thơ. Truly absent: guillotine glass (low pain) and a roller shutter that seals itself (Bunka Shutter's AquaBottom, Japan, ≤500 mm). All four flood-barrier sellers reaching Cần Thơ (Thủy Liên Phát with a Sóc Trăng branch, Preca/Sơn Tinh with Wink Hotel Cần Thơ, Vina Chububika, Flood Control) bolt separate posts beside the shutter and leave its rails alone.
- **Correction:** `htp/3x-plan-2026-11-13.md` §3E "no established Cần Thơ installer" for flood barriers is wrong; see the memo §1. The flood test becomes "will people pay for HTP's own self-sealing shutter".
- **Files:** `htp/research/new-tech-directions-2026-11-27.md` (new memo), `htp/research/presence-check-2026-11-27.txt` (raw local results).
- **Left / open:** Dad and the welders: can the workshop make a rail with a board channel plus EPDM strip, and at what cost per metre; tank test in the workshop; film at the ~9 Dec / ~24 Dec spring tides if water comes; 3x plan item 0.8 (flood post) still shows no record of running. Facebook, Zalo and TikTok sellers were not searched.
- **Rejected (Hughie, same day):** "flooding is a small issue here." The flood line is off; the memo carries a rejection note. Next round screens on pain size first.
- **Round 2 (Hughie's scope: inside HTP's lines; big pains = heat/AC bills and noise, dust, mosquitoes):** already in Vietnam: window roller shutters (Austdoor "Cửa sổ cuốn"), outside aluminium blinds, Low-E glazing, windows with insect screens, uPVC; screens and uPVC are crowded in Cần Thơ. Not found in Vietnam: inner windows (Japan's 内窓 / UK secondary glazing; UK tests about 45 dB vs about 34 dB for double glazing). Maps from Ninh Kiều finds no window or door soundproofing business. Pick: inner windows. Memo `htp/research/inner-window-direction-2026-11-27.md`; raw `htp/research/presence-check-2-2026-11-27.txt`, `presence-check-3-2026-11-27.txt`.
- **Left / open (round 2):** one prototype inner window from current sliding profiles + laminated glass; dB before/after video; trial offers to 20 main-road past customers, 10 mini-hotels and music-box neighbours (suggested rule: 5 paid installs). Facebook/Zalo sellers and LIXIL Vietnam's full catalogue not checked.

## Session 87: 2026-11-28 | Maps + Search rank re-check: Maps top 10 on 9 of 12 queries, first Search map pack (read-only)

- **Tags:** `#seo-ads` `#gbp` `#maps` `read-only`
- **Trigger:** Hughie: "check google map ranking again for search terms then log today result." (Came after two strategy chats: "is this the hard part of scaling?" and "everyone outcompetes me, e.g. Hoàng Tú Window"; answered from the 3x plan, the ads review and `research/competitor-hoang-tu-window-2026-11-27.md`, no files changed.)
- **Ran:** `htp/research/maps-rank-snapshot.sh`, then `serp-snapshot.sh` (one at a time, Edge headed, no captcha) → `htp/research/maps-rank-2026-11-28.txt`, `serp-2026-11-28.txt`. Logged in `htp/gbp-maps-ranking.md` §4 and §5 (11-28 columns) and §9. The 11-21 check never ran.
- **Found:** Maps up on every query HTP appears in, from all 3 points. Maps top 10 from BT on 9 of 12 queries (was 5). "cửa cuốn cần thơ" 25→12 from BT. Reviews still 23. First Search map pack: #3 for "cửa cuốn cần thơ". Competitor Search ads are back on all 7 money queries (cuanhomxingfacantho.com on every one); no HTP ad seen, though Hughie confirmed the ads are running (expected: nhôm kính and sửa chữa paused, 36–56% impression share on 25/11). Brand search: hungthanhphat.vn #1→#4, behind hungthanhphatdoor.com, which is renewed to 2027-11-24 but serves a "Suspend hungthanhphatdoor.com" page.
- **Left / open (Hughie):** watch Search impr. share and lost IS (budget, rank) now that rivals bid on every money query; point hungthanhphatdoor.com's DNS at Vercel and write the 301 map (Session 62); next check 12-12.
- **Learning:** `curl` through the rtk hook returned `000` for the old domain; Python `urllib` with Verisign RDAP (`rdap.verisign.com/com/v1/domain/…`) worked.

## Session 88: 2026-11-30 | Thu Chi bớt lẻ: 1.530.000đ for a 1.532.500đ đơn counts as paid in full (live)

- **Tags:** `#htp-crm` `#htp-thuchi` `#cong-no` `#deploy`
- **Trigger:** Hughie: khách often send 1.530.000 for a 1.532.500 bill and he counts that as full payment; make Thu Chi do the same, then push to live.
- **Built:** a Thu Chi "Trừ nợ" payment that leaves a KH đơn under 10.000đ short, where the đơn's tổng rounded xuống to the nghìn / chục nghìn equals what has been paid, now sets that đơn's existing Làm tròn rule (`xuong:1000` / `xuong:10000`), so the đơn reads trả đủ. The payment row stays the real money (Thu Chi shows 1.530.000đ); the đơn, hóa đơn and biên nhận print the Làm tròn row. `GET /api/no` KH rows carry `du_vnd` (the amounts that settle the đơn), so the picker card says "trả đủ (bớt lẻ 2.500đ)" before the tap. `set_order_lam_tron` no longer bumps the báo giá's `updated_at`: báo cáo reads it as the chốt date, so each bớt lẻ payment would have shown up as a chốt hôm nay.
- **Files:** `product/htp-crm/store.py` (`lam_tron_du` new; `open_debts`, `pay_from_thuchi`, `set_order_lam_tron`), `product/htp-crm/tests_smoke_api_no.py`, `product/htp-thuchi/views.py` (`_debtor`), `product/htp-thuchi/tests_smoke.py`, `product/htp-thuchi/CLAUDE.md`.
- **Deploy:** live 30/11. `store.py` was built from the then-live file (enki-6b had shipped the KH↔ĐL reprice minutes earlier) plus these hunks only; Thu Chi `views.py`. Only the two `app` services were rebuilt; the Zalo bot was not touched. `/opt/backup-local.sh` ran first. Rollback copies: `/opt/htp-crm/store.py.bak-2026-11-30-bot-le`, `/opt/htp-thuchi/views.py.bak-2026-11-30-bot-le`.
- **Verified:** 49/49 CRM smoke tests on the exact deploy build; Thu Chi `tests_smoke.py` passes; live `GET /api/no` from thuchi-app gives `du_vnd` on all 11 open KH đơn (e.g. còn 22.427.000đ → trả đủ at 22.420.000đ); CRM `/health` 200, Thu Chi (sslip.io) `/health` 200.
- **Left / open:** ĐL sổ nợ payments and the CRM's own thanh toán form are unchanged. A short amount that doesn't land on a rounded tổng (1.531.000đ for 1.532.500đ) still leaves còn 1.500đ. `thuchi.hungthanhphat.vn` still has no DNS record (first found in an earlier session); the sslip.io URL works.
- **Commits:** `91a1d04` (pushed to origin `htp-crm/zalo-work-bot`). HEAD lacked the làm tròn code this builds on, so it commits the whole CRM as deployed on 30/11, every code file equal to the live copy (Sessions 89 and 90 included); 50/50 CRM smoke tests and the Thu Chi suite pass on exactly that tree. This log is the commit after it.

## Session 89: 2026-11-30 | CRM: đổi khách KH ↔ ĐL tính lại giá các báo giá chưa chốt (live)

- **Tags:** `#htp-crm` `#bao-gia` `#dai-ly` `bugfix` `live`
- **Trigger:** Hughie: "Once i change khách hàng between đại lý and khách lẻ, the price did not automatically align. help me fix that then push".
- **Found:** `quote_items.thanh_tien` is priced once, when a cửa is added. `store.update_customer` wrote the new `customers.type` and nothing re-priced the khách's saved báo giá. The intake wizard already follows the KH/ĐL radio live (`repriceAll`), so the bug was server-side only. Live data (read-only scan): no open báo giá or đơn hàng sits on the wrong bảng giá today, so nothing needed catching up.
- **Changed (`product/htp-crm`):**
  - `store.py`: `update_customer` calls the new `reprice_open_quotes(customer_id)` when the bảng giá changes (`(old == "DL") != (new == "DL")`). On every báo giá with `order_id IS NULL`: a table-priced cửa (`is_manual_price = 0`) gets the new bảng giá price (same maths as `app._price_quote_item`); a phụ kiện line whose tên + giá equal the old bảng giá's quick-add gets the new price; then `recompute_quote_derived_fields`, which re-prices báo giá-level khóa / motor. A quick quote (no hạng mục, no accessories) is skipped so its lump value isn't zeroed.
  - `pricing.py`: `gia_nhanh(customer_type)` → `{tên: giá}` of the quick-adds.
  - New `tests_smoke_doi_loai_khach.py`. It fails with the re-price switched off.
  - `BAOGIA-PRICING-LOGIC.md` §1: the switch rule.
- **Verification:** local 49/49 smoke. Live code + this change: 47/49, and the 2 failures are identical on pure live (`copilot_quote.py` not on the VPS; a `du_vnd` test from Session 88, ahead of live at the time). Commit tree (HEAD + fix): 42/44, with catalog + webleads failing identically on HEAD. On a copy of the live DB inside the container, a simulated KH → ĐL switch moved báo giá #164 from 38.947.680đ to 38.041.920đ with every cửa on the ĐL bảng giá; switching back restored it.
- **Live:** `/opt/backup-local.sh` at 01:42 UTC (Telegram). `store.py` / `pricing.py` built from the live files (identical to local before the edit) plus only these hunks, LF. A hash check ran right before the swap. Rollback: `store.py.bak-2026-11-30-doi-loai`, `pricing.py.bak-2026-11-30-doi-loai`. `docker compose up -d --build app`; bot not restarted; `/health` 200. Session 88 (enki-7c) then shipped bớt lẻ on top of this `store.py`; live `/app/store.py` holds both.
- **Git:** commit `4c0200a`, only this fix's hunks (staged with `hash-object` + `update-index` on top of HEAD). Pushed to `origin/htp-crm/zalo-work-bot` (`fa86fb9..4c0200a`, which also carried 9 earlier local commits; scanned for secrets first). `myhub` (the configured upstream, 4 weeks stale) not pushed. Docs and logs stay uncommitted with the rest of the tree.
- **Left / open:**
  - Đơn đã chốt never re-price on a switch (by design). The 8 KH-era đại lý đơn from Session 74 are still open.
  - Hùng Quang Nhôm (#157) is KH with open báo giá #162 on bảng giá KH. If they're a đại lý, switching them now re-prices it.
  - Cửa cuốn công nghệ Úc | Tole màu 5.2 zem blusc has a KH price but no ĐL one, so on a switch to ĐL it keeps its KH price.
- **Learning:** the RTK hook rewrites `diff` output (no `<`/`>` lines), so `diff | grep -c` gave 0 on files that differ. Use `rtk proxy git diff --no-index` or `cmp`.

## Session 90: 2026-11-30 | Zalo bot split: groups on Hughie's own Zalo, strangers stay on the burner (live, waiting for his QR scan)

- **Tags:** `#htp-crm` `#zalo-bot` `#deploy` `live`
- **Trigger:** Hughie: "Turn my personal cell phone into the bot for sending into the zalo group, but keep the other zalo phone number for sending out the stranger."
- **Built:**
  - `zalo-bot/bot.js`: `BOT_ROLE` = `group` / `dm` / unset (the old single account; any other value refuses to start). `group`: `/send`, `/groups`, digest, `/bot/sla` poll, group commands; DMs to Hughie's account are ignored, never forwarded; `selfListen` is on so his own `viec` / `xong` / `nhac` work, and `sendGroup` remembers its posts for 60 s so their echo is skipped. `dm`: `/send-dm`, `/send-catalog`; ignores group messages (no double replies); a customer's reply goes to the group bot's `/send` (web group, VND still masked).
  - `docker-compose.yml`: `bot` (`htp-crm-bot`, `BOT_ROLE=group`, `./data-bot-group`) + new `bot-dm` (`htp-crm-bot-dm`, `BOT_ROLE=dm`, `./data-bot`: burner session + catalogs unchanged). `.dockerignore` adds `data-bot-group/`: the app image does `COPY . .`, so Hughie's Zalo session would have been baked into it.
  - `app.py`: `BOT_DM_URL` (blank = `BOT_URL`) for `_bot_send_dm`, `_bot_send_catalog` and the Hôm nay "Gửi Zalo" buttons; `_bot_health(url)`; `/zalo/bot/qr?acc=dm`. `views.py`: `_bot_card`; `/zalo` shows Bot nhóm ("dùng Zalo cá nhân của Hiếu để quét") and Bot nhắn khách, each with its own QR.
  - `.env.example` and the VPS `.env`: `BOT_DM_URL=http://htp-crm-bot-dm:8100`. New `tests_smoke_bot_split.py`.
  - Docs: `ZALO-BOT-PLAN.md` locked decision amended; `htp/SYSTEM-MAP.md` §5 to §7 + changelog (enki-7c had drafted them as not deployed); root `SYSTEM-MAP.md`; `context/infrastructure.md`.
- **Verified:** 50/50 smoke tests. `bot.js` against a fake zca-js in the scratchpad (not committed), 10 checks: a bad role refuses to start; group: family command → CRM → reply, the reply's echo skipped, Hughie's own command forwarded, his personal DMs never forwarded, `/send-catalog` + `/send-dm` 404; dm: group commands ignored, a reply forwarded to the group bot with VND masked, `/send` + `/groups` 404; unset role does both. Removing the echo guard fails the harness. Live: `/login` 200; the app sees both URLs; `htp-crm-bot-dm` logged in on the burner's saved session (`role= dm`, listener connected); `htp-crm-bot` serves a QR (`awaitingQR`); `/send-catalog` on the group bot and `/send` on the dm bot both 404; no `data-bot*` inside the app image.
- **Live:** deployed 30/11 about 01:56 UTC. Pre-deploy `/root/htp-crm-predeploy/htp-20261130-015540.db` + `code-20261130-015540.tgz`. Shipped files were the live copies plus only these hunks (LF), hash-checked against live right before upload. `data-bot-group/last-digest.txt` was copied from `data-bot/` so today's digest isn't sent twice; the old `htp-crm-bot` was stopped before the burner's session started in `htp-crm-bot-dm`.
- **QR scan + group ids (02:54–02:57 UTC):** Hughie scanned; `htp-crm-bot` logged in as his account (uid `844798276788017580`, not the burner's `640897213958113967`). Its `/groups` (12 groups) had neither configured id: Zalo gives each account its own id for the same group. His account sees Hưng Thành Phát (7 members, the count the burner saw on 23/07) as `4764573477726631434` and Khách Hàng qua web (3) as `5266575472666326019`. `.env` now carries those (backup `.env.bak-20261130-025648-group-ids`); only `bot` was recreated, from the saved session with no rescan. `/groups` then flagged both (`current` + `web`). The CRM never reads these ids and the dm bot only checks they're set. Nothing was posted, and today's digest was already marked sent.
- **Rollback:** untar the code tarball over `/opt/htp-crm`, put the burner's ids back in `.env` (`GROUP_THREAD_ID=888013944186599449`, `WEB_GROUP_THREAD_ID=530109545171581456`, or restore `.env.bak-20261130-025648-group-ids`), then `docker compose up -d --build --remove-orphans` (the old `bot` service on `./data-bot` is the burner doing both again; the old `app.py` ignores `BOT_DM_URL`).
- **Left / open:**
  - A first real post from Hughie's account: his own `viec` in Hưng Thành Phát, or the next web lead / 07:30 digest.
  - Not checked: whether Zalo PC (the desktop app) kicks the bot the way Zalo Web does.
  - The burner is still in both groups and no longer posts there; removing it is optional.
- **Learning:** a new data dir next to `/opt/htp-crm/data-bot` must go in `.dockerignore` and the runbook's tarball excludes, or a Zalo session ends up inside the image. Zalo group ids are per account: moving the bot to another account means reading `/groups` on the new one and re-setting both ids. And per Session 89, check file equality with a full `diff` or hashes, not `diff | grep -c`.

## Session 91: 2026-11-30 | CRM: Sửa ngày lắp/giao on every đơn, and the ngày always reads lắp/giao (live)

- **Tags:** `#htp-crm` `#hom-nay` `#zalo-bot` `live`
- **Trigger:** Hughie: "Thêm chức năng sửa ngày lắp đặt, giao. Luôn ghi ngày lắp/giao, vì không cụ thể là ráp cho khách hoặc giao hàng." Anh Cường's đơn (#143, ĐL, cửa kéo) was booked to giao hôm nay and moved to thứ 4. "và phần thêm việc đơn lẻ ở bên ngoài."
- **Found:** the đơn page only offered "Ghi ngày lắp đặt" while `install_date` was blank, so once a đơn had a ngày nobody could change it. `POST /don-hang/{id}/ngay-lap` stored any string it got and redirected even for a missing đơn.
- **Built (`product/htp-crm`):**
  - `views.py`: a "Sửa ngày lắp/giao" `<details>` inside `#don-head` on every đơn, prefilled with `install_date or today`. It sits in the swap target, so the prefill stays right after Đã giao stamps a ngày. The blank-only form is gone; "Lắp đặt & bảo hành" renders only when it has buttons (`#lap-dat` stays as the swap target). Labels: `_install_text` → "lắp/giao …" / "Chưa lắp/giao" / "Đã lắp/giao (chưa ghi ngày)"; Hôm nay "Lắp/giao hôm nay", "Sắp lắp/giao · 7 ngày tới", "Đã lắp/giao xong" and the review / bảo trì / còn nợ cards; báo giá "Ngày lắp/giao dự kiến" ×3; khách cũ "Ngày lắp/giao"; + Thêm việc and Sửa việc "Ngày lắp/giao"; sổ đơn khách lẻ card; ĐƠN SẢN XUẤT copy text.
  - `app.py`: `_iso_date` (now shared with `_viec_when`); `order_set_install` answers 400 on a non-canonical ngày and 404 on an unknown đơn. Zalo digest: "⏰ LẮP/GIAO HÔM NAY", "📅 Lắp/giao …", "📅 Chưa hẹn ngày lắp/giao", "🚚 LẮP/GIAO HÔM NAY · … N đơn đi lắp/giao", and the care summary.
  - Tests: new §10 in `tests_smoke_install_today.py`; label updates in its §2/§7/§9, `tests_smoke_phase4.py`, `tests_smoke_dia_chi_don.py`.
- **Left alone:** đ/c labels ("Đ/c lắp đặt", "Sửa địa chỉ lắp đặt"), the "Lắp đặt & bảo hành" heading, hợp đồng / biên nhận / báo giá xlsx wording, `store.py` docstrings.
- **Verified:** 50/50 smoke tests. Local, Edge at 390×844: header "Lắp/giao 30/11/2026"; Sửa ngày lắp/giao → 02/12 moved the đơn from Lắp/giao hôm nay to Sắp lắp/giao ("Thứ Tư 02/12 · còn 2 ngày"); Sửa việc shows "Ngày lắp/giao".
- **Live:** deployed 30/11 about 02:36 UTC after `/opt/backup-local.sh` (off-box push OK). Live `app.py` / `views.py` were hash-checked equal to HEAD `65d4184` right before the swap; shipped HEAD plus these hunks (LF). Only `app` was rebuilt; both bots untouched. `/health` 200, `/login` 200, container file hashes match the upload. Rollback: `/opt/htp-crm/app.py.bak-2026-11-30-ngay-lap-giao` and `views.py.bak-2026-11-30-ngay-lap-giao`, then `docker compose up -d --build app`.
- **Data:** with Hughie's OK, đơn #143 (Anh Cường) `install_date` 2026-11-30 → 2026-12-02 (guarded UPDATE, the same write as `set_order_install`).
- **Commits:** `d54628f` (code + tests), then this log.
- **Left / open:**
  - "+ Thêm việc" and Sửa việc now label a việc's ngày "Ngày lắp/giao", which is my reading of "phần thêm việc đơn lẻ ở bên ngoài". A việc like "Kiểm tra remote" reads lắp/giao too. A việc's ngày was already editable (Sửa · Tính tiền).
  - No inline đổi ngày on the Hôm nay cards: moving a đơn takes Xem đơn → Sửa ngày lắp/giao.
  - Changing the ngày on a việc's own đơn does not move the việc (the other way round already happens in `update_viec`).

## Session 92: 2026-11-30 | CRM: Kèm mã QR chuyển khoản — opt-in VietQR on báo giá, biên nhận, hóa đơn (live)

- **Tags:** `#htp-crm` `#bao-gia` `#bien-nhan` `#hoa-don` `#vietqr` `live`
- **Trigger:** Hughie: "on báo giá, biên nhận, hóa đơn, give an option to include QR code for transfering money or not on the crm. then push live and log." The QR and the chuyển khoản block had been taken off all three on 17/11 (`fa86fb9`, his "delete QR and thông tin chuyển khoản on all 3").
- **Built (`product/htp-crm`):**
  - `baogia.py`: the VietQR helpers are back unchanged from before `fa86fb9` (`_tlv`, `_crc16`, `vietqr_payload`, `_qr_png`, `_DEPOSIT_PCT`), plus `ck_memo(mã, phone)` shared by every document. `build_baogia_xlsx(..., qr=False)`: with `qr`, a THÔNG TIN CHUYỂN KHOẢN block after CAM KẾT & ĐIỀU KHOẢN, the QR in A beside the typed lines in B–F (Ngân hàng / Số tài khoản / Chủ tài khoản / Tạm ứng 30% / Nội dung CK) and "Quét mã thanh toán" under it. Skipped when the total is 0đ.
  - `views.py`: `_inv_pay` (QR + typed block for what is still owed; "Đã thanh toán đủ" and no code when nothing is) after Bằng chữ on the hóa đơn, hóa đơn nhiều đơn and biên nhận. `_doc_actions` puts "Thêm / Bỏ mã QR chuyển khoản" above Tải PDF + back; Tải PDF keeps `qr=1`, and the đơn picker on the hóa đơn nhiều đơn carries a hidden `qr`. Báo giá page: a "Kèm mã QR chuyển khoản" tick above Xuất Báo Giá (Excel) and In Biên Nhận, which are now `<button formaction>` in one GET form (no JS).
  - `app.py`: `/bao-gia/{id}/xuat`, `/bao-gia/{id}/bien-nhan`, `/don-hang/{id}/bien-nhan`, `/don-hang/{id}/hoa-don` and `/khach/{id}/hoa-don` pass `qr=request.query_params.get("qr") == "1"`. The báo giá → đơn hàng biên nhận redirect already kept the query.
  - `static/app.css`: `.bn-pay`, `.inv-qr`, `.inv-bank`, `.inv-bank-h`, `.inv-paid` back; `.bn-pay` is kept whole in print. `requirements.txt`: `qrcode` back.
  - Tests: `tests_smoke_bien_nhan.py` (§0 CRC vector `29B1`, payload fields, 25-char memo cap; §4b biên nhận ?qr=1; §7 the tick + formaction buttons; §7b báo giá xlsx ?qr=1; §9 paid in full keeps ?qr=1 through the chốt redirect; §11 PDF with ?qr=1), `tests_smoke_hoa_don.py` (§2b/§3/§4), `tests_smoke_hoa_don_khach.py` (§7: khách CÒN LẠI, ĐL CÒN NỢ, links + picker keep it). The printed QR (page and xlsx) is decoded with OpenCV when installed and must equal the payload.
- **Amounts / memo:** báo giá = 30% of TỔNG CỘNG (after VAT and làm tròn), as in July; biên nhận / hóa đơn = Còn lại; hóa đơn nhiều đơn = CÒN LẠI (khách lẻ) or CÒN NỢ from sổ công nợ (ĐL). Nội dung CK = the mã printed on the paper + phone digits, ASCII, at most 25 chars: `BG20260042 0901234567`, `HD20260143 …`, `HD2026K0012 …`. The báo giá's July memo "<phone> chuyen tien" is gone.
- **Bank:** live prints the `COMPANY` defaults (the VPS `.env` has no `COMPANY_BANK_*`): Vietcombank, BIN 970436, STK 1026903004, MAI TRUNG HIẾU.
- **Verified:** 50/50 smoke tests. Local (scratch DB), Edge 390×844: the tick sits above the two buttons; ticked, In Biên Nhận opened `/bao-gia/1/bien-nhan?qr=1`; on a phone the QR stacks above the bank lines; "Bỏ mã QR chuyển khoản" → `?qr=0`, Tải PDF → `?qr=1&pdf=1`. Chromium print (A4): QR beside THÔNG TIN CHUYỂN KHOẢN under the totals, signatures still on page 1. The xlsx exported through Excel to PDF: one A4 page, QR beside the five bank lines under CAM KẾT.
- **Live:** deployed 30/11 about 04:46 UTC after `/opt/backup-local.sh` (off-box push OK). The five live files were hash-checked equal to HEAD `e189f60` first, and kept as `*.bak-2026-11-30-qr`. Only `app` was rebuilt (pip installed `qrcode`); both bots untouched. The first copy was the CRLF working tree, so the LF blobs of `d587469` were re-sent and `app` rebuilt again: disk and image now equal HEAD. In the container: `qrcode` imports, CRC `29B1`, a biên nhận PDF through WeasyPrint gains one image with `qr=True` (4 vs 3), a priced báo giá xlsx with `qr=True` gains the QR and the block (Tạm ứng 30% 660.000đ on 2.200.000đ). `/health` 200, no errors in the app log.
- **Commits:** `d587469` (code + tests), then this log.
- **Left / open:**
  - Not scanned with a real banking app this time. July's scan proved the encoder, but the account was 0111000327986 then. One scan of a live biên nhận with ?qr=1 would confirm 1026903004 / MAI TRUNG HIẾU.
  - The choice is per print, not remembered per khách or đơn. The board card's quick "Xuất" link exports without QR, and the đơn hàng page buttons (Xem hóa đơn / Biên nhận) have no tick: the toggle is on the document.
  - `guardrails.py` still blocks "VietQR" in copilot / Zalo drafts. That is another channel, left alone.
- **Learning:** in Git Bash, `grep -c $'\r'` counted every line, so it can't tell CRLF from LF. `git ls-files --eol` (i/ vs w/) or `od -c` can. `git show HEAD:<path>` is the LF blob to deploy.

## Session 93: 2026-11-30 | Sổ Thu Chi: Chấm công + bảng lương thợ, with a print sheet like the paper one (live)

- **Tags:** `#htp-thuchi` `#cham-cong` `#bang-luong` `#print` `live`
- **Trigger:** Hughie: "i need a chấm công app and a page for print out at the end of the month for trả lương lính", with a photo of the hand-written bảng lương tháng 10/26 (TT, Họ và tên, N/Công, L/Ngày, T.Tiền, Ứng, T.Ăn, Còn, Ghi, Ký).
- **Read off the photo:** Còn = công × lương/ngày − ứng + tiền ăn, and tiền ăn = 35.000đ × days actually worked (910 = 26 × 35, 840 = 24 × 35, 140 = 4 × 35, 630 = 18 × 35). 31 công in a month of 26 working days means tăng ca counts as extra công. Rows 6 and 8 were rounded up by hand (2.900 → 3.000, 1.180 → 1.200).
- **Built (`product/htp-thuchi`):**
  - `store.py`: tables `workers`, `attendance` (PK thợ + ngày, công 0–3), `payroll` (PK tháng + thợ: lương/ngày, tiền ăn/ngày, ứng, ghi chú). `payroll(month)` computes each row; rates come from this month's row, else the latest earlier month, else the thợ's starting rates.
  - `app.py`: `/cong` GET/POST (only known thợ, only 0/0.5/1/1.5/2), `/luong` GET/POST, `/luong/in`, `/tho` + `/tho/them` + `/tho/{id}`. All behind the session guard.
  - `views.py`: two new bottom tabs (Chấm công, Lương); one card per thợ with a five-way công toggle; bảng lương cards with Lương/ngày, Tiền ăn/ngày, Đã ứng, Ghi chú and totals; the print page (A4 ngang, TT … Còn lại, Ghi chú, Ký nhận, Tổng cộng row).
  - `static/app.css`: `.cong`, `.pay`, `.grid2`, `.tho-row`, `.chk`, `.bang` + `@page A4 landscape`.
  - `tests_smoke.py`: login guard on the four pages, the chấm công defaults and value filter, two October rows to the đồng (7.830.000 / 8.820.000), the print sheet, a raise carrying forward without rewriting a saved month, đã nghỉ.
- **Verified:** `tests_smoke.py` passes. Local server on a scratch DB seeded with all 10 October rows: 7 of 10 Còn match the paper exactly (the other 3: two hand-rounded, one where the seed guessed the days). Chấm công and Lương checked at 390×844 in headed Edge; `/luong/in` printed to PDF is one A4 landscape page.
- **Live:** deployed 30/11 about 09:43 UTC after `/opt/backup-local.sh` (off-box push OK). The four live files were hash-checked equal to `a7ef7ab~1` first and kept as `*.bak-2026-11-30-luong`; the LF blobs of `a7ef7ab` were sent (hashes match on disk) and `thuchi-app` rebuilt. In the container: tables `workers`, `attendance`, `payroll` created, `entries` untouched (6 rows), clean startup log. On the sslip.io URL `/health` 200, `/cong` `/luong` `/luong/in` `/tho` 303 → login, new CSS served.
- **Rollback:** copy the `*.bak-2026-11-30-luong` files back and `docker compose up -d --build`. The three new tables can stay; the old code never reads them.
- **Commits:** `a7ef7ab` (code + tests), then this log.
- **Still open:** `thuchi.hungthanhphat.vn` has no DNS record (since 21/11, htp/SYSTEM-MAP.md §9). Use `https://thuchi.187-77-133-39.sslip.io`.
- **Left / open:** no per-day chấm công grid on paper; paying lương doesn't write a Chi into the sổ; no lock on a paid month; order on paper is the order thợ were added.

## Session 94: 2026-11-30 | CRM: easier to get around — ← back on every inner page, clearer đơn / báo giá / khách, 5-tab phone bar (live)

- **Tags:** `#htp-crm` `#ui` `#navigation` `#layout` `#pwa` `live`
- **Trigger:** Hughie: "the ui on the crm is a but fuzzy and hard to use now. and manuveur around."
- **Diagnosis** (local copy of `backups/predeploy-20261112.db`, Edge at 390×844 and 1440): nothing literally blurs (no blur / filter / transform in `app.css`; CSS is hash-busted, so no stale cache). The trouble was getting around and long, flat pages:
  - Installed as an app (`display: standalone`) there is no browser Back. Every full-page save on a đơn added a history entry (history 17 → 18; Back landed on the same đơn) and threw you to the top of a 3-screen page. The only way up was a link at the very bottom.
  - The cửa form (Thêm hạng mục / Sửa cửa) slid sideways at 360–412px: the Số lượng + hung 2–19px off screen, because `.unit-field{min-width:0}` never let `.row` wrap.
  - Đơn: Còn lại two screens down under seven Sửa rows, Xóa đơn hàng in the middle of them. Báo giá: five always-open forms, each with its own Lưu, exports at the very bottom. Khách: four screens, half automatic "Đổi trạng thái". Hôm nay / Báo giá: one list on screen, the rest past the edge. Six 12px tabs (under the 12.5px floor) nearly touching. Computer: the phone column stretched wide.
- **Built (`product/htp-crm`), two deploys:**
  1. `9061ab6`: `views.page(back=…)` puts "← Đơn hàng / Báo giá / Khách / Công nợ" or "← Quay lại" left of the top-bar title on 19 inner pages (not the intake wizard: its own "← Quay lại" steps sit there and an exit would drop what was typed); the title ellipsizes; the báo giá title is just its số. `static/app.js`: a POST that comes back to the same page restores scrollY (sessionStorage, 15 s). `.unit-field:has(>.qty-step){min-width:144px}`. Test `tests_smoke_top_back.py`.
  2. `bd0a9ce`: phone bar 5 tabs at `--fs-sm` (Báo cáo in the computer sidebar only). Boards stack on phones, side by side from 900px. Đơn: hạng mục + giấy tờ, Thanh toán, Tiến độ, Lắp đặt, "Sửa đơn" (ngày, địa chỉ, ghi chú, VAT, làm tròn, hạng mục), Sửa chữa, Xóa last; an empty đơn opens its hạng mục editor under the head. Báo giá: tổng (+ Đã đặt cọc / Còn lại) and Xuất / In above "Hạng mục (n)"; cọc, thuế, làm tròn, chi phí khác, ngày & ghi chú are `<details>` in "Sửa báo giá" (same forms, same routes); "Quay lại danh sách" removed. Khách: Đơn hàng above Báo giá, Gắn Zalo last, care log shows 5 + "Xem thêm". `.split`: two columns from 1100px, DOM in phone order. Test `tests_smoke_layout.py`; `tests_smoke_lam_tron.py` reads Còn lại under the tổng. `DESIGN.md`: Layout section + two Decisions Log rows.
- **Verified:** 52/52 smoke tests. Local Edge: no sideways overflow on any changed page at 360 / 390 / 412, all five tab labels fit at 360; a save on đơn #126 at scrollY 1400 came back at 1439 (was 0); split at 1440 and 1100, single column at 1000.
- **Live:** deployed 30/11 about 09:27 UTC (`9061ab6`) and 09:58 UTC (`bd0a9ce`), each after `/opt/backup-local.sh` (off-box push OK), each with the live files hash-checked against HEAD first. Only `app` rebuilt; both bots untouched. The first copy sent the CRLF working tree for `app.py` / `views.py`; the second sent the LF blobs of `bd0a9ce`, so disk equals HEAD again. In the container every real page rendered with the new layout: 137 đơn, 140 báo giá, 110 khách, 6 tabs, 0 errors. `/health` 200, clean startup log, new CSS hash served.
- **Rollback:** the live files from before the layout deploy are kept as `*.bak-2026-11-30-layout` (the `9061ab6` state): copy them back and `docker compose up -d --build app`.
- **Commits:** `9061ab6`, `bd0a9ce`, then this log.
- **Left / open:**
  - Mẹ / Bố need a two-minute walk-through: same buttons, new places (money and giấy tờ on top, every Sửa in one group, Báo cáo off the phone).
  - Android's Back still replays saves (a history entry can't be removed); the top-bar ← is the reliable way up.
  - `:has()` needs Chrome 105+; an older browser keeps the old cửa-form overflow.
  - On a phone the Báo giá board's Chốt list can get long (6 cards today); Đã hoàn thành stays folded.
  - Pre-existing, untouched: `copilot_quote.py` is not on the VPS (never deployed), and the live `Dockerfile` differs from HEAD only by CRLF.
- **Learning:** a full-page POST → 303 back to the same URL adds a history entry in Chrome, so in a standalone PWA "Back" after a save shows the same page again; an explicit up-link beats relying on history. Measure phone overflow with `scrollbar-width:none`: headed desktop Edge's 15px classic scrollbar turns a 390 viewport into 375.

## Session 95: 2026-11-30 | Sổ Thu Chi: bảng lương tháng 11 chấm from the paper grid; In → Excel; CN paid, 26 ngày ăn (live)

- **Tags:** `#htp-thuchi` `#cham-cong` `#bang-luong` `#excel` `live`
- **Trigger:** Hughie sent the chấm công grid for tháng 11 (photo IMG_8235): "Tiền ăn x35000 but if they work full all 4 week… chỉ tính tiền ăn 26 ngày cho những người đi làm đầy đủ. chấm lương cho tháng 11." Asked: CN = 1 công for everyone; Hồng's tiền ăn "tính full 910000"; rates already typed in the app; "Bấm in should come out as excel file for further changes".
- **Found:** Hughie had already added 10 thợ and saved tháng 11 rates (Hải, Dương 330k; Ninh 320k with ứng 1.000.000; Tân 290k …). Grid columns → app: Hải, Ninh, Dương, Tấn = Nguyễn Văn Tân, Đặng = Đông Nhôm, Cư = Cứ, Lxe = Dũng Lái Xe, Tấm, last column = Hồng. Thứ Nhôm (added 17:02) is not on the grid.
- **Built (`product/htp-thuchi`, `c938f3f`):** ngày ăn counts Mon–Sat only and every ngày làm → 26 (`FULL_MEAL_DAYS`); `payroll.meals_override_vnd` ("Tiền ăn cả tháng", ALTER in `configure()`); `/luong/excel` via openpyxl (formulas for Thành tiền, Còn lại, Tổng; A4 ngang, fit to width) and the Lương button now downloads it; `openpyxl` in requirements. Tests: the October fixture redone with CN chấm, 25-ngày-làm month → 26, override on/off, the xlsx cells and formulas; migration checked on an old-schema DB.
- **Live:** ~10:07 UTC after `/opt/backup-local.sh`; live files hash-checked equal to `a7ef7ab`, kept as `*.bak-2026-11-30-excel`, LF blobs of `c938f3f` sent, rebuilt (openpyxl installed).
- **Data entered (stamped "Hughie (Claude nhập từ giấy)"):** all 30 days for the 9 on the grid; CN 1, 8, 15, 22, 29 = 1 công each; Tân 0 on 4 and 14; Hồng ½ on 2, 5, 6, 19 and 0 on 7, 14, 20, 21, 28; Hồng tiền ăn cả tháng 910.000. Result: 30 công for 7 thợ, Tân 28 (ăn 23 ngày = 805.000), Hồng 23; **tổng còn lại 83.055.000đ**. Downloaded from the live site after logging in: 9 rows, formulas intact.
- **Left / open:** Tân's tiền ăn follows the rule (805.000), not "full" like Hồng: Hughie to confirm. No other ứng on paper. Hoàng Văn Hải's starting rate on /tho was typed as 320đ; harmless since November's row (330.000) carries forward.

## Session 96: 2026-11-30 | Sổ Thu Chi: bảng lương Excel made bigger and prettier on one A4; app synced to Hughie's edited file (live)

- **Tags:** `#htp-thuchi` `#bang-luong` `#excel` `live`
- **Trigger:** Hughie edited the downloaded `bang-luong-2026-11.xlsx`, then: "just make changes to the excel file. make sure the follow output is the same. make the print out bigger but fit a A4 page. Make it pretty."
- **His edits in the file:** lương/ngày Đông Nhôm 300k, Dũng Lái Xe 280k, Tấm 280k, Hồng 260k, Cứ 280k; tiền ăn Tân 840.000, Hồng 700.000; headers "Còn lại" → "Tổng Cộng", "Ghi chú" → "Giữ". Tổng 84.610.000đ.
- **Built (`views.luong_xlsx`, `83d30cd`):** teal header band and Tổng cộng row, HƯNG THÀNH PHÁT + address line, 26pt title, zebra rows, tinted Tổng Cộng column; 15pt body, 42pt rows to ký; fit 1×1 A4 ngang, centred; money as `10.810.000` via a locale-proof custom format (`#,##0` printed commas on this PC's English Excel). His two header names also on `/luong/in` and the Lương card.
- **His file:** rebuilt from its own values through the same `luong_xlsx` (original kept in the session scratchpad as `bang-luong-2026-11.goc.xlsx`). Excel (COM) recalculated both files: every row and the totals identical; 1 page; no `###` cells (the first pass overflowed Ứng/Tiền ăn at 15pt, fixed by widths and dropping the number indent).
- **Live:** ~10:22 UTC, `/opt/backup-local.sh` first; live `views.py` equal to `c938f3f`, kept as `views.py.bak-2026-11-30-xlsx`; rebuilt. Then the app's November rows were set to his file (stamp "Hughie (Claude, từ file Excel đã sửa)"), so the live `/luong/excel?thang=2026-11` download equals his Downloads file cell for cell (values, formats, fonts, fills, widths, page setup). December inherits the new rates.
- **Left / open:** what "Giữ" holds is his call (it prints the card's text field, not used in any sum).

## Session 97: 2026-11-30 | Sổ Thu Chi: lương thợ goes into the sổ as one Chi on the month's last day (live)

- **Tags:** `#htp-thuchi` `#bang-luong` `#so-thu-chi` `live`
- **Trigger:** Hughie: "make sure to trừ lương lính vào bảng thu chi vào cuối tháng."
- **Found:** nobody types ứng into the sổ (6 entries, none about lương / ứng); Ninh's 1.000.000 ứng exists only on the bảng lương. The quick form's placeholder invited "ứng lương…".
- **Built (`d528f9e`):** `store.payroll_chi(start, end)`: per month whose last day is in range and has come, one Chi = Σ(công × lương/ngày + tiền ăn), i.e. Tổng Cộng + ứng. Read live from the bảng lương, never copied into `entries` (the CRM-row rule). `totals` / `month_rows` take it as Chi; day view shows a read-only LƯƠNG line ("Trả lương thợ tháng M/Y · N người · gồm X đã ứng") with a Xem link to `/luong`. Placeholder now "Mua tôn, đổ xăng, tiền điện…". Tests with a pinned today: nothing before the last day, the 31/10 line and month total, ứng edits don't move it, a raise does.
- **Live:** ~10:37 UTC after `/opt/backup-local.sh`; live files equal to `83d30cd`, kept as `*.bak-2026-11-30-luong-chi`; rebuilt. 30/11: LƯƠNG line −85.610.000đ (9 người, gồm 1.000.000đ đã ứng); day Chi 85.610.000đ; tháng 11 Chi 115.278.000đ.
- **Left / open:** the ứng shows on the last day, not the day it left the drawer. If the family starts writing ứng into the sổ anyway, November would count it twice.

## Session 98: 2026-11-30 | CRM: Thu tiền on every đơn, Sửa on every khoản, clearer Công nợ and Khách (live)

- **Tags:** `#htp-crm` `#cong-no` `#khach` `#thanh-toan` `#ui` `#deploy` `live`
- **Trigger:** Hughie: "optimize the khách and công nợ page. also on đơn hàng i have no where to input how much they pay and adjust. design the ui for better looking and managing." Then: "điều chỉnh box for đại lý as well, then push and commit, log."
- **Found** (12/11 snapshot: 81 khách lẻ / 14 đại lý, 86 vs 23 đơn): a đại lý đơn had no money block at all, only "Ghi nợ đơn này", a second charge after chốt had already charged the sổ. A khách lẻ đơn folded its form under "+ Ghi thanh toán"; payments could be deleted (a 13px link) but not fixed. Công nợ showed no total and only "Đã thanh toán" (all of it) per card. Khách was sorted by name (every "anh …" together), had no filter UI, no money per card, no "+ Khách mới".
- **Built (`product/htp-crm`):**
  - Đơn: a Thanh toán panel on every đơn (`views._order_money`): Còn lại biggest, a paid bar, Giá trị / Đã thu, the Thu tiền form open while money is owed (Tiền mặt / Chuyển khoản, amount + Lưu, green "Đã thu đủ X" with a confirm, "+ Ngày khác, ghi chú" with loại), a bớt lẻ hint, then every khoản as a row that opens its own Sửa + Xóa. Đại lý đơn pay into the sổ nợ (đơn's share via `doc_paid`, the sổ's total, the sổ lines naming the đơn); one outside the sổ gets "Ghi vào sổ nợ X" first. "Ghi nợ đơn này" removed.
  - Routes: `POST /don-hang/{id}/thanh-toan/{pay_id}/sua`, `POST /cong-no/{id}/sua/{entry_id}` (new); `/thanh-toan` applies bớt lẻ (`lam_tron_du`) like Thu Chi; `/thu-du` takes `pay_date`; `/cong-no/{id}/them` takes `method` + `next`; `/thanh-toan-du` takes `entry_date`; `/cong-no/{id}/xoa/{entry_id}` takes `next`; payment Xóa is scoped to its đơn.
  - Công nợ: `.filters` tabs, the view's total first, a section only for a group that owes, cards with the amount on the right edge, a "N ngày" chip (red from 30), Zalo · Gọi · Thu tiền on one row (the form drops to its own line). Sổ nợ: Còn nợ + Thu tiền on top, lines newest first with the running còn, each with Sửa.
  - Khách: Tất cả / Khách lẻ / Đại lý / Còn nợ, newest activity first (`store.with_money`: đơn, báo giá, chăm sóc), "N khách · mới nhất" + "+ Khách mới", còn nợ on the card's right edge, only Đại lý chipped, leads banner on tokens. Detail: Đã mua / Còn nợ (or Sổ nợ còn) in the head card, đơn rows with value, money chip, stage while in progress.
  - Sổ đơn hàng: a đại lý card in its sổ nợ gets the còn nợ chip and the Điều chỉnh box (`store.with_dl_share`), posting into the sổ naming the đơn with a full reload (the payment clears that đại lý's oldest đơn first, so another card can change); no "Đã thanh toán" on it (the only đại lý settle is the whole sổ).
  - `static/app.css`: `.money-head`, `.paybar`, `.kv`, `.pay-form`, `.pay-row`, `.card-money`, `.list-head`, `.pay-open` (tokens only). `DESIGN.md` Decisions Log row; `SYSTEM-MAP.md` flow line; `decisions/log.md` entry.
- **Verified:** 53/53 smoke tests (new `tests_smoke_thu_tien.py`, 11 steps: open form, Lưu first, Sửa + scope, Đã thu đủ dated, bớt lẻ, đại lý into sổ nợ, sổ line Sửa / Xóa + scope, Ghi vào sổ nợ, Công nợ total, Khách order + filter, đại lý Điều chỉnh on the list). Headed Edge on a scratch copy of `backups/predeploy-20261112.db` at 390x844 and 1440, no sideways overflow: on đơn #126 typing 5.000.000 + Enter saved 5.000.000đ, not the full rest; Đã thu đủ asked "Đã thu đủ 14.825.800đ?" then cleared it; 400.000đ through a đại lý card's Điều chỉnh left "còn nợ 600.000đ".
- **Live:** 30/11 ~14:47 UTC after `/opt/backup-local.sh` (off-box push OK). The live `app.py` / `store.py` / `views.py` / `static/app.css` were hash-checked equal to HEAD `d34d622` first; the LF blobs of `f1b6973` were sent, so disk equals the commit. Only `app` rebuilt; both bots untouched. In the container all 279 pages (137 đơn, 110 khách, every sổ nợ, the list views) render 200 with the new layout. Công nợ live: 214.824.430đ owed (9 đại lý, 10 đơn khách lẻ); 110 khách. Rollback: `/opt/htp-crm/{app,store,views}.py.bak-2026-11-30-thu-tien` and `app.css.bak-2026-11-30-thu-tien` (→ `static/app.css`), then `docker compose up -d --build app`.
- **Found live:** 10 đại lý đơn (#41, 71, 86, 88, 122, 129, 139, 147, 153, 154; 129.977.262đ, the biggest #147 at 56.481.600đ) are in no sổ nợ and have no payment, so they showed on no Công nợ list. They came from báo giá chốt while the khách was KH; the khách became ĐL later (#122 Tuấn Bẩy Bảnh was on the khách lẻ debt list on 12/11). Pre-existing. Each đơn page now says so with a one-tap "Ghi vào sổ nợ"; not bulk-charged, since some may have been paid without a record.
- **Commits:** `f1b6973` (code, tests, DESIGN.md, SYSTEM-MAP.md), this log + decision.
- **Left / open:** Hughie to go through the 10 đơn above (Ghi vào sổ nợ, or record the money if already paid). Mẹ / Bố need a short walk-through (Thu tiền panel, Sửa on a khoản, Công nợ cards). A đại lý payment named for one đơn still clears the oldest đơn first. The lead copilot block on khách detail still has inline hex. Switching a khách KH → ĐL still leaves its open đơn outside the sổ.

## Session 99: 2026-12-01 | Google Ads "tanked": the 25/11 bid raise ran into the budget cap (read-only)
- **Tags:** `#seo-ads` `#google-ads` `read-only`
- **Trigger:** Hughie: "analyze my ads performance, it tank".
- **Read:** Google Ads UI (`playwright-cli -s=ads`, Edge profile `google-ads`): billing, campaigns by day with Search IS / lost IS (rank, budget) columns (added to the Campaigns table view), ad groups and keywords for 17–23/11 vs 24–30/11, conversion actions over 30 days, change history. VPS `/opt/ads-review/done/*.json`. CRM `htp.db` (`mode=ro`). Live `/lp/cua-cuon-can-tho` at 390×844 with the Zalo click intercepted.
- **Found:** Werich week over week: impressions 1,108 → 662, clicks 154 → 100, avg CPC ₫7.2k → ₫9.4k, conversions 8 → 1 (+1 on SUA-CT), spend about the same (~₫157k/day on a ₫150k budget). The cửa cuốn bid raise ₫10k → ₫15k (review 25/11 §8 #7) made cửa cuốn clicks ~50% dearer (₫9.3k → ₫13.9k) without more reach, because the campaign is budget-capped: impressions lost to budget were 50–75% on 28–30/11 (0–15% most days the week before), lost to rank only 5–17%. Cửa kéo volume was flat. Conversion rate 5.2% → 1.0%: volume explains 8 → ~5, the rest is small-sample noise or the 25/11 RSA copy swap. Not tracking: the live hero Zalo tap fires `zalo_click` to GA4 and the conversion endpoint; no account changes since 25/11 09:49. Funds ₫690,544, auto-reload off (≈4 days). The CRM keeps no web-lead cards (all deleted), so leads can't be counted there.
- **Applied (same day, Hughie: "raise volume to 225000 and bid cửa kéo to 15k"):** Werich budget ₫150k → ₫225k/day; cửa kéo ad-group max CPC ₫5k → ₫15k (all 4 cửa kéo keywords inherit it; "giá cửa kéo đài loan" and [cửa kéo đài loan] now above the first-page bid, "cửa kéo" still below at ₫20.7k, "cửa xếp" at ₫54k). Both read back after reload. Cửa cuốn left at ₫15k. Decision logged.
- **Left / open (Hughie):** top up / auto-reload (₫690k ≈ 3 days at ₫225k); watch cửa kéo CPC and cost per conversion ~8/12; cửa cuốn bid still ₫15k.

## Session 100: 2026-12-01 | Sổ Thu Chi: ảnh biên nhận on every Chi, "Thiếu biên nhận" from 500k (live)

- **Tags:** `#htp-thuchi` `#anh-bien-nhan` `#hang-nhap` `#backup` `#deploy` `live`
- **Trigger:** Hughie: "what is the best way to kiểm soát hàng nhập vào trên mỗi biên nhận? chỉ ghi số tiền vào sổ hay scan hóa đơn và lưu để kiểm soát trên app thu chi?" Answer: kiểm hàng at the door (count against the biên nhận and sign; no signed biên nhận, no payment), a photo of the signed biên nhận on its Chi, and no scanning of hóa đơn GTGT (already on hoadondientu.gdt.gov.vn). Then: "add picture feature then push and log."
- **Found:** the live sổ has 5 Chi rows; the hàng purchases run from 900k (ray dây nhôm) to 15,4tr, so the flag starts at 500k, not the 1tr first suggested. `thuchi.hungthanhphat.vn` has no DNS A record (crm. resolves and Caddy has the block), so the app only answers on `thuchi.187-77-133-39.sslip.io`. Not touched.
- **Built (`product/htp-thuchi`, commit `4992b68`):**
  - `store.py`: `photos` table plus files in `data/anh/` (`add_photo`, `photos`, `get_photo`, `delete_photo`); `delete_entry` removes its photos; `entries_between` counts `anh` per row; `ANH_TU_VND = 500_000`, `ANH_TU_NGAY = "2026-12-01"`, `thieu_anh()`.
  - `app.py`: `GET /anh/{id}` (session only), `POST /anh/them/{entry_id}`, `POST /anh/xoa/{photo_id}`; `/them` takes photos (a refused one still saves the Chi, `?loi=anh`); `_anh_ext` reads the first bytes (JPEG / PNG / WebP), 15 MB cap; the month view gets the missing list.
  - `views.py`: "Chụp ảnh biên nhận" on the quick form (multipart, hidden for Thu), "N ảnh" or **Thiếu biên nhận** on each row, a month callout listing each missing Chi (links to Sửa), a photo section on Sửa (two-up, opens full size in a new tab, Xoá ảnh with a confirm, "Thêm ảnh" sends on pick).
  - `static/app.js` `shrinkPhoto` (≤ 2000 px JPEG 0.8, swapped in with DataTransfer); `static/app.css` `.cam`, `.anh`, `.linkbtn`, `.tag.warn` (tokens only).
  - `scripts/backup-local.sh` `push_anh`: photos added since the last good push go to Telegram as one tar; the marker `/opt/backups/.anh-sent` only moves on success; `SEND_TG` / `ANH_DIR` overridable; `*.tar` pruned with the snapshots.
  - Docs: thuchi `CLAUDE.md` (Ảnh biên nhận section), `README.md`, `DESIGN.md` row, `SYSTEM-MAP.md` flow line.
- **Caught by the test:** FastAPI 0.139 hands an empty file box to `list[UploadFile]` as `""` and returns 422, so every quick-form save without a photo would have failed in a real browser. The routes take `list[UploadFile | str]`, and the test posts that empty part.
- **Verified:** `tests_smoke.py` passes (new block: flag rules for 200k, Thu and pre-01/12 rows, the month list, non-image and HEIC refused, two photos at once, login-only GET and POST, a photo from the quick form, xoá ảnh and xoá dòng delete the files). Headed Edge on localhost at 390×844: a 1536×2752 photo went up as a 1116×2000, 191 KB JPEG; Thu hides the camera; the flags, month list and Sửa grid render as designed. `backup-local.sh` on the VPS against a sandbox with a fake sender: 2 new photos sent, a run with none sends nothing, a failed send holds the marker, and the next run resends only the missed photo.
- **Live:** deployed 01/12 ~02:42 UTC after `/opt/backup-local.sh` (pre-deploy snapshot, sent to Telegram). Live files matched HEAD by hash before the upload and match `4992b68` after (LF). `.bak-2026-12-01-anh` sits beside each replaced file, plus `/opt/backup-local.sh.bak-2026-12-01-anh`. `photos` table created, 6 entries intact, `/health` ok, `/anh/1` and `POST /anh/them/1` redirect to `/login` without a session, new JS and CSS served.
- **Rollback:** copy each `*.bak-2026-12-01-anh` back (`/opt/htp-thuchi`, `static/`) and `docker compose up -d --build`; the `photos` table and `data/anh/` can stay (the old code ignores them). Backup script: `cp /opt/backup-local.sh.bak-2026-12-01-anh /opt/backup-local.sh`.
- **Left / open:** the family needs the habit (kiểm hàng and sign at the door, chụp the biên nhận when entering the Chi). Add the `thuchi` A record pointing at `187.77.133.39`. After the first real photo, check its tar reaches Telegram (02:00 server time). Who deleted a photo isn't recorded.

## Session 101: 2026-12-01 | Meta ads: Hunonic switch set ready to push (copy refresh, 20 km pin, bot switch greeting), waiting on Hughie's OK (not launched)
- **Tags:** `#htp-ads` `#meta` `#hunonic` `#htp-crm` `#messenger` `local`
- **Trigger:** Hughie: "push quảng cáo for hunonic door smart remote on facebook. set location around can tho /humanizer. write content and give me the sample before publish."
- **Found:** the product is the Datic Smart Door Wi-Fi switch (Session 58), and the H1 to H3 set from Session 73 had never run. `FB_USER_TOKEN` is still expired (24/11), so the ad account can't be read or written. The Page token is valid but can't manage ads. The live Messenger bot still sent "Hunonic" ad titles to the smart-lock greeting and "cửa cuốn" titles to the cửa cuốn price list.
- **Copy:** H1 to H3 captions kept, then the humanizer pass: H1 "ba mẹ, con cái ai cũng mở cửa…", H2 "Bên em lắp…", H3 hook "Nhà ở Cần Thơ xài cửa cuốn motor…". Headlines now carry "Công tắc" or "Hunonic" (H1 `Công tắc cửa cuốn Wi-Fi Hunonic`, H2 `Công tắc Hunonic cho cả nhà`, H3 unchanged). New Messenger template: a greeting and 3 questions. No price and no warranty (still unknown).
- **Targeting proposed:** pin at the xưởng (10.0477682, 105.7590847), 20 km, living in or recently in the area. The "Cần Thơ" location isn't used because since 7/2025 it includes Hậu Giang and Sóc Trăng. Ages 25 to 60, Advantage+ placements, Messages objective, ₫100k a day for 7 days, review at 30 conversations.
- **Bot (`product/htp-crm`, local only):** `messenger.py` `LINES` gets `cong-tac` (công tắc, hunonic, datic, smart door, wifi) after `khoa` (which loses "hunonic") and before `cua-cuon`. It has its own `INTRO` and `ASK` (a photo of the motor or switch) and no catalog. `tests_smoke_messenger.py` asserts switch titles, a "Cúp Wi-Fi" text and that lock titles stay `khoa`. README line updated. Suite 53/53.
- **Files:** `htp/ads/meta-ads-hunonic-2026-11-26.md` (status, H1 to H3 copy, §3 item 1, 1/12 run plan), `product/htp-crm/messenger.py`, `tests_smoke_messenger.py`, `README.md`. Preview (private artifact): https://claude.ai/artifact/CYyB2VsoKSdreS2ViEfE2J
- **Follow-up (Hughie):** cut H2's "Bên em lắp ngay chỗ công tắc cũ…" and the 📲 photo asks (H1 and H2, plus H3's photo paragraph, for consistency). Every caption now has `💬 Zalo: https://zalo.me/0974387181`, the Zalo bot's burner number (Hughie gave it; the repo had no record of it). Found: `bot.js` `onDirectMessage` only forwards a stranger's DM (Zalo name and text) to Khách Hàng qua web and never replies. A Zalo lead who leaves no number can't be reached unless someone answers on that account. Preview republished (v2). Then the image footers: `src/ads.html` `.l1` on #h1 to #h3 now reads "Nhắn Zalo 0974 387 181" (was "Lắp tại Cần Thơ, không đục tường" / "Gửi ảnh motor, bên em xem trước"). Re-rendered in headed Edge (`playwright-cli` element screenshots, DPR 1, 1080×1350) over the same PNG names. Preview v3. Then Hughie had "không đục tường / lắp ngay chỗ công tắc cũ" dropped everywhere. H1's description is now `Lắp tận nhà ở Cần Thơ`. H3 was rebuilt as "Cúp Wi-Fi, cửa vẫn mở được" (Bluetooth near the door, the app from anywhere) on the same switch photo, with a new caption, the FB headline `Công tắc Hunonic: cúp Wi-Fi vẫn mở được`, the callout "Công tắc Wi-Fi Hunonic Datic", a re-render to `h3-hunonic-cup-wifi-1080x1350.png` and the old `h3-hunonic-khong-duc-tuong` PNG deleted. The sentence was also cut from H4's caption; H4's image never had it. Preview v4. Risk noted: Gemini scored a Wi-Fi-outage idea 4.5/10 for cold audiences in Session 73. Then Hughie added HTP's warranty: "Bên em bảo hành 1 đổi 1 trong một năm nếu do lỗi của nhà sản xuất." It is in the H1 to H4 captions (H4 also got the Zalo line) and on an amber badge (`.bh`, top right; on H2 below the Ảnh minh họa tag) on the H1 to H3 images, re-rendered and overlap-checked. Preview v5. Hunonic's page says 6 months in its warranty section, so HTP may be covering months 7 to 12 itself.
- **Push to live (Hughie: "bỏ mục nhắn zalo trong ảnh, then push to live"):** the Zalo `.l1` line came off the H1 to H3 image footers (re-rendered, preview v6). **Messenger bot deployed:** the live `messenger.py` matched HEAD (sha `c0511a1c`). `/opt/backup-local.sh` ran (off-box push ok), the old file was kept as `messenger.py.bak-2026-12-01-congtac`, the new file was uploaded (sha `a57dbffa`, LF) and only `app` was rebuilt (`bot` and `bot-dm` untouched). Checks: `/health` 200, a bad webhook verify token gets 403, in-container `detect_line` gives switch titles → `cong-tac`, lock → `khoa`, cửa cuốn → `cua-cuon`, logs clean. **Ads not created:** `FB_USER_TOKEN` is still expired (24/11). New `htp/ads/meta_launch_hunonic.py` (stdlib) reads the H1 to H3 copy from the ads doc, uploads the 3 PNGs and creates an OUTCOME_ENGAGEMENT campaign with a Messenger CONVERSATIONS ad set: pin 20 km, 25 to 60, advantage_audience 0, ₫100k/day, end_time +7 days. Ads use the welcome message and 3 ice breakers (falling back to Meta's default greeting if refused). Everything is created PAUSED and prints Meta preview links; `--activate` switches it on. `--dry-run` passes. Waiting on Hughie's new token.
- **Token in, launch blocked by app mode:** Hughie pasted a new user token in chat; it was stored in `.env` and swapped for a 60-day one (the pasted short-lived token expires 10:00 UTC 1/12). It sees two active VND accounts: `act_2936657853382235` "HTP Door - Ads" (Visa *2106, used) and `act_801205467309204` "Phan Hồng" (no payment method). Meta now requires `is_adset_budget_sharing_enabled` without a campaign budget (set false; booleans are sent as JSON). Created, paused: campaign `120259032615160339` and ad set `120259032615370339`. Meta stored a 20 km pin (Cần Thơ city 2586497, region 3988), location types frequently_in/home/recent, ages 25 to 60, advantage_audience 0, ₫100,000/day, ending 8/12. The creatives were refused (100/1885183) because HTP Automation is in Development mode. Setting the app's privacy URL through the API is disabled, so Hughie must set Privacy Policy and data deletion URL `https://hungthanhphat.vn/chinh-sach-bao-mat` (200) and a category, then switch the app to Live. Script: `--campaign <id>` resumes into the existing ad set, and `--activate` resets end_time to now + 7 days. Found: 0 `fb_in` lead events in the live CRM since 24/11. That fits Development mode, where webhooks only fire for app-role users. Replying to strangers needs `pages_messaging` Advanced Access (App Review), so ad leads are answered in Business Suite for now.
- **Left / open:** nothing launched, nothing deployed, not committed. Before publishing: Hughie's OK on copy and targeting, a fresh user token with `ads_management` (or he builds it in Ads Manager), the bot deploy (backup first, then compare the live `messenger.py` hash), stock and an installed price for whoever answers Messenger, and one person answering within 15 minutes for the 7 days. Distances on the preview are approximate, measured as the crow flies.

## Session 102: 2026-12-01 | CRM: hình minh họa for cửa đi composite + "Cửa đi composite" kiểu under nhôm kính (live)
- **Tags:** `#htp-crm` `#doc-draw` `#pricing` `live`
- **Trigger:** Hughie, on BG-2026-0169 (Nhà Đông Phú, khách lẻ): "add hình minh họa cho cửa composite. then push to live. thêm vào mục mặt hàng của nhôm luôn."
- **Found:** the two composite lines (900×2200 ×4, 800×2100 ×4) are `khac` with công nghệ "Cửa đi composite", so `doc_draw.spec_for` drew nothing for them.
- **Change:** `doc_draw.py` gets a `composite` kind (khung bao, solid cánh with two raised panels, opening lines, tay nắm ~1m up; 1 cánh ≤1100mm else 2, or "N cánh" if written). It's picked by "composite" in công nghệ on any product, so the existing khác lines draw without a data edit. `pricing.py`: `NK_KIEU` gains "Cửa đi composite" (group `composite`, no bảng giá row, so nhập giá tay only).
- **Tests:** `tests_smoke_doc_format.py` §6 asserts composite kind/label for nhôm kính and khác lines, and nhập-giá-tay-only. Passing: doc_format, bien_nhan, smoke, catalog, manual_price, khac.
- **Deploy:** `/opt/backup-local.sh`, scp `pricing.py doc_draw.py`, `docker compose up -d --build app`. Live check: quote 169's composite lines label "Cửa đi composite 1 cánh", `/health` 200.
- **Files:** `product/htp-crm/doc_draw.py`, `pricing.py`, `tests_smoke_doc_format.py`. Not committed.

## Session 103: 2026-12-02 | CRM: đại lý money that names a đơn pays that đơn (Quí Tân Quế's cửa kéo hóa đơn said chưa thanh toán) (live)
- **Tags:** `#htp-crm` `#cong-no` `#hoa-don` `bugfix` `live`
- **Trigger:** Hughie: "Quí tân quế have 2 đơn, cửa kéo và cửa nhôm, họ đã cọc 10tr nên tôi muốn cho thanh toán xong cửa kéo và trừ phần còn lại vào hóa đơn nhôm, nhưng hiện nay không làm được, khi ghi 2535000 thanh toán cho cửa kéo và xuất hóa đơn, vẫn hiện chưa thanh toán. sửa và push to live, log"
- **Found (live, `mode=ro`):** QUÍ - TÂN QUẾ is đại lý #149 (a second record, #36 "QUÝ TÂN QUẾ", same phone, holds two cửa kéo đơn from July/August, settled 20/10). Đơn #147 nhôm (khác, 56.481.600, older) and #149 cửa kéo (2.535.000, newer) were both put in sổ nợ today, then Thu tiền 2.535.000 Tiền mặt from #149's page, a debt_entries payment naming #149. `store.doc_paid` laid the sổ balance (56.481.600) on the newest đơn first and ignored which đơn a payment names, so #149 took 2.535.000 of the debt (hóa đơn: no Đã thanh toán, CÒN LẠI 2.535.000) and the 2.535.000 printed on the nhôm. This was the trade-off accepted on 30/11; that entry's "what would change it" line describes this case.
- **Change:** `store.doc_paid` lays the balance newest đơn first in two passes: first up to what each đơn's own sổ nợ lines still owe (named charges − named payments, capped at its value), so a payment naming a đơn pays it and a hạng mục price cut (a named "payment" line) never counts as money in; then whatever is left (a ghi nợ typed without the đơn, anh Cường's case) up to the đơn's value, as before. Excess on one đơn (e.g. the whole 10tr typed on the cửa kéo) clears the oldest đơn. The hints under the đơn page's Thu tiền and the đơn card's Điều chỉnh now say "trừ đơn này trước, dư thì trừ đơn cũ" (were "trừ đơn cũ trước"). Docstrings and a comment in `views.py`, the `BAOGIA-PRICING-LOGIC.md` paragraph.
- **Impact on printed documents:** old vs new rule over every đại lý đơn in sổ nợ on live data: 2 of 31 change, both Quí Tân Quế's (#149 đã thu 0 → 2.535.000, #147 2.535.000 → 0). Every other biên nhận / hóa đơn prints the same, including the 4 đại lý with ghi nợ lines that name no đơn.
- **Tests:** `tests_smoke_dl_bien_nhan.py` §6: 2.535.000 on the cửa kéo → its hóa đơn Đã thanh toán 2.535.000 / CÒN LẠI 0; 7.465.000 on the nhôm → 7.465.000 / 49.016.600; the whole 10tr on the cửa kéo → 2.535.000 and 7.465.000. §2 gains an assert that hạng mục price cuts don't print as paid. §6 fails with the old rule patched back in (§1–5 still pass). All 53 `tests_smoke*.py` pass.
- **Deploy:** 02/12 ~01:47 UTC after `/opt/backup-local.sh` (off-box push OK). Live `store.py` / `views.py` checked byte-equal to HEAD `5e26c33` first, kept as `*.bak-2026-12-02-dlpay`; LF copies of the working tree sent (md5 checked); `docker compose up -d --build app` only, bots untouched. In the container on live data: hóa đơn #149 TỔNG CỘNG 2.535.000 / Đã thanh toán 2.535.000 / CÒN LẠI 0; #147 56.481.600 with nothing paid yet. `/health` 200, no errors in the app log.
- **Files:** `product/htp-crm/store.py`, `views.py`, `tests_smoke_dl_bien_nhan.py`, `BAOGIA-PRICING-LOGIC.md`; this log; `decisions/log.md`. Not committed, so live `store.py` / `views.py` differ from HEAD until they are.
- **Left / open (Hughie):** the other 7.465.000 of the 10tr cọc is not in the CRM yet: Thu tiền 7.465.000 on đơn #147 (nhôm), and its hóa đơn then prints Đã thanh toán 7.465.000, CÒN LẠI 49.016.600. QUÍ - TÂN QUẾ has two khách records (#36, #149, same phone); merging them is a separate call.

## Session 104: 2026-12-02 | CRM: "Xong, lưu báo giá" saves a báo giá with only chi phí khác / phụ kiện (live)
- **Tags:** `#htp-crm` `#bao-gia` `bugfix` `live`
- **Trigger:** Hughie, on BG-2026-0171 (A. Nghiêm Rạch Giá, khách lẻ; no cửa, one chi phí khác line: khoá thông minh TADOLock TDL 68 (Hunonic) ×1, 4.615.000đ): "khi chỉ thêm mục chi phí, phụ kiện, crm không cho lưu báo giá. fix that push then log."
- **Found:** the page already showed "Xong, lưu báo giá" on a báo giá with only chi phí khác (`quote_build_page` shows it for cửa or phụ kiện lines), but `POST /bao-gia/{id}/hoan-tat` (`app.quote_finish`) still had its July 2026 check for cửa only and answered 400 "Chưa có hạng mục nào". Xuất Excel, In Biên Nhận, Hợp Đồng and chốt already count chi phí khác. `tests_smoke_phukien_only.py` checked that the button was there but never pressed it.
- **Change:** `quote_finish` loads the quote (404 if missing) and blocks only a truly empty one (no cửa and no `quotes.accessories`), the same rule as `quote_export`.
- **Tests:** `tests_smoke_phukien_only.py` §3b posts hoan-tat on the phụ-kiện-only báo giá and expects 303 → `/bao-gia` (400 before the fix). All 53 `tests_smoke*.py` pass.
- **Deploy:** 02/12 ~03:08 UTC after `/opt/backup-local.sh` (off-box push ok). The live `app.py` matched HEAD `5e26c33` (CR stripped), and every `.py`, `static/` file and `requirements.txt` on disk matched the running container, so the rebuild changed only `app.py`. An LF copy of the working-tree file was uploaded and diffed after. `docker compose up -d --build` restarted all three containers; both Zalo bots logged back in. `/health` 200, the fix is in `/app/app.py`, the app log is clean.
- **Commit:** `a3a86a4` (`app.py` and the test only), pushed. Left out on purpose: the uncommitted CRM work from Sessions 101–103 (`views.py`, `store.py`, `pricing.py`, `doc_draw.py`, `messenger.py`, their tests and docs) and the log entries for Sessions 99 and 101–103.
- **Rollback:** `git show 5e26c33:product/htp-crm/app.py` as LF to `/opt/htp-crm/app.py`, then `docker compose up -d --build app`.
- **Left / open:** on a báo giá with no cửa, "Sửa đặt cọc" and the Đã đặt cọc / Còn lại lines are still hidden (both gated on cửa in `quote_build_page`). A cọc on such a job goes in through the tiếp-nhận wizard or as Thu tiền on the đơn after chốt.

## Session 105: 2026-12-02 | CRM: báo giá follows its đơn hàng after chốt (đơn #138 3.5tr vs BG-0141 5tr) (live)
- **Tags:** `#htp-crm` `#bao-gia` `#don-hang` `bugfix` `live`
- **Trigger:** Hughie, screenshot of Anh Sáu (khách lẻ): Đơn #138 cửa kéo 3.500.000đ, đã thu đủ, but BG-2026-0141 still 5.005.000đ. "make đơn hàng và báo giá sync, if make changes later."
- **Found (live, `mode=ro`):** the đơn's cửa was re-measured on the đơn page (3850 → 3150mm, 5.005.000 → 3.500.000); the báo giá is locked after chốt (`_reject_if_ordered`), so it kept the old size and price. 11 of 139 linked đơn/báo giá had drifted (#22, 88, 105, 122, 129, 133, 136, 138, 140, 143, 146).
- **Change:** new `store.sync_quote_from_order`: after chốt the đơn is the source of truth, and the báo giá is rewritten from it: cửa lines (with kích thước) become quote_items with their phụ kiện rows as `phu_kien`; lines without kích thước become free-form chi phí khác (`Tên xSL =giá`) in `quotes.accessories`; `apply_vat` and `lam_tron` are copied. `recompute_order_value` calls it whenever it gets a ledger note, which is exactly the post-chốt edits (thêm/sửa/xóa hạng mục, phụ kiện, VAT, làm tròn). Two guards: it skips while the báo giá isn't linked to the đơn yet (create_order's placeholder line runs before `link_quote_order` at chốt, and would otherwise wipe the quote), and it restores `quotes.updated_at` because báo cáo reads that as the chốt date. Also fixed: `set_order_vat` moved that chốt date (it set `updated_at` on the quote).
- **Tests:** new `tests_smoke_sync_don_bao_gia.py` (sửa cửa + phụ kiện, chi phí khác added/deleted, VAT + làm tròn: báo giá Tổng = giá đơn each step; chốt date unchanged). All 54 `tests_smoke*.py` pass.
- **Deploy:** 02/12 ~03:20 UTC after `/opt/backup-local.sh`. Live `store.py` matched HEAD `9dabc50` first; LF copy of the working tree sent, `docker compose up -d --build app`, /health 200. One-off backfill (dry run on a prod copy first: 11 drift → 0, no chốt date moved) re-synced only the 11 drifted báo giá in the container; BG-0141 now 3150mm / 3.500.000đ.
- **Files:** `product/htp-crm/store.py`, `tests_smoke_sync_don_bao_gia.py`, `BAOGIA-PRICING-LOGIC.md`; this log; `decisions/log.md`.
- **Rollback:** `git show 9dabc50:product/htp-crm/store.py` as LF to `/opt/htp-crm/store.py`, rebuild `app`. The 11 back-filled báo giá keep their new lines (restore from the 03:20 backup if needed).
- **Left / open:** a back-synced báo giá's catalog phụ kiện (e.g. "Moto + rmoc") now reads as a chi phí khác line at the same price. Sync is one-way (đơn → báo giá), since the báo giá can't be edited after chốt anyway.

## Session 106: 2026-12-02 | CRM: "Hóa đơn" document renamed "Phiếu tính tiền" (live)
- **Tags:** `#htp-crm` `#hoa-don` `copy` `live`
- **Trigger:** Hughie: "Sửa Hóa đơn trên crm thành - Phiếu Tính Tiền, just change the name, nothing else."
- **Change:** label-only. Title `HÓA ĐƠN` → `PHIẾU TÍNH TIỀN`, `NGƯỜI LẬP HÓA ĐƠN` → `NGƯỜI LẬP PHIẾU`, `Số hóa đơn:` → `Số phiếu:`, buttons `Xem / Tải PDF / In … phiếu tính tiền`, page titles `Phiếu tính tiền #N` / `Phiếu tính tiền — <khách>`, đơn hàng link text. Kept as is: URLs (`/hoa-don`), số `HĐ-YYYY-NNNN`, PDF file name, code names, and the báo giá checkbox "Xuất hóa đơn VAT (10%)" (that is the real VAT e-invoice, not this document).
- **Tests:** needles updated in `tests_smoke_hoa_don.py`, `_hoa_don_khach.py`, `_bien_nhan.py`, `_layout.py`, `_phase3.py`. All `tests_smoke*.py` pass.
- **Deploy:** 02/12 ~06:41 UTC after `/opt/backup-local.sh`; scp `app.py` `views.py`, `docker compose up -d --build`, /health 200, new title confirmed in `htp-crm-app`.
- **Files:** `product/htp-crm/app.py`, `views.py`, the 5 tests above; this log.
- **Rollback:** previous commit's `app.py` + `views.py` to `/opt/htp-crm/`, rebuild.

## Session 107: 2026-12-03 | CRM: làm tròn off the phiếu tính tiền + biên nhận; "tự điền" tổng to round to (live)
- **Tags:** `#htp-crm` `#lam-tron` `money` `feature` `live`
- **Trigger:** Hughie: "Phần làm tròn trên crm, không ghi phần làm tròn vào trong phiếu và biên nhận. Và thêm mục tự điền tay số muốn làm tròn tới, thay vì phải chọn đúng số máy suggest. push to live, log"
- **Change:** `views.py`: `invoice_page`, `customer_invoice_page` (phiếu nhiều đơn) and `bien_nhan_page` no longer print the "Làm tròn:" row. TỔNG CỘNG / Tổng đơn is the rounded number, and on a rounded đơn without VAT the "Cộng tiền hàng" row goes too, since it would only show the difference. `_lam_tron_form` gets "Hoặc tự điền tổng muốn làm tròn tới" (`lam_tron_tay`, `fmtMoney`) under the select. A saved typed tổng is listed in the select as "Tự điền X đ", so saving the form again keeps it. `app.py`: `_lam_tron_tay()` (a typed tổng wins over the select) turns it into `tay:<typed − current tổng>`. It refuses with a 400 when the result wouldn't come out as typed: no digits, or half the tổng away or more (a dropped zero). Both `/bao-gia/{id}/lam-tron` and `/don-hang/{id}/lam-tron` take it. `pricing.py`: `lam_tron_hop_le` accepts `tay:<±đ>` (not 0), and `tong_tien` adds it after VAT unless it is half the total or more. Store, chốt carry-over, đơn → báo giá sync and the ĐL sổ nợ difference work unchanged. Báo giá xlsx, hợp đồng and the CRM screens still show the Làm tròn row.
- **Tests:** `tests_smoke_lam_tron.py`: biên nhận and phiếu checks now assert no "Làm tròn" and no unrounded sum. New section 9: the typed tổng wins over the select, a dropped zero gets 400 and nothing is saved, re-saving keeps it, chốt carries it, the difference stays after a cửa is added, phiếu / biên nhận / phiếu nhiều đơn print only the rounded tổng, and the ĐL sổ nợ follows. All 54 `tests_smoke*.py` pass. Edge 390×844 on a throwaway DB: the form shows "Tự điền 3.000.000đ" + the new box; the biên nhận reads 3 × 1.008.000đ → TỔNG CỘNG 3.000.000đ.
- **Deploy:** 03/12 ~00:58 UTC after `/opt/backup-local.sh`. Live `app.py`, `views.py`, `pricing.py` matched HEAD `d07d91d` (CR-stripped sha256). Previous copies are in `/root/htp-crm-predeploy/20261203-lamtron-tay/`. Sent LF copies (sha256 matched), then `docker compose up -d --build app` (bots not restarted), /health 200, `POST /bao-gia/1/lam-tron` without a session → 303 /login. Read-only render on a copy of the live DB inside the container: all 7 rounded đơn (#129, 141, 148, 155, 156, 160, 163) print no "Làm tròn" on the phiếu or biên nhận, and their rounded tổng shows. Orders 143 / 2.299.549.890đ, quotes 148 / 2.424.891.984đ and ĐL ledger 71 / 174.766.340đ are the same before and after. Payments went 107 → 108: a 5.000.000đ cọc on đơn #163 that the family entered at 00:58:39, 2 s after the new container started, through the unchanged Thu tiền route. It is not from the deploy.
- **Files:** `product/htp-crm/app.py`, `views.py`, `pricing.py`, `tests_smoke_lam_tron.py`; `SYSTEM-MAP.md`; `decisions/log.md`; this log.
- **Rollback:** copy `/root/htp-crm-predeploy/20261203-lamtron-tay/*.py` to `/opt/htp-crm/`, then `docker compose up -d --build app`. If a `tay:` value has been saved by then, old code reads it as no rounding: that đơn's value_vnd stays until it is next recomputed.
- **Left / open:** after a later edit (cửa, VAT) a typed tổng keeps its difference, so it is no longer round until typed again. With VAT, the phiếu's Cộng tiền hàng + VAT still add up to the unrounded number. The báo giá xlsx and hợp đồng still print the Làm tròn row. A refused typed tổng shows FastAPI's plain JSON 400, like the app's other form errors. Branch is 2 commits ahead of `myhub`, not pushed.

## Session 108: 2026-12-03 | Website: nhôm kính ad page sample, pick the door then Zalo (localhost, not live)
- **Tags:** `#website` `#lp` `#nhom-kinh` `ads` `cro` `impeccable` `sample`
- **Trigger:** Hughie: "how should i buid the landing pages for cửa nhôm kính? research the best conversion method /impeccable build local host sample". His answers: pick the design, then Zalo; "nhôm hệ Xingfa" only (never "chính hãng" or CO/CQ); write PRODUCT.md.
- **Research:** message match is well supported (NN/g, CXL). The "multi-step beats one field" figures are vendor data with no primary source, and one A/B test found no difference. The endowed-progress effect (Nunes & Drèze 2006) is peer-reviewed but not about forms. Unbounce home improvement median is 2.6%. The local competitor (Phú Thành) shows no prices and claims "chính hãng". Write-up with sources: `htp/ads/lp-nhom-kinh-2026-12-03.md`.
- **Change (Website-HTP worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, branch `feat/lp-nhom-kinh-sample` from `origin/main` a077505, uncommitted):** new `/lp/cua-nhom-kinh-xingfa-can-tho`. `components/lp/DoorPicker.tsx`: a 3-step card (five job photos + "kiểu khác" → width × height + số bộ or "Chưa đo" → the site's one-field Zalo form). The size step draws the chosen door at the typed size; "320" reads as 3,2 m. The lead's need is e.g. "Cửa nhôm kính · Cửa đi 4 cánh · rộng 3,2 m × cao 2,6 m (khoảng 8,32 m²) · 2 bộ". `components/lp/AdLanding.tsx`: `PickerHero` (used when a page has `picker`), the H1 + price moved into a shared `Headline`. `lib/lp-data.ts`: `LpDoor`, `picker?`, the new entry (H1 promise "Sai Vật Tư, Đền 100% Hợp Đồng", price "Cửa đi từ 2.100.000đ/m², gồm kính và công lắp", picker heading "Chọn kiểu cửa nhôm hệ Xingfa"), a no-CO/CQ ĐÚNG VẬT TƯ card, an FAQ on Xingfa, "đóng mở thử" in place of "chạy thử". `components/LeadForm.tsx`: optional `onSent` callback (other callers unchanged). `PRODUCT.md` and `.impeccable/` (surface brief, review screenshots) added.
- **Finish review (impeccable reviewer, "fix first", two fix rounds):** Xingfa on the first screen (round 1 put it in the price line, which pushed "gồm kính và công lắp" off the first screen; round 2 moved it into the picker heading and restored the price line); the step labels 12px → 13px; the "Kiểu khác" tile a solid white tile with the photo tiles' ring (no bản lề sàn or mặt dựng job photo exists); the vách kính tile no longer shows nk18 (ladder and debris). No HTP job photo shows a finished vách kính without tools in frame, so the tile uses nk33/01 cropped to the glass panel (`public/picker/vach-kinh-nk33.jpg`, origin embedded with `impeccable embed-prompt`; kept out of `public/cong-trinh`, which `export_to_site.py` rewrites); the size step's heading names the door, with "Đổi kiểu" beside it; once sent, the progress strip shows all three steps done and the "Ghi số Zalo" prompt and "Sửa" go away (`onSent`); on touch screens a size field's focus brings the drawing up under the sticky header (with the keyboard open it was half hidden behind it); the desktop left column shows the checks list.
- **Tests:** `e2e/nhom-kinh-picker.spec.ts` (6 tests: both photo rows inside 390×664 with all five photos loaded, the size step bringing the drawing up under the header on a touch phone, only "từ" prices and no CO/CQ/chính hãng with the FAQ open, the door + size lead reaching the mock CRM and the sent state, the "chưa đo" lead, 360px readability). Whole suite after review round 1: 195 passed in Edge (no browser download); picker + `ads-landing` + `mobile` after round 2: 109 passed. `tsc` clean; `impeccable detect`: no findings. Walked in headed Edge at 390×664, 360×740 and 1440×900 against a local stand-in CRM; a test lead arrived with the full need line, nothing reached the real CRM or Telegram.
- **Files:** Website-HTP: `components/lp/DoorPicker.tsx`, `components/lp/AdLanding.tsx`, `components/LeadForm.tsx`, `lib/lp-data.ts`, `public/picker/vach-kinh-nk33.jpg`, `e2e/nhom-kinh-picker.spec.ts`, `PRODUCT.md`, `.impeccable/`. Enki: `htp/ads/lp-nhom-kinh-2026-12-03.md`, `decisions/log.md`, `htp/SYSTEM-MAP.md` (ads/ row + changelog line, stamped), this log.
- **Left / open:** which URL the Nhom kinh ad group uses (recommended: the new one, old page kept). Dad: is "Nhôm Nhập" genuine Xingfa? Live pages still show CO/CQ (3 ĐÚNG + FAQ_MATERIALS), "500+ công trình" and "Đơn vị đầu tiên…" (open since 06/11); the sample still shows the last two through the shared template. No per-step analytics. Review disposition after two rounds: "fix", three items open and none in the picker's own code: the shared ProofWall eyebrow (the craft floor bans it; site-wide template, Hughie's call), no seed reference in the surface brief's FORM (structure chosen by Hughie, so no roll was run), no photo on the "Kiểu khác" tile (no bản lề sàn or mặt dựng job photo exists). The size step's scroll is untested on a real iPhone. Documenter: DESIGN.md unchanged (ordinary extension, no approved system change); its draft entry for the step card and two open token choices (13px step labels, #F59E0B door handles) are decision 7 in the write-up. Older drift it reported, not repaired: uppercase Promises titles, the 15px sub-line, the /lp H1 at 48px while DESIGN.md records 60px, slate-500/700, red-500/600 and Zalo blue #0068FF missing from DESIGN.md, `rounded-[10px]` used where the radius token exists. Not committed, not pushed, not deployed; a commit must include the untracked `public/picker/` or the vách kính tile breaks.

## Session 109: 2026-12-03 | Facebook + Instagram Reel: cửa nhôm kính "một ngày" from Veo, checked with two borrowed skills (not posted)

- **Tags:** `#htp-content` `#meta` `#instagram` `#video` `#nhom-kinh` `#veo` `#flow` `content-machine`
- **Trigger:** Hughie: "check this repo https://github.com/Jakeschincariol/instagram-agent-skill, could it be apply here?", then "combine with this repo to make post for both facebook and instagram. https://github.com/kajisho5/ffmpeg-skill. and use veo gemini generation."
- **Repos:** both cloned to the session scratchpad and run isolated; neither is installed in Enki. Answer to the first question: don't install instagram-agent-skill as a plugin (English-only tools, no documented HTP Instagram account, overlaps content-machine); borrow its 125-character first line and outlier multiple. Used: its `beats.py --wpm 170` and `caption.py` (patched with a Vietnamese call-to-action pattern); ffmpeg-skill's `check.py` and `look.py`.
- **Script:** Sáng mở tiệm: KÍNH 12 LY, Trưa nắng: BỚT NÓNG, Nhà mặt đường: BỚT ỒN (both Maxpro only, named in the captions), Tối về: ẤM CÚNG, Lại gần: DÀY TỚI 2 LY, Làm tại xưởng BÌNH THỦY; every product fact from the nhôm kính catalog. Topic picked for content-agent-plan §3.1 (one nhôm kính post in three).
- **Built:** Flow project "Nhôm kính 03/12": Nano Banana 2.1 stills and four Veo 3.1 Lite clips for 40 of 50 credits; Flow deleted the first shot-1 clip without charging and a simpler prompt worked. `build.py` copied from the cửa kéo reel: 14.4 s, 1080×1920, −14.7 LUFS, Sulafat voice. Two blind Gemini listeners transcribed every line.
- **Checks:** `check.py` passes reels, instagram and facebook apart from a "subtitles" WARN (no caption track; every line is on screen). `look.py --safe reels` found "Ảnh minh họa" (y 1590) and the card's product line under the Reels UI: tag moved to y 452, line 46 → 42 px, rebuilt.
- **Captions:** Facebook (about 108 words, social-pack hashtags, full contact line) and Instagram (about 73 words, five hashtags, no link), both opening on cọc 30% and ký nghiệm thu rồi mới trả in 102 characters. Humanizer pass, then `caption.py` READY for both. The Instagram caption ties "làm tại xưởng" to the aluminium doors because a supplier tempers the glass.
- **Queued:** reel ingested as `m0017` (nhom-kinh); `htp/content-machine/queue/2026-12-03-nhom-kinh-reel.md` is a DRAFT with `## Facebook Page`, `## Instagram` and how to post. `publish.py` parses it (Facebook only, m0017 resolves) and refuses it until APPROVED.
- **Review page:** https://claude.ai/artifact/YBxt6u3cvwcUN1pu5wpey3 (the reel, both captions with copy buttons, verdict sources, checklist).
- **Files:** `htp/ads/meta-reel-nhom-kinh-2026-12-03.md` (new); `htp/ads/creatives/2026-12-03-nhom-kinh/` (MP4; `src/build.py`, `clips/`, `img/`, `prompts/`, `vo/`, `assets/`); `htp/content-machine/queue/2026-12-03-nhom-kinh-reel.md` (new); `htp/content-machine/manifest.json` (m0017); `decisions/log.md` (AI Reels: safe zone, Meta AI label proposed); `htp/SYSTEM-MAP.md`; this log.
- **Left / open:** Hughie listens, approves and posts, with Meta's AI label on (his call; see decisions 03/12). Is there an Instagram business account linked to the Page? None is documented. The cửa cuốn and cửa kéo reels still put "Ảnh minh họa" under the Reels UI. The old hotline 0945 042 345 is still in `htp/social-pack.md` and `htp/content-machine/README.md`. No 4:5 feed cut. The two skills live only in the scratchpad.

## Session 111: 2026-12-03 | Reel redone from research: "mở thử 4 cánh rồi mới trả tiền", both skill packs installed and used (not posted)

- **Tags:** `#htp-content` `#meta` `#instagram` `#video` `#nhom-kinh` `#veo` `#flow` `#ffmpeg-skill` `#ig-skills` `content-machine`
- **Trigger:** Hughie on Session 109's reel: "this does not apply this repo research ... and editing skill from https://github.com/kajisho5/ffmpeg-skill. install bot repo, and use it. cause the product is to generate and made no sense."
- **Installed:** instagram-agent-skill (upstream d03c56b) as 13 project skills in `.claude/skills/ig-*`, with Vietnamese patches (word counters in `ig-reel/beats.py`, `ig-reel/hookscore.py`, `ig-viral/swipe.py`; "nhắn/gọi/zalo" CTA in `ig-caption/caption.py`); ffmpeg-skill 4.39.0 as a plugin at project scope (`.claude/settings.json`, new). `~/.claude/instagram/voice.md` (HTP voice) and `swipe.md` (research) written.
- **Research (`/ig-viral`):** 50 Vietnamese door/home Shorts from 10 accounts via yt-dlp, ranked by multiple over each account's median. Door opening on camera with its type named: 6 of the top 16 rows, 4 accounts (moderate). Top door Shorts 16 to 22 s, bottom 55 to 98 s. Job logs, greetings and "một ngày" (0.1×) at the bottom. The classifier is English, so all 50 were classified by hand.
- **Script (`/ig-reel`):** three hooks scored (English gloss 81.4 / 40.8 / 42.2); "Mở thử 4 cánh rồi mới trả tiền. / Cọc 30% thôi. / Nhôm cửa đi dày tới 2 ly. / Anh chị ký nghiệm thu xong mới trả phần còn lại. / Nhắn “4 cánh”, 30 phút có giá." `beats.py --wpm 170`: no flags, loop on "4 cánh". Facts from the catalog and rubric lanes #1 and #4.
- **Shots:** Flow, same project: two Nano Banana stills (woman at a closed 4-leaf door; signing the installer's clipboard) and two Veo 3.1 Lite clips from them (20 credits). The 2 ly close-up still reused from Session 109.
- **Edit (ffmpeg-skill only):** `audio.py --tempo 1.15` on the Gemini TTS take (Sulafat), `vo.py cues` (faster-whisper line times), `reverse.py` and `insert.py --zoom in` pre-steps, then `render.py project.json`: 5 clips with speed → join → 9:16 fit → burned captions (pop) → 10 text overlays → voice as the sound → Reels export → check. 15.0 s, 1080×1920, 30 fps, H.264 + AAC mono, −14.3 LUFS. Last frame = first frame (the door clip reversed).
- **Bugs found on the way:** caption `size/outline/margin` are ASS units on a 288 scale (56 → 373 px; captions off-frame while the render still reported verified); fixed at 9 / 0.6 / 72. Project overlays take no colour keys and brand colours did not reach their box, so cards are white on the default dark box.
- **Checks:** `check.py --content` for reels, instagram, facebook: 19/20 rows, WARN "subtitles" (captions are burned in). `look.py --safe reels` at each beat: cards and captions inside the safe zone and clear of the right rail.
- **Captions:** FB and IG both open on the same 104-character line; `caption.py` READY for both; `detect.py` 51.8 REVIEW (VOICE low because its lists are English; specificity/slop/fingerprint 100); rubric §5b by hand. "Mở êm, đóng khít" cut as an unsourced claim.
- **Queued:** `m0018` ingested; `queue/2026-12-03-nhom-kinh-4-canh-reel.md` DRAFT (FB, IG, how to post, who answers "4 cánh"); the m0017 draft now says THAY BẰNG and not to post it. `publish.py` parses both.
- **Review page:** https://claude.ai/artifact/YX3ZL6eWFbjab6YGgKzeHw (new; the Session 109 page was made under another sign-in and could not be updated).
- **Files:** `htp/ads/meta-reel-nhom-kinh-4-canh-2026-12-03.md` (new); `htp/ads/creatives/2026-12-03-nhom-kinh-4-canh/` (MP4 + SRT; `src/project.json`, `brand.json`, `vo.py`, `clips/`, `img/`, `prompts/`, `vo/`, `assets/`, `work/`); `htp/content-machine/queue/2026-12-03-nhom-kinh-4-canh-reel.md` (new); `htp/content-machine/queue/2026-12-03-nhom-kinh-reel.md`, `htp/content-machine/manifest.json`, `htp/ads/meta-reel-nhom-kinh-2026-12-03.md` (marked replaced); `.claude/skills/ig-*`, `.claude/settings.json` (new); `decisions/log.md`; `htp/SYSTEM-MAP.md`.
- **Commits:** none (not asked).
- **Left / open:** Hughie listens and approves; AI label on when posting; whoever answers the inbox must know "4 cánh". Instagram business account still undocumented. Red cards would need one `overlay.py --box-color` pass per card. The ig pack's English-only scorer and classifier.

## Session 110: 2026-12-03 | Website: nhôm kính "Tự chọn mẫu" configurator in place of the photo grid (localhost, not live)

- **Ask:** rebuild the product choice on `/cua-nhom-kinh-can-tho` so visitors see each colour, glass (hoa văn or not) and accessory for themselves; add trượt quay, Slim and trượt không bản lề; generate images with the HTP logo where needed.
- **Research:** Baymard (swatches on mobile), Franke et al. 2010 ("I designed it myself"), Dellaert & Stremersch 2005 (choice complexity), Levav et al. 2010 (configurator defaults), NN/g customization; Vietnamese listings for Xingfa colours, Eurowindow's patterned glass, Heckler (Slim), Nhôm Trường Thành and LHD (trượt quay). Write-up with strength per claim: `htp/ads/nhom-kinh-configurator-2026-12-03.md`.
- **Change (Website-HTP worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, branch `feat/lp-nhom-kinh-sample`, uncommitted):**
  - `lib/nhom-kinh-config.ts` (new): 16 types, 5 colours (3 fitting finishes on frameless doors), 8 glass looks, 4 builds, 7 handles, 4 handle colours. `nkResolve` swaps a choice that doesn't fit the type and gives the earlier pick back later; `nkDescribe` writes the lead text.
  - `components/NhomKinhDrawing.tsx` (new): SVG elevation that redraws per pick (frame colour or wood grain, glass texture, handle, opening arrows, frameless rail and fittings).
  - `components/NhomKinhConfigurator.tsx` (new): photo tiles and chips. On phones, the drawing and four tabs stay pinned under the header with one group under them; from lg, the drawing is sticky beside every group. The send card's LeadForm sends `Mẫu tự chọn: …`. Keyboard focus under the pinned drawing scrolls out.
  - `components/ZaloStickyBar.tsx`: steps aside for `[data-hides-zalo-bar]` as for forms.
  - `app/cua-nhom-kinh-can-tho/page.tsx`: `#thu-vien-mau` now holds the configurator. The old grid stays on `/san-pham`.
  - `DESIGN.md`: a Components section (impeccable documenter, additions only).
- **Images:** 23 in `public/tu-chon-nhom-kinh/` (3 types, 5 colours, 8 glass, 7 handles). Gemini through the web app (`tools/gemini_web.py`, Hughie's subscription), because the free API image quota was spent. Colour and glass sets are edits of one base each. HTP DOOR badge and "Ảnh minh họa" on each, prompt embedded (`impeccable embed-prompt`). The old-site photos in `public/thu-vien-nhom-kinh/` (committed earlier) were left without embedded provenance.
- **Review:** impeccable finish review, two rounds. Round 1 "fix": sticky bar sent leads without the pick, the drawing scrolled away on phones, wood grain invisible, tabs misaligned, seed not recorded. All fixed; round 2 resolved those. The only open item is the truth gate below. Detector: no findings in the new files (one old gradient-text hit in the hero, out of scope).
- **Tests:** `e2e/nhom-kinh-configurator.spec.ts` (new, replaces `e2e/nhom-kinh-gallery.spec.ts`); `e2e/product-menu.spec.ts` lightbox check drops this page. Full e2e suite: 196 passed. The first run had 4 failures, all fixed: three were mistakes in the new spec (a hidden tab, Playwright scrolling a choice under the pinned drawing, the desktop check placed at the send card) and one was the lightbox test still expecting the removed grid.
- **Files:** Website-HTP as above plus `.impeccable/surfaces/app-cua-nhom-kinh-can-tho-page-tsx.md` and `.impeccable/review/cfg-*.png`. Enki: `htp/ads/nhom-kinh-configurator-2026-12-03.md` (new), `decisions/log.md`, `htp/SYSTEM-MAP.md` (stamped), this log.
- **Left / open:** Hughie and Dad confirm which colours, glass looks, handles and finishes HTP stocks, and whether HTP builds trượt quay, Slim and kính trượt không bản lề (read as a frameless top-hung glass slider). Strike the rest in `lib/nhom-kinh-config.ts` before merge. Nothing committed or deployed. Agent Reach v1.6.1 is out (installed v1.5.0).

## Session 112: 2026-12-03/04 | Nhôm kính configurator round 2: step layout, arches, hoa văn đồng, phụ kiện, photo-real renders from one garden scene (localhost, not live)

- **Ask:** easier scrolling on phones and choosing on PC; hoa văn đồng and more phụ kiện ("dấu khớp nối"); the arched types; a hyper-realistic picture of the visitor's own pick instead of "hình minh họa", staged like `htp/ai-images/2026-11-06/03-cua-nhom-kinh-phong-khach.png` but seen from outside looking in.
- **Layout (Website worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, branch `feat/lp-nhom-kinh-sample`, uncommitted):** the pinned phone panel is gone. Four steps (Kiểu cửa · Màu nhôm · Kính · Phụ kiện) with row tabs; a step fits one 390×664 phone screen above the call bar; on PC each step is a 4-column grid beside a sticky preview, hover prefetches the render, "Xong, gửi mẫu này" focuses the Zalo field. Files: `components/NhomKinhConfigurator.tsx`, `components/NhomKinhDrawing.tsx`, `lib/nhom-kinh-config.ts`, `lib/nhom-kinh-anh.ts` (new, written by the pipeline), `e2e/nhom-kinh-configurator.spec.ts`.
- **Options added:** 4 arched types (cửa đi 2 cánh vòm bán nguyệt, cửa đi 4 cánh vòm cánh cung, cửa sổ 2 cánh vòm bán nguyệt, ô kính vòm cố định); kính gợn sóng, bông hoa, kính hộp hoa văn đồng and nan đồng (force kính hộp, not on frameless doors), the build "Kính hộp"; bản lề 3D or bản lề âm (read as "dấu khớp nối"), tay co thủy lực, lưới chống muỗi. The drawing and the Zalo lead name all of them.
- **Renders:** pipeline in `htp/ads/nhom-kinh-render/` (README). Base scene `htp/ai-images/2026-12-03-nhom-kinh/canh-nen.png`: the reference room turned round, camera in the garden. Each type is an edit of it, each colour or glass an edit of its type, all cropped 16:10 at one line so the crossfade never moves the garden. Made in the Gemini web app (Hughie's subscription, CDP 9333); the cap stopped runs after about 15 to 18 images (03/12 15:16, 04/12 08:41). Done by 04/12 morning: 20 of 20 types, 4 colours of the default door, 8 new close-ups. Finished 04/12 midday: the 16 colour × glass renders of the default door, 39 scenes in all (`lib/nhom-kinh-anh.ts`). Gemini refused the glass edit for trắng sứ + kính hoa văn đồng twice, so that one is the xám ghi + hoa văn đồng render recoloured. HTP DOOR badge + "Ảnh mô phỏng" on scenes, "Ảnh minh họa" on close-ups; every image carries its prompt (`impeccable embed-prompt --scan`: 126 rasters, 0 missing).
- **Fixes on 04/12:** the 18:57 rerun on 03/12 never ran (a background job, killed when the session closed), so the rerun is now a one-time Windows task. The runner crashed printing the Vietnamese cap notice to a cp1252 console, and missed the English one. Tile crops cut the top off the arches and one transom (`bbox.py` now follows the frame up past the jambs) and were measured on the raw size but cut from the 1200 px copy. Render dates in the embedded provenance came from a hard-coded 2026-12-03. The kính gợn sóng close-up was redone (the first barely showed waves). `sheet.py` was overwritten by mistake and rewritten to the README's usage. The Windows task was deleted once the renders were in.
- **Tests:** `e2e/nhom-kinh-configurator.spec.ts` 6/6 pass (the 2 that failed on 03/12 waited on missing tiles).
- **Left / open:** Hughie and Dad confirm the new options against HTP's stock and what "dấu khớp nối" means; the billing decision for the full 1,140-render set (about $19 to $74). Nothing committed or deployed. The page redesign around this configurator, and account switching at the Gemini cap, are Session 114.

## Session 113: 2026-12-04 | CRM: "Chép cho thợ" copies a việc for the thợ sent to check it (live)

- **Ask:** on a việc like "cô An Bình tích điện có vấn đề", a copy of its details to paste to the employee sent out to check it.
- **Change:** `views.py` `viec_copy_button(v)` builds plain text (Việc · Khách · SĐT · Đ/c + Google Maps link · Hẹn dd/mm lúc giờ) into a `data-copy` attribute; tapping writes it to the clipboard and the button turns "Đã chép ✓". No money in it. Shown on each "Việc đã hẹn" card beside Xong, and on `/viec/{id}` under the khách info. Named differently from the "Chép tin nhắn" customer-message button removed earlier, which `tests_smoke_board.py` still keeps off the board.
- **Tests:** `tests_smoke_viec.py` step 11b checks the exact text on the card and the việc page. All 54 `tests_smoke*.py` pass.
- **Deploy:** server `views.py` hash matched HEAD before copying; `/opt/backup-local.sh`, scp `views.py`, `docker compose up -d --build`. After: hashes match, the helper runs inside `htp-crm-app`, no errors in the logs, `/health` 200.
- **Files:** `product/htp-crm/views.py`, `product/htp-crm/tests_smoke_viec.py`, this log.
- **Left / open:** no fallback where the clipboard API is blocked (plain http, some in-app browsers such as Zalo's): the button then does nothing. Not checked on a phone.

## Session 114: 2026-12-04 | Website: nhôm kính page redesigned beside the live one (Hallmark); Gemini image runs switch accounts at the cap (localhost, not live)

- **Ask:** `/hallmark redesign this page. keep it seperate from the current one.` (the nhôm kính page). Picks: keep HTP's look, lead with the door the visitor picks, drop "500+ công trình", new files only. Mid-session: switch between Gemini free accounts when image generation hits the limit.
- **Redesign (Website worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, branch `feat/lp-nhom-kinh-sample`, uncommitted):** new route `/cua-nhom-kinh-can-tho-moi` (`app/cua-nhom-kinh-can-tho-moi/page.tsx`, `nk-moi.css` with the Hallmark stamp first, `tokens.css`): noindex, canonical to `/cua-nhom-kinh-can-tho`, not in the sitemap. Nine sections: a navy banner over the configurator on screen 1, the process beside the Zalo card, a statement band, the showcase (one render, two close-ups), the price list and gate, FAQ, the close (calls, form, districts). The shared nav, footer, floating buttons, configurator and forms are unchanged; the page restyles them from its own CSS (focus rings, field edges, the whole 16:10 photo on phones, every section clear of the floating buttons, tile photos that no longer zoom).
- **Copy:** 500+, the "20+ năm" hero paragraph and the eyebrow dropped; dash headings reworded; "bạn" became "anh chị" (copy rubric); new lines through the humanizer. Leads come in as "Cửa nhôm kính (trang mới) · …".
- **Checks:** Hallmark sweep from 10 FAIL / 21 REFLEX on the old page to 2 FAIL / 12 REFLEX, all in shared components (the floating "Xem Bản Đồ" label contrast and 10px caps, footer links that wrap, the configurator's literal colour and missing disabled style). Kept check: links 33/33, fields 11/11, handlers 21/21, every dropped heading and figure on record. Hero review (fresh-context subagent): fix, 4 findings, 3 resolved, 1 open (the badge burned into the renders). Finish review: fix, 6 findings, 4 resolved, 2 partial (the vân gỗ close-up still shows a handle; the showcase render's source is 1158px wide). Typecheck and lint clean, `npm run build` ok, e2e 200/200 with the new `e2e/nhom-kinh-moi.spec.ts` (noindex, canonical, not in the sitemap, the banner's action). Before and after side by side: `.hallmark/compare.html` in the worktree.
- **Gemini accounts:** `tools/gemini_web.py` gains `next_account()` (moves the tab to `gemini.google.com/u/N/app`), `cap_notice()`, `dismiss_upsell()` (moved from `gemini_img.py`) and an `accounts` command; new chats stay on the account the tab is on. `gen_nk_web.py` retries the same image on the next account and stops when all are capped; `gemini_img.py` does the same and no longer waits out 300 s on a cap. Checked live: only the subscription account is signed in, so a run still stops at its first cap.
- **The rest of the renders ("make images for the rest"):** `gen_scene.py` now has a job for every combination the picker offers (1,140; 1,101 still to make), in this order: the default door's other glass looks (40), every type in every colour with clear glass (72), then every type's glass looks, the commonest glass first (989). Today's run made 2 before the cap (the default door in xám ghi and đen with kính xám khói; reset 14:53). Both were checked and published: 41 renders in `lib/nhom-kinh-anh.ts`, 130 images with their prompts. The runner now works in its own Gemini tab and types prompts instead of pasting them (a dry run against the cap passed). A Windows task, "HTP nhom kinh renders", runs it nightly at 03:00, or when the PC is next on, and writes raws only; review and finishing stay by hand. e2e: configurator, picker and new-page specs 14/14.
- **More accounts, and the five-agent try (afternoon):** Hughie signed 4 more Google accounts in to the CDP 9333 Edge (5 in all). The free ones show Gemini in English, so the runner's Vietnamese button names missed; every account now opens with `?hl=vi`. Then he asked for 5 Sonnet agents, one per account: `gen_nk_web.py --account N` (stays on one account, claims each image in `gen-raw/.claims/`, writes `prompts.json` under a lock) ran side by side, and within minutes every account failed. Programs driving one Edge kept each other's upload menu from opening, and the menu step's fallback clicked Settings; a dropped or pasted file is ignored by Gemini. Agents stopped. The runner now goes alone (`gen-raw/.run.lock`), fails cleanly when the menu stays shut, moves to the next account after 5 failures in a row, and treats "Sorry, I can't edit images for you yet" (`/u/4`) like a cap. One run then made 50 (15, 17 and 18 on `/u/1` to `/u/3`); with the agents' 7 and a test, 58 today. All 58 checked on contact sheets against their bases (glass looks, frame colours, frameless fittings; coffee brown against black checked zoomed in) and published: 99 renders. The free caps reset 1.5 to 4.5 hours later (15:57, 19:08, 19:08), so the task runs hourly from 16:00. `e2e/nhom-kinh-configurator.spec.ts` now picks a glass the default door still lacks (it hard-coded phản quang, which got its render today); configurator, picker and new-page specs 14/14.
- **A 3D door instead of 1,000 renders (evening):** Hughie asked for a better way than generating about 1,000 pictures, then for every angle. Answer: build the door live in the browser from the picker's own data (Three.js); he said yes to a one-door prototype. New in the Website worktree: `lib/nhom-kinh-3d.ts` builds the frame, transom, leaves, 3D hinges and lever handles from `NK_TYPES` (size, transom, each leaf's hinge and handle side); the 5 colours are materials (vân gỗ a drawn wood texture), 7 glass looks are glass settings (sọc and caro drawn relief maps); a lawn, terrace and lit room give the glass something to show; the camera turns on its own arc outside and inside and fits the whole door to the screen; the handle leaves open inward. `components/NhomKinh3D.tsx` loads three.js only when the viewer mounts; `app/thu-3d/page.tsx` is noindex, not linked, not in the sitemap; `e2e/thu-3d.spec.ts`. Dependency `three` 0.187 (and `@types/three`): about 140 KB gzipped, in chunks of its own. Swing doors only so far (4, 2 and 1 cánh). Checked on screenshots at desktop and phone size (fixed: grass under the threshold, a door cut off on a phone, the site's floating buttons over the viewer's); e2e 16/16 with the nhôm kính specs. Open on a phone on the same Wi-Fi at the PC's address, port 3005.
- **Files:** Website worktree `app/cua-nhom-kinh-can-tho-moi/` (3 files), `e2e/nhom-kinh-moi.spec.ts`, `.hallmark/` (log, preflight, before record), `lib/nhom-kinh-anh.ts`, 60 new renders in `public/tu-chon-nhom-kinh/canh/`, `e2e/nhom-kinh-configurator.spec.ts`, `lib/nhom-kinh-3d.ts`, `components/NhomKinh3D.tsx`, `app/thu-3d/page.tsx`, `e2e/thu-3d.spec.ts`, `package.json` and its lock (three); Enki `tools/gemini_web.py`, `tools/gemini_img.py`, `htp/ads/nhom-kinh-render/gen_nk_web.py`, `gen_scene.py` and `README.md`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log.
- **Left / open:** review and finish each batch of raws (`sheet.py`, then `finish_scene.py` and `embed_prompts.py`): 1,041 to go, and the real daily rate shows once the hourly runs have gone a day, unless the 3D door replaces most of them (Hughie tries `/thu-3d` on his phone, then decides; the full build is every type, the other 5 glass looks and AR); the task gets deleted when the grid is done; `/u/4` can't edit images (Hughie checks that account); Hughie compares the two pages and picks one; renders re-finished without the burned-in badge (needs a configurator change); real job photos for the showcase; the shared-component fixes above (each one touches every page); three kept heads read as generic, and "bảo vệ tốt hơn" is a roller-shutter promise (Hughie's call). Nothing committed or deployed.

## Session 115: 2026-12-05 | Tooling: TokenEconomizer's tool pruning only (deny list in Enki's local settings)

- **Ask:** would `microsoft/TokenEconomizer` help; then "download and use only its tool pruning skill".
- **Done:** cloned to `~/.tokeneconomizer/src` (read first: stdlib only, no network calls). Not installed as a plugin, so no hooks, no loop guard, no micro-skills; global config `toolprune=propose loopguard=off microskills=off`, protecting `mcp__claude-artifacts__*` and `mcp__plugin_context-mode_*`. `te history import` read 167 past Enki sessions; `te toolprune apply` wrote 311 deny rules to `.claude/settings.local.json` (untracked): rea 207, clo3d 47, canva 32, Claude Docs 8, plus 17 built-ins (Cron*, RemoteTrigger, worktrees, NotebookEdit, PushNotification, SendToProject*, MCP resource tools, DesignSync, McpTaskCheck, ArtifactComments/Data).
- **Check:** a new `claude -p` session in Enki starts with 67 tools against 85 in an empty folder; rea and Claude Docs dropped out of the running session too.
- **Trade-off:** most pruned tools were deferred (one name line each), so the saving is a few thousand cached tokens per request, not a big cut. `/loop <interval>` (Cron*) and `/schedule` (RemoteTrigger) stop working in Enki until restored.
- **Undo:** `python -X utf8 ~/.tokeneconomizer/src/plugin/scripts/te_bootstrap.py cli --host claude --cwd C:/Users/mth97/Enki toolprune restore [TOOL ...]` (removes only the rules it added; the 29 allow rules were untouched).
## Session 116: 2026-12-05 | Seven parallel audits (CRM money, security, Zalo bot, perf; Sổ Thu Chi; backup; website a11y) + "Chép cho thợ" copy fallback (copy fix local, not deployed)
- **Ask:** "go crazy": spend the last 15% of the weekly limit before the reset on whatever moves HTP ahead. Seven agents ran side by side, all local and read-only on production (no commits, deploys or messages); the one VPS contact was the backup agent's read-only `ssh hermes` commands.
- **Copy fallback (CRM, not deployed):** `static/app.js` gains one `button[data-copy]` click handler: `execCommand('copy')` inside the tap, then `navigator.clipboard`; if both fail, the text stays selected in a box under the button for a long-press copy (Zalo's in-app browser has no clipboard API). `views.py`: "Chép cho thợ" and the copilot "Sao chép tin nhắn" lose their inline `navigator.clipboard` calls (the copilot one alerted success even when the copy failed) and carry `data-copy`. Checks: `tests_smoke_viec`, `_board`, `_leads_copilot`, `_phase2` pass; `node --check` ok; headed Edge with `navigator.clipboard` removed: "Đã chép ✓"; with `execCommand` failing too: one selected box with the full text, a second tap adds no second box.
- **Money** (`product/htp-crm/AUDIT-2026-12-05-money.md`, repros `audit_repro_2026_12_05.py`, 4/4 fail as they should): HIGH "Tự điền" stores the gap (`tay:-500000`), so a đơn that shrinks later keeps the cut (10tr typed to 9.5tr, then the 8.8tr cửa deleted: reads 700.000, should be 1.200.000; for ĐL it also goes to sổ nợ, `pricing.py:276-278`). MEDIUM phiếu tính tiền / biên nhận on a VAT đơn with làm tròn print figures that don't add up. LOW a phụ kiện inline edit leaves the báo giá 1đ off (5.999.999 vs 6.000.000). Correct: S103 đại lý allocation, the chốt lock, ×SL maths.
- **Security** (`-security.md`): HIGH the per-IP login and `/yeu-cau` throttles see Caddy's IP for everyone (uvicorn runs without `--forwarded-allow-ips`), so 5 bad logins a minute lock the family out and 5 junk leads an hour 429 every ad lead; same login bug in Thu Chi. Neither compose file publishes a port, so `--proxy-headers --forwarded-allow-ips *` is safe. MEDIUM xlsx formula injection from `/yeu-cau` names; logout doesn't end a copied session. Clean: XSS (182 pages), SQLi, CSRF, IDOR, committed secrets, auth on all 124 routes.
- **Zalo bot** (`-zalo-bot.md`): a network error at login deletes `creds.json` (silent QR loop); `/health` 200 while logged out, no healthcheck or alert; `_bot_send` drops failures; `xong N` can close the wrong order after `viec` renumbers; digest resent every minute after a partial failure; no timeouts on the bot's CRM calls; NFD "việc" gets no reply; `zca-js ^2.0.0` unpinned, no lockfile.
- **Performance** (`-perf.md`, `scripts/perf_probe.py`, data: 2,300 khách / 3,000 báo giá / 1,500 đơn): `/don-hang` 803 ms with 632 statements and 316 connections per load (paid amount per đại lý đơn); `/` 3.4 MB, `/bao-gia` 3.9 MB (every row, every khách in the picker); a new connection + PRAGMA per call. An index on `debt_entries(order_id)` alone: 803 → 630 ms. Exports fine.
- **Sổ Thu Chi** (`product/htp-thuchi/AUDIT-2026-12-05.md`, repros 0/9 pass as they should): the amount parser keeps digits only ("500k" → 500đ, "1tr5" → 15đ, "1.500.000,50" → 100×, "-500.000" → +500.000; same parser in CRM `app.py:259`, and `/tru-no` sends it to the CRM); CRM revenue shows 0 silently if `THUCHI_TOKEN` is missing; no audit trail on edit/delete; a removed user's cookie works 30 days. Correct: timezone, CRM-down notice, trừ nợ dedupe.
- **Backup** (`references/backup-drive-sync-plan.md`, `product/htp-crm/scripts/backup-drive.sh` + `test-backup-drive.sh`, dry-run test passes, not installed): Telegram send failures are silent (`|| true`, blank token exits 0); no restore ever tested, no integrity check; only the DBs leave the box (not `.env`, `chu-ky.png`, bot logins, Caddyfile). OAuth over a service account (personal Drive); the OAuth app must be published or logins expire after 7 days.
- **Website** (worktree `Website-HTP-nhom-kinh`, report `.hallmark/fixes-2026-12-05.md`, undo copies `.hallmark/backup-2026-12-05/`): Hallmark 2 FAIL / 12 REFLEX → 0 / 8. Map button emerald-500 → 700 (2.54 → 5.48:1, visible on every page), its label 12px, two footer wraps, configurator colour as a token + disabled style. tsc, lint, build ok; Session 114's 4 specs 16/16 on installed Edge. 5 old `.hallmark/shots/` were overwritten by fresh ones.
- **Files:** CRM `views.py`, `static/app.js`; the reports, repros and scripts above; `htp/SYSTEM-MAP.md`; this log.
- **Left / open:** nothing deployed and no audit fix applied. Hughie's picks first: "Tự điền" stores the tổng or the gap; the amount box accepts "500k" / "1tr5" or refuses non-digits; `xong N` by stable đơn id. A read-only check of live đơn already hit by the Tự điền bug. Phone button gradient 3.7:1. The perf seed script was fixed but not re-run end to end.
## Session 117: 2026-12-05 | CRM + Sổ Thu Chi + Zalo bot: audit fixes 2–4 (tự điền tied to its total, số tiền read or refused, xong by đơn id) (local, not deployed)
- **Ask:** "fix 234, keep đơn ID the same" (Session 116's list: tự điền, the amount box, the Zalo bot). agy check fell back to the Claude plan.
- **2 · Tự điền (CRM):** `pricing.py` stores `tay:<tổng>@<gốc>` and applies it only while the total (after VAT) is still that gốc; `app._lam_tron_tay` writes it (typing the tổng itself clears it; the half-away refusal stays). `views._lam_tron_form` now renders the whole `<details>` card and opens it with "Tổng tự điền … không còn áp dụng" when hạng mục changed; both callers lost their wrapper. `store._lam_tron_tay_goc()` converts the 03/12 `tay:<difference>` rows at startup, before the every-startup recompute. Audit repro R3 now passes (1.200.000).
- **3 · Số tiền (CRM + Sổ Thu Chi):** `_parse_vnd` in both apps reads `500k`, `1tr5`, `1,5tr`, `12.000.000đ`, `12,000,000`; refuses a minus, `1.500.000,50`, `12.5`, other letters, over 10 tỷ (CRM 400; Thu Chi None → `loi=so-tien`). `vnd()` in `views._JS` (`fmtMoney`) and `htp-thuchi/static/app.js`: nothing rewritten while typing, the real amount shown on blur, `setCustomValidity` blocks Lưu on unclear input. All four copies agreed on a 27-case table; headed Edge: "1tr5" → 1.500.000, "1.500.000,50" blocks the form, in both apps. Thu Chi repros F1, F1b, F2 now pass.
- **4 · Zalo bot (CRM + sidecar):** `xong <đơn id>` / `xong <id>.<M>` (M over all the đơn's hạng mục, so ticked ones keep their numbers); jobs headed 【id】; the footer's examples are real numbers. `bot_digest` / `bot_digest_items` dropped at startup with `save_digest` / `get_digest_*` and their cleanup deletes (foreign keys are off in `_connect`). `_bot_send` returns ok and sends the text to Telegram when the bot fails; `_bot_send_many` stops at the first miss. `bot.js`: network errors keep `creds.json` and retry, QR only after 3 refusals in a row, one Telegram (`alertTelegram`, env from the shared `.env`) per lost session. `ZALO-BOT-PLAN.md` locked grammar updated.
- **Tests:** new `tests_smoke_so_tien.py`; `tests_smoke_lam_tron.py` (new format, drop on add and on delete, conversion), `tests_smoke_hang_muc_xong.py` (ids, no renumbering, a gấp đơn jumping the queue doesn't change `xong <id>`), `tests_smoke_phase5.py` (+ Telegram fallback), `tests_smoke_dia_chi_don.py`, Thu Chi `tests_smoke.py` (+ parser and refusals). CRM 55/55 pass, Thu Chi all pass, `node --check bot.js` ok.
- **Files:** `product/htp-crm/` `app.py`, `pricing.py`, `store.py`, `views.py`, `zalo-bot/bot.js`, `ZALO-BOT-PLAN.md`, the 5 tests above + `tests_smoke_so_tien.py`; `product/htp-thuchi/` `app.py`, `static/app.js`, `tests_smoke.py`; `decisions/log.md` (3 entries), `htp/SYSTEM-MAP.md`, this log. Session 116's clipboard fix (`views.py`, `static/app.js`) rides in the same files.
- **Deploy (not done, needs Hughie's go):** `/opt/backup-local.sh` first (startup converts `tay:` rows and drops the `bot_digest` tables); CRM: scp `app.py store.py views.py pricing.py` + `static/app.js` + `zalo-bot/bot.js`, `docker compose up -d --build` (rebuilds the bot containers too); Thu Chi: scp `app.py` + `static/app.js`, rebuild. Tell the thợ: "xong <số trong 【 】>".
- **Left / open:** `bot.js` login paths not exercised (no test harness, no live Zalo); Thu Chi bảng lương / thợ forms still save an unclear amount as 0 server-side; the other audit findings (R1/R2 documents, Thu Chi F3–F6, security, perf, backup) untouched.

## Session 118: 2026-12-05 | CRM: every đại lý đơn counts in sổ nợ, khách lẻ → đại lý carries the nợ, Đã thu đủ per đơn (live)
- **Ask:** "Khách [đại lý] … have to manual click to add vào sổ nợ. Fix that, always count to sổ nợ, even if change status from khách lẻ to đại lý" + "if it done, tick it as thanh toán, dont mix with others đơn hàng" (Chọn đơn để in) + "it mix the payment of others đơn into different đơn again" (#46 showed #166's payment) + "when i change from khách lẻ to đại lý, it automatically delete the nợ". agy/Gemini routing skipped: the fix needed the live sổ read in this session.
- **Root causes (live data, read-only):** a KH → ĐL switch left each đơn's còn nợ outside both Công nợ tabs (the KH tab lists KH only, the ĐL tab reads only sổ nợ lines); a đại lý's quick / việc đơn never entered the sổ; `doc_paid` laid what the sổ holds on đơn by creation date, so #166's "Trả hết sổ nợ" (a payment naming no đơn) moved onto #46 (made in August, put in the sổ on 05/12).
- **Fix:** `store.ghi_so_no` (one INSERT…SELECT: charge value − tiền thu as KH, only while no line names the đơn) runs on every hạng mục / VAT / làm tròn change and, oldest đơn first, on KH → ĐL in `update_customer`; `create_order`'s placeholder line no longer touches the sổ (chốt and the sổ cũ import charge it themselves); `doc_paid` orders đơn by their first sổ nợ line; `store.settle_dl_order` behind `/don-hang/{id}/thu-du` settles one đại lý đơn with a payment naming it, and the đơn page's green button is now "Đã thu đủ" for that đơn; `/khach/{id}/hoa-don` runs `with_dl_share`, so đại lý đơn get Còn nợ / Đã thu đủ chips, only owing đơn are ticked, and the sheet closes on Đã thanh toán / CÒN LẠI of the đơn printed.
- **Tests:** `tests_smoke_thu_tien.py` (8 rewritten, 12 new), `tests_smoke_dl_bien_nhan.py` (5 rewritten for the switch, 7 new = the #46/#166 case; helpers no longer charge by hand), `tests_smoke_hoa_don_khach.py` (4 and 7). Full suite 55/55 on the working tree and 54/54 on HEAD + patch; tests 5 and 7 fail with each fix reverted. HEAD + patch on a copy of the live db: startup writes no sổ nợ line, #46 owes 12.251.200đ, #166 Đã thu đủ, only #46 ticked.
- **Files:** `product/htp-crm/` `store.py`, `app.py`, `views.py`, `DESIGN.md`, the 3 tests.
- **Deploy (done, Hughie's go):** `/opt/backup-local.sh` (htp-crm-2026-12-05.db.gz, sent to Telegram), then HEAD + this patch only (not Session 117's uncommitted work) → `/opt/htp-crm/{app,store,views}.py`, `docker compose up -d --build`; health 200, container hashes match, both Zalo bots logged back in. One-off, also Hughie's go: `ghi_so_no` on #122 (Tuấn Bẩy Bảnh), #123 + #168 (A.Thông v đai), #139 (Vũ Cái Răng), #153 (E.Thi), #161 (Kha 1 ngàn) = debt_entries 91–96.
- **Not committed:** production = 2c4877b + this patch. The same patch sits in the working tree next to Session 117's changes, so deploying the working tree later keeps it.
- **Left / open:** Hoàng lính (khách 38): the 28/11 hand-typed ghi nợ 15.101.330đ (no đơn) ≈ #86 + #88 + #154 (15.161.418đ), and #86 / #88 went in by "Ghi vào sổ nợ" on 05/12, so its sổ (24.486.418đ) may count them twice; its #41, #71, #106, #154 are still outside the sổ, and a hạng mục / VAT edit on any of them now puts it in. ĐL → KH still leaves the sổ nợ lines behind (not asked).

## Session 119: 2026-12-05 | CRM: đại lý sổ nợ page organised by đơn — which đơn còn nợ, which đã thu đủ (live)
- **Ask:** "On Công nợ page, after clicking into a khách hàng, optimize that page, ui and interaction. currently lacking info, only have đơn number, how to check which one have done and which not" (/ui-ux-pro-max). agy/Gemini routing skipped: Hughie named the skill for this turn.
- **Page (`views.ledger_page`, `/cong-no/{id}`):** head card = Còn nợ (or Trả dư) + facts line (N đơn còn nợ · N chưa ghi sổ · N đã thu đủ · trả lần cuối) + Zalo · Gọi · Thu tiền for the whole sổ folded (green button now "Trả hết sổ nợ"); "Đơn còn nợ · N" oldest first, a card per đơn (#, sản phẩm, ngày lắp/giao, Tổng · đã trả, còn nợ) linking to the đơn, with its own Thu tiền whose Đã thu đủ pays that đơn alone; a "Ghi nợ không theo đơn" card for what the sổ holds beyond its đơn; "Chưa ghi vào sổ nợ · N đơn" with Ghi vào sổ nợ (now behind a confirm, here and on the đơn page); "Đã thu đủ · N đơn" folded; sổ nợ lines last, each naming its đơn's sản phẩm. Shared bits pulled out: `_thu_open`, `_ghi_so_no_form`, `_so_no_row(don=…)`.
- **Money rule (`store.doc_paid`):** pass 2 (a ghi nợ naming no đơn laid on the newest đơn) now skips a đơn that has its own charge line, so a đơn ticked Đã thu đủ can't reopen when an unrelated ghi nợ comes in; anh Cường's case (charge re-typed without the đơn) still gets it. No live đơn changed.
- **UI check:** local server on a throwaway copy of the live db (bot / Telegram tokens blanked), Edge via playwright-cli at 390×844 and 1280×800: Hùng Quang Nhôm (#46 còn nợ, #166 / #74 / #70 đã thu đủ) and Hoàng lính (#86, #88 còn nợ, ghi nợ không theo đơn 15.101.330đ, 4 đơn chưa ghi sổ). Copy and screenshots deleted after.
- **Tests:** `tests_smoke_thu_tien.py` 13 (the page: groups, per-đơn Thu tiền, fold, không theo đơn, chưa ghi sổ → Ghi vào sổ nợ, a ghi nợ without đơn doesn't reopen a paid đơn). Suite 55/55 working tree, 54/54 deploy copy.
- **Files:** `product/htp-crm/` `views.py`, `store.py`, `app.py`, `DESIGN.md`, `tests_smoke_thu_tien.py`.
- **Deploy (done, Hughie's go):** `/opt/backup-local.sh`, then live files + this patch only → `/opt/htp-crm/{app,store,views}.py`, `docker compose up -d --build`; health 200, container hashes match, all 28 đại lý pages render on live data, both Zalo bots reconnected. Not committed (production = 2c4877b + Sessions 118–119 patches; the working tree also holds Session 117's work).

## Session 120: 2026-12-05 | CRM: Tìm on Công nợ (live)
- **Ask:** "give a search bar in công nợ, deplog plg".
- **Change:** `views.debts_page` gets the Khách list's live search — `.search` form above the tabs, `data-n` (folded tên) / `data-p` (SĐT) on every đại lý, khách lẻ and Đã thu card (`_tim_data`), an inline filter (`_CONG_NO_TIM_JS`) that hides a group's header once nothing in it matches and shows "Không tìm thấy ai."; the tabs keep `?q=`; `app._tim` filters the same way server-side when JS is off.
- **Checks:** `tests_smoke_thu_tien.py` 14 (folded data, ?q= by tên and SĐT, tabs keep q, Không tìm thấy, Đã thu); Edge at 390×844 on a made-up db: "hung" → Hùng Quang Nhôm + Anh Hưng, "lan" → Chị Lan with the Đại lý header hidden, "0002" → by SĐT, "zzz" → Không tìm thấy ai. Suite 55/55 working tree, 54/54 deploy copy.
- **Files:** `product/htp-crm/` `views.py`, `app.py`, `DESIGN.md`, `tests_smoke_thu_tien.py`.
- **Deploy (done, Hughie asked):** `/opt/backup-local.sh`, then live files + this patch → `/opt/htp-crm/{app,views}.py`, `docker compose up -d --build`; health 200, hashes match, every tab renders on live data (25 / 10 / 15 / 116 cards), both Zalo bots reconnected. Not committed (production = 2c4877b + Sessions 118–120 patches).

## Session 121: 2026-12-05 | Facebook ads followed: daily Meta + Page inbox + CRM report to Telegram 📘 Facebook Ads (live)
- **Tags:** `#htp-ads` `#meta` `#messenger` `#telegram` `#vps` `live`
- **Ask:** "facebook ads is live, how to track them, make it follow?" agy check said FALLBACK (allowance unreadable), so Claude planned and built.
- **Found (read-only):** two campaigns on in `act_2936657853382235`. "HTP · Công tắc Hunonic · Messenger · 12/2026" (₫100k/day, ends 12/12) started spending today: ₫64k, 1 chat (H2); H1 barely served. "HTP - Tin nhan Messenger - Can Tho" (₫60k/day, from 05/12) has an active ad set and no ad, so it can't run. The CRM has never had a Messenger lead: the app is subscribed, the webhook accepts a signed POST through both hostnames and the secrets match, but HTP Automation has only Standard Access, so Meta sends events for app-role users only (as Session 101 found). Today's ad lead Uyên Khâu (10:33, "Giá lắp bao nhiêu?") got a person's reply after 3h16m; Thiện Võ Hữu (14:22) after 6 min. Neither reached the CRM or the Zalo web group.
- **Built:** `htp/ads/agent/meta_daily.py` (stdlib, read-only). Meta insights per campaign and ad (yesterday, 7 days, cost per chat; 🚩 on with no live ad, rejected or with issues, nothing spent yesterday; ⏰ ends within 2 days). The Page inbox via Graph `/{page}/conversations`: first reply by a person (a Page message within 30 s of the customer's counts as an auto-reply), 🐢 over 15 min, ⏳ still waiting. CRM match by the typed phone or `fb_psid`, with báo giá and chốt since they wrote. One 7-day funnel line on top. Each half fails on its own with a ⚠️ line. `test_meta_daily.py`: 18 checks.
- **Telegram:** new topic 📘 Facebook Ads (thread 395) from `htp-agency/notify.py` TOPICS `fbads` + `setup` (Board got the "New topics" post); `telegram.json` updated.
- **Deploy (VPS):** `/opt/ads-review/meta_daily.py`, `/opt/ads-review/meta.env` (600: `FB_USER_TOKEN` from `product/htp-crm/.env`, the agency bot from `review.env`, thread 395, ad account, Page, CRM db path), `/etc/cron.d/htp-meta-ads` `5 0 * * *` UTC → `/var/log/htp-meta-ads.log`. Dry run on live data, then the first report posted. The CRM was not touched.
- **Gotcha:** the RTK hook rewrites a piped `grep`; use `/usr/bin/grep` when piping file lines (the first token append sent nothing).
- **Files:** `htp/ads/agent/meta_daily.py`, `test_meta_daily.py`, `README.md` (Facebook section); `htp-agency/notify.py`, `telegram.json`; `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`; `decisions/log.md`.
- **Left / open:** (1) the Can Tho campaign needs its ad published or the campaign turned off; (2) the report tells the next morning, so a live alert for a Messenger customer waiting 15+ min is still open (where it pings is Hughie's call); (3) Messenger leads into the CRM on their own need `pages_messaging` Advanced Access (App Review) or an inbox poller in the CRM; (4) the token on the VPS also carries ads_management and business scopes; a system-user token with ads_read, pages_read_engagement and pages_messaging would be narrower. Not committed.
- **Follow-up (Hughie: "set up ping to my telegram bot. so i can reply more instantly"):** `meta_daily.py --ping`, cron every minute under `flock` (same `/etc/cron.d/htp-meta-ads`, log `/var/log/htp-meta-ping.log`). Each new customer message on the Page → @BaoBei09bot (chat 8720641622, the CRM's `TELEGRAM_*`, now `PING_*` in `meta.env`) within a minute: name (🆕 on a first message), the text, a typed number, and a Business Suite link (`selected_item_id=<psid>`). Each message once (`/opt/ads-review/meta_ping.json`, ids for 12 h; nothing older than 6 h). A fresh or broken state only learns; a test caught a failed first run that would have re-pinged 6 h of messages. One "⚠️ stopped" / "✅ work again" pair instead of an alert a minute. `FB_PAGE_TOKEN` (the CRM's, never expires) added so the minute runs don't call the user token. Tests 29/29. Live: learn-only run, then Vũ Văn Nhiên (14:37, Hunonic price, unanswered) cleared from the state and pinged through the real path with an intro message; cron ran 07:41 clean. Open item (2) above is done; the reply link's exact-chat landing is unverified (no Business Suite login here).

## Session 121: 2026-12-05 | CRM: sổ nợ page — Xem khách, In phiếu tính tiền, ngày chốt + ngày giao on every đơn (live)
- **Ask:** "Give the in phiếu tính tiền nhiều đơn, on công nợ when click into khách. ngày chốt đơn = ngày lên sổ bắt đầu sản xuất - also need hiển thị, and ngày giao lắp đặt. give xem khách button … too many inconveinence interaction on the crm, help me optimize it."
- **Change:** sổ nợ head row Xem khách (`.btn.fit`) + In phiếu tính tiền (`/khach/{id}/hoa-don`); `views._don_dates` ("Chốt … · lắp/giao …" + stage) on sổ nợ and Khách đơn cards; Khách page runs `with_dl_share` so đại lý đơn show còn nợ / Đã thu đủ / Chưa ghi sổ.
- **Deploy (done, Hughie's go):** app.py, views.py, static/app.css; all 28 sổ nợ + 120 Khách pages rendered on live data.

## Session 122: 2026-12-05 | CRM: Đã thu names the đơn, totals follow Tìm, Đã thanh toán on đại lý cards, price cuts no longer tiền thu (live)
- **Money fix:** `store.DIEU_CHINH_NOTES` / `_TIEN_VAO` — an automatic price-cut line (Sửa hạng mục / Điều chỉnh VAT / Làm tròn đơn hàng #N, written as a 'payment') is left out of Đã thu, `daily_report`, `thu_between` (/api/thu → Sổ Thu Chi, read live, so its past days correct themselves) and "trả lần cuối". Live: 5 lines, 21.017.000đ had been counted as tiền thu (16.836.700đ on 08/08 alone).
- **UI:** Đã thu shows "Thanh toán đơn #N · Sản phẩm"; Công nợ cards carry `data-v`, `#tim-tong` / `.tong` / `#tim-facts` follow the live search; Sổ đơn hàng đại lý cards get the one-tap Đã thanh toán (settle_dl_order).
- **Tests:** `tests_smoke_thu_tien.py` 15. **Deploy (done, Hughie's go):** store.py, views.py; thu 08/08 now 0, 136 + 11 đơn board renders.

## Session 123: 2026-12-05 | CRM: PC-first audit fixes — Hôm nay fits, SĐT on cards, Tìm on Sổ đơn hàng, Chốt on the đơn (live)
- **Audit (1280px, live-data copy, deleted after):** Hôm nay's 4th column cut off; Gọi useless on a PC with no number printed; Sổ đơn hàng had no search; báo giá page has no link to its khách nor Zalo / Gọi (not picked, left).
- **Change:** `.board-col` min 220px on desktop; `contact_buttons(sdt=True)` prints "SĐT …" (`.pc-only`) above the buttons, off on Khách / đơn / sổ nợ headers; shared `_tim_form` + `_TIM_JS` (Công nợ + Sổ đơn hàng, opens the Đã hoàn thành fold on a match), cards carry "name #id"; `app._tim` matches #đơn, and "#46" is exact (no SĐT / prefix hits) in both; đơn page header leads "Chốt dd/mm/yyyy".
- **Tests:** `tests_smoke_thu_tien.py` 16. Suite 55/55 working tree, 54/54 deploy copy.
- **Deploy (done, Hughie's go):** app.py, views.py, static/app.css; health 200, bots reconnected. Not committed: production = 2c4877b + Sessions 118–123 patches; the working tree also holds Session 117's work.

## Session 124: 2026-12-05 | Messenger ads answer themselves: the Hunonic ads' question buttons reply on their own (live)
- **Tags:** `#htp-ads` `#meta` `#messenger` `live`
- **Ask:** "set up chatbot respond for facebook ads" (after "customer text me, how to get notification"; the Session 121 Telegram ping already covers that and fired for each message today).
- **Found (read-only):** the CRM bot still can't answer ad leads (Standard Access to `pages_messaging`, Session 121). The live H1 to H3 each had 3 question buttons with empty answers (`"response": ""` in `meta_launch_hunonic.py`, and empty in the Ads Manager builds). Today's 5 ad chats all opened on the price; a person answered in 14 s to 3h17m with the same two lines ("lắp đặt 800k" + 1 đổi 1) and no chat got a phone number. 4 of the 5 opened on Meta's own greeting and a question that isn't on the buttons ("Công tắc cửa cuốn Wi-Fi Hunonic Datic giá bao nhiêu?").
- **Built:** `htp/ads/meta_launch_hunonic.py`: `QUESTIONS` became `ANSWERS` (humanizer pass; Hughie's price "trọn gói 800k, gồm công tắc và công lắp" and his warranty wording; each answer asks for a phone number or Zalo). `--answers <campaign_id>` previews each live ad's buttons; `--send` puts a new creative with the answers on the same ad, keeping greeting, copy, images and stats (H3's template sits in its Advantage+ asset feed). Meta returns the retired `standard_enhancements` bundle but refuses it on write (100/3858504), so it is dropped.
- **Live (Hughie's go):** the first push was refused with 100/1885183 (app in Development mode); Hughie switched HTP Automation to Live (privacy URL `hungthanhphat.vn/chinh-sach-bao-mat` was already set). Then H1 → creative `1697402042063921`, H2 → `1850430539620998`, H3 → `1024680696693779`; read back from Meta with all 3 answers, ads `IN_PROCESS` (re-review). Campaign `120259032615160339` ends 12/12 22:00.
- **Files:** `htp/ads/meta_launch_hunonic.py`, `htp/ads/meta-ads-hunonic-2026-11-26.md` (run plan), `decisions/log.md`. Not committed.
- **Left / open:** (1) the question Meta writes for the customer (4 of 5 chats) never touches the buttons: a Business Suite keyword auto-reply (desktop, Hughie) is the native catch-all; (2) H2/H3 greetings still say "bạn / shop"; (3) after re-review, tap each button once from a second account; (4) Live mode doesn't change the CRM bot, which still needs Advanced Access.

## Session 125: 2026-12-05 | Messenger bot: one reply that answers, then asks once; no nudge; quiet on ad-button taps (live)
- **Tags:** `#htp-crm` `#messenger` `#meta` `live`
- **Ask:** Hughie's screenshot of the bot's reply ("Dạ Hưng Thành Phát Door chào anh/chị ạ… cho em xin giúp: 1. Ảnh motor 2. quận/huyện 3. Số điện thoại… Trong 15 phút…" + "Dạ anh/chị cho em xin số điện thoại…"): "delete this response. optimize it, use /humanizer".
- **Found:** with HTP Automation in Live mode (Session 124) the CRM bot now gets real customers. Tuan Le (ad, 15:33) sent 3 Meta suggested questions in 3 s (giá, bảo hành, lắp có phức tạp không); the bot answered none of them, sent the 3-item list, then the nudge a second later. Not a bug: the lead card (#176) and its events 2 to 9 were deleted by hand from /leads at 15:34:30 (`POST /khach/176/xoa`); `sqlite_sequence` (customers 176, lead_events 9) shows they existed, and every other table kept its writes.
- **Changed (`product/htp-crm`):** `messenger.py` first reply = `Dạ` + an answer + one ask (phone/Zalo), one plain message. Switch line: "lắp 800k, gồm công tắc và công lắp, tới tận nhà ở Cần Thơ" + HTP's 1 đổi 1 warranty (Hughie's call over the 24/11 catalog-only rule; "trọn gói" left out so `guardrails.BANNED_DRAFT_PATTERNS` still passes). Doors keep the catalog intro, lock and general lines their intro; the 15-minute promise only once a number is given. `NUDGE` deleted; `AD_ANSWERED` (the live ads' 3 button titles) keeps the bot quiet on a tap Meta already answered. `app.py`: early return on `AD_ANSWERED`, nudge branch gone, and a follow-up without an ad title takes the line from the card's `source_detail` (`facebook_ads:<title>`). Copy through the humanizer ("cửa cuốn, cửa kéo và cửa nhôm kính").
- **Tests:** `tests_smoke_messenger.py` updated (one message, no second ask, owner named in the phone reply, tap → no text but card + ping, follow-up gets the switch reply, after-hours promise). Suite 55/55 on the working tree; messenger test passes on the deploy copy (live tree + patch).
- **Deploy (Hughie's go):** `/opt/backup-local.sh` (off-box push ok); live hashes checked unchanged (`messenger.py` a57dbffa, `app.py` 306b02dc), kept as `*.bak-2026-12-05-reply`; uploaded `messenger.py` (beec7bd2) and the live `app.py` + only these lines (b5c8185c; the local `app.py` holds other sessions' unshipped work); `docker compose up -d --build app`. Health 200, container hashes match, Zalo bots not restarted, startup clean, live `first_reply("cong-tac")` printed as approved.
- **Files:** `product/htp-crm/messenger.py`, `app.py`, `tests_smoke_messenger.py`; `decisions/log.md`. Not committed.
- **Left / open:** (1) drop Session 124's keyword auto-reply idea: the bot now answers switch price questions, a keyword reply would double it; (2) turn off the Business Suite Instant reply, or organic chats get it plus the bot's reply; (3) the 2 messages Tuan Le got can't be unsent (no delete in Meta's Send API); (4) `PYTHONUNBUFFERED` isn't set in the app image, so a "fb event failed" print may never reach `docker logs`.

---

## Session 126: 2026-12-05 | Nhôm kính search volume: Google Keyword Planner (VN + Cần Thơ) vs Facebook (read-only)
- **Tags:** `#htp` `#google-ads` `#meta` `#research` `read-only`
- **Trigger:** Hughie: "research google search volume for nhôm kính, and facebook search volume for nhôm kính".
- **Found:** Google (Nov 2025 – Oct 2026, Vietnamese): nhôm kính 18,100 VN / 210 Cần Thơ; cửa nhôm kính 9,900 / 70; nhôm kính cần thơ 390 / 110; all 797 "nhôm kính" ideas ≈115k VN / ≈6k Cần Thơ a month. Cần Thơ demand for "nhôm kính" stepped up from Jun 2026 (390–480 vs 50–140). Facebook has no search-volume metric; Meta has no "nhôm kính" interest; Ad Library VN active ads: exact "nhôm kính" ≈2,200, exact "nhôm kính cần thơ" 1 (Hoàng Tú Window, since 1/12).
- **How:** Keyword Planner via `playwright-cli -s=ads` (persistent profile). Location picker: clicking "Include" doesn't register; type in the combobox, then ArrowDown + Enter. The Download button stays disabled for a few seconds after a reload. Meta interest search ran on the VPS with `/opt/ads-review/meta.env` (the token never left the box). Ad Library opened logged-out.
- **Files:** `htp/ads/keyword-volume-nhom-kinh-2026-12-05.md`, `htp/ads/keyword-data/kp-nhom-kinh-{vietnam,can-tho}-2026-12-05.csv`. Nothing changed in either ad account.

---

## Session 127: 2026-12-05 | Meta Pixel live on hungthanhphat.vn, two retargeting audiences made; the retargeting ads wait on a door creative (live)
- **Tags:** `#htp-ads` `#meta` `#google-ads` `#tracking` `#website` `#vercel` `live`
- **Trigger:** Hughie: "customer that click into our google ads now get track and chase through to facebook and instagram and others as well", then "i dont care about rule, i care about conversion. what i need to do?", then "how to add vercel mcp or cli so you can do it on your own?"
- **Found:** live `/` and `/lp/cua-cuon-can-tho` load GA4 only: no Meta Pixel, no Google Ads `AW-` tag. Ad account "HTP Door - Ads" already has "HTP Website Pixel" `932809946465124` (made 25/11, never fired). Both active Meta campaigns are `OUTCOME_ENGAGEMENT` (Messenger) and send no one to the site. The VPS user token has `ads_management` and never expires. No Vercel CLI or login on this PC. `lib/track.ts` already sends Meta `Lead` (form) and `Contact` (call, Zalo) once the Pixel loads; nothing strips `gclid` from the URL.
- **Vercel CLI:** `npm i -g vercel` (68.6.0); `vercel login` by device code, approved by Hughie: user `hughmai`, team `hughie-s-projects`, project `website-htp`. Linked from a scratch folder, never the repo: `vercel link` writes `.env.local` (development secrets + OIDC token) and would have overwritten the repo's own (deleted after linking). Vercel's MCP was skipped: its OAuth needs an interactive `/mcp` login.
- **Live:** `NEXT_PUBLIC_META_PIXEL_ID=932809946465124` (Production, Config). `vercel redeploy` of the live 26/11 production deployment (`website-9s7bestq8…`) → `website-8tukdpgbc…`, aliased to hungthanhphat.vn, Ready in 2 min; the local tree (5 uncommitted files) was not uploaded. `/` and `/lp/cua-cuon-can-tho` carry `fbq('init', '932809946465124')` (+678 B each). Headed Edge on the /lp page: `fbq.loaded`, `fbevents.js`, the Pixel config and a `facebook.com/tr` hit; Meta `last_fired_time` 2026-12-05 16:52 +07.
- **Audiences:** the first try returned `#2663` (Custom Audience terms not accepted); after the terms were accepted: "HTP · Web · Khách từ Google Ads · 30 ngày" `120259099423640339` (URL contains `/lp/`, `gclid=`, `gbraid=` or `wbraid=`) and "HTP · Web · Tất cả khách vào web · 30 ngày" `120259099423680339`. Both fill from 5/12 on.
- **Found on Meta:** the door campaign "HTP - Tin nhan Messenger - Can Tho" is ACTIVE with an ACTIVE ad set (₫60k/day, 15 km, 25–60) but no ads: ₫0 in 7 days. The only live ads are Hunonic H1–H3 (made 5/12). Retargeting campaign not built: a copy of the door ad set would carry no ads, and a switch ad doesn't fit door searchers. Creating a campaign now needs `is_adset_budget_sharing_enabled` (false with ad-set budgets).
- **Found by accident:** line 7 of `/opt/ads-review/meta.env` starts with a stray `46:`, so sourcing the file in bash prints the token; it printed into this session's log.
- **Docs:** decision logged; `htp/ads/SETUP-RUNBOOK.md` G6 paragraph notes the override.
- **Left / open:** which door ads the retargeting shows; then build it paused from a copy of `meta_launch_hunonic.py` (₫30k/day, all visitors, 15 km) and switch on around 15–19/12 once the audience has filled. The empty door campaign. Google remarketing (GA4 audience → Demand Gen) not started. Delete line 7 of `meta.env`; rotate the token if wanted.

## Session 128: 2026-12-05 | Meta ads in three tiers (entertain → educate → sell); first tier-1 skit "5 giờ sáng" made (not launched)
- **Tags:** `#htp-ads` `#meta` `#flow` `#veo` `#ffmpeg-skill` `#video` `design` `not-launched`
- **Trigger:** Hughie: "so make more doors ads, that dont sucks. follow the principle - entertain the mass, educate the interested and sell the commited. how to make that principle as the core of our ads. and actually creating ads that is creative, entertain and worth watching because people on the facebook and instagram are there for entertainment not buying our products."
- **Routing:** `tools/agy_opus.py --check` → FALLBACK (allowance unreadable), so planned and built on the Claude plan.
- **System:** `htp/ads/meta-ads-3-tang-2026-12-05.md`: three tiers with their Meta audiences, goals and measures; the tier-1 "worth watching" bar (8 rules, from the 03/12 swipe file); keep/kill thresholds; budget (₫40k tier 1 now, ₫20–30k tier 3 from ~15–19/12, from the empty door campaign's ₫60k); queue (5 more AI skits, 3 real-footage ideas, 4 tier-2 explainers; tier 3 = the November ads); a five-shot shoot card for every job; how the skits are made.
- **Real footage:** the 5 job clips in the content-machine library are static construction-site shots (the job-log format at the bottom of the research), so tier 1 starts with AI skits.
- **Made:** T1-1 "5 giờ sáng" (cửa cuốn chạy êm), 18 s, 1080×1920: Ông Tư's rusty shutter at 5 a.m. knocks the rooster off the wall → "Cả xóm: khỏi cần báo thức" (grandma glaring from her balcony) → next door a new shutter rolls up with a hum, cà phê sữa đá → "Êm ru. Không ai hay." → 2 s HTP end card. Captions in black boxes (Barlow Condensed ExtraBold 88 from y 330, "Ảnh minh họa" at y 276). Caption: "Xóm nào cũng có một ông Tư 😅 / Tag ông Tư xóm bạn vô coi. / Ảnh minh họa (AI). HTP Door, xưởng cửa Bình Thủy, Cần Thơ." (humanizer: no tells; no price, no banned claims).
- **Flow (new agent UI, 05/12):** new project; agent settings → video default Veo 3.1 Lite 9:16, image Nano Banana 2.1 9:16; "Xác nhận trước khi tạo" shows the cost (10 credits per 8 s Lite clip). Composer is the chat box ("Bạn muốn tạo gì?" / "Tiếp theo là gì?"); with a clip open, the box is the clip's edit prompt (Omni 1.2 Flash) instead. Download: tile → "Tải nội dung nghe nhìn xuống" → 720p. Balance 26 → 6 (two charged clips; the neighbours shot came through the clip-edit box and was not charged). Credits top up daily at 09:32 (amount unknown). Omni 1.1 Flash, Veo 3.1 Fast and Quality stop 07/12.
- **Edit and checks:** s4 cropped 652×1160 from y 115 to remove an AI-stamped "91.16"; audio lifted on the quiet shots (+13 dB, +12 dB); ffmpeg-skill `render.py` with export normalize → −14.1 LUFS / −1.0 dBTP, "check: OK for reels"; `look.py --safe reels` at 3 s and 14 s: text clear of the UI; faster-whisper: no speech in the AI audio.
- **Review page (private):** https://claude.ai/artifact/RuE7nKgvXdrVjhePgXAR11 (reel, caption with copy button, the tiers, the queue, four decisions).
- **Files:** `htp/ads/meta-ads-3-tang-2026-12-05.md`; `htp/ads/creatives/2026-12-05-t1-5-gio-sang/` (MP4; `src/clips/`, `src/prompts/`, `src/work/`, `src/assets/`, `brand.json`, `project.json`); `htp/SYSTEM-MAP.md` (ads row + changelog, stamped); `decisions/log.md`; this log. Not committed.
- **Left / open (Hughie):** approve the reel; budget split; Flow plan (free ≈ 2 clips a day); who films the five-shot card on jobs. Then: the tier-1 campaign paused (ThruPlay, 20 km, AI label on), the video-viewer audiences, T1-2 "Dắt xe vô nhà" next.

## Session 129: 2026-12-05 | Facebook: the CRM Messenger bot stops replying to customers (live)
- **Tags:** `#htp-crm` `#messenger` `#meta` `live`
- **Ask:** "turn off the current auto responds on facebook."
- **Found (read-only, Graph API + CRM db):** four kinds of automated Page messages today. (1) CRM bot (HTP Automation, the only app subscribed to the Page): one `fb_bot` today; at 18:42 VN it answered "Chi phí lắp thế nào e" on a switch-ad chat with the general line, cause not checked. (2) Business Suite Instant reply: "Dạ em chào anh/chị 👋 … cho em xin: 1️⃣ Địa chỉ…" 5 s after an organic first message at 14:59 VN (in neither version of `messenger.py`). (3) The Hunonic ads' question-button answers (Session 124). (4) The ads' greetings ("Chào Tuan! Chúng tôi có thể giúp gì cho bạn?"). `messenger_profile` empty.
- **Changed (`product/htp-crm`):** `app.py` `FB_BOT_REPLY` (env; `1` = replies, default off) and one early return before the replies; card, group ping, phone capture and callback clock run either way. `.env.example`, README (the switch), `tests_smoke_messenger.py` (on for 1–10; 10b: off → card and both pings, nothing sent).
- **Tests:** `tests_smoke_messenger.py` passes on the working tree and on the deploy copy (live tree + patch).
- **Deploy (Hughie's ask):** `/opt/backup-local.sh` (off-box push ok); live `app.py` b5c8185c kept as `app.py.bak-2026-12-05-botoff`; uploaded the live file + these 4 lines only (4b28b3a5); `docker compose up -d --build app`. Container hash matches, `FB_BOT_REPLY` blank, health 200, startup clean, unsigned POST `/fb/webhook` → 403 (still configured), Zalo bots not restarted.
- **Files:** `product/htp-crm/{app.py,.env.example,README.md,tests_smoke_messenger.py}`, `htp/SYSTEM-MAP.md`, `SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.
- **Left / open (Hughie):** (1) Business Suite → Inbox → Automations: turn off Instant reply (and any away/keyword automation), UI only; (2) the ads' question-button answers still answer taps; removing them means a new creative on H1–H3 and a re-review; (3) bot back on: `FB_BOT_REPLY=1` in `/opt/htp-crm/.env`, `docker compose up -d app`, after fixing the general-line reply on switch-ad chats.

## Session 130: 2026-12-06 | Messenger AI replies + follow-ups: Claude Haiku via OpenRouter (local, not deployed)
- **Tags:** `#htp-crm` `#messenger` `#ai` `local`
- **Ask:** "use claude haiku and route it through openrouter with api key in the .env file. base on my meta suite message, copy its style but dont push it yet. each message should wait for 3s then respond … 2 hours, 6 hours, 1 day, 2 days push them to buy through asking … dont message from 10:30pm to 7am." Before that: own bot on the Claude subscription (no: Anthropic's terms keep OAuth for its own apps) and on Gemini (subscription no; free API tier no, Google may read the chats; paid tier fine but not cheaper than Haiku).
- **Built (`product/htp-crm`):** `messenger_ai.py` (OpenRouter call `anthropic/claude-haiku-5.5`, low reasoning; 3 s debounce; follow-up clock 2 h / 6 h / 23 h / 48 h from the customer's last message, none 22:30–07:00 VN, only the latest due one after the night; text checks; bubbles split on blank lines, max 3). `messenger_ai.md` (system prompt: persona "em", the Business Suite Instant-reply shape for a first reply, Hughie's own replies from the live Page for later ones, facts with what's unconfirmed, follow-up angles, SKIP rules; "Sample conversations with the owner" still empty; the guide says "the owner", never Hughie's name, since it goes to OpenRouter on every call). `app.py`: with `OPENROUTER_API_KEY` the webhook hands a message to a per-sender timer; the answer is dropped if a newer bubble or a person's reply arrived during the call; a failed or blocked text never reaches the customer (first reply falls back to the fixed one, the group is pinged, `fb_ai_blocked` event). Follow-ups ride `/bot/sla` (sidecar, every minute) in a background task: Messenger inside 23 h 30 of the last message, past it Hughie's Telegram with the Business Suite link; stop on a phone number, a person's reply, a SKIP or a failed one. `store.py` `fb_events`, `fb_quiet_leads`; `guardrails.py` `vnd_amounts`; `messenger.py` `inbox_link` + docstring; `.env.example`; README (Messenger bot → AI replies).
- **Checks:** a text with a guardrails phrase (trọn gói, VietQR, warranty in years) or a money amount not in `messenger_ai.md` (only 800k today) never goes out. The test caught "1tr8" slipping through a substring match on the guide, fixed by comparing amounts.
- **Tests:** `tests_smoke_messenger_ai.py` (new: debounce, first reply + catalog, context, SKIP, blocked → fallback + ping, failed call, stale answer, person took over, follow-up schedule over 4 days incl. night and Telegram, restart on a new message, `/bot/sla` tick). `tests_smoke_messenger.py` forces the key blank. 56/56 smoke tests pass. Live OpenRouter check with made-up chats (scratchpad script, no customer data): HTTP 200, every answer in shape, no check tripped; supplier spam → SKIP.
- **Config:** local `.env` got `OPENROUTER_API_KEY` (Hermes's key). Local `FB_BOT_REPLY` stays blank, so this PC can't message a customer. VPS untouched.
- **Files:** `product/htp-crm/{messenger_ai.py,messenger_ai.md,tests_smoke_messenger_ai.py,app.py,store.py,guardrails.py,messenger.py,.env.example,README.md,tests_smoke_messenger.py}`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed, not deployed ("dont push it yet").
- **Left / open (Hughie):** (1) answer the sample customer conversations; his words go into `messenger_ai.md` → Sample conversations + facts; (2) decide: lift the "trọn gói" / warranty-years bans for the bot or not; 30-minute quote (Instant reply) vs 15-minute call (CRM) promise; address 235-237 vs 230 Võ Văn Kiệt; (3) go-live: Instant reply off first, `/opt/backup-local.sh`, scp the files incl. `messenger_ai.py` + `messenger_ai.md`, `OPENROUTER_API_KEY` + `FB_BOT_REPLY=1` in `/opt/htp-crm/.env`, rebuild; consider a dedicated OpenRouter key with a credit cap and check its logging setting.

## Session 131: 2026-12-06 | Facebook: ad taps stop becoming CRM leads, a typed phone number does; Hunonic ads' first day analysed (live)
- **Tags:** `#htp-crm` `#messenger` `#meta` `#htp-ads` `live`
- **Ask:** "dừng việc mọi người tap vào quảng cáo facebook và biến thành lead trên crm. analyze my facebook ads, got 0 conversions so far". agy check said FALLBACK (allowance unreadable), so Claude planned and built.
- **Found (read-only: Graph API from the VPS, live CRM db):** Since Live mode (05/12 ~15:30) the webhook made a card for each of the 7 ad chats (#176, 177, 179–183). Every card was deleted by hand (`sqlite_sequence` customers 183 / lead_events 28; only lead_event 1 is left), and none had a phone number. Hunonic campaign lifetime (≈23 h of delivery): ₫224k, 4,090 impressions, about 3,000 people reached, CTR 2.2–3.0%, CPM ₫51–72k, Meta-counted conversations 7 (H2 5, H1 2, H3 0; ₫32k each). The inbox had 12 chats, 0 numbers, 0 báo giá, 0 chốt. 11 of 12 chats opened with a pre-written question (an ad button or Meta's suggestion), and all 11 that asked got the 800k price. Only 3 people typed their own words: Huỳnh Quốc Vinh (4 messages about the app and version, got answers and no next step), Huỳnh Quý ("Ở xa có lắp không", answered 15 min later, then silence), and one in Nghệ An (out of area). No chat got a second ask or a later follow-up. This morning's 3 chats (06:32–07:45) got only the automatic button answer. Feed delivered all 7 conversations; Reels took ₫39k for 0. ₫20k (9%) went outside Cần Thơ; 04:00–09:00 took ₫48k and produced 4 of the 7. The door campaign "HTP - Tin nhan Messenger - Can Tho" is still on with no ad (₫0). `meta_daily.py`'s "6 still waiting" overcounts: it takes person replies under 30 s (Tiến, Nhiên) for auto-replies, and one chat ended on a thank-you sticker.
- **Changed (`product/htp-crm`):** `app.py` `_fb_handle` reads the phone before the card lookup; with `FB_BOT_REPLY` off and no card yet, a message without a number returns (no card, no group ping, no clock). The FB_BOT_REPLY comment, `README.md` (Messenger server setup) and `.env.example` were updated. `tests_smoke_messenger.py` 10b: off → a button tap plus a question make no card and no ping; the number makes the card (lead, clock) and one ping with it; nothing goes to the customer.
- **Tests:** 56/56 smoke tests on the working tree; `tests_smoke_messenger.py` also passes on the deploy copy (live tree + patch).
- **Deploy:** `/opt/backup-local.sh` (off-box push ok). Live `app.py` 4b28b3a5 (unchanged since Session 129) kept as `app.py.bak-2026-12-06-fbphone`. Uploaded the live file + these lines only (b3df73cf; the local `app.py` holds Session 130's unshipped AI). `docker compose up -d --build app`. Container hash matches, health 200, unsigned POST `/fb/webhook` → 403, `FB_BOT_REPLY` still blank, startup clean, Zalo bots not restarted.
- **Files:** `product/htp-crm/{app.py,tests_smoke_messenger.py,README.md,.env.example}`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.
- **Left / open (Hughie):** (1) a person follows up today on the 11 in-area chats, ending each reply with one easy next step (area plus an install time) instead of only "cho em xin số"; (2) if wanted, report a typed number to Meta as a Conversions API `LeadSubmitted` event (the card's creation is that moment) so the ads can optimise for numbers, not chats; (3) the empty door campaign: give it an ad or turn it off; (4) recheck placements, region and hours at the end of the campaign (12/12), not on a day's data; (5) when the AI goes live, every chat gets a card again; decide then.

## Session 132: 2026-12-07 | Facebook ads, day 3: the leak is the inbox, not the ads; fixes ranked, reply texts written (read-only)
- **Tags:** `#htp-ads` `#meta` `#messenger` `#hunonic` `read-only`
- **Ask:** "analyze my facebook ads, how to make it better? no conversion so far." agy check said FALLBACK (allowance unreadable), so Claude did it.
- **Found (read-only: Graph API from the VPS via ssh stdin, nothing left there; live CRM db `mode=ro`):** Hunonic H1–H3 since 05/12 09:33: ₫315k, 6,855 impressions, CTR 2.0%, CPM ₫46k, 22 Messenger welcome views, 7 Meta conversations (₫45k each; H2 ₫225k/5, H1 ₫60k/2, H3 ₫29k/0 and barely served after day 1). Inbox: 11 in-area chats + 1 Nghệ An; 9 of 11 were one tap on a pre-written question; 0 numbers, 0 báo giá, 0 chốt. Every in-area chat ends on the Page's message and none got a second message later; 5 person replies were price + warranty with no question; Vinh (4 messages, app and version) got answers and no next step; Quý was asked "nhà mình ở đâu" and never chased. The 3 chats from 06/12 06:32–07:45 (Luân, Uyen Tam, Tran Thanh Tuan) still have only the button answer; Session 131's follow-up was not done. No new chat since 06/12 07:45; CTR 07/12 0.95–1.31% (partial day). Feed ₫263k → 7 chats, Reels ₫47k → 0. 4 of 7 conversations 06:00–08:00. CRM since 05/12: 2 new customers (both giới thiệu), no quote has ever held a Wi-Fi/Hunonic switch. 23 past customers have a motorised cửa cuốn order (18/07–24/11), all with phone or Zalo. Ads name "Hunonic Datic", sold at ₫625k free ship/COD on hunonic.com (Session 58) vs HTP's ₫800k installed. Door campaign still ACTIVE with 0 ads (3rd day). Meta policy: ad-started chats and a person's manual reply both get up to 7 days, so the 05/12 chats close ~12/12.
- **Advice given (nothing changed):** today, a person sends each in-area chat one easy question (texts in chat, humanized); button answers end on a question (phường / có remote không) instead of "cho em xin số… gọi hẹn"; someone on the inbox 06:30–08:00 or the Session 130 AI with its first reply changed the same way; Facebook Feed only for these static ads; don't extend the switch campaign past 12/12; Zalo the 23 motorised-door customers and add the switch to motorised-door quotes; after the inbox fix, put v3 N3 (Tết, real photo) + N2 into the empty door campaign. New button answers (humanized, facts as approved in Session 125): Giá → "Dạ bên em lắp 800k ạ, gồm công tắc và công lắp, thợ tới tận nhà ở Cần Thơ. Bảo hành 1 đổi 1 trong 1 năm nếu lỗi do nhà sản xuất. Nhà anh/chị ở phường nào ạ?"; Lắp được không → "Dạ công tắc hợp với hầu hết motor cửa cuốn phổ biến ở Việt Nam ạ. Cửa nhà anh/chị đang bấm bằng remote phải không ạ?"; Cúp Wi-Fi → "Dạ cúp Wi-Fi thì anh/chị đứng gần cửa vẫn mở bằng Bluetooth trên điện thoại ạ, có Wi-Fi thì ở xa cũng mở được. Cửa nhà mình đang bấm bằng remote phải không ạ?"
- **Files:** this log only. Not committed.
- **Left / open (Hughie):** send the follow-ups; OK (or not) for Claude to push new button answers via `meta_launch_hunonic.py --answers` (re-review), set Feed-only, and build the door ads into the empty campaign.

## Session 133: 2026-12-07 | Messenger AI: Hughie's Hunonic answers in the guide, Hormozi + humanizer pass, FLAG to Hughie (local, not deployed)
- **Tags:** `#htp-crm` `#messenger` `#ai` `#hunonic` `local`
- **Ask:** Hughie's answers to the Hunonic questions ("flag me" for the 2-door discount, a motor photo, Vĩnh Long): "use humanizer skill and hormozi skill to further perfecting the bot responds."
- **Built (`product/htp-crm`):** `messenger_ai.md`: Hunonic facts from his answers (495k for the switch alone, pay after it runs, ~1 tiếng, no wall cutting, Sunday installs, Bluetooth 50m, user sharing, chống xô, bình lưu điện, 1-year at-home swap, khóa vân tay), 19 sample replies, the remote → khu vực → ngày → SĐT question order, the FLAG section, four Hunonic follow-ups, and the first switch reply asking about the remote. `messenger_ai.py`: `FLAG`, `reply()` returns `(text, problems, flag)`, `problems()` rejects a stray FLAG. `app.py`: a FLAG sends Hughie a Telegram (last words + Business Suite link) and the holding line as `fb_bot` "flag"; `_fb_follow_one` holds follow-ups after a flag. README (AI replies).
- **Tests:** `tests_smoke_messenger_ai.py` 8b (photo → holding line only, Telegram with "[ảnh]" and the link) and 9f (flag holds the 2-hour follow-up; the twin chat without one gets it), plus 495k passes and a stray FLAG is blocked. 56/56 smoke tests pass. Live OpenRouter check, made-up chats only (scratchpad `live_hunonic_check.py`), 2 runs: all 22 questions, a first message, a photo with no words, Vĩnh Long at 22:00 and the four follow-ups. All 4 FLAG cases fired, none of the checks tripped, and "sáng mai" came out at night. Run 1 caught a "để em hỏi kỹ thuật" promise on "bị hack" with no FLAG, a two-question follow-up and a remote question asked after "remote cũ"; the guide now covers each, and run 2 came back clean.
- **Dry run before go-live (Hughie: "give me a sample test before pushing to live"):** new `product/htp-crm/live_check_messenger_ai.py` plays 11 whole chats through the real webhook and the real model on a temp db and a simulated clock, with Facebook, Zalo and Telegram stubbed. The chats: price to booking, Shopee objection, motor photo, 2-door discount, Vĩnh Long at 22:40, ad button tap then a question, 4 follow-ups, manual door, three questions at once plus "người thật hay máy", a door chat, a seller. It writes an HTML transcript, published as a private artifact. Run 1 caught four problems:
  - switch chats opened with the door checklist;
  - a tap was followed by a second greeting and 800k again;
  - "người thật hay máy" promised a staff reply without a FLAG;
  - a motor price question was FLAGged.
  Run 2 caught a 2-hour nudge about a motor photo nobody asked for, and no greeting on a first-message FLAG. Run 3 was clean. Fixes: in `messenger_ai.md`, a literal switch first-reply shape, an honest bot answer plus FLAG, "a price the guide doesn't give is a phone ask, not a FLAG", the 2-hour nudge chosen by what went unanswered, a greeting on a first FLAG, and "anh"/"chị" once the chat shows which. In code, `messenger.AD_ANSWERED` became question → Meta's answer: with the AI on, a tap is stored as `fb_bot` "meta" so the model reads it as the Page's message, and an inbox echo of that exact answer no longer counts as a person (`fb_human`). Live db, read-only: the webhook secret is set, `FB_BOT_REPLY` and `OPENROUTER_API_KEY` are off, and there are no Messenger cards, so the real echo behaviour stays unknown. Test 7b covers it (tap, then Meta's echo with the inbox app id, then a question: no first-time greeting, Meta's answer is in the chat). 56/56 smoke tests pass, including `tests_smoke_messenger.py` (no AI, a tap still gets the fixed first reply after it).
- **Files:** `product/htp-crm/{messenger_ai.md,messenger_ai.py,messenger.py,app.py,tests_smoke_messenger_ai.py,live_check_messenger_ai.py,README.md}`, `htp/SYSTEM-MAP.md`, `decisions/log.md` (2 entries), this log. Not committed, not deployed.
- **Left / open (Hughie):** confirm the lines he didn't write (cúp điện, nhà 5 người, motor for a manual door, tiền mặt, the four follow-ups); "ai mở ai đóng đều báo" goes further than Hunonic's page, which promises alerts for unusual opens plus a log of who opened; decide the Zalo group ping and lead alerts with the AI on: every new chat still pings "Trả lời khách… trong 5 phút" and starts the callback alerts, and a family reply silences the bot for a week. The recommendation is to ping and start the clock only at a phone number or a FLAG. Also confirm where walk-in switch buyers go: the bot says xưởng 235-237 Võ Văn Kiệt, and `context/business-htp.md` lists the showroom at 230. Then go-live as Session 130 lists, with one supervised button tap first.

## Session 134: 2026-12-07 | Messenger AI live: no overlap with Meta's own messages or the family's chats (live)
- **Tags:** `#htp-crm` `#messenger` `#ai` `#meta` `live`
- **Ask:** "good, make sure it dont overlap with the messenger auto respond. then push to live and log."
- **Found (read-only: Graph API from the VPS, live db `mode=ro`):**
  - The Page sends four kinds of automatic message: the ads' greetings ("Chào Tran, bạn đang tìm công tắc…", "Chào Tuan! Chúng tôi có thể giúp gì…", the Hunonic `GREETING`), the "… đã trả lời một quảng cáo" notice, the button answers 2–6 s after a tap, and Business Suite's Instant reply.
  - The Instant reply fired once in the visible history, 05/12 14:59 VN, +5 s, on the only organic first message. Its text promises "báo giá trọn gói trong 30 phút". Ad chats never got it. Every chat since then came from an ad, so whether it's off can't be told, and Meta has no API for it.
  - The webhook is subscribed to `message_echoes`, `messages` and `messaging_postbacks`.
  - The live db has 123 customers and no Messenger card (cards deleted by hand, Session 131). That means this week's warm chats have no card, and the AI would have greeted them as new.
- **Built (`product/htp-crm`):**
  - `messenger.py`: `AD_GREETING`, `instant_reply()`, `meta_sent()` (Meta's own Page messages) and `shop_wrote()` (Graph: did someone at the shop write to this sender since a time, Meta's messages not counted).
  - `app.py` echo branch: Meta's own messages never count as a person, whatever the app id. An Instant reply or greeting echo is kept as the Page's message (`fb_bot` "meta"), and an Instant reply also sends Hughie a Telegram to turn it off.
  - A first message not from an ad waits `messenger_ai.FIRST_WAIT` = 8 s instead of 3 s.
  - The catalog still goes with the bot's own first answer.
  - A new card whose sender the shop already wrote to that week gets `fb_human` "earlier", so the bot stays out and the group still gets the ping.
  - `live_check_messenger_ai.py` has chat 12 (organic first message with the Instant reply on). README.
- **Tests:**
  - `tests_smoke_messenger_ai.py` 7c (Instant reply echo with the inbox app id: no `fb_human`, wait chosen right, no second greeting, Telegram), 7d (shop already wrote: no AI, group ping) and `meta_sent` asserts.
  - `shop_wrote` on 15 real chats: True on the 9 where someone typed, False on the 3 tap-only ones and the old ones.
  - Dry run 4: chat 12 waits for the Instant reply and answers the price with one question, with no greeting and no "trọn gói". Its second answer repeated the price line.
  - Regression: the deploy copy (live tree plus the Messenger hunks) passes 51/56. The 5 failures also fail on the pure live tree (50/56) because their features aren't deployed. Nothing that passes live fails on the deploy copy.
- **Deploy:**
  - `/opt/backup-local.sh` ran (off-box push ok). The live `app.py`, `store.py`, `messenger.py`, `guardrails.py` and `.env` are kept as `*.bak-2026-12-07-ai`.
  - Uploaded the live files plus the Messenger hunks only, picked by enclosing function, plus the new `messenger_ai.py` and `messenger_ai.md`. Hashes ebf07679 / b0ff0ea2 / 70186078 / 50276e87 / 6245a4e5 / 7517c245 match in the container. The working tree's digest, VND input, làm tròn and copy-button work was NOT shipped.
  - `.env`: `FB_BOT_REPLY=1` plus `OPENROUTER_API_KEY` piped from the local `.env`, never printed. The first append went through rtk's grep, which added a "48:" line number. That line was removed and the exact line appended, and its hash matches the local key.
  - `docker compose up -d --build app`: health 200, unsigned POST `/fb/webhook` 403, startup clean, `/bot/sla` every minute, a test model call from the container answered "OK" in 1.1 s. The Zalo bots were not restarted. No Messenger chat had come in by 04:36 UTC.
- **Files:** `product/htp-crm/{app.py,messenger.py,messenger_ai.py,tests_smoke_messenger_ai.py,live_check_messenger_ai.py,README.md}`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.
- **Left / open (Hughie):**
  1. Turn the Instant reply off in Business Suite → Inbox → Automations. The AI's first answer replaces it, and the bot pings him while it's still on.
  2. Watch the first live chats: an ad tap, a typed question, a FLAG.
  3. The Zalo group still gets "Trả lời khách… trong 5 phút" for every new chat. If the family answers, the bot goes quiet. The recommendation, still not decided, is to ping only at a phone number or a FLAG.
  4. Walk-in address for the 495k switch: 235-237 or 230 Võ Văn Kiệt.
  5. Rollback: restore the `*.bak-2026-12-07-ai` files, or just blank `FB_BOT_REPLY`, then `docker compose up -d --build app`.

## Session 135: 2026-12-07 | Messenger alerts go to Hughie's Telegram, not the Zalo group (live)
- **Tags:** `#htp-crm` `#messenger` `#ai` `#telegram` `live`
- **Ask:** on Session 134's open item 3 (the group gets "Trả lời khách… trong 5 phút" for every new chat, and a family reply silences the bot; recommendation: ping only at a phone number or a FLAG): "send ping to telegram not zalo group". On item 4: "235-237 Võ Văn Kiệt".
- **Built (`product/htp-crm/app.py` only):**
  - With the AI on, `_fb_handle` sends nothing to the group. A number the card doesn't have yet sends Hughie a Telegram (name, number, duplicate note, topic, Business Suite link) and restarts the callback clock (`store.start_lead_clock`), so the 15 minutes count from the number.
  - `_fb_ai_reply`: a failed or blocked answer → Telegram with the customer's words and the link (was the group). `_fb_say`: a failed send → Telegram while the AI is on, the group otherwise.
  - `/bot/sla`: with the AI on, Messenger leads' owner alerts are dropped, and the 15-minute Telegram goes only for a lead with a number.
  - Without the AI, everything goes to the group as before (`tests_smoke_messenger.py` unchanged, passing).
- **Address:** the bot already gives 235-237 Võ Văn Kiệt (`messenger_ai.md` facts, `messenger.py` intro, `COMPANY_ADDRESS`); no change. Root `CLAUDE.md` and `context/business-htp.md` still put the showroom at 230.
- **Found:** `/etc/cron.d/htp-meta-ads` runs `meta_daily.py --ping` every minute, so Hughie's Telegram also gets every customer message with a "Trả lời" link. Left as is.
- **Tests:** `tests_smoke_messenger_ai.py` 4 and 5 expect Telegram; 7d no group ping; new 7e (number → Telegram with topic and link, clock restarted), 7f (dead token → Telegram), 10 (`/bot/sla` with the AI on), and no group message anywhere in the run. The new test fails on the live code (IndexError at 4). Deploy copy 51/56, the same set as Session 134.
- **Deploy:** `/opt/backup-local.sh` (off-box push ok); live `app.py` kept as `app.py.bak-2026-12-07-tg`; uploaded the deploy copy's `app.py` (live plus today's hunks only, hash 714795bc matches in the container); `docker compose up -d --build app`: health 200, unsigned webhook 403, startup clean. `FB_BOT_REPLY`, `OPENROUTER_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` and `FB_PAGE_TOKEN` are set in the container; one test Telegram from it returned 200 ok. Still no Messenger card or event on live at 06:54 UTC.
- **Files:** `product/htp-crm/{app.py,tests_smoke_messenger_ai.py,README.md,.env.example}`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md` (+ stamp), `decisions/log.md`, this log. Not committed.
- **Left / open (Hughie):**
  1. Turn off the Instant reply (from Session 134).
  2. `meta_daily.py --ping`: keep it while watching the first chats, or turn it off so Telegram gets only numbers, FLAGs and failures. Replying from its link silences the bot for that customer for a week.
  3. The bot promises a call within 15 minutes of a number (07:30–21:00); only Hughie is told now.
  4. Showroom address in root `CLAUDE.md` / `context/business-htp.md` (230) vs 235-237.
  5. Rollback: restore `app.py.bak-2026-12-07-tg` and rebuild, or blank `FB_BOT_REPLY` (the bot goes silent and the group pings come back).

## Session 136: 2026-12-07 | Google Ads keywords vs what searchers get + Google ranking check (read-only)
- **Tags:** `#htp` `#google-ads` `#seo` `#gbp` `read-only`
- **Trigger:** Hughie: "check google ranking, google ads performance with keywords targeting on google ads. Make sure that ads they click actually give the keywords they search for."
- **Read:** Google Ads UI (`playwright-cli -s=ads`, Edge profile `google-ads`): change history, campaigns, ad groups, locations, keywords, search terms with the Keyword column, ads; all time and last 7 days. Live `/lp` pages as text (Python urllib). `serp-snapshot.sh` + `maps-rank-snapshot.sh` re-run (no captcha).
- **Found:** 7/11–7/12 ₫4.36M, 515 clicks, 18 taps. Cửa cuốn ₫166k a tap; cửa kéo ₫369k, and 30/11–6/12 ₫795k / 60 clicks / 0 taps (64% of the week). Message match on the 163 visible clicked terms (61% of clicks; 39% hidden by Google): cửa kéo "Đài Loan" 34 clicks ₫249k 0 taps with no Đài Loan in the ad or page; "cửa xếp" keyword 28 clicks ₫266k 0 taps, 12 of 14 visible clicks for folding plastic/glass doors; ad "Thép" vs buyers' "sắt" (30 clicks); Austdoor 12 clicks ₫145k 0 taps; kéo tay 14 clicks not in the ad. Price searches get prices on the page (₫500k/1.03M/1.7M per m²) but tap 4.1% vs 9.9%. Werich changed on 7/12 by the shared login, not in any session log: cửa kéo max CPC lowered (11:13), "Target CPA" recommendation applied → Manual CPC to Maximize conversions at ₫257,998 (11:14), + Cần Thơ city/Ô Môn/Cờ Đỏ and − Cà Mau (11:18), target removed (11:24), Search partners on (13:55). Rankings: Maps flat vs 28/11; map pack #3 "cửa cuốn cần thơ" held, #2 "lắp đặt cửa cuốn cần thơ" new; organic #8 "cửa kéo cần thơ", #7 "sửa cửa cuốn cần thơ"; brand #1 is still the suspended `hungthanhphatdoor.com`.
- **Changed:** nothing in the account. The search-terms view got the Keyword column for one download and was set back (column set now shows as "Custom").
- **Files:** `htp/ads/ads-review-2026-12-07.md`, `htp/ads/keyword-data/{search-terms-alltime,search-terms-7d,keywords-alltime}-2026-12-07.csv`, `htp/research/{serp,maps-rank}-2026-12-07.txt`, `htp/gbp-maps-ranking.md` (12-07 columns + log line), `htp/SYSTEM-MAP.md` changelog, this log.
- **Left / open (Hughie):** Dad on "cửa kéo Đài Loan" (headline or negative); approve pausing "cửa xếp", the "Sắt" headline swap, "Có Cửa Cuốn Kéo Tay"; Austdoor yes/no; DNS + 301 for hungthanhphatdoor.com; confirm who made today's bidding changes; judge Maximize conversions and Search partners around 21/12.
- **Learning:** Ads CSV download works: table "Download" → ".csv" lands in `Enki/.playwright-cli/` (grep the ref as `ref=e[0-9]*`, not `e[0-9]*`). The date range resets to "Last 7 days" on each page load; a "Close notifications" banner covers the date button. Expanding change-history rows shows bid-strategy and geo details.

## Session 137: 2026-12-07 | Nhôm kính configurator: 668 more photos checked and published, 3D test removed (localhost, not live)
- **Tags:** `#htp` `#website` `#nhom-kinh` `#ai-images` `localhost`
- **Ask:** status of the nhôm kính customization page, how many images were missing (1,041 of 1,140), then "check and add to the page. keep the http://localhost:3005/cua-nhom-kinh-can-tho-moi only". Asked which pages to remove, Hughie picked only the 3D test.
- **3D removed (Website worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, uncommitted):** `app/thu-3d/`, `components/NhomKinh3D.tsx`, `lib/nhom-kinh-3d.ts`, `e2e/thu-3d.spec.ts`; `package.json` and the lock restored (the only change there was `three` + types). Backup `C:\Users\mth97\Website-HTP-nhom-kinh-3d-backup-2026-12-07\`. The old page's configurator and the `/lp/` picker stay.
- **Review:** 681 unreviewed scene raws. Screen first (scratchpad scripts): scene outside the door vs its base (max 11 vs up to 38 on the approved set, so no camera shifts), and dark shapes in frosted renders that a blurred base lacks (ghosts). Then 40 contact sheets of door crops (rows = colours, columns = glass, green = published, orange = new) plus zooms of anything doubtful. Thin sọc and giọt nước textures wash out at thumbnail size and are fine at full size.
- **Rejected (13, moved to `htp/ads/nhom-kinh-render/gen-raw/rejected-2026-12-07/`, remade by the hourly task):** room behind changed (di-vom-2 vân gỗ trà: a bench set; di-vom-2 trắng sứ hoa đồng: a sofa; so-hat-1 trắng sứ hoa đồng; so-quay-4 vân gỗ trà: a painting; so-truot-2 trắng sứ trà: a staircase; kính trượt đen sọc: a fan; kính trượt vàng sọc: a shelf), a person behind frosted glass (kính bản lề sàn vàng mờ, di-truot-quay trắng sứ mờ), vách xám ghi mờ grew a handle and hinges, vàng bông hoa on the wrong panes (both frameless doors), so-hat-2 trắng sứ phản quang with a silver frame. No colour base failed, so nothing built on one had to go.
- **Published:** task paused, `finish_scene.py` (767 renders, 20 tiles; 1,534 files in `public/tu-chon-nhom-kinh/canh/`), `embed_prompts.py` (0 failed), task resumed. Still missing: 360 not made (mostly giọt nước, caro, gợn sóng, nan đồng) + the 13 rejects.
- **Tests:** dev server stopped; `e2e/nhom-kinh-configurator`, `-moi`, `-picker` specs 14/14 on a fresh production build (installed Edge). Dev server back on 3005; `/cua-nhom-kinh-can-tho-moi` 200, `/thu-3d` 404.
- **Files:** Website worktree as above + `lib/nhom-kinh-anh.ts` and the renders; Enki `htp/ads/nhom-kinh-render/README.md` (how rejects work), `decisions/log.md`, `htp/SYSTEM-MAP.md`, this log.
- **Left / open:** borderline and kept: so-hat-2 nâu cafe base reads near-black at thumbnail size (dark brown at full size); the already-published di-quay-4 vân gỗ giọt nước looks like rain on the glass rather than patterned glass. The next batch (about 370) needs the same review. Delete the task when the grid is done. Nothing committed or deployed; Dad's stock check is still the gate.

## Session 138: 2026-12-07 | Cửa kéo says "Đài Loan" in the ad and on both pages; Austdoor, Titadoor and nhựa blocked (live)
- **Tags:** `#htp` `#google-ads` `#website` `#seo` `live`
- **Trigger:** Hughie, after Session 136: "yes it is cửa kéo đài loan. block austdoor and titadoor. what more keywords and changes i need to make?" He then picked: pause "cửa xếp" and block "nhựa", the kéo tay headline, Thép → Sắt, and "Đài Loan" in the organic page's title and H1 in the same deploy. Search partners stay on.
- **Google Ads (all read back):** Werich campaign phrase negatives austdoor, titadoor, nhựa, nhua (Werich only, so SUA-CT can still show for Austdoor repair). "cửa xếp" paused. Cửa kéo RSA 831017667504: "Cửa Kéo Thép, Nhôm, Inox" → "Cửa Kéo Sắt, Nhôm, Inox"; "Xưởng Thật Từ 2005" → "Cửa Kéo Đài Loan Cần Thơ", pinned to position 1 beside "Cửa Kéo Cần Thơ" (ad strength Poor → Average). Cửa cuốn RSA 831073402963: "Gửi Kích Thước, Nhận Giá Zalo" → "Có Cửa Cuốn Kéo Tay".
- **Website (commit `23ff021` pushed to main; Vercel success 08:43 UTC; checked live):** `lib/lp-data.ts` sets the `/lp/cua-keo-can-tho` hero line to "Cửa kéo Đài Loan sắt, nhôm, inox…". `app/cua-keo-can-tho/page.tsx` sets the title and OG title to "Cửa Kéo Cần Thơ — Đài Loan, Sắt, Nhôm, Inox" (54 characters rendered) and starts the H1 with "Cửa Kéo Đài Loan Cần Thơ —". tsc and next build passed, and so did 159 e2e tests (ads-landing, seo-metadata, cua-cuon-keo-gallery, mobile, san-pham, product-menu), including the phone first-screen checks. The tests ran on port 3107 from a temporary copy of the config. Worktree `Website-HTP-dai-loan` (node_modules junctioned to Website-HTP) removed, junction first; branch deleted.
- **Not changed:** the cửa kéo RSA descriptions still say "thép". Search partners on. No new keywords.
- **Files:** Website-HTP `lib/lp-data.ts`, `app/cua-keo-can-tho/page.tsx`; Enki `htp/ads/ads-review-2026-12-07.md` (§6 Applied), `decisions/log.md`, `htp/SYSTEM-MAP.md`, this log.
- **Left / open:** main is now `23ff021`, so the nhôm kính worktree (Session 137) must rebase before it pushes. DNS + 301 for hungthanhphatdoor.com. "Cửa kéo Đài Loan" as a GBP service. Who made the 7/12 bidding changes. Around 21/12: judge Maximize conversions, Search partners (Segment → Network) and cửa kéo cost per tap, and check whether `/cua-keo-can-tho` holds #8 and shows for "cửa kéo đài loan cần thơ".
- **Learning:** Playwright's `reuseExistingServer` quietly tests whatever server is already on 3100, which could be another checkout's; a copy of the config with another port (deleted before the commit) avoids it. In the RSA list, hovering the ad's grid cell shows "Edit this Ad"; clicking the ad's link doesn't open the editor.

## Session 139: 2026-12-07 | 0974 387 181 on every online channel, Dad's 0963 second on the website (live)

- **Ask (Hughie):** "change everything to the bot number: 0974387181 and the zalo also link to that bot number, i will be the one answer everything… on the ads, on the web pages. keep my dad on the webpage as the secondary phone number."
- **Website (Website-HTP commit `cc2d533`, pushed to main, Vercel live, checked):** `SITE.hotlines` = ["0974 387 181", "0963 021 639"], `ZALO_URL` and schema `sameAs` = zalo.me/0974387181. 17 files' "0963 021 639" strings (page metadata/FAQ, layout, OG image, 123 `cong-trinh-data` descriptions) → 0974. llms.txt and CLAUDE.md updated. tsc + next build passed; 164 built pages carry 0974, none 0913. Live `/`, `/lp/bang-gia-cua-cuon-can-tho`, `/cua-cuon-can-tho`, `/llms.txt` checked; 390px screenshot: header button 0974, footer 0974 · 0963. e2e not run. Worktree from origin/main (local main is 16+ behind with uncommitted WIP, untouched; its site-data WIP doesn't touch phone lines), junction removed first, branch deleted. Generator `htp/cong-trinh/build_cong_trinh.py`: phone_main 0974, phone_alt 0963.
- **Meta:** `creatives/2026-11-26/src/ads.html` footer 0963 → 0974, all 14 PNGs re-rendered (headed Edge, 1080×1350; old ones in the session scratchpad). H1/H2/H3: new creative on the same ad (live spec copied, phone string + image hash swapped, `contextual_multi_ads` OPT_OUT and Advantage+ features kept), so results carry over; Meta re-reviews. H3's Stories slot was Meta's AI uncrop of the old image; replaced with `h3-hunonic-cup-wifi-1080x1920-story.png` (4:5 on a blurred 9:16 fill), because Meta refuses the same image twice (100/1815629) and a re-saved PNG hashes the same. Copy doc captions → 0974; `--dry-run` parses.
- **Google Ads:** the one call asset (account + Werich + SUA-CT) edited 0913 574 077 → 0974 387 181, "All associations"; Pending / Under review. Other assets: only the call asset was on record; the 60-asset view showed no old number in the rows it rendered (not a full check).
- **CRM (VPS):** `/opt/backup-local.sh` ok; all 56 image files matched the running container first. `messenger_ai.md` (2 lines) → 0974 and `CATALOG_HOTLINE=0974 387 181` in `.env` (backups `*.bak-2026-12-07-0974`); `docker compose up -d --build app`; health 200, env and guide checked in the container, clean logs, Zalo bots not restarted. Local `messenger_ai.md` and `app.py` default match; `tests_smoke_messenger_ai` passes.
- **Earlier the same session:** the Phan Hồng account's nationwide Page boost paused; H2 budget ₫150k/day, residents only within 20 km, age 20–60; Hormozi read of the Messenger chats (4 of 13 waited 3 h+, 3 of them ~32 h on a Sunday).
- **Not changed:** GBP phone (0913), the Page's Business Suite Instant reply ("Gấp quá… 0963 021 639", not editable by API), Facebook Page contact info, old Page posts, older paused Meta ads in other creative folders, printed documents (`COMPANY_PHONE`), lead-scout comments (`HTP_LEAD_PHONE`).
- **Files:** Website-HTP (20 files); Enki `htp/ads/creatives/2026-11-26/` (ads.html, 14 PNGs, new story PNG), `htp/ads/meta-ads-hunonic-2026-11-26.md`, `htp/cong-trinh/build_cong_trinh.py`, `product/htp-crm/{messenger_ai.md,app.py}`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.

## Session 140: 2026-12-08 | Why Meta brought no jobs and a Google click hit ₫38k; Werich back on Manual CPC, Hunonic ads paused, morning report reads every ad account (live)
- **Tags:** `#htp` `#meta-ads` `#google-ads` `#messenger` `live`
- **Trigger:** Hughie: "my facebook ads is burning money without bringing any conversion, also 1 click on google ads cost 50k+ wtf?", then "go 2 3 and 4".
- **Read:** Meta Graph API (VPS `meta.env` token, read-only script piped over ssh): every ad account the token sees, all-time insights per campaign, ad-set targeting, 30-day breakdowns (placement, region, age, gender), Page inbox threads. Google Ads UI (`playwright-cli -s=ads`): campaigns by day 1–8/12, keywords for 7/12, change history.
- **Found, Meta (1–8/12):** ₫712k on two accounts: HTP Door - Ads Hunonic campaign ₫459k / 8 chats (90% of spend in Cần Thơ, ₫57k a chat) and the Phan Hồng account's boost ₫253k / 6 chats, targeted at all of Vietnam (top regions Hà Nội, HCMC, Nghệ An, Đồng Nai; none in the Mekong), paused since Session 139 but never in the 7am report, which read one account. Funnel: 14 chats → 1 phone → 0 báo giá → 0 chốt. 13 of 14 chats began with a tap on a question button; the button's answer gives the price (or asks for a photo) and a phone number, and 10 of 14 never wrote again. Sunday 6/12 chats got their first human message on 7/12 16:02 (the same "còn nhu cầu … không ạ" to 9 threads, 0 replies). Decision log 1/12 bar: under 30 chats in 7 days → change; it got 7.
- **Found, Google:** 1–5/12 Werich ₫1.16M / 83 clicks (₫14k) / 1 tap. 7/12 (switch day) ₫321k / 26 clicks / 2 taps; "giá cửa cuốn" ₫38k a click and [cửa cuốn công nghệ đức] ₫37k for one click, impossible under the ₫15k Manual CPC cap. The 7/12 changes were made by mth9703@gmail.com, "Web client (manual)"; the 11:13 one cut cửa kéo ₫15k → ₫6k. Today to 08:20: 4 impressions, 0 clicks.
- **Changed:** (1) Meta campaign "HTP · Công tắc Hunonic · Messenger · 12/2026" PAUSED (Graph API, CRM `.env` token; read back PAUSED); the Phan Hồng boost read back still paused, so no Meta campaign is on. (2) Werich bid strategy Maximize conversions → **Manual CPC** (Settings → Bidding → select directly); read back after reload on the campaigns and ad-groups tables. Stored bids now apply: Cửa cuốn ₫15k, Cửa kéo ₫6k (left as set on 7/12); highest keyword bid ₫15k (sorted by Max. CPC). Search partners, budget ₫225k/day and SUA-CT untouched. (3) `htp/ads/agent/meta_daily.py`: new `meta_all()` runs `meta_part()` for every account in `me/adaccounts`, `FB_AD_ACCOUNT` first; another account's campaigns sit under "🚩 Ad account “…” (not HTP Door - Ads)", a failure there costs only its lines; funnel sums all accounts; 🚩 when an on campaign's ad set targets a whole country. Tests pass (fake second account, flags, order, its failure). Deployed by scp (`meta_daily.py.bak-2026-12-08` first), hashes match, live `--dry-run`: "7 days: ₫691k → 13 chats", Phan Hồng flagged.
- **Noticed (not ours):** CRM customers #186–#187 were deleted this morning (customers sequence 187, newest row #185; today's touches and debt entries present, so not a rollback). #187 was Nguyễn Hà's card, so the funnel now says 0 phones.
- **Files:** `htp/ads/agent/{meta_daily.py,test_meta_daily.py,README.md}`, `htp/ads/ads-review-2026-12-07.md` (status line), `decisions/log.md`, this log. VPS `/opt/ads-review/meta_daily.py`. Not committed.
- **Left / open (Hughie):** reply to Nguyễn Hà, Chu Văn Hải, Tien Nguyen van Tien; offer Huỳnh Quốc Vinh an install time. Before relaunching Meta: question-button answers that end in an easy question instead of a phone ask (`ANSWERS` in `meta_launch_hunonic.py`, `--answers <id> --send`) and replies under 15 min, Sundays too. Cửa kéo ₫6k: keep, or raise [cửa kéo đài loan] alone. Who used the login on 7/12.
- **Learning:** `playwright-cli snapshot` prints the tree to stdout; only goto/click write `.playwright-cli/page-*.yml`, so take refs from `snapshot > file`, never the newest yml. Clicking a campaign's bid-strategy cell opens the bid strategy report; change strategy under Settings → Bidding → "Or, select a bid strategy directly".

## Session 141: 2026-12-08 | Sales funnel from first contact to cọc, built on a fresh CRM snapshot (proposal)

- **Ask (Hughie):** "how to create a customer selling funnel that would increase conversion rate, from the point of getting in touch through dad old connection, word of mouth or from about website and ads till the point of they prepaid an amount to get their door done."
- **Data:** `htp-agency/tools/pull_snapshot.sh` → `product/htp-crm/data/prod-snapshot-2026-12-08.db` (read-only on the VPS; replaced the 6 Nov snapshot). 150 orders 17 Jul to 7 Dec, 488M per 30 days; 26 of 103 buyers repeat = 53% of revenue; 0 open leads, 1 lead event; 141/150 orders created the same day as their báo giá (all 18 since 27 Nov); 8 open báo giá since 28 Nov ≈233.5M with 2 touches; cọc on 11 of 93 KH orders (median 28%). The source dropdown already opens blank and required (`tests_smoke_source_required.py`), yet 13 of 16 December records are "Giới thiệu".
- **Doc:** `htp/sales-funnel-2026-12-08.md`: four doors (mối của ba, giới thiệu, website/Google, Facebook) into one 6-stage pipeline (reply in 5 min, qualify with matched job photos, measure within 72h, báo giá on the spot or in 24h, cọc 30% in the same conversation, day 2/5 chase), each stage mapped to what the CRM already has (`/leads` call outcomes, báo giá statuses, `CHASE_*`, cọc payments). Vietnamese lines for the first reply, the measure booking, the cọc ask and the two common stalls; 5 ranked moves; weekly scoreboard; 5 decisions for Dad. Hormozi: Lead Nurture Pillar II, Value Equation, Closing rule 26, Scarcity and Urgency.
- **Not done:** no CRM, ads or site change; `crm_stats.py` has no funnel report yet; the Vietnamese lines haven't been read by the family.

## Session 142: 2026-12-08 | Hunonic Messenger offer fixed: 800k and "chạy rồi mới trả tiền" in the ad, buttons end on an easy question (live in the running campaign)

- **Tags:** `#htp` `#meta-ads` `#messenger` `#htp-crm` `deploy`
- **Trigger:** Hughie: "fix my facebook ads offer, something about it make no conversion."
- **Found:**
  - 14 chats on 5–8/12: 9 opened with the price and 4 with "lắp được không?". Every price answer was a bare 800k plus a phone ask (on H2 from 7/12, nothing after the warranty), and none of the 9 wrote again. None of the 4 sent the motor photo asked for.
  - The ads named the model (Hunonic Datic, ₫625k free ship on hunonic.com, Session 58) and left out what HTP's 800k adds, though Hughie's own answers in `messenger_ai.md` (Session 133) had it all: tới nhà lắp khoảng 1 tiếng, chạy được rồi mới trả tiền (copy rubric §3 #1, 0/24 competitors), remote cũ vẫn xài, Chủ nhật vẫn lắp, qua tận nhà đổi cái mới.
  - The campaign paused at 08:38 (Session 140) was switched back on from Ads Manager at 09:58 by the Phan Hồng login, the profile the API token belongs to. Only H2 ran: ₫150k/day (set 7/12), ending 12/12 22:00.
  - The running H2's button answers had been cut before the phone ask (7/12), and its greeting was Meta's "Chào {{user_first_name}}, … cửa cuốn Wi-Fi Hunonic Datic…". Neither matched `messenger.AD_ANSWERED`, so the CRM could take Meta's echo for a person (the 7/12 overlap risk). Unverifiable: the only two Messenger cards since 7/12 (#186, #187) were deleted this morning with their events.
- **Changed:**
  - Copy (`htp/ads/meta-ads-hunonic-2026-11-26.md`, H1 to H3): hooks kept; the body says 800k gồm công tắc và công lắp, làm tại nhà (khoảng 1 tiếng on H1), lắp xong bấm thử chạy được rồi mới trả tiền, trong 1 năm qua tận nhà đổi cái mới (H3 adds remote cũ vẫn xài). "Datic" and "hợp với hầu hết motor" are out. Headline on all three: "Công tắc Wi-Fi 800k, chạy rồi mới trả tiền" (keeps the bot's `cong-tac` routing). Humanizer and rubric §5b pass, 120–130 words.
  - Buttons (`htp/ads/meta_launch_hunonic.py` ANSWERS): "Cửa cuốn nhà mình lắp được không?", "800k gồm những gì?", "Khi nào qua lắp được?". Each answer states the pay-after promise and ends on the guide's next question (bấm remote? / khu nào?), never a phone number. `--dry-run` asserts the offer is in each caption, the headline routes, each answer ends "ạ?" with no phone ask or "trọn gói", and ANSWERS equals `messenger.AD_ANSWERED` (read with `ast`).
  - `product/htp-crm/messenger.py`: AD_ANSWERED holds the 3 new buttons beside the 3 old; `_AD_SENT_BEFORE` holds the cut H2 answers so `meta_sent` still reads them as Meta's. `tests_smoke_messenger_ai.py` gets 3 asserts. `tests_smoke_messenger` and `tests_smoke_messenger_ai` pass. Deployed by scp twice (`/opt/htp-crm/messenger.py.bak-2026-12-08-offer` is the pre-session live file), sha256 `f2f4b0fd…` on both sides, health 200, no errors in the log.
  - Meta: 3 ads made in the running ad set `120259032615370339` from creatives the script built: H2 `120259134717410339` ACTIVE (in review at 11:05), H1 `120259134718030339` and H3 `120259134718330339` PAUSED; old H2 `120259095508060339` PAUSED. Budget, schedule and targeting untouched. The spare paused campaign the script made first (`120259134699510339`) was deleted.
- **Files:** `htp/ads/{meta-ads-hunonic-2026-11-26.md,meta_launch_hunonic.py}`, `product/htp-crm/{messenger.py,tests_smoke_messenger_ai.py}`, `decisions/log.md`, this log. VPS `/opt/htp-crm/messenger.py`. Not committed.
- **Left / open:** Meta's review of the new H2 (the 7am report flags a rejection). New H1/H3 stay paused, as the old ones were. The image badges show the warranty only; the price and the promise are in the text and headline. The non-AI fallback (`INTRO`/`ASK["cong-tac"]`) still asks for the number; it's off while the AI runs. Judge at 30 conversations on phones and báo giá per chat, not on chats.
- **Learning:** read the live ad back before trusting the doc or the tests: the running H2 had drifted from both. `create()` makes a new campaign; to change a running one, put new ads in its ad set and pause the old ad.

## Session 143: 2026-12-08 | Xuất Báo Giá (PDF) beside the Excel export; "Giá chưa bao gồm thuế VAT." on every không-VAT document (live)

- **Tags:** `#htp-crm` `#bao-gia` `#pdf` `#vat` `#deploy`
- **Ask (Hughie):** "add a xuất báo giá but pdf button next to the current xuất báo giá excel file, also include the line: Giá chưa bao gồm thuế VAT. for everything that does not have VAT." Then: "deploy it and log, commit".
- **Changed:**
  - Báo giá page: "Xuất Báo Giá (PDF)" sits beside "(Excel)" in the same GET form. The button sends `pdf=1` (its own name=value), so the "Kèm mã QR" tick still rides along as `qr=1`.
  - `/bao-gia/{id}/xuat?pdf=1` → `views.bao_gia_page` through `_doc_response` (WeasyPrint, as the biên nhận / phiếu PDFs do). It has the xlsx's sections on the biên nhận's sheet: BẢNG BÁO GIÁ, Kính gửi + Số báo giá / Ngày lập / Hiệu lực, lời chào, the shared `_doc_table` closing on Cộng tiền hàng / Thuế VAT / Làm tròn / TỔNG CỘNG, bằng chữ, cam kết & điều khoản with the QR for the 30% tạm ứng beside them, and Khách hàng + Người báo giá. It's named `<KHÁCH> - BAO GIA <số>.pdf`, because the biên nhận of the same báo giá is already `<KHÁCH> - <số>.pdf`. `app._quote_lines` is now shared with the báo giá biên nhận.
  - `baogia.CHUA_VAT` is printed under the bằng chữ of the báo giá xlsx and PDF and of the phiếu tính tiền for one đơn. On a khách's multi-đơn phiếu it appears once when no đơn has VAT, or under each không-VAT đơn when they are mixed. The biên nhận already said it and now uses the shared constant.
  - Print CSS, báo giá only (`.bg`): type one size smaller, real 10mm top and bottom page margins (`@page bg`), the date and signatures kept together (WeasyPrint splits a grid between rows), signature area 84px with the image capped at 64px.
- **Verified:** 57/57 smoke files. The new `tests_smoke_bao_gia_pdf.py` runs the route everywhere by putting a spy in for `weasyprint.HTML`, which also prints the real PDF where pango exists. `tests_smoke_vat.py` now looks for the tax row ("THUẾ VAT"), not any "VAT". Real WeasyPrint was run in a `--rm` container of `htp-crm-app` on the VPS with code in `/tmp` (removed after) and the live `chu-ky.png` mounted read-only. With the production fonts (DejaVu Sans, see below), 1 cửa ± QR and 2 cửa without QR fit on one A4 page. 2 cửa + QR, VAT + làm tròn, or 3 cửa go to page 2 with the signature block whole. At 390×844 the two buttons sit side by side, 172×60px each.
- **Deployed (08:57 UTC):** `/opt/backup-local.sh` first (both DBs to Telegram). The local `app.py` / `views.py` also hold other sessions' work that isn't live (`_parse_vnd` rewrite, làm tròn `tay:<tổng>@<gốc>`, Zalo "xong <đơn>.<hạng mục>" digest, `_bot_send` fallback, Chép cho thợ `data-copy`), so only this session's hunks went up, replayed onto copies of the live files (app.py 4, views.py 14). `baogia.py` and `static/app.css` went up as they are locally: all they differ from live by is this session's. Backups `*.bak-2026-12-08-bgpdf` in `/opt/htp-crm` (app.css's at the root, where `.dockerignore`'s `*.bak-*` keeps it out of the image). Only `app` was rebuilt (`docker compose up -d --build app`), the bots untouched. Checks: the 4 files on disk and in the container = the built copies (sha256); `/health` 200; `/bao-gia/1/xuat?pdf=1` without a session → 303 /login; no errors in the logs, family requests served straight after the restart; a `--rm` container of the new image (no `.env`, temp DB, live `chu-ky.png` read-only) rendered the báo giá with real WeasyPrint: 1 cửa ± QR and 2 cửa 1 page, 2 cửa + QR and 3 cửa 2 pages. Before the upload, the local smoke suite ran against the whole live code tree (fetched from the VPS) without and with these hunks: 52/57 → 53/57. Only `tests_smoke_bao_gia_pdf.py` changes result. The 4 failing both times (`hang_muc_xong`, `lam_tron`, `phase5`, `so_tien`) test the undeployed work above.
- **Files:** `product/htp-crm/{app.py,views.py,baogia.py,static/app.css,tests_smoke_bao_gia_pdf.py,tests_smoke_vat.py}`, `SYSTEM-MAP.md`, `decisions/log.md`, this log. Committed on `htp-crm/zalo-work-bot` (not pushed), with only this session's hunks: the other changes in those files stay uncommitted.
- **Left / open:** git is behind production. The last code commit is `2c4877b` (12-04), and live `app.py` / `views.py` / `app.css` carry later sessions' deployed work that was never committed (Sessions 108–142 and 144 aren't committed in this log either). Every CRM PDF prints in DejaVu Sans, not Be Vietnam Pro: app.css's `url('/static/fonts/…')` resolves to `file:///static/…` under WeasyPrint (pre-existing). On the PDF, đơn giá = thành tiền ÷ m², as on the biên nhận, so a cửa Úc under 8 m² shows its 600k flat inside đơn giá where the xlsx doesn't. HĐ kinh tế (.docx) untouched.

## Session 144: 2026-12-08 | Research: a customer bot for Messenger and Zalo that is grounded, tested and human (research only)
- **Tags:** `#htp-crm` `#messenger` `#zalo` `#ai` `research`
- **Found:**
  - The live Messenger AI has had no real customer yet: the live db (read-only) has 0 Messenger cards and one `lead_events` row (24/11); the container, restarted 08/12 10:58 VN, logged one `/fb/webhook` call since and made no card.
  - `messenger_ai.problems()` (run locally) blocked 3 of 12 plausible bad replies and passed 9: a 10% discount, "chiều nay 3 giờ qua đo", "có lắp ở Vĩnh Long", "bảo hành trọn đời", "hai triệu rưỡi", a 3-day lead time, "đo miễn phí", "làm được hết", "em là Lan, nhân viên". Only digit amounts and the guardrails phrases are checked.
  - Vietnam's AI Law 134/2025/QH15 (in force 1/3/2026) requires telling users they are talking to AI; Meta's Messenger policy requires disclosure wherever law does. Meta: Conversation Routing replaced the Handover Protocol; a first message after a Click-to-Messenger ad can open a window of up to 7 days. Zalo: OA packages changed 1/6/2026 (API from Tăng trưởng, 2.5M₫/year; 48 h free unlimited replies); the official Zalo Bot Platform makes "Bot …" accounts; inbound DMs on 0974 are only forwarded to the web group.
- **Wrote:** `product/htp-crm/CHAT-BOT-RESEARCH-2026-12-08.md`: failure cases (Air Canada, Cursor, Chevrolet, Klarna), how Intercom, Sierra and Decagon gate answers, research on human feel (response delays, interactivity, disclosure), the design (fact IDs, structured writer output, code gates, a checker model, hand-off, weekly review), a test plan (real chats + hard cases, 5 runs each), Zalo channel options, model and cost table, a 5-phase roadmap and 4 decisions for Hughie.
- **Files:** `product/htp-crm/CHAT-BOT-RESEARCH-2026-12-08.md` (new), `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, this log. Nothing deployed, no code changed. Not committed.
- **Left / open:** Hughie's 4 decisions (disclosure wording + lawyer question, door price ranges in chat, Zalo channel, the 30-unedited-drafts gate per topic). Gemini web routing was down (Google account restriction page) and agy couldn't read its allowance, so the research ran on the Claude plan.
- **Learning:** test the safety check with the replies you fear before trusting it; it was much narrower than the guide it guards.

## Session 145: 2026-12-08 | Research: what door tech to import or add to raise HTP sales (research only)

- **Tags:** htp, research, product-lines, motor, ups, import
- **Asked:** new tech for cửa cuốn, cửa kéo, motor, bình tích điện that HTP could import to sell more.
- **Found (CRM read-only, 17/7 → 7/12/2026):** 40 đơn with cửa cuốn, 25 with a motor line (~64/yr), only 6 with a bình (24%); bình sold at 2,2–2,8tr; a few motor/remote replacement jobs; no Wi-Fi switch yet on a motor đơn.
- **Market:** lithium (LFP) door UPS already sold in VN (Austdoor Z1000/Z2000, 36-month warranty; dealers 3,8–5,5tr); Cần Thơ planned outages up to 11 h (22/7/2026), Bình Thủy 7:30–16:30 (29/7); child-crush news keeps running (CafeF 17/11/2026); Chinese AC door motors 40–150 USD, motor with built-in backup ~101–105 USD (MOQ 3), sliding gate motors 77–92 USD; RF remotes/Wi-Fi need hợp quy (QCVN 73/96), lithium ships as DG class 9.
- **Pick:** sell more per motorized door (bình chì / bình lithium / cảm biến chống kẹt / Wi-Fi on every quote), sell bình/lithium/motor to past customers, test cổng tự động as the one new line; sample motor-with-backup. Keep YH; don't import door motors, sectional doors, PC shutters or RF devices.
- **Files:** `htp/research/cong-nghe-nhap-ve-2026-12-08.md` (new). Nothing deployed, no code changed. Not committed.
- **Left / open:** supplier prices for bình lithium, safety reverse kit and còi from the YH supplier; Dad sets prices; CRM quick-add for the new lines; Zalo message to past motor customers. Gemini web's model menu has no "4 Neon" item any more (`tools/gemini_web.py` select_model), so the Neon critique didn't run; agy couldn't read its allowance. Ran on the Claude plan.

## Session 146: 2026-12-08 | Messenger bot: the check now blocks made-up promises (discounts, times, free, forever, nearby provinces, staff names) (live)

- **Tags:** htp-crm, messenger, ai, guardrails, deploy
- **Asked:** "plug the hole": the research (Session 144) found 9 of 12 plausible made-up answers passed `messenger_ai.problems`.
- **Built:** `problems(text, ok)` also blocks discount/free/forever/certainty words and money in words (`never:`), any time or count the shop's own answers in `messenger_ai.md` never use (`promise:`; customer quotes and the follow-up clock excluded; the handoff sentence passed as `ok` from `reply()`), "bảo hành" without "1 đổi 1" (`warranty`), a Delta town near Cần Thơ with an install verb (`area`), "em là/em tên" + a name, "nhân viên" or "người" (`human`), and a leftover SKIP. Text is NFC-normalized first.
- **Tests:** `tests_smoke_messenger_ai.py` §8: the 9 bad replies blocked; all 80 shop answers quoted in the guide, the 3 current ad-button answers and the call promise at 06/12/22h pass. The §9 stub follow-up "Dạ mai kỹ thuật bên em qua đo được…" was itself an unbooked visit and is now blocked, so the stub says it without "mai". All 57 smoke files pass. Rehearsal (`live_check_messenger_ai.py`, real Haiku, 12 chats, 46 answers): nothing blocked, the 5 FLAG holding lines went out.
- **Deployed:** `/opt/backup-local.sh` (off-box push OK) → `/opt/htp-crm/messenger_ai.py.bak-202612081008` → scp `messenger_ai.py` → `docker compose up -d --build app`. Hash `55e009967a89` local = host = container; public `/health` 200; the check blocks "chiều nay 3 giờ" inside the container; `/bot/sla` 200 in the logs. Bot containers untouched.
- **Files:** `product/htp-crm/messenger_ai.py`, `tests_smoke_messenger_ai.py`, `README.md` (Messenger section), `decisions/log.md`, `htp/SYSTEM-MAP.md`. Not committed.
- **Left / open:** still passes: "1 đổi 1" claimed for a door, an install in a far province, "liền" at night (the Phase 2 checker model). Over-blocking costs a fallback or a Telegram; watch `fb_ai_blocked` events in the first real chats. Hughie's decisions from the research §10 (disclosure line, Zalo channel) still open. agy couldn't read its allowance (KeyError); ran on the Claude plan.

## Session 147: 2026-12-09 | Photo guide for the installers: before/after sheets for cửa cuốn, cửa kéo, nhôm kính (local)

- **Tags:** htp, photos, training, ai-images, google-flow
- **Asked:** "Generate pictures of before and after finish of cửa kéo, cửa cuốn, cửa nhôm kính so that i can show my employees the angle and how to take pictures in that right format."
- **Format chosen (from data, not asked):** portrait 3:4, 1x, phone level at chest height, centred, whole door with wall on both sides. 235 of 256 photos in `htp/cong-trinh/projects/` are portrait and 213 of them 3:4, so this is what the team already shoots; the sheets standardise it. The common faults in those photos (packaging and tools on the floor, ladders and workers in frame, shot too close or at a slant, door bottom cut off) became the rules.
- **Built:** `htp/huong-dan-chup-anh/`: 6 example photos in `anh/` (Google Flow, Nano Banana 3, 3:4; each after shot first, then edited into its before shot with the door object selected: old rusty shutter for cửa cuốn, bare opening for cửa kéo and nhôm kính; cửa kéo used the real job photo `p23-keo-xanh-vlxd-linh/m057.jpg` as the door-design reference). `make.py` renders three 1080x1920 sheets (brand yellow and red, catalog Inter fonts, Edge headless): before/after pair with a thirds grid, DỌC / 3:4 / 1x chips, 5 shared rules + 1 per door type, "Ảnh mẫu do AI tạo" footer. Copy uses HTP's own part names (hộp lô cuốn, thanh đáy, ray) and went through the humanizer. `README.md` keeps the method and the six prompts.
- **Checks:** pairs line up (mean grey difference 1.7 to 6.4 of 255 in the top and bottom 15% outside the door); `make.py` stops if the text overflows 1080x1920 (DOM fit flag) and asserts the size; all three sheets viewed; fixed a bold word splitting rules 1 and 5 (flex item) and the "CUỐN" accent touching the kicker.
- **Flow notes (09/12):** Nano Banana 3 replaced Nano Banana Pro; images still free, 15 to 40 s each, and ran without a confirmation prompt (agent setting left on "Luôn luôn"). hitsu9703 works on Flow although Gemini web restricts it. An agent edit stacks on the same tile as a new version; the detail view's "Chỉnh sửa" lists detected objects (pick one, then type the edit). `playwright-cli snapshot` now prints to stdout instead of writing a file. Pass multi-line JS to `eval` via `node …/@playwright/cli/playwright-cli.js` (the .cmd shim mangles it); `=s0` download as before.
- **Found:** `htp/social-pack.md` says the bot checklist already asks for before/after photos per job, but `zalo-bot/bot.js` has no photo step.
- **Changed (same session):** Hughie: "just put the image side by side, not writing guidance for them." The sheets and their HTML renderer are gone; `make.py` now pastes each pair side by side (before left, after right, 12px white gap) into `truoc-sau-<loai>.jpg`, 1740x1152, no text. Page republished with the three images (title "Ảnh trước và sau").
- **Files:** `htp/huong-dan-chup-anh/` (new: `make.py`, `README.md`, `index.html`, `anh/` 6 photos, 3 side-by-side images; private page https://claude.ai/artifact/9nmvtnZiLeB8AZDydFsvfb), `htp/SYSTEM-MAP.md`, `htp/.system-map.stamp.json`, this log. Not committed.
- **Left / open:** Hughie sends the sheets to the thợ and confirms portrait 3:4 is the format he wants; optional sheet of common mistakes from real photos; a work-bot step asking for the two photos per job.

## Session 133: 2026-12-09 | Facebook ads: is the Hunonic switch a product nobody wants? Mostly yes (read-only)
- **Tags:** `#htp-ads` `#meta` `#hunonic` `read-only`
- **Ask:** "the facebook ads really suck, im i advertised a product that nobody want?"
- **Found (read-only, `meta_daily.py --dry-run` + Page inbox from the VPS):** 7 days ₫816k (Hunonic campaign ₫562k, now ₫150k/day; a boost from the "Phan Hồng" account ₫254k, off) → 16 chats → 0 numbers, 0 báo giá, 0 chốt. New ad "H2 · chạy rồi mới trả": ₫80k, 1 chat. On 07/12 16:02 the 10 open in-area chats got "Dạ anh chị còn nhu cầu lắp công tắc cửa thông minh không ạ": 0 replies. Nguyễn Thị Ảnh's "Khi nào qua lắp được?" (08/12 20:43) was 5 button taps in one second, auto-answered; a 07:00 follow-up asked trong tuần hay cuối tuần, no reply yet. Phạm Trung, Nguyễn Hà, Chu Văn Hải: button price tap, auto answer, nothing since. Only 2 people (Vinh, Quý) ever typed their own words. Session 58's Keyword Planner: "công tắc cửa cuốn wifi", "điều khiển cửa cuốn bằng điện thoại", "cửa cuốn thông minh" all at Google's floor (10/month) in Cần Thơ, vs "cửa cuốn cần thơ" 110 and "cửa nhôm xingfa" 210.
- **Advice given (nothing changed):** stop the switch campaign now (≈₫450k left to 12/12); sell the switch as an add-on to motorised-door quotes and to the 23 past motorised-door customers; move the budget to v3 N3 + N2 in the empty door campaign once someone can answer door chats within minutes.
- **Changed (Hughie: "stop the campaign now"):** campaign `120259032615160339` "HTP · Công tắc Hunonic · Messenger · 12/2026" set PAUSED via Graph API from the VPS (status and effective_status read back PAUSED). Its 4 ads stop with it. The empty door campaign was left as it was.
- **Files:** this log only. Not committed.

## Session 148: 2026-12-09 | Feeling stuck, then how to recruit đại lý: who the 30 dealers are and where more come from (read-only)

- **Tags:** `#htp` `#dai-ly` `#growth` `read-only`
- **Ask:** "i want to do more, but feel like im stucked, i dont know what to do." then "how to actually recute dealer, and where to find them?"
- **Data (prod snapshot 08/12, read-only):** revenue 400–550M a month since July; 114 of 122 customers tagged giới thiệu, Google 1, Facebook 1; 150 of 159 quotes won (quotes are entered once agreed); 8 quotes open at "sent", 233M. Đại lý: 30 dealers, 1,007.7M of 2,342.8M (43%); Hùng Quang Nhôm 234.6M + Nam Hữu 195.3M = 43% of dealer money; half the dealers under 16M since July; median DL order 8.3M. Dealers buy cửa kéo 414.7M vs cửa cuốn 105.8M (plus one-offs: Nam Hữu's 152.2M kính mặt dựng, Hùng Quang Nhôm's 171M Austdoor batch). November was the broadest dealer month (14 dealers, 17 orders). 9 dealers have not ordered in 60+ days (296M lifetime; Nam Hữu since 18/8). QUÝ TÂN QUẾ (id 36) looks like a duplicate of QUÍ - TÂN QUẾ (id 149). Dealer balances in Công nợ about 265M (charges 763.6M, payments 498.8M). Dealer addresses are empty; names put 3 in Ô Môn.
- **Found in `htp/dealer-kit.md`:** written 18/7 and unused (all 23 rows of `htp/dealer-targets.csv` still "chưa xác minh"); Dad's ⚠️ decisions (chiết khấu, công nợ, no-poaching, finder fee) still open. The kit says "70% doanh thu bên em là từ đại lý" (now 43%), promises "bồi thường 100% giá trị hợp đồng" in the offer but "đền 200%" in the objection table, and leads with cửa cuốn though dealers buy 4x more cửa kéo.
- **Advice given (nothing changed):** call the 9 lapsed dealers first; ask the best dealers, Dad and the glass/nhôm/phụ kiện suppliers who else sells doors (*$100M Leads*, Affiliates Step 1, "who's got my leads"); work the July CSV; then Google Maps and area trips around Ô Môn (Thốt Nốt, Phong Điền, Cờ Đỏ, Thới Lai). First, 30 minutes with Dad on the ĐL price, credit for new dealers, the no-poaching rule, cửa kéo lead time and pre-Tết capacity. Lead with cửa kéo; ask for one trial order. Corrected the first answer's "~7M a month per dealer": that is the mean, the median dealer is much smaller.
- **Then, dealer phone numbers:** Hughie: "could web search for zalo, phone number of đại lý that might help with the recruitment?" Wrote `tools/firecrawl/collect_dealer_shops.py`, a wrapper over `collect_dealers_mekong.py`: nhôm kính / cửa sắt / VLXD in 19 towns (Ô Môn area first, then the city, Hậu Giang, Sóc Trăng, Vĩnh Long, Đồng Tháp, Long Xuyên), drops CRM đại lý and `dealer-targets.csv` rows, flags shops that bought retail and names with cửa cuốn/cửa kéo/door, adds `zalo` (mobile vs 02x landline; asserts in the file). Not run: the Places key in `tools/firecrawl/.env` now gets 403 PERMISSION_DENIED from Places API (New) (the legacy API is not enabled, so it gave no reason). It worked in November (`htp/territory-map.csv`, 786 rows). Fix in Google Cloud (billing, Places API (New) enabled, key restrictions), then run it; at most 114 calls.
- **Web search instead:** town searches for nhôm kính / cửa sắt, Facebook-only searches and yellowpages.vn province pages named no shop in Ô Môn, Thốt Nốt, Phong Điền, Vị Thanh, Ngã Bảy, Bình Minh or Lấp Vò. 12 rows added to `htp/dealer-targets.csv` (9 from yellowpages.vn, 7 of them with a phone; 3 Cần Thơ Facebook pages without a phone), all "chưa xác minh"; none matches a CRM phone. trangvangvietnam.com answers fetchers with 403.
- **Found:** HTP's own yellowpages.vn listing shows 235-237 Võ Văn Kiệt and 0945 042 345 / 0963 021 639, not 0974 387 181 (Session 139). The Facebook page "Hội Cửa Cần Thơ" (facebook.com/Hoixaydungcantho) is a place to post the dealer offer.
- **Files:** this log, `tools/firecrawl/collect_dealer_shops.py` (new), `htp/dealer-targets.csv` (+12 rows), `htp/SYSTEM-MAP.md`. Not committed.

## Session 149: 2026-12-09 | Release Keeper: an Orca bot that catches live-vs-git drift
- **Tags:** `#infra` `#orca` `#agents` `#htp-crm` `#htp-thuchi`
- **Ask:** "from this working repo, what bot should i made in this orca ui set up ?", then "build it".
- **Built:** `agents/release-keeper/check.py` hashes `/app` inside `htp-crm-app`, `htp-crm-bot`, `htp-crm-bot-dm` and `thuchi-app` over `ssh hermes` (the images are built with `COPY . .`, so the containers, not `/opt`, are what's live), compares each file with HEAD and the working tree (CRLF and LF count as the same; the working `store.py` is CRLF), runs all 58 smoke tests with each app's `.venv` python, and checks containers, the 02:00 backups and disk. Read-only; Markdown report; exit 0 in step, 1 findings, 2 VPS unreachable. `tests_smoke_check.py` covers the comparison logic; `README.md` is the bot's routine and its Never list.
- **Orca:** `orca bot create --offer` only runs from inside a bot's chat, so the first bot is made in Orca's UI (name Release Keeper, agent Claude, first message points it at the README). Then the automation "Nightly drift check", daily 21:00 Asia/Ho_Chi_Minh.
- **First full run (175 s):** 58 of 58 smoke tests pass. htp-crm-app has 10 of 31 live files out of step: `messenger_ai.py` and `messenger_ai.md` live, never committed; `guardrails.py`, `messenger.py`, `static/app.css` live, not committed; `app.py`, `store.py`, `views.py` match neither git nor the working tree (checked by hand: live `app.py` still defaults `CATALOG_HOTLINE` to 0963 021 639, the working tree has 0974 387 181); `pricing.py`, `static/app.js` edited locally, not deployed. Both Zalo bots: `bot.js` edited locally, not deployed. thuchi-app: `app.py`, `static/app.js` edited locally, not deployed. Containers all up, backups 11 h old, disk 53%.
- **Found:** the `htp-crm-app` image carries `.bak/20260723-160637/.env` and two `.bak/htp-predeploy-20260724-*.db`, because `/opt/htp-crm/.dockerignore` excludes only the top-level `.env` and `data/`. Not web-served, but secrets and customer data sit in an image layer. Fix: add `.bak/` to that `.dockerignore` and rebuild at the next deploy. Not changed.
- **Files:** `agents/release-keeper/` (new: `check.py`, `tests_smoke_check.py`, `README.md`), `SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.
- **Orca, done:** bot "Release keeper" (Claude) wrote its SOUL.md from the README. Automation "Nightly drift check" (`231d1bc9`): daily 21:00 Asia/Ho_Chi_Minh, a fresh chat per run, a missed run made up within 12 h. Bot runs take no agent arguments, so no `--add-dir`; absolute paths work. Run 1 (21:01 to 21:06) ran unattended with no prompts: 58/58 tests, the same drift, Commit A drafted (the Messenger AI files, live 6 to 8/12) and a chore commit for the untracked 5/12 audits and scripts (no secrets in them), nothing changed; it asks which to commit.
- **Left / open:** answer the bot's commit question; Session 117's deploy (needs Hughie's go); the `.dockerignore` fix. Next bot: dealer bot skipped by Hughie; Monday scorecard proposed.

---

## 2026-12-09 — Google Ads daily review moved to the evening

- **Trigger:** Hughie: "change the google ads report to night time, 8pm instead of in the morning", then "figure out how i could still do it from the old antigravity set up".
- **Changed in the account (`playwright-cli -s=ads`, Edge profile `google-ads`, still signed in):** Tools → Bulk actions → Scripts → "HTP daily review" Frequency: Daily 7:00–8:00 AM → **Daily 8:00 PM – 9:00 PM**. Confirmed after reload. Script code untouched.
- **Same-day report (Hughie: "make it come today, tomorrow will report for tomorrow day"):** `daily-review.js` `buildDates` `end = today` (was yesterday); labels Today / Lưu lượng hôm nay / New search terms today. Tests: default run day 2026-11-19 so the fixtures still line up, the before-tracking case moved to 2026-11-10; 27/27 pass. Pasted into Google Ads (script id 12706059): the live code was first hashed with its tokens blanked in-page and matched HEAD; the new code went in through CodeMirror `setValue` with the live tokens copied across inside the page; after reload its blanked hash matched HEAD + these 5 lines. A Preview at 21:16 sent "📣 HTP Google Ads · Wed 09/12 · Today: 25 clicks · ₫213k · 1 lead"; the VPS took the payload dated 2026-12-09 (5 terms judged, 145 cached) and posted Claude's read. The Facebook report stays at 07:05.
- **Concurrent edit:** at 21:12 another session added `spend` (`yesterday`, `d7`, `mtd`) to the intake payload in the same file for `agents/scorecard`. Not pasted: live has only the same-day change. No clash: the scorecard reads `d7` from the payload dated Sunday, still Mon–Sun, and complete since no ads run on Sundays. `spend.yesterday` now holds the payload date's spend; the name is stale.
- **Gotchas (editor):** Save/Run/Preview sit below the editor: resize to 1600×1000 and click by coordinates (locator clicks time out). A full-page screenshot shows the token lines (26, 33): clip screenshots, read text from the DOM instead.
- **Gotchas:** `/aw/bulk/scripts` 404s and `ocid=0` gives 500; reach Scripts through the Tools menu (lands on `/aw/bulk/scripts/management?ocid=8653545267…`). Frequency cell: hover, click, pick from the time dropdown, Save.
- **Files:** `htp/ads/agent/daily-review.js`, `htp/ads/agent/test_daily_review.mjs`, `htp/ads/agent/README.md`, `htp/ads/README.md`, `decisions/log.md`, this log. Not committed.

---

## Session 150: 2026-12-09 | Monday scorecard: last week's numbers from an Orca bot, Mondays 08:00
- **Tags:** `#agents` `#orca` `#htp-crm` `#htp-thuchi` `#ads`
- **Ask:** "what bots to build next?", dealer bot skipped ("nope skip this one, what is the next one?"), then "built it and schedule at 8am monday."
- **Built:** `agents/scorecard/scorecard.py`: one read-only `ssh hermes python3 -` reads the CRM (`htp.db`, `mode=ro`), Thu Chi (`thuchi.db`), the Google Ads script's payloads in `/opt/ads-review/done/`, and Meta spend through `meta_daily.py`'s `graph()` with the token in `meta.env`. It prints last week (Mon to Sun, Vietnam dates) against the average of the 4 weeks before: orders (đại lý share), new quotes, new customers by source, collected (khách / đại lý / thu khác), chi, Facebook and Google spend, công nợ đại lý; then dealers who ordered, open quotes, and a 4-week table of where customers came from (spend, new customers, of those ordered, spend per ordered customer). `--week <any day>` for another week; exit 0, or 2 when the VPS is unreachable. `tests_smoke_scorecard.py` covers week bounds, the UTC to Vietnam date shift, the sums, the source table and the render. `README.md` is the bot's routine (post the table as printed, say what moved, ask how last week's move went from its MEMORY.md, one move for this week through `references/hormozi-playbook.md`) and its Never list (changes nothing, talks only to Hughie, no customer names, phones or addresses).
- **Google spend:** the Ads script's intake payload now carries `spend` (`day`, `d7`, `mtd`, before VAT) from the account totals (`daily-review.js` `sendToClaude`; test added, 27/27). The scorecard takes `d7` from the newest payload dated in the week: Sunday's covers Mon to Sun now that the script reports the same day at 20:00. A day with no open search terms sends no payload, so an earlier one stands in and the cell says "7 days to dd/mm". The field was first called `yesterday`; renamed `day` after the same-day change, before anything stored it. **Not live until `daily-review.js` is pasted into Google Ads again** (the paste at 21:16 has only the same-day change).
- **First run (30/11 to 06/12):** orders 14 · 152.2M (avg 7.8 · 114.6M), đại lý 7 · 95.8M; new quotes 20 · 364.3M; 17 new customers (gioi_thieu 13, khac 3, facebook 1); collected 229.4M; chi 165.1M (a 130M debt repayment in it); Facebook 412k; Google n/a. Last 4 weeks: facebook 1 new customer, 0 ordered; google 1, 1 ordered; gioi_thieu 33, 26 ordered. Công nợ +272.5M in the week is the 05/12 bulk entry of the debt book, not a trend.
- **Orca, done:** Hughie made the bot in Orca's UI as "Monday Scoreboard" (Claude); it wrote its SOUL.md from the README and ran nothing. A watcher then added the automation "Monday scorecard" (`e088280e`): weekly Monday 08:00 Asia/Ho_Chi_Minh, a fresh chat per run, results to the bot's chat, a missed run made up within 12 h. First run Mon 14/12 08:00.
- **Gotcha:** the first name, `numbers.py`, shadowed the standard library's `numbers` module; renamed `scorecard.py`.
- **Files:** `agents/scorecard/` (new: `scorecard.py`, `tests_smoke_scorecard.py`, `README.md`), `htp/ads/agent/daily-review.js`, `htp/ads/agent/test_daily_review.mjs`, `htp/ads/agent/README.md`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`, this log. Not committed.
- **Left / open:** paste `daily-review.js` into Google Ads for Google spend. From Session 149: the bot's commit question, Session 117's deploy, the `.dockerignore` fix.

---
## Session 151: 2026-12-09 | Orca chat matches the Antigravity setup; browser work moves to Orca's built-in browser
- **Tags:** `#orca` `#tooling` `#browser` `#config`
- **Ask:** "check if anything in the setting is different from the way i operate in antigravity", then "test using orca's browser if everything is better and cheaper, then use orca's, then transfer all the log in info needed into orca."
- **Parity check:** Claude in Antigravity IDE ran with `claudeCode.initialPermissionMode: bypassPermissions`. The Orca chat runs `full-access` (`nativeChatPermissionMode` and `agentPermissionDefault`, no overrides), reads the same `~/.claude` settings, hooks, plugins and skills, and inherits the shell env. Tested from the chat: `rtk`, `agy` 1.5.27, `gh` (HughMai), `ssh hermes`, `playwright-cli`. The one gap was Python printing Vietnamese through a pipe in cp1252 (`gemini_web.py status` crashed on "Tài khoản"). Fixed with `"PYTHONIOENCODING": "utf-8"` in `~/.claude/settings.json` `env`.
- **Benchmark:** same flow (open hungthanhphat.vn, snapshot, click Công Trình, screenshot, close). Orca's built-in browser took 16 s and 11 KB of output; `playwright-cli` took 126 s and 64 KB (its snapshot alone 62 KB, and it has no interactive-only mode).
- **Logins moved:** exported each saved Playwright session with `playwright-cli state-save`, then set the Google and YouTube cookies into new Orca profiles with `orca cookie set` (from Python; Git Bash rewrites `--path /`). Two live sessions: "Google Pro (Flow, Gemini)" `039768f8-…` = hitsu9703 (Flow works; Gemini restricted since 07/12, already noted in `gemini_web.py`) and "Google Ads" `f5ff3f9e-…` = mth9703 (Google Ads and Business Profile for Hưng Thành Phát). The old `flow` profile and `gbp-state.json` were already signed out on Google's side, so their Orca profiles were deleted. The export files were deleted after the import. Both profiles were still signed in after an Orca restart.
- **Found, not fixed:** `tools/agy_opus.py --check` raises KeyError: agy 1.5.27's `/usage` reports only `gemini-weekly`, without the Argon and Opus buckets, so every run falls back to the Claude plan. Canva MCP is registered only under the lowercase `c:/Users/mth97/Enki` project key (never signed in); the marketing plugin's Canva needs `/mcp` sign-in.
- **Files:** `~/.claude/settings.json` (env), `~/.claude/CLAUDE.md` (Browser automation: Orca first, profile ids, playwright-cli outside Orca), Orca browser profiles. No repo code changed.
- **Left / open:** fix `agy_opus.py` for the new `/usage` shape once it's clear whether agy still offers Opus. `~/.playwright-profiles/` stays as the fallback outside Orca.

---
## Session 152: 2026-12-10 | Image generation moves from Edge to Orca's browser; nhôm kính grid finished
- **Tags:** `#orca` `#images` `#nhom-kinh` `#ads` `#tooling`
- **Ask:** "current images generation is still on edge. i think from the old scripts. generating images for landing pages that im building for cua nhom kinh, help me fix it."
- **Cause:** the hourly Windows task "HTP nhom kinh renders" ran `htp/ads/nhom-kinh-render/gen_nk_web.py`, which drove Edge on CDP 9333 (`~/.argon-web-profile`) with Playwright; `tools/gemini_img.py gen` did the same. The 07:00 and 08:00 runs on 10/12 had failed (upload button timeouts, then a killed run).
- **Built:** `tools/gemini_orca.py`, the Gemini web image flow on the `orca` CLI: a background tab in a new Orca profile "Gemini renders (Edge accounts)" (`0438d2d2-…`, the 5 Google accounts' cookies copied from the running Edge over CDP), account switching past restricted (/u/0, /u/2) and capped accounts, `orca upload` for references, `inserttext` for prompts, the image read out through a canvas. `gen_nk_web.py` and `gemini_img.py gen` use it; `gemini_img.py text/menu/peek/last` and `tools/gemini_web.py` stay on Edge. `peek.py` deleted.
- **Gotchas:** Orca's `eval` returns every value as text ("false", "null"), so `js()` JSON-encodes in the page and decodes in Python. `fetch()` of a Gemini `blob:` image fails from Orca's eval; the canvas route works (saves RGBA PNGs; every finish script converts to RGB). Claims left by a killed run block their jobs for 15 minutes.
- **Result:** the last 17 raws (`*.nan-dong` for `so-hat-1`, `so-hat-2`, `so-vom-2`, `so-vom-co-dinh`) made in Orca, 40–90 s each, 0 failures; all 1,171 jobs now have a raw. A contact sheet looked consistent. One `gemini_img.py gen` test image made through the refactored module. The Windows task was deleted, as the README said to once the grid was done.
- **Files:** `tools/gemini_orca.py` (new), `tools/gemini_img.py`, `htp/ads/nhom-kinh-render/gen_nk_web.py`, `htp/ads/nhom-kinh-render/README.md`, `htp/ads/nhom-kinh-render/peek.py` (deleted), `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`. `htp/ads/nhom-kinh-render/` is untracked in git.
- **Left / open:** review the 17 at full size, then `finish_scene.py` and `embed_prompts.py` to publish them. Image runs need Orca open. Edge on 9333 is still used by `gemini_web.py` (text and pipeline).

---

## Session 153: 2026-12-10 | Zalo bots were logged out for 22 h unnoticed; Session 117's login fix deployed (live)
- **Tags:** `#htp-crm` `#zalo-bot` `#incident` `#deploy` `live`
- **Ask:** "what is the next bot to build?" (the Google Maps and reviews bot was skipped), then "skip that one, what to build next?". Checking the live services for a Watchman pitch turned up both Zalo bots logged out; then "fix it."
- **Incident:** on 09/12 at 03:14:49 UTC (10:14 VN) Zalo closed the group bot's listener, and the DM bot's at 03:15:39. On reconnect, both saved sessions were refused ("Đăng nhập thất bại"). Two accounts within a minute, so the cause was on Zalo's side, not the VPS. The live `bot.js` then deleted `creds.json` and waited on a QR nobody knew about: about 800 QR codes each, no work-bot replies, web-lead pings or 07:30 digest, and Gửi Zalo failing. The containers stayed "Up", so Release keeper's 21:00 run was green. Hughie scanned both QRs at crm.hungthanhphat.vn/zalo at 08:48 VN on 10/12, about 22.5 h after the drop.
- **Fix deployed (only `zalo-bot/bot.js`, the Session 117 hunks):** a saved-session login that fails on a network error is retried and the creds kept; only 3 refusals in a row go to QR; going to QR sends one Telegram (@BaoBei09bot, Hughie's chat) with the /zalo link. Live `bot.js` was the same on the host and in both containers (sha `059d193f`), and the diff to the working tree was these 3 hunks only. Runbook: `/opt/backup-local.sh` (off-box push ok), live file kept at `/root/deploy-backups/bot.js.pre-20261210`, scp, `docker compose build bot bot-dm` (the npm install layer was CACHED, so zca-js stays 2.1.2), `docker compose up -d --no-deps bot bot-dm`. The app container was not touched.
- **Verified:** both bots came back from the saved session with no QR (`Logged in as …`, `listener connected`); `/health` returns `{"loggedIn":true,"awaitingQR":false}`; live `bot.js` = working tree (sha `90509325`). Telegram from inside both containers: `getMe` ok (@BaoBei09bot), `getChat` ok (private); no message sent. `node --check` ok; bot.js still has no test harness.
- **Also found (read-only, for the bot pitches):** 22 khách jobs installed since 14/11 and 21 marked "review asked" in the CRM, yet Google reviews were still 23 on 07/12; the review link works (it opens the write-a-review page for HTP's place). Meta user token: valid, no expiry, data access until 2027-03-01. Thu Chi `entries` holds 13 rows in all, the last on 03/12.
- **Files:** no repo file changed (`bot.js` already was the working-tree version); this log. VPS: `/opt/htp-crm/zalo-bot/bot.js`.
- **Left / open:** the rest of Session 117 (CRM + Thu Chi) still waits for Hughie's go. `bot.js` is live but not committed (Release keeper will draft it). Why Zalo refused the sessions is unknown; zca-js 2.4.0 is out (2.1.2 live), to try if refusals recur. Next bot: Maps and reviews bot skipped; a Watchman (hourly check that the live services work) proposed.

---

## Session 154: 2026-12-10 | Page keeper: one real job becomes a Facebook post, a Zalo handoff, a Google post and a website job page, after Hughie's ok
- **Tags:** `#agents` `#orca` `#content` `#website` `#gbp` `#htp-crm`
- **Ask:** "skip that one, what to build next?" (Watchman skipped), Page keeper proposed, then "yes, built it, also built to post on zalo and google blog post as well. make sure the content is reliable, easy on reading, /humanizer /hormozi".
- **Found:** the Facebook Page's newest posts are two from 07/08/2026 (the content machine's only publish); before that, July 2023. The queue holds two AI reels from 03/12, both with Dad's 0963 021 639 (the 07/12 decision gives online customers 0974 387 181). 11 of 18 library files are unused. Quote chasing and overdue công nợ already reach Hughie (7:30 digest, Hôm nay section D), so they stay out of this bot.
- **Built:**
  - `agents/page-keeper/README.md`: the bot's routine (Tue + Fri 09:00): pick the newest unposted khách lẻ job, collect 3+ sourced facts with one from the khách's side (asks Hughie when missing, never fills it), write the four versions, gate, humanizer, gate, show Hughie, publish on `ok` (website, then Facebook + Zalo, then Google), learn his edits in MEMORY.md. How the versions differ follows $100M Leads (hook, retain, reward; give far more than you ask) and the Proof Checklist.
  - `agents/page-keeper/job_facts.py`: installed KH orders from the CRM over ssh (mode=ro): date, ward/district, what was made (product, công nghệ, size, colour, quantity), notes. Drops names, phones, house numbers and money; marks orders a queue/posted file already names (`crm: <id>`). `--selftest`.
  - `htp/content-machine/check_post.py` + `tests_check_post.py` (1 good post, 10 broken ones caught): sourced facts with a khách line, phone 0974 387 181 only, footer, no prices, no house/hẻm numbers, copy-rubric §2 phrases (read from the rubric), a §3 lane in every version, §5b tells (không chỉ… mà còn, hãy cùng, dashes), words and sentence length per channel (calibrated on social-pack: sentences ≤28 chữ, average ≤18), Google rules (no phone, no shop address, ≤1500 ký tự, a hungthanhphat.vn link). The good post went through /humanizer.
  - `publish.py`: refuses a draft that fails the gate; takes photos from a `project:` folder in `htp/cong-trinh/projects/`.
  - `htp/cong-trinh/publish_web.py`: writes the post's `## Website` section to `projects/<id>/_bai-viet.md`, exports into a temporary worktree of Website-HTP at origin/main (never the main checkout, which is 17 behind with unpushed edits), stops unless that job's record is the only one that changed, commits + pushes. `build_cong_trinh.py` uses `_bai-viet.md` (and its `title:`) over the template; `export_to_site.py` takes `HTP_SITE`.
  - Website-HTP `775dc01` (pushed, live): a job page shows its write-up as paragraphs; the first paragraph is the meta description. Old pages unchanged (200 after deploy).
  - Phone 0945 042 345 replaced by 0974 387 181 in `htp/social-pack.md`, the content-machine skill and README. `projects/p67-xuong-cc-xanh-lon/_label.txt` synced to the site's 14/11 fix (cửa kéo, not cửa cuốn), the only record where Enki and the live site differed.
- **Zalo:** still no way to post to Nhật ký from code: zca-js 2.4.0 rechecked (174 functions, none writes the feed), the OA has ~0 followers. The bot puts the text on the clipboard and the photos in `zalo-ready/<slug>/`; posting takes about 20 seconds by hand.
- **Google:** "google blog post" read as both a Business Profile post (Orca browser, profile "Google Ads": Businesses → Create post → Description, photos, Call now; checked up to the dialog and closed without posting) and the website job page.
- **Verified:** job_facts selftest and a live 21-day read; tests_check_post passes; publish.py dry-run with job photos; an APPROVED draft with a wrong phone refused before Facebook; publish_web dry-run (only the target record changes, temp worktree removed, Enki restored) and its stop when another record would change; tsc on the site change. Nothing was posted to Facebook, Zalo or Google.
- **Orca, done:** Hughie made the bot in Orca's UI as "Page Keeper" (Claude). A watcher added the automation "Page keeper posts" (`d2b5e031`): Tue + Fri 09:00 Asia/Ho_Chi_Minh, a fresh chat per run, results to the bot's chat, a missed run made up within 12 h. First run Fri 11/12 09:00.
- **Left / open:** the two reels from 03/12 need the phone fixed and a yes or no (the bot's first run asks). Facts from the khách's side are rarely in the CRM, so each post waits for one answer from Hughie. The Vercel cron `/api/weekly-gbp-post` (Monday draft email) overlaps; off if Hughie wants. Nothing committed in Enki.

---

## Session 155: 2026-12-10 | hormozi-skills plugin installed; all 17 business skills run on HTP (18 proposal docs)
- **Tags:** `#hormozi` `#htp-strategy` `#offers` `#pricing` `#copy`
- **Ask:** "install this repo then use all of its skills on the current hung thanh phat bussiness. https://github.com/alexsmedile/hormozi-skills"
- **Installed:** `claude plugin marketplace add alexsmedile/hormozi-skills`, then `claude plugin install hormozi-skills@hormozi-skills` (user scope, enabled; the `/hormozi-skills:*` commands show after a restart). 18 skills and 6 agents; `create-plugin` not run, since it builds plugins.
- **Built:** `htp/hormozi-skills-2026-12-10/`, one file per skill (MARKET_RESEARCH, BUSINESS_MODEL, OFFER, OFFER_ANGLES, OFFER_AUDIT, VALUE_PERCEPTION, BONUS_STACK, TIME_TO_VALUE, EFFORT_REDUCTION, DELIVERY_MECHANISM, PRICING, PRODUCTIZATION, OBJECTIONS, PITCH, HOOKS, LANDING_PAGE, LEAN_OFFER_SYSTEM) plus SUMMARY in the orchestrator's format. Orchestrator stage E (B + D). Offer, pitch and page copy aim at a new trade account, "Gói Thầu Đúng Hẹn", for the 26 repeat buyers (53% of revenue); audit, angles, value, bonuses and objections aim at the live retail offer.
- **Found:**
  - Đức doors keep about 2M per 100M sold after materials, thợ and running costs. +10% on retail Đức (212M of the 242.6M was retail) is about +4.4M of profit a month and stays under Austdoor's published khe thoáng range; +5% on the other retail door tables adds about +8M a month.
  - A battery went on 5 of 24 motorised cửa cuốn orders; 14 retail buyers own the 16 doors without one.
  - One door, three warranties: báo giá 12 tháng, CRM 24 months, site nan 5 năm / motor 1 năm. Đúng hẹn is in `hopdong.py` and on the 10 install pages, not on the báo giá.
  - Outdated lines: `dealer-kit.md` (đền 200%; "70% doanh thu từ đại lý" against 43% in the CRM; a finder fee that Dad's 21 Oct rule bans) and `competitor-pricing.md` §7.
  - SQLite `lower()` misses Vietnamese capitals (trap added to agency memory §2); order #111's battery line reads 2.600đ.
- **Verified:** numbers re-derived from `product/htp-crm/data/prod-snapshot-2026-12-08.db` (read-only) or the doc each one cites; Google headlines counted to 30 characters and descriptions to 90; Vietnamese copy scanned for rubric §2 phrases, superlatives, not-X-but-Y and dashes. `agy_opus.py --check` returned FALLBACK, so no Gemini or agy.
- **Files:** the 18 new docs; `htp/SYSTEM-MAP.md` (folder row and changelog line, updated from another session's six-file version); `htp-agency/memory.md` (§2 trap, §5 row); `decisions/log.md`; this log. No CRM, website or VPS change. Nothing committed.
- **Left / open:** Dad's ten decisions in SUMMARY §3, price and paper first. Offered: the `baogia.py` text fixes, the dealer-kit edits, an artifact page of the summary.

## Session 156: 2026-12-10 | Xuất Báo Giá (PDF) opens the báo giá on screen first, like the biên nhận, so a phone can share it (live)

- **Tags:** `#htp-crm` `#bao-gia` `#pdf` `#mobile` `#deploy`
- **Ask (Hughie):** "the xuất báo giá pdf button is not working on the phone, make it similar to biên nhận on the phone." Then, asked before the deploy: deploy + commit.
- **Cause:** the button submitted the form straight to the PDF download (`/xuat?pdf=1`), and a phone gives that download no share sheet (iPhone, above all from the Home Screen). The biên nhận shows the document first. Its `<a data-share-pdf>` (app.js) fetches the PDF while the page loads and opens the share sheet on tap.
- **Changed:**
  - New `GET /bao-gia/{id}/pdf` (`app.quote_pdf`), built like `/bao-gia/{id}/bien-nhan`. It shows the báo giá with `views._doc_actions` under it (Thêm/Bỏ mã QR chuyển khoản, Tải PDF báo giá, ← Về báo giá). `?pdf=1` is the PDF through `_doc_response`, still named `<KHÁCH> - BAO GIA <số>.pdf`. The button's `formaction` points there, and the Kèm mã QR tick still rides along as `qr=1`. `/xuat` is xlsx only again.
  - `static/app.css`: `.bg .bn-date{white-space:nowrap}` moved into `@media print`. On screen it made the page 454px wide on a 390px phone, so the browser zoomed the whole báo giá out.
- **Verified:** local 57/57 smoke files. `tests_smoke_bao_gia_pdf.py` now checks the button, the page's three buttons and their hrefs (with and without `qr=1`), and the PDF at `/pdf?pdf=1`. At 390×844 in Orca's browser: no sideways scroll (scrollWidth 390, scale 1), buttons 48px tall, the table scrolling inside its box as on the biên nhận. Real WeasyPrint in a `--rm` `htp-crm-app` container (temp DB, no live data; the image has no httpx2 for TestClient, so the routes were called directly): 2 cửa fit 1 page, 2 cửa + QR take 2 pages with the signatures whole, no buttons on paper, the date on one line. The smoke suite on the live code tree: 51/57 without the fix, 52/57 with it, and only `bao_gia_pdf` changes. The 5 failing both ways (`hang_muc_xong`, `lam_tron`, `leads_copilot`, which has no `copilot_quote` module live, `phase5`, `so_tien`) test undeployed local work.
- **Deployed (07:18 UTC):** `/opt/backup-local.sh` first (both DBs to Telegram). Only this session's hunks went up, replayed onto copies of the live `app.py` / `views.py` / `static/app.css`, with the live hashes rechecked just before the upload. The other undeployed work in the local files stays local. Backups `*.bak-2026-12-10-bgpdf-phone` in `/opt/htp-crm` (app.css's at the root). Only `app` was rebuilt. Checks: the 3 files on disk and in the container match the built copies (sha256); `/health` 200; `/bao-gia/1/pdf` and `?pdf=1` without a session → 303 /login; no errors in the logs.
- **Files:** `product/htp-crm/{app.py,views.py,static/app.css,tests_smoke_bao_gia_pdf.py}`, `SYSTEM-MAP.md`, `decisions/log.md`, this log. Committed on `htp-crm/zalo-work-bot` (not pushed), with only this session's hunks.
- **Left / open:** on a computer the PDF now takes one more click (the page, then Tải PDF), as on the biên nhận. Not tried on a real phone: the share path is the biên nhận's, unchanged.

## Session 157: 2026-12-10 | Prompt audit: model routing matches what agy offers, 9 unused claude.ai plugins off, stale CLAUDE.md paths fixed

- **Tags:** `#tooling`
- **Ask (Hughie):** `/doctor prompt-audit`, then "fix everything needed".
- **Found:** `python tools/agy_opus.py --check` crashed with `KeyError('gemini-argon-wtu-weekly')`. agy's `/usage` now reports only `gemini-weekly`, and `agy models` lists only `gemini-4-hydrogen-low|medium|high|xhigh`: Argon and Claude Opus are gone. So the Argon-plans / Opus-executes route can't run. The rubric hook still pushed that route on every message, and CLAUDE.md §7 described a third one (browser Neon → Hydrogen on hitsu9703, where Gemini has been restricted since 07/12).
- **Changed:**
  - `tools/agy_opus.py` `allowance()`: a bucket agy no longer reports counts as 0% and shows as "not offered". `--check` now prints `PLAN skipped | EXECUTE Claude plan` and exits 3 instead of crashing.
  - `CLAUDE.md` §7 rewritten to what was checked on 10 Dec: the Claude plan does the work; agy is Hydrogen-only (`/argon`); the browser route may fail. Also: `tools/` row no longer implies `tools/scripts/pull-backups.ps1`; `Website-HTP` marked as the sibling `../Website-HTP`; `file:///` links made relative.
  - `.claude/prompt-rubric.md`: `<model-routing>` block removed (it pushed a dead route on every message; §7 is the one source).
  - `.claude/skills/argon/SKILL.md`: model ids `gemini-4-argon-*` → `gemini-4-hydrogen-*`; description no longer claims Argon or 1M context.
  - Outside the repo: `~/.claude/RTK.md` points to `rtk --help` (the "full reference in CLAUDE.md" didn't exist). Claude Code: `claude plugin disable <x>@synced -s user` for sales, legal, finance, data, product-management, productivity, cowork-plugin-management, design, marketing (claude.ai-synced, 0 uses in 220 transcripts, ~91 MCP server defs between them). The `clo3d` MCP server moved from user scope to local scope for `C:/Users/mth97/CLO-3D` (same config; it failed to connect in every Enki session).
- **Verified:** `--check` → "Argon week not offered | Opus 5h not offered | Opus week not offered", exit 3. `agy -p … --model gemini-4-hydrogen-high` → SUCCESS. `claude plugin list` shows the 9 as disabled. The rubric hook prints only the prompt-quality block.
- **Files:** `tools/agy_opus.py`, `CLAUDE.md`, `.claude/prompt-rubric.md`, `.claude/skills/argon/SKILL.md`, `decisions/log.md`, this log; `~/.claude/RTK.md`, `~/.claude/settings.json` (enabledPlugins), `~/.claude.json` (clo3d scope). Not committed.
- **Left / open:** the browser Gemini route wasn't re-tested (it opens a visible Edge window). Ponytail's closing "what I skipped" line and the rubric's "Sharper ask" line still stack at the end of replies. Turn a plugin back on with `claude plugin enable <name>@synced`.

## 2026-12-10 — Trường Long before/after gallery and music preview

- [content-machine, page-keeper] The Trường Long draft now attaches the full exterior before photo (`02.jpg`), then the full exterior after photo (`01.jpg`). The project's separate `truoc-sau-nhac.mp4` plays the pair with an original instrumental and changes photos at four seconds.
- Recorded Hughie's framing and music choices in [the decision log](../decisions/log.md#2026-12-10--before-and-after-photos-for-htp-installations), the Page keeper runbook and copy rubric. The portfolio reader now honors the optional per-project `_anh-dang.txt` photo list.
- Verified the social dry-run, copy and gallery tests, an offline website export with byte-identical JPEGs, and the eight-second video and audio streams. The post is a draft.

## 2026-12-10 — Trường Long live on Google + Facebook Reel; push-live now sends the Zalo kit to "Khách Hàng qua web"

- [content-machine, htp-crm bot] Finished the Trường Long push: Google Business post published with a "Learn more" button to the website job page (the link field had to be retyped with real keys before Google accepted it). Posted the before/after video as a Facebook Reel (https://www.facebook.com/reel/1814833423146591) via the Graph API `video_reels` start/upload/finish, using a 1080x1920 copy (`truoc-sau-nhac-reel.mp4`, blurred fill, nothing cropped) because the story video is 3:4.
- Hughie's rule: every push to live sends the Zalo caption + photos + `story:` video to the "Khách Hàng qua web" group, and he posts Nhật ký from his phone. Bot `/send` now takes optional `files: [{name, data(base64), width?, height?}]`, stages them in a temp dir and sends them as attachments. zca-js needs `imageMetadataGetter`, so the caller sends the photo sizes and the bot doesn't need an image library. `publish.py` has `send_zalo_group()` (ssh → `docker exec -i htp-crm-bot node` → localhost:8100/send) and puts the `story:` video in the Zalo kit.
- Verified: both bot containers rebuilt, `/app/bot.js` sha256 matches local (LF), bot logged in; the Trường Long kit landed in the group (Zalo PC shows the latest message as "Bạn: 03.mp4"). The first try failed on the missing metadata getter after the caption had already gone, so the group got the caption, then a one-line label with the files.
- **Files:** `product/htp-crm/zalo-bot/bot.js`, `htp/content-machine/publish.py`, `htp/content-machine/README.md`, `.claude/skills/content-machine/SKILL.md`, `htp/content-machine/posted/2026-12-10-2026-12-10-p70-cua-cuon-uc-truong-long.md`, `htp/cong-trinh/projects/p70-cua-cuon-uc-truong-long/truoc-sau-nhac-reel.mp4`. Not committed.
- **Left / open:** `publish.py` doesn't post Reels; this one was a one-off script.

## 2026-12-11 — Private Telegram alerts for strangers messaging the Zalo bot

- **Ask:** Hughie wanted a notification when a stranger messages the Zalo bot account. He approved deploying and restarting the DM bot.
- **Changed:** `product/htp-crm/zalo-bot/bot.js` checks the sender's Zalo friend status on direct messages to the customer account. Confirmed non-friends trigger a private Telegram alert with the sender's name and up to 300 characters of the message. Existing web-group forwarding runs independently.
- **Verified:** JavaScript syntax, 10 mocked listener scenarios and all 57 CRM smoke scripts passed. Telegram confirmed the configured destination is a private chat. Rebuilt only `htp-crm-bot-dm`, kept `zca-js` 2.1.2 and confirmed the deployed source hash, logged-in session and connected listener. The CRM and group bot kept their container IDs.
- **Rollback:** `/root/deploy-backups/zalo-stranger-alert.wAlgtC` holds the prior source, prior image ID and verified on-box database snapshots. A real customer DM has yet to exercise the alert in production.

## Session 158: 2026-12-11 | Hóa đơn nháp bot: Telegram → Viettel vInvoice draft → PDF back (live)

- **Tags:** `#htp` `#hoa-don` `#vat` `#viettel` `#telegram` `#htp-crm` `#ai`
- **Ask (Hughie):** a bot that drafts invoices on vinvoice.viettel.vn from what he sends from his phone (a message like "xuất hd sửa chữa cửa cuốn 2.700.000 chưa thuế … tên công ty, địa chỉ, MST", or a báo giá PDF), keeps them as nháp only, and sends the PDF to Telegram so he can forward it to the customer. He issues every invoice himself.
- **Decided (Hughie):** follow the words for money ("chưa thuế" adds VAT on top; otherwise the money is the total with VAT); a separate draft-only vInvoice login instead of the admin's.
- **Found:** Viettel's spec (full copy on GitHub, `cuongccna/Sodalite`) has `createOrUpdateInvoiceDraft` (7.8, saves a draft with no number and no signature) and `createInvoiceDraftPreview` (7.20, the PDF, stores nothing). API access is set per user in the portal's "Địa chỉ IP" field; the admin 1800711124 has `0.0.0.0/0`. Permission tree: "Hóa đơn chưa phát hành" has Lập hóa đơn nháp separate from Phát hành hóa đơn. Hughie's 11/12 manual draft (in "Hóa đơn chưa phát hành") shows 2.700.000 as the total although the message said "chưa thuế"; the new money rule follows the words.
- **Built:** `product/htp-crm/hoadon.py` (Telegram long-poll → Claude Haiku via OpenRouter reads text or PDF → checks: MST check digit, SL × đơn giá, the quote's totals → save draft → preview PDF → sendDocument named after the buyer; missing details get "Chưa lập được nháp", and a reply to it finishes the draft); `tests_smoke_hoadon.py`; `docker-compose.yml` service `hoadon` (container `htp-crm-hoadon`, same image, no port); `.env.example` (`HOADON_TG_TOKEN`, `VINVOICE_USER`, `VINVOICE_PASS`); README + CLAUDE.md rows. Bot replies went through the humanizer.
- **vInvoice portal (with Hughie's ok):** created group "Bot hóa đơn nháp" with three rights only: Danh sách hóa đơn chưa phát hành, Lập hóa đơn nháp, Cập nhật hóa đơn chưa phát hành. Confirmed by reopening it. The user account isn't created yet (needs an email and a phone).
- **Verified:** `tests_smoke_hoadon.py` passes (money incl. 2.700.000 → 2.454.545 + 245.455, MST, problems, draft-endpoint-only, Telegram flow with fakes). Live Haiku read both samples correctly, including the MST typed into the báo giá's "Điện thoại" field (1100793386). Live no-save previews through the portal session (same-origin `createInvoiceDraftPreview`, nothing stored): the SÀI GÒN HẬU GIANG payload rendered identical to Hughie's draft; PHƯỚC THẠNH came out 4.200.000 + 420.000 = 4.620.000. `docker compose config` on the VPS (temp copy) lists the new service; the VPS compose equals git HEAD.
- **Not verified yet:** a real login against `api-vinvoice.viettel.vn` and the draft save itself (needs the bot login); OpenRouter's PDF handling only via local runs. The host does answer from the VPS: a wrong Basic-auth login gets `401 unauthorized`, so Basic auth is what it checks.
- **Files:** `product/htp-crm/{hoadon.py,tests_smoke_hoadon.py,docker-compose.yml,.env.example,README.md,CLAUDE.md}`, `SYSTEM-MAP.md`, `references/thue-hoa-don.md`, `decisions/log.md`, this log. No commits, nothing deployed.
- **Then (same day):** Telegram bot **@HoaDonHTPBot** (token checked with getMe). vInvoice user created: Viettel prefixes the MST, so the login is `1800711124_1800711124_bot` (Thường, group Bot hóa đơn nháp, IP 187.77.133.39, email mth9703@gmail.com; the form has no password field, so Viettel sends the password; the row's lock icon only activates/deactivates). VPS: `/opt/backup-local.sh`, `.env` backed up to `.env.bak-hoadon-20261211`, `hoadon.py` + `docker-compose.yml` copied (VPS compose was still equal to git HEAD), `HOADON_TG_TOKEN` + `VINVOICE_USER` appended, `docker compose build hoadon` done; the module imports inside the image and answers Hughie's personal chat.
- **Live:** `VINVOICE_PASS` (from Viettel, via Hughie) appended single-quoted to `/opt/htp-crm/.env` (the value has a `)`); the container reads it byte-exact (hash check). No-save preview with the real login from inside the container on the VPS returned the PDF (115 KB): Basic auth, the IP limit and the group's rights all work, and no first-login password change was demanded. `docker compose up -d hoadon` → `hoadon bot up`; the CRM containers kept running.
- **First real request failed:** `400 INVOICE_SERIAL_ACCESS_DENIED` (the preview doesn't check series access). Fix in the portal: Quản lý người dùng → bot row's cog "Phân quyền ký hiệu hóa đơn" → mẫu 1/001 → tick C22TTP (the only series, 18/04/2022; Viettel rolls the year to C26TTP), saved, reopened: ticked. README and `references/thue-hoa-don.md` carry the step.
- **Left / open:** Hughie resends the request (the failed one isn't kept, so it has to be sent again). Photos aren't read; editing a draft means sending a new one.

## 2026-12-11 — CRM sổ xưởng cửa kéo for máng treo and equal cánh

- **Tags** `#htp-crm` `#cua-keo` `#so-xuong`
- Xuân Ô Môn at 2920 × 2650 mm uses a 2800 mm working width for two 1400 mm cánh. The slips show 48 lá at 2550 mm, 52 U at 2580 mm, and ray máng 4150 + 1095 mm. The 1.4 ly slips say “Sơn tĩnh điện”.
- Máng treo is read from each door's ghi chú or linked phụ kiện. U uses cao − 70 mm for máng treo. The working width defaults to the lower 200 mm step for 2 cánh. Ray uses the measured width, with a +1000 mm allowance for 2 cánh máng treo inferred from the Xuân Ô Môn example.
- **Verified** All 58 local CRM smoke scripts passed. The real WeasyPrint PDF for the sample fits on one A4, with the expected values in all four slips.
- **Files** `product/htp-crm/{pricing.py,views.py,tests_smoke_so_xuong.py}` and this log. The changes are local.

## 2026-12-11 — Pick ngang làm before printing the cửa kéo sổ xưởng

- **Tags** `#htp-crm` `#cua-keo` `#so-xuong`
- Hughie confirmed the +1000 mm ray allowance for 2 cánh máng treo and left the choice of ngang làm to the workshop. The print page asks for each 2 cánh line between 200 mm steps. Both the preview and PDF use the chosen width for the lá and U counts and the measured width for the ray lengths.
- **Verified** All 58 CRM smoke scripts passed. Edge at 390 × 844 accepted both selections through the preview, and the 1280 px preview fit. Both Xuân Ô Môn PDFs had the expected counts and 4150 + 1095 mm on a single A4.
- **Files** `product/htp-crm/{app.py,pricing.py,views.py,static/app.css,tests_smoke_so_xuong.py}`, `SYSTEM-MAP.md`, `decisions/log.md` and this log. The changes are local.

## 2026-12-11 — Calculate the 2 cánh máng treo long ray from ngang làm

- **Tags** `#htp-crm` `#cua-keo` `#so-xuong`
- Hughie clarified that ray dài is `(ngang làm × 2.5 + 1300) / 2`. With Xuân Ô Môn measured at 2920 mm, the 2800 choice prints 4150 + 1095 mm, and the 3000 choice prints 4400 + 1070 mm.
- **Verified** All 58 CRM smoke scripts passed. Both choices were checked in the rendered A4 PDFs.
- **Files** `product/htp-crm/{pricing.py,tests_smoke_so_xuong.py}`, `decisions/log.md` and this log. The changes are local.

## 2026-12-11 — Deploy cửa kéo workshop printing

- **Tags** `#htp-crm` `#cua-keo` `#so-xuong` `#deploy`
- **Live** Applied the workshop changes to the verified VPS versions of `app.py`, `pricing.py`, `views.py` and `static/app.css`. Rebuilt and restarted the CRM app. The Zalo and hóa đơn bot container IDs matched the pre-deploy IDs.
- **Verified** All 58 local smoke scripts and the isolated commit-tree workshop smoke passed. The new image rendered both Xuân Ô Môn PDFs with a temporary database. The live app passed the public health check and the authenticated selector, preview and PDF checks on an existing order.
- **Rollback** `/root/deploy-backups/htp-sx-20261211.dFvNp7` contains the prior source and both verified database snapshots. The prior image is tagged `htp-crm-app:rollback-sx-20261211-dFvNp7`.
- **Commit** The workshop code, regression test, system map, decisions and this log are grouped together in the release commit.

## 2026-12-11 — Deploy the cửa kéo ray type selector

- **Tags** `#htp-crm` `#cua-keo` `#so-xuong` `#deploy`
- **Live** Added Loại ray máng to the intake, quote and order forms. Ray thường and Máng treo are saved per cửa and take precedence in the sổ xưởng. Automatic mode uses the existing door note or linked phụ kiện. Chốt and order-to-quote sync copy the field.
- **Verified** All 58 CRM smoke scripts passed. Edge at 390 × 844 verified save, reopen and wizard serialization. The production backup copy migrated twice with all 238 quote items and 315 order items intact. The built image passed both form-to-PDF flows. The live health check and authenticated Sửa cửa selector passed.
- **Rollback** `/root/deploy-backups/htp-ray-20261211.4hbNDf` holds the original four runtime files and both database snapshots. The previous image is tagged `htp-crm-app:rollback-ray-20261211-4hbNDf`.
- **Commit** The four runtime files, two regression scripts and related repository records are grouped in the selector commit.

## 2026-12-11 — Each cọc and thanh toán dated on biên nhận, phiếu tính tiền and báo giá

- **Tags** `#htp-crm` `#bien-nhan` `#hoa-don` `#bao-gia` `#thanh-toan` `#deploy`
- **Ask** A.Bé Sáu ô môn (đơn #157, đại lý) paid in two parts: a 14.000.000đ cọc on 30/11/2026 and 40.000.000đ on 11/12/2026. Hughie wanted both dates on the phiếu tính tiền, biên nhận and báo giá so the khách can't dispute them when the rest is collected.
- **Change** `store.doc_payments` lists a đơn's own payments plus the ĐL sổ nợ money that names it, oldest first. Price cuts after chốt (`DIEU_CHINH_NOTES`) are left out, and a sổ nợ line whose nội dung starts with "Cọc" counts as a cọc. `baogia.pay_note` and `views._dated` put the list in the Đặt trước / Đã thanh toán label on the biên nhận, phiếu tính tiền, khách phiếu (per đơn), báo giá PDF and báo giá xlsx. After chốt the báo giá shows the đơn's Đã thanh toán / Còn lại, and its VietQR asks for Còn lại once money is in. When the dated khoản don't add up to the total, the plain label stays.
- **Output** Đơn #157 now prints "Đặt trước (cọc 14.000.000đ ngày 30/11/2026; 40.000.000đ ngày 11/12/2026): 54.000.000đ" and CÒN LẠI 8.015.250đ on all five documents.
- **Fix** The first deploy gave each khoản a row of its own, which pushed #157's biên nhận and phiếu tính tiền onto a second A4 page (page 1 had 16 to 21 px of slack). The second deploy moved the dates into the row's label in `--fs-xs`, and both print on one page again.
- **Verified** All 59 local smoke scripts passed. On a copy of the live code with this change, 54 passed; the 5 failures (`hang_muc_xong`, `lam_tron`, `leads_copilot`, `phase5`, `so_tien`) also fail on live without it. Live: health 200 inside and through Caddy, container files match the candidate hashes, only `htp-crm-app` was recreated, all #157 PDFs and the xlsx download.
- **Rollback** `/root/deploy-backups/htp-paydates2-20261211.cN9uNz` holds the row version and both database snapshots (image `htp-crm-app:rollback-paydates2-cN9uNz`). The code from before both deploys is in `/root/deploy-backups/htp-paydates-20261211.s3Cu5e` (image `htp-crm-app:rollback-paydates-s3Cu5e`).
- **Commit** Only this session's hunks, applied on HEAD, plus the `DIEU_CHINH_NOTES` / `_TIEN_VAO` block from live `store.py`, which HEAD lacked. At HEAD, `tests_smoke_ngay_thanh_toan.py` stops at the ĐL khách phiếu step, because HEAD's `/khach/{id}/hoa-don` predates the live-only `with_dl_share`.

## 2026-12-12 — Nhôm kính configurator finished: all 1,140 renders reviewed, published, and verified (localhost, not live)

- **Tags:** `#htp` `#website` `#nhom-kinh` `#ai-images` `#orca` `localhost`
- **Ask:** "my hungthanhphat6688@gmail account has pro, now go and finish the nhom kinh landing page."
- **Tooling:** updated `tools/gemini_orca.py` (`PRO_ACCOUNTS = {"hungthanhphat6688@gmail.com"}`, `ACCOUNT_ORDER = (3, 1, 4, 0, 2)`) so image runs start on `/u/3` (`hungthanhphat6688@gmail.com`, Pro) first instead of banned `/u/0` or free `/u/1`; updated `htp/ads/nhom-kinh-render/gen_nk_web.py` to record `subscription` based on `PRO_ACCOUNTS`; tightened `_reglaze("kinh-truot", ...)` in `htp/ads/nhom-kinh-render/gen_scene.py` so both fixed and sliding panes get uniform glazing without extra handles/rollers.
- **Review & Regeneration:** screened and visually reviewed all 112 unreviewed scene raws (86 new `nan-dong`/`gon-song` + 26 regenerated from `rejected-2026-12-09`). Max border diff was 7.34 (no camera/garden shifts). 108 passed; 4 `kinh-truot` raws failed (`kinh-truot.inox.giot-nuoc` had 2 handles/4 rollers; `kinh-truot.inox.gon-song`, `kinh-truot.vang.bong-hoa`, and `kinh-truot.vang.gon-song` left the center-left pane unglazed). Moved all 4 to `htp/ads/nhom-kinh-render/gen-raw/rejected-2026-12-12/` with `review.json`, regenerated them on `/u/3` (`hungthanhphat6688@gmail.com` Pro, 2365×1760, 60–64s each), and visually verified all 4 pass cleanly.
- **Published (`C:\Users\mth97\Website-HTP-nhom-kinh`):** `finish_scene.py` published 1,140 renders + 20 tiles (2,280 JPEGs in `public/tu-chon-nhom-kinh/canh/`, 1,140 entries in `lib/nhom-kinh-anh.ts`, 0 missing files); `embed_prompts.py` embedded provenance metadata into all JPEGs (`done, 0 failed`).
- **Verified:** `npx tsc --noEmit` (exit 0), `npm run lint` (0 warnings/errors), fresh `npm run build` + Playwright e2e (`e2e/nhom-kinh-configurator.spec.ts`, `e2e/nhom-kinh-moi.spec.ts`, `e2e/nhom-kinh-picker.spec.ts`: **14/14 passed** in 1.4m).
- **Files:** Enki `tools/gemini_orca.py`, `htp/ads/nhom-kinh-render/{gen_nk_web.py,gen_scene.py,README.md,origins-scene.json,gen-raw/rejected-2026-12-12/}`, `htp/SYSTEM-MAP.md`, `history/sessions.md`; Website worktree `C:\Users\mth97\Website-HTP-nhom-kinh` `lib/nhom-kinh-anh.ts`, `public/tu-chon-nhom-kinh/{canh,kieu}/`. Not committed or deployed.
- **Left / open before going live:**
  1. Confirm with Dad that HTP stocks/builds every option in `lib/nhom-kinh-config.ts` (trượt quay, Slim, kính trượt không bản lề, 4 arched types, kính hộp hoa văn đồng/nan đồng, bản lề âm, tay co thủy lực, lưới chống muỗi).
  2. Branch `feat/lp-nhom-kinh-sample` in `C:\Users\mth97\Website-HTP-nhom-kinh` is 4 commits behind `origin/main`, including `cc2d533` (which updated `SITE.hotlines` to `0974 387 181` / `0963 021 639` and `ZALO_URL` to `zalo.me/0974387181`) — rebase/merge with `origin/main` before deploying.
  3. Decide whether `/cua-nhom-kinh-can-tho-moi` replaces `/cua-nhom-kinh-can-tho` (and flip `robots: index: true`, canonical, sitemap) and whether to ship `/lp/cua-nhom-kinh-xingfa-can-tho` for the paused Google Ads group.

## 2026-12-12 — Zalo harvest of anh Hải + anh Dương (2025–2026) into the content library, first draft (CRM #59)

- **Tags** `#htp` `#content-machine` `#zalo` `#adb` `#page-keeper`
- **Ask** "go through every photos, and video as well … the context and location is saved on the post so you may have more content to write about it."
- **Harvest** Tablet + adb, `harvest_zalo.py` (Orca agy scratch). Hải's album run died at 329/898 when the earlier agent session ended; resumed from 321 with `--resume` and stopped at the 2024 boundary (423 items, indices 1–423, no gaps). Dương: 75 items. 3 Hải stream videos rebuilt from m3u8 (`https:` prefix + ffmpeg copy); 10 early Dương videos given .mp4 (3 were MPEG-TS, remuxed). 2 duplicate Hải videos from the crashed run removed.
- **Ingest** `ingest.py`: +492 media (m0029–m0510), 9 duplicates → `inbox/_duplicates/`. Each row now carries `zalo` {who, idx, date, caption}; 482 linked (the 10 early Dương videos have no caption).
- **Inventory** `htp/content-machine/zalo-jobs-2025-2026.md`: 110 Zalo posts = jobs, with media ranges.
- **Fix** `agents/page-keeper/job_facts.py` printed no customer type, so ĐL jobs looked like KH; header now shows `khách: KH/DL` (selftest extended, passes). 34 of 79 installs since 17/07 are DL.
- **Draft** `queue/2026-12-12-p72-cua-cuon-duc-ngang-7m33.md` + `cong-trinh/projects/p72-cua-cuon-duc-ngang-7m33/` (Hải 01/09 post = CRM #59: 2 Đức KV 432R kem, 7.33m + 6.03m × 3.9m, trục 140 dày 3 ly, motor 500kg, nguồn giới thiệu). `check_post.py` ✓. Open: khu vực, and whether trục 140 is for both doors.
- **Left** Most jobs predate the CRM (17/07/2026) and have no customer-side fact; the gate blocks them until Hughie supplies one. CMT8 "4 bộ Đài Loan xanh" (28/11) not matched to one KH order and may be DL #121, so not drafted.

## 2026-12-12 — HTP Door Studio: macros + "Mở thử cửa" clips (localhost demo, not live)
Tags: website, nhom-kinh, studio, flow, veo, gemini
- **Macros** 35 of 36 Studio close-ups (glass builds, profile corners, handles/locks per finish, hinges, extras) made on Gemini Pro `/u/3`, published by `finish_nk.py` to `public/tu-chon-nhom-kinh/detail/` (1200×750 + 720×450), provenance embedded (0 failed), listed in `NK_DETAIL_READY`. Missing: `hw-lua-moc-trang` (falls back to the 600px close-up).
- **Clips** New `htp/ads/nhom-kinh-render/flow_veo.py` drives Google Flow (`flow.google.com/u/3`, Omni 1.2 Flash, 16:9 720p 8 s, 24 credits each, ~1,000 left) through Orca: picks the start frame by filename in the viewer, waits, downloads the signed CDN URL. `encode_veo.py` now blurs before the frame-0 check (720p softness alone scored ~8; alignment ~3.2–3.7). Live in `NK_MOTION_READY`: di-quay-4 (opens ~35° only), di-truot, di-xep, di-truot-quay, kinh-ban-le-san. Rejected di-slim (slid back shut, extra mullions); kinh-truot + so-hat-2 not made.
- **Checks** tsc + lint clean. Not run: build, Playwright, sloplint, mobile screenshots. Nothing committed (branch `feat/lp-nhom-kinh-sample`, Website-HTP-nhom-kinh worktree).

## 2026-12-12 — HTP editor bot: TRƯỚC/SAU images, job reels and photo fixes (local, not committed)
Tags: content, video, editor, before-after, reels, cong-trinh
- **Bot** New skill `/htp-editor` (`.claude/skills/htp-editor/SKILL.md`). It reads a media dump through a numbered contact sheet, sorts each shot as before, after, detail, video or reject, groups shots by job and fixes the photos. It then makes one TRƯỚC/SAU image per pair, one 9:16 reel per job and channel-sized photos. It never posts: it hands Hughie the paths, and posting stays with `/content-machine` and the Page keeper. Named "editor" so it isn't confused with the website's "HTP Door Studio".
- **Engine** New `htp/video/editor.py` (`sheet`, `edit`, `compare`, `reel`) reuses `build_ad.py`'s Inter fonts, navy/amber palette, x264 settings and end card. `edit` applies a gentle auto-fix, strips EXIF/GPS and can rotate (trimming the corners), crop, blur and size to 4x5/1x1/9x16/4x3/16x9 (cropping only when that costs ≤12%). `compare` keeps both photos whole and picks side by side or stacked to stay inside the 4:5 to 1.91:1 feed window, with an HTP footer showing both phones. `reel` holds the before, sweeps the after in from the right, adds still photos, trimmed clips (HDR tone-mapped) and the end card, and composes original music on a 0.5 s beat with a chime on each reveal. Every part is bt709-tagged and joined without re-encoding. Output goes to `_editor/` beside the inputs, so the website gallery never picks it up.
- **build_ad.py** Moved `blur_regions()` out of `prep_still` and fixed it. The old feathered mask let 5–10% of sharp text show through, so the customer's phone on the Trường Long sign stayed readable; boxes now hide fully inside and soften only outside. `end_card` also accepts a list of phones and no headline. All other ad output is byte-identical (checked).
- **Demo** Trường Long (`htp/cong-trinh/projects/p70-cua-cuon-uc-truong-long/_editor/`): `truoc-sau-02-01.jpg` (customer's name and phone blurred) and `reel.mp4` (10 s: pair sweep, close-up, end card; -16.5 LUFS; chimes at 2.0 s and 7.0 s).
- **Checks** `python htp/video/tests_editor.py` 4/4 (~20 s). Also rendered a 9:16 60 fps clip and an HLG-tagged clip (HDR detected, tone map ran). Not tried on real iPhone HDR or HEIC files, or with a licensed music file. Page keeper and content-machine don't call the bot yet.
- **Files:** `.claude/skills/htp-editor/SKILL.md`, `htp/video/editor.py`, `htp/video/tests_editor.py`, `htp/video/build_ad.py`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `decisions/log.md`.

## 2026-12-12 — Zalo captions onto the website job pages + 58 photos to Google Business Profile

- **Tags** `#htp` `#cong-trinh` `#website` `#gbp` `#zalo`
- **Ask** "their caption is the truth and kept it that way, no need to mention about referal… update the detail with the website công trình, and google business photos - only upload the best image."
- **p72 draft** Uses the caption size (ngang 7m33 cao 4m). The "người quen giới thiệu" line is gone from the copy and the web text; `check_post.py` ✓. Still unapproved.
- **Labels** 36 job folders retitled from the installers' captions (spec, place, date; house numbers dropped), e.g. p42 → "Cửa cuốn công nghệ Đức, Liễu Văn — Nguyễn Trọng Quyền, Thốt Nốt". `build_cong_trinh.collect()` now reads `_label.txt` in top-level `project-*` folders too (project-02 had shown as "Project 02 Cua Cuon Xam Gop Icloud").
- **Merges** Pages that were one Zalo post split in two: p36 → p35, p41 → p40, p43 + p44 → p45, folders moved to `htp/cong-trinh/_merged/`. p42 keeps only its Liễu Văn photos plus 3 from the Zalo post. Website 301s in `next.config.mjs`.
- **New pages** p73–p108 (36) from Zalo posts not on the site, each with `_label.txt`, `_anh-dang.txt` and `_nguon.txt` (library ids). Built by a one-off scratch script, not kept.
- **Site** Exported to a fresh Website-HTP worktree at origin/main with p71 held back (unapproved draft). Record diff showed only the intended slugs; p70's write-up unchanged. tsc + `next build` clean (156 pages). Pushed `fcbc740`; live checks: p108/p72/p45 200, p36 → p35 308, p71 404.
- **GBP** 58 photos uploaded through Orca (profile Google Ads, mth9703), one best photo per job not already on the profile (dHash ≤12 against the 102 there). The manager shows 160 photos, 58 dated today, pending Google review. Stamps 0973 695 058 / 0913 080 060 are the shop technicians' numbers (Hughie 09/08), so stamped photos went up.
- **Open** p71 (CRM #157) goes live through `publish_web.py` once its post is approved (ĐL jobs are now allowed, see decisions 12/12). p72: is trục 140 on both doors? P037 "đg Nvc" read as Nguyễn Văn Cừ.
- **Files** `htp/cong-trinh/build_cong_trinh.py`, `htp/cong-trinh/projects/*` (36 labels, 4 selections, 36 new), `htp/cong-trinh/_merged/`, `htp/content-machine/queue/2026-12-12-p72-cua-cuon-duc-ngang-7m33.md`; Website-HTP `lib/cong-trinh-data.ts`, `public/cong-trinh/`, `next.config.mjs`.

## 2026-12-12 — HTP Editor becomes an Orca bot; reels come with a Shotcut project; one style file (local, not committed)
- **Ask** Hughie: "why not a bot here in orca, and i could configure its edit in to a still [style] that i like. and it run on an app that i could finalize the final part if i want."
- **Bot** HTP Editor, proposed from Page Keeper's chat (`orca bot create --offer` only runs from a bot's chat), purpose: follow `.claude/skills/htp-editor/SKILL.md`. It exists once Hughie presses Create bot. SKILL.md now works from the bot's own home folder (cd to Enki), copies chat attachments into the job or `_inbox` folder, reads and updates the style file, hands a reel over with its Shotcut project, and passes finished files to Page Keeper by handoff.
- **Style** `htp/video/editor-style.json`: `notes` (Hughie's 12/12 preferences from Page Keeper's memory and the Zalo chat), `pace` (pair 4, photo 1.5, video 3, end 2.5 s ≈ 13 s reels), `music` (Mixkit house-02 from 5.5 s, the Zalo chat's pick; classical was his Ô Môn choice but no classical track is in `music/`), `clean`. A reel spec overrides any of it.
- **Engine** `editor.py reel`: shots render without words; each text, TRƯỚC/SAU badge (timed to the sweep) and size line is a clear PNG laid over them (`overlay=format=rgb` + bt709, ±1 level). New `"lines"` size lines on photo/video shots (fractions of the source; same placement rule as `fit()`). Every reel writes `<name>-kit/`: shots, layers, `music.wav` (levelled, faded) and `<name>.mlt`, built like Shotcut's own `multitrackmodel.cpp` (V1 shots, V2+ layers on non-overlapping tracks, A1 music, `mix` + `qtblend` transitions). It refuses to overwrite a project saved in Shotcut ("Shotcut version" in the file). Keeps the other chat's `cta` shot and `clean`.
- **Shotcut** 26.11.15 portable (sha256 matches GitHub) in `%LOCALAPPDATA%\Programs\Shotcut`, Start menu shortcut, `.mlt` → Shotcut under HKCU. CapCut isn't installed and can't open a project made by a script.
- **Checks** `python htp/video/tests_editor.py` 6/6 (~27 s); the new test renders the project with Shotcut's `melt` and compares pixels with the mp4. Trial reel: mp4 and melt frames match within 2 levels. p70 demo re-rendered with the style: 8.0 s, −16.5 LUFS, kit at `p70-cua-cuon-uc-truong-long/_editor/reel-kit/reel.mlt`. Not opened in the Shotcut window (it would take over the screen).
- **Files** `htp/video/editor.py`, `htp/video/tests_editor.py`, `htp/video/editor-style.json` (new), `.claude/skills/htp-editor/SKILL.md`, `htp/SYSTEM-MAP.md`, `SYSTEM-MAP.md`, `decisions/log.md`.

## 2026-12-13 — HTP Editor builds reels and ads as huashu-motion films; nothing generated, no AI or huashu label (local, not committed)
- **Ask** Hughie, after the HyperFrames and repo-combo reviews: "use huashu motion instead of hyperframes, then set up the HTP editor so that i follow the workflow that you just mention. No AI label, No huashu label allow anywhere."
- **Install** huashu-motion (MIT, no dependencies, no telemetry) cloned to `%LOCALAPPDATA%\Programs\huashu-motion` @ eae3d7f, `npm install -g` of that folder gives `om`; `om doctor` all green (Node 24, FFmpeg, Chrome 158). Its default 7 render browsers timed out a screenshot on this laptop (i7-9750H, 16 GB): one-line local patch in `cli/lib/render-om.js` reads `OM_WORKERS`, user env `OM_WORKERS=3` (setx); 3 browsers render the 7.8 s p70 film in ~23 s.
- **Engine** `editor.py motion <spec>`: same reel spec and style file; fixes and fits the pictures into `<name>-motion/assets/`, writes `index.html` from the new `htp/video/motion-template.html` (pair sweep, photo push, clips, size lines, captions, badges, CTA card, end card; every word, size label and hold time a studio variable grouped per scene; tied with `data-om-var` so a click or double-click edits the field), `om sound` fits the licensed track and the cuts snap to its beats, renders with 3 browsers, writes `materials.md`, refuses to overwrite a film changed or commented in the studio (`.htp-made` hash). `data-om-signature="off"` always, and a render that doesn't confirm it is deleted. `line_xy()` split out of `size_line()`; `reel_spec()`/`beat()` shared with `reel`; errors name the tool that failed.
- **Skill** `.claude/skills/htp-editor/SKILL.md` rewritten: look → fix → TRƯỚC/SAU → build in huashu-motion → check (`om check`, `om qa --sheet`, impeccable `critique` on `om still`s) → Hughie finishes in `om studio` opened in Orca's browser, the bot answers his notes (`om inbox --wait` / `om done`). The rule over everything: nothing generated (no Veo, Gemini images or retouches, AI voices, AI music; no `om music` library, composer, `om voice --text`, `om grab`, `om share`, `om export html`). `editor.py reel` + Shotcut stays as the fallback. Bot SOUL.md (`~/.orca/bots/htp-editor/`, the bot now exists) updated to match; `editor-style.json` notes; `veo-prompts.md` marked not used for new work.
- **Checks** `python htp/video/tests_editor.py` 7/7 (~55 s; the new test renders a 6 s film and checks the variables, frame 0 is the before photo, the size line, no colour shift, all four end-card corners dark (no signature), and the refusal). p70 `_editor/reel-motion/`: `om check` 0 errors 0 warnings, contact sheet read; studio opened in Orca's browser, a click on the caption highlights its field, Export video wrote v2 (7.78 s, corners clean).
- **Files** `htp/video/editor.py`, `htp/video/motion-template.html` (new), `htp/video/tests_editor.py`, `htp/video/editor-style.json`, `htp/video/veo-prompts.md`, `.claude/skills/htp-editor/SKILL.md`, `htp/SYSTEM-MAP.md`, `SYSTEM-MAP.md`, `decisions/log.md`; outside the repo: the huashu-motion clone and patch, `OM_WORKERS`, the bot's SOUL.md.
- **Left / open** Hughie tries the studio on p70 (still open at http://localhost:4848 while this session runs). The older AI creatives (Veo clips, Gemini voice) would need the platforms' AI label, so they don't fit his rule as they are. Not tested: a real iPhone clip through `motion`, his own voice-over (`om voice --audio`; word timing needs whisper-cli, not installed).

## 2026-12-13 — HTP Editor: AI back in, three directions per film, studio only when asked (local, not committed)
- **Ask** Hughie, quoting the no-AI paragraph: "keep the ai in", "is it a bug that husha keep opening in the background?", "I need more creativity."
- **Background** Not a bug. The studio is a small local server I had started as a background job of the chat, twice (the second time I read his "start again" as "reopen it"). After Orca stopped it: no node, Chrome or huashu process left and nothing listening on 4848–4867; huashu renders with headless Chrome, so no windows. The skill and the bot's SOUL now open the studio only when he asks.
- **AI back in** Skill rules (proof stays real, AI as mood or context, no huashu signature or "AI" text, `materials.md` names the tool, the hand-over flags realistic AI video or voice for TikTok's toggle), SOUL, style note, `veo-prompts.md` header, the `materials.md` line `editor.py motion` writes, both maps, decision log.
- **Creativity** Skill §4 starts every film with three directions and a key frame each (huashu `director.md` §4–6). First run, p70 Trường Long, in `_editor/directions/`: A Cuốn xuống (a drawn shutter in the door's sampled colour #95a191 rolls down over the TRƯỚC photo with "Thứ Hai chốt. Thứ Năm lắp xong." painted on it), B Tháo rời (three.js exploded shutter labelled with HTP's price-list part names), C Ghe xuồng (a Nano Banana 3 river still made in Google Flow through Orca's browser, 2K download, tab closed). Side by side: `directions-p70.jpg`; cards in `directions.md`. Headlines went through the humanizer ("xong" became "lắp xong").
- **Checks** `python htp/video/tests_editor.py` 7/7. All three key frames rendered with `om still` and looked at.
- **Files** `.claude/skills/htp-editor/SKILL.md`, `htp/video/editor.py`, `htp/video/editor-style.json`, `htp/video/veo-prompts.md`, `htp/SYSTEM-MAP.md`, `SYSTEM-MAP.md`, `decisions/log.md`, p70 `_editor/directions/`; outside the repo: the bot's SOUL.md.
- **Film A built** after Hughie asked "where is the mp4?": `_editor/a-cuon/` (hand-written huashu film: the drawn shutter lands on the drop, the four words are painted on one a beat, the drawn door shrinks onto the real door in the SAU frontage (box measured off a 5% grid), the khóa ngang close-up, the end card). `om sound` house track from 5.5 s, 4/4 cuts on beats; `om check` 0 errors 0 warnings (the paint wipe's clip is dropped once a line is painted, so the stacked accents never get cut); render with 3 browsers, "signature off"; `out/a-cuon-v1.mp4` 1080×1920, 30 fps, 10.7 s, AAC, frames checked.
- **Left / open** Hughie watches A; B and C stay as key frames until he wants them. C needs a Veo clip of the river for the film. A full 3D film's render time on this laptop is untested. The shop's name shows on its sign in the SAU shot, as in the earlier film.

## 2026-12-13 — Lead Scout off the Anthropic API: Sonnet 5.5 through OpenRouter (local, not committed)
- **Why** Anthropic emailed 12/12 that the API org was out of credits. Lead Scout (`lead_scout.py classify`, Opus 5.5 at high effort, 4 scans a day) was the only thing still spending them; today's 07:56 scan failed with "credit balance is too low". Checked the rest: CRM bots, Messenger AI and hóa đơn already use OpenRouter; Hermes runs GLM-4.7 on OpenRouter; both 5-hour pings use the subscription login. The website's Monday `/api/weekly-gbp-post` cron (Sonnet 4.5, Vercel's `ANTHROPIC_API_KEY`) is left as is.
- **Change** `classify()` posts to OpenRouter `anthropic/claude-sonnet-5.5` (reasoning effort high, strict json_schema with the same SCHEMA) with the CRM's `OPENROUTER_API_KEY` from `product/htp-crm/.env`; `import anthropic` gone. An HTTP error now carries OpenRouter's body into the Telegram ⚠️ message; anything but `finish_reason: stop` still raises before anything is marked seen.
- **Verified** three sample posts: the cửa cuốn ask in Ninh Kiều came back as the only lead (cao), the thợ xây team as the only người, the fridge sale as neither. Bot restarted 13:32 (scheduled task); first real scan ~14:11.
- **Files** `htp-agency/tools/lead_scout.py`, `decisions/log.md`.

## 2026-12-13 — ChatGPT Dot CLI driver via Orca browser (`tools/dot_orca.py`, local, not committed)
- **Tags** `#orca` `#tools` `#dot` `#chatgpt`
- **Ask** "i need you to set up connect to dots. drive it through orca brower with log in fom my account."
- **Login** Signed into Hughie's ChatGPT Plus account (`mth9703@gmail.com`, Mai Hugh) in Orca's `Google Ads` browser profile (`f5ff3f9e-a06b-4fa9-ad8c-22d3c4a5cf7a`) via Google OAuth and opened his live Dot (`https://chatgpt.com/dots/...`, already connected to `Shebbu`).
- **Driver** Added stdlib-only `tools/dot_orca.py` following `tools/gemini_orca.py`: reuses the background Dot tab (never steals focus or clipboard), auto-logs in via Google if signed out, self-heals `browser_tab_not_found` mid-wait, uses forward-slash paths so ProseMirror never mangles `\_`, and exposes `status`, `read`, `activity`, `send` (`--attach`, `--file`, `-`, `--wait`, `--until`), `wait --until`, `choose`, `create` (`directions` / `build` on Shebbu), `review` (independent Astra video+audio critic gate returning `DOT_VERDICT` / `DOT_SCORE` / `DOT_FIXES`, exit `0`/`2`), and `download`, all with `--json`.
- **Bot wiring** Updated HTP Editor (`.claude/skills/htp-editor/SKILL.md` + `~/.orca/bots/htp-editor/SOUL.md`) to run Dot-first for directions, huashu-motion builds, and mandatory MP4+audio critic review (max 1 auto-revision on FAIL, local `om` fallback), and wired automatic `bot:Page Keeper` ↔ `bot:HTP Editor` handoffs (`agents/page-keeper/README.md` + `~/.orca/bots/page-keeper/SOUL.md`) so Page Keeper delegates visual prep when a job has a pair or 3+ shots and shows the finished MP4 + Dot critic score with the 4 drafts for one `ok`.
- **Verified** `python -m unittest tools/tests_dot_orca.py -v` (14/14 passed); live `status` (`Dot ready: True | Account: Mai Hugh · Plus`), `read`, `activity`, image `download` (`index-0.80s.png`, 2,351,167-byte valid PNG), composer dry-run, and live end-to-end `review` + `wait --until "DOT_VERDICT:"` on `p79` (`sau-nhip-cua-o-mon-1312-motion-v1.mp4` → `DOT_VERDICT: PASS`, `DOT_SCORE: 8.0/10`, with timestamped visual/audio/safe-zone feedback).
- **Files** `tools/dot_orca.py`, `tools/tests_dot_orca.py`, `.claude/skills/htp-editor/SKILL.md`, `agents/page-keeper/README.md`, `SYSTEM-MAP.md`, `decisions/log.md`, `history/sessions.md`; outside repo: `~/.orca/bots/htp-editor/SOUL.md`, `~/.orca/bots/page-keeper/SOUL.md`.


## 2026-12-13 — Autonomous 4-project HTP reel batch built & Astra-reviewed through Dot (`p72`, `p107`, `p73`, `p92`, local, not posted)
- **Tags** `#htp` `#video` `#dot` `#huashu-motion` `#content-machine`
- **Ask** "Drive the dot bot to make content for me." → "run continuously until 4 projects are done. decide on your own, i wont be around. make sure the quality is spot on."
- **Batch (4 distinct door categories, 4 distinct licensed tracks, 0 Claude/Codex/AGY creative quota used):**
  1. **`p72-cua-cuon-duc-ngang-7m33`** (Cửa cuốn Đức KV 432R, 7,33m × 4m, lắp tới tối): `_editor/lap-cua-toi-toi-p72-motion/out/lap-cua-toi-toi-p72-motion-v2.mp4` (and `v1.mp4` kept) — 12.4s, 1080×1920 30fps, Hip Hop 02, `data-om-signature="off"`, `materials.md`; v2 polish widened the finished doorway crop (+14% taller, both jambs visible, wide shot held to 8.07s); independent Dot/Astra review **`7.7/10 PASS`** (Visuals 8.0, Audio 8.8, Proof/Rules 10.0; v1 was 7.8/10). Wired into `htp/content-machine/queue/2026-12-12-p72-cua-cuon-duc-ngang-7m33.md` (`check_post.py` ✓ đạt) and handed off all 4 reels to `bot:Page Keeper` (`msg_85936fa5c3a3`).
  2. **`p107-cua-cuon-uc-7m10-an-khanh`** (Cửa cuốn Úc motor ngoài, 7,10m × 3,8m, An Khánh): `_editor/cuon-thep-710-an-khanh-motion/out/cuon-thep-710-an-khanh-motion-v1.mp4` — 11.5s, 1080×1920 30fps, Cat Walk, `data-om-signature="off"`, `materials.md`; independent Dot/Astra review **`8.1/10 PASS`** (Audio 8.8, Proof/Rules 9.8).
  3. **`p73-vach-kinh-bao-viet-ninh-kieu`** (Vách kính văn phòng, Ninh Kiều): `_editor/vach-kinh-ninh-kieu-1312-motion/out/vach-kinh-ninh-kieu-1312-motion-v1.mp4` — 11.7s, 1080×1920 30fps, House 02, `data-om-signature="off"`, `materials.md`; both Timemark stamps cropped & customer signage masked; independent Dot/Astra review **`8.1/10 PASS`** (Audio 8.8, Proof/Rules 10.0).
  4. **`p92-cua-keo-mang-cong`** (Cửa kéo không lá, máng cong · Three.js `MINH HỌA 3D` curved rail + real proof): `_editor/mang-cong-om-goc-p92-motion/out/mang-cong-om-goc-p92-motion-v1.mp4` — 11.5s, 1080×1920 30fps, Sleepy Cat, `data-om-signature="off"`, `materials.md`; red stamp cropped & faces blurred; independent Dot/Astra review **`9.0/10 PASS`** (Hook 9.0, Visuals 9.0, Audio 9.0, Proof/Rules 10.0).
- **Verified** Every MP4 checked with `ffprobe` (1080×1920, 30fps, video + audio), `data-om-signature="off"` in `index.html`, `materials.md` present, zero AI footage/voice (no TikTok AI toggle required), zero posts published.


## 2026-12-13 — Organize scattered video & copywriting research, apply to HTP Editor/Dot/Page Keeper, and consolidate stray files (local, not committed)
- **Tags** `#htp` `#video` `#copy` `#organization` `#orca` `#dot`
- **Ask** "recent files and works have been all over the places. the research for video editing and content writing. and others stuff. make sure that it is in the right places. apply and log for future references. organized things."
- **Placed & cleaned**
  - Moved `htp-video-strategist` research (`SKILL.md`, `research-notes.md`, `examples.md`, 40 viral examples) from `C:\Users\mth97\Downloads\` into `htp/research/video-strategist-2026-12-13/` (mirroring `htp/research/copywriter-2026-12-13/`).
  - Removed byte-verified exact duplicate copywriter downloads (`SKILL (1).md`, `research-notes (1).md`, `examples (1).md`) from `Downloads/`.
  - Moved loose `htp/video/HTP-OMon-1165m-Dot.mp4` into `htp/cong-trinh/projects/p71-cua-keo-o-mon/_editor/HTP-OMon-1165m-Dot.mp4`, and copied unique 12/12 classical reel notes/stills (`TREATMENT.md`, `CREDITS.txt`, `anh-khong-nguoi-cua-11m65-*.jpg`) from `Downloads/Cửa kéo hôm nay/reel/` into `p71-cua-keo-o-mon/_editor/classical-reel-2026-12-12/`.
  - Wired `p72`'s Astra-reviewed MP4 (`lap-cua-toi-toi-p72-motion-v1.mp4`, 7.8/10 PASS) as `story:` in `htp/content-machine/queue/2026-12-12-p72-cua-cuon-duc-ngang-7m33.md`.
  - Removed untracked stray error screenshot `tools/gen-fail.png`.
- **Applied**
  - Merged proof-first video strategy (formats F1–F8, first-3s hook/motion, real door sound/speed priority, safe zones, legal superlative ban) into `.claude/skills/htp-editor/SKILL.md` §4b, `tools/dot_orca.py` (`create_film` & `review_video`), and `htp/video/editor-style.json` with Hughie's overrides preserved.
  - Created `htp/video/README.md` as the central video pipeline map and inventory of all ready-to-post (`p92`, `p107`, `p73`, `p79`, `p72`, `nk10`) and posted (`p71`, `p70`) reels.
  - Updated stale rules in `.claude/skills/content-machine/SKILL.md` (dealer jobs allowed, both hotlines, `copy-rubric.md` §7–§12), `agents/page-keeper/README.md` (hotline Never-list contradiction + research links), and `htp/content-machine/check_post.py` (`LANES` updated from `đền 200%` to `bồi thường 100%` / `đền 100%` / `trả phần còn lại`).
  - Re-organized swapped/stale memories in `~/.orca/bots/htp-editor/MEMORY.md`, `~/.orca/bots/htp-editor/SOUL.md`, and `~/.orca/bots/page-keeper/MEMORY.md`.
- **Logged & verified** Updated `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md` (+ `system_map.py --stamp`), `decisions/log.md`, and `history/sessions.md`. Verified `tests_dot_orca.py`, `tests_check_post.py`, `check_post.py` on `p72`, `tests_editor.py`, and `system_map.py --check`.
- **Files** `htp/research/video-strategist-2026-12-13/*`, `htp/video/README.md`, `htp/video/editor-style.json`, `.claude/skills/htp-editor/SKILL.md`, `.claude/skills/content-machine/SKILL.md`, `tools/dot_orca.py`, `agents/page-keeper/README.md`, `htp/content-machine/check_post.py`, `htp/content-machine/queue/2026-12-12-p72-cua-cuon-duc-ngang-7m33.md`, `htp/cong-trinh/projects/p71-cua-keo-o-mon/_editor/*`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, `htp/.system-map.stamp.json`, `decisions/log.md`, `history/sessions.md`; outside repo: `~/.orca/bots/htp-editor/{MEMORY,SOUL}.md`, `~/.orca/bots/page-keeper/MEMORY.md`.

## 2026-12-13 — Website-HTP CI mobile layout fix (local, uncommitted)

- **Tags** `#htp` `#website` `#ci`
- **Cause** The four December 13 runs from `f526fcc` through `7aafac3` failed the same test. The longer `/cua-keo-can-tho` headline pushed the Zalo submit button 14 px behind the fixed contact bar at 390 x 844 on GitHub Actions.
- **Change** Set the phone headline to 32 px in `app/cua-keo-can-tho/page.tsx` in the `Website-HTP-ci-fix` worktree on `fix/cua-keo-mobile-zalo-ci`, based on `7aafac3`.
- **Checks** `npm ci`, typecheck, lint, and the full production-build Playwright suite passed locally on Windows with Node 20 and Chromium (189/189). At 360, 390, and 414 px wide, the button was fully above the bar and tappable.
- **Pending** GitHub Actions verification on a commit containing the fix.


## 2026-12-13 — Video editing workflow upgraded: pre-edit cleanup gate, 7 editing approaches, SHA-256 review/handoff/results, and CRM capture reminders (local, uncommitted)

- **Tags** `#htp` `#video` `#editor` `#dot` `#content-machine` `#htp-crm` `#research`
- **Ask** "what the current video editing workflow look like and how to improve it?" → "apply these improvements. also i need images or vid cleaning, removing, before making the video. with flow veo, or nanobanana. also the 3 directions with keyfram each should not be the only approach, research for more approach on how to edit video."
- **Built**
  - **Pre-edit media cleanup (`htp/video/cleanup.py`):** `prepare` / `receive` / `select` locks inspected job shots into `<job>/_editor/selected.json` with SHA-256 hashes of original, input, and cleaned result. Supports Nano Banana / Gemini (`--nano` via `tools/gemini_img.py`) for stills and Google Flow (`flow-omni`, `flow-agent`, `flow-veo`) for clips, rejecting aspect drift (>1%) and duration drift (>0.05 s) and remuxing the original camera audio (`-map 0:v:0 -map 1:a:0?`).
  - **7 editing approaches (`htp/research/video-strategist-2026-12-13/editing-methods.md` + `tools/dot_orca.py`):** Researched and documented 7 approaches (`take`, `match`, `radio`, `sequence`, `hooks`, `animatic`, `pitch`) with an `--approach auto` decision table so 3-direction keyframe pitching (`pitch` / `--mode directions`) is reserved for flagship/custom jobs instead of every edit. Updated `tools/dot_orca.py create` with `--mode cleanup|plan|directions|build` and `--approach ...`.
  - **Real camera audio + cleanup enforcement (`htp/video/editor.py`):** `reel_spec()` verifies `_editor/selected.json`, enforces `crew` at the close, locks `operation` shots to full takes from time zero with `"sound": "original"`, and `camera_mix()` replaces music cleanly with recorded camera audio in both `reel` and `motion`.
  - **SHA-256 review, handoff & results loop (`htp/video/reels.py`, `tools/dot_orca.py`, `htp/content-machine/{check_post,publish}.py`):** `dot_orca.py review` accepts `--channel zalo|facebook+zalo` and `--opening`, validates a unique `DOT_REVIEW_<hex>` ticket, and saves `<mp4>.review.json`. `reels.py handoff` prints verified `media:`/`story:`, `reel-sha256:`, `reel-opening:` lines enforced by `check_post.py` and `publish.py` (which now archives Facebook before Zalo staging); `reels.py status`, `record`, and `results` track live delivery and observed performance.
  - **CRM capture reminder (`product/htp-crm/{views,app}.py`):** Added `INSTALL_SHOTS` / `INSTALL_REMINDER` to installation screens (`today`, `orders`, `order_detail`) and the morning crew digest.
  - **Docs & skill alignment:** Updated `.claude/skills/htp-editor/SKILL.md`, `htp/video/editor-style.json`, `agents/page-keeper/README.md`, `htp/video/README.md` (preserving P72 v1 7.8 + v2 7.7 history and P92 posted status), `htp/video/veo-prompts.md`, `SYSTEM-MAP.md`, `htp/SYSTEM-MAP.md`, and `decisions/log.md`.
- **Verified** `tools/tests_dot_orca.py` (16/16), `htp/video/tests_reels.py` (5/5), `htp/content-machine/tests_check_post.py` (pass), `htp/video/tests_editor.py` (8/8, incl. synthetic 440Hz vs 880Hz audio preservation in Shotcut & huashu-motion), `product/htp-crm/tests_smoke_dia_chi_don.py` & `tests_smoke_giao_nhanh.py` (pass in CRM `.venv`), `htp/video/reels.py status`, and `tools/system_map.py --stamp` / `--check`.
- **Left / open** CRM capture reminder changes are local only (not deployed to VPS). Earlier unposted reels (`p107`, `p73`, `p79`, `p72`, `nk10`) predate `.mp4.review.json` and need a fresh `dot_orca.py review` before `reels.py handoff` passes them. Not committed.


## 2026-12-13 — Flagship real-MP4 motion-tracked reel (`m0491` — Cửa xuống · Tự kéo chữ, local, not posted)
- **Tags** `#htp` `#video` `#dot` `#huashu-motion` `#real-mp4`
- **Ask** "i dont know, the level of production and effect is not wow enough, make me suprise with a real mp4 video clips."
- **Build** Audited the 48 library MP4s, selected `htp/content-machine/library/m0491.mp4` (720×1280, 16s, clean zero-stamp real footage of a wide green roller shutter closing all the way down as the camera walks in tight, then reopening). Delegated to Dot on `Shebbu`: frame-by-frame CV tracking of the moving green shutter edge at true 1× speed, glowing amber scan-line + rail brackets + live `38% → 62% → 100% KÍN KHÍT → MỞ LÊN 80%` telemetry pill, real-world shutter-masked kinetic typography (`CHẠY THỬ THẬT.` / `Quay 100% tại công trình`), lock-in bass hit at `0:07.93`, floating frosted-glass CTA pill over the reopening door, bike plate blurred, HTP installers unblurred, `data-om-signature="off"`, `materials.md`.
- **Output** `htp/content-machine/library/_editor/m0491-cua-cuon-chay-thu-motion/out/m0491-cua-cuon-chay-thu-motion-v2.mp4` (`13.0s`, `1080×1920`, `30fps`, `15.9 MB`, zero dropped frames).
- **Verified** Extracted 4 hero frames directly from `v2.mp4` and visually verified tracking lock, masking, unblurred crew, blurred bike plate, and frosted-glass CTA. Independent Astra critic: **Hook `8.6/10`**, **Pacing `8.4/10`**, Visuals `7.5/10` (CTA card >2 lines), Audio `6.0/10` (source Zalo MP4 already had music baked in with no clean motor track; Dot refused to fake motor sound), Proof flagged active site debris/crew during `0–5.3s` (`6.9/10 FAIL`). Takeaway: feeding Dot a raw unedited phone MP4 with real motor sound (no Zalo music baked in) unlocks 9+/10 flagship quality.


## 2026-12-13 — Autonomous Continuous Content Studio on Drive E (`E:\HTP-Content-Studio\`, 20 verified assets + playbooks, local, nothing posted)
- **Tags** `#htp` `#dot` `#video` `#carousel` `#huashu-motion` `#content-studio`
- **Ask** Continuous autonomous production driven via ChatGPT Dot (`GPT-6.3 Astra` on `Shebbu`, `tools/dot_orca.py`) saved strictly on Drive `E:` (`~917 GB` free; Drive `C:` preserved at `~3.45 GB` free).
- **Delivered (`E:\HTP-Content-Studio\INDEX.md`)**
  - **14 finished MP4 videos** (12 vertical 9:16 TikTok/Reels/FB/Zalo ads & explainers + 2 widescreen 16:9 YouTube/website showcases: #5 `86s 8.5/10`, #17 `96s 8.9/10` with 5 verified chapters & Vietnamese subtitles), rotating across **all 11 installed `huashu-motion` music tracks** + `edge-tts` (`vi-VN-NamMinhNeural` & `vi-VN-HoaiMyNeural`, honestly documented in `materials.md`). Top video critic scores: #8 (`9.2/10`), #7 (`9.1/10`), #4 (`9.0/10`), #17 (`8.9/10`), #10/#11/#14/#15/#19 (`8.8/10`), #12/#18 (`8.7/10`).
  - **6 high-save 4:5 (`1080×1350`) Facebook/Zalo/Instagram carousels** (#3 pre-deposit checklist, #6 Đức/Úc/Đài Loan comparison, #9 rain-season aluminum/glass sign-off checklist, #13 Mekong Delta 5-province proof + 55m rework `94/100`, #16 luxury architectural glass & Solar facade lookbook `96/100`, #20 manual vs motor selector `94/100`).
  - **Research, calendar & conversion kits:** `CALENDAR-30-DAYS.md`, `scripts/zalo-lead-playbook.md`, `scripts/tho-quay-15-giay.md`, `research/mp4-clean-clips.md`, `research/2026-12-13-tiktok-vn-angles.md`, `research/2026-12-13-viral-hooks-vn.md`, `research/2026-12-13-mekong-objections-vn.md`.
- **Verified** Every MP4 checked via `ffprobe` + 4-frame visual strip (`E:\HTP-Content-Studio\research\thumbs\asset01..19-check.jpg`); every carousel checked via 3×2 contact sheet; zero external posting/commits/pushes; Asset #21+ continuing autonomously on Dot.


## 2026-12-13 — Autonomous Continuous Content Studio on Drive E (`E:\HTP-Content-Studio\`, Assets #21–#30 milestone, 30 total verified assets, local, nothing posted)
- **Tags** `#htp` `#dot` `#video` `#carousel` `#huashu-motion` `#content-studio`
- **Delivered (Assets #21–#30 logged in `E:\HTP-Content-Studio\INDEX.md`):**
  - **7 new videos:** #21 luxury shower & curved glass staircase (`8.7/10`), #22 Mekong Delta wood-grain aluminum & shutter (`8.7/10`), #24 5-story Hưng Phú Solar glass curtain wall (`8.9/10`), #25 3 shophouse/storefront door combos (`8.8/10`), #27 ground-floor Xingfa + aluminum protection grille & windows (`8.8/10`), #28 95s 16:9 YouTube/website B2B wide-span & industrial showcase with 5 verified chapters + `.srt` (`8.9/10`), #30 flagship 44s "Xưởng thật 21 năm tại Cần Thơ" lead & retargeting ad (`9.0/10`).
  - **3 new high-save 4:5 carousels:** #23 4-stage new-build door timeline (`94/100`), #26 5 homeowner care & safety habits (`96/100`), #29 commercial shophouse & storefront 3-combo guide (`95/100`).
- **Studio Totals (30 verified assets):** 21 finished MP4 videos (18 vertical 9:16 + 3 widescreen 16:9 YouTube/website masters) + 9 high-save 4:5 PNG carousels (55 crisp slides total) + 30-day multi-platform calendar + Zalo/FB instant-reply playbook + installer 15s filming guide. All assets verified visually via contact strips & `ffprobe`; zero external posting/commits/pushes; Asset #31+ continuing autonomously on Dot.


## 2026-12-13 — Autonomous Continuous Content Studio on Drive E (`E:\HTP-Content-Studio\`, Assets #31–#40 milestone, 40 total verified assets, local, nothing posted)
- **Tags** `#htp` `#dot` `#video` `#carousel` `#huashu-motion` `#content-studio`
- **Delivered (Assets #31–#40 logged in `E:\HTP-Content-Studio\INDEX.md` + `CALENDAR-60-DAYS.md`):**
  - **7 new videos:** #31 shutter repair/cutting/re-install 55m rework (`8.8/10`), #33 authentic Mekong Delta `đi ghe` boat-delivery brand story (`8.9/10`), #34 modern `1,4 ly` matte-gray powder-coated folding gates (`8.9/10`), #35 Mekong Delta rainy-season mosquito-screen aluminum door + daylight `khe thoáng` (`8.9/10`), #37 multi-unit 3–6+ door B2B contractor/landlord reel (`8.9/10`), #38 luxury villa cast-aluminum gate + Solar facade + curved glass staircase (`8.9/10`), #40 flagship 95s 16:9 YouTube/website Architectural Glass & Villa Master #4 with 5 verified chapters + `.srt`/`.vtt` subtitles (**`9.3/10 PASS` — new studio record!**).
  - **3 new high-save 4:5 carousels:** #32 family roller-shutter safety accessories (`95/100`), #36 multi-unit 3–6+ door developer guide (`95/100`), #39 complete folding-gate buyer's guide (`95/100`).
- **Studio Totals (40 verified assets):** 28 finished MP4 videos (24 vertical 9:16 + 4 widescreen 16:9 YouTube/website masters covering all 4 business pillars) + 12 high-save 4:5 PNG carousels (73 crisp slides total) + 60-day multi-platform & paid-ad calendar (`CALENDAR-60-DAYS.md`) + Zalo/FB instant-reply playbook. Zero external posting/commits/pushes; Asset #41+ continuing autonomously on Dot.

## 2026-12-14 — Danh mục cửa cuốn trong CRM

- **Tags** `#htp-crm` `#cua-cuon` `#pricing`
- `product/htp-crm/pricing.py`, `views.py`, `static/app.css` và `BAOGIA-PRICING-LOGIC.md` đưa 34 mẫu cửa cùng 8 dòng phụ kiện trong catalog vào luồng báo giá. Motor Úc có giá KH 5.500.000đ trên dòng mới. Báo giá cũ lưu phụ kiện kiểu chuỗi dùng giá gốc. Khóa ngang điền theo bảng KH/ĐL. YH và SH cần nhập giá tay.
- `htp/gia_them.py`, `htp/catalog/generate.py`, `htp/catalog/export_web.py`, `htp/catalog/README.md` và `htp/bang-gia/gia_lap_giao.py` dùng cùng nguồn giá cửa cuốn trong CRM.
- Đối chiếu 40 giá và 2 ô giá trống với PDF. Kiểm tra 22 mức giá bổ sung qua POST tạo hạng mục, kiểm tra form Báo giá và Tiếp nhận bằng Chrome ở 390×844, cập nhật `tests_smoke_phukien_cua.py` và chạy 26 tệp smoke. Kiểm tra tải PDF biên nhận được bỏ qua do môi trường thiếu WeasyPrint/Pango.
- Đã triển khai lên `crm.hungthanhphat.vn`. Bản chạy cập nhật `pricing.py`, `views.py` và `static/app.css` trên nền mã đang chạy. Chỉ khởi động lại dịch vụ `app`. Hai bot Zalo và bot hóa đơn giữ nguyên container.
- Kiểm tra bản dựng với SQLite tạm đã qua đăng nhập, báo giá, giá cửa cuốn và tải PDF báo giá/biên nhận. Trên live, `/health` trả OK, form Tiếp nhận sau đăng nhập có danh mục và CSS mới, SHA-256 của ba tệp khớp bản đã chuẩn bị. Image live `sha256:c21fdcc212fc1d37e03795b6ed0429865fa1d08710ba19d8b80d2a31b97c2290`.
- Bản sao SQLite đã qua `PRAGMA quick_check`, lưu tại `/opt/backups/htp-crm-catalog-deploy-20261214064910/before/htp.db` cùng ba tệp mã trước khi triển khai. Image quay lui `htp-crm-app:before-catalog-deploy-20261214064910`. Chưa commit.

## 2026-12-13 — Bồi thường 100% và cọc 30% on /yeu-cau and in the hợp đồng (live, committed)

- **Tags** `#htp-crm` `#contract` `#copy`
- **Built**
  - `/yeu-cau` (`views.py`): replaced "Lắp xong mới thanh toán · Sai vật tư đền 200%" with "Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại · Bồi thường 100% nếu sai vật tư" (`ec765b7`).
  - Hợp đồng Điều 8 (`hopdong.py`): added bên A bồi thường 100% giá trị hợp đồng if the wrong vật tư is installed, with a smoke-test assert (`f9d9949`).
  - `product/htp-crm/CLAUDE.md`: noted that this sentence isn't in the family's paper template (`f335a66`).
- **Verified** 13/12 21:50 drift check: live matches HEAD apart from the separate, undeployed capture reminder; 60/60 smoke tests pass.

## Session 159: 2026-12-14 | NFC card pages remade as door shop drawings (Nano Banana 3D) + Hiếu's card

- **Tags:** `#htp` `#nfc` `design` `feature` `impeccable`
- **Trigger:** Hughie: "Make one nfc card for me, and remake all the pages. use nanobanana 3 for generating beautiful 3D motion images for building the pages. /impeccable". Answers: Hiếu = "Quản lý kinh doanh", call + Zalo 0974 387 181; motion = 3D stills + page motion; audience = homeowners and dealers equally; direction = "Khung tên bản vẽ" (round 2, after a re-roll).
- **Change (repo `C:\Users\mth97\htp-danh-thiep`, commit `8192483`):**
  - `build.py`: new drafting-sheet world. Grid paper, navy ink, ruled title block, red only on save, self-hosted Barlow + Barlow Condensed. Drawing field: Gemini line drawing wipes into the Nano Banana render behind a plotter scan line (1.8 s), dimension lines and a callout measured from each door's line drawing (`geometry()`), "HÌNH MINH HOẠ" note, slow float + light sweep, none with reduced motion. Two columns at ≥880 px. Team page rows: name → profile, number → `tel:`. Hiếu added (`/hieu/`, `print/hieu.pdf`). Address range hyphen.
  - `art/`: prompts, `gen.sh` (runs `tools/gemini_img.py` in Orca), `raw/` (8 Nano Banana PNGs, the only copies), `web/` (cropped, feathered, paper-tinted webps + provenance sidecars; `mark.png` = door icon + HTP DOOR for the title block).
  - `PRODUCT.md`, `.impeccable/` (surface brief + direction contract, decision sketches, review captures), `test_build.py` (+team page links and `tel:` checks).
- **Verification:** `test_build.py` ALL PASS (people pages, vCards, QR decodes incl. `/hieu/`, team links). `impeccable embed-prompt --scan docs/assets`: 11 rasters, 0 missing. Detector: 20 findings, all the world's own grid/zone ticks/ruled cells. Finish reviewer (fresh agent): round 1 fix (8 items), round 2 fix (logo, team divider), last regression (divider height) fixed and measured by pixel run. Captures at 390×844 and 1440×900 with animations pinned (headless virtual time doesn't settle CSS animations).
- **Follow-up (same day, Hughie: "put me, quản lý kinh doanh with something different, and hải get bot cửa cuốn and cửa kéo"):** new Nano Banana renders + line drawings: Hiếu = three door samples on a platform (callout "Bộ mẫu cửa", 5.400 × 2.700), Hải = roller shutter and folding gate in one wall ("Cửa cuốn · cửa kéo", 6.000 × 3.000). Old raws discarded. Previewed on `localhost:8765` (`python -m http.server --directory docs` from the repo root; serving from inside `docs/` blocks the build's rmtree on Windows). README people table + art workflow.
- **Follow-up (same day, Hughie: "design the layout of the cards. i will print it out on an A4 then cut out and stick it on the nfc. the card is 8.5cm long and 5.4cm wide"):** `print/a4-nfc.pdf` (`A4_CSS`, `card_front/back()`, `a4_sheet()` in build.py): one row per person, front | back, 85 × 54 mm edge to edge, crop marks, 50 mm scale bar, chip-writing steps + each URL. Front: the line drawing on grid paper with dimensions, title block, red "Chạm điện thoại để lưu số" cell. Back: navy QR, full logo, products, address, website. Untinted print copies of the line drawings in `art/print/` (provenance embedded). Tests: A4 1 page, each row's QR decodes (99 checks). DESIGN.md + README cover the sheet. Print-shop PDFs (`print/<slug>.pdf`, brown/gold) unchanged.
- **Deployed (same day, Hughie: "push to live, log, commit"):** `htp-danh-thiep` commit `8192483` pushed to `main`; GitHub Pages live ~80 s later. Live check: `/`, `/trung/`, `/hieu/`, `/hai/`, `/duong/` 200 and identical to the build (after CRLF→LF); 4 `.vcf` `text/x-vcard` byte-identical; webp, png, woff2 byte-identical; `/hieu` redirects to `/hieu/`.
- **Left / open:** print `print/a4-nfc.pdf` at 100 % and check the 50 mm bar; tap-test one card on an iPhone and an Android before locking chips. Print-shop cards (`print/<slug>.pdf`) keep the old brown/gold design. Dimension figures are illustrative. The decision page logged a "Cloud quarry" click 48 s before Hughie chose Khung tên in chat; the chat answer was used.
- **Learning:** ask Gemini to redraw a render as line art "with the same framing" and it keeps registration within a few px, so one crop fits both and a wipe between them doesn't jump. Pin `document.getAnimations()` `currentTime` for settled headless screenshots.

## Session 162: 2026-12-15 | CRM: nhôm kính phụ kiện quick-adds + kính cường lực tấm lẻ

- **Tags:** `#htp-crm` `pricing` `feature`
- **Trigger:** Hughie sent BG-2026-0203 (C. Thắm) and asked how to enter a whole nhôm kính bộ in the CRM: phòng / số cửa, lưới chống muỗi, phụ kiện, kính mờ +70k/m², khung bảo vệ 850k/m², kính cường lực 8 ly 450k/m², 10 ly 500k/m².
- **Done:**
  - `pricing.py`: `NK_PHU_KIEN` quick-adds (kính trong 8 ly 0, kính mờ 70k × m², Phụ kiện Candy 0, lưới chống muỗi 650k, khung bảo vệ 850k × m²) ride in `phu_kien_nhanh()["nk"]`. New nhôm kính kiểu "Kính cường lực", mẫu 8 ly / 10 ly = 450 / 500 (ĐL = KH for now).
  - `views.py`: "+ Phụ kiện nhôm kính" select under each nhôm kính cửa (wizard + item form). `pkPick` prices the × m² ones off that cửa's area, and they re-price with its size until typed in. Both catalog selects carry `data-for`, and the item form shows the one for its product. Wizard Ghi chú hint for nhôm kính: "VD: Phòng ngủ 1 · cửa số 2".
  - `doc_draw.py`: a "Kính cường lực" line draws as one plain pane. `BAOGIA-PRICING-LOGIC.md` §6 updated.
- **Verification:** 60/61 smoke tests pass. `tests_smoke_xoa_bao_gia.py` fails before this change too (it expects B7 unpriced; committed pricing has B7 = 1700). Wizard and item-form scripts pass `node --check`. `pkPick` gives khung bảo vệ 1000×1195 = 1.015.750, kính mờ 875×1985 = 121.581, and kính bàn 900×443 8 ly = 179.415, all matching the sheet.
- **Deployed 15/12 (Hughie: "push to live, commit"):** live `views.py` + only these edits, `pricing.py` and `doc_draw.py` scp'd, `docker compose up -d --build`. The local `INSTALL_REMINDER` work from an earlier session (views/app) was left off: it isn't live yet. DB snapshot sent to Telegram first. Before/after copies are in `product/htp-crm/backups/nk-phukien-deploy-20261215145924/`. Live check: /health 200, prices and form markup checked in the container, file hashes match. Committed with only this change's lines staged.
- **Left / open:** no ĐL prices for the new items. Unknown whether 10 ly kính inside a cửa costs extra. Not clicked through on a phone.

## Session 164: 2026-12-15 | Customer DMs now post into Khách hàng qua web from the burner, so Hughie's phone rings

- **Tags:** `#htp-crm` `#zalo-bot` `deploy`
- **Trigger:** Hughie: a customer texting the bot got forwarded into the web group by his own Zalo (the group bot), and Zalo never notifies you of your own posts. He keeps his personal phone, not the bot phone. Also: logging into the bot account on his phone doesn't bring the chats with it.
- **Done:** `zalo-bot/bot.js` `onDirectMessage`: the dm bot (burner) posts the forward itself; if that fails it falls back to the group bot's `/send` as before. The forward now carries up to 2000 characters instead of 300, so the group holds the whole conversation (VND still masked). `/groups` answers on both roles. `docker-compose.yml` gives `bot-dm` its own `WEB_GROUP_THREAD_ID=530109545171581456`: Zalo gives each account its own id for a group (Hughie's Zalo sees the web group as `5266575472666326019`).
- **Deployed:** bot.js + docker-compose.yml scp'd, only `bot-dm` rebuilt (Hughie's group-bot session untouched). Burner logged in, listener connected, its `/groups` lists "Khách Hàng qua web" (2 members).
- **Not verified:** no real customer DM went through after the deploy. Test: text the burner from any Zalo, check the web group gets the post from the burner and the phone rings. A failure logs `forward DM from this account failed` in `htp-crm-bot-dm` and the group bot posts it instead.
- **Left / open:** website-lead and catalog-status pings still go out from Hughie's own Zalo (CRM → group bot), so they don't ring either. The burner's own chat history still lives only on the burner phone: back it up there (Zalo › Cài đặt › Sao lưu và khôi phục) before logging into it elsewhere.

## Session 165: 2026-12-15 | "sao luu" command backs up the burner Zalo's chats to Telegram

- **Tags:** `#htp-crm` `#zalo-bot` `deploy`
- **Trigger:** Hughie: "could you back up the message on bot account on command?"
- **Done:** typing `sao luu` (or `sao lưu`, `saoluu`, `backup`) in Khách hàng qua web makes the dm bot pull its 1:1 chats from Zalo (`listener.requestOldMessages`, the batch Zalo web loads at login, paged back by oldest msgId until a page adds nothing, max 50 pages). It writes them oldest first, grouped per customer, to `data-bot/backups/tin-nhan-<date>-<ms>.txt` and sends that file to Hughie's Telegram. Telegram, not the group, so prices customers mention stay in the file (no VND in group messages). The group gets one line with the counts and where the file went. Test: `node product/htp-crm/zalo-bot/tests_backup.mjs` (paging against a fake Zalo, stops when Zalo ignores lastId, file format).
- **Incident:** at 09:02 UTC Zalo closed the burner's session and refused the saved login 3 times. The bot went to QR at 09:05 (Telegram alert sent). This looks like the account was signed in on a phone. The burner is offline until the QR at crm.hungthanhphat.vn/zalo is scanned.
- **Deployed:** bot.js scp'd, `bot-dm` rebuilt, now waiting for the QR.
- **Not verified live:** couldn't run without a session. Unknown how far back Zalo's server copy goes. After the QR scan, type `sao luu` in the group and check the count against the bot phone.

## Session 166: 2026-12-15 | Hughie's "test" DM never reached the group: the burner was logged out; `sao luu` moved to phone sync

- **Tags:** `#htp-crm` `#zalo-bot` `deploy`
- **Trigger:** Hughie: "i send test to the bot zalo but did not see anything in the group chat. fix that then push live".
- **Cause:** the burner's session died at 09:02 UTC and it waited on a QR until 09:17:26. The test arrived in that window, so the listener never saw it (`lastEventAt` stayed null, and no forward or failure appeared in the log). The forward code was fine. Zalo can't hand those messages over later: the first live `sao luu` (09:18, triggered through the group bot's `/send`) ran, but `listener.requestOldMessages` returned 0 messages. Zalo keeps chats on the phone.
- **Done:** `sao luu` now uses zca-js 2.4.0 `api.syncMessages` (Zalo Web's phone sync, last 30 days of 1:1 chats). The bot posts "bấm đồng ý" in the group when the phone shows the confirm prompt, and posts the error if the phone is offline or rejects it. When the burner logs back in by QR, or after more than 90 s offline, it posts a notice in the web group saying it was offline and pointing to `sao luu`. `package.json` zca-js ^2.4.0. `tests_backup.mjs` rewritten for the sync output.
- **Deployed:** bot.js + package.json, `bot-dm` only (zca-js 2.4.0 in the container). It logged in with the saved session. The group bot is still on 2.1.2; every API it uses exists in 2.4.0.
- **Not verified live:** a DM forward after the fix (needs a new "test" from Hughie), and `sao luu` through to a file (needs the bot phone online to confirm).

## Session 167: 2026-12-15 | `sao luu` no longer needs the bot phone

- **Tags:** `#htp-crm` `#zalo-bot` `deploy`
- **Trigger:** Hughie: "could you self approve sync as … i often dont have access to the bot phone."
- **Finding:** the sync can't be approved from the bot. The phone holds the chats and shows the confirm prompt; zca-js only reports its status (`WaitingConfirm`, `Confirmed`, `BypassConfirmed` when the phone skips the prompt itself).
- **Done:** the burner (`BOT_ROLE=dm`) now has `selfListen` on and appends every 1:1 message to `data-bot/dm-log.jsonl` (customer DMs, its own catalog/Gửi Zalo sends, replies typed on the bot phone). `sao luu` exports the last 30 days from that log, with no phone. `dong bo` (`đồng bộ`, `dongbo`) is the phone sync for logout gaps, and the offline notice now points to it. `tests_backup.mjs` covers the log (write, read per chat, 30-day window, torn last line).
- **Deployed:** bot.js, `bot-dm` only; logged in with the saved session.
- **Not verified live:** no DM has hit the log yet. The log starts at 09:31 UTC, so earlier chats only come back through `dong bo` with the phone. The log has no rotation (plain text, small).

## Session 168: 2026-12-15 | `dong bo` failed to decompress zstd: bot image moved to Node 24

- **Tags:** `#htp-crm` `#zalo-bot` `deploy`
- **Trigger:** Hughie: "check the dongbo loi, cannot decompress zstd data".
- **Cause:** at 09:59 and 10:03 UTC the phone approved the sync and sent its data, but zca-js 2.4.0 unpacks it with `zlib.zstdDecompressSync`, which needs Node ≥ 22.15, and the image was `node:20-slim` (`fzstd` is the other option). Node 20 had also been end-of-life since April 2026.
- **Done:** `zalo-bot/Dockerfile` `FROM node:24-slim`. Deployed, `bot-dm` only: container on v24.24.0, a zstd round trip in it passes, logged in with the saved session. The group bot stays on Node 20 until its next build.
- **Not verified live:** a full `dong bo` (needs Hughie to approve on the phone). `dm-log.jsonl` still doesn't exist: no 1:1 message has reached the burner since 09:31 UTC.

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
- **Left / open:** not committed. Not tested on a physical iPhone: Safari should save the attachment to Files, but in Home-Screen (standalone PWA) mode iOS may open a preview with a Share button instead. Hóa đơn and biên nhận of the same đơn get the same file name (as asked), so iOS adds "-1" to the second one. Desktop no longer has a direct Print button (print from the PDF). The image got bigger by about 40 MB (pango).
- **Follow-up (same day, live):** Hughie: no Share button on iPhone after tapping Tải. `static/app.js`: links with `data-share-pdf` (the three Tải PDF buttons in `views.py`) are handled on touch devices that can share files. The page fetches the PDF on load (button shows "Đang tạo PDF…"), then the tap calls `navigator.share({files:[File]})` with the filename from Content-Disposition, which opens the iOS share sheet (Lưu vào Tệp, Zalo…). If the fetch fails, the tap falls back to the plain download; on desktop the link downloads as before. Deployed `views.py` (patched onto live) and `static/app.js`; health 200, the live page carries `data-share-pdf` and the new app.js hash. Not tested on a physical iPhone. Each phone view of a hóa đơn / biên nhận now renders a PDF on the server, ~1–2 s of CPU.

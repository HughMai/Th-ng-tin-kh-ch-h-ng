# Enki — Master Architecture & System Map

**Last updated:** 2026-12-13  
**Welcome, AI Partner:** Read this document first. This file is the single source of truth for the entire Enki repository, its active software systems, infrastructure topology, business models, and past venture history.

---

## 1. Executive Summary & Ecosystem Overview

**Enki** is Hughie's (Mai Trung Hiếu) central AI Operating System (AIOS), business codebase, and automation headquarters.

```
                                  ┌───────────────────────────┐
                                  │   Hughie (Mai Trung Hiếu) │
                                  │   Sole Trader ABN 75 676 747  │
                                  └─────────────┬─────────────┘
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 ▼                              ▼                              ▼
      [Core Business: HTP Door]       [Infrastructure & Agents]         [Ventures & Strategy]
      • HTP CRM (crm.hungthanhphat)    • Hostinger VPS ("Hermes")       • Cần Thơ Venture Analysis
      • Sổ Thu Chi (thuchi...)        • Standalone Caddy (ZeroSSL)     • Hormozi Canon (15 books)
      • Zalo Bot Sidecar (zca-js)      • Docker Containers (8 active)   • Strategic Post-Mortems
      • Website (hungthanhphat.vn)    • Off-box Telegram Backups       (Speed-to-Lead, CLO-3D, QR Menu)
      • Google Ads & /lp/* pages       • Hermes Agent (@BaoBei09bot)    
```

### The Three Operating Pillars:
1. **Core Operating Business (Hưng Thành Phát - HTP Door):**  
   Manufacturing and installation of roller shutters (cửa cuốn), sliding doors (cửa kéo), and aluminum glass doors (cửa nhôm kính) based in Cần Thơ, Vietnam. All active production software serves this business.
2. **Infrastructure & Autonomous Agents:**  
   Hostinger VPS (`187.77.133.39`, `Hermes`) hosting production Docker services behind Caddy reverse proxy, automated SQLite backups to Telegram, 4GB swap protection, and personal AI agents.
3. **Strategic Ventures & Business Knowledge:**  
   Regional expansion studies, Hormozi business frameworks, and complete records and post-mortems of past ventures (Speed-to-Lead, CLO-3D, QR Menu).

---

## 2. Master Repository Directory Tree

| Directory | Purpose | Key Files & Modules |
|---|---|---|
| `context/` | **Modular AI context** | `about-me.md`, `about-business.md`, `priorities.md`, `business-htp.md`, `infrastructure.md`, `ventures-history.md` |
| `history/` | **Chronological session ledger** | `sessions.md` (detailed records of all development sessions, files touched, commits, outcomes) |
| `product/` | **Active production software** | `htp-crm/` (CRM, pricing, quoting, Zalo bot), `htp-thuchi/` (daily cash flow book + chấm công / bảng lương thợ) |
| `htp/` | **HTP digital growth & marketing** | `ads/` (Google Ads), `bang-gia/` (PDF generators), `bao-gia-nhom-kinh/` (nhôm kính quote template, .xlsx), `catalog/` (`catalog-htp.pdf`), `brand/` (`logo-htp-door.png`, `dong-phuc/` staff uniform design), `plans/` |
| `agents/` | **AI agent architectures** | `hermes/` (Telegram assistant bot), `claude-worker/`, `session-digest/`, `onboarder/`, `release-keeper/` (Orca bot on this PC: nightly live-vs-git drift check, read-only), `scorecard/` (Orca bot: Monday 08:00 business numbers vs the 4 weeks before, read-only), `page-keeper/` (Orca bot: Tue + Fri 09:00, one real job → hands off visual prep to `bot:HTP Editor` when a job has a before/after pair or 3+ shots and no `_editor/` media yet → pastes verified `htp/video/reels.py handoff` lines into the draft → Facebook, Zalo handoff, Google post, website job page, each published only after Hughie's ok; logs reel performance via `reels.py record`). HTP Editor (Orca bot, no folder here: it follows `.claude/skills/htp-editor/SKILL.md`) cleans door shots via `htp/video/cleanup.py` (Nano Banana / Google Flow Omni/Agent/Veo, preserving camera sound, locking `_editor/selected.json`), makes TRƯỚC/SAU images, picks from 7 editing approaches in `htp/research/video-strategist-2026-12-13/editing-methods.md` (`take`, `match`, `radio`, `sequence`, `hooks`, `animatic`, `pitch`), delegates plans/builds and mandatory SHA-256-locked Astra MP4+audio critic reviews (max 1 auto-revision on FAIL) to ChatGPT Dot on `Shebbu` via `tools/dot_orca.py` to save Claude quota (AI shots allowed as mood, proof stays real, no huashu signature) |
| `references/` | **Knowledge bases & runbooks** | `vps-access.md`, `hermes-setup.md`, `3ms-framework.md`, `hormozi/` (15 books/playbooks) |
| `decisions/` | **Append-only decisions log** | `log.md` (40+ architectural and strategic decisions with rationales) |
| `tools/` | **Operational scripts & utilities** | `system_map.py` (structure fingerprint), `gemini_web.py` (Gemini 4 Neon/Hydrogen browser subscription driver; `accounts` lists the Google accounts in its Edge profile, which image runs move through when one hits the daily cap), `gemini_img.py` (one image from the Gemini web app; `gen` runs in Orca's built-in browser since 10/12), `gemini_orca.py` (Gemini web image generation through the `orca` CLI, in the Orca browser profile holding the Edge profile's Google accounts; used by `gemini_img.py gen` and `htp/ads/nhom-kinh-render/gen_nk_web.py`), `dot_orca.py` (ChatGPT Dot CLI driver through the `orca` CLI in the `Google Ads` Orca browser profile signed into `mth9703@gmail.com`: `status`, `read`, `activity`, `send`, `wait --until`, `choose`, `create --mode cleanup|plan|directions|build --approach auto|take|match|radio|sequence|hooks|animatic|pitch`, `review --channel zalo|facebook+zalo --opening ...` Astra video+audio critic gate writing `.mp4.review.json`, `download`; unit tests in `tests_dot_orca.py`), `adlib.py` (Meta Ad Library keyword search → ads.json, creatives and a contact sheet), `argon_web.py`, `agy_opus.py`, `collect-env.py`, `scripts/pull-backups.ps1` |
| `.claude/skills/` | **Custom agent skills** | `htp-agency`, `htp-review`, `quote-followup`, `content-machine`, `htp-editor`, `outreach`, `hormozi`, `taste-skill` |
| `ventures/` | **Strategic venture analyses** | `2026-07-31-can-tho-venture-analysis.md` |

---

## 3. Active Production Applications Matrix

| Application | Live URL | Code Location | Technology Stack | Deployment Method |
|---|---|---|---|---|
| **HTP CRM** | `https://crm.hungthanhphat.vn`<br>`https://crm.187-77-133-39.sslip.io` | `product/htp-crm/` | Python 3.12 (`python:3.12-slim` image), FastAPI, SQLite WAL, Vanilla JS PWA | `scp` to VPS `/opt/htp-crm/` + `docker compose up -d --build` |
| **Zalo Work Bot** | Containers `htp-crm-bot` (groups, Hughie's own Zalo) + `htp-crm-bot-dm` (strangers, burner SIM), same image picked by `BOT_ROLE` (Internal port 8100) | `product/htp-crm/zalo-bot/` | Node.js, `zca-js` (headless Zalo) | Deployed alongside CRM in `/opt/htp-crm/zalo-bot` |
| **Hóa đơn nháp bot** | Its own Telegram bot (`HOADON_TG_TOKEN`), answers only `TELEGRAM_CHAT_ID`; container `htp-crm-hoadon`, no port (long-polling). **Live since 11/12/2026**: @HoaDonHTPBot, vInvoice login `1800711124_1800711124_bot` (password only in `/opt/htp-crm/.env`) | `product/htp-crm/hoadon.py` | Python, Claude Haiku via OpenRouter, Viettel vInvoice API (two draft endpoints only, never issues) | CRM compose service `hoadon`: `docker compose up -d --build hoadon` |
| **Sổ Thu Chi** | `https://thuchi.hungthanhphat.vn`<br>`https://thuchi.187-77-133-39.sslip.io` | `product/htp-thuchi/` | Python 3.11, FastAPI, SQLite WAL, Independent Auth | `scp` to VPS `/opt/htp-thuchi/` + `docker compose up -d --build` |
| **HTP Website** | `https://hungthanhphat.vn` | `github.com/HughMai/Website-HTP` | Next.js 14 App Router, TypeScript, Tailwind | Vercel git push auto-deploy |
| **NFC Danh Thiếp** | `https://hughmai.github.io/htp-danh-thiep/`<br>`/trung/` `/hieu/` `/hai/` `/duong/` (on printed NFC chips + QR — never rename) | `github.com/HughMai/htp-danh-thiep` (public), local `C:\Users\mth97\htp-danh-thiep` | Static HTML + vCard, Python `build.py` (also print PDFs); art from Nano Banana via `art/gen.sh` → `art/raw/` → `art/web/` | GitHub Pages from `main:/docs` on push |
| **Ads Landing Pages** | `/lp/cua-cuon-can-tho`<br>`/lp/cua-keo-can-tho`<br>`/lp/cua-nhom-kinh-can-tho`<br>`/lp/sua-cua-cuon-can-tho`<br>`/lp/cua-cuon-mitadoor-can-tho` (keyword Final URL of `"cửa cuốn mitadoor"`, Werich › Cua cuon)<br>+10 sitelink pages (list in `lib/lp-data.ts`) | Website repo (`lib/lp-data.ts`, `components/lp/`) | Next.js 14, 1-field Zalo lead capture | Deployed with website |
| **Ads Review Intake** | `https://ads.187-77-133-39.sslip.io` | VPS `/opt/ads-review` | Python script, systemd service | Container `ads-intake` on VPS |
| **Facebook Ads Report + Messenger pings** | Telegram agency group, topic 📘 Facebook Ads (07:05 VN); each new Messenger message → @BaoBei09bot (every minute) | `htp/ads/agent/meta_daily.py` | Python stdlib, Graph API + CRM db read-only | `scp` to VPS `/opt/ads-review/`, `/etc/cron.d/htp-meta-ads` |
| **Hermes Agent** | Telegram `@BaoBei09bot` | `agents/hermes/` | Nous Research Hermes, OpenRouter/NVIDIA API | Docker container on VPS |

---

## 4. Hostinger VPS Infrastructure Topology

```mermaid
flowchart TD
    subgraph Hostinger VPS [Hostinger VPS: Hermes 187.77.133.39 - 4GB RAM + 4GB Swap]
        Caddy["Standalone Caddy Reverse Proxy<br>(container: caddy | /opt/caddy)<br>Automatic ZeroSSL / Let's Encrypt TLS"]
        
        subgraph caddy_shared Network
            CRM["htp-crm-app (Port 8000)<br>FastAPI + SQLite WAL"]
            Bot["htp-crm-bot (Port 8100)<br>zca-js, groups: Hughie's own Zalo"]
            BotDM["htp-crm-bot-dm (Port 8100)<br>zca-js, strangers: burner SIM"]
            ThuChi["thuchi-app (Port 8000)<br>FastAPI + SQLite WAL"]
            Reader["reader-app (Port 8000)<br>Personal PDF Audio"]
            AdsIntake["ads-intake (Port 8080)<br>Search Term Ingestion"]
            
            CRM <-->|Direct API :8100| Bot
            CRM -->|catalog + Gửi Zalo DMs, BOT_DM_URL| BotDM
            BotDM -->|customer replies → web group, /send| Bot
            CRM <-->|GET /api/thu, GET /api/no, POST /api/no/tra (X-Thuchi-Token, Docker network only)| ThuChi
        end
        
        subgraph Background Operations & Backups
            HermesAgent["hermes-agent-1<br>Personal Assistant"]
            Cron["Daily 02:00 Cron<br>(/opt/backup-local.sh)"]
            TelegramBackup["/opt/send-telegram-backup.sh"]
            
            Cron -->|VACUUM INTO| LocalBackups["/opt/backups/*.db.gz<br>(30-day retention)"]
            Cron --> TelegramBackup
        end
    end
    
    Internet["Incoming HTTPS Traffic<br>(Port 80 / 443)"] --> Caddy
    Caddy -->|crm.hungthanhphat.vn| CRM
    Caddy -->|thuchi.hungthanhphat.vn| ThuChi
    Caddy -->|reader.187-77-133-39.sslip.io| Reader
    Caddy -->|ads.187-77-133-39.sslip.io| AdsIntake
    
    TelegramBackup -->|Push .db.gz Documents| TG["Telegram Bot API<br>(@BaoBei09bot -> Hughie Chat 8720641622)"]
    LocalBackups -.->|powershell scripts/pull-backups.ps1| ColdStorage["Local Cold Storage<br>C:\Users\mth97\HTP_Backups"]
```

---

## 5. End-to-End Lead & Production Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor Customer as Prospect / Homeowner
    participant Web as hungthanhphat.vn (Vercel)
    participant CRM as htp-crm-app (FastAPI)
    participant Bot as htp-crm-bot (Zalo)
    participant Group as Workshop Zalo Group
    participant ThuChi as htp-thuchi-app (Sổ Thu Chi)

    Customer->>Web: Enters Zalo phone number on hero / landing page
    Web->>CRM: POST /api/yeu-cau (Phone, Source, Catalog=true)
    CRM->>CRM: Create customer record (status: lead)
    CRM->>Bot: POST /send-catalog (Phone, line = catalog_line(sourcePage))
    Bot-->>Customer: Instant Zalo DM: Greeting + catalog-htp-<cua-cuon|cua-keo|nhom-kinh>.pdf (no single line → full catalog-htp.pdf)
    CRM->>Group: Ping group: "Khách web mới: [Phone] - Đã gửi catalog"
    Note over CRM,Group: If DM delivery fails, alert says "GỌI NGAY"
    
    Note over CRM: Hughie calls customer -> inputs measurements in wizard
    CRM->>CRM: Computes Báo Giá (KH retail formulas)
    CRM->>Customer: Sends PDF/Excel Báo Giá (/bao-gia/{id}/xuat = xlsx; /bao-gia/{id}/pdf = the báo giá on screen with Tải PDF under it as on the biên nhận, ?pdf=1 = PDF via WeasyPrint, shared from a phone; Signature; once money is in (the đơn's after chốt) Đã thanh toán with each khoản dated + Còn lại; VietQR for the 30% tạm ứng (Còn lại once money is in) + thông tin chuyển khoản only when "Kèm mã QR chuyển khoản" is ticked → ?qr=1; không-VAT documents say "Giá chưa bao gồm thuế VAT.")
    
    Customer->>CRM: Confirms order -> One-tap "Chốt"
    CRM->>CRM: Converts to Đơn Hàng (locks Báo Giá)
    CRM->>Customer: Prints Biên nhận at the counter or with the thợ (bien-nhan route; VietQR for Còn lại only with ?qr=1, the "Thêm mã QR chuyển khoản" button, also on every hóa đơn; a đại lý đơn's Đặt trước comes from sổ nợ, newest đơn carrying the balance — store.doc_paid. The Đặt trước / Đã thanh toán row on biên nhận, phiếu tính tiền and báo giá (PDF + xlsx) lists each cọc / thanh toán with its ngày in its label ("cọc 14.000.000đ ngày 30/11/2026; 40.000.000đ ngày 11/12/2026", small type so an A4 page doesn't grow) — store.doc_payments: a đơn's own payments + ĐL sổ nợ money naming it, left off when they don't add up, e.g. sổ nợ money naming no đơn. Hạng mục / VAT / làm tròn changes after chốt post their difference to a ĐL đơn's sổ nợ)
    CRM->>Customer: Prints one Hóa đơn for every đơn of a khách / đại lý (/khach/{id}/hoa-don; ĐL closes on sổ công nợ). Every hóa đơn / biên nhận route also serves `?pdf=1`: a WeasyPrint PDF named "<KHÁCH> - DH<id>.pdf", opened in the share sheet on phones
    CRM->>Workshop: Đơn with cửa kéo → "In sổ xưởng cửa kéo" (/don-hang/{id}/so-xuong, also ?pdf=1): one A4 with sổ cửa / sổ lá / sổ ray máng / sổ U. Trong khóa phải/trái = 1 cánh, empty = 2. Loại ray máng comes from the door's ray_mang choice, then its note or phụ kiện when set to automatic. Widths between 200 mm steps on 2 cánh are picked per line before printing and carried in the PDF link. Numbers from pricing.so_xuong_keo
    CRM->>CRM: Tổng tiền làm tròn lên/xuống or to a tổng typed by hand (POST /bao-gia/{id}/lam-tron before chốt, /don-hang/{id}/lam-tron after, typed tổng in field lam_tron_tay; quotes/orders.lam_tron = rule xuong:100000 or typed difference tay:-24000, applied after VAT by pricing.tong_tien everywhere; phiếu tính tiền and biên nhận print only the rounded TỔNG CỘNG, no Làm tròn row; ĐL sổ nợ gets the difference). A cửa's thành tiền 1 bộ can be typed by hand (is_manual_price = 2)
    CRM->>CRM: Thu tiền on every đơn (Thanh toán panel) and every Công nợ card: khách lẻ into order_payments (POST /don-hang/{id}/thanh-toan, or /thu-du for the server-counted rest; a payment under 10.000đ short of a rounded tổng sets làm tròn, the Thu Chi bớt lẻ rule), đại lý into its sổ nợ (POST /cong-no/{id}/them with order_id, /thanh-toan-du). Every khoản has Sửa (POST /don-hang/{id}/thanh-toan/{pay_id}/sua, /cong-no/{id}/sua/{entry_id}) and Xóa, scoped to its đơn / đại lý
    CRM->>Group: Pings workshop item-by-item (#29.1 Cửa kéo, #29.2 Nhôm kính), with a Google Maps "Chỉ đường" link to the đơn's địa chỉ lắp đặt (orders.dia_chi, else the khách's address). Each morning (GET /bot/digest) the group gets "🚚 LẮP/GIAO HÔM NAY" (every đơn due today/overdue, any stage, đ/c + chỉ đường) before the chờ-sản-xuất list; Hôm nay shows "Sắp lắp/giao · 7 ngày tới"; a khách hẹn lại is moved with "Sửa ngày lắp/giao" on the đơn page (POST /don-hang/{id}/ngay-lap)
    
    Customer->>CRM: Transfers 30% advance deposit via VietQR
    CRM->>CRM: Records payment against order
    ThuChi->>CRM: GET /api/thu (syncs daily revenue)
    ThuChi->>ThuChi: Automatically records payment in Thu ledger
    ThuChi->>CRM: Thu tiền khách: GET /api/no, person picks the đơn / đại lý, POST /api/no/tra (one ref per payment)
    ThuChi->>ThuChi: Ảnh biên nhận on a Chi (quick form, or POST /anh/them/{entry_id} on Sửa; GET /anh/{id} behind login; files in data/anh/). A Chi ≥ 500.000đ from 01/12/2026 without one shows "Thiếu biên nhận" (day row + month list). New photos go to Telegram nightly with the DB backups
```

---

## 6. Fast-Lookup Guide for AI Agents

| If you need to... | Go to this file / location: |
|---|---|
| Understand who Hughie is and his working style | [`context/about-me.md`](file:///context/about-me.md) |
| Understand HTP Door products, door models, and quoting rules | [`context/business-htp.md`](file:///context/business-htp.md) and [`product/htp-crm/BAOGIA-PRICING-LOGIC.md`](file:///product/htp-crm/BAOGIA-PRICING-LOGIC.md) |
| Connect to the VPS, run commands, or deploy services | [`context/infrastructure.md`](file:///context/infrastructure.md) and [`references/vps-access.md`](file:///references/vps-access.md) |
| See past session work, commits, or feature histories | [`history/sessions.md`](file:///history/sessions.md) |
| Understand past venture experiments (Speed-to-Lead, CLO-3D, QR Menu) | [`context/ventures-history.md`](file:///context/ventures-history.md) |
| Review past strategic and architectural decisions | [`decisions/log.md`](file:///decisions/log.md) |
| See what's live on the VPS vs committed vs in the working tree | `python agents/release-keeper/check.py` ([`agents/release-keeper/README.md`](file:///agents/release-keeper/README.md); the Orca bot Release Keeper runs it nightly at 21:00) |
| See last week's orders, cash, công nợ and ads against the 4 weeks before | `python agents/scorecard/scorecard.py` ([`agents/scorecard/README.md`](file:///agents/scorecard/README.md); the Orca bot Monday scorecard posts it Mondays 08:00) |
| Turn a finished job into posts (FB, Zalo, Google, website) | [Page keeper](agents/page-keeper/README.md) uses `agents/page-keeper/job_facts.py`, `htp/content-machine/check_post.py`, `htp/content-machine/publish.py` and `htp/cong-trinh/publish_web.py`. Copy rules live in [`htp/copy-rubric.md`](file:///htp/copy-rubric.md) (backed by [`htp/research/copywriter-2026-12-13/`](file:///htp/research/copywriter-2026-12-13/)). A project's optional `_anh-dang.txt` sets its website cover and gallery order. |
| Plan, script, build, or check short-form vertical videos / reels | [`htp/video/README.md`](file:///htp/video/README.md) (pipeline map + built-reels inventory), [`.claude/skills/htp-editor/SKILL.md`](file:///.claude/skills/htp-editor/SKILL.md) (§4b merges [`htp/research/video-strategist-2026-12-13/`](file:///htp/research/video-strategist-2026-12-13/) F1–F8 formats & 40 viral examples with Hughie's overrides), [`htp/video/editor-style.json`](file:///htp/video/editor-style.json), and `python tools/dot_orca.py` (Dot-first film creation & Astra MP4+audio critic gate). |
| Messenger sales bot (`/fb/webhook`, Facebook ads → CRM lead + callback alerts; replies off since 05/12, and with them off a chat becomes a lead only once a phone number is typed (06/12), `FB_BOT_REPLY=1` turns them on; with `OPENROUTER_API_KEY` the AI answers and follows up; both set on the VPS, so the AI has been live since 07/12; while it answers, Messenger alerts go to Hughie's Telegram, never the Zalo group), Meta setup | [`product/htp-crm/README.md`](file:///product/htp-crm/README.md) → Messenger bot; `messenger.py`, `messenger_ai.py` + `messenger_ai.md`; research + roadmap for a grounded, tested bot on Messenger and Zalo: `product/htp-crm/CHAT-BOT-RESEARCH-2026-12-08.md` |
| Pull down fresh database backups from the VPS | Run `powershell -ExecutionPolicy Bypass -File .\scripts\pull-backups.ps1` |
| Check HTP website brand rules and warranty policies | `C:\Users\mth97\Website-HTP\CLAUDE.md` |
| Look up Hormozi business frameworks (offers, pricing, closing, leads) | [`references/hormozi-playbook.md`](file:///references/hormozi-playbook.md) and [`references/hormozi/`](file:///references/hormozi/) |
| Check issued VAT invoices (Viettel vInvoice), quarterly tax dates and rules, open questions for the kế toán | [`references/thue-hoa-don.md`](file:///references/thue-hoa-don.md) |
| Draft a VAT invoice from a phone message or báo giá PDF (Telegram → vInvoice nháp → PDF back) | [`product/htp-crm/hoadon.py`](file:///product/htp-crm/hoadon.py), README "Hóa đơn nháp bot" |

---

## 7. Mandatory Protocol for Future AI Agents

1. **Orientation First:** Always read this file (`SYSTEM-MAP.md`) and [`CLAUDE.md`](file:///CLAUDE.md) before writing code or executing commands.
2. **Surgical Precision:** Touch only what is requested. Never perform broad speculative refactoring. Match existing conventions (FastAPI, SQLite WAL, vanilla JS, Tailwind).
3. **VPS Cleanliness:** The VPS is a production environment. Always check local tests before deploying. Back up databases using `/opt/backup-local.sh` before schema or data migrations.
4. **Session Wrap-Up Rule:** When completing a major feature, bug fix, refactor, or deployment:
   - Append an entry to [`history/sessions.md`](file:///history/sessions.md).
   - Update `SYSTEM-MAP.md` if directories, ports, or containers changed.
   - If a significant strategic choice was made, record it in [`decisions/log.md`](file:///decisions/log.md).


# HTP System Map — files, website, CRM, Zalo bot, VPS

**Last updated:** 2026-11-12 (after the Zalo-catalog + ad-landing-page deploy).
**Read this first** before touching the website, the CRM, the Zalo bot or the VPS.
**Keep it current:** any session that changes them updates this file, adds a line to
the changelog at the bottom, then runs `python tools/system_map.py --stamp`.
A Stop hook in `.claude/settings.local.json` runs `tools/system_map.py --check` after
every turn. It blocks the turn from ending when the structure has changed since the last
stamp: files, routes, components, API and bot endpoints, env var names, containers, crons
and HTP skills. VPS-only changes can't be detected from here, so log those by hand.
Secrets are never written here, only where they live.

---

## 1. How a lead travels (today)

```
Google Ads / search / Zalo / FB
        │
        ▼
hungthanhphat.vn (Vercel)
  ├─ Zalo card in the hero  ─┐   one field: the Zalo number
  ├─ bottom Zalo bar         ├─→ POST /api/contact  (app/api/contact/route.ts)
  ├─ CTA band / closing form ┘        ├─ Telegram bot  (TELEGRAM_*)
  ├─ Gọi (tel:) / Zalo chat links     ├─ email via Resend (NOTIFY_EMAIL)
  │   → GA4 + Google Ads conversions  └─ CRM: POST /api/yeu-cau (X-Web-Token), catalog: true
  │                                            │
  ▼                                            ▼
crm.hungthanhphat.vn  (FastAPI, VPS)  → customer "lead" + nhắc việc
                                         └─ background _deliver_catalog
                                              ├─ bot POST /send-catalog → Zalo DM: text + catalog-htp.pdf
                                              │   (retry once after 90s; max 30/day; not twice in 24h per number)
                                              ├─ touch "zalo_api" logged on the customer (sent / why not)
                                              └─ ping to the "Khách hàng qua web" group: name + phone + status (never VND)
Family calls back → báo giá in the CRM → chốt → đơn hàng → hợp đồng (.docx)
```

The customer is a stranger to the bot's Zalo account, so the catalog only arrives if
their Zalo accepts messages from strangers. The website success message says so; if the
send fails the group ping says "GỌI NGAY". Replies to the bot are forwarded to the
"Khách hàng qua web" group (amounts masked).

**Two Zalo groups (since 12/11/2026):**
- **Hưng Thành Phát** (`GROUP_THREAD_ID`): production only. New-order pings (đơn hàng sản xuất), the morning CHỜ SẢN XUẤT list, `viec` / `xong N`.
- **Khách Hàng qua web** (`WEB_GROUP_THREAD_ID`): everything customer-facing. Website leads, catalog status, customer replies to the bot, the morning 💬 CHĂM SÓC KHÁCH list, `nhac`.
- A command typed in the wrong group gets a one-line pointer to the right one. If `WEB_GROUP_THREAD_ID` is unset, web messages fall back to the main group.

---

## 2. Where everything lives

| Thing | Live | Code / files | Deploy |
|---|---|---|---|
| Website | https://hungthanhphat.vn (Vercel project `hughie-s-projects/website-htp`) | github.com/HughMai/Website-HTP | push to `main` → Vercel auto-deploys |
| Google Ads landing pages | 14 pages under `/lp/` (noindex): 4 ad pages (`cua-cuon-can-tho`, `cua-keo-can-tho`, `cua-nhom-kinh-can-tho`, `sua-cua-cuon-can-tho`) + 10 sitelink pages; registry `htp/ads/landing-pages.md` | website `lib/lp-data.ts` + `components/lp/` | with the website |
| CRM | https://crm.hungthanhphat.vn (fallback `crm.187-77-133-39.sslip.io`) | `Enki/product/htp-crm/` | scp + `docker compose up -d --build` (§5) |
| Zalo bot | container `htp-crm-bot` (no public URL; CRM calls it on the Docker network) | `Enki/product/htp-crm/zalo-bot/bot.js` | with the CRM |
| Sổ Thu Chi | https://thuchi.187-77-133-39.sslip.io (`thuchi.hungthanhphat.vn` has no DNS record, §9) | `Enki/product/htp-thuchi/` | its own CLAUDE.md |
| Google Ads search-term intake | https://ads.187-77-133-39.sslip.io (container `ads-intake`) | `/opt/ads-review` on the VPS | on the box |
| VPS "Hermes" | `root@187.77.133.39` | — | §7 |
| Catalog PDF the bot sends | `/opt/htp-crm/data-bot/catalog-htp.pdf` | built from `Enki/htp/catalog/` | scp the PDF (§6) |
| Logo (from 12/11/2026) | navbar, footer, ad pages, JSON-LD | master `Enki/htp/brand/logo-htp-door.png`; website `components/Logo.tsx` | — |

---

## 3. HTP files in Enki (`C:\Users\mth97\Enki`)

### `htp/` folders
| Folder | What |
|---|---|
| `ads/` | Google Ads: `README.md`, `SETUP-RUNBOOK.md`, `conversion-plan-2026-11-11.md` (the ad-page plan), `sitelink-landing-plan-2026-11-12.md` (one `/lp` page per sitelink), `lp-hormozi-rebuild-2026-11-13.md` (all 14 `/lp` pages on the Value Equation: proof line, outcome + time H1, ticked guarantees under every ask, review wall), `price-gate-2026-11-13.md` (row prices hidden site-wide, one "từ" price per family, full list by Zalo; sticky call header on `/lp`), `lp-offer-2026-11-14.md` (proposal: the offer behind the 14 `/lp` pages, Hormozi's Grand Slam Offer as "Lịch Lắp Kịp Tết" + 3 ĐÚNG; H1 + sub per page, the documents to show, ⚠️ new promises with Dad's questions in Vietnamese; shipped 14/11 as `f33fc89` without the Tết parts, together with Session 19), `lp-why-us-2026-11-14.md` (brainstorm: the "why choose HTP" section, as a 6-question buyer's checklist answered with live claims that replaces the 3 ĐÚNG block; 7 ideas, ⚠️ items gated on Dad; no comparison with other businesses), `lp-swipe-file-2026-11-13.md` (26 door/shutter/window ad landing pages from 8 countries, 10 ranked moves for HTP, hook bank; screenshots in `lp-swipe-2026-11/`), **`landing-pages.md` (living registry of the 14 `/lp` pages: element IDs, tracking, change log, test protocol and test log; control snapshots in `lp-snapshots/<date>/`)**, `video-review-2026-11-13.md` (ads + pages scored against Sabri Suby's 9 Google Ads hacks), `lp-photo-places-2026-11-13.md` (the `/lp` job photos still missing a place and month for their captions; for Hughie and Dad to fill in), keyword / negative / RSA CSVs, `agent/`, `launch/`. Account "Werich" 214-275-7239. `100-leads-plan-2026-11-13.md` (proposal: four campaigns split by intent and area, installs across the delta in waves, repairs Cần Thơ only, Meta as a second engine, budget ladder with gates). |
| `bang-gia/` | Price-list generator → `bang-gia-khach-le.pdf` (retail) and `bang-gia-dai-ly.pdf` (dealer, never to customers). `gia_lap_giao.py` → `gia-lap-giao.xlsx`: one sheet with giá lắp (KH) + giá giao ĐL for every catalog item, yellow blanks for hand entry (dealer prices inside — internal only). |
| `bao-gia-nhom-kinh/` | Nhôm kính báo giá template: `generate.py` → `bao-gia-nhom-kinh-HTP.xlsx` + `.pdf` (A4, 1 page). HTP header, drawings of cửa đi 4 / 2 / 1 cánh + cửa sổ 2 cánh, live formulas incl. "Bằng chữ" (hidden `doc_so` sheet). Prices from CRM `pricing.py` (KH, Nhôm Nhập). |
| `catalog/` | Retail catalog generator → `catalog-htp.pdf` (the file the bot sends; khách lẻ prices only). |
| `brand/` | `logo-htp-door.png`, the master logo. Drawn on white: use it on white or a white tile. `hero-concepts/` (13/11/2026): three local HTML mockups for a storefront-led homepage opening (A full-bleed storefront, B roller-door band + door that rolls up onto the shop + "21 năm" block, C split with the Zalo form) plus `a-bang-hieu-v2.html` (A revised: cropped/toned `storefront-v2.jpg`, short line under the name, Mitadoor dealership, then/now block with `old-shop.jpg` from 105 Đường 3/2); not on the site. |
| `cong-trinh/` | Source job photos (the website's `public/cong-trinh/` is built from these). |
| `content-machine/` | Post pipeline: `inbox/ → queue/ → posted/`, `ingest.py`, `publish.py`. |
| `flyers/`, `page-qr/`, `review-qr/` | Print flyers (A4/A5) and QR codes. |
| `ho-so-thanh-toan/` | Papers business customers (banks, companies) ask for: biên bản nghiệm thu khối lượng hoàn thành (A4) + phiếu thu (Mẫu 01-TT, TT133; no thủ quỹ; A5). `make_ho_so.py --blank` → `mau/` (blank forms); `make_ho_so.py jobs/<job>/job.json` → a filled DOCX + PDF set in that job folder. `README.md` explains the job.json fields. First job: `jobs/2026-10-23-shb-hd31/` (SHB, HĐ GTGT 31, 1.400.000đ, with the signed phiếu thu scan). Replaces `phieu-thu/`. |
| `research/` | SERP / AI-mode / Maps-rank snapshots (`serp-snapshot.sh`, `maps-rank-snapshot.sh` → `maps-rank-<date>.txt`), ad-library pulls (`ad-library-vn-2026-08.*` Vietnam; `ad-library-world-2026-11.csv` 1,646 door ads in 19 countries), `lp-swipe-captures-2026-11.json` (structure of 48 ad landing pages), price research. |
| `video/` | Ad and reel builds (`build_ad.py`, `build_reel.py`, Veo prompts). |
| `ai-images/` | AI-generated images. |

### `htp/` documents (by purpose)
- **Plans:** `3x-plan-2026-11-13.md` (24-month plan to 3× revenue, proposal), `tin-binh-an-campaign-2026-11-14.md` (Tết gift campaign aimed at children living away, proposal), `growth-plan.md` (master), `search-domination-plan.md`, `paid-acquisition-plan.md`, `client-acquisition-sprint.md`, `aeo-plan-2026-11-07.md`, `content-agent-plan.md`, `referral-program.md`, `reactivation-campaign.md`, `repair-offer.md`
- **Market and competitors:** `competitor-analysis.md`, `competitor-copy-teardown.md`, `competitor-pricing.md`, `market-visibility-2026-11-05.md`, `geo-analysis-2026-11-19.md` (AI-search readiness 61/100, follow-up to `aeo-plan-2026-11-07.md`), `LOCAL-SEO-ANALYSIS-hungthanhphat.vn.md` (local SEO 64/100 on 19/11: NAP/schema/doorway audit, top-10 actions, schema patch), `visibility-check-2026-11-16.md` (SEO + GBP + Google Ads read-only check: performance, ad presence, indexing, ranked to-do), `onpage-vs-competitors.md`, `backlink-analysis.md`, `seomator-audit-2026-08-09.md`, `serp-measurement-2026-08-09.md`
- **Copy and brand:** `copy-rubric.md` (anti-slop gate for all public copy), `product-marketing.md`, `fb-copy.md`, `gbp-copy.md`, `social-pack.md`, `ANIMATION-BRIEF.md`
- **Listings, GBP, Facebook:** `gbp-maps-ranking.md` (**GBP change log + Maps/Search-pack rank tracker; append a column every check**), `gbp-seo-audit.md`, `gbp-redressal-pack.md`, `map-listings-pack.md`, `submission-pack.md`, `fb-page-cleanup.md`, `fb-follower-sprint.md`, `fb-page-backup-2026-08-07.json`
- **Dealers:** `dealer-kit.md`, `dealer-outreach-messages.md`, `dealer-targets.csv`
- **Operations:** `operations-discovery.md` (+ `-vi`), `territory-map.csv` + `territory-map-huong-dan.md`, `acquisition-proof.md`, `gia_them.py`
- **Archive:** the July access page is `archives/htp-ACCESS-2026-07-19.md` (`htp/ACCESS.md` now points here).

### Elsewhere in Enki
- `product/htp-crm/` — CRM + Zalo bot (§5, §6). Rules: its `CLAUDE.md`, `DESIGN.md`, `ZALO-BOT-PLAN.md` (locked bot decisions), `BAOGIA-PRICING-LOGIC.md`, `BACKUP-RUNBOOK.md`.
- `product/htp-thuchi/` — Sổ Thu Chi app.
- `references/vps-access.md` — SSH recipe for this Windows box; `references/landing-page-5-levers.txt`; `references/transcripts/` (Jono Catliff videos).
- `decisions/log.md` — append-only decisions.
- `.claude/skills/` — HTP skills: `htp-agency` (campaign agents), `htp-review` (GBP review replies), `quote-followup`, `content-machine`, `outreach`, `hormozi`.
- `agents/hermes/.env` — VPS root password (`VPS_root_password`), gitignored.

---

## 4. Website (`HughMai/Website-HTP`)

- **Stack:** Next.js 14 App Router, TypeScript, Tailwind, Vercel. Rules: the repo's `CLAUDE.md` (warranty phrase is a HARD RULE; brand constants only from `lib/site-data.ts`) and `DESIGN.md` (navy + amber, Inter, logo rule).
- **Deploy:** work on a branch in a worktree → `git push origin <branch>` (Vercel preview; check the commit status is green) → `git push origin <branch>:main` (fast-forward) → production.
- **Worktrees:** one per task, all sharing one git dir. See them with `git -C C:\Users\mth97\Website-HTP worktree list`. Live = `origin/main` (`a92bc61` on 14/11, deployed from `Website-HTP-lp-hormozi`, branch `feat/lp-local-proof`). Before reusing a worktree, check its branch is merged: `git merge-base --is-ancestor <branch> origin/main`.
- **Routes:** home `/`; products `/cua-cuon-can-tho`, `/cua-cuon-nhom-can-tho`, `/cua-cuon-nha-xuong-can-tho`, `/cua-keo-can-tho`, `/cua-keo-thep-can-tho`, `/cua-nhom-kinh-can-tho`, `/lan-can-nhom-kinh-can-tho`, `/phu-kien-cua-cuon-can-tho`; services `/lap-dat-cua-cuon-can-tho`, `/sua-chua-cua-cuon-can-tho`; districts `/cua-cuon-{binh-thuy,cai-rang,ninh-kieu,o-mon,thot-not}`; prices `/bao-gia-cua-cuon-can-tho`, `/bang-gia-{cua-keo,cua-nhom-kinh,phu-kien}-can-tho`; `/san-pham`, `/cong-trinh` (+ `[slug]`), `/blog` (+ 3 posts), `/chinh-sach-bao-mat`; ad pages `/lp/[slug]`.
- **API:** `app/api/contact/route.ts` (every lead form); `app/api/weekly-gbp-post` (Vercel cron, Monday 01:00 UTC).
- **Lead UI:** `components/LeadForm.tsx` (one field, the Zalo number, `catalog: true`) · `components/ZaloQuoteCard.tsx` (white card in the hero of 18 landing pages and the install ad pages) · `components/ZaloStickyBar.tsx` (the same field as a bottom bar once the card scrolls away; hides for other forms; replaces the 3-button bar while up) · `hooks/useLeadSubmit.tsx` (transport, honeypot, Turnstile, Google Ads conversion) · `components/StickyCallBar.tsx` / `FloatingContact.tsx` (site-wide phone bar and desktop rail; both off on `/lp/*`).
- **Ad pages:** `components/lp/AdLanding.tsx`, `BrandBar.tsx` (the band that opens every page: logo, trust line, Google score, call) + `CompactBar.tsx` (slim bar once it scrolls away), `ShopStory.tsx` (the storefront sign section, also on the homepage), `QuoteSheet.tsx` (desktop sheet, button = the form's label), `LpStickyBar.tsx` (repair page bar), `Proof.tsx` (rating + real review line). Homepage: `components/sections/HomeBrandBand.tsx` + `Navbar overBrandBand` (14/11).
- **Data:** `lib/site-data.ts` (SITE constants), `lib/lp-data.ts` (ad-page copy, 3 ĐÚNG, prices computed from `lib/bang-gia-data.ts`), `lib/reviews.ts` (real Google reviews; "Mai Hugh" never on ad pages), `lib/cong-trinh-data.ts` (job photos), `lib/attribution.ts` + `lib/track.ts` (UTM / gclid, GA4 and Ads events).
- **Vercel env var names:** `NEXT_PUBLIC_SITE_URL`, `CRM_WEBHOOK_URL`, `CRM_WEBHOOK_TOKEN` (= CRM `WEB_LEAD_TOKEN`), `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `RESEND_API_KEY`, `NOTIFY_EMAIL`, `NEXT_PUBLIC_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY`, `NEXT_PUBLIC_GA_MEASUREMENT_ID`, `NEXT_PUBLIC_GOOGLE_ADS_ID`, `NEXT_PUBLIC_GOOGLE_ADS_LABEL_{CALL,FORM,ZALO}`, `NEXT_PUBLIC_META_PIXEL_ID`, `ANTHROPIC_API_KEY`, `CRON_SECRET`, `GBP_SENDER_EMAIL`, `GBP_RECIPIENT_EMAIL`.
- **Tests (local):** build and serve on port 3100 with the e2e env (see `playwright.config.ts`), then `rtk proxy npx playwright test` (123 tests on 12/11).
- **Gotchas on this PC:** the RTK hook rewrites `npx next start`, so use `node node_modules/next/dist/bin/next start -p 3100`. Playwright output needs `rtk proxy`. Git Bash turns a `/` argument into `C:/Program Files/Git/`, so set `MSYS_NO_PATHCONV=1`. `python -I` ignores `PYTHONIOENCODING`.

---

## 5. CRM (`Enki/product/htp-crm`)

- **Files:** `app.py` (FastAPI routes, lead API, catalog job, bot calls), `store.py` (SQLite schema + additive migrations on startup), `views.py` (all HTML), `baogia.py` (báo giá PDF/xlsx), `hopdong.py` (hợp đồng .docx), `doc_draw.py` (hình minh họa: each hạng mục's elevation drawing, SVG for the HTML documents, Pillow PNG for the xlsx; imported by `baogia.py`), `pricing.py`, `templates_vi.py`, `zalo_client.py`, `static/` (CSS/JS/PWA), `zalo-bot/`.
- **Public endpoints:** `/yeu-cau`, `/yeu-cau/cam-on`, `/login`, `/health`, `POST /api/yeu-cau` (website leads, header `X-Web-Token`). Everything else needs the family login.
- **Other APIs:** `GET /api/thu` is the money-in feed for Sổ Thu Chi (server-to-server, header `X-Thuchi-Token` = `THUCHI_TOKEN`, read-only). `GET /api/khach/tim` is the customer type-ahead in the intake wizard (family session).
- **Sổ Thu Chi "trừ nợ" (live 21/11):** `GET /api/no` lists who still owes (KH đơn with a balance + ĐL with a balance; only the last 3 phone digits leave the CRM). `POST /api/no/tra` takes one payment off a đơn (`order_payments`, cọc or thanh toán) or a đại lý (`debt_entries`). Same `X-Thuchi-Token` header, and both refuse anything that came through Caddy (`X-Forwarded-For`), so only the Docker network reaches them. Each payment carries a `ref` (unique index on both tables), so a double tap or retry is a no-op. Test: `tests_smoke_api_no.py`.
- **Lead copilot (uncommitted, not deployed):** `POST /api/leads/{customer_id}/ack`, `POST /api/leads/{customer_id}/called`, `GET /api/leads/media/{event_id}` (lead photos), `POST /api/leads/{customer_id}/quote-drafts/{draft_id}/log-actual`; `POST /api/internal/sla/tick` (header `X-Internal-SLA-Token` = `INTERNAL_SLA_TOKEN`), polled every 30 s by `worker_lead_sla.py` for 15-minute Telegram escalations. `copilot_quote.py` drafts quotes from `pricing.py`; `guardrails.py` blocks trọn gói / VietQR / public warranty wording. Plan: `LEAD-COPILOT-RESHAPE.brief.md` + `.plan.md`. Before deploy: `/ack` has no `_guard` login check, and `sla/tick` is open when `INTERNAL_SLA_TOKEN` is unset.
- **Settings:** `/opt/htp-crm/.env` (names: `FAMILY_PASSWORD`, `SESSION_SECRET`, `WEB_LEAD_TOKEN`, `BOT_URL`, `BOT_TOKEN`, `GROUP_THREAD_ID`, `WEB_GROUP_THREAD_ID`, `CRM_URL`, `DB_PATH`, `DIGEST_HOUR/MINUTE`, `PUBLIC_HOSTNAME`, `THUCHI_TOKEN`, `ZALO_*`, `COOKIE_INSECURE`). Optional with defaults: `CATALOG_RETRY_S`, `CATALOG_DAILY_MAX`, `CATALOG_HOTLINE`, `CATALOG_ZALO`, `COMPANY_*`, `CONTRACT_A_*`.
- **Database:** `/opt/htp-crm/data/htp.db` (SQLite). The báo giá signature is `data/chu-ky.png`.
- **Tests:** `for t in tests_smoke*.py; do PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe $t; done` (35 pass on 12/11; 40 on 21/11 for the live code. On the working tree, the uncommitted lead copilot work fails `tests_smoke_catalog.py` and `tests_smoke_webleads.py`).
- **Deploy runbook** (`V` = the `references/vps-access.md` SSH recipe):
  1. Run the smoke tests.
  2. Back up on the box: `docker exec htp-crm-app python -c "import sqlite3; sqlite3.connect('/app/data/htp.db').execute(\"VACUUM INTO '/app/data/predeploy.db'\")"`, then move it to `/root/htp-crm-predeploy/htp-<ts>.db` and `tar czf /root/htp-crm-predeploy/code-<ts>.tgz --exclude=./data --exclude=./data-bot --exclude=./backups -C /opt/htp-crm .`
  3. Upload: `scp app.py store.py views.py templates_vi.py pricing.py baogia.py doc_draw.py zalo_client.py hopdong.py requirements.txt .dockerignore V:/opt/htp-crm/`, plus `scp -r static V:/opt/htp-crm/` and `scp zalo-bot/bot.js V:/opt/htp-crm/zalo-bot/`
  4. `ssh V 'cd /opt/htp-crm && docker compose up -d --build && docker compose ps'`
  5. Verify: `https://crm.hungthanhphat.vn/login` returns 200; `docker logs --tail 20 htp-crm-app` and `htp-crm-bot` look clean.
  - **Rollback:** untar the code tarball over `/opt/htp-crm`, rebuild. For data, stop the app and copy the snapshot back to `data/htp.db`.
- **Safe-deploy check used on 12/11:** download the snapshot to `backups/` (gitignored), boot the new code against a copy with FastAPI `TestClient`, GET every page, post a test lead. Delete the copy afterwards.
- **`.dockerignore`** (shipped 12/11) keeps `data/`, `data-bot/` (Zalo login), `backups/` and `.env` out of the image. Before that, every build copied them in.

---

## 6. Zalo bot (`htp-crm-bot`)

- **What:** zca-js (unofficial personal-account API). It posts to two groups (see §1): production to Hưng Thành Phát, customer-facing to Khách Hàng qua web. It also sends the website catalog DM.
- **Group IDs:** the bot's `/groups` endpoint lists the groups it's in; `current` = main, `web` = web group.
- **Endpoints** (internal, `X-Bot-Token`): `/health`, `/send` (group), `/send-dm`, `/send-catalog` (find the user by phone → text + PDF), `/qr` (login QR for the CRM's `/zalo` page), `/groups` (list groups, used to set `GROUP_THREAD_ID`).
- **Files:** `/opt/htp-crm/data-bot/` holds `creds.json` (the login session; never copy it anywhere), `catalog-htp.pdf` (6 MB, uploaded 12/11), `qr.png`, `last-digest.txt`.
- **Account:** the bot's own Zalo account (set up as "Hưng Thành Phát Door" per Hughie, 12/11/2026). Never open it on Zalo Web/PC elsewhere, or the session drops. If logged out, rescan the QR from the CRM's `/zalo` page.
- **New catalog:** rebuild `Enki/htp/catalog/catalog-htp.pdf`, then `scp` it to `/opt/htp-crm/data-bot/catalog-htp.pdf`. No restart needed.
- **Locked rules:** `product/htp-crm/ZALO-BOT-PLAN.md`. Never any VND in group messages.
- **Logs:** `ssh V 'docker logs htp-crm-bot --since 1h'`. A healthy start shows `Logged in as …`, `bot ready — loggedIn=true`, `listener connected`.

---

## 7. VPS — Hostinger "Hermes" (`root@187.77.133.39`)

- **Access:** password in `Enki/agents/hermes/.env` (`VPS_root_password`). Non-interactive SSH recipe in `references/vps-access.md`.
- **Containers (12/11):**

| Container | What |
|---|---|
| `htp-crm-app` | CRM (FastAPI) — `/opt/htp-crm` |
| `htp-crm-bot` | Zalo bot (node, zca-js) — `/opt/htp-crm/zalo-bot` |
| `thuchi-app` | Sổ Thu Chi — `/opt/htp-thuchi` |
| `ads-intake` | Google Ads search-term intake — `/opt/ads-review` |
| `speed-to-lead-app-1` / `speed-to-lead-caddy-1` | Speed-to-lead demo + the shared Caddy (owns 80/443) |
| `reader-app` | Personal PDF read-aloud — `/opt/reader` |
| `hermes-agent-5c1k-hermes-agent-1` | Hermes agent |

- **Domains (Caddy, `/opt/speed-to-lead/Caddyfile`):** `crm.hungthanhphat.vn`, `thuchi.hungthanhphat.vn`, plus `*.187-77-133-39.sslip.io` fallbacks for crm, thuchi, reader and ads. Reload: `docker exec speed-to-lead-caddy-1 caddy reload --config /etc/caddy/Caddyfile`.
- **`/opt` also has:** `htp-leads/htp-agency` (agency lead files, Telegram notifier, `secrets.env`), `claude-worker/` (queue runners for Claude tasks), `claude-roll/` (timer that refreshes the Claude 5-hour window), `google/chrome`, `backups/`.
- **Schedules:**
  - cron 02:00 runs `/opt/backup-local.sh`, which writes daily gzip snapshots of the CRM and Thu Chi DBs to `/opt/backups/` (same disk only).
  - cron prunes Docker builder/images.
  - `ads-review.path` runs Claude's read when the Ads script drops a payload.
  - `claude-roll.timer` fires every 5 hours.
- **Pre-deploy snapshots:** `/root/htp-crm-predeploy/` (latest `*-20261112-023025`). Older ad-hoc DB copies sit in `/opt/htp-crm/data/*.db`.

---

## 8. Other accounts

- **Google Ads** 214-275-7239: 2 campaigns since 15/11. `Werich` (installs, miền Tây, Manual CPC) and `SUA-CT` (repairs, 10 km, ₫4k cap). Links and settings: `htp/ads/SETUP-RUNBOOK.md`, 2026-11-15 block. Conversions: call / form / Zalo labels in Vercel env. Each ad's Final URL is its own `/lp/*` page (utm tags kept). The GBP is linked as an account-level location asset (source "Business Profile: mth9703@gmail.com – All locations"; see it under Assets → Asset type: Location, not in the all-assets view). Sitelinks are ad-group level (19 total), each to its own /lp page (14 pages: one per ad group plus one per sitelink, `lib/lp-data.ts`), never the ad's own page, all tagged `utm_content=sitelink`. Browser access: `playwright-cli -s=ads open <url> --browser=msedge --headed --persistent` (saved login, account mth9703).
- **Google Search Console:** `hungthanhphat.vn`, verified, sitemap submitted.
- **Google Business Profile:** weekly post via the Vercel cron; review replies via the `/htp-review` skill.
- **Telegram + email (Resend):** every website lead. ⚠️ The old Jotform (`form.jotform.com/261988351543062`) is DNS-blocked in VN; do not use it.

---

## 9. Open items (as of 2026-11-12)

- [x] Real catalog send: tested live with real number, PDF delivered to Zalo DM, group alert dispatched (2026-11-12).
- [x] 4 Google Ads + sitelinks point at `/lp/*` (2026-11-12, Hughie: Dad agreed to **đúng hẹn**); `hopdong.py` Điều 3 now carries the 1%/day, max 10% clause.
- [ ] Top up Ads funds: ₫46,256 left on 16/11 at 16:20 (under a day at ₫200,000/day + VAT), auto-reload off.
- [ ] `hungthanhphatdoor.com` (old site, #2–3 on the brand search) expires **24/11/2026** (RDAP, registrar P.A. Việt Nam): renew, then 301 to hungthanhphat.vn.
- [ ] Search Console (16/11): only 22 of 148 pages indexed; `/cua-cuon-can-tho`, `/san-pham`, `/cong-trinh`, `/phu-kien-cua-cuon-can-tho` and 120 job pages "Discovered – currently not indexed". Indexing requested 16/11 for those 4 + `/cua-cuon-nhom-can-tho`, `/bang-gia-cua-keo-can-tho` (`htp/visibility-check-2026-11-16.md` §7). Re-inspect ~23/11.
- [ ] Enki: live CRM `app.py`/`store.py` = HEAD `9358bf3` + the 21/11 trừ nợ change (uncommitted, also in the working tree). The working tree's lead copilot work (§5) is not live: don't scp the working tree without checking it.
- [ ] `thuchi.hungthanhphat.vn` has no DNS record (found 21/11; `crm.` resolves). Add an A record `thuchi → 187.77.133.39`; until then Sổ Thu Chi is at `https://thuchi.187-77-133-39.sslip.io`.
- [x] Off-box backup: automated Telegram dispatcher (`/opt/send-telegram-backup.sh`) delivers daily `.db.gz` to Hughie (`@BaoBei09bot`) + local pull script (`scripts/pull-backups.ps1`) verified.
- [x] Favicon: generated from master logo with clean square door glyph tile (`favicon.ico`, `favicon-32.png`, `favicon-192.png`, `logo-512.png`).
- [x] Site copy: menu price updated to start at 1.200.000đ/m² matching the catalog price floor; 30% deposit unified.
- [ ] Review cleanup: the "Mai Hugh" test review is still on the homepage and the GBP.
- [ ] Báo giá export (found 14/11): `baogia.py:528` prints "bảo hành chính hãng **[XX] tháng**" on every quote. Its terms section has no install date and no đúng hẹn line; only the công ty `hopdong.py` carries that. Dad sets the warranty term (`htp/ads/lp-offer-2026-11-14.md` §5.3, §6).
- [ ] Bot (found 14/11): a photo a customer sends to the bot reaches "Khách Hàng qua web" only as the text "[ảnh, tệp hoặc sticker]" (`zalo-bot/bot.js:147`). Relay the image before any page promises "gửi ảnh, 30 phút có giá".

---

## Changelog

- **2026-11-12** — Map created (replaces `htp/ACCESS.md`, 2026-07-19). Deployed:
  - website `710d4ea`: ad pages, one-field Zalo form site-wide, hero Zalo card + bottom Zalo bar on 18 pages, HTP DOOR logo;
  - CRM + bot: catalog send, `hopdong.py`, other sessions' CRM work, `.dockerignore`;
  - catalog PDF to `data-bot/`.
  - Added `tools/system_map.py` (structure fingerprint) and its Stop hook in `.claude/settings.local.json`; first stamp taken.
- **2026-11-12 (later)** — Split the bot across two Zalo groups: Hưng Thành Phát is production only; website leads, catalog status, customer replies and chăm sóc khách moved to "Khách Hàng qua web" (`WEB_GROUP_THREAD_ID=530109545171581456` in `/opt/htp-crm/.env`). Deployed CRM + bot; pre-deploy backups in `/root/htp-crm-predeploy/*-20261112-063303` (includes the old `.env`).
- **2026-11-12 (evening)** — Google Ads switched to the ad pages: 4 ads' Final URLs → `/lp/*`; sitelinks rebuilt (9 new cross-links to `/lp/*`, 6 unlinked that went to `/cong-trinh`, `/san-pham` or were disapproved, motor link moved from a blog post to `/sua-chua-cua-cuon-can-tho`, `utm_content=sitelink` on all 19). `hopdong.py` Điều 3 = đúng hẹn clause, deployed (old file: `/root/htp-crm-predeploy/hopdong.py-20261112-dunghen`). Fixed CRLF in `/opt/backup-local.sh`, which would have broken the 02:00 cron (CRLF copy: `/root/backup-local.sh.crlf-20261112`); added root `.gitattributes` (`*.sh eol=lf`).
- **2026-11-12 (night)** — Added `htp/ads/sitelink-landing-plan-2026-11-12.md`: 10 of the 19 sitelinks still land on SEO pages; the plan gives each its own `noindex` `/lp/*` page. Deployed to `main` (`8c3a03d`, `4f63964`, `8af8039`, `678c786`; e2e 145/145, CI green): 10 more noindex /lp pages, one per sitelink; catalog terms applied (motor + remote 3,3–5,5tr, bình "Liên hệ", đo miễn phí nội thành). All 19 sitelinks now land on /lp/*; the 10 edited ones went back to review.
- **2026-11-13** — Added `htp/3x-plan-2026-11-13.md`: 24-month plan to 3× logged revenue (474M → 1,42 tỷ per 30 days), built on the 12 Nov CRM backup and outside research. Proposal only; nothing deployed or decided.
- **2026-11-13 (later)** — Added `htp/ads/lp-hormozi-rebuild-2026-11-13.md`. All 14 `/lp/*` ad pages are rebuilt on Hormozi's Value Equation. Deployed to `main` (`02dc893`, fast-forward from `678c786`; e2e 145/145, CI green, live in ~130 s). Routes, sitemap and `noindex` are unchanged. Four calls are open for Hughie (§6 of the doc).
- **2026-11-13 (evening)** — Added `htp/ads/price-gate-2026-11-13.md`. Row prices are hidden on hungthanhphat.vn and all 14 `/lp` pages, leaving one "từ" price per family. A new `components/PriceGate.tsx` sends the full list by Zalo, and repairs go to a call. Ad pages get a sticky call header. Deployed to `main` (`9a70d8d`, fast-forward from `02dc893`; e2e 172/172). Routes and sitemap are unchanged. Follow-up `74af0b9`: site rows show a "Liên hệ" call button; the 14 `/lp` pages have no price section at all (e2e 161/161).
- **2026-11-13 (night)** — Added `htp/brand/hero-concepts/`: three local mockups (A, B, C) for a storefront-led homepage opening, from Hughie's storefront photo and the Gliderol roller-door page. Brainstorm only; nothing deployed.
- **2026-11-13 (evening)** — Added `htp/phieu-thu/`: company phiếu thu (Mẫu 01-TT under TT133, signed by Giám đốc / Người lập phiếu / Người nộp tiền; no thủ quỹ). A5 DOCX + PDF, blank and filled for HĐ GTGT 31 (SHB, 1.400.000đ). Nothing deployed.
- **2026-11-13 (night)** — Added `htp/ads/lp-swipe-file-2026-11-13.md` + `htp/ads/lp-swipe-2026-11/` (34 screenshots), and `htp/research/ad-library-world-2026-11.csv` + `lp-swipe-captures-2026-11.json`. Research only; nothing deployed.
- **2026-11-13 (late night)** — Added `htp/ads/landing-pages.md` (the `/lp` registry and test log; update it with every `/lp` or ad-destination change), `htp/ads/lp-snapshots/2026-11-13/` (14 control screenshots of `74af0b9`) and `htp/ads/video-review-2026-11-13.md`. Docs only; nothing deployed.
- **2026-11-13 (ads plan)** — Added `htp/ads/100-leads-plan-2026-11-13.md`: plan to 100 quality leads a month. Read from the live Ads account: `Werich` paused, 85 clicks / ₫602.758 / 2 lead signals on 9–12 Nov, nhôm kính 39% of spend. Proposal only; nothing changed in the account, the site or the VPS.
- **2026-11-14** — Added `htp/ads/lp-offer-2026-11-14.md`: the offer behind the 14 `/lp` pages (Hormozi's Grand Slam Offer: a "Lịch Lắp Kịp Tết" wrapper on 3 ĐÚNG, H1 + sub per page, the documents to show, ⚠️ promises gated on Dad). Proposal only; nothing deployed. Page changes wait for T-2026-00 to close on 27/11, then ship with Session 19. Two open items found while checking were added to §9 (the báo giá's "[XX] tháng" warranty, and the bot not relaying photos).
- **2026-11-14 (GBP rename)** — Added `htp/gbp-maps-ranking.md` (GBP change log + rank tracker, baseline after the rename to "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát") and `htp/research/maps-rank-snapshot.sh` (12 queries × 3 Cần Thơ viewpoints). Evidence: `research/maps-rank-2026-11-14.txt`, `research/serp-2026-11-14.txt`.
- **2026-11-14** — Added `htp/bang-gia/gia_lap_giao.py` → `gia-lap-giao.xlsx`: 75 catalog items with KH + ĐL prices on one sheet, read from `catalog/generate.py`, CRM `pricing.py` and `gia_them.py`. 31 price cells left blank for hand entry. Nothing deployed.
- **2026-11-14 (why us)** — Added `htp/ads/lp-why-us-2026-11-14.md`: brainstorm for a "why us" section on the `/lp` pages. Recommends "Trước khi đặt cửa ở đâu, hỏi 6 câu này" in place of the 3 ĐÚNG block, plus a repair set. Brainstorm only. Also retouched the storefront photo on the sample `/lp` page (`Website-HTP-lp-hormozi/public/cua-hang-bang-hieu.jpg`, uncommitted) to remove the old phone numbers 02923 730 081 and 0945 042 345 from the sign. The untouched original is `htp/brand/hero-concepts/storefront-v2.jpg`. Nothing deployed.
- **2026-11-14 (rollout, live)** — Website-HTP `f33fc89` pushed to `main`, live 15:25: the cua-cuon-can-tho sample (brand band, shop sign, offer doc §3 copy without Tết, 3 ĐÚNG ticks, 30-minute form, privacy line at 14px) on all 14 `/lp` pages, and the brand band, 30-minute hero form and shop section on the homepage. Registry `htp/ads/landing-pages.md` updated (§2, §3, §6.2, §7.5, appendices) with new snapshots in `htp/ads/lp-snapshots/2026-11-14/`. T-2026-00 restarted (14/11 → 28/11). CRM fixes still open (§9).
- **2026-11-14 (evening, live)** — Website-HTP `a92bc61`: the ad-page logo links to the homepage; photo-wall labels "đã giao và lắp đặt khắp các tỉnh miền Tây"; job p67 recategorised cửa cuốn → cửa kéo and removed from the cửa cuốn pages; homepage H1 "… — Uy Tín, Chất Lượng Hàng Đầu" (Hughie's wording; the copy rubric bans both phrases, noted to him).
- **2026-11-14 (campaign)** — Added `htp/tin-binh-an-campaign-2026-11-14.md`: "Tin Bình An", a Tết gift campaign aimed at children living away from their parents (motor + bình lưu điện + a read-only door sensor that alerts the child's phone when Ba Má open up). Found while checking: the site's `VN_PHONE_RE` rejects foreign numbers (`components/LeadForm.tsx:20`, `app/api/contact/route.ts:4`, `components/sections/Contact.tsx:23`). Proposal only; nothing deployed or decided.
- **2026-11-14 (Meta)** — Added `htp/research/meta-ads-competitors-2026-11-14.md` (no Cần Thơ rival runs Meta ads; duplicate HTP Page found), `htp/ads/meta-static-ads-2026-11-14.md` (static-ad swipe research: Backlinko's 14 formats, 8 patterns from the longest-running door ads, ad #1 copy, next 5 ads, launch checklist) and `htp/ads/creatives/2026-11-14/` (ad #1 at 1080×1350 made with Gemini from HTP's own job photo, raw output, prompt, `swipe/` contact sheets). Not launched.
- **2026-11-15 (Google Ads, live)** — Split the account. `Werich` now covers installs only, across 5 miền Tây provinces, on Manual CPC (cửa cuốn ₫10k, cửa kéo/nhôm kính ₫5k, ₫150k/day). New `SUA-CT` covers repairs within 10 km, capped at ₫4k a click, ₫50k/day, with only the "sửa…" keywords live. Docs updated: `htp/ads/SETUP-RUNBOOK.md` (2026-11-15 block with the campaign links), `README.md`, `launch/README.md`, `landing-pages.md`, `100-leads-plan-2026-11-13.md`; review agent cap 5tr → 6,6tr (`agent/daily-review.js`, needs a re-paste into Google Ads).
- **2026-11-16 (visibility check)** — Added `htp/visibility-check-2026-11-16.md`: read-only check of Google Ads (₫1.07M → 3 CRM leads, balance ₫46k, 38% impression share, nhôm kính 64% of spend since the split, SUA-CT ~1 impression/day), ad presence (no HTP pin seen on Maps), GBP (23 reviews, ~47 interactions/month) and SEO (22 of 148 pages indexed; `/cua-cuon-can-tho` never crawled). New snapshots `research/maps-rank-2026-11-16.txt`, `research/serp-2026-11-16.txt`; interim column in `gbp-maps-ranking.md`. Nothing changed in any account, the site, the CRM or the VPS.
- **2026-11-16 (evening, Search Console + Ads)** — At Hughie's request: indexing requested for `/cua-cuon-can-tho`, `/san-pham`, `/phu-kien-cua-cuon-can-tho`, `/cong-trinh`, `/cua-cuon-nhom-can-tho`, `/bang-gia-cua-keo-can-tho` (all accepted). GBP ↔ Ads: already linked (account-level source "Business Profile: mth9703@gmail.com – All locations"); the report's earlier "no location asset" was wrong (the all-assets view hides location assets). A duplicate location group Claude added was removed again; the account is as before.
- **2026-11-16 (Sản Phẩm pages, live)** — Website-HTP `9b66afa`, `6eb79cc` and `d46d0ff` pushed to `main` (Vercel and CI green): `/san-pham`, `/cua-cuon-can-tho`, `/cua-keo-can-tho`, `/cua-nhom-kinh-can-tho` and `/phu-kien-cua-cuon-can-tho` aligned with the 10/11 catalog, 13/11 price gate and 14/11 offer. That means the 30-minute Zalo form (price list on phụ kiện), cọc 30% + pay after the test run, miền Tây, free measuring in nội thành Cần Thơ only, phone hours instead of shop hours, and price FAQs computed from the catalog. Warranty terms are now one constant, `WARRANTY_TERMS` in `lib/site-data.ts`, which the locked-copy e2e enforces. The pages Session 32 just queued for indexing now serve this copy. Open: the lan can page's per-mét-dài prices, and the pre-14/11 form on the district, lắp đặt and bảng giá pages (Session 31).
- **2026-11-17 (Ads review: taps by page + word rollup)** — `ads/agent/daily-review.js` adds "📞 Taps by page": call, Zalo and form taps per landing page (`landing_page_view`, `all_conversions`), plus taps on the ad's call button (`CALLS` click type). It also sends the enabled keywords and lead terms to the VPS. `BUSINESS` now says HTP installs Xingfa. Pasted into Google Ads the same day; the live copy had been on the 12/11 version, which also brings in the 6,6tr cap. `/opt/ads-review/review.py` (deployed) opens Claude's read with a word rollup: 🧱 block words (phrase negatives), 🤔 one answer each (e.g. `xingfa`, 50 terms), ⭐ words buyers use. Old verdicts were given keys without a re-judge. Backups: `review.py.bak-2026-11-17`, `cache.json.bak-2026-11-17`.
- **2026-11-18 (báo giá nhôm kính)** — Added `htp/bao-gia-nhom-kinh/`: the layout of a competitor's nhôm kính quote Hughie liked, under the HTP header. Each cửa is an m² line plus a phụ kiện line (blank price prints "Đã bao gồm"); VAT is a % cell. Excel recalculates and saves the file once, so Zalo previews show the totals. Nothing deployed.
- **2026-11-18 (hình minh họa)** — Added CRM `doc_draw.py`: an elevation drawing per hạng mục (cửa cuốn, cửa kéo, nhôm kính/xingfa) on the báo giá xlsx, hóa đơn and biên nhận. Used by `baogia.py` and the smoke tests `tests_smoke_doc_format.py` and `tests_smoke_bien_nhan.py`. Added to the deploy `scp` list; `pillow` is already in `requirements.txt`. Uncommitted and not deployed.
- **2026-11-18 (phụ kiện theo cửa)** — CRM phụ kiện belong to each cửa. Two additive columns, created by `store.py` on startup: `quote_items.phu_kien` (JSON lines per cửa) and `order_items.parent_id` (a phụ kiện row's cửa). No new modules or settings; new smoke test `tests_smoke_phukien_cua.py`. Deploy = the usual `scp` of `app.py store.py views.py baogia.py pricing.py` + `static/app.css`. Deployed 2026-11-18 and committed.
- **2026-11-18 (hồ sơ thanh toán)** — Added `htp/ho-so-thanh-toan/`: one script builds the biên bản nghiệm thu and phiếu thu, blank or from a job.json. It replaces `htp/phieu-thu/` (same phiếu thu layout). Bằng chữ matches CRM `doc_so_tien` without its commas and "chẵn". Nothing deployed.
- **2026-11-19 (GEO check)** — Added `htp/geo-analysis-2026-11-19.md` (claude-seo plugin v2.6.2, installed at user scope). AI-search readiness 61/100. None of the 7/11 AEO plan's top 3 actions done. `hungthanhphatdoor.com` is still live on Nasani with no 301 and expires 24/11. The uncommitted `seo/aeo-mien-tay` work in `Website-HTP-aeo` carries the old hotline 0945 042 345 in 12 places, so it must not ship as-is. Read-only; nothing deployed.
- **2026-11-19 (local SEO)** — Added `htp/LOCAL-SEO-ANALYSIS-hungthanhphat.vn.md`: local SEO 64/100. Old domain still unrenewed (RDAP: expires 24/11 03:57 UTC); "Mai Hugh" self-review still on the GBP; phone split (GBP 0913 vs schema 0963); schema ward "Phường An Thới" stale and postcode 90000 likely wrong; district pages ≈75% unique (pass), 123 `/cong-trinh` pages templated thin (45–86% shared). Read-only; nothing changed.
- **2026-11-21 (lead copilot, mapped)** — Recorded another session's uncommitted CRM lead copilot work in §5: 5 new `/api/leads*` + `/api/internal/sla/tick` routes, `INTERNAL_SLA_TOKEN`, `worker_lead_sla.py`, `copilot_quote.py`, `guardrails.py`. Not deployed; `/ack` lacks a login guard. Same day: the PC's "keeps scrolling down" was a stuck End key (released); the FB lead bot is headless and was not the cause.
- **2026-11-21 (Sổ Thu Chi ↔ CRM trừ nợ, live)** — Sổ Thu Chi: voice entry (mic → `/ngay?noi=`; reads thu/chi, số tiền, tiền mặt/chuyển khoản, nội dung), and saving a Thu now opens `/tru-no`: the person picks the đơn / đại lý and confirms, and the payment is written into the CRM through the new `GET /api/no` + `POST /api/no/tra` (§5), never into the sổ. CRM schema: additive `ref` column + unique index on `order_payments` and `debt_entries`. Deployed after `/opt/backup-local.sh`: CRM `app.py` + `store.py` built from HEAD `9358bf3` + this change only (lead copilot work not shipped); thu chi `app.py`, `views.py`, `static/app.js`, `static/app.css`. Verified live: migration applied, 14 open debts read over the Docker network, both new routes 403 through Caddy. Found: `thuchi.hungthanhphat.vn` has no DNS record (§9).
- **2026-11-21 (Sổ Thu Chi mic → Deepgram, live)** — On Hughie's iPhone, Apple's recognizer garbled the opening "Chi" ("Chị chỉ", "Thi"). Thu chi now records in the page and transcribes on the server: new route `POST /nghe` (session login) → Deepgram nova-3 `vi`; new env `DEEPGRAM_API_KEY` in `/opt/htp-thuchi/.env`, copied from `/opt/speed-to-lead.decommissioned-20261112/.env` (that Deepgram account pays). Blank key = the phone's own recognizer. Spoken amounts in words are converted to digits. Rollback copies: `/root/htp-thuchi-predeploy/20261121-voice2/` and `/20261121-deepgram/` (includes the old `.env`).

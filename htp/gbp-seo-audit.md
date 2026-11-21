# HTP — GBP & Search Visibility Audit

**Run:** 2026-07-21 · Method: anonymous browser, geo-located to Cần Thơ (Tân An, Bình Thủy — IP-based), so rankings below are what a real local customer sees.
**Supersedes the priority order in `competitor-analysis.md` (2026-07-19).**

## TL;DR

The site is indexed, the GBP is healthy, and HTP is still **invisible on the money query**. This is not a quality problem — it is a *relevance* problem. Fix retrieval, not reputation.

## ⏱ Re-run 2026-07-28 — the 07-23 fixes moved nothing (measured)

Method upgraded: IP geo could no longer be trusted (the connection now resolves to **Ho Chi Minh City** via FPT, not Cần Thơ as on 07-21), so the Maps viewport was pinned by coordinates — Ninh Kiều `10.03348,105.78041` and HTP's doorstep `10.04847,105.75740`. Anonymous msedge, clean profile.

| Check | Result |
|---|---|
| Maps — 13 queries × 2 locations | **Absent from all 13.** Not in 60 results for "cửa cuốn"; absent from HTP's own doorstep and from "cửa cuốn Võ Văn Kiệt" (its own street) |
| Organic — 6 money queries, `pws=0` | **Absent from top 10 on all 6** |
| **Pages indexed** | **7 of 21** — `site:` verified. All 21 return 200, no `noindex`, 800–2,200 words, no orphans (20 inbound internal links each). Google has discovered them and declined to index 14 |
| GBP profile health | ✅ Live and clean: 5,0★ ~25 reviews, primary category *Nhà cung cấp cửa*, NAP correct, website linked, **no suspension or closure flag** |
| Brand queries | ✅ #1 — HTP surfaces only when the brand name is in the query |

**Actions #1 and #2 (services + secondary categories, shipped 07-23) produced no measurable movement.** Five days is early for categories to settle, so don't write them off — but the severity says they will not be sufficient alone. `kính cường lực Cần Thơ`, targeting one of the two categories added, still returns nothing.

**Three findings that close the "is it reviews?" question for good:**
1. For "cửa nhôm", the entire top 8 are shops with **one review each**. Star average is not a ranking factor.
2. The competitor benchmark is *Cửa cuốn, cửa kéo Cần Thơ* — **3,7★ / 13 reviews** — ranking **#1 for "cửa kéo"** and #3 for "cửa cuốn Cần Thơ".
3. Name-string matching dominates retrieval: the top 8 for "cửa cuốn" includes a spring-roll shop, a dried-shrimp stall and a clothing-rental business. For "cửa cuốn Võ Văn Kiệt", Google returns a Circle K.

**New intel:** ⭐ **CADOOR** — Chi hội Ngành Cửa, Hội Xây dựng TP. Cần Thơ, the city's door-industry trade association (Mitadoor was 2025 gold sponsor). No competitor in `backlink-analysis.md` holds this. Also: Mitadoor publishes dealer announcements on its own site and HTP appears nowhere on it. Both actioned in **`search-domination-plan.md`**, which supersedes the ranked actions below.

⚠️ Correction to the table below: "Site indexed ✅" was true but incomplete — **only 7 of 21 pages** are actually in the index. The repair landing page, the Bình Thủy page and all but one price page are missing.

## Current state (verified)

| Item | Status |
|---|---|
| Site indexed | ✅ **Resolved since 07-19.** Homepage, `/lap-dat-cua-cuon-can-tho`, `/bang-gia-cua-keo-can-tho`, blog posts all in the index |
| GBP rating | ✅ 5.0★ — 20×5, 1×4 = **21 reviews** |
| GBP address | ✅ 235-237 (281 cũ) Võ Văn Kiệt, Bình Thủy — correct, matches signage |
| GBP category | ✅ **Updated 07-23.** Primary = Door supplier (unchanged). Additional: Aluminium Window, Door manufacturer, Garage door supplier, **+ Stair contractor, + Glass & mirror shop** (added 07-23, pending review). The 07-21 note that only a generic primary existed was wrong — three secondaries were already set |
| GBP services | ✅ **Updated 07-23.** ~24 already existed (mostly *products*: Cửa cuốn nhôm công nghệ Đức, Cửa nhôm Xingfa, Kính cường lực…). Real gap was **no install/repair service for cửa cuốn**. Added: Lắp đặt cửa cuốn · Sửa chữa cửa cuốn · Lắp đặt cửa kéo · Lắp đặt cửa nhôm kính · Lắp đặt kính cường lực · Sản xuất cửa cuốn tại xưởng · Thay motor/bình lưu điện/remote cửa cuốn · Khảo sát và báo giá miễn phí, + predefined Custom doors/Delivery/Door design/General repairs & installation |
| GBP posts | ✅ Running — seasonal, locally-framed, good quality |
| GBP description | ✅ Set, mentions 2005 / 21+ năm / 500+ công trình |
| **Maps: "cửa cuốn Cần Thơ"** | ❌ **Absent.** 18 competitors returned, zero HTP |
| **Organic: "cửa cuốn Cần Thơ"** | ❌ Absent from top 16 |
| Brand query | ✅ Knowledge panel owns it — but shares the page with a namesake (below) |
| Site schema | ✅ Strong `HomeAndConstructionBusiness` JSON-LD on every page. Identity fields sharpened 07-21 (`c366e02`) |

## Root cause: keyword absence in the business name

Every business outranking HTP in Maps carries the keyword in its **name**:

> Cửa cuốn, cửa kéo Cần Thơ · Cửa Cuốn Austdoor Miền Tây · Công ty Cửa cuốn MTDoor – Sửa chữa, cung cấp cửa cuốn Cần Thơ · Cửa cuốn Miền Tây · CỬA CUỐN CẦN THƠ – QUỐC HẢI · LẮP ĐẶT SỬA CHỮA CỬA CUỐN TẠI CẦN THƠ 24/24

HTP's GBP name is "Hưng Thành Phát Door" with a generic category. Google has almost nothing on the profile to match against "cửa cuốn".

### Signage evidence — and why we are NOT renaming

Photo of the Võ Văn Kiệt storefront (2026-07-21) shows:

- **Name:** `CÔNG TY TNHH SX - TM - DV` / **`HƯNG THÀNH PHÁT`**
- **Services, listed separately:** `CHUYÊN SẢN XUẤT - LẮP ĐẶT: CỬA CUỐN - CỬA KÉO - CỬA NHÔM - KÍNH CƯỜNG LỰC - CẦU THANG`
- **Brand affiliation:** `MITADOOR` — `ĐẠI LÝ PHÂN PHỐI ỦY QUYỀN` (authorized distributor)
- **Address:** 235-237 Võ Văn Kiệt, **P. An Thới**, Q. Bình Thủy, TP. Cần Thơ
- **Phones:** 02923 730 081 · 0945 042 345 · 02923 740 653 · 0913 574 077

**Verdict: do not add "Cửa Cuốn" to the GBP name.** On the sign, "cửa cuốn" appears in the *services* list, not the name. Google's naming guideline permits only the real-world name; appending service keywords is a violation, and a name-stuffing suspension would take all 21 five-star reviews with it. The asymmetry is brutal — modest ranking upside against losing the single strongest asset HTP has.

Note also that **"Door" is not on the sign either.** The current GBP name already sits slightly beyond the signage. Leave it: it matches the domain and Facebook, it is established, and changing it resets trust signals for no gain. But it means there is no room to push further.

**The sign shows where the keywords legitimately go: the services list.** Mirror the sign into GBP Services verbatim and the relevance arrives without the risk.

## Ranked actions

| # | Action | Risk | Owner |
|---|---|---|---|
| 1 | ~~GBP **Services**~~ — **done 07-23**, pending review (≤1 day). 12 custom + 4 predefined added. ⚠️ Cleanup owed once published: remove duplicates `Cầu thang kính` (Door supplier — already exists under Aluminium Window) and `Bảo trì cửa cuốn định kỳ` (dup of `Bảo trì cửa cuốn`) | None | ✅ Done |
| 2 | ~~GBP **secondary categories**~~ — **done 07-23**, pending review (~10 min). Added Stair contractor + Glass & mirror shop, the only two sign items with no category. Primary left as Door supplier deliberately: it's the broadest match across cửa cuốn/kéo/nhôm, and Garage door supplier would narrow it | None | ✅ Done |
| 3 | **Mitadoor dealer status** — authorized distributor, currently invisible online (zero mentions on the site). Competitors trade on Austdoor/Adoor/Alpha; this is HTP's equivalent credential and a real search term ("đại lý Mitadoor Cần Thơ") | None — verifiable fact | Decision pending |
| 4 | **Review text** — reviews mentioning "cửa cuốn" + ward feed Maps relevance. Adjust the Zalo ask to prompt what was installed and where. Nudge, never script | Low — fake-sounding reviews are worse than none | Family |
| 5 | ~~**Toplist inclusion**~~ — **sent 2026-07-23** (`submission-pack.md` §1). Awaiting response; call to nudge if silent after 5 days | None | ✅ Done |
| 6 | Resolve the **namesake domain** (below) | — | Hughie |

## ⚠️ hungthanhphatdoor.com — HTP's own abandoned site

**Resolved 07-21: the domain is Hughie's.** Not a namesake competitor — a legacy site that was never taken down.

| | |
|---|---|
| Registrar | P.A. Việt Nam (pavietnam.vn) |
| Registered | 2025-11-24 — **~8 months old**, so it holds almost no link equity |
| **Expires** | **2026-11-24 — 4 months away. Decision needed before then** |
| Nameservers | ns1/2/3.nasani.vn (agency-controlled) |
| Host | 210.211.119.42, Apache, Nasani CMS |
| Live URLs | **93 in the sitemap**, regenerating with today's `lastmod` |
| Page health | All GET requests return 200. `HEAD` returns 500 — a CMS quirk; Googlebot uses GET, so cosmetic |

### Why it mattered more than a ranking split

`/lien-he` serves a contact form **nobody monitors**, plus phone **0973695058**. Anyone who lands there from a brand search fills in a form that goes nowhere. That is a silent lead leak, and it outranks the fact that it dilutes the brand query.

> **Narrowed 2026-08-09.** `0973695058` is a shop **kỹ thuật viên** who takes calls and books
> customers (Hughie; roster in [`.agents/product-marketing.md`](../.agents/product-marketing.md)),
> not a dead number. So the leak is the **form**, not the page — a visitor who calls does reach
> HTP. Still worth the 301s: the page dilutes the brand query and routes callers around the CRM.

### Shipped 07-21

- `c366e02` — `legalName` + `alternateName` in site schema (entity disambiguation)
- `c7e7774` — host-scoped 301s in `next.config.mjs`: nhôm kính pages → `/cua-nhom-kinh-can-tho`, everything else → homepage. **Inert until nameservers move.**

### Remaining steps (need Hughie's accounts)

1. Vercel dashboard → Website-HTP → Domains → add `hungthanhphatdoor.com` + `www.`
2. P.A. Việt Nam → change nameservers from Nasani to Vercel's
3. Verify: `curl -sIL https://hungthanhphatdoor.com` returns 301 → hungthanhphat.vn

⚠️ **Check before moving DNS:** an `MX` record exists (`mail.hungthanhphatdoor.com`). If any email on that domain is in use, recreate the MX at the new DNS or it breaks. Main contact is `hungthanhphat6688@gmail.com`, so it is probably unused — verify, don't assume.

⚠️ **Renew in November.** A brand-exact `.com` lapsing in a market with live "Thành Phát" confusion (`competitor-analysis.md`) invites someone to grab it. Renewal is cheap; recovery is not.

## AI SEO (distinct from rankings)

LLMs answering *"cửa cuốn Cần Thơ uy tín"* draw on listicles, structured data, and Maps — not on organic position. So:

- Action #5 (toplists) is the highest-leverage AI-visibility move, not a nice-to-have
- Site schema is already strong and now entity-disambiguated
- The existing price-table and comparison pages (`bang-gia-*`, blog) are exactly the right shape for extraction — that instinct was correct, keep producing them

## Deliberately not done

**`aggregateRating` in schema.** HTP's 21 reviews were collected on Google, not on hungthanhphat.vn. Emitting them as site schema is a structured-data violation and risks a manual action. Star ratings in search results are not worth that exposure.

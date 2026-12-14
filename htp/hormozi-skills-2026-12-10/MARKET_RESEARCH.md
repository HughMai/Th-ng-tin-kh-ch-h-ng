# MARKET_RESEARCH.md: who HTP should sell to first

**Skill:** `hormozi-skills:market-research` · **Applied to:** all of HTP · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of Tue 8 Dec 2026 (150 orders, 17 Jul → 7 Dec, 103 buyers merged by phone); market figures from [`../3x-plan-2026-11-13.md`](../3x-plan-2026-11-13.md) and [`../copy-rubric.md`](../copy-rubric.md), marked *reported*. **Status:** proposal.

## 1. Market selection

HTP does not need a new market. It needs to pick which of the crowds it already serves gets the next hour of effort. The CRM splits revenue like this:

| Buyers (merged by phone) | Buyers | Revenue, 144 days | Share | Typical size |
|---|---|---|---|---|
| ĐL who reorder | 14 | 855.7M (42 orders) | 37% | median 37.0M per buyer; the largest 234.6M |
| KH who reorder (mostly thầu buying at retail price) | 12 | 397.5M (31 orders) | 17% | median 24.1M per buyer |
| KH who bought once | 62 | 937.6M | 40% | median order 9.0M |
| ĐL who bought once | 15 | 152.0M | 6% | median order 7.1M |

Repeat buyers are 26 of 103 (25%) and bring 53% of revenue, with a median 22 days between orders. Nobody is assigned to them ([`../sales-funnel-2026-12-08.md`](../sales-funnel-2026-12-08.md) §1).

### Micro-niches, scored 1 to 10

| # | Micro-niche | Pain | Money | Reach | Growth | Total |
|---|---|---|---|---|---|---|
| A | **Trade buyers who reorder:** thầu xây nhà phố and đại lý or thợ who hand doors to their own client on a schedule | 8: a late or wrong door stalls their handover and their client calls them, not HTP | 9: 53% of revenue from 26 buyers | 9: Dad knows every one of them by name; the CRM lists them | 7: Cần Thơ construction +9.51% in the first nine months of 2026 (*reported*) | **33** |
| B | **Shop-house owners with a cửa cuốn that breaks, or needs a motor or a battery** | 9: a stuck door means the shop doesn't open; a power cut traps the goods | 6: repair 0.3 to 3.3M, a battery 2.2M, a new motorised door 9 to 40M | 6: they search ("sửa cửa cuốn cần thơ"); HTP is 5.0★ but outside the map packs measured on 5 Nov | 6 | **27** |
| C | **Families building or renovating, buying once** | 6: a considered buy with real fear (material swaps, late installs, a shop that goes quiet after quoting) | 7: 40% of revenue, median 9.0M | 5: cold traffic is thin (100 to 1,000 searches a month on the main terms) and Meta chats rarely leave a phone number | 7: about 38,900 new homes in the 2021–25 plan for the old city, half self-built (*reported*) | **25** |
| D | **Fit-out contractors for chain stores, pharmacies and factories** | 7: deadline clauses | 8: 100M+ projects | 3: no list, no capability profile, nobody calling | 8: Bách Hóa Xanh, Long Châu, Trung Sơn expanding; VSIP Cần Thơ's first tenant opened in September (*reported*) | **26** |
| E | **New dealers outside Cần Thơ** | 6 | 4: dealer gross margin about 12.6%, plus credit risk | 6: kit and 26 targets ready since July, unused | 5 | **21** |
| F | **Flood-prone households (chắn nước)** | 8 in tide season | 6 | 4 | unknown | test only |

### Selected

- **A is the money crowd.** Most of the revenue is already there, and the offer it needs is service, not price. [`OFFER.md`](OFFER.md), [`PITCH.md`](PITCH.md) and [`LANDING_PAGE.md`](LANDING_PAGE.md) are built for it.
- **B is where marketing money goes.** It is the highest-pain search behaviour HTP can win, and every repair or check-up puts a thợ in front of a door that will one day be replaced. See the ladder in [`PRODUCTIZATION.md`](PRODUCTIZATION.md).
- **C keeps today's machine:** the `/lp` pages, 3 ĐÚNG and the funnel fixes. It doesn't need a new offer, it needs the paper and the price fixed ([`OFFER_AUDIT.md`](OFFER_AUDIT.md), [`PRICING.md`](PRICING.md)).
- D waits until the capability profile exists (the landing page doubles as one). F stays the cheap test already planned in the 3x plan.

## 2. Customer pain

Lines marked *heard* come from `.agents/product-marketing.md`, reviews and the rubric. Lines marked *draft* are my guesses at the words; confirm each with three real calls before any of it goes public.

| Niche | Surface pain | Deeper pain | Hidden fear |
|---|---|---|---|
| A, trade | "Báo giá gì mà ba ngày chưa có" (*draft*) | Đội thợ đứng chờ cửa, tiền công vẫn chạy (*draft*) | Looking unreliable to their own client: "embarrassment when a slow supplier makes them look unreliable" (*heard*, product-marketing) |
| B, shop-house | "Cửa nhà tui bị hư rồi" (*heard*) · "Cửa kéo lên nghe rột rột" (rubric §3b) | Mất một buổi bán vì cửa không mở (*draft*) | Being upsold: "sợ thợ vẽ việc, bắt thay mới" (*draft*; the rubric's "cửa còn tốt, bên em nói thẳng" answers it) |
| C, building | "Báo giá bao nhiêu?" · "Bao lâu xong?" (*heard*) | Báo giá thấp rồi lắp xong phát sinh (*heard*, lp-offer §2.2) | Materials swapped after signing; install runs late; the shop goes quiet after quoting (*heard*, the three documented fears) |

**Midnight thoughts** (*draft*):
- Trade: "Thứ Bảy bàn giao mà cửa chưa có, mai nói sao với chủ nhà?"
- Shop-house: "Lỡ cúp điện, cửa cuốn không mở được thì sáng mai bán sao?"
- Building: "Rẻ hơn chỗ kia hai triệu, liệu có bị tráo nan mỏng hơn không?"

## 3. Demand validation

**Signals (measured unless marked):**
- 150 orders in 144 days; 26 buyers came back, a median 22 days apart.
- Repair is a paid market: `thosuacua.com` alone runs 98 Google ads, and Austdoor advertises "BẢO DƯỠNG CỬA CUỐN CHỈ 324K" (rubric §3, *reported*).
- Cold social is weak: Meta, 1 to 8 Dec, ₫712k bought 14 chats, 1 phone number and 0 báo giá. Google gave about 18 call or Zalo taps in 30 days, with no job traced back.
- Only 1 lost quote is logged (33.3M, "giá cao"), and 8 báo giá worth about 233.6M were open on 8 Dec.

**Buyers vs browsers:** buyers send a size or a photo, call about a broken door, or have ordered before. Browsers ask "bao nhiêu một mét" with no size, or chat on Facebook and never leave a number (13 of 14 last week).

| Demand score | A, trade | B, shop-house | C, building |
|---|---|---|---|
| Urgency | high (site schedule) | very high (shop closed) | medium |
| Willingness to pay | proven (repeat orders) | proven (repair ads exist) | proven (62 buyers) |
| Competition | Adoor recruits dealers with "chiết khấu XX%" | thosuacua, Austdoor service | Adoor on search; no Cần Thơ door advertiser on Meta |

### Validation tests

| Test | Niche | Plan | Pass if |
|---|---|---|---|
| Pre-sell | A | Dad (or Hughie for him) calls all 26 repeat buyers, one by one, with the account terms in `OFFER.md`. This is sales-funnel move 5, due Sat 19 Dec | 10 accept a named contact and a monthly bảng kê; 5 order within 30 days |
| Real door, not a fake one | B | GBP post plus one Google Ads ad group for "sửa / bảo trì cửa cuốn Cần Thơ" pointing at the repair page, selling the 300.000đ check-up with its phiếu kiểm tra. Nội thành Cần Thơ only, and only once the CRM can book it (rubric §3b) | 10 booked visits in 4 weeks, 3 of them turning into paid work |
| Content | C | One real job a week on the Page, through the facts gate (rubric §1), counted in calls and Zalo messages, never views (decision of 21 Oct) | Read only after 30 conversions (decision-log rule) |

## Decision rules used

Choose a niche when pain is frequent, emotion is strong and money is proven. A passes on all three, with half the revenue as evidence. Avoid a niche with no proof of spending, which is why F stays a test and D waits for a profile.

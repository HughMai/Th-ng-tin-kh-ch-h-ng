# 01 · Researcher
> **Count check (orchestrator, after Hughie's question):** 95 = every order row. The CRM's Đơn hàng screen shows **61**: the active ones (4 `cho_san_xuat` + 57 `dang_san_xuat`). The other **34** are `dang_lap` = "Đã lắp đặt/đã giao", archived out of the default view (`store.py` `orders_active` / `orders_completed`). Both numbers are right.

**Read:** `GOAL.md`, `.agents/product-marketing.md`, `product/htp-crm/data/prod-snapshot-2026-10-21.db` (read-only; 14 tables, incl. order_items, order_payments, debt_entries, touches), `product/htp-crm/store.py` + `views.py` (stage/source/nudge logic). Not used: `htp.db` (demo). No competitor or review research this round; it's an internal audit.

## Key findings
**Volume & value**
- **95 orders, 1,594M VND gross** (value_vnd includes 10% VAT on 82 orders; about 1,494M before VAT at line-item level). Over 17 Jul to 20 Oct (~3.1 months) that's about **30 orders and 510M per month**. Monthly: Jul (from the 17th) 23 / 393M · Aug 21 / 401M · Sep 23 / 545M · Oct (to the 20th) 28 / 255M.
- **Average 16.8M, median 9.1M.** 51 orders (54%) are under 10M and make up 17% of value. **4 orders of 50M or more make up 576M (36%).** Without those 4, the base business is flat at 225–280M per month. October has the most orders (28 in 20 days, on pace for about 43) but the **smallest median ticket (8.1M, vs 12.9M in Aug)**.
- **This doesn't match the brief:** ~800M per month and 100+ door sets per month. The CRM shows about 510M and **about 35 door units per month** (126 in total). Either about 35–40% of revenue and about 60% of units never reach the CRM, or the brief's numbers are out of date.
- **Product, by order label:** cửa cuốn 30 orders / 41% · cửa kéo 56 / 32% · khác 8 / 27% · nhôm kính 1 / 0.3%. "Khác" hides a 5-door Austdoor cửa cuốn job (191M) and a kính mặt dựng + mái tôn project (168M). **By line item, reclassified (pre-VAT): cuốn 44%, kéo 32%, nhôm kính/kính/alu 14%, phụ kiện 8%, sửa chữa <1%.** The brief calls nhôm kính the "#1 revenue line". This data doesn't support that.
- **VAT:** 82 of 95 orders (86%) and 69% of value. KH 64/73, ĐL 18/22.

**Who buys**
- **KH 73 orders / 1,196M (75%) · ĐL 22 orders / 398M (25%)** from 13 of 14 dealers. That's the reverse of the brief's ~30/70. Dealer ledger charges (424M) roughly match dealer order value, so the dealers that are in the CRM are being logged consistently.
- **Repeat:** by customer ID, 10 of 81 buyers have 2+ orders, worth 34% of revenue. But 8 phone numbers are shared across 19 customer records (one phone sits on 5 KH records). **Merged by phone: 68 real buyers, 15 repeat (22%) = 48% of revenue.** Median gap between repeat orders is 18 days. The multi-record "KH" phones look like contractors buying for several sites at retail price.
- **Concentration:** top 10 customers = 52% of revenue (7 KH, 3 ĐL), top 3 = 33%, top 1 = 13%. Of the 13 dealers who bought, 7 bought only once. One dealer has 5 orders.

**Where they come from**
- **All 82 buyers are tagged `gioi_thieu` (referral), and the tag isn't real.** The intake wizard's source dropdown (`views.py:1164`) has no default selected, so "Giới thiệu" gets saved unless someone changes it. We have no attribution and no value-per-source data.
- The only non-default sources are 5 leads (4 from the website form, 1 khác). **None have converted.** Two of them are 63 and 73 days old.

**Order items**
- **Cửa cuốn (45 lines):** Đài Loan 21 (mostly 8zem) · Úc 17 (tole màu 5.2zem) · Đức 7 (KV 432R / KV 380). Colours: xanh 21, kem 19, ghi 5. Median size 3.69 × 3.6 m = **12 m²**; 33 of 45 are 10–25 m² (storefront size). About 600k VND/m².
- **Cửa kéo (65 lines / 77 units):** Có lá 41 / Không lá 22. Thickness mostly 1.2ly (14), 1ly (12), 1.4ly (11). U colour: kem 20, xanh 17, ghi 10, xám xingfa 7. Median **9.4 m²**; 38 of 65 are under 10 m². About 680k/m².
- **Accessory attach rate:** of 33 orders with a cửa cuốn line, 18 have a motor or remote, but **only 4 have bình lưu điện/tích điện**. That leaves 14 motorized cửa cuốn orders with no backup battery.
- **104 of 110 cuốn/kéo lines (95%) were priced by hand** (`is_manual_price`), so the pricing engine is being skipped.

**Pipeline**
- **101 quotes: 94 won, 7 lost, 0 open. 91 of 95 orders were created the same day as their quote**, which means quotes are only entered at chốt, not when sent. The "93% conversion" is an artifact; the real quote→order rate is unknown. `last_contact_date` is blank on 96 of 101.
- **Lost: 7 quotes / 114M.** Reasons: gia_cao 3, khác 2, blank 2. **Three KH quotes worth 87M were lost 15–20 Oct**, including two cửa cuốn quotes of 50M and 35M. One lost quote is still linked to an order (data glitch).

**Ops / after-sale / data quality**
- **Stages aren't being advanced.** 57 orders sit in `dang_san_xuat` (median 33 days old, 29 older than 30 days), against 3–7 days of fabrication. **`install_date` is blank on 83 of 95.**
- **This starves the after-sale engine.** The review, bảo trì check-in and warranty-expiry nudges all require `install_date` (`store.py:1770–1808`), so at most 12 orders can ever trigger them. **Reviews requested: 7 of 95, and the last was 10 Aug, so none in 10 weeks.** Check-ins: 1. Warranty-expiry notices: 0. Service calls: 0. All 95 orders show 24-month warranty (the default).
- **Contact data is thin:** address blank on 85 of 87, email 0, **Zalo-linked 0 of 87**. Every record has a phone. Right now the CRM can't support geo-targeting or a Zalo OA broadcast.
- **Money:** 51 of 73 KH orders are fully paid. On the dealer ledger, **9 dealers owe 146.7M, 7 of them have never logged a payment**, and their oldest charges are 80–93 days old.
- **Orders are entered in batches:** Fridays hold 31% of orders, 2 Oct alone has 9, and Sundays have 1. So `created_at` is the entry date, not the sale date. Also: 7 line items under 50k VND (one at 2,820 VND) and one 0-VND order.

## Target segments
| Segment | Count | Why it matters |
|---|---|---|
| Repeat / multi-site buyers (merged by phone) | 15 buyers · 48% of revenue | Half the revenue comes from 22% of buyers. Contractor-like KH paying retail could be moved to a dealer relationship |
| KH orders never asked for a review | 66 orders / 49 distinct phones, **but only 16 orders / 15 phones are installed (`dang_lap`) and ready to ask now**. The other 50 are still in production | Ready-made batch for Google reviews. Nobody's been asked since 10 Aug |
| Motorized cửa cuốn, no backup battery | 14 orders | Easiest accessory add-on (power cuts). Attach rate is 4 of 33 |
| One-time dealers | 7 of 13 buying dealers | Room to win more of each dealer's business. Check their unpaid balances before pushing |
| Recent lost KH quotes | 3 quotes · 87M (15–20 Oct) | Still warm. 2 marked gia_cao, so offer a cheaper configuration, not a discount |
| Unconverted website-form leads | 5 (2 older than 60 days) | The only real non-referral demand in the CRM, and 0% converted |

## Gaps / unknowns
- **Is the CRM complete?** About 510M and 35 units per month vs the brief's 800M and 100+. Hughie: confirm whether dealer orders, small repairs or the technicians' bookings still go to paper or Zalo only.
- **KH/ĐL split:** the CRM says 75/25, the brief says 30/70. Which is right?
- **Real lead source** for any customer, since the field is a UI default. **Real quote→order rate**, since unsent and pending quotes aren't logged.
- Whether the 8 shared phones are the same buyer, a contractor, or a family.
- Nothing on competitors or customer voice in this dataset: no service calls, 15 Zalo events, no review text.

## Notes for Strategist
1. **Fix the data before spending on marketing.** Source is 100% default, the quote pipeline only records wins, and 87% of orders have no install date. Until intake records the source and install-or-close records the install date, no campaign can be measured, and the review, bảo trì and warranty automations can't run. That's the cheapest win in this audit.
2. **Repeat and contractor buyers are the business: 22% of buyers bring 48% of revenue, with an 18-day median between repeat orders.** Build around them (named relationship, dealer-style terms for multi-site KH), not around cold acquisition.
3. **Money is sitting in installed jobs: 66 KH orders never asked for a review, 14 motorized cửa cuốn without a battery, 3 lost quotes worth 87M from this week.** Running these as a batch costs almost nothing. Keep in mind the KH/ĐL mix and the revenue level conflict with the brief, so confirm with Hughie before any dealer-heavy plan.

# OFFER_AUDIT.md: the live retail offer, scored

**Skill:** `hormozi-skills:audit-offer` · **Applied to:** what a retail buyer sees today: the `/lp` pages, the catalog bot, the measure visit, the báo giá (`product/htp-crm/baogia.py`) and what happens after install · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of 8 Dec; `baogia.py` terms read today; [`../ads/lp-offer-2026-11-14.md`](../ads/lp-offer-2026-11-14.md); [`../sales-funnel-2026-12-08.md`](../sales-funnel-2026-12-08.md); [`../gia-von.md`](../gia-von.md). **Status:** diagnosis only, nothing changed.

## 1. Offer summary

- **For:** households and shop owners in Cần Thơ and miền Tây.
- **Promise:** a total price in 30 minutes; 3 ĐÚNG (đúng vật tư, đúng hẹn, đúng tiền); pay the 70% after the door runs.
- **How:** Zalo number → catalog PDF from the bot plus Hughie's total → measure → báo giá → 30% cọc → fabrication (about 3 days uncoated, about 1 week powder-coated) → install, test, nghiệm thu → 70%.
- **Price:** the KH table per m² plus motor and phụ kiện; VAT on 85 of 150 orders.

> This offer helps Cần Thơ households get a door made in a local xưởng, at a written price, paid for only after it runs.

## 2. Overall diagnosis

**Strengths:** the rarest guarantees in the market (pay-after-install on 0 of 24 competitor sites; a late-install penalty in 0 of 456 ads); an own xưởng; prices at or below the market on every line (competitor scout of 23 Jul); a 5.0★ listing.

**Weaknesses:** the paper the buyer signs contradicts the page; nothing happens after the install; the cold funnel breaks at the first reply; and the price list leaves the German-tech door at about 2% after labour.

## 3. Value Equation analysis

### Dream outcome: 6/10
- **Issues:** the offer sells "a door". What the buyer wants, a shop that opens every morning, a house finished on time, no surprise costs, appears only in pieces.
- **Fixes:** lead with the outcome angles in [`OFFER_ANGLES.md`](OFFER_ANGLES.md) §3; package the motor and battery as "cúp điện vẫn mở được" ([`PRICING.md`](PRICING.md) §5).

### Perceived likelihood: 5/10
- **Issues:**
  1. **Three warranties for one door.** The website says nan cửa 5 năm, motor 1 năm, phụ kiện 1 năm (Hughie, 14 Nov). Every báo giá prints "bảo hành chính hãng **12 tháng**" (`baogia.py:92`). Every one of the 150 orders in the CRM records **24 months**. A buyer who reads the site and then the quote sees the guarantee shrink at the moment of signing.
  2. **Đúng hẹn isn't on the báo giá.** The 1%-a-day clause lives only in `hopdong.py` (công ty contracts). Open since the 14 Nov offer doc, §5.3.
  3. **Đền 100% or 200%?** The báo giá says đền 100% giá trị hợp đồng; the rubric, `product-marketing.md` and the dealer kit still say 200%. Pick one wording everywhere.
  4. **Proof isn't collected.** A review was asked on 26 of 150 orders; 49 installed KH buyers were never asked. Not in the map packs measured on 5 Nov.
  5. **No xưởng footage** on the pages yet (lp-offer §4.4).
- **Fixes:** issues 1–3 are text, and every term in them is already decided. See §10.

### Time delay: 7/10
- **Issues:** the 30-minute price and same-day measure are fast. The báo giá isn't: Dad priced 124 of 132 door lines by hand (12 Nov data), so non-standard quotes wait for his free hours. 141 of 150 báo giá were typed after the yes, so the day-2 and day-5 chase never fires.
- **Fixes:** price standard doors from the table at the measure (sales-funnel move 3, Dad's yes needed); save every báo giá the day it's sent.

### Effort and sacrifice: 7/10
- **Issues:** DFY and a free measure inside Cần Thơ keep effort low. Two frictions remain:
  - The script for the cọc says "Mã QR chuyển khoản có sẵn trên báo giá", but the QR prints only when someone ticks "Kèm mã QR chuyển khoản" (decision of 30 Nov, off by default).
  - The buyer chooses among four cửa cuốn technologies, several thicknesses, motor tiers, battery and lock, with no default.
- **Fixes:** tick the QR whenever the cọc is asked; offer three named configurations instead of a parts list ([`EFFORT_REDUCTION.md`](EFFORT_REDUCTION.md) §5).

## 4. Market fit: 6/10
- **Issues:** the audience is "anyone in miền Tây needing a door". The sharpest pain, a broken door on a shop front, is served by the repair pages but is only 1% of revenue.
- **Fixes:** speak to shop owners on the cửa cuốn pages; push repair through search and GBP ([`MARKET_RESEARCH.md`](MARKET_RESEARCH.md) niche B).

## 5. Offer structure: 6/10
- **Issues:** the core is clear, then it stops: no add-on menu, no downsell ladder, no continuity. The growth plan's phrase still fits: "quote → install → goodbye".
- **Fixes:** the ladder and revenue flow in [`PRODUCTIZATION.md`](PRODUCTIZATION.md).

## 6. Value stack: 5/10
- **Issues:** the two bonuses designed on 14 Nov (first bảo trì visit at 6 months, hồ sơ cửa on Zalo) aren't live. The strongest value, the guarantees, sits in ticks and the FAQ.
- **Fixes:** [`BONUS_STACK.md`](BONUS_STACK.md); give the guarantees a block on the báo giá ([`VALUE_PERCEPTION.md`](VALUE_PERCEPTION.md) §3).

## 7. Pricing: 4/10
- **Issues:**
  - No anchor anywhere.
  - At or below market on every line, yet the Đức door leaves about 2M per 100M sold after materials, thợ and running costs (`gia-von.md` §4).
  - The battery is added when someone remembers: 5 of 24 motorised orders.
  - Showing +10% VAT makes HTP look dearer than competitors' VAT-free teaser prices (competitor scout, TL;DR 1).
- **Fixes:** [`PRICING.md`](PRICING.md).

## 8. Messaging: 7/10
- **Issues:** the rubric and the 14 Nov rebuild made the pages strong. Meta is the gap: 14 chats, 1 phone number, 0 báo giá from 1 to 8 Dec, already on hold by the decision of 8 Dec.
- **Fixes:** keep Meta on hold until replies are fast; use the outcome angle under a real photo when it restarts.

## 9. Objections and trust: 6/10
- **Issues:** spoken answers exist for price, "tham khảo" and the spouse (sales-funnel §4). Nothing answers "motor hư thì sao?", and HTP's 1-year motor warranty is the one term where a competitor beats it on paper (Austdoor motors 3–5 years, competitor scout §7).
- **Fixes:** [`OBJECTIONS.md`](OBJECTIONS.md); ask Hùng Thịnh what warranty stands behind the SH400/SH600 motors before promising longer ⚠️.

## 10. Top priority fixes

1. **Make the paper match the promise.** One warranty sentence on the báo giá ("Nan cửa bảo hành 5 năm; motor và phụ kiện 1 năm, tính từ ngày bàn giao"), the CRM's warranty months to match, đúng hẹn with the install date added as a fifth term, and one đền wording. All the terms were decided on 14 Nov; this is text in `baogia.py` and `hopdong.py`.
2. **Fix the price where HTP works for free, and make the battery a column.** Đức +10% ⚠️, two-column quote for every motorised cửa cuốn ([`PRICING.md`](PRICING.md)).
3. **Close the loop after install.** Hồ sơ cửa at handover, a bảo trì visit at 6 months, and the warranty-expiry reminder the CRM already supports but has sent 0 times.

## 11. Quick wins (this week, no new decision needed)

- Tick "Kèm mã QR chuyển khoản" on every báo giá sent when asking for the cọc.
- Call the 8 open báo giá (about 233.6M), as the sales funnel already says.
- Make a call list of the 14 KH buyers behind the 16 motorised cửa cuốn orders that have no battery; one call each, no group message.
- Save every báo giá the day it goes out, so the chase works.

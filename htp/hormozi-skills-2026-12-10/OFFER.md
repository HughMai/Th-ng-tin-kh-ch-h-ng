# OFFER.md: the trade account offer (Gói Thầu Đúng Hẹn)

**Skill:** `hormozi-skills:hormozi-offer` · **Applied to:** repeat trade buyers, niche A in [`MARKET_RESEARCH.md`](MARKET_RESEARCH.md) · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of 8 Dec; terms from [`../ads/lp-offer-2026-11-14.md`](../ads/lp-offer-2026-11-14.md) §6 (Hughie's answers of 14 Nov) and `product/htp-crm/baogia.py`. **Status:** proposal. ⚠️ = Dad decides before anyone promises it.

## 0. Why this offer, and not the retail one

HTP already has a retail Grand Slam Offer: 3 ĐÚNG, a 30-minute price and pay-after-install, built on 14 Nov and live on all 14 `/lp` pages. Rebuilding it here would repeat that work. Its weak spots are audited in [`OFFER_AUDIT.md`](OFFER_AUDIT.md).

The skill's brainstorm (step 4) gave five directions:

| Option | Offer | Speed to launch | Ease of selling | Proof needed | Fulfilment | Fit |
|---|---|---|---|---|---|---|
| A | **Trade account** for thầu and dealers who reorder | Days: it's terms, not product | Easy: they already buy | Have it: 26 repeat buyers | Same doors, plus a named contact and a statement | Strong |
| B | Retail rebuild (3 ĐÚNG + menu + after-sale) | Live already; fixes only | Medium | Have it | Same | Done 14 Nov |
| C | Repair → bảo trì ladder for any-brand doors | Weeks | Medium | Partly | Thợ time | Good; see [`PRODUCTIZATION.md`](PRODUCTIZATION.md) |
| D | B2B fit-out projects (chains, factories) | Months | Hard | Need a profile | Big jobs | Later |
| E | Flood barriers | Months | Unknown | None | New product | Test only |

**Recommended: A.** It follows the skill's own order (urgent pain, clear outcome, easy targeting, proof of demand, simple delivery): 26 buyers already bring 53% of revenue and reorder every 22 days or so, and the offer costs HTP service, not price. B stays live and gets the fixes; C is the ladder's entry.

## 1. Business snapshot

- **What HTP does:** makes cửa cuốn, cửa kéo and nhôm kính in its own xưởng in Bình Thủy and installs them across miền Tây.
- **What this offer sells:** the same doors, on terms built for people who buy doors for someone else's house.
- **Stage:** live product, no account terms. Repeat buyers call Dad and wait for his free hours.
- **Channel:** Dad's phone and Zalo, site visits, and the builders the lead scout already follows (memory §4, 16 Nov).

## 2. Target market

- **Market:** construction in Cần Thơ and the provinces around it.
- **Segment:** thầu xây nhà phố and đại lý or thợ who order doors at least every few weeks.
- **Why:** 14 repeat ĐL buyers brought 855.7M (37%) and 12 repeat KH buyers, mostly thầu buying at retail price, 397.5M (17%) in 144 days.

## 3. Ideal customer avatar

- **One sentence:** a thầu or door dealer in the Mekong who hands doors to their own client on a schedule, orders from HTP every few weeks, and loses face, and sometimes money, when a door is late or wrong.
- **Situation:** calls Dad for a price, waits a day or three, chases on Zalo for the date, settles up whenever.
- **Pain:** slow quotes; no date they can repeat to their client; asking "cửa tới đâu rồi?"; công nợ argued from memory.
- **Failed attempts:** keeping two or three suppliers to hedge; national brands' dealer programs that compete on "chiết khấu XX%" (Adoor's own ad); doing doors with their own crew.
- **Desired outcome:** below.

## 4. Dream outcome

- **Primary:** gửi kích thước buổi sáng, trưa có giá; cửa tới công trình đúng ngày ghi trên giấy.
- **Emotional:** never again stuck between a late supplier and an angry chủ nhà.
- **Status shift:** they become the thầu whose doors arrive when they said.
- **Statement:** *Một số điện thoại lo cửa cho công trình của anh: 30 phút có giá, ngày giao ghi trên giấy, cuối tháng một bảng kê.*

## 5. Obstacles

1. Waiting for a price.
2. Price changes between quote and order.
3. Measuring errors.
4. No slot in peak season (Tết).
5. Late delivery.
6. No idea where the door is.
7. Not knowing who to call when Dad is busy.
8. Công nợ disputes.
9. Fear of thinner material with their own name on the job.
10. Install quality reflecting on them.
11. Their client calling them about warranty later.
12. Paperwork their client asks for (CO/CQ, warranty card).
13. Shipping to another province.
14. Payment friction.
15. A cheaper supplier's discount.

## 6. Solution map

| # | Obstacle | Solution | Delivery | Exists today? |
|---|---|---|---|---|
| 1 | Waiting for a price | Báo giá in 30 minutes in working hours, from the standard table | CRM table (the "Bảng giá chuẩn" copilot) | Promised to retail since 14 Nov; ⚠️ Dad must let standard doors go out without him |
| 2 | Price changes | Báo giá holds for 30 days | A line on the báo giá | ⚠️ new |
| 3 | Measuring errors | HTP measures in Cần Thơ; outside, the thầu fills a phiếu đo with photos | Template | ⚠️ template new |
| 4 | No slot | Each account can hold install or delivery slots a week ahead | The CRM's install date | ⚠️ Dad sets how many |
| 5 | Late delivery | Đúng hẹn: 1% off per late day, capped at 10% | Already in `hopdong.py`; put it on every trade báo giá | In the contract only |
| 6 | Where's my door | Zalo message when the door enters production and when it's ready | The CRM already tracks the stage | ⚠️ no customer-facing message yet |
| 7 | Who to call | One named contact and one number per account | Person | ⚠️ who |
| 8 | Công nợ disputes | Monthly bảng kê with VietQR | Sổ nợ + biên nhận (live since 26 Nov–5 Dec) | Data live; the monthly send isn't |
| 9 | Material fear | CO/CQ per bộ; đền 100% giá trị hợp đồng if materials differ | On every báo giá today | Live |
| 10 | Install quality | Chạy thử and nghiệm thu before the 70% | Live | Live |
| 11 | Warranty calls | HTP's thợ handles warranty on doors HTP installed | Policy | Live in practice |
| 12 | Paperwork | Hồ sơ cửa: CO/CQ photo, slat and motor model, install date, warranty end, sent on Zalo | CRM data + bot | ⚠️ designed 14 Nov, not built |
| 13 | Shipping | Chành xe on fixed days to the main provinces | Schedule | ⚠️ |
| 14 | Payment friction | QR on the bảng kê and biên nhận | Live (opt-in per print) | Live |
| 15 | Cheaper discount | No discount. Speed and the dated promise are the value | Positioning | Policy |

## 7. Core offer

- **Name:** **Gói Thầu Đúng Hẹn** (internal and on the page; on the phone Dad just says "bên em giữ lịch cho anh"). Other names in [`PITCH.md`](PITCH.md) §3.
- **What's included:** items 1–12 in the solution map: 30-minute báo giá, measure or phiếu đo, held slots, đúng hẹn penalty, progress messages, one contact, monthly bảng kê, hồ sơ cửa for their client, CO/CQ and đền 100%, chạy thử before payment.
- **Terms:** the price tables HTP already uses (ĐL table for dealers, KH table for thầu typed KH). No new discount. New dealers: first three orders paid on delivery, then a written credit limit (3x plan §3C) ⚠️.
- **Format:** an account, not a contract; a one-page terms sheet Dad hands over or sends on Zalo.
- **Time to first win:** the first báo giá, within 30 minutes of the first size sent.

## 8. Bonus stack

From [`BONUS_STACK.md`](BONUS_STACK.md) §5. Each costs labour or nothing, never steel:

| Bonus | Purpose | Value |
|---|---|---|
| Bảng giá bỏ túi (PDF of the account's own price table, updated when prices change) | They quote their client on the spot | No đồng value: HTP doesn't sell it |
| Phiếu đo có ảnh (template) | Removes measuring errors outside Cần Thơ | — |
| Ảnh công trình để gửi chủ nhà (photos of similar jobs, house numbers blurred) | Helps them close their own client | — |

## 9. Value stack

Service terms have no list price, so the stack shows what each part saves the thầu, in their own units:

| Component | What it saves | Standalone value |
|---|---|---|
| 30-minute báo giá | 1 to 3 days of waiting per job | days |
| Đúng hẹn penalty | A late 20M order costs HTP 200k a day, up to 2M | up to 10% of the order |
| Held slots before Tết | A job that would otherwise slip past Tết | the job |
| Monthly bảng kê | Arguments about what's owed | — |
| Hồ sơ cửa | Their client's warranty questions go to HTP | — |

**Price hypothesis:** no fee. The "price" is ordering through HTP and paying on the bảng kê date. **Why:** dealer gross margin is about 12.6%, so HTP can't buy loyalty with price, and Hormozi's own rule holds: there is no strategic benefit to being the second-cheapest supplier.

## 10. Guarantee

| Type | Wording | Risk to HTP |
|---|---|---|
| Unconditional | Not possible: doors are cut to size | — |
| Conditional | *Ngày giao ghi trên báo giá. Trễ ngày nào, bên em giảm 1% ngày đó, tối đa 10%, khi công trình sẵn sàng đúng ngày.* | Real money if the xưởng slips; already in the contract |
| Support-based | ⚠️ *Bên em đo mà sai kích thước, bên em làm lại không tính tiền.* | A remade door at a 12–15% margin; applies only when HTP measured |

**Recommended:** 3 ĐÚNG for trade. Đúng vật tư (live), đúng hẹn (move from the contract onto every trade báo giá), and ⚠️ đúng kích thước when HTP measures.

## 11. Positioning

- **For:** thầu and dealers who deliver doors on someone else's schedule.
- **Not for:** one-off buyers chasing the lowest price per m², or anyone who needs long open credit.
- **Unique angle:** the only supplier in the area that puts money behind a delivery date. Đúng hẹn appears on 4 of 24 competitor sites and in 0 of 456 ads, none with a penalty (rubric §3).
- **Statement:** *Xưởng cửa ở Bình Thủy cho thầu cần cửa đúng ngày: 30 phút có giá, ngày giao ghi trên giấy, cuối tháng một bảng kê.*

## 12. Messaging

Hooks:
- Thầu ở Cần Thơ: gửi kích thước buổi sáng, trưa có giá cửa.
- Ngày giao cửa ghi trên báo giá. Trễ ngày nào, bên em chịu 1% ngày đó.
- Cửa cắt tại xưởng Bình Thủy theo số đo công trình, không chờ hàng từ Sài Gòn. ⚠️ True for cửa kéo and Đài Loan, which the xưởng makes from coil; Đức slats come from Minh Tâm in HCM and Úc doors from Long Hùng Phát (gia-von §1), so Dad words it per line.
- Chủ nhà hỏi chừng nào có cửa? Ngày đã ghi trên giấy, anh trả lời được liền.

Outcome bullets:
- Báo giá trong 30 phút, trong giờ làm việc (7:30 đến 17:30, cả tuần).
- Ngày giao ghi trên báo giá, trễ bên em giảm 1% mỗi ngày, tối đa 10%.
- Cuối tháng một bảng kê có mã QR, khỏi ngồi dò lại sổ.

Objection bullets:
- Giá đại lý bên em đã sát. Cái bên em giữ cho anh là ngày giao.
- Ba đơn đầu thanh toán khi nhận hàng, sau đó mở công nợ theo hạn mức ghi trên giấy. ⚠️
- Bên em đo mà sai kích thước thì bên em làm lại. ⚠️

Short description: *Gói Thầu Đúng Hẹn là cách bên em làm việc với thầu lấy cửa thường xuyên: một người lo, 30 phút có giá, ngày giao ghi trên giấy, cuối tháng một bảng kê.*

CTA: *Anh gửi kích thước công trình tới qua Zalo, 30 phút em gửi giá.*

## 13. Launch notes

- **Channel:** one call per repeat buyer from Dad, or from Hughie for him. No group message (Dad's rule). Then the [`LANDING_PAGE.md`](LANDING_PAGE.md) link on Zalo for anyone who wants it in writing.
- **Sales angle:** held slots before Tết, only once Dad names the last chốt date (sales-funnel §7 Q2).
- **Objections to handle:** discount, credit, measuring, distance ([`OBJECTIONS.md`](OBJECTIONS.md) §6).
- **Next actions:**
  1. Dad answers the ⚠️ items: standard-door pricing without him, slots per week, credit rule, đúng kích thước.
  2. Write the one-page terms sheet from §7 (an hour's work once the answers exist).
  3. First call round to the 26 repeat buyers by Sat 19 Dec, oldest last order first.

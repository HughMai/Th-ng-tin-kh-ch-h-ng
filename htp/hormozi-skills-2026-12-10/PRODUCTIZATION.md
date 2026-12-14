# PRODUCTIZATION.md: the standard door, the offer ladder and the revenue flow

**Skill:** `hormozi-skills:productize` (its three outputs, PRODUCTIZATION, OFFER_LADDER and REVENUE_FLOW, in one file) · **Applied to:** HTP's install service, repair and after-sale · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of 8 Dec; `pricing.py`; [`../repair-offer.md`](../repair-offer.md); [`../gia-von.md`](../gia-von.md). Fills queue items 020 (bảo trì), 021 (upsell menu) and 022 (downsell ladder) in `agents/claude-worker/htp-queue/`, which were never run. **Status:** proposal. ⚠️ = Dad decides.

# Part 1: Service → product

## 1. Current service

- **Offered:** cửa cuốn, cửa kéo and nhôm kính, measured, made in the xưởng, installed; repairs on request.
- **Delivered:** every job is custom. Dad prices almost every door himself (124 of 132 door lines in the 12 Nov data), so each quote is a small consulting job.

## 2. Repeatable components already built

| Component | Where it lives |
|---|---|
| Per-m² price tables, KH and ĐL | `pricing.py` `_PRICES_KH` / `_PRICES_DL` |
| Motor tier picked by door area; small-door surcharges | `pricing.py` `_MOTOR_TIERS`, `get_surcharges` |
| Cut lists for the xưởng | `pricing.so_xuong_keo` |
| Báo giá, biên nhận, phiếu tính tiền, hợp đồng | `baogia.py`, `hopdong.py` |
| The 3 ĐÚNG terms | `baogia.py` `_DIEU_KHOAN` |
| A suggested range from the table | The "Bảng giá chuẩn" copilot in `views.py` |

The pieces of a product exist. What's missing is the rule for when they're enough.

## 3. The productized system: HTP 5 bước

For the buyer:
1. **Gửi ảnh, 30 phút có giá.**
2. **Đo trong ngày** (inside Cần Thơ, free).
3. **Báo giá tại chỗ:** three configurations, the install date, the cọc by QR.
4. **Lắp, chạy thử, nghiệm thu, rồi trả 70%.**
5. **Hồ sơ cửa trên Zalo, bảo trì sau 6 tháng.**

Inside HTP, the productizing rule is one definition: **a standard door** is one the table prices without judgement. ⚠️ Suggested for Dad: Đài Loan, cửa kéo and Úc in usual sizes, with a table motor tier and table phụ kiện. Those get priced at the measure by whoever measures. Everything else goes to Dad and comes back within 24 hours.

## 4. Format and delivery model

A DFY productized service: same steps, same documents, same promises every time, priced from the table for standard doors.

## 5. Final productized offer

"Cửa trọn gói 3 ĐÚNG", delivered in 5 bước, priced in three named configurations ([`PRICING.md`](PRICING.md) §5).

# Part 2: Offer ladder

## 6. Customer journey

| Stage | The buyer | What they need |
|---|---|---|
| Broken door | Any brand, often not HTP's | A fix today, without being pushed to buy new |
| New door | Building, renovating, replacing | A fair price, a date, no surprises |
| Better door | Has a manual or motorised door | A motor, a battery, a quieter door |
| Kept door | Owns an HTP door | Someone who keeps it running |
| Trade | Buys doors for others | Speed, a date, one contact |

## 7. The ladder

| Level | Name | Price | Outcome | Format |
|---|---|---|---|---|
| Entry | **Cứu Cửa** (repair) · **Kiểm tra 8 điểm** | from 300.000đ; sửa motor from 300.000đ | Door running today; a phiếu with photos says what's worn | DFY visit, same day in Cần Thơ, pay after, 30-day re-fix (Hughie's terms, 14 Nov) |
| Core | **Cửa trọn gói 3 ĐÚNG** | table; median order 9.0M | A new door, at the written price, on the written date | DFY install |
| Premium | **Có motor, cúp điện vẫn mở** (retail) · **Gói Thầu Đúng Hẹn** (trade) | table + motor + battery · trade prices, no fee | Opens from the car and in a power cut · doors on the site's date | DFY / DWY |
| Continuity | **Bảo trì** | 300.000đ a visit | Door keeps running; HTP is the one they call | DFY visit every 6–12 months |

## 8. Ladder flow

- **Repair → core:** the phiếu kiểm tra ends with one named next step and its price (rubric §3b). When it says "thay", that's an install quote.
- **Core → premium:** every motorised quote shows the battery column; every manual quote shows the motor column.
- **Core → continuity:** hồ sơ cửa at handover, the first visit at 6 months ⚠️, the warranty reminder before expiry (the CRM's "Bảo hành sắp hết" list exists; 0 sent).
- **Continuity → premium:** the visit finds the missing battery, the tired lò xo, the door that's due for replacement.
- **Any → trade:** a buyer who orders twice in a quarter gets the account offer ([`OFFER.md`](OFFER.md)).

# Part 3: Revenue flow

## 9. Entry point

The first báo giá, and for strangers with a broken door, the repair visit.

## 10. Upsells

### Upsell 1: Bình lưu điện on every motorised cửa cuốn
- **Why it fits:** the buyer just chose a motor; a power cut makes a motorised door harder to open than a manual one.
- **Price:** 2.200.000đ KH (2.000.000đ ĐL).
- **Evidence:** 19 motorised orders went out without one (16 KH, 3 ĐL); 5 of 24 have one.
- **Size:** at half attach, about +7 batteries per 144 days, roughly +3M revenue a month. The one-time call round to the 14 KH buyers behind those 16 doors is worth up to about 35M. Battery cost isn't logged yet, so profit is unknown ⚠️.

### Upsell 2: Motor on a manual door
- **Why it fits:** the buyer stops getting out of the car to lift the door, and a motor leaves 1.0–1.75M over its cost (gia-von §1).
- **Price:** 3.300.000đ / 3.500.000đ / 4.000.000đ by area tier; Úc 4.500.000đ.
- **When:** at the báo giá (the "Có motor" column), and again at the 6-month visit.

## 11. Downsell

### Downsell 1: a different configuration, never a lower price
| From | To | Price change | Margin effect |
|---|---|---|---|
| Cửa cuốn Đức | Cửa cuốn Úc | about half the price per m² | **Better:** ≈14M kept per 100M vs ≈2M on Đức |
| Đức or Úc | Đài Loan 8zem | lower | Better: ≈22–25M per 100M (model) |
| Có motor | Kéo tay now ⚠️ motor later | −3.3M+ | Same door margin; check with Dad which doors take a motor later |
| Cửa kéo có lá | Cửa kéo không lá | about −100K/m² | Not measured |

- **Why it fits:** it keeps the sale and often raises the margin. *$100M Money Models* calls this a Feature Downsell: less door for less money, never the same door for less.
- **When:** only after "giá cao" or "tham khảo thêm", as the sales funnel line already says: *"Muốn nhẹ tiền hơn thì em làm thêm một bản [cấu hình khác] cho mình xem."*

## 12. Flow logic

| Moment | What appears |
|---|---|
| Báo giá | Three columns: kéo tay, có motor, có motor + bình lưu điện |
| "Giá cao" / "tham khảo" | A second báo giá in a different configuration, the same day |
| Handover | Hồ sơ cửa |
| Month 6 | Bảo trì visit: battery, motor, lò xo, remote as needed |
| Warranty end | The CRM reminder, then a visit offer |

The skill's rule holds: one or two upsells, one downsell, a clear difference in value between them.

## 13. Value increase strategy

| Lever | Revenue per customer goes up because | Size |
|---|---|---|
| Đức +10% | Same door, priced nearer its value | about +4.4M profit a month |
| Battery column | More motorised buyers take the battery | about +3M revenue a month at half attach |
| Bảo trì | A second paid visit for every installed door | 300.000đ a visit; small on its own, large as re-entry |
| Trade account | The 26 repeat buyers order more often and stay | The largest lever: 53% of revenue today |

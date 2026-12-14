# EFFORT_REDUCTION.md: fewer decisions for the buyer, fewer steps to a yes

**Skill:** `hormozi-skills:effort-reduction` · **Applied to:** the retail buyer's journey, plus the in-house effort the buyer ends up feeling · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of 8 Dec; `pricing.py` (motor tiers, quick-adds); [`../sales-funnel-2026-12-08.md`](../sales-funnel-2026-12-08.md). **Status:** proposal.

## 1. Current effort analysis

HTP is done-for-you, so the buyer never lifts a door. Their effort is all in deciding:

- **Steps:** find HTP → describe the door → book a measure → wait for the báo giá → compare → convince the spouse → transfer the cọc → wait → check the door → pay.
- **Decisions:** a cửa cuốn buyer faces four technologies (Đức, Úc, Đài Loan, inox), several thicknesses, colour, motor or not, battery or not, lock. They can't judge most of it, so they say "để tham khảo thêm" and take the question to another shop.
- **Where they get stuck:** choosing a configuration, waiting for the price, and the moment of paying.

> Right now the buyer has to make five or six technical choices nobody has narrowed for them, and wait for a báo giá that depends on Dad's free hours.

## 2. Friction map

| Step | Friction | Why it's hard |
|---|---|---|
| Describe the door | The bot's first message is a catalog and a request to reply again | A second step before anything useful |
| Choose a configuration | 4 technologies × thicknesses × motor × battery | No way to judge; fear of overpaying |
| Wait for the báo giá | Non-standard doors wait for Dad | Time to call a competitor |
| Spouse | Has to explain a technical quote at home | No simple summary to forward |
| Cọc | Bank details by chat unless someone ticked the QR | Fiddly; easy to postpone |
| After install | Nothing to keep; who to call later? | The next repair goes to whoever is nearest |

## 3. Steps to remove

| Step | Why |
|---|---|
| The catalog-first reply | Ask for one photo and the rough size in the first message; send the catalog with the price, not before it |
| A second trip for the báo giá | Price standard doors at the measure ([`TIME_TO_VALUE.md`](TIME_TO_VALUE.md) §4) |

## 4. Steps to simplify

| Step | How |
|---|---|
| Booking the measure | Two near choices: "chiều nay hay sáng mai anh/chị tiện hơn?" |
| Paying the cọc and the 70% | Tick the QR on the báo giá and biên nhận every time money is asked (decision of 30 Nov makes it a tick, off by default) |
| Explaining at home | A three-line summary on top of the báo giá: total, install date, 3 ĐÚNG ([`VALUE_PERCEPTION.md`](VALUE_PERCEPTION.md) §3) |

## 5. Decisions to eliminate

| Decision | Default replacement |
|---|---|
| Which technology | A recommendation by use, said out loud and noted on the báo giá: tiệm mặt tiền → khe thoáng or Úc with motor; nhà ở, kho → Đài Loan; nhà gần sông, muốn bền với nước → inox. ⚠️ Dad writes the real rules |
| Which motor | Already automatic: `pricing.py` picks 300/400/500kg by the door's area |
| Battery or not | Shown by default on every motorised quote as its own column (two-column quote, [`PRICING.md`](PRICING.md) §5) |
| Which configuration | Three named options: Kéo tay · Có motor · Có motor, cúp điện vẫn mở |
| Colour | The 3 most-sold colours first, the rest on request |

## 6. Templates to add

| Template | Replaces | Where |
|---|---|---|
| First reply asking for photo + size | The catalog-first message | Bot and Hughie's Zalo |
| The 6-question checklist | Comparing quotes blind | Under every báo giá ([`BONUS_STACK.md`](BONUS_STACK.md) Bonus 1) |
| Phiếu đo có ảnh | Dealers measuring alone outside Cần Thơ | Trade account |
| Báo giá summary to forward | A spouse reading a parts list | Top of the báo giá |

## 7. Automation (most of it already built)

| Task | Automation | Status |
|---|---|---|
| Lead card from web and Messenger | Automatic | Live |
| Quote chase on day 2 and day 5 | Drafts for the person to send | Live, but fires only if the báo giá is saved when sent |
| Warranty-expiry reminder | CRM template "Bảo hành sắp hết" | Live, sent 0 times |
| "Door entered the xưởng" message | From the CRM stage | ⚠️ not built |
| Bảo trì due list (6 months after install) | From `install_date` | ⚠️ needs install dates; 78 of 150 orders have none |

Every automation stays draft-and-approve. Nothing auto-sends (memory §4).

## 8. Done-for-you additions

| What HTP does | Where it helps | Value |
|---|---|---|
| Measures and prices on the spot | Removes the wait and the second contact | High |
| Sends hồ sơ cửa at handover | Removes "who do I call later?" | High, near zero cost |
| Takes the old door away ⚠️ | Replacement jobs | Dad decides (lp-offer Q6) |

## 9. Simplified flow

What the buyer does, in five steps:

1. Gửi 1 tấm ảnh qua Zalo.
2. Nhận giá trọn gói trong 30 phút.
3. Chọn giờ đo.
4. Cọc 30% bằng mã QR, ngày lắp ghi trên giấy.
5. Xem cửa chạy thử, ký nghiệm thu, trả phần còn lại.

From about ten steps and five or six technical choices to five steps and one choice among three named options.

## 10. Making it feel easy

- **Messaging:** "Anh/chị gửi 1 tấm ảnh, phần đo đạc bên em lo." Show the five steps on the page as numbers, not a paragraph.
- **Structure:** the summary first on the báo giá; the three options side by side; the QR where the amount is.

## Effort the buyer feels but never sees

The biggest delay in the buyer's journey is internal: every non-standard báo giá waits for Dad. Writing down which doors are "standard" and letting the person at the measure price them from the table removes more buyer effort than any template here. That is Dad's decision (sales funnel §7 Q1).

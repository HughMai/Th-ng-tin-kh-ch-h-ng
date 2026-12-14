# TIME_TO_VALUE.md: shorten the wait between "how much?" and a running door

**Skill:** `hormozi-skills:value-accelerator` · **Applied to:** the retail buyer's path from first contact to a door that runs · **Date:** Thu 10 Dec 2026
**Data:** CRM snapshot of 8 Dec; [`../sales-funnel-2026-12-08.md`](../sales-funnel-2026-12-08.md); [`../3x-plan-2026-11-13.md`](../3x-plan-2026-11-13.md) §2; `product-marketing.md` (fabrication times). **Status:** proposal.

## 1. Current time-to-value

| | Today |
|---|---|
| Promised result | A door made to measure, fitted and running |
| Time to full result | Fabrication about 3 days (uncoated) or about 1 week (powder-coated) after the cọc; orders now in production have a median age of 8 days. Full payment comes a median 24 days after the order (3x plan, Nov data) |
| Time to first win | The total price within 30 minutes, if the lead reaches Hughie in working hours (promised since 14 Nov) |
| Key delays | The báo giá waits for Dad's free hours on non-standard doors; Meta chats rarely reach a phone number; nothing tells the buyer what's happening between the cọc and install day |

> Right now the first real result after paying is install day, about a week after the cọc. Before that the buyer hears nothing, and before the cọc the báo giá often waits for Dad.

## 2. Friction map

| Step | Friction | Delay |
|---|---|---|
| First reply | Facebook chats end in questions, not a phone number (1 of 14, 1–8 Dec) | Lead lost |
| Price | The bot sends the catalog first and asks for a reply before a real price (lp-offer §1) | Hours, and a second step |
| Measure booking | No default slot offered | Days |
| Báo giá | Dad priced 124 of 132 door lines by hand (12 Nov data) | 1–3 days, the buyer calls another shop meanwhile |
| Cọc | The QR prints only when someone ticks it (decision of 30 Nov); 11 of 93 KH orders show a cọc | Hours, or no cọc at all |
| Fabrication | Real, about 3–7 days | — |
| Waiting | No message between cọc and install | Feels longer than it is |
| After install | No hồ sơ, no visit, no reminder (0 warranty notices, 1 check-in) | The relationship ends |

## 3. First win definition

- **Before buying:** a total price for their door within 30 minutes, from one photo. It exists as a promise; make it the norm (Hughie answers online leads today).
- **After paying:** the install date in writing on the day of the cọc, then a message the day the door enters the xưởng. The buyer sees progress within hours of paying instead of a week of silence.

## 4. Quick-win asset

| | |
|---|---|
| **Name** | Báo giá tại chỗ (price at the measure) |
| **Format** | The CRM's "Bảng giá chuẩn" copilot (`views.py`), already computing the table price, VAT and a suggested range, used on a phone at the measure |
| **What it does** | Prices standard doors (Đài Loan, cửa kéo, Úc in usual sizes, motor tier by area) without waiting for Dad |
| **Time to result** | Minutes, before leaving the house |
| **Gate** | ⚠️ Dad decides which doors count as standard (sales funnel §7 Q1). Non-standard jobs still go to him and come back within 24 hours |

## 5. Onboarding: the first day after the cọc

| When | What the buyer sees | Exists? |
|---|---|---|
| Hour 0 | Biên nhận cọc on Zalo with the install date | Biên nhận yes; the date only once đúng hẹn is on the báo giá |
| Same day | "Cửa của anh/chị đã vào xưởng, dự kiến lắp ngày [dd/mm]" | ⚠️ new message; the CRM stage already exists |
| Day before install | A call or message confirming the time | Habit to start |
| Install day | Chạy thử with the buyer, nghiệm thu, 70% by QR, hồ sơ cửa sent before the thợ leaves | QR yes; hồ sơ cửa ⚠️ |
| Month 6 | First bảo trì visit | ⚠️ [`BONUS_STACK.md`](BONUS_STACK.md) Bonus 2 |

## 6. Time reduction

- **Remove:** the catalog-then-second-step reply. Ask for the photo and the size in the first message ([`EFFORT_REDUCTION.md`](EFFORT_REDUCTION.md) §3).
- **Simplify:** booking the measure with two near choices ("chiều nay hay sáng mai?", sales funnel §4).
- **Pre-build:** the standard price table at the measure (§4); the QR ticked on every báo giá sent when the cọc is asked.

## 7. Effort reduction

- **Automation that already exists:** web and Messenger leads make a lead card on their own; the day-2 and day-5 chase drafts messages. It fires only if the báo giá is saved the day it goes out.
- **Templates:** the cọc line and the "tham khảo" line in sales funnel §4.
- **Shortcut:** one photo instead of a tape measure for the first price.

## 8. Perceived speed

- Name the clock on the báo giá: "Cửa không sơn khoảng 3 ngày, cửa sơn tĩnh điện khoảng 1 tuần tính từ ngày cọc" ⚠️, only if the xưởng can hold it, since đúng hẹn puts money behind the date.
- Lead with what is fast: "30 phút có giá", "đo trong ngày". Both are true today.
- Break the wait into visible steps (§5): cọc → vào xưởng → hẹn lắp → chạy thử.

## 9. Updated structure

```
Photo on Zalo ──30 min──> total price ──same/next day──> measure + báo giá tại chỗ ──> cọc by QR, date on paper
   ──same day──> "đã vào xưởng" ──3–7 days──> install, chạy thử, 70% ──> hồ sơ cửa ──6 months──> bảo trì visit
```

The first paid result moves from install day to the hour of the cọc (the date in writing), and the first unpaid result stays at 30 minutes.

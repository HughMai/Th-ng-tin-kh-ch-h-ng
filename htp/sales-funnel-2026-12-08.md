# HTP sales funnel: first contact to cọc (2026-12-08)

**Owner:** Hughie · **Status:** proposal; nothing in the CRM, ads or website was changed · **Data:** live CRM snapshot of Tue 8 Dec 2026 (150 orders, 17 Jul to 7 Dec), `decisions/log.md` to 8 Dec, `htp-agency/memory.md`
**Builds on:** [`3x-plan-2026-11-13.md`](3x-plan-2026-11-13.md) §4 Phase 0 and 1, [`growth-plan.md`](growth-plan.md) Lever 1, [`ads/conversion-plan-2026-11-11.md`](ads/conversion-plan-2026-11-11.md), the CRM's `/leads` page, the báo giá chase (`store.py` `CHASE_*`) and `templates_vi.py`

## 0. The short answer

HTP has two funnels. The warm one (Dad's network and word of mouth) brings nearly all the money: 26 of 103 buyers have ordered more than once, and they bring 53% of revenue. The cold one (website, Google, Facebook) gets taps and chats that rarely reach a báo giá. From 1 to 8 Dec, Meta spent ₫712k for 14 chats, 1 phone number and no báo giá.

Nobody can see a conversion rate for either funnel yet. The CRM holds no open leads, and 141 of 150 orders were created the same day as their báo giá, so most quotes are typed in after the customer has said yes. The CRM already has a place for every stage below (`/leads`, báo giá statuses, the day 2 and day 5 chase, cọc payments). The fix is using them when things happen.

Five moves, in order:

1. This week, call the 8 open báo giá (≈233M) one by one.
2. From today, enter every lead and every báo giá when it happens, so the existing chase fires and conversion becomes measurable.
3. Close at the measure: báo giá on the spot or within 24 hours, and the 30% cọc asked in the same conversation, with the VietQR already printed on the báo giá.
4. Online: reply within 5 minutes, move the customer to Zalo, book the measure within 72 hours. Hold ad spend until that works.
5. Dad's network: one call a month to each repeat buyer about their next job.

## 1. What the CRM shows on 8 Dec

| Step | Measured | What it means |
|---|---|---|
| Leads | 0 open leads among 122 customer records; 1 lead event ever logged | Web form leads and Messenger chats with a phone number make a card on their own. Calls and Zalo to 0974 make one only if someone types it in |
| Source | 13 of the 16 records created in December are "Giới thiệu". The dropdown opens blank and is required, so staff picked it | Either referrals and Dad's network dominate, or online leads aren't being entered. Probably both |
| Báo giá | 141 of 150 orders created the same day as their báo giá, including all 18 since 27 Nov | The day 2 and day 5 chase can't fire on a quote typed in after the yes |
| Open pipeline | 8 báo giá in "Đã gửi" since 28 Nov, ≈233.5M (6 KH, 2 ĐL; the largest are 117M and a 55.5M nhôm kính). 4 are past day 5. 2 follow-up touches between them | Logging quotes when sent has started. Follow-up hasn't |
| Lost | 1 (33.3M cửa cuốn, "giá cao", 27 Nov) | Too few to learn from |
| Cọc | 11 of 93 KH orders have a cọc recorded (median 28%): 6 of the 18 orders of 20M or more, 2 of the 50 under 10M | The published 30% policy isn't the practice. HTP carries most retail jobs until handover |
| Repeat buyers | 26 of 103 buyers (25%) bring 53% of revenue, with a median 22 days between orders | Nobody is assigned to call them between jobs |
| Ads (decision log, 8 Dec) | Meta 1 to 8 Dec: ₫712k, 14 chats, 1 phone, 0 báo giá. Google: about 18 call or Zalo taps in 30 days, no job traced back | The cold funnel breaks at the first reply |

## 2. The funnel: four doors, one pipeline

```mermaid
flowchart LR
  A["Mối của ba<br>khách quen, thầu, đại lý"] --> Q
  B["Khách được giới thiệu"] --> R
  C["Website, Google"] --> R
  D["Facebook, Instagram"] --> R
  R["1. Trả lời trong 5 phút"] --> S["2. Hỏi + gửi hình công trình"]
  S --> T["3. Hẹn đo trong 72 giờ"]
  T --> Q["4. Báo giá tại chỗ hoặc trong 24 giờ"]
  Q --> K["5. Chốt + cọc 30%"]
  Q --> N["6. Nhắc ngày 2, ngày 5"]
  N --> K
  K --> L["Lắp, chạy thử, thu 70%"]
  L -->|"hình + đánh giá"| B
```

| # | Stage | Rule | In the CRM | Number to watch |
|---|---|---|---|---|
| 1 | Trả lời | Within 5 minutes in work hours. Online leads: Hughie on 0974. Dad's network: Dad | Lead card on `/leads` with the real source, then "Báo đã gọi" | Leads per door; share answered within 5 minutes |
| 2 | Hỏi + gửi hình | Find out which door, where, the size or a photo, when it's needed, and who decides. Send 2 or 3 photos of a similar finished job nearby from `htp/cong-trinh/` (house numbers blurred) | A note on the lead card | |
| 3 | Hẹn đo | Offer today or tomorrow first, never more than 3 days out, and confirm the evening before. Repairs, motors and parts skip the visit: quote from photos | Call outcome "Đã chốt lịch khảo sát" | Share of leads with a measure booked |
| 4 | Báo giá | On the spot, or within 24 hours. Itemized PDF with VietQR. Two options where it fits, such as with and without bình lưu điện | Báo giá saved the day it's sent ("Đã gửi") | Hours from measure to báo giá |
| 5 | Chốt + cọc | Ask for the 30% cọc in the same conversation as the price, with the real reason and the guarantee the website already publishes | "Chốt" creates the đơn hàng; the cọc is logged as a cọc payment | Share of báo giá that reach cọc, per door; days from báo giá to cọc |
| 6 | Nhắc | Day 2 and day 5, then weekly until won or lost. One person to one customer; phone for anything of 20M or more. Offer another configuration before any discount | Hôm nay page, the 7:30 digest, `nhac` drafts; "Đã nhắn"; won or lost with a lý do | Open pipeline in ₫; lost reasons |

The measure is HTP's sales appointment. *$100M Playbook: Lead Nurture* (Pillar II, Speed) gives the two numbers this funnel runs on: contact leads within 5 minutes, and hold appointments within 72 hours of booking, because the show rate falls as the wait grows. The other stages work on the Value Equation in *$100M Offers*. Job photos from the same district and the published guarantee make the result believable, and a QR on the báo giá turns paying the cọc into a one-minute job.

One of the three fears door buyers have (`copy-rubric.md`, 3 ĐÚNG section) is a shop that goes quiet after quoting. The day 2 call answers it.

## 3. What changes by door

### Mối của ba (repeat builders, thầu, đại lý)

They skip stages 1 to 3: they call Dad and want a price. HTP loses them to a slow or forgotten báo giá, and to nobody calling between jobs. Give them the fastest turnaround HTP has, and one call a month about their next công trình (3x plan, Phase 1 step 4).

### Khách được giới thiệu

They arrive trusting whoever sent them. Ask "Ai giới thiệu anh/chị qua bên em?" and write the name on the lead card. Dad's rule stands: no rewards. Whether Dad calls the referrer to thank them is his decision.

### Website and Google

These people searched for a price ("giá cửa cuốn", "cửa kéo đài loan"), so intent is high and trust is low. Form leads get the catalog over Zalo automatically, but most online leads are calls and Zalo taps to 0974, and those reach the CRM only when Hughie enters them.

### Facebook and Instagram

Intent is low: people there came to be entertained (decision of 5 Dec). The chat has to reach a phone number or Zalo before anything else happens, and 1 in 14 did from 1 to 8 Dec. The 8 Dec decision already holds the Meta ads until the question-button answers end in an easy question and someone answers within 15 minutes, Sundays included.

## 4. Lines for the moments that decide the sale

Say these in your own words. The cọc lines reuse what `/chinh-sach-thanh-toan` already promises, so the customer hears the same terms on the site and from the person.

First reply to an online lead (Zalo or phone):
> Dạ em Hiếu bên cửa Hưng Thành Phát ạ. Anh/chị cần làm cửa gì, nhà ở khu nào ạ? Mình chụp giúp em chỗ cần lắp, em gửi giá tham khảo trước rồi bên em qua đo cho chính xác.

Booking the measure, with two near choices:
> Bên em qua đo tận nơi, trong nội thành không tính phí. Chiều nay hay sáng mai anh/chị tiện hơn ạ?

Asking for the cọc, only after they've agreed on mẫu and giá:
> Anh/chị ưng mẫu này thì mình cọc 30% để xưởng làm đúng kích thước nhà mình. Lắp xong chạy thử êm rồi mình mới trả 70% còn lại. Mã QR chuyển khoản có sẵn trên báo giá luôn ạ.

Only once Dad has set a real cut-off date:
> Lịch lắp trước Tết bên em nhận tới ngày [ngày ba chốt]. Mình cọc hôm nay là em giữ lịch cho mình.

"Để hỏi ý anh/chị nhà" (the spouse close from *$100M Playbook: Closing*, adapted):
> Dạ được chị. Nếu anh nhà đồng ý thì mình làm luôn phải không chị? Chị nghĩ anh nhà sẽ hỏi giá hay hỏi mẫu nhiều hơn? Em gửi thêm hình công trình giống vậy cho anh xem, tối mai em gọi lại chị nha.

"Để tham khảo thêm":
> Dạ anh/chị cứ so. Lúc so mình xem giúp em bên kia ghi độ dày nan, loại motor, có tính ray với công lắp chưa. Báo giá bên em ghi từng món nên so dễ. Muốn nhẹ tiền hơn thì em làm thêm một bản [cấu hình khác] cho mình xem.

Day 2 and day 5: the existing `quote_followup_1` and `quote_followup_2` (type `nhac` in the family group for a draft per khách). For báo giá of 20M or more, call instead of texting.

When they say yes, stop selling and send the QR (*$100M Playbook: Closing*, rule 26).

## 5. Do this first

| # | Move | Owner | Done when |
|---|---|---|---|
| 1 | Call the 8 open báo giá. Ask what's holding each one back, offer a second configuration before any price cut, and mark each won or lost with its lý do | Whoever quoted it | By Sat 12 Dec, all 8 have an outcome or a dated next call |
| 2 | Enter every lead at first contact and every báo giá the day it's sent. Hughie enters the online leads himself, since he answers all of them now. This is 3x plan step 0.5, still open | Hughie (online), whoever types báo giá | Next week's snapshot has open leads, and báo giá saved before their đơn hàng |
| 3 | Close at the measure: whoever measures prices standard doors from the CRM table on a phone, sends the báo giá before leaving and asks for the cọc. Non-standard jobs go to Dad and come back within 24 hours | Needs Dad's yes (§7) | Median hours from measure to báo giá under 24 |
| 4 | Fix the online first reply before adding spend: 5 minutes, Zalo, measure within 72 hours, lead card on `/leads`. Judge Google only after 30 conversions with CRM outcomes (decision log rule) | Hughie | Two weeks of online leads, each with a reply time and an outcome |
| 5 | A monthly call list of the 26 repeat buyers, oldest last order first, with one question about their next công trình | Dad, or Hughie for him | First round done by Sat 19 Dec |

Move 3 is the biggest change and the one most likely to stall. Dad priced 124 of 132 door lines by hand in the 12 Nov data (3x plan §2.2), so today the báo giá waits for his free hours, and every day between the measure and the price gives the customer time to call another shop.

## 6. Weekly scoreboard (Monday, 10 minutes)

| Number | Comes from |
|---|---|
| Leads per door | `/leads`, `source` |
| Share of online leads answered within 5 minutes | `lead_received_at` to `called_at` on the card |
| Share of leads with a báo giá | `first_quoted_at` |
| Share of báo giá that reach cọc, per door | báo giá status and cọc payments |
| Open pipeline in ₫, and the oldest open báo giá | báo giá in "Đã gửi" or "Đang nhắc" |

The CRM stores every one of these fields, but `htp-agency/tools/crm_stats.py` doesn't compute them yet. Read them only after two weeks of complete entry; before that they mostly show how much got entered.

## 7. Decisions only Dad can make

1. Can standard doors be priced from the CRM table at the measure, without him pricing each one?
2. The last order date for installs before Tết (Sat 6 Feb 2027). A real date is the only urgency worth using (*$100M Offers*, Scarcity and Urgency).
3. Which jobs need a cọc. Suggested: anything cut to size needs one; repairs, motors and parts are paid at the end.
4. Whether to ask a happy customer at handover for a Google review or "giới thiệu giúp em". His rule of 21 Oct makes this his call.
5. Later: an on-time promise with a capped penalty, the ĐÚNG HẸN leg of the 3 ĐÚNG stack in `copy-rubric.md`. No competitor puts money behind an install date. It costs real money, so scope it once the CRM tracks promised dates reliably.

## 8. What not to do

- No discount to close. Retail gross margin is about 20.6% (worked out from the price tables; real costs were never measured), so 10 to 15% off takes most of it.
- No referral rewards and no mass texting (Dad, 21 Oct). Every follow-up goes from one person to one customer.
- No auto-send. The chase drafts and a person sends; batch DMs from the bot account risk a ban.
- No new ad spend before the first reply works, and no verdict on a channel before 30 conversions.
- No new CRM screens for this. Every stage above already exists in the CRM; what's missing is entering things when they happen.

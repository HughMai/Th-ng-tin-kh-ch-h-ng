# 02 · Strategist — Plan (audit round)
**Read:** `GOAL.md`, `01-researcher.md`, `.agents/product-marketing.md`, `references/hormozi-playbook.md` (+ `references/hormozi/100m-money-models.md` Classic Upsell / Rules of Downselling, `playbook-lead-nurture.md`, `playbook-proof-checklist.md`), `product/htp-crm/templates_vi.py` (existing Zalo templates), `product/htp-crm/store.py` (`set_order_stage` L1425, `orders_review_due` L1796).

## The one-line strategy
Before we spend anything on finding new buyers, collect the money already sitting in this month's customers: 2 lost cửa cuốn quotes (85M), 14 motorized doors with no battery, and up to 51 fully-paid KH orders that were never asked for a review. While that runs, fix the CRM so the next campaign can be measured.

## What the data says
- **The business in the CRM is smaller and more retail than the brief says.** About 510M/month, ~35 door units/month, KH 75% / ĐL 25% of revenue. The brief says ~800M, 100+ sets, KH 30 / ĐL 70. Take out the 4 jobs of 50M+ and the base is flat at 225–280M/month.
- **Cửa cuốn is the top line, not nhôm kính.** Line items before VAT: cuốn 44%, kéo 32%, nhôm kính/kính/alu 14%. The brief calls nhôm kính "#1 revenue line".
- **Repeat buyers are half the business.** Merging records by phone: 15 of 68 buyers (22%) bring 48% of revenue, with a median of 18 days between orders. The top 10 customers are 52%.
- **Money is on the table this week.** 3 KH quotes worth 87M were lost 15–20 Oct: two cửa cuốn quotes (50M + 35M) and one small one, with 2 of the 3 marked `gia_cao`. Only 4 of 18 motorized cửa cuốn orders have a bình lưu điện. No review has been asked for since 10 Aug.
- **The CRM can't measure marketing yet.** Every buyer's source is the UI default. Quotes get logged only at chốt, so the "93% conversion" isn't real. `install_date` is blank on 83 of 95 orders, so the review, bảo trì and warranty automations can't fire.

### Questions for Hughie (CRM vs brief — not decided here)
1. **Which revenue number is real?** Do dealer orders, nhôm kính jobs, small repairs, or jobs the kỹ thuật viên book still go to paper or Zalo only? If yes, the CRM is incomplete and the brief may be right. If no, the brief needs a v7 (510M, ~35 units).
2. **KH/ĐL: 75/25 or 30/70?** Are some "KH" records really contractors who should count as ĐL-type buyers?
3. **Nhôm kính: #1 line or 14%?** Is it logged under "khác", or not logged at all?
4. **The 8 shared phones (19 records, one phone on 5 KH records):** one contractor, a family, or a staff phone typed in for khách who didn't give one?
5. **Dealer công nợ 146.7M across 9 dealers, 7 with no payment ever logged:** is that real debt, or are payments just not entered?
6. **104 of 110 door lines were priced by hand.** Is the pricing engine wrong, too slow, or not trusted? This decides how fast quotes can go out.

Once these are answered, update `.agents/product-marketing.md` so every agent stops planning off the old numbers.

## Top 3 moves (ranked by money per effort)

### 1. Win back this week's lost cửa cuốn quotes with a different configuration, not a lower price
- **What:** The person who quoted (likely Dad) calls the 50M and 35M cửa cuốn khách by **Fri 23 Oct**, with one alternative ready: a different slat (Đức → Úc 5.2zem or Đài Loan), a different motor, or a different door type, priced as a new báo giá. If one of them wasn't lost on price, ask why on the call and offer the alternative only if it fits. If nobody picks up, send the Zalo follow-up (Writer Piece 1) the same day. The third, small lost quote gets the existing `quote_followup_2` template. No new copy needed.
- **Why:** *$100M Money Models*, Downsell Offers. "No means no for this thing, not no for everything." "Don't drop your price just to get somebody to buy… it's discounting." Change *what they get* (a feature downsell). The brief's rule says the same: never discount the same product. *Lead Nurture Playbook*: Pillar III (send the best leads to the best closer) and Pillar IV (Volume: "nearly half of all salespeople give up after the first attempt"). Right now HTP stops at zero follow-ups.
- **Metric:** both big khách contacted by 23 Oct. **≥1 new báo giá sent by 25 Oct. ≥1 order of 20M+ won by Wed 4 Nov.** Baseline: 0 lost quotes ever recovered.
- **Owner:** Dad (call + configuration) · Writer (Piece 1) · Hughie (log the outcome in the CRM).

### 2. Sell a bình lưu điện to every motorized cửa cuốn that doesn't have one
- **What:** Send one Zalo message (Writer Piece 2) to the KH among the 14 motorized cửa cuốn orders with no battery, by **Sat 24 Oct**. Skip any ĐL orders: the dealer owns that end customer. Give one installed price, plus a free kiểm tra + tra dầu of the door during the visit (Dad to approve). Do the installs in November, before the year-end rush. Going forward, every motorized cửa cuốn báo giá carries a priced battery line.
- **Why:** *$100M Money Models*, The Classic Upsell, "You can't have X without Y." A motorized door with no backup power is the next problem: mất điện and the door won't open. "Current customers *always* have a higher chance of buying your stuff than strangers." The brief already says it "sells itself every power cut", and it's still rainy season. The free check is a Bonus under *$100M Offers* SUBGN. The crew is there anyway, and it doubles as the bảo trì check-in the CRM never sends.
- **Metric:** **≥3 batteries sold from the 14 by Wed 18 Nov** (~20% take). Forward: **battery on ≥50% of new motorized cửa cuốn orders** over the next 4 weeks, up from 4 of 18 (22%) to date, read from `order_items`.
- **Owner:** Dad (price, model, approve the bonus) · Writer (Piece 2) · family sends from the shop Zalo · crew installs · Hughie pulls the list.

### 3. One catch-up review batch for installed KH, then never let it lapse again
- **What:** The family goes through the fully-paid KH orders not yet asked (≤51 orders, fewer once merged by phone; fully paid ≈ nghiệm thu done under lắp xong mới thanh toán). They confirm each one is installed and **type in the install date as they go**, which is also Instrument Fix 1. Then send the review message (Writer Piece 3) by **Sat 31 Oct**. This has to be done by hand: `orders_review_due` only queues orders installed in the last 14 days, so a backfill won't bring these in.
- **Why:** *Proof Checklist Playbook*: set up collection so "fresh testimonials [are] delivered … weekly". Nobody sorts by "oldest", and HTP's newest asked-for review is now 10 weeks old. *Marketing Machine Playbook*: "There are way more customers than there are of us." *$100M Leads*, More → Better → New: get more out of people who already know you (warm) before paying for New. Ranked third because there's no direct cash inside 4 weeks, but it's the only move that compounds into search demand.
- **Metric:** write down today's Google review count first. **≥10 new Google reviews by Wed 18 Nov.** `review_requested_at` logged on every send. After Fix 1 ships, every KH order marked Đã lắp gets asked within 14 days.
- **Owner:** family (tick installed + date, send) · Writer (Piece 3) · Hughie (pull the list, record the baseline).

**Overlap rule:** no phone gets two messages within 7 days. If a phone is on both the battery and review lists, the battery message goes first. The review ask comes after the install visit, and the crew can ask in person while they're there.

### Not this round (and why)
- **Moving contractor-like KH to dealer terms:** no. That's a 10–15% cut for buyers who already pay retail and reorder every ~18 days, and the brief puts 15% at roughly the whole margin. *$100M Offers*, Virtuous Cycle of Price: "no strategic benefit to being the second-lowest priced player." Revisit with a non-price offer (named contact, priority scheduling) after Q4 is answered.
- **Pushing the 7 one-time dealers for more of their business:** wait until công nợ is reconciled (Q5) and the KH/ĐL split is confirmed (Q2).
- **Paid ads or any new channel:** no. Source is 100% default, so LTGP:CAC (*$100M Leads*, "Print Money") can't be computed, and "Better" can't be tested without measurement.

## Fix the instrument first (CRM / product tasks — not marketing)
Owner: **CRM fix** (Hughie + dev agent). Items 1–3 must ship before the next campaign.
1. **Stamp install_date when an order moves to Đã lắp đặt.** `set_order_stage` (`store.py:1425`) changes the stage without setting `install_date`. Fill in today's date if it's blank (editable). Backfill the 57 orders stuck at "Sản xuất xong" (median 33 days old against 3–7 days of fabrication) during Move 3. This turns on the review queue, the 6-month check-in and the warranty-expiry nudges.
2. **Lead source has no default.** At `views.py:1164`, add an empty "— chọn nguồn —" option and make it required. Add "Khách cũ" and "Website" to `SOURCE_LABELS` (`templates_vi.py:22`). Repeat buyers are 48% of revenue and currently have no tag. Treat historic source as "unknown" in reports. Don't backfill it.
3. **Log the báo giá when it's sent, not at chốt.** 91 of 95 orders were created the same day as their quote, so the existing +2/+5-day follow-up nudges (`quote_followup_1/2`) never fire and the real quote→order rate is unknown. Make "new quote" fast enough to do at send time, or create it automatically from the báo giá generator (`baogia.py`).
4. **Merge duplicate customers by phone** (8 phones, 19 records). Warn on a duplicate phone at intake, and check that the repeat-khách picker (commit 3432a39) searches by phone.
5. **Capture xã/quận and the Zalo link at intake.** Address is blank on 85 of 87 records, Zalo-linked 0 of 87. Lower priority: needed for geo-targeting or a Zalo OA later.
6. **Cleanup:** 7 line items under 50k VND, one 0-VND order, one lost quote still linked to an order. `created_at` is the entry date, so batch Friday entry distorts timing: enter orders the same day or add a sale-date field.
7. **Reconcile the dealer ledger** before anyone sends a `debt_reminder`. If dealers are paying and it's just not logged, a reminder insults them.

**Instrument metric (by Wed 4 Nov):** 100% of new customers have a source someone actually chose. ≥90% of orders marked Đã lắp have an `install_date`. ≥50% of new orders have a quote logged at least 1 day before the order.

## Success metric — how we'll know (by 4 Nov / 18 Nov)
| Move | Number | By |
|---|---|---|
| 1 Lost quotes | ≥1 order of 20M+ won back | Wed 4 Nov |
| 2 Battery | ≥3 of 14 sold · ≥50% attach on new motorized orders | Wed 18 Nov |
| 3 Reviews | ≥10 new Google reviews (from today's baseline) | Wed 18 Nov |
| Instrument | source chosen 100% · install_date ≥90% · quote-before-order ≥50% | Wed 4 Nov |

## Brief for Writer
Writer is needed for **3 short Zalo messages**. Each is ≤4 lines with one call to action. Customer-facing copy uses placeholders only: no names, phones or prices in the file.

- **Piece 1 — Zalo · KH whose cửa cuốn quote was lost (2 khách, mostly on price).** Sent after Dad's call, or if he can't get through. Thank them, no pressure. Offer **one** alternative: `{phuong_an_moi}` at `{gia_moi}`, and say in a few words what changes (slat/motor) and what stays the same (bảo hành `{so_thang}` tháng, CO/CQ, lắp xong mới thanh toán). CTA: ask if they'd like the detailed báo giá for this option.
  - Avoid: "giảm giá", "khuyến mãi", "rẻ nhất", any hint that the first price was too high, criticism of the other shop, fake deadlines.
- **Piece 2 — Zalo · KH with a motorized cửa cuốn and no battery (≤14).** Personalise with `{ten}`, `{san_pham}`, `{thang_lap}`. Hook: the real pain, mất điện is when the cửa won't open (xe không ra, tiệm không mở được). One installed price `{gia_binh_luu_dien}` (trọn gói, lắp tận nơi), bảo hành `{bh_binh}`, plus "kiểm tra + tra dầu cửa miễn phí khi qua lắp". CTA: reply to book a time.
  - Avoid: fear tactics (cháy, trộm), invented stats, the English "UPS". Say "bình lưu điện", the customer's word. One price only, no menu.
- **Piece 3 — Zalo · installed, fully-paid KH, never asked, 1–3 months after install (catch-up batch).** Rewrite the existing `review_request` in `templates_vi.py` for a late ask. Open with one line asking how the door is running ("dùng có êm không ạ"), then the review link `{link}`, the same for everyone. Make it easy by suggesting 1–2 sentences on what they had installed and whether it was đúng hẹn.
  - Avoid: "nếu hài lòng" as a condition, asking for 5 sao, any gift or discount for a review. Google treats those as review gating and incentives. No second CTA.
- **Tone (brief → Brand Voice + Customer Language):** warm Miền Tây family voice, "em bên Hưng Thành Phát ạ", anh/chị/em, plain and concrete. Use: báo giá, bảo hành, lắp đặt, đúng hẹn, uy tín, nghiệm thu, CO/CQ. No English. Only use the public number 0945 042 345 if a number is needed at all. Sign as `{nguoi_gui}`.

## Human tasks for Hughie / family
- **Hughie, by Fri 24 Oct:** answer Q1–Q6 above, then update the brief.
- **Dad, today:** choose the alternative configuration + price for the 50M and 35M quotes, and call both by Fri 23 Oct.
- **Dad, by Fri 23 Oct:** battery model, installed price and warranty. Approve the free kiểm tra + tra dầu bonus. Confirm the crew can fit ~3–5 small installs in November.
- **Hughie, before Writer pieces are sent:** pull three lists from the CRM. (a) the KH among the 14 battery orders; (b) fully-paid KH not yet asked, merged by phone; (c) apply the overlap rule. Write down today's Google review count.
- **Family, ~45 min, by Thu 29 Oct:** go through list (b), confirm each job is installed and enter the install date. Leave out anyone with an open complaint and call them instead.
- **Hughie:** check the 5 website-form leads (2 are 60+ days old). Has anyone contacted them outside the CRM? If not, call or send `quote_followup_1` this week.
- **Hughie + Mom:** reconcile the 146.7M dealer công nợ before any dealer push or `debt_reminder`.
- **Hughie:** approve every message before it goes out (nothing auto-sends), and make sure each send is logged in the CRM. Otherwise none of the numbers above can be read.

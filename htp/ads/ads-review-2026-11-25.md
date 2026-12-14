# Google Ads review: conversion, tests, new ads (25/11/2026)

**Read live, changed nothing:** Google Ads 214-275-7239 (Edge profile `google-ads`; "Last 30 days" = 7–24/11, everything since the account opened), the CRM database (read-only), the VPS search-term payload of 24/11, and `/lp/cua-cuon-can-tho`, `/lp/bang-gia-cua-cuon-can-tho` and `/lp/cua-keo-can-tho` at 390×844.

"Tap" = a Google conversion: a call, Zalo or form tap on an `/lp` page. A tap is not a customer.

> **Update, same day.** Hughie: every lead was contacted and 2–3 became real orders. The CRM shows one: ad lead **#124** (cửa cuốn form, 14/11) has the same phone as customer **#128** (cửa cuốn **₫27,427,000**, 17/11), which was entered as a second card. That one order is ~12× the ads' total spend. So "0 quotes" in §2.1 means the orders sit on new cards: an attribution gap, not lost leads. §3 items 3–8 were applied the same day (§8).

---

## 0. The answer

**The ads buy taps at a fair price. The leak is after the tap, and nobody can see it.**

- 18 days, ₫2.22M, 328 clicks → **15 taps** (6 forms, 6 Zalo, 3 calls), plus 1 tap on the ad's own call button and 7 Maps "directions". Those last 8 aren't counted.
- The two live ad groups cost **₫95k a tap** (cửa cuốn ₫86k, cửa kéo ₫119k). The other ₫887k (40% of spend) went to nhôm kính and sửa chữa for 0 taps. Both are paused.
- **CRM: 6 form leads → 0 quotes → 0 orders on their own cards.** (Corrected above: ≥1 became an order on a second card.) The bot found no Zalo for 3 of the 6. The 9 call and Zalo taps went straight to the phones and were never logged. So nobody can say whether the ads have made money.
- One install ≈ ₫3.46M gross profit (runbook estimate, never measured). **One job pays for all 18 days.** Customer #128 (cửa cuốn ₫27.4M, 17/11, source "Google", entered by hand) may already be that job. Ask Dad.
- **Funds: ₫463,553 left, auto-reload off.** At ~₫150k/day + VAT the ads stop around 27–28/11. They already ran dry on 24/11 (Session 64).

**In order:** top up → work the 15 paid taps → fix what happens in the first 2 minutes after a form → fix the ad lines that over-promise → bids.

---

## 1. What the account did (7–24/11)

### By ad group

| Ad group | Now | Cost | Clicks | CTR | Taps | Cost / tap |
|---|---|---|---|---|---|---|
| Cửa cuốn | live, ₫10k bid | ₫858k | 95 | 13.5% | 10 | ₫86k |
| Cửa kéo | live, ₫5k bid | ₫476k | 89 | 16.6% | 4 | ₫119k |
| Nhôm kính | paused | ₫661k | 124 | 15.6% | 0 | — |
| Sửa chữa (Werich) | paused | ₫227k | 20 | 9.2% | 0 | — |
| SUA-CT Sửa chữa | live, ₫4k cap | ₫0 | 0 (11 impr.) | — | 0 | — |
| **Total** | | **₫2.22M** | **328** | 14.5% | **14** | ₫159k |

Last 7 days (18–24/11): ₫934k, 123 clicks, 8 taps, ₫117k a tap. Impression share went from 30% to 56%. 100% of clicks are on phones.

### Taps by type (all conversions)

The campaign's Conversions column says 14; the per-action counts below add to 15 (Google dates a conversion by its click, so one can fall outside the range).

| Action | Count | In the Conversions column? |
|---|---|---|
| form_submit (web) | 6 | yes |
| zalo_click (web) | 6 | yes |
| call_click (web) | 3 | yes |
| Clicks to call (the ad's call button) | 1 | **no** (plan 0.2, still open) |
| Maps: directions | 7 | no |
| Maps: other engagements | 39 | no |

### Keywords that brought taps

| Keyword | Clicks | Taps | Cost / tap | Note |
|---|---|---|---|---|
| [cửa cuốn cần thơ] | 7 | 4 | ₫12k | CTR only 5.2% on 135 impr.; bid raised ₫10k → ₫15k on 24/11 |
| "báo giá cửa cuốn" | 36 | 2.5 | ₫132k | below first page (needs ₫14.0k) |
| "giá cửa cuốn" | 33 | 2.5 | ₫119k | below first page (needs ₫12.5k) |
| "cửa kéo" | 77 | 4 | ₫104k | below first page (₫23k) at ₫5k, but CTR 19%; fine as is |
| "lắp đặt cửa cuốn" | 2 | 1 | ₫18k | low Quality Score |

13 keywords have 0 impressions, mostly the ones added 24/11. **Search terms are clean:** the open no-lead terms in the two live groups (₫379k over 28 days) are long-tail buyer searches at ~1 click each, and ₫0 of it went to terms the bot calls "block". Session 64's negatives worked. Only the brand question is open (Austdoor ~₫30k: does HTP install it?).

### By province (since the 15/11 switch to 5 provinces)

| Province | Clicks | Cost | Taps |
|---|---|---|---|
| Cần Thơ | 86 | ₫532k | 3 |
| An Giang | 45 | ₫330k | 0 |
| Đồng Tháp | 30 | ₫200k | 1 |
| Vĩnh Long | 29 | ₫200k | 2 |
| Cà Mau | 22 | ₫153k | 2 |

5 of 8 taps came from outside Cần Thơ. The samples are small. An Giang's ₫330k is far under the runbook's flag (3 × ₫500k with no lead), so hold.

### Competition (auction insights, Werich, 30 days)

HTP impression share 36%. New in cửa cuốn this week: **cuacuoncuakeo.vn** (Thiên Phú, also lists Vĩnh Long; share 5% → 24% in a week), **cuacuonmientay24h.com** (above HTP in 73% of shared auctions), **cuacuonthienan.com**. Expect cửa cuốn clicks to cost more.

---

## 2. Where conversion leaks

### 2.1 Lead → quote: 0 of 6

| CRM | Arrived (VN) | Bot catalog | Reminder ticked done | Quote |
|---|---|---|---|---|
| #124 cửa cuốn | 14/11 13:19 | sent | 17/11 08:28 | none |
| #125 cửa kéo | 14/11 13:40 | sent | 14/11 14:04 | none |
| #126 cửa kéo | 14/11 18:41 | **no Zalo found** | 17/11 08:28 | none |
| #129 cửa cuốn | 18/11 10:42 | **no Zalo found** | 18/11 10:48 | none |
| #133 cửa cuốn | 18/11 21:07 | **no Zalo found** | 19/11 14:50 | none |
| #137 cửa cuốn | 22/11 14:28 | sent | 23/11 08:26 | none |

- 4 of the 6 reminders were cleared in morning batches 1–3 days later (#124 and #126 in the same second). That looks like clearing a list, not calling. The other 2 were ticked within 6 and 24 minutes.
- Nothing records whether anyone reached them, what price they heard, or why they went quiet.
- **The callback loop is live but has never been tested by a real lead.** Session 67 deployed it on 24/11 at 19:08 (`htp/SYSTEM-MAP.md` §9 still says "not live"). It only times leads that arrive after the deploy (`lead_received_at`), so none of the 12 open leads are on its clock, and no web lead has come in since. The next form lead is its first test: Zalo-group alerts at 5, 10 and 15 minutes, then Telegram to Hughie at 15. `LEAD_OWNER_NAME` is blank (left neutral on purpose).

*Hormozi, Lead Nurture:* reach every lead in under 5 minutes; if they don't pick up, call again straight away, then text 3 times on day one. About half of salespeople stop after the first try.

### 2.2 For half the form leads, the page's promise breaks in the first 2 minutes

- The page says: "Ghi số Zalo … catalog và bảng giá đến Zalo trong 1–2 phút." For 3 of the 6 ad leads the bot found no Zalo account for the number.
- The after-submit box (`ZaloCatalogSent` in `components/LeadForm.tsx`) tells them to allow **"tin nhắn từ người lạ"**. The bot's failure is a different setting: **"tìm kiếm qua số điện thoại"**. The link that would rescue them ("Nhắn Zalo cho bên em") is small underlined text at the bottom.
- **Fix:** put a full-width "Nhắn Zalo cho bên em" button at the top of that box. The customer starts the chat, so no lookup is needed. Keep the call link under it.

### 2.3 The bot's first message gives the next step back to the customer

Now (`CATALOG_TEXT`, `product/htp-crm/app.py`): "Cần đo và báo giá đúng kích thước nhà mình, anh/chị trả lời tin nhắn này, gọi … hoặc nhắn Zalo … ạ." That's three channels and no question, while the page promised "gửi ảnh mặt tiền và kích thước: trong 30 phút có giá".

Proposed: one question, one small task.

> Dạ em chào anh/chị, em là Hưng Thành Phát Door, xưởng cửa ở 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ. Em gửi catalog và bảng giá anh/chị vừa yêu cầu trên website.
> Để báo giá đúng cửa nhà mình, anh/chị nhắn giúp em 2 thứ:
> 1. Ô cửa ngang bao nhiêu, cao bao nhiêu (đo sơ cũng được)
> 2. Một tấm ảnh mặt tiền
> Trong giờ làm việc em gửi giá trong 30 phút ạ. Cần gấp, anh/chị gọi {CATALOG_HOTLINE}.

No price and no "trọn gói" (`guardrails.py` rule). Replies already reach the "Khách hàng qua web" group, photos included (Session 66).

### 2.4 One ad line makes a promise the page limits

- The headline "Khảo Sát Miễn Phí" and the description "Khảo sát miễn phí, báo giá rõ trước khi lắp…" show in all 5 provinces. The page says the survey is free only within Cần Thơ ("miễn phí nội thành Cần Thơ"). Since 15/11, 5 of 8 taps came from outside Cần Thơ.
- That description: 200 impressions, 28 clicks, 0 taps.
- Plan item 0.6 (13/11) is half out of date. The pages now show "từ 500.000đ/m²" and "báo giá rõ từng mục", so "Giá Niêm Yết Rõ Từng Mục" is true now, and it brought 2 taps. Keep it.

### 2.5 The ad is thin

There's one RSA per ad group, both "Average" strength. There's one callout ("Gọi ngay"), no structured snippet and no images. Google shows "Add image assets to your ads in this campaign", and `htp/ads/launch/images/` holds 9 job photos ready to use. With every click on a phone, these extras take up more of the screen.

### 2.6 The keywords that convert bid below the first page

The Cửa cuốn ad group bids ₫10k. "báo giá cửa cuốn" needs ₫14.0k and "giá cửa cuốn" ₫12.5k for page 1, and these two brought 5 of the 10 cửa cuốn taps. New rivals arrived this week (§1). Session 32 first asked yes/no on ₫15k on 16/11.

### 2.7 SUA-CT is on but not running

It got 11 impressions and 0 clicks in 10 days at the ₫4k cap. Werich's repair group paid ₫11.4k a click before it was paused. ₫4k is neither a test nor a pause.

---

## 3. This week

| # | Action | Who | Done when |
|---|---|---|---|
| 1 | Top up; turn on auto-reload | Hughie | Billing shows auto-reload on |
| 2 | Call the 6 form leads (#124, 125, 126, 129, 133, 137); go through the Zalo chats and calls since 11/11 on 0913 / 0963; write each outcome on the CRM card (price given? lost why?) | Dad + Hughie | 15 outcomes written |
| 3 | New `CATALOG_TEXT` (§2.3), deploy `app.py` | Claude, on go | The next lead gets the question |
| 4 | After-submit box: Zalo button first, correct setting named (§2.2) | Claude, on go | Live on the `/lp` pages |
| 5 | Cửa cuốn + cửa kéo RSAs: the swaps in §5.1 | Claude, on go | Read back after reload |
| 6 | Callouts, structured snippet, images (§5.2) | Claude, on go | Assets "Eligible" |
| 7 | Cửa cuốn ad-group bid ₫10k → ₫15k. Budget unchanged | Hughie: yes/no | Read back |
| 8 | Include "Clicks to call" in account goals | Claude, on go | Shows in Conversions |
| 9 | SUA-CT: a ₫10k cap for 14 days with a ₫300k stop-loss, **or** pause it | Hughie | Decided |
| 10 | 1/12: if [cửa cuốn cần thơ] CTR is still under 8% at ₫15k, raise to ₫25k (4 taps from 7 clicks) | Claude | Checked |

---

## 4. Tests: only big ones are readable

At ~5 cửa cuốn clicks a day, an A/B test on tap rate needs about 200 clicks a side to see even a 2× difference. That's ~80 days. A click-through test needs ~1,000 impressions a side, which is ~7 weeks. Headline tweaks can't be told apart at this volume, so test big changes only:

1. **Lead handling (the next 20 form leads):** with the callback loop live and the §2.3 message, count how many get a quote. Baseline 0 of 6; the target is at least 1 in 3. This is the test that decides whether the ads work.
2. **Ad angle (Cửa cuốn, two RSAs side by side):** A = today's ad with the §5.1 swaps, B = offer-first (§5.3). Google rotates them. Read CTR and taps at ~1,000 impressions each, around mid-January.
3. **Tết urgency (1/12 → the cut-off):** §5.4. Compare taps a day before and after.

---

## 5. New ads (paste-ready, lengths checked)

### 5.1 Swaps in the live RSAs

| Out | In | Why |
|---|---|---|
| H: Khảo Sát Miễn Phí (61 impr., 1 click) | **Gửi Kích Thước, Nhận Giá Zalo** (29) | True in every province |
| H: Bấm Gọi Hẹn Khảo Sát (10 impr., 0) | **Lắp Xong, Chạy Thử Mới Trả** (26) | The page's H1 |
| H: Chỉ Đặt Cọc Khi Chốt Đơn (6 impr., 0) | **Đại Lý Mitadoor Cần Thơ** (23) | On the site since Session 61; Dad to confirm |
| D: Khảo sát miễn phí, báo giá rõ trước khi lắp. Cọc khi chốt đơn… (200 impr., 0 taps) | **Gửi ảnh mặt tiền + kích thước qua Zalo, có giá trong ngày. Cọc 30%, lắp xong mới trả.** (85) | Same |

Keep "Xưởng Cửa Cuốn Từ 2005" (5 taps, the best line) and "Giá Niêm Yết Rõ Từng Mục". In the Cửa kéo RSA, swap "Khảo Sát Miễn Phí" and "Bấm Gọi Hẹn Khảo Sát" the same way.

### 5.2 Assets (Werich)

- **Callouts (≤25):** Làm Cửa Từ 2005 · Cọc 30%, Lắp Xong Mới Trả · Trễ Hẹn Giảm 1% Mỗi Ngày · Sai Vật Tư Đền 100% · Cửa Cắt Tại Xưởng · Lắp Tận Nơi Khắp Miền Tây. Every one of them is already on the live pages.
- **Structured snippet, header "Loại":** Cửa cuốn khe thoáng · Cửa cuốn tấm liền · Cửa cuốn nhà xưởng · Cửa kéo thép · Cửa kéo inox · Motor, bình lưu điện
- **Images:** `htp/ads/launch/images/` sq-1…6 (square) and land-1…3 (landscape), plus `logo-1200.png`.

### 5.3 Cửa cuốn RSA "B": offer first (test 2)

Headlines (pin "Cửa Cuốn Cần Thơ" to position 1, as in A):
Cửa Cuốn Cần Thơ · Gửi Kích Thước, Nhận Giá Zalo · Giá Từ 500.000đ/m², Gồm Lắp · Lắp Xong, Chạy Thử Mới Trả · Trễ Hẹn Giảm 1% Mỗi Ngày · Sai Vật Tư Đền 100% Hợp Đồng · Xưởng Cửa Cuốn Từ 2005 · Cửa Cắt Tại Xưởng Bình Thủy · Giá Chốt Không Phát Sinh · Cọc 30%, Lắp Xong Mới Trả · Đại Lý Mitadoor Cần Thơ · Lắp Tận Nơi Khắp Miền Tây

Descriptions:
- Gửi ảnh mặt tiền + kích thước qua Zalo, có giá trong ngày. Cọc 30%, lắp xong mới trả.
- Cửa cắt tại xưởng Bình Thủy, thợ của xưởng mang đến lắp. Giá đã chốt không phát sinh.
- Trễ hẹn lắp giảm 1% mỗi ngày. Sai vật tư đền 100% hợp đồng. Làm cửa cho miền Tây từ 2005.

Final URL: the same as A. The prices are the pages' own ("Giá niêm yết từ 500.000đ/m² — đã gồm vật tư và công lắp"). For cửa kéo use **Giá Từ 540.000đ/m², Gồm Lắp** (27).

### 5.4 Tết (from 1/12; needs Dad's cut-off date)

Tết Nguyên Đán 2027 is Saturday 6/2.
- Headlines: **Lắp Cửa Cuốn Kịp Tết** (20) · **Lắp Cửa Kéo Kịp Tết** (19) · **Đặt Trước {ngày}, Lắp Kịp Tết** (27 with "15/1")
- Description: **Đặt sớm để có lịch lắp trước Tết. Gửi ảnh + kích thước qua Zalo, có giá trong ngày.** (83)
- Put the same date on the pages and quotes (100-leads plan, Phase 3.3). Use it only with a real date: scarcity has to be true.

---

## 6. Don't

- **Maximize conversions** (Google: "+11.4%"): the 14 conversions are taps with unknown outcomes, so it would chase the cheapest taps (price researchers). Revisit once ~15 leads have a CRM outcome.
- **Raise the budget** (Google suggests ₫430k/day): not while the leads aren't being worked.
- **Restart nhôm kính** before the Xingfa page and price (Session 39).
- **Meta ads** before §3 #2 works: the same leak with more volume. The Messenger bot is connected (24/11); a real-message test and app Live mode are still unconfirmed.
- **Location insertion** `{LOCATION(City)}`: Google names Vietnamese places without accents ("Vinh Long").

---

## 7. Questions for Dad

1. Did any of the 15 taps get a price or become a job? Did #128 (cửa cuốn ₫27.4M, 17/11) come from an ad?
2. What's the last day to order and still get installed before Tết?
3. Outside Cần Thơ: is the survey free? What does transport add? (This decides the delta ad copy.)
4. OK to say "Đại lý Mitadoor Cần Thơ" in ads? It's already on the site.

---

## 8. Applied (25/11, Hughie: "apply §3 items 3–8")

| # | Change | Proof |
|---|---|---|
| 3 | `CATALOG_TEXT` asks for width × height + a photo, "trong 30 phút" in working hours; the now-unused `CATALOG_ZALO` removed | CRM live: patched onto the live `app.py` (identical to local before the edit), `/opt/backup-local.sh` first, backup `app.py.bak-2026-11-25-catalog`. `/health` 200, text in the container, bot logged in. Tests pass: catalog, webleads, leads-copilot 8/8 |
| 4 | After-submit box and the sticky bar: full-width "Nhắn Zalo cho bên em" button first, photo + size ask, the right setting named ("tìm kiếm qua số điện thoại") | Website `4bebc2a` (fast-forward on `main`), Vercel success, new chunk live. Checked at 390×844 in light, dark and sticky variants, with `/api/contact` intercepted (no lead sent) |
| 5 | RSA swaps. Cửa cuốn: 3 headlines + the "Khảo sát miễn phí…" description. Cửa kéo: 2 headlines + its "Khảo sát miễn phí, báo giá tận nơi…" description (same problem, same fix) | Read back from the editor; both ads Eligible, same ad IDs |
| 6 | On Werich: 6 callouts, structured snippet "Loại" (Vietnamese header) with 6 values, 9 images from `launch/images/` | All listed on the campaign, "Pending: under review" |
| 7 | Cửa cuốn ad-group max CPC ₫10k → ₫15k | Read back after reload; budget still ₫150k/day |
| 8 | "Clicks to call" | **No change possible.** It is already a Primary action in the account-default Contact goal; Google shows it as not included and its optimization setting is not editable. It counts Call taps on Maps / location ads only (last one 9/11), not the search ad's call button |

**Still open:** top-up + auto-reload; SUA-CT (₫10k test or pause); Dad's 4 questions (§7); orders on a new card instead of the lead's own card (#124 → #128) hide which leads came from ads, so convert the lead card when a lead buys.

---

## Sources

- Google Ads UI, 25/11 ~08:30: campaigns, ad groups, keywords (the saved view hides keywords containing "sửa"), search terms (top 50 rows), ads and RSA asset details, conversion actions, targeted locations, auction insights (Werich), billing summary.
- CRM `/opt/htp-crm/data/htp.db` (`mode=ro`): customers, touches, quotes, orders, lead_events. VPS `/opt/htp-crm/.env` (names only), container start times.
- VPS `/opt/ads-review/done/2026-11-24-1795566012-8418fa.json` + `cache.json` (150 open no-lead terms, 28 days).
- Code: `product/htp-crm/app.py` (`CATALOG_TEXT`, `_deliver_catalog`, `/bot/sla`), `store.py` (`evaluate_sla_tick`), `Website-HTP-mitadoor/components/LeadForm.tsx` (`ZaloCatalogSent`).
- `htp/ads/100-leads-plan-2026-11-13.md` (§3 margin math, Phase 0–3), `references/hormozi/playbook-lead-nurture.md`.

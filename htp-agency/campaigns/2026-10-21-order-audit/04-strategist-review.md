# 04 · Strategist — Review
**Read:** `03-writer.md`, `02-strategist.md` (Brief for Writer), `.agents/product-marketing.md` (Brand Voice, Customer Language, Objections), `product/htp-crm/templates_vi.py`, `views.py:584–598` + `views.py:2472–2489`, `app.py:2016–2032`, `store.py:1796–1813` (`orders_review_due`), `baogia.py:434–442` (VAT rows).

## Verdict: APPROVED
No copy changes. All three pieces meet the brief. What's left is facts only Dad has (hand chain, warranty on the alternative, VAT basis, battery price) and fill rules for Hughie's lists. Those are gates in the checklist below. **Piece 2 does not go out until Dad answers the hand-chain question.**

## Rulings on the Writer's notes

**1. Piece 3 stays inside `{ten}` / `{san_pham}` / `{link}`: accepted.** Checked: `render()` (`templates_vi.py:92–94`) only fills in `{link}` by default, and `views.py:589` and `app.py:2030` pass only `ten` and `san_pham`. Any other placeholder in a `TEMPLATES` entry would crash with a KeyError, both on the home board and in the Zalo bot "nhac" reply. Piece 3 having no sender name is fine because it goes from the shop Zalo, and that account is the sender. Pieces 1 and 2 are filled in by hand and never become `TEMPLATES` entries.

**2. New key `review_request_late`: don't add it. Replace the live `review_request` instead.**
- The catch-up batch is a one-off, pasted by hand from Hughie's list. No code path would ever call the new key (`orders_review_due` only looks back 14 days and needs stage `dang_lap`), so it would be dead code. The Python block in 03 stays in that file as reference only.
- The live `review_request` (`templates_vi.py:84–88`) says "**Nếu anh/chị hài lòng** với bộ {san_pham}…". That's the conditional my brief banned as review gating. Today it barely fires (7 asks ever). Once Fix 1 ships, it fires on every KH order marked Đã lắp. So in the **same PR as Fix 1**, replace its body with the Writer's fresh-install version: line 1 becomes "Chào {ten}, em bên Hưng Thành Phát ạ. Bộ {san_pham} nhà mình lắp xong mấy bữa nay, mình dùng có êm không ạ?", followed by Piece 3 lines 2–4. The placeholders don't change, nothing else in the code needs to change, and no test checks the old wording (grepped). Owner: Hughie + dev agent.

**3. Raw `{ten}`: in all three pieces, `{ten}` means xưng hô + tên, typed in by the sender**, e.g. "anh A", "chị B", "cô C", "chú D". Never the bare stored name. It costs nothing on a hand-pasted batch. A "Chào A" to a khách older than the sender loses the reply before they reach line 2. Keep the Writer's "mình / nhà mình" in the body; that was the right call. The live templates have the same bug, so it goes on the CRM backlog as Fix 8 (below). It isn't something to fix in this round.

**4. Hand chain: gate. Piece 2 does not go out until Dad answers: "Do the motors on these orders have a xích kéo tay?"** Most cửa cuốn motors sold here have one. If HTP's do, then "xe không ra được" is something the khách knows is false about their own door, and that costs uy tín on an upsell. The Classic Upsell (*$100M Money Models*, "you can't have X without Y") only works if the Y problem is real for that buyer. Line 2 is ready either way:
- **(A) No manual release:** keep as written.
- **(B) Has a xích kéo tay:** "Bộ {san_pham} nhà mình lắp hồi tháng {thang_lap} chưa có bình lưu điện, lỡ cúp điện là bấm remote không được, muốn lấy xe hay mở tiệm phải kéo xích bằng tay, cực lắm."
- **Depends on the motor (Đài Loan / Úc / Đức):** Hughie tags each row of list (a) with the motor line from `order_items`, and Dad marks A or B for each row.
- "Cúp điện" instead of "mất điện": accepted.

**5. VAT: the number in the Zalo message = the TỔNG CỘNG on the báo giá the khách will receive.** The báo giá prints Cộng tiền hàng, then Thuế VAT 10%, then TỔNG CỘNG (`baogia.py:441–442`).
- **Piece 1:** Dad makes the new báo giá in the generator with **the same VAT setting as the lost quote**. `{gia_moi}` is its TỔNG CỘNG, written with the basis spelled out, e.g. "42.000.000đ (đã gồm VAT)", or "(chưa VAT)" if the original had none. A pre-VAT number set against a VAT-inclusive original looks ~10% cheaper, then goes up when the báo giá arrives. That reads as bait-and-switch. Brand Voice: "Prices and promises upfront — no hiding."
- **Piece 2, which the Writer didn't flag:** "trọn gói" means all-in, so `{gia_binh_luu_dien}` is the amount on the bill. If HTP charges VAT on the battery, the quoted price already includes it. Dad decides this once for the whole list.
- "Em gửi liền" is accepted on one condition: the new báo giá is already made before the message goes out.

**Other notes:**
- **Sender in the greeting (Pieces 1–2): accepted.** Piece 1 goes from the Zalo that sent the original báo giá, so the khách sees it in the same chat. If that's Dad's own Zalo, he swaps "em là {nguoi_gui} bên Hưng Thành Phát ạ" for however he'd normally introduce himself to that khách. The rest stays as is.
- **"Khác" orders render as "bộ sản phẩm": accepted. Type the real product.** The same applies to Piece 2: any cửa cuốn order filed under "khác" gets `{san_pham}` = "cửa cuốn".
- **Piece 3 reply handling: accepted, with one addition.** Log any complaint as a service call on the order (0 logged to date), so the fix gets tracked. Also keep the link in the same message for everyone. Asking "dùng có êm không" first and sending the link only to happy khách is exactly the gating we're avoiding. The Writer did this right.

## Per piece

**Piece 1 · Lost cửa cuốn quotes: ✅ approved as written.** It offers one alternative and says what stays the same (bảo hành, CO/CQ, lắp xong mới thanh toán), with one CTA. It has no giảm giá, khuyến mãi, rẻ, competitor or deadline, and nothing hints the first price was too high. That's a feature downsell, not a price cut (*$100M Money Models*, Downsell: change what they get, not the price of the same thing). Fill rules: `{ten}` per ruling 3, `{gia_moi}` per ruling 5. Use the "Như hồi nãy em có nói…" opening only when the sender is the same person who made the call. One fact gate: line 3 promises "Bảo hành {so_thang} tháng … vẫn giữ y như cũ". See checklist P1-b.

**Piece 2 · Battery upsell: ✅ approved, gated on ruling 4.** It has the pain hook, one installed price, the bonus and one CTA. It says "bình lưu điện", not "UPS", with no fear tactics and no invented stats. Fill rules:
- **Use the no-month version by default.** Piece 2 goes out 24 Oct, before the family's install-date pass on 29 Oct, and `install_date` is blank on 83 of 95 orders. So "bên em lắp cho nhà mình" is the default. Use "lắp hồi tháng {thang_lap}" only where `install_date` is already filled in. Never guess the month from the order date, because `created_at` is the date the order was entered (plan Fix 6).
- `{gia_binh_luu_dien}` is the all-in amount (ruling 5).
- KH only.

**Piece 3 · Catch-up review ask: ✅ approved as written.** It opens on the door, gives one link that's the same for everyone, and uses a neutral prompt ("đúng hẹn không"). It has no "nếu hài lòng", no stars, no gift, and one CTA. "Giờ em mới hỏi thăm" is the right tone for an ask 1–3 months late. The structured prompt (what was installed, was it on time) follows *Proof Checklist Playbook* ("collect a structured testimonial after every install"). It also produces reviews that use the brief's own words: lắp đặt, đúng hẹn.

## Final checklist before Hughie sends

**All pieces**
- [ ] Hughie approves every message before it goes out. Nothing auto-sends.
- [ ] Before each paste, check that **no `{` is left** in the text, and that `{ten}` reads "anh/chị/cô/chú + tên".
- [ ] Overlap rule: no phone gets two of these messages within 7 days. If a phone is on both lists, the battery message goes first.
- [ ] Send from the Zalo that already has the chat with that khách, **~10–15 a day, not one burst**. That way the family answers every reply the same day, and there's less risk of the account being flagged for bulk sending.
- [ ] The Q1–Q6 answers are due **Sat 24 Oct**. The plan said "Fri 24 Oct", but the 24th is a Saturday.

**Piece 1 (Dad calls and sends by Fri 23 Oct)**
- [ ] P1-a · **Dad:** pick the alternative for the 50M and 35M quotes, and make the new báo giá with the same VAT setting as the lost one **before** anything is sent.
- [ ] P1-b · **Dad:** does the alternative slat or motor carry the same warranty as the original? If not, change line 3 to: "Phương án này vẫn có CO/CQ đầy đủ, bảo hành {so_thang} tháng, lắp xong mới thanh toán ạ."
- [ ] Call first. Send Piece 1 after the call (using the "Như hồi nãy" opening), or the same day if nobody picks up.
- [ ] **Hughie:** log the new báo giá in the CRM the moment it's sent, so the +2/+5-day nudges fire. Log the outcome by Wed 4 Nov.
- [ ] Third, small lost quote: paste `quote_followup_2` by hand, with the `{ten}` rule applied.

**Piece 2 (send by Sat 24 Oct)**
- [ ] **Dad, by Fri 23 Oct:** hand-chain answer A or B (ruling 4); battery model; installed price written as the amount on the bill (VAT decided); `{bh_binh}`; whether the crew can fit ~3–5 installs in November.
- [ ] **Dad:** approve the free kiểm tra + tra dầu. If he says no, cut line 3 after "bảo hành {bh_binh}" and end with a period.
- [ ] **Hughie:** list (a) is KH only, merged by phone, with each row tagged by motor if the chain answer differs by motor. Month goes in only where `install_date` is filled. `{san_pham}` = "cửa cuốn" even for orders filed as "khác".
- [ ] Log every battery sold as a new order with a bình lưu điện line, so the ≥3-of-14 target can be read from `order_items`.

**Piece 3 (send by Sat 31 Oct)**
- [ ] **Hughie, today:** write down the current Google review count (the baseline). Open `https://g.page/r/CRtKU-gKY9OxEAI/review` on a phone signed in to a non-HTP Google account, and confirm it opens the write-a-review box for Hưng Thành Phát.
- [ ] **Hughie:** list (b) covers fully-paid KH never asked, merged by phone, after applying the overlap rule.
- [ ] **Family, by Thu 29 Oct, on each order page:**
  1. Move the stage to Đã lắp đặt/đã giao.
  2. Under "Ghi ngày lắp đặt", **change the date from today's default to the real install date** (the right week is close enough). If today's date is left in, the order drops into the 14-day queue with the old "Nếu hài lòng" template and the warranty dates shift by months.
  3. Send Piece 3.
  4. Tap **"Đã xin đánh giá"** straight away.
- [ ] Leave out anyone with an open complaint and call them instead. If a reply brings up a problem, fix it first, log a service call, and don't send the link again.

**CRM (Hughie + dev agent, in the same PR as Fix 1)**
- [ ] Replace the `review_request` body as set out in ruling 2. Don't merge `review_request_late`.
- [ ] Add Fix 8 to the backlog: xưng hô for `{ten}` in the live templates. Hughie counts how many customer names already start with an honorific (counts only, no names in any file). If most don't, add a xưng hô field at intake.

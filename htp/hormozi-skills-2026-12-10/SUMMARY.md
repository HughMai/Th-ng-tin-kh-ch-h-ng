# SUMMARY.md: all 17 hormozi-skills run on HTP

*Generated in the format of the plugin's `hormozi-orchestrator`: Thu 10 Dec 2026. Data: the CRM snapshot of 8 Dec (`product/htp-crm/data/prod-snapshot-2026-12-08.db`, read-only) and Enki's HTP docs. Nothing here has been sent, published or changed in the CRM or on the website.*

## 1. Your offer in one paragraph

Hưng Thành Phát makes and installs cửa cuốn, cửa kéo and nhôm kính from its xưởng in Bình Thủy, Cần Thơ, and puts the price and the date on paper: a price within 30 minutes of a photo on Zalo, a 30% cọc, and the other 70% only after the door has run and the buyer has signed the nghiệm thu. For thầu and dealers who order every few weeks, **Gói Thầu Đúng Hẹn** adds the delivery date on the báo giá with 1% off for every late day, one contact and a bảng kê each month, at the same table prices.

## 2. Key decisions made

| Decision | Choice | Reasoning |
|---|---|---|
| Target customer | Trade first: thầu and dealers who reorder. Retail stays live; repair is the way in for strangers | 26 repeat buyers brought 53% of revenue in 144 days, and no offer was built for them ([`MARKET_RESEARCH.md`](MARKET_RESEARCH.md)) |
| Core problem | Trade: slow prices and late doors. Retail: fear of phát sinh and thinner material | Trade buyers lose face when a door is late; retail fear is in the customer research |
| Dream outcome | The door on site on the written date, at the written price | Measurable: the date is on the báo giá, with 1% a day behind it |
| Delivery model | DFY for retail and repair; DWY for dealers | Dealers install their own jobs ([`DELIVERY_MECHANISM.md`](DELIVERY_MECHANISM.md)) |
| Price point | The CRM tables; Đức +10% ⚠️; three named configurations per cửa cuốn; no fee for the trade account | Đức keeps about 2M per 100M sold and still sits under Austdoor's published range after the raise ([`PRICING.md`](PRICING.md)) |
| Offer name | Gói Thầu Đúng Hẹn (trade); 3 ĐÚNG (retail, live since 14 Nov) | MAGIC: names the avatar, the goal and the container ([`PITCH.md`](PITCH.md) §3) |
| Guarantee | 3 ĐÚNG: đúng vật tư (live), đúng hẹn (move from the hợp đồng onto the báo giá), đúng kích thước when HTP measures ⚠️ | Conditional guarantees; no competitor puts money behind a date (0 of 456 ads) |

## 3. What Dad decides (every ⚠️ in this folder)

Price and paper, the first four (BUSINESS_MODEL §9 points here):
1. **Đức +10% on new retail quotes**, and khóa ngang at the table price (one went out at cost on #172). About +4.4M of profit a month at today's volume ([`PRICING.md`](PRICING.md) §4).
2. **+5% on the other retail door tables from Fri 1 Jan**, with December quotes holding today's price, plus a nhôm kính price review. About +8M a month. The "từ" prices on the bảng giá pages change the same day.
3. **Three named configurations on every cửa cuốn báo giá:** kéo tay / có motor / có motor, cúp điện vẫn mở ([`PRICING.md`](PRICING.md) §5).
4. **Print the install date and "trễ ngày nào giảm 1%, tối đa 10%" on every báo giá.** It's already in the hợp đồng and on the 10 install pages.

Trade terms:

5. Which doors get priced from the table without him, so the 30-minute báo giá holds ([`PRODUCTIZATION.md`](PRODUCTIZATION.md) §3).
6. Install slots held per week for accounts; the credit rule after three paid-on-delivery orders; đúng kích thước; who the one named contact is; the "không giành khách" rule from the dealer kit.
7. The last chốt date for installs before Tết (Sat 6 Feb 2027). No Tết urgency line goes out without it.

After-sale and smaller items:

8. Is the first bảo trì visit (300.000đ, contents listed in [`BONUS_STACK.md`](BONUS_STACK.md)) included with every door?
9. Which manual doors can take a motor later; the travel charge outside Cần Thơ; lead times by line (the July dealer kit says about 3 days, about a week for sơn tĩnh điện).
10. Publishing job sizes on the trade page, and asking repeat thầu in person for a sentence of testimonial (under his rule that's still only a proposal).

## 4. Top 3 priority actions

1. **Make the báo giá match the promises, this week.** One warranty sentence in `baogia.py` (`_DIEU_KHOAN` prints "12 tháng"; the site says nan 5 năm, motor and phụ kiện 1 năm; the CRM stores 24 months on every order), the install date and the 1% line once Dad OKs item 4, and the QR ticked whenever the cọc is asked. The objections about phát sinh, late crews and warranty then have paper behind them ([`OFFER_AUDIT.md`](OFFER_AUDIT.md) §10).
2. **Get Dad's four price and paper decisions in one sitting.** Then use the three-column quote on every cửa cuốn, and call the 14 retail buyers behind the 16 motorised doors that have no battery, one call each (up to about 35M of batteries at 2.2M each).
3. **Open the trade account by Sat 19 Dec.** Once items 5–7 are answered, Dad (or Hughie for him) calls the 26 repeat buyers one at a time, oldest last order first, using the long pitch in [`PITCH.md`](PITCH.md) §10. Anyone who wants it in writing gets [`LANDING_PAGE.md`](LANDING_PAGE.md) as a one-page PDF. Track báo giá turnaround, on-time deliveries and orders per buyer each month.

## 5. What was built (file index)

All in `htp/hormozi-skills-2026-12-10/`:

| File | Skill | What it contains | Use it when |
|---|---|---|---|
| [`MARKET_RESEARCH.md`](MARKET_RESEARCH.md) | market-research | Six scored niches, pain map, buyers vs browsers, three validation tests | Choosing who to target first |
| [`BUSINESS_MODEL.md`](BUSINESS_MODEL.md) | business-model | Margins by line, seven models compared, growth path, risks | Deciding where the next hour goes |
| [`OFFER.md`](OFFER.md) | hormozi-offer | Gói Thầu Đúng Hẹn: avatar, 15 obstacles, solution map, terms | Writing the trade terms sheet |
| [`OFFER_ANGLES.md`](OFFER_ANGLES.md) | offer-angles | Ten Vietnamese angles on the retail offer, top 3, by channel | Testing ad and post messages |
| [`OFFER_AUDIT.md`](OFFER_AUDIT.md) | audit-offer | The live retail offer scored on 10 dimensions; top fixes, quick wins | Fixing the báo giá |
| [`VALUE_PERCEPTION.md`](VALUE_PERCEPTION.md) | value-perception | Names, the five-block báo giá, framing, anchoring | Rewording the báo giá and pages |
| [`BONUS_STACK.md`](BONUS_STACK.md) | bonus-stack | Three retail and four trade bonuses, each tied to an objection; capacity check | Adding to the báo giá and the pitch |
| [`TIME_TO_VALUE.md`](TIME_TO_VALUE.md) | value-accelerator | Friction map, first win, the "báo giá tại chỗ" asset | Speeding up the first contact |
| [`EFFORT_REDUCTION.md`](EFFORT_REDUCTION.md) | effort-reduction | Steps removed, defaults, templates, the five-step buyer flow | Simplifying what the buyer decides |
| [`DELIVERY_MECHANISM.md`](DELIVERY_MECHANISM.md) | dfy-dwy-diy | DFY/DWY/DIY scores by customer type, hybrids, offer ladder | Matching service to buyer |
| [`PRICING.md`](PRICING.md) | pricing-strategy | Line-by-line prices vs market, the three-step raise, tiers, experiments | Dad's price sitting |
| [`PRODUCTIZATION.md`](PRODUCTIZATION.md) | productize | "HTP 5 bước", the standard door, the offer ladder, upsells and downsells | Quoting without Dad; the after-sale plan |
| [`OBJECTIONS.md`](OBJECTIONS.md) | objection-destroyer | Hidden beliefs, proof, Zalo-ready replies for retail and trade | Measure visits, Zalo chases |
| [`PITCH.md`](PITCH.md) | hormozi-pitch | Value equation, 7 names, guarantees, short/medium/long Vietnamese pitch | Dad's calls to repeat buyers |
| [`HOOKS.md`](HOOKS.md) | hormozi-hooks | 30 hooks (10 types × retail, repair, trade), top 3, Google headlines checked to 30 characters | Ads, posts, page heroes |
| [`LANDING_PAGE.md`](LANDING_PAGE.md) | landing-page-copy | The trade page / capability profile, hero to FAQ, in Vietnamese | Building `/thau` or a one-page PDF |
| [`LEAN_OFFER_SYSTEM.md`](LEAN_OFFER_SYSTEM.md) | idea-to-product | HTP on one page, plus a check against the skill's 50 principles (18 ✅, 25 ⚠️, 6 ❌) | Explaining the whole plan in five minutes |

Not run: `create-plugin`, which builds Claude Code plugins and has nothing to say about doors.

## 6. Outdated lines found in existing docs

No decision needed, just edits (not made, since this run only wrote new files):
- [`../dealer-kit.md`](../dealer-kit.md): the Zalo first-touch script and the "giá cao" reply still say "đền 200%"; the báo giá and the site say 100%.
- dealer-kit.md: "70% doanh thu bên em là từ đại lý". The CRM shows ĐL at 43% of revenue since July.
- dealer-kit.md: the "Program 2 finder fee" for thợ and thầu breaks Dad's 21 Oct rule against referral rewards.
- [`../competitor-pricing.md`](../competitor-pricing.md) §7: HTP's row still says "đền 200%" and a 2–3 year unwritten warranty.
- CRM order #111: the bình tích điện line is 2.600đ, probably meant as 2.600.000đ. Worth a look in the live CRM (the snapshot is read-only).

## 7. How this run worked

- **Install:** `claude plugin marketplace add alexsmedile/hormozi-skills`, then `claude plugin install hormozi-skills@hormozi-skills` at user scope. The `/hormozi-skills:*` commands appear after Claude Code restarts.
- **Stage:** the orchestrator's stage detection puts HTP in Stage E, a mix of B (an offer exists; the cold Meta funnel gave 14 chats, 1 phone number and 0 báo giá for ₫712k) and D (a service business that wants to scale).
- **Method:** each skill's steps and output format were followed directly in this session, aimed where it adds something new: offer, pitch and landing page at the trade account; audit, angles, value, bonuses and objections at the live retail offer; market, model, pricing and productize at the whole business. Numbers were re-checked against the snapshot and the source docs before writing.

## 8. Next session entry point

Bring Dad's answers to §3. Then edit the `baogia.py` and `hopdong.py` text (action 1, with the smoke tests), write the one-page trade terms sheet ([`OFFER.md`](OFFER.md) §13), and build `/thau` from [`LANDING_PAGE.md`](LANDING_PAGE.md). Thirty days after any price change, run the checks in [`PRICING.md`](PRICING.md) §9 against this 8 Dec snapshot.

## 9. One hook to start with today

> "Lắp xong, chạy thử, ký nghiệm thu rồi mới trả 70%."

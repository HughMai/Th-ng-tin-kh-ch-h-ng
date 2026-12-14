# Agency memory

Every agent reads this **before** doing anything. The orchestrator updates it at the end of each run from the agents' "Notes for memory" sections. Facts here are verified; if something you find contradicts them, flag it. Don't silently override.

No customer names or phone numbers in this file, ever.

## 1. Before you start
- **Numbers:** run `python htp-agency/tools/crm_stats.py` first. It is the standard definition of every core metric. Write ad-hoc SQL only for what it doesn't cover.
- **Data:** the live CRM is on the VPS. Local `product/htp-crm/data/htp.db` is **demo data** (12 customers). The orchestrator pulls a fresh snapshot (`tools/pull_snapshot.sh`) at the start of each run; `crm_stats.py` uses the newest one automatically.
- **Existing work:** check §5 before proposing anything. A lot of HTP marketing is already designed, priced or waiting on one approval. Build on it or push it to launch; don't reinvent it.

## 2. CRM data facts & traps (verified 2026-10-21)
- **Order stages:** `cho_san_xuat` (waiting) → `dang_san_xuat` (in production) → `dang_lap` = **"Đã lắp đặt/đã giao" (installed/delivered, terminal)**. `dang_lap` does NOT mean "đang lắp".
- **CRM screen vs table:** the Đơn hàng screen shows only active orders (61 of 95 on 2026-10-21); installed ones live in a separate view. Always say which count you mean.
- **Stages lag reality:** 57 orders sat in `dang_san_xuat` with a median age of 33 days against 3–7 days of fabrication. Many are probably installed. Never treat `dang_san_xuat` as "not installed" for targeting; the family confirms.
- **install_date:** blank on 83/95. Moving an order to `dang_lap` does not set it (`store.py` `set_order_stage`), and the order page's date field defaults to *today*. Backfills must enter the real date.
- **Lead source is meaningless:** the intake wizard's source `<select>` has no default selected (`views.py` ~line 1164), so "Giới thiệu" saves unless changed. ≥90% of records are `gioi_thieu`. Until fixed, no channel can be measured from the CRM.
- **Quotes are logged after closing:** 91/95 orders were created the same day as their quote. Lost quotes *are* logged (7 so far); what's missing is quotes that were sent but not yet decided. Conversion rate and open pipeline are not measurable.
- **Inbound leads leak:** on 2026-10-21 the CRM held 5 leads (4 from the website form, 2 of them under 24h old) with **0 quotes** between them. A `nhac_xong` touch only means a reminder was ticked off, not that anyone made contact.
- **Typo values:** 3 orders are under 10,000 VND (smallest 3,015 VND), almost certainly typed without "000". Flag them; don't silently drop them. (Fact-check, 2026-10-21-order-audit)
- **Duplicate customers:** 8 phones are shared by 22 records. Always count buyers merged by phone (`crm_stats.py buyers` does this).
- **Blank fields:** addresses are blank on 85/87; no customer is linked to Zalo (`zalo_user_id`).
- **Review automation:** `orders_review_due` only queues KH orders with stage `dang_lap`, a real `install_date`, within 14 days. Old jobs need a manual batch.
- **Templates:** CRM message templates (`templates_vi.py`) receive only `{ten}`, `{san_pham}` (+ `{link}`). Any other placeholder crashes. `{ten}` is the raw stored name, so the sender types "anh/chị/cô/chú + tên".
- **Review gating:** the live `review_request` template says "Nếu anh/chị hài lòng". That is review gating, banned by Google. Replacement is pending (CRM fix list, 2026-10-21 audit).
- **VAT:** 82/95 orders carry VAT. Any new price in a message must match the VAT setting of the báo giá it refers to.
- **Vietnamese text search (2026-12-10):** SQLite `lower()` only folds ASCII, so `lower(x) LIKE '%tích điện%'` misses "bình tích Điện" (3 of the 6 battery lines). Fold case in Python (`str.casefold()`). Order #111's battery line is 2.600đ, another typed-without-"000" value.

## 3. Business numbers
**CRM, 17 Jul → 20 Oct 2026** (re-run `crm_stats.py` for current values):
- 95 orders, ~500M per 30 days, average 16.8M, median 9.1M. 4 orders ≥50M = 36% of value.
- **KH 75% / ĐL 25% of revenue.**
- Item mix: cửa cuốn 44%, cửa kéo 32%, nhôm kính/alu/tôn ~14%, phụ kiện 9%.
- 68 buyers merged by phone; **15 repeat buyers (22%) = 48% of revenue**.
- công nợ outstanding 146.7M.

**Brief/decision-log numbers:**
- **Margins (measured, decision 2026-08-11):** retail GM **20.6%**, dealer GM **12.6%**. That is ≈1.65M gross profit per 8M retail door; retail LTGP ≈2.22M. Blended ~15% (brief). Budget acquisition against these, never against revenue.
- **⚠️ Unresolved:** the brief says ~800M/month, 100+ sets and ĐL ~70% of revenue; the CRM says ~500M, ~35 units/month and ĐL 25%. Either work isn't logged or the brief is stale. These are Q1–Q6 in the 2026-10-21 audit; answers were due Sat 24 Oct. Don't build dealer-heavy plans until resolved.
- **Channel verdict rule (decision log):** 30 conversions before judging a channel. Don't kill or scale on 5.

## 4. Decisions in force
- **2026-10-21: fix the CRM data before any paid marketing; start with existing customers** (warm outreach, referrals, reviews). Source: order audit.
- **2026-10-21: content = trust-building proof, not chasing views.** HTP is local (Cần Thơ + ĐBSCL), so views outside the service area are worth nothing. Content's job is to convert referrals and local searches. Film every install; measure calls, Zalo inquiries and reviews, never views or followers. Paid ads only geo-targeted, and only after source tracking works. (Full entry: `decisions/log.md`.)
- **No discount war, no dealer-price push to retail buyers.** A 10–15% dealer discount is near the whole margin.
- **Nothing auto-sends.** Agents draft; Hughie or the family approves and sends.
- **Dad's rules (2026-10-21): no referral rewards or incentives, and no mass texting.** His view: good work brings referrals by itself. Plans must grow through visible good work, one-to-one contact (calls, visits, personal messages), proof content and, with his budget OK, geo-targeted ads. Asking a happy customer in person (a review, "giới thiệu giúp em") is only an option to *propose* to Dad, never assume it. The 2026-10-21 audit's battery and review moves were Zalo batches; redo them as at-visit or personal one-to-one asks.
- **Zalo has no posting API (platform limit).** Zalo posts are a ~20-second manual handoff; don't propose fake automation. Facebook publishing is automated via `htp/content-machine/publish.py`.
- **Photo watermarks with technician phone numbers are correct** (staffed kỹ thuật viên lines, decision 2026-08-09). Don't "fix" them. But **Timemark stamps also print the customer's full house number**: blur that line before any public post of a private home. (2026-11-10-quick-fb-profile-posts)
- **2026-11-10: the staff Facebook profile "Hưng Thành Phát"** (lead-scout comments + timeline posts) uses **0913 574 077** (Hughie's choice, though the brief lists it as the ĐL line). **2026-11-16: lead-scout comments switched to 0963 021 639** (`HTP_LEAD_PHONE`) and a trust line: *"Dạ bên em Hưng Thành Phát, xưởng cửa gia đình ở Bình Thủy, Cần Thơ, làm từ 2005, hơn 500 công trình khắp miền Tây. Anh/chị gọi 0963021639 để bên em tư vấn, báo giá ạ."* Timeline posts go through `htp-agency/tools/fb_posts.py`: nothing posts until approved, max one post per 3h, Public audience forced (new accounts default to Friends).
- **2026-11-20: Facebook bot active persona switched to the official Facebook Page "Hưng Thành Phát Door"** (Page profile ID `100041851129169` / `104890471381054`) instead of a personal profile. All Telegram comment responses (via ✅ Đăng button) and timeline posts now post as the official Page. Future Facebook Ads run from this Page and ad account.
- **2026-11-16: lead scout covers kính cường lực and follows people in the trade.** A 25 x 4 m glass-front ask from a Phú Quốc thầu (Minh Tuấn PQ, a personal-profile post with no place and no "cửa") was missed. The filter now lists kính cường lực, keeps install/quote asks with no stated place as ⚪ "không rõ", and suggests builders/designers/middlemen as 👤 cards; 👤 Theo dõi follows them and every scan reads their timeline (`leads/people.json`, max 20 a scan). Middlemen ("nhờ mình tìm") are a lead source in themselves: one thầu posts asks for several owners. The staff account's Facebook is in English; on a profile showing Add Friend, Follow sits in the "…" menu.

## 5. Existing HTP marketing assets (`htp/`, check before planning)
| Asset | What / status |
|---|---|
| `referral-program.md` | **PARKED: Dad said no to rewards (2026-10-21).** Was priced 2026-08-11. Don't re-propose incentives |
| `reactivation-campaign.md` | "Kiểm tra cửa mùa mưa bão" Fast Cash reactivation of past khách (2026-07-18). Check status before planning any reactivation |
| `dealer-kit.md`, `dealer-targets.csv`, `dealer-outreach-messages.md` | ĐL recruitment offer, 23 unverified prospects, 23 ready first touches |
| `content-machine/` + `/content-machine` skill | Media inbox → library → draft queue → posted. Draft-only (never posts on its own). Rules: no public prices, no dealer photos, no supplier-watermarked media |
| `content-agent-plan.md`, `social-pack.md` | Always-on content plan (Zalo OA / Facebook / TikTok); 8-week post pack with the 8-template caption rotation |
| `copy-rubric.md` | **Anti-slop gate for all public copy.** The test: "Could Adoor post this, changing only the address?" |
| `cong-trinh/` | Catalogue of past công trình. The proof library for content |
| `fb-copy.md`, `gbp-copy.md`, `fb-follower-sprint.md`, `fb-page-cleanup.md` | Facebook Page + Google Business Profile copy packs |
| `gbp-seo-audit.md`, `search-domination-plan.md`, `onpage-vs-competitors.md`, `backlink-analysis.md`, `map-listings-pack.md`, `submission-pack.md` | Local search plan and fixes |
| `paid-acquisition-plan.md`, `ads/` | Google Ads + Meta plan. **Gated:** tracking IDs not deployed (decision log) |
| `acquisition-proof.md` | Margin / LTGP / CAC math (§2.1) |
| `competitor-analysis.md`, `competitor-pricing.md`, `competitor-copy-teardown.md`, `research/` | Cần Thơ competitors, prices, copy; VN ad library |
| `repair-offer.md` | Sửa chữa & bảo trì offer + pricing |
| `growth-plan.md` | Master Hormozi-grounded growth plan (2026-07-11); other docs cite its § numbers |
| `bang-gia/`, `flyers/`, `review-qr/`, `page-qr/` | Price tables (KH/ĐL), flyers, review and Page QR cards |
| `hormozi-skills-2026-12-10/` | All 17 `hormozi-skills` plugin skills run on the 08/12 snapshot (proposals, 2026-12-10). Start at `SUMMARY.md` (Dad's ⚠️ list). Trade account offer "Gói Thầu Đúng Hẹn" with pitch and page copy; Đức +10% and three-configuration báo giá; 30 hooks; Zalo-ready objection replies |

## 6. Process lessons
- **State the denominator and the definition** of every number (all orders vs active vs installed). The 61-vs-95 confusion came from this.
- **Size a message batch by who can actually receive it now.** The audit first said 66 for a review batch; only 16 were installed. Eligibility beats totals.
- **Check the weekday of every date** you write ("Fri 24 Oct" was a Saturday).
- **Read the code path before trusting a field.** The Strategist found the review-queue window, the template placeholders and the date-field default this way.
- **An unstated exclusion is an error.** The audit's August median (12.9M) silently left out the ≥50M orders; the real median is 13.6M. If you exclude anything, say so in the same line.
- **Records ≠ buyers.** 82 `gioi_thieu` records, but 81 of them bought. Say which one you mean.
- **Staff-profile job posts = photo + "Sản phẩm — địa danh" + phone. Don't describe the picture** (Hughie, 2026-11-10: *"Ảnh 1: lúc bên em tới…"* reads as cringe). The photo and its GPS/Timemark stamp carry the proof. If a caption does say more, claim only what the photo shows: the first draft had 4 lines it couldn't prove (inside/outside, which bay, façade). (2026-11-10-quick-fb-profile-posts)
- **Expect errors in every first draft.** A retro fact-check of the first audit found 12 wrong claims out of ~100; none changed the plan. That's why the gate exists. (2026-10-21)

## 7. What worked / what didn't (from results)
_Nothing measured yet. The Analyst fills this after each campaign's results run._

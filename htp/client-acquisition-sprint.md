# HTP — Client Acquisition Sprint (next 30 days)

**Written:** 2026-07-30. **Owner:** Hughie. **Companion to:** `growth-plan.md` (strategy), `search-domination-plan.md` (organic), `dealer-kit.md` (ĐL), `reactivation-campaign.md` (past customers).

**What this doc is:** not another strategy. Every section below is paste-ready. Total execution time to get all of Tier 1 live: **~2.5 hours of clicking.** Nothing here needs Dad's pricing decision except where marked ⚠️.

---

## The diagnosis — three blockers found by measurement on 07-30

The existing plans are sound and the organic work (Phase 1 indexing) is done. But new-customer flow is blocked by three things no plan in `htp/` had caught, because they're infrastructure, not strategy:

### 🔴 1. HTP has no Facebook Page. It's a personal profile.

`hungthanhphat.vn` links to `facebook.com/profile.php?id=100041851129169`. Probing that URL returns `"userID"` markers and **no `pageID`** — it is a **personal Facebook account**, not a Business Page.

This one fact silently blocks five things the plans assumed were available:

| Blocked | Where it was assumed |
|---|---|
| **Facebook/Messenger auto-reply** | `growth-plan.md` Lever 1c — "Zalo/FB auto-reply". *Impossible on a personal profile.* This is why it was never shipped. |
| **Facebook Ads** — any paid FB traffic requires a Page | Never considered anywhere |
| **Organic Page ranking** | `search-domination-plan.md` §2.8 calls this "the cheapest keyword-relevance win available" — FB Pages rank on **4 of 6** money queries in this market. A personal profile cannot compete there. |
| **Marketplace / Recommendations / Insights** | Never considered |
| **Brand entity signal** — `sameAs` in the site's schema points at a personal account | `backlink-analysis.md` flagged brand confusion; this compounds it |

Also: personal profiles cap at 5,000 friends. A Page has no cap.

### 🔴 2. HTP has no Zalo OA — and the entire business runs on Zalo.

Every quote is sent on Zalo. The customer-facing contact is `zalo.me/0945042345` — **a personal number.** The only "Zalo automation" is a *burner account* running the internal work-group bot.

Zalo OA registration is **free** (Gói Cơ bản = 0đ) and includes **1,000 broadcast messages/month at no cost** to followers, plus **ZNS**, which can message customers **by phone number even if they've never followed the OA**. ([Zalo OA pricing](https://oa.zalo.me/home/documents/guides/chi-phi-van-hanh-tai-khoan-zalo-oa-doanh-nghiep-xac-thuc_4294439646029434342), [Broadcast](https://cnv.vn/broadcast-zalo-la-gi/), [ZNS](https://worldfone.cloud/vi/blog/zns-giai-phap-giup-tang-giao-tiep-toi-da-voi-khach-hang-qua-zalo))

**Why this is the single biggest unlock in this document:** `ACCESS.md` → "Next Steps (Phase 3+)" records that fully-automatic quote follow-up was **deliberately not built**, because batch-DMing from the burner Zalo is "the highest ban risk for the whole group bot." That constraint is real — and a Zalo OA removes it entirely. ZNS is the *sanctioned* channel for exactly this. **The follow-up automation you refused to build for safety reasons becomes safe and legal the day the OA exists.**

Plus: an OA is discoverable in Zalo search and "Tìm quanh đây", carries a verified badge (trust, in a market where `competitor-analysis.md` says trust is the whole moat), and supports auto-reply — which also closes Lever 1c.

### 🟠 3. `hungthanhphatdoor.com` is live, indexable, and stealing brand traffic.

`gbp-seo-audit.md` recorded this as "abandoned, redirect pending." It is **not abandoned.** Fetched today:

- Serves a full HTML site titled **`CÔNG TY NHÔM KÍNH HƯNG THÀNH PHÁT DOOR`**
- `<meta name="robots" content="index,follow">` — actively inviting Google in
- Carries its own `google-site-verification` token
- Resolves to `210.211.119.42` (VN host, not Vercel)
- Serves a contact form **nobody monitors** and phone **0973695058** — ~~a number that appears nowhere in HTP's NAP~~ → **corrected 2026-08-09: a shop kỹ thuật viên who can take calls and book** ([roster](../.agents/product-marketing.md)). The unmonitored form is the leak; the phone reaches a real person

So: every brand search for "Hưng Thành Phát Door" can land a customer on a page where they fill in a form that goes nowhere, and call a number nobody answers. That is a **live lead leak on the highest-intent query there is.** It also splits the brand entity Google is trying to build for `hungthanhphat.vn`.

### The honest strategic read

`growth-plan.md` §Sequence puts ads in **Month 3** ("Decide on ads only now"). That was correct when written — fix conversion before buying traffic. But the leak-sealing work is now largely done (CRM live, quote-chase engine live, review-ask live), and the organic scoreboard says: **absent from all 13 Maps queries, absent from top-10 on all 6 money queries, 8 clicks in 2 months.** Phase 1 indexing helps, but citations and crawl authority compound over *months*.

**Nothing in the organic plan produces a customer in the next 30 days.** Tier 1 below does. And two of the three Tier-1 channels cost nothing.

---

# TIER 1 — this week. Produces customers in days.

## 1.1 Zalo OA — free, ~40 min, biggest single lever

**Do this first.** It costs nothing and it reaches the customers HTP already has.

**Register:** [oa.zalo.me](https://oa.zalo.me) → Tạo Official Account → loại **Doanh nghiệp** → verify with the company's business licence (Công ty TNHH SX - TM - DV Hưng Thành Phát) + Dad's ID. Verification takes 1–3 working days. Pick **Gói Cơ bản (0đ)**.

**OA name** (Zalo has no name-stuffing rule — unlike GBP, keywords here are legitimate):

```
Hưng Thành Phát Door — Cửa Cuốn Cần Thơ
```

**Category:** Xây dựng / Nội thất → Cửa & vật liệu

**Mô tả OA** (paste):

```
Xưởng sản xuất cửa cuốn tại Cần Thơ từ 2005 — 21 năm, 500+ công trình khắp ĐBSCL.
Sản xuất tại xưởng: cửa cuốn · cửa kéo · cửa nhôm kính · lan can · cầu thang kính.
Đại lý phân phối ủy quyền MITADOOR.

✔ Khảo sát & báo giá miễn phí trong 24 giờ
✔ Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại
✔ Bồi thường 100% nếu sai vật tư — CO/CQ đầy đủ từng cửa
✔ Nhận sửa chữa – bảo trì cửa cuốn tận nơi

235–237 Võ Văn Kiệt, P. Bình Thủy, TP. Cần Thơ
Hotline: 0945 042 345 · 0913 574 077
```

**Tin nhắn chào mừng** (auto-sent when someone follows — paste):

```
Dạ em cảm ơn anh/chị đã quan tâm Hưng Thành Phát Door ạ 🙏

Để em báo giá nhanh nhất, anh/chị cho em 3 thông tin này nhé:
1️⃣ Loại cửa: cửa cuốn / cửa kéo / cửa nhôm kính
2️⃣ Kích thước: ngang × cao (mét) — chưa chính xác cũng được ạ
3️⃣ Khu vực lắp: phường/quận nào ạ?

Có 3 thông tin là em báo giá trong 30 phút. Cần khảo sát tận nơi thì bên em qua trong ngày, miễn phí nội thành ạ.
```

**Auto-reply ngoài giờ** (paste):

```
Dạ bên em đã nhận được tin của anh/chị ạ. Ngoài giờ làm việc (8:00–17:30, T2–T7) nên em sẽ trả lời ngay sáng mai ạ.

Nếu cửa đang hỏng cần gấp, anh/chị gọi trực tiếp hotline 0945 042 345 giúp em nhé.
```

**Then — the money move.** The moment the OA is verified, use the free 1,000-message broadcast to run the campaign already written in `reactivation-campaign.md` against the CRM customer list. That doc is marked READY and blocked only on ⚠️ bảo trì pricing. This is past-customer revenue at **zero** acquisition cost, and it's mid-rainy-season right now — exactly the timing that doc says beats "trước mùa mưa".

**And then — unblock the follow-up engine.** Wire `quote-followup` to ZNS instead of burner-account DMs. Same drafted messages from `templates_vi.py`, sanctioned delivery, no ban risk, no human tap needed. That is the L3 build `ACCESS.md` ruled out on safety grounds — and the safety objection dies with the OA.

---

## 1.2 Facebook Page — free, ~30 min

Two options. **Do not delete the personal profile** — it holds the history and the relationships.

- **Preferred:** Facebook's built-in **"Create a Page from your profile"** flow. Keeps followers, migrates some content.
- **If unavailable:** create a fresh Page, then post on the personal profile telling everyone to follow it.

**Page name** (keywords are permitted on Facebook — this is `search-domination-plan.md` §2.8, the cheapest relevance win available):

```
Hưng Thành Phát Door — Cửa Cuốn, Cửa Kéo, Nhôm Kính Cần Thơ
```

**Username:** `@cuacuonhungthanhphat` (fallback: `@hungthanhphatdoorct`)

**Categories:** Door Supplier *(primary)* · Window Installation Service · Glass & Mirror Shop · Contractor

**Giới thiệu** — reuse the OA `Mô tả` block above verbatim. Consistent NAP across every surface is the whole point of `submission-pack.md` §0.

**Button:** Send WhatsApp → no. Use **"Gửi tin nhắn"** (Messenger) + add `zalo.me/0945042345` and `tel:0945042345` in the About links.

**Messenger auto-reply** (Meta Business Suite → Inbox → Automations → Instant reply). This finally ships Lever 1c — paste:

```
Dạ Hưng Thành Phát Door xin nghe ạ 🙏 Bên em đã nhận tin của anh/chị và sẽ báo giá trong 30 phút.

Anh/chị cho em 3 thông tin để em báo nhanh nhé:
1️⃣ Loại cửa (cuốn / kéo / nhôm kính)
2️⃣ Kích thước ngang × cao (mét)
3️⃣ Khu vực lắp (phường/quận)

Gấp thì gọi em: 0945 042 345 ạ.
```

**First pinned post** (paste — this is the trust post, it does the work of a landing page):

```
XƯỞNG CỬA CUỐN Ở CẦN THƠ TỪ 2005 — 21 NĂM, 500+ CÔNG TRÌNH 🏠

Bên em là xưởng thật, không phải đơn vị nhận rồi giao lại cho người khác làm. Từ khảo sát → sản xuất tại xưởng → lắp đặt → bảo hành, một đầu mối chịu trách nhiệm.

Bên em cam kết bằng văn bản:
✅ Khảo sát & báo giá miễn phí trong 24 giờ — có mặt trong ngày, nội thành không tính phí đi lại
✅ CHỈ CỌC 30% — lắp xong chạy thử, nghiệm thu, ký nhận rồi mới trả phần còn lại
✅ BỒI THƯỜNG 100% giá trị hợp đồng nếu sai vật tư — mỗi cửa có CO/CQ đầy đủ
✅ Đại lý phân phối ủy quyền MITADOOR

Sản phẩm: cửa cuốn · cửa kéo · cửa nhôm kính · lan can · cầu thang kính
Nhận sửa chữa – bảo trì cửa cuốn tận nơi.

📍 235–237 Võ Văn Kiệt, P. Bình Thủy, TP. Cần Thơ
📞 0945 042 345 · 0913 574 077
💬 Zalo: zalo.me/0945042345
🌐 hungthanhphat.vn
```

**Then update the website** so schema and links point at the Page, not the personal profile — `sameAs` in the structured data and the footer/social links in `github.com/HughMai/Website-HTP`. One commit, Vercel auto-deploys.

---

## 1.3 Google Ads — the only channel that produces customers this week

Organic is blocked behind crawl authority that takes months. Ads skip the queue entirely. VN CPC runs **3,000–15,000 VND/click** ([Vietnix](https://vietnix.vn/chi-phi-quang-cao-google-ads/), [SEONGON](https://seongon.com/blog/google-ads/bang-gia-chay-quang-cao-google-ads.html)); a low-competition local trade in Cần Thơ should land near the bottom of that band.

**Start at 150,000 VND/day (~4.5M VND/month).** Not higher — the binding constraint is Cần Thơ search *volume*, not budget. Let Google's impression share tell you the ceiling before you raise it.

**Settings:** Search only (uncheck Display + Search Partners) · Geo: **Cần Thơ + 15km radius**, target "Presence" not "interest" · Language: Vietnamese · Bidding: **Maximize Clicks** with max CPC cap 8,000 VND for the first 2 weeks, then switch to Maximize Conversions once call/form conversions are tracking · Ad schedule: 7:00–20:00 daily.

### Ad group A — SỬA CHỮA (highest intent, fastest cash, start here)

Repair is urgent, closes same-day, and every repair visit is a chance to sell a new door, a bình lưu điện, and a bảo trì contract. `competitor-analysis.md` notes the repair SERP is owned by bait-pricing farms with **no workshop behind them** — HTP wins this on "xưởng thật" alone.

Keywords (phrase match):
```
"sửa cửa cuốn cần thơ"
"sửa chữa cửa cuốn cần thơ"
"thay motor cửa cuốn cần thơ"
"cửa cuốn bị kẹt"
"sửa remote cửa cuốn cần thơ"
"thay lá cửa cuốn cần thơ"
"sửa cửa kéo cần thơ"
"thợ sửa cửa cuốn cần thơ"
```
Landing page: `hungthanhphat.vn/sua-chua-cua-cuon-can-tho`

**Responsive Search Ad** — headlines (30 chars max each):
```
Sửa Cửa Cuốn Cần Thơ
Có Mặt Trong Ngày
Xưởng Thật, 21 Năm Kinh Nghiệm
Thay Motor, Lá, Remote
Báo Giá Trước Khi Sửa
Gọi 0945 042 345
Bảo Hành Sau Sửa Chữa
```
Descriptions (90 chars max each):
```
Xưởng cửa cuốn ở Cần Thơ 21 năm. Khảo sát miễn phí, báo giá trước khi làm.
Thợ của xưởng, không qua trung gian. Có mặt trong ngày. Bảo hành đầy đủ sau sửa chữa.
500+ công trình khắp ĐBSCL. Đại lý ủy quyền MITADOOR. Gọi ngay 0945 042 345.
```

### Ad group B — BÁO GIÁ / LẮP MỚI

Keywords (phrase match):
```
"báo giá cửa cuốn cần thơ"
"giá cửa cuốn cần thơ"
"lắp cửa cuốn cần thơ"
"cửa cuốn cần thơ"
"làm cửa cuốn cần thơ"
"bảng giá cửa cuốn"
"cửa cuốn mitadoor cần thơ"
```
Landing page: `hungthanhphat.vn/bao-gia-cua-cuon-can-tho`

Headlines:
```
Báo Giá Cửa Cuốn Cần Thơ
Khảo Sát Miễn Phí Trong 24h
Chỉ Cọc 30%, Lắp Xong Mới Trả
Bồi Thường 100% Nếu Sai Vật Tư
Xưởng Sản Xuất Tại Cần Thơ
21 Năm — 500+ Công Trình
Đại Lý Ủy Quyền Mitadoor
```
Descriptions:
```
Khảo sát & báo giá miễn phí trong 24 giờ. Có mặt trong ngày, nội thành miễn phí đi lại.
Chỉ cọc 30%, nghiệm thu mới trả phần còn lại. Bồi thường 100% nếu sai vật tư, có CO/CQ.
Xưởng cửa cuốn tại Cần Thơ từ 2005. Sản xuất – lắp đặt – bảo hành một đầu mối.
```

### Ad group C — CỬA KÉO & NHÔM KÍNH
```
"cửa kéo cần thơ"
"cửa kéo đài loan cần thơ"
"cửa nhôm kính cần thơ"
"báo giá cửa nhôm kính cần thơ"
"lan can nhôm kính cần thơ"
"cầu thang kính cần thơ"
```
Landing pages: `/cua-keo-can-tho`, `/cua-nhom-kinh-can-tho`, `/lan-can-nhom-kinh-can-tho`

### Negative keywords — add before you launch, all campaigns
```
-tuyển dụng   -việc làm   -tuyển thợ   -lương
-tự làm       -cách làm    -diy         -hướng dẫn
-cũ           -thanh lý    -second hand -giá rẻ nhất
-hà nội       -hồ chí minh -sài gòn     -đà nẵng   -bình dương
-tphcm        -đồng nai    -an giang    -vĩnh long
-là gì        -wikipedia   -hình ảnh    -mẫu 3d    -autocad
```

### Extensions (all campaigns)
- **Call:** 0945 042 345, schedule 8:00–17:30
- **Sitelinks:** Sửa chữa cửa cuốn · Báo giá cửa cuốn · Cửa nhôm kính · Công trình đã làm
- **Callouts:** `Cọc 30%, lắp xong mới trả` · `Đền 100% nếu sai vật tư` · `Khảo sát trong 24 giờ` · `Xưởng tại Cần Thơ` · `21 năm kinh nghiệm`
- **Structured snippet** (Services): Cửa cuốn · Cửa kéo · Cửa nhôm kính · Lan can · Cầu thang kính · Sửa chữa · Bảo trì
- **Location:** link the Google Business Profile to the Ads account. This also puts HTP into Maps ad slots — which is the *only* way onto Maps results while organic Maps ranking is still blocked.

⚠️ **Conversion tracking must be live before you spend.** Track: call-from-ad, `tel:` click on site, form submit, Zalo click. Without it you're buying traffic blind and can't tell ad group A from C.

---

# TIER 2 — weeks 1–4

## 2.1 Kill the `hungthanhphatdoor.com` leak (30 min, highest-intent traffic)

Not cosmetic — it's an indexable brand-exact site with a dead form and a wrong phone number.

1. Vercel → Website-HTP → Domains → add `hungthanhphatdoor.com` + `www.`
2. P.A. Việt Nam → nameservers Nasani → Vercel
3. Verify: `curl -sIL https://hungthanhphatdoor.com` → `301` → `hungthanhphat.vn`
4. ⚠️ An `MX` record exists (`mail.hungthanhphatdoor.com`). Main contact is `hungthanhphat6688@gmail.com` so it's *probably* unused — **check, don't assume**, or recreate the MX at Vercel.
5. ⚠️ **Renew in November.** A brand-exact `.com` lapsing in a market with live "Thành Phát" confusion invites a competitor to grab it.

If the nameserver move stalls, the interim fix costs 2 minutes: log into the old host and replace the site with a meta-refresh to `hungthanhphat.vn`. Stops the leak today.

## 2.2 The dealer (ĐL) engine — biggest volume per hour of effort

ĐL is already **~70% of revenue**. `dealer-kit.md`, `dealer-targets.csv`, and `dealer-outreach-messages.md` were all finished on 2026-07-18 and are sitting unused. One recruited dealer is a *recurring* order stream, not a sale.

**Do:** 10 Zalo first-touches per day from `dealer-targets.csv` for 5 days = 50 targets contacted. Scripts are already written — no drafting needed. Log every touch in the CRM.

At a realistic 10% conversion that's **5 new dealers**, each ordering repeatedly. Nothing else in this document has that leverage per hour spent. The reason this is Tier 2 and not Tier 1 is only that it needs Dad's reputation on the calls, so it moves at family pace.

## 2.3 Free social distribution — Chợ Tốt, Marketplace, local groups

In Vietnam, **45% of businesses rate social networks as highly effective for driving online sales vs 35% for their own website** ([Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnam-e-commerce-sector-2026.html)). HTP is under-invested here relative to the market it sells into.

- **Chợ Tốt** — copy is already written and waiting in `submission-pack.md` §4, marked "not posted." Post the 2 free listings. Free, high-traffic, almost no cửa cuốn competition.
- **Facebook Marketplace** — unlocked by the new Page. List cửa cuốn / cửa kéo / nhôm kính as services with real install photos.
- **Local Facebook groups** — join and post the pinned-post copy (1.2) into Cần Thơ home/build/buy-sell groups. Rule: contribute answers first, sell second. Answer "cửa cuốn nhà mình bị kẹt" questions with genuine help + the workshop's phone. That converts at a rate ads can't touch.
- **`content-machine` skill is already built** for exactly this — 8 weeks of post templates in `social-pack.md`, media dump → approved queue. Run `/content-machine ingest` on the next install photo dump. Cadence floor: 1 post/week.

## 2.4 Finish Phase 2 citations — all copy already drafted

From `search-domination-plan.md` §6, all still outstanding, all paste-ready in `submission-pack.md`:

| # | Target | Action |
|---|---|---|
| 2.1 | canthoreview.vn | Email sent 07-23, silent — **call to nudge, overdue** |
| 2.2 | Chợ Tốt | Post (see 2.3) |
| 2.3 | googlemediavn | Fix the 2022 address still misrouting customers |
| 2.4 | toplistcantho.com | Correct + expand the existing listing |
| 2.5 | **CADOOR** — Cần Thơ door trade association | ⭐ Highest-quality prominence available; Mitadoor sponsors it, a 21-year local manufacturer belongs in it |
| 2.6 | **Mitadoor dealer PR** | HTP is an authorized distributor and appears nowhere on `mitadoor.com.vn`. Ask the rep — this citation is already earned, just unclaimed |
| 2.7 | Trang Vàng + yellowpages.vn | HTP is **not listed**; competitors are |

## 2.5 Review velocity with the right words

GBP is 5.0★ (~25 reviews) — **best in market** — and `gbp-seo-audit.md` measured that it's moving nothing, because the reviews don't contain the words customers search. Reviews that name **what was installed** and **which ward** feed Maps relevance directly.

Adjust the review-ask in `templates_vi.py` to prompt (never script) that detail:

```
Dạ nếu anh/chị thấy ổn, anh/chị dành 1 phút đánh giá giúp bên em nhé — có ghi giúp em loại cửa đã lắp và ở phường nào thì quý lắm ạ, để khách khác ở gần dễ tìm bên em hơn 🙏
```

Also: **reply to every review in Vietnamese** — the `/htp-review` skill already drafts these.

---

# The math — what to expect

Unit economics from `discovery.md`: ~800M VND/mo revenue ÷ 100+ door sets = **~8M VND average order**, ~15% gross margin = **~1.2M VND gross profit per door set**.

| Channel | Cost/month | Realistic new jobs/mo | Confidence |
|---|---|---|---|
| Zalo OA broadcast → reactivation | **0 đ** | 3–10 (bảo trì + repeat + referral) | High — existing warm customers |
| Facebook Page organic + Marketplace + groups | **0 đ** | 2–6 | Medium — depends on posting cadence |
| Google Ads @150k/day | ~4.5M đ | 3–8 | Medium — capped by Cần Thơ search volume |
| Dealer recruitment (5 new ĐL) | 0 đ + time | recurring stream, not one-off | High — 70% of revenue is already ĐL |
| Citations + reviews | 0 đ | compounding, 60–90 day payback | High but slow |

Even the pessimistic column is **+8–15 jobs/month ≈ +10–18M VND gross profit** against ~4.5M VND of spend. The Ads line is the only one that costs money and it's the one to cut first if it underperforms.

**Be honest about the ceiling:** Cần Thơ is not a big search market. Ads will plateau, probably below the budget cap. That's precisely why Zalo OA and the dealer engine matter more — they don't depend on search volume at all.

## What to measure — add to the weekly scoreboard in `growth-plan.md`

1. Zalo OA followers + broadcast open rate
2. Facebook Page reach + Messenger conversations started
3. Google Ads: cost per conversion **per ad group** (kill any ad group above 500k VND/job)
4. Dealer touches sent → replies → visits → first orders
5. Which channel each new customer names when asked "anh/chị biết bên em qua đâu ạ?" ← **the single most important number here.** Ask it on every call.

---

# The 7-day list, ranked

| Day | Task | Time | Blocker |
|---|---|---|---|
| 1 | Register Zalo OA (1.1) | 40 min | Business licence + Dad's ID |
| 1 | Create Facebook Page + Messenger auto-reply (1.2) | 30 min | — |
| 2 | Post 2 Chợ Tốt listings (copy is written) | 15 min | — |
| 2 | Interim meta-refresh on `hungthanhphatdoor.com` (2.1) | 10 min | Old host login |
| 3 | Google Ads account + conversion tracking + ad group A only | 60 min | Payment card |
| 3 | Update site `sameAs` + footer → new FB Page | 15 min | — |
| 4 | Ad groups B + C live; link GBP to Ads | 30 min | — |
| 4 | Call canthoreview.vn to nudge (2.4) | 10 min | — |
| 5 | 10 dealer Zalo touches (scripts written) | 45 min | Dad on standby for callbacks |
| 5 | ⚠️ Settle bảo trì pricing with Dad — unblocks reactivation + continuity | 20 min | **Dad's decision** |
| 6–7 | Zalo OA verified → first broadcast = reactivation campaign | 30 min | OA verification |

**The two ⚠️ decisions only Dad can make:** bảo trì contract pricing (blocks `reactivation-campaign.md` *and* the Lever 2 continuity offer — the doc calls continuity "the biggest structural unlock in this plan"), and the KH nhôm kính price review (market moved +250–450K/m² in 2026 per `competitor-pricing.md`; HTP's table is dated).

---

## What I deliberately did NOT do

- **Did not rename the GBP.** `gbp-seo-audit.md` settled this with signage evidence: name-stuffing risks a suspension that would take all 21 five-star reviews with it. The asymmetry is brutal. Facebook and Zalo OA are where keywords go legitimately — both used above.
- **Did not touch ĐL pricing.** 70% of revenue. Needs volume data first, per `growth-plan.md`.
- **Did not write new warranty or guarantee claims.** Every promise above is copied verbatim from already-approved phrasing in `submission-pack.md` §0 and `.agents/product-marketing.md`. The website repo has a HARD RULE on warranty wording — if any phrasing above conflicts with it, that rule wins.
- **Did not propose TikTok, a rebrand, or a new website.** Nothing new until Zalo OA, Facebook, dealers, and referrals are actually running. That's `growth-plan.md`'s own rule and it's correct.
- **Did not send anything on HTP's behalf.** Every message above is paste-ready and waiting for a human to press send.

*Frameworks © Alex Hormozi (Acquisition.com): $100M Leads (Core Four — More/Better/New, lead getters), $100M Money Models (Four Offer Types), Lead Nurture (speed), Fast Cash.*

# HTP — Paid Acquisition Plan (Google Ads + Meta)

**Written:** 2026-08-09 · **Owner:** Hughie · **Status:** plan, nothing spent yet
**Companions:** [`search-domination-plan.md`](search-domination-plan.md) (organic) ·
[`gbp-seo-audit.md`](gbp-seo-audit.md) (Maps) · [`competitor-pricing.md`](competitor-pricing.md)
(offer gaps) · [`fb-copy.md`](fb-copy.md) (organic FB) · [`fb-follower-sprint.md`](fb-follower-sprint.md)
(Page state)

> **The goal this serves:** be the first result a Cần Thơ customer sees when they search
> *cửa cuốn*, *cửa kéo*, *nhôm kính*. This document covers the **paid** half. The organic
> half is already planned and running in `search-domination-plan.md`.

---

## 0. TL;DR — the read

1. **"First geo result" is three different surfaces, not one.** Map pack, organic top 10,
   and AI answers each rank by a different mechanism. Ads only buy one of them — but it
   happens to be the one that is currently *structurally locked* against you.
2. **Google Ads is the only way past Wall 1 today.** You are absent from 13/13 Maps
   category queries because your GBP name carries no keyword. That is not fixable with
   content, reviews, or citations. **Search ads with a linked location asset render inside
   Google Maps** — a paid pin above the organic three. That is the bypass, and it works
   from day one.
3. **Your Facebook instinct is right, and better than you think.** Per `fb-copy.md`,
   **no door business in Cần Thơ runs Facebook ads at all** — 2 of 340 VN door ads were
   Cần Thơ, neither a door company. Uncontested auction, floor CPMs.
4. **But the free-inspection ad is not really a repair campaign — it's a review machine.**
   Your own audit says review *text* mentioning "cửa cuốn" + ward is the one review lever
   that touches Maps relevance. Every free inspection is a doorstep review ask. The Meta
   budget buys repair jobs *and* the exact signal Wall 1 needs. That is why it is worth
   running even though repair normally sells on search.
5. **Google Ads does not improve organic rank.** You wrote "google ads for ranking and
   competing" — ads and rank are separate systems and always will be. What ads *do* give
   you is (a) position today while SEO compounds, and (b) a Search Terms Report, which is
   free, real keyword research telling you exactly which page to build next.
6. **Every prerequisite that was code is now shipped** (08-09): attribution, conversion
   tracking, `llms.txt`, the wrong-Facebook-link bug. What is left is not engineering —
   ad accounts, a Page rename, the warranty tiers, and the sign.

---

## 1. What "first result" actually means

Customer types `cửa cuốn Cần Thơ`. Depending on device and intent they see up to four
blocks, in this order:

| # | Surface | Ranked by | HTP today | Lever |
|---|---|---|---|---|
| 1 | **Paid search + paid Maps pin** | Bid × Quality Score | Not running | 💰 **Ads — buyable today** |
| 2 | **Map pack** (3 local results) | Relevance · Distance · Prominence | **Absent, 13/13 queries** | 🔒 Blocked by Wall 1 — see §6 |
| 3 | **Organic top 10** | Classic SEO | Absent — and 🔴 **the hub page is not indexed** (measured 08-09) | 📈 Request Indexing first, then `search-domination-plan.md` |
| 4 | **AI Overview / ChatGPT / Perplexity** | Entity clarity, citations, freshness | `llms.txt` written 08-09, awaiting deploy | 🎯 Cheapest, least contested |

**The honest sequencing:** ads win #1 in week one. AI answers win in weeks 2–4 because
nobody is competing. Organic wins in months 3–6 because the field is genuinely weak. The
map pack is last, and it needs a physical decision, not a marketing one (§6).

> 🔴 **Measured 2026-08-09 — [`serp-measurement-2026-08-09.md`](serp-measurement-2026-08-09.md).**
> `site:hungthanhphat.vn/cua-cuon-can-tho` returns *"Không tìm thấy … trong tài liệu nào."*
> The hub is live at 200 but **not in Google's index**, nine days after shipping. The
> organic track has been stalled at the starting line. **Request Indexing in GSC — two
> minutes — moves ahead of every other organic action.** Ads are unaffected; they don't
> need an indexed page.

---

## 2. Prerequisites — spend nothing until these are green

Paid traffic multiplies whatever you already have. If the offer is average and the
tracking is blind, ads multiply average and blind. Hormozi's leaky bucket — *$100M Leads*:
fix conversion before you buy volume.

| # | Blocker | State | Fix | Blocks |
|---|---|---|---|---|
| 2.1 | **Site linked the wrong Facebook account** — schema `sameAs` and the footer both pointed at `profile.php?id=100041851129169` (a personal profile). The real Page is `104890471381054` | ✅ **Fixed, awaiting deploy** — branch `seo/llms-txt-and-fb-link` | `app/layout.tsx` + `components/sections/Footer.tsx` | Both |
| 2.2 | **Page name still generic** — `Hưng Thành Phát Door`, category "Công ty xây dựng", no username | 🔴 Open (`fb-page-cleanup.md`) | Rename to `Hưng Thành Phát Door — Cửa Cuốn, Cửa Kéo, Nhôm Kính Cần Thơ`, claim `@cuacuonhungthanhphat`, add Door Supplier + Window Installation Service | Meta |
| 2.3 | **No conversion tracking anywhere** — the site had no gtag, no dataLayer, no Pixel | ✅ **Code shipped 08-09 — needs your IDs only** | GA4 + Google Ads + Meta Pixel behind env vars; `form_submit`, `call_click`, `zalo_click` wired. See §2.8 | Both |
| 2.4 | ~~**No source field in the CRM**~~ — **wrong diagnosis, corrected 08-09.** `customers.source` already existed *and* was already in the intake UI ("Khách biết mình qua đâu?"). The real gap was narrower and worse: `add_web_lead()` hardcoded `source='khac'`, so **every website lead — the exact place Google Ads traffic lands — recorded as "Khác"**, and the 5 allowed values had no paid/organic split | ✅ **Shipped** | `source_detail` column + `attribution_from_utm()`; utm tags now ride the landing page → POST → CRM. See §2.7 | Both |
| 2.5 | **Warranty unwritten** — competitors publish 5 năm, HTP's 2–3 năm is verbal (`competitor-pricing.md` §7) | 🟠 Open | Write the tiers down. Put them on the site and every báo giá. Free, and it is the one place you lose on paper | Both |
| 2.6 | **Business Manager + ad accounts** | ⚪ Not started | Meta Business Suite → ad account, VND currency, payment. Google Ads account, link GBP + GA4 | Both |

**Nothing here is code any more.** What is left is account setup (2.6), a 20-minute Page
rename (2.2 — also a free organic win, since Facebook Pages rank on 4 of 6 money queries
and, unlike GBP, **Facebook has no name-stuffing rule**), and writing the warranty tiers
down (2.5).

### 2.7 Attribution — shipped 2026-08-09

`customers.source_detail` now carries machine attribution alongside the coarse `source`
the staff dropdown already sets. `store.attribution_from_utm()` maps utm tags to both:

| Landing URL | `source` | `source_detail` |
|---|---|---|
| `?utm_source=google&utm_medium=cpc&utm_campaign=sua-chua` | `google` | `google_ads:sua-chua` |
| `?utm_source=google&utm_medium=organic` | `google` | `google_organic` |
| `?utm_source=facebook&utm_medium=paid_social` | `facebook` | `facebook_ads` |
| no tags | `khac` | `website` |

Design notes worth keeping:

- **The staff dropdown was deliberately left alone.** A walk-in genuinely cannot say
  whether they saw the ad or the map pin. Asking them to guess would manufacture false
  data, which is worse than none. Only web leads — where the answer is actually known —
  get a precise detail.
- **First touch wins.** A repeat phone keeps its original attribution, so a remarketing
  click cannot steal credit from the campaign that found the customer.
- **`source`'s CHECK constraint was not touched.** Extending it would have meant a
  `customers` table rebuild, and SQLite rewrites `REFERENCES customers(id)` in all seven
  child tables during a rename. An additive column carries the same information with none
  of that risk.

**Tag every ad destination URL** — that is what makes this work:

```
https://hungthanhphat.vn/sua-chua-cua-cuon-can-tho?utm_source=google&utm_medium=cpc&utm_campaign=sua-chua
https://hungthanhphat.vn/cua-cuon-can-tho?utm_source=facebook&utm_medium=paid_social&utm_campaign=kiem-tra-mien-phi
```

✅ **The website handoff is done too** (08-09). `lib/attribution.ts` captures the tags on
the landing view and keeps them 30 days; the shared `useLeadSubmit` hook attaches them to
**every** form on the site; `/api/contact` forwards them to `/api/yeu-cau`. This matters
because the tags are gone from the URL by the time most customers actually submit — they
land on `/sua-chua-cua-cuon-can-tho`, browse, and convert on the homepage.

`gclid` / `fbclid` are captured and inferred into a channel as well. Those ride along on
every ad click automatically, so **a destination URL you forget to tag still attributes
correctly** — worth having, given the tagging is done by hand.

### 2.8 Conversion tracking — shipped 2026-08-09

Three tags, each behind its own env var, each rendering nothing until set. Verified against
the production build: with the vars absent, **no tag script appears in the HTML at all**.

| Env var | Value | Buys you |
|---|---|---|
| `NEXT_PUBLIC_GA_MEASUREMENT_ID` | `G-XXXXXXX` | GA4 — behaviour, landing-page quality |
| `NEXT_PUBLIC_GOOGLE_ADS_ID` | `AW-XXXXXXX` | Conversions + remarketing lists |
| `NEXT_PUBLIC_META_PIXEL_ID` | `123456789` | Pixel — Meta lead optimisation |

Events wired: `form_submit` (every lead form), `call_click` and `zalo_click` (the sticky
mobile bar — mobile is most of this traffic and a call is the primary repair conversion).

Two decisions baked in:

- **Conversions fire on a confirmed HTTP 200, never on submit.** Firing on submit teaches
  Smart Bidding to chase clicks that never actually reached the shop.
- **GA4 and Google Ads share one `gtag.js` load.** Loading it twice double-counts every
  pageview, and a doubled conversion count sets tCPA to half its real value.

Paste the IDs into Vercel and redeploy. No code change needed.

---

## 3. Google Ads

> 📦 **Import-ready assets live in [`ads/`](ads/)** — 48 keywords, 80 negatives, and 12
> responsive search ads with utm-tagged URLs, validated against Google's character limits.
> Launch day is a file import, not an afternoon of typing.
>
> ⚠️ **2026-11-07: set up from [`ads/SETUP-RUNBOOK.md`](ads/SETUP-RUNBOOK.md).** Deep
> research ([`reports/Effective Google Ads for HTP.md`](../reports/Effective%20Google%20Ads%20for%20HTP.md))
> changed this section. Launch C1 + an exact-match C4 only, since four campaigns cost
> ≈6,4tr₫/month. There are no forwarding numbers in Vietnam, no Language setting, and no
> +20% mobile bid. Target a radius, not the merged "Cần Thơ", and keep the phone number
> out of ad text. Where §3 and the runbook disagree, the runbook wins.

### 3.1 Why repair first, not new installs

| | Repair | New install |
|---|---|---|
| Intent | Emergency — buys today | Research — buys in 2–8 weeks |
| Competition | SEO bait-farms with no workshop | Adoor, Austdoor dealers, real budgets |
| Your edge | Real workshop, same-day, *sửa xong mới thanh toán* | Price only |
| Ticket | 300K–4tr | 5–20tr+ |
| Attribution | Call → job, same day | Long, messy |

Repair is where the weakest competitors meet the highest intent. Per
`search-domination-plan.md` §3.3 that SERP is *"entirely bait-pricing farms with no
workshop behind them."* You have the counter-position already written and live on
`/sua-chua-cua-cuon-can-tho`: **xưởng thật 21 năm, giá báo trước, không câu kéo.**

### 3.2 Campaign architecture

Geo for all: **Cần Thơ + 15km**, `Presence: people in your targeted locations` (never
"interest" — it wastes budget on HCM researchers). Language Vietnamese. Ad schedule
**07:00–19:00 Mon–Sat**, matching 08:00–17:30 plus a shoulder. Devices: mobile bid +20%.

| Campaign | Type | Match | Daily budget | Landing page |
|---|---|---|---|---|
| **C1 · Sửa chữa** ⭐ | Search | Phrase + Exact | **100K₫** | `/sua-chua-cua-cuon-can-tho` |
| **C2 · Cửa cuốn mới** | Search | Exact only | 50K₫ | `/cua-cuon-can-tho` |
| **C3 · Nhôm kính** | Search | Phrase + Exact | 50K₫ | `/cua-nhom-kinh-can-tho` |
| **C4 · Thương hiệu** | Search | Phrase | 10K₫ | `/` |
| **C5 · Maps pin** | Search + location assets | inherits C1/C2 | — | GBP profile |

**C1 keywords** — highest intent first:

```
[sửa cửa cuốn cần thơ]          [thay motor cửa cuốn cần thơ]
[sửa cửa cuốn]                  [motor cửa cuốn bị hỏng]
[cửa cuốn không lên được]       [sửa remote cửa cuốn]
[cửa cuốn bị kẹt]               [thay lò xo cửa cuốn]
[sửa cửa kéo cần thơ]           [bình lưu điện cửa cuốn]
"sửa cửa cuốn tại nhà"          "thợ sửa cửa cuốn cần thơ"
```

**C2:** `[cửa cuốn cần thơ]` `[báo giá cửa cuốn cần thơ]` `[giá cửa cuốn]`
`[lắp đặt cửa cuốn cần thơ]` `[cửa cuốn đài loan]` `[đại lý mitadoor cần thơ]`
— that last one is a credential no competitor can claim.

**C3:** `[cửa nhôm kính cần thơ]` `[cửa nhôm xingfa cần thơ]` `[lan can kính cần thơ]`
`[vách kính cường lực cần thơ]` `[báo giá cửa nhôm kính]`
Nhôm kính is revenue line #1 (`fb-copy.md`) — do not let cửa cuốn eat the whole budget.

**C4 (defensive, ~10K₫/day):** `"hưng thành phát"` `"hưng thành phát door"`
`"cửa cuốn hưng thành phát"`. You rank #1 organically on brand, so this looks wasteful —
it isn't. `hungthanhphatdoor.com` is your own abandoned namesake domain and competitors
can bid on your name at any time. Cheap insurance.

**Negative keyword list — apply at account level, day one:**

```
tuyển dụng · việc làm · lương · học nghề · thợ phụ
cũ · thanh lý · pass lại · giá rẻ nhất · miễn phí
tự làm · cách làm · hướng dẫn · bản vẽ · autocad · revit · file cad
sản xuất · nhà máy · xuất khẩu · sỉ · nhập khẩu trung quốc
hà nội · hồ chí minh · sài gòn · đà nẵng · bình dương · đồng nai
cửa gỗ · cửa nhựa · cửa thép chống cháy · cửa tự động · cửa kính lùa
```

The last line matters: `cửa cuốn` broad-matches into unrelated door categories, and per
the Maps audit, Google's Vietnamese query understanding around "cửa cuốn" is loose enough
to return a **spring-roll shop**. Be aggressive with exact match early.

### 3.3 Bidding

Weeks 1–2: **Maximise Clicks with a manual CPC cap of 8.000₫**. You have no conversion
history; Smart Bidding with zero data just spends. Weeks 3+, once 15–20 conversions have
landed: switch C1 to **Maximise Conversions**, then tCPA once 30+.

### 3.4 Ad copy — C1 Sửa chữa

Google caps headlines at 30 characters, descriptions at 90. All within limit.

**Headlines (15 — pin H1 to position 1):**

```
Sửa Cửa Cuốn Cần Thơ          Thợ Đến Trong Ngày
Sửa Xong Mới Thanh Toán       Báo Giá Trước Khi Sửa
Xưởng Thật 21 Năm             Cửa Cuốn Kẹt? Gọi Bên Em
Motor Cháy — Sửa Trong Ngày   Thay Motor Cửa Cuốn
Sửa Cửa Kéo Kẹt Ray           Không Phát Sinh Thêm
Gọi 0945 042 345              Bình Thủy · Ninh Kiều
Sửa Remote, Lò Xo, Ray        Đại Lý Mitadoor Cần Thơ
Cửa Cuốn Không Lên?
```

**Descriptions:**

```
Motor cháy, cửa kẹt, remote hỏng — thợ đến trong ngày. Báo giá trước khi sửa.
Xưởng thật 21 năm ở Bình Thủy. Không qua trung gian, không câu kéo giá.
Sửa motor từ 300.000đ. Thay motor mới từ 1.500.000đ. Giá nói trước, không phát sinh.
Phục vụ toàn Cần Thơ, không tính phí đi lại. Gọi 0945 042 345, bên em qua liền.
```

Every number above is already published in the live FAQ on
`/sua-chua-cua-cuon-can-tho` — verified, not invented.

**Assets to attach:**
- **Call asset** → 0945 042 345, scheduled 07:00–19:00. Use Google's forwarding number so
  calls are tracked automatically.
- **Location asset** → linked GBP. ⭐ **This is what puts you on Maps.**
- **Sitelinks** → Bảng giá · Công trình thật · Cửa nhôm kính · Liên hệ Zalo
- **Callouts** → Sửa xong mới thanh toán · Xưởng thật từ 2005 · Không phí đi lại ·
  Có mặt trong ngày
- **Structured snippet** (Dịch vụ) → Sửa motor · Thay remote · Chỉnh ray · Thay lò xo ·
  Bình lưu điện · Thay kính

### 3.5 The Maps bypass — read this twice

Wall 1 says HTP cannot rank on Maps because the GBP name has no keyword. **A Search
campaign with a location asset linked to the GBP is eligible to serve on Google Maps** —
as a promoted result above the organic three, with your name, rating, and a Call button.

That is the answer to *"the first geo result should be hungthanhphat.vn."* Organically it
is blocked until the sign changes. Paid, it is available this week, and you arrive with
**5,0★** against a field of 4,1(34) · 4,6(28) · 3,7(13). Your rating is the best in the
market and it currently earns you nothing because nobody sees it. A Maps ad is the first
surface where that asset actually converts.

> ⚠️ **Local Services Ads / Google Guaranteed** — the green-badge format — is not
> available in Vietnam as far as I can determine. Check for a "Local Services" option when
> the account is created; if it exists, it beats everything above. Don't count on it.

---

## 4. Meta — the free-inspection play

### 4.1 Your instinct, sharpened

You said: *free-inspection ads for cửa kẹt kẹt, thiếu dầu*. Correct, for a reason worth
naming.

`fb-copy.md` argues repair sells on Google, not in a feed — true for a **dead** door.
Someone whose motor died at 8pm searches; they don't scroll. But that is not who this ad
is for. This ad is for the door that has been **squeaking for three months** and that
nobody will ever search about, because it still works. That is a tolerated annoyance, and
tolerated annoyances are exactly what a feed converts. You are not capturing demand here —
you are creating it.

### 4.2 What makes it economically survivable

A free home visit is real cost: a tech's half-day. Three constraints turn it from a
charity into a machine:

1. **Batch by ward.** Bookings queue by phường. The van goes when there are **3+ in one
   ward**. One trip, four inspections.
2. **Book through Zalo, never a form.** Address + photo of the door before anything is
   scheduled. A photo filters out both tyre-kickers and jobs that need a different crew.
3. **Cap it.** 15 inspections/week, stated in the ad — *"mỗi tuần bên em nhận 15 lượt"*.
   True scarcity, and it protects the install schedule.

**What "free" actually contains** — 20 minutes, ~40K₫ of consumables:
kiểm tra motor · đo bình lưu điện · tra dầu ray · siết ốc · chụp hình tình trạng gửi Zalo.
High perceived value, near-zero cost. Textbook *$100M Offers*.

**What it monetises into:** motor 1,5–4tr · lò xo · ray + con lăn · remote · bình lưu điện
· and the 21-year-old door that should be replaced. Plus reactivation of 500+ past
customers.

### 4.3 The part that ties back to the real goal

**Every free inspection is a doorstep review ask, with the tech standing there.**

`gbp-seo-audit.md` is explicit: review *count* is not a ranking factor here — the market
benchmark ranks #1 on **3,7★ / 13 reviews**. But review *text* mentioning the service and
the ward feeds Maps relevance, and it is the only review lever that touches rank.

So the Meta budget is not only buying repair jobs. It is buying **40–60 fresh reviews
whose text says "cửa cuốn" and names a phường**, at a moment of maximum goodwill — you
just fixed their door for free. That is a direct, compounding investment in the surface
Wall 1 is blocking. Use the existing `review-qr/` card.

Do not script the reviews. Ask what was done and where; let them write it.

### 4.4 Campaign structure

| Campaign | Objective | Budget/day | Audience |
|---|---|---|---|
| **M1 · Kiểm tra miễn phí** ⭐ | Messages (Messenger + Zalo link) | **80K₫** | Cần Thơ +10km, 28–60, all genders, Advantage+ on |
| **M2 · Nhôm kính proof** | Messages | 40K₫ | Same geo, 30–55 |
| **M3 · Remarketing** | Messages | 20K₫ | Site visitors 90d · video 50%+ · Page engagers 365d |

**On targeting:** do not hand-build interest stacks. Meta's detailed targeting in Vietnam
for home services is thin and mostly noise. Give it tight geo, a wide age band, and good
creative, and let Advantage+ find the buyer. Cần Thơ is ~1,2M people — the geo *is* the
targeting.

**M3 is the cheapest money in the account.** Turn it on in week one even with tiny
audiences; it compounds as M1 drives traffic.

### 4.5 Creative — M1

The winning format here is not a designed graphic. It is a **10–20 second vertical phone
video, shot badly, with the sound of the door.** The squeak is the hook. Nobody in this
market is doing video, and a real workshop is unfakeable.

**Shot list — 15 minutes with a phone:**
1. Close on a rail, door dragging, **squeak audible** (3s)
2. Tech's hands, oil into the rail (3s)
3. Same door, opening smooth and quiet (4s)
4. Tech on the phone screen showing the customer the photo (3s)
5. Card: `KIỂM TRA CỬA MIỄN PHÍ · 0945 042 345` (2s)

**Primary text — variant A (the sound):**

```
Cửa cuốn nhà anh chị dạo này kêu két két mỗi lần kéo lên phải không?

Đa số là ray khô dầu với ốc lỏng thôi — tra dầu, chỉnh ray, siết lại là êm.
Để lâu thì lò xo với motor gánh hết, tới lúc đó tiền khác hẳn.

Bên em đang đi kiểm tra cửa tận nhà MIỄN PHÍ trong nội thành Cần Thơ:
✅ Kiểm tra motor, đo bình lưu điện
✅ Tra dầu ray, siết ốc, chỉnh ray
✅ Chụp hình tình trạng cửa gửi Zalo cho anh chị giữ
✅ Không sửa gì thêm cũng không sao — không tính tiền, không ép

Mỗi tuần bên em chỉ nhận 15 lượt, đi theo từng phường cho tiện.
Anh chị nhắn tin địa chỉ + hình cái cửa, bên em xếp lịch.

Xưởng nhà làm nghề cửa ở Cần Thơ từ 2005 — 21 năm, thợ nhà, không giao lại ai.

📞 0945 042 345 · 🏠 235–237 Võ Văn Kiệt, Bình Thủy
```

**Variant B (the rainy season — Miền Tây, right now):**

```
Miền Tây vô mùa mưa, hộp motor cửa cuốn ngấm ẩm trước khi anh chị nghe được tiếng lạ.

Cửa chạy giật, kéo nặng hơn mọi khi, hay rít ở ray — đó là lúc còn rẻ.

Bên em đi kiểm tra cửa tận nhà miễn phí trong nội thành Cần Thơ. Kiểm tra motor,
đo bình lưu điện, tra dầu ray, siết ốc — một buổi là xong. Có hư gì bên em báo giá
trước, anh chị đồng ý mới làm.

Để tới lúc motor chết hẳn giữa mùa mưa thì tiền khác hẳn, mà còn phải chờ hàng.

Anh chị nhắn địa chỉ, bên em xếp lịch trong tuần.

📞 0945 042 345 · 🏠 235–237 Võ Văn Kiệt, Bình Thủy · hungthanhphat.vn
```

**Variant C (business owners — cửa kéo mặt tiền, morning pain):**

```
Sáng ra mở cửa tiệm mà kéo không nổi, khách đứng chờ ngoài — mất buổi sáng như chơi.

Cửa kéo kẹt ray, lệch bánh xe, con lăn mòn: xử lý tại chỗ 30–60 phút.

Bên em kiểm tra miễn phí cho các tiệm mặt tiền trong nội thành Cần Thơ. Đi sớm
trước giờ mở cửa cũng được, anh chị hẹn giờ.

📞 0945 042 345 — Hưng Thành Phát Door, xưởng thật ở Bình Thủy từ 2005
```

Run all three from day one. One ad set, three creatives, let Meta allocate.

**Headline:** `Kiểm tra cửa miễn phí — Cần Thơ`
**CTA:** `Nhắn tin` (Send Message)
**Auto-reply** (Meta Business Suite → Hộp thư → Tự động hoá):

```
Dạ em chào anh/chị 👋 Cảm ơn anh chị đã nhắn Hưng Thành Phát Door.

Anh chị cho em xin:
1️⃣ Địa chỉ (phường/quận)
2️⃣ Một tấm hình cái cửa
3️⃣ Cửa đang bị gì ạ?

Em xếp lịch và nhắn lại trong 30 phút trong giờ làm (8h–17h30, T2–T7).
Gấp quá thì anh chị gọi thẳng 0945 042 345 nha.
```

> That 30-phút promise is real (`competitor-pricing.md`: internal habit, unpublished) and
> **nobody in this market publishes a speed promise.** Publishing it is free and the lane
> is open.

---

## 5. Measurement — the only numbers that matter

Clicks and reach are not results. Two numbers decide everything:

```
CPL  = spend ÷ real leads          (call >60s, or a Zalo/Messenger thread with an address)
CAC  = spend ÷ jobs won            (from the CRM Nguồn field — §2.4)
```

**Worked example — plug in your real figures, these are placeholders:**

| | Assumption | Source |
|---|---|---|
| Avg repair ticket | 900.000₫ | ⚠️ **You need to confirm this from the CRM** |
| Gross margin | ~50% → 450.000₫ | ⚠️ Confirm with Dad |
| Lead → job | 40% | ⚠️ Measure, don't assume |
| **Breakeven CPL** | **180.000₫** | 450.000 × 0,40 |
| **Target CPL** | **≤ 90.000₫** (2× payback) | |

**Filling in that first row is the highest-value 10 minutes in this entire document.**
Every kill/scale decision below is meaningless without it — and the data is already in
`htp-crm`.

**Decision rules, reviewed every Monday:**

| Signal | Action |
|---|---|
| CPL ≤ target for 7 days | +30% budget. Never more — Meta and Google both re-learn on big jumps |
| CPL 1–2× target | Hold. Fix the landing page or the creative, not the bid |
| CPL > 2× target for 7 days | Pause that ad set. Do not "give it more time" |
| Zero conversions after 100 clicks | Tracking is broken, not the ad. Check §2.3 first |
| A search term appears 3+ times and converts | 🎯 **Build the page.** This is the ads→SEO flywheel |

That last row is the real prize. The Search Terms Report tells you what Cần Thơ actually
types, with conversion data attached. It replaces guesswork in
`search-domination-plan.md` §7 with evidence — feed it back monthly.

---

## 6. The thing that actually decides this — the sign

You said *"I would do anything for that to happen."* Then here is the anything, and it
isn't a marketing task.

Wall 1 is measured, not theoretical: **absent from 13/13 Maps queries, including from HTP's
own doorstep and its own street.** Every business outranking you carries the keyword in its
name — *Cửa cuốn, cửa kéo Cần Thơ*, *Cửa Cuốn Miền Tây*, *CỬA CUỐN CẦN THƠ – QUỐC HẢI*.
Services, categories, and 5,0★ reviews cannot buy past it. That has now been tested twice.

`gbp-seo-audit.md` correctly ruled out stuffing the GBP name — a suspension takes all 25
five-star reviews with it, and that asymmetry is brutal. `search-domination-plan.md`
Option B is the clean route: **Google permits the GBP name to match the name on the
storefront.** Change the real sign, photograph it, then update the profile legitimately.

The existing plan says *"slow — tie it to the next sign refresh, don't force it."*
**Given what you just said, force it.** Make the sign the next purchase:

> **HƯNG THÀNH PHÁT DOOR**
> **CỬA CUỐN · CỬA KÉO · NHÔM KÍNH**

A storefront sign is single-digit millions of đồng. One cửa cuốn job is 5–20tr. It pays
for itself with **one job**, and it permanently removes the only wall that no amount of
content, citations, or ad spend can climb. Nothing else in your marketing has that
risk-to-return shape.

**Sequence, so this stays clean:** sign goes up → photograph it in place → update the GBP
name to match → the storefront photo *is* your evidence if Google asks. This is compliant,
not a loophole. Dad's call, but bring him the 13/13 number.

**Also available now, zero cost:** competitors like *LẮP ĐẶT SỬA CHỮA CỬA CUỐN TẠI CẦN THƠ
24/24* are textbook keyword-stuffed listings. Google's **Business Redressal Complaint
Form** is the official channel. Report genuine violations with evidence. It removes the
worst offenders ranking above you and costs an afternoon.

> 📦 **Written up in [`gbp-redressal-pack.md`](gbp-redressal-pack.md)** — all six
> competitor listings triaged into file / verify-first / leave-alone, the evidence
> checklist, and a per-listing complaint template. Two are strong cases; two need checking;
> two are probably legitimate names and reporting them would only devalue the others.
> **This is the only map-pack lever that does not need the sign.**

---

## 7. Eight-week sequence

| Week | Google | Meta | Foundation |
|---|---|---|---|
| **1** | — | — | ~~FB link (2.1)~~ ✅ · ~~tracking code (2.3)~~ ✅ · ~~attribution (2.4, 2.7)~~ ✅ · ~~`llms.txt`~~ ✅ — **you:** deploy both branches, open the ad accounts (2.6), paste the three IDs into Vercel, rename the Page (2.2), pull the avg ticket number |
| **2** | C1 live, 100K₫/day | M1 live, 80K₫/day, 3 creatives | Write the warranty tiers down (2.5). Shoot the squeak video |
| **3** | Add C4 brand. Mine search terms | Add M3 remarketing | Redressal complaints filed |
| **4** | First kill/scale review. Add C3 nhôm kính | First review of the free-inspection funnel | **Sign decision with Dad** |
| **5–6** | Switch C1 to Maximise Conversions once 15+ conv. Add C2 | Scale winners +30%/week. Add M2 | Build the top-converting search term as a page |
| **7–8** | Full account review. Set tCPA | Retire fatigued creative, shoot round 2 | Sign up → GBP name updated → **re-measure the 13 Maps queries** |

**Monthly spend at plan:** ~4,2tr₫ Google + ~4,2tr₫ Meta ≈ **8,4tr₫/month** at full tilt.
Start at half. You should know within three weeks whether the unit economics work, and
that is what the test is for.

---

## 8. What not to do

| Don't | Why |
|---|---|
| **Boost Post** | No targeting, no optimisation, no pixel. It is the most expensive way to buy reach on Meta |
| Broad match on day one | `cửa cuốn` broad-matches into spring rolls in this market. Exact and phrase only until you have 200+ search terms logged |
| Performance Max first | It hides the search terms. You need that data more than you need its automation. Revisit at month 3 |
| Smart Bidding with zero conversions | It spends the budget learning what you could have told it |
| Run ads before §2.3 | You will pay for clicks you cannot measure and learn nothing |
| Discount to compete | You are already at or below market on every line (`competitor-pricing.md`). Compete on the workshop, the 21 years, and *sửa xong mới thanh toán*. *"No strategic benefit to being second-lowest"* — $100M Offers |
| Expect ads to lift organic rank | Separate systems. Ads buy position; the plan in `search-domination-plan.md` buys rank |

---

## 9. Claims register — verify before these go live

| Claim used above | Status |
|---|---|
| 21 năm / từ 2005 | ✅ Verified — schema `foundingDate`, site-wide |
| Sửa xong mới thanh toán | ✅ Live on `/sua-chua-cua-cuon-can-tho` |
| Sửa motor 300K–1,5tr · thay mới 1,5–4tr | ✅ Live in the page FAQ |
| Không tính phí đi lại, toàn Cần Thơ | ✅ Live in the page FAQ |
| Đại lý Mitadoor | 🟠 True but **invisible online** — get it on the site before bidding on it |
| Trả lời trong 30 phút | 🟠 Real internal habit, never published. Publishing it commits the family — confirm they can hold it T2–T7 |
| Bảo hành 2–3 năm | 🔴 **Unwritten.** Do not put a warranty number in an ad until §2.5 is done |
| Bồi thường 100% nếu sai vật tư | 🔴 Dealer kit only. Needs Dad's sign-off before public use |
| 15 lượt/tuần cap | 🟠 Set the real number with the crew first. If you say 15, honour 15 |

---

*Offer construction, leaky-bucket sequencing, and proof framing © Alex Hormozi
(Acquisition.com): $100M Offers, $100M Leads, Proof Checklist.*

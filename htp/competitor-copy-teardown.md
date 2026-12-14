# Competitor copy teardown — 24 Vietnamese door/aluminium sites

Research run 2026-08-07. Method: fetched 24 competitor pages nationwide, stripped markup,
ran pattern counts over the full text of each. Numbers below are literal counts, not
impressions. Evidence feeds [`copy-rubric.md`](copy-rubric.md) §3 and §7.

## The sample

| Segment | Sites |
|---|---|
| **Cửa cuốn — national/brand** | austdoorvina · hethongcua (TPHCM) · honghuyphat · cuacuonthudo (HN) · goldenviet · namvietinterior · cuacuonalpha · novadoor |
| **Cửa cuốn — repair** | vuacuacuon (TPHCM 24/7) · thosuacua |
| **Cửa cuốn — Cần Thơ (direct)** | adoor.com.vn · cuacuoncantho (Quốc Hải) · vietdungcantho · cuacuonsg (Á Châu) |
| **Cửa kéo** | achaudoor · cuacuondailoan · cuakeodailoan.net (Hưng Thịnh Phát) · motocuacuon · cuacuonductitadoor |
| **Nhôm kính Xingfa** | xingfa.vn · nhomkinhdaiphuc · namtienwindow · xingfavietnam · kinhcuongluc |

## Feature prevalence — what the market actually does

```
published price /m2   18/24  ██████████████████████
warranty stated       20/24  █████████████████████████
promo / discount      16/24  ████████████████████
superlative claim     19/24  ████████████████████████
"chính hãng"          18/24  ██████████████████████
"giá rẻ"              15/24  ███████████████████
free survey           10/24  ████████████
24/24 availability    12/24  ███████████████
years-experience      10/24  ████████████
CO/CQ                  3/24  ████
compensation clause    1/24  █
PAY-AFTER-INSTALL      0/24
```

## The four HTP "lanes", re-ranked by measured scarcity

This corrects the assumption in `.agents/product-marketing.md`, which lists the free
same-day survey as the Attraction Offer. **It isn't differentiated — 42% of the market
offers it.**

| Lane | Who else claims it | Verdict |
|---|---|---|
| **Lắp xong mới thanh toán** | **0 / 24** | **Strongest asset HTP owns.** Nobody in the sample lets the customer hold the money until acceptance. Lead with this. |
| **Bồi thường 100% nếu sai vật tư** | 1 / 24 (austdoorvina, and that's generic đổi-trả language, not a contract clause) | Effectively unique. Second-strongest. |
| **CO/CQ mỗi bộ cửa** | 3 / 24 | Rare. Strong supporting proof — it makes the 100% claim checkable. |
| **Khảo sát miễn phí** | **10 / 24** | ⚠️ **Table stakes, not a differentiator.** Stop selling it as one. |

The salvageable part of the survey offer is **"trong ngày"** — same-day attendance. Not one
of the 24 names a survey turnaround time. Sell the *speed*, not the *free*.

Also near-open: **bảo trì định kỳ** (2/24) and **hợp đồng rõ ràng / minh bạch** (2/24).

## Market weaknesses — where the copy is bad

**1. Superlative saturation.** 19/24 claim `số 1` / `hàng đầu` / `tốt nhất` / `rẻ nhất`.
hethongcua uses 27 superlatives on one page; cuacuonthudo 18. When everyone is number one,
the claim carries zero information. **A specific, checkable number beats every superlative
in this market**, precisely because nobody else offers one.

**2. Race to the bottom.** 16/24 run promos, 15/24 say `giá rẻ`. Discounting is the market
default, which is exactly why HTP's never-discount stance ($100M Offers: *"no strategic
benefit to being the second-lowest priced player"*) is differentiated rather than stubborn.

**3. Adjective soup.** Generic-word density (`uy tín`, `chất lượng`, `chuyên nghiệp`,
`tận tâm`, `đa dạng`, `hiện đại`, `sang trọng`, `bền đẹp`…) per 10k characters:

```
vietdungcantho    41.9/10k   ← Cần Thơ direct competitor, worst in sample
honghuyphat       35.1/10k
novadoor          25.2/10k
nhomkinhdaiphuc   25.0/10k
thosuacua         19.6/10k
...
cuacuoncantho      2.2/10k   ← Cần Thơ direct competitor, thin page
goldenviet         0.0/10k   ← price table only, no prose at all
```

Note the tail: low density is not automatically good copy. `goldenviet` and `motocuacuon`
score 0 because they are bare price tables with no argument at all. **The target is low
adjective density AND high fact density** — not silence.

**4. Nobody writes a headline.** 18 of 24 page titles are the same SEO formula:

> `[Báo Giá / Bảng Giá] + [sản phẩm] + [thương hiệu] + [Chính Hãng / Giá Rẻ] + [2026] + | [công ty]`

They are search strings, not arguments. Exactly two sites in the sample open with a hook
aimed at a human — and both are **repair** businesses, where the customer arrives in pain:

- `thosuacua`: **"Cửa kẹt? Cửa hỏng? Gọi…"**
- `vuacuacuon`: **"Sửa Cửa Cuốn TPHCM 24/24 | Thợ Giỏi, Có Mặt Nhanh"**

That is the whole competitive opening on copy: **the market optimises titles for Google and
writes nothing for the person reading.**

## Numbers HTP must at least match

**Warranty — market standard is 5 years.** Spread across the 12 sites that state terms:
`2 năm ×5 · 3 năm ×1 · 5 năm ×11 · 10 năm ×5 · 20 năm ×1`. Anything under 5 reads weak;
state the term explicitly or readers assume the worst.

**Published prices (per m², 2026).** 18/24 publish. HTP does not, which is a deliberate
choice that costs the comparison click:

| Product | Market range seen |
|---|---|
| Cửa cuốn | 650.000 – 1.950.000 đ/m² (common ~1.08–1.14M) |
| Cửa kéo Đài Loan | ~320.000 – 530.000 đ/m² |
| Nhôm kính Xingfa VN | 1.650.000 – 2.850.000 đ/m² |
| Nhôm kính Xingfa nhập khẩu | up to ~4.000.000 đ/m² |

Middle path already proposed in [`competitor-analysis.md`](competitor-analysis.md): publish
**"giá từ …đ/m²"** ranges to win the comparison click without committing to a number, and
keep the 30-phút quote as the hook. Unresolved — Dad's call.

---

# Part 2 — Paid copy: Facebook Ad Library sweep

Run 2026-08-08. Four keyword sweeps of the **Vietnam** ad library (`"cửa cuốn"`,
`"cửa kéo"`, `"nhôm kính"` exact-phrase, plus `cửa cuốn Cần Thơ` unordered), scrolled and
scraped via `playwright-cli`. **340 unique active ads** after cross-query dedupe.

> Method note: the Ad Library **API** is gated (`error 2332004` — needs app review + identity
> verification), so this came from the public web UI. Reproducible; no login required.

## 🔴 The finding that matters most

**Ads mentioning Cần Thơ: 2 of 340. Neither is a door company.**
One is a beauty clinic (Viện Thẩm Mỹ An Nam), one is a curtain/mattress shop
(Màn Cửa Nệm Thuận Phát).

**Not a single door business in Cần Thơ is running Facebook ads.** Across four sweeps of
every door keyword in the national library, the Mekong Delta is empty. The proven,
long-running door ads are all northern/central — Hạ Long, Quảng Ninh, Hà Nội, Đà Nẵng.

That makes paid Facebook in Cần Thơ an **uncontested auction**: no competitor bidding, so
CPMs are as cheap as they will ever be. This does not override the growth-plan gate (ads
wait for 20+ Google reviews) — but it changes what that gate is protecting. It isn't
"ads are expensive here." It's "we aren't ready to convert them yet."

## Who is actually advertising

| Category | Share of 340 |
|---|---|
| Accessory / e-commerce sellers (remote, pin CR2032, tôn, chìa khoá) | 26% |
| Actual fabricators / installers | 22% |
| Adjacent & unrelated | 52% |

A quarter of all "cửa cuốn" ad spend in Vietnam is **CR2032 battery and remote-control
dropshippers**, not door companies. The category is thinner than the 42,000-result count
suggests.

## Paid patterns — and how they diverge from websites

```
phone number in ad body    208/340  █████████████████
pain / fear hook            48/340  ████
discount / clearance        44/340  ████
price-led hook (chỉ từ)     27/340  ██
free ship / free install    29/340  ██
pay-after-inspect (COD)     14/340  █
warranty stated             14/340  █
24/7 availability            8/340  █
```

**The critical divergence: 20/24 websites state a warranty — but only 14/340 ads do (4%).**
The market strips every trust signal out of paid copy and leads with price, discount, and a
phone number instead. Same companies, same products, completely different argument.

Two readings. Either trust content genuinely doesn't work in a feed — or the category's ad
copy is simply lazy, ported from marketplace listings. Given that the **website** research
showed the same laziness (18/24 SEO-formula titles, nobody writing to a human), the second
reading is far more likely. **An ad carrying HTP's guarantee stack would not look like any
other door ad in the Vietnamese feed.**

**208/340 put the phone number directly in the ad body.** That is the dominant CTA
convention here and it is worth copying — VN buyers expect to tap a number, not a button.

## Proven creatives (2024–25 start date, still active today)

Long-running = the advertiser kept paying, which is the only real performance signal
available from outside:

| Started | Advertiser | Angle |
|---|---|---|
| Aug 2024 | Cửa cuốn Tiến Phát (Đà Nẵng) | bare service + area |
| Jun 2024 | Cửa Cuốn Nam Quý Giá Rẻ | clearance / xả kho |
| Dec 2024 | Tấn Tài — Lắp Đặt Sửa Chữa Cửa Cuốn | *"VỮNG CỬA NHÀ AN"* + 24/7 + bảo trì |
| Jun 2025 | Siêu Thị Cửa Mạnh Chiến (Hạ Long) | showroom |
| Aug 2025 | Nhà Máy Cửa Cuốn SupersDoor | factory-direct |
| Dec 2025 | Thi công cửa cuốn chuyên nghiệp — Hoàng Lâm | service |

The best-written hook found in the entire paid sweep is not from a door installer — it is
from a smart-switch seller:

> **"⚠ Vĩnh biệt nỗi lo mất chìa khóa cửa cuốn."**

Names a specific recurring annoyance, then sells the fix. That is the standard to beat, and
no fabricator in the sample reaches it.

## Deep sweep — segment and brand queries (2026-08-08, round 2)

Four more targeted queries. The **result counts Facebook itself reports** are the finding
here, more than the ad text:

| Query | Library result count | Door-business ads found |
|---|---|---|
| `"sửa cửa cuốn"` (repair) | **~26 nationally** | **2 — both from one Hà Nội advertiser** |
| `Mitadoor` | **~3** | 2 (one is a scrap-buyer) |
| `Austdoor` | ~58 | 27 |
| `cửa cuốn miền tây` | ~6,400 (loose match) | **1** |

### 🔴 Repair advertising is empty nationwide

**26 active ads for "sửa cửa cuốn" in all of Vietnam**, and only one real repair advertiser
(Sửa Cửa Cuốn Hà Nội). Its entire copy:

> *"Sửa Cửa Cuốn 24h Hà Nội — NHANH CHÓNG - UY TÍN - CHẤT LƯỢNG"*

Three banned words in a row, and it is the category leader by default.

This matters more than the new-install finding. `client-acquisition-sprint.md` names repair
as the **highest-intent, fastest-cash** segment; the website research found repair is the
one segment that writes real pain hooks. Yet nationally almost nobody advertises it, and in
Cần Thơ nobody does at all.

### Brand asymmetry: Austdoor ~58 ads, MITADOOR ~3

HTP is an **authorised MITADOOR dealer** and says so in the pinned post. The data says that
badge carries almost no consumer pull — the brand is essentially unadvertised — while
**Austdoor** has 27 dealers actively bidding and is the name with demand behind it.

Two implications: the MITADOOR badge is a *trust* signal, not a *demand* signal — don't
build a hook on it. And "Austdoor" is the keyword real buyers use.

### Austdoor is already selling the continuity offer HTP has only planned

> *"ĐẠI TIỆC ƯU ĐÃI AUSTDOOR — GIẢM 30% BỘ LƯU ĐIỆN • TẶNG HUB WIFI • **BẢO DƯỠNG CỬA CUỐN
> CHỈ 324K**"*

`bảo trì định kỳ` is listed as *planned* in `.agents/product-marketing.md`. The
manufacturer is running it now at a named price — **324k** is a real market anchor for what
a maintenance visit sells for, and it validates the offer before HTP builds it.

### ⚠️ Correction to Part 1

Part 1 stated *"no competitor names a speed — 0/24."* That holds for **websites**, but the
paid sweep contradicts it:

> *"🚪 CỬA CUỐN ĐÀ LẠT – **LẮP NHANH TRONG NGÀY** 🚪 📞 Hotline … Hỗ trợ 24/7"*

At least one advertiser names same-day install. The surviving distinction is narrower and
should be stated precisely: nobody names a **survey/quote turnaround** (HTP's 24h khảo sát
· 30-phút báo giá). Same-day *install* is claimed. Don't over-claim this lane.

### Best competitor copy found in the entire research

Cửa Cuốn Austdoor Nghệ An — the only door ad that opens like a human wrote it:

> *"Làm cửa cuốn, ai cũng muốn an toàn, bền đẹp và xứng đáng với số tiền bỏ ra. Nhưng giữa
> hàng trăm thương hiệu ngoài kia, vì sao hàng triệu gia đình Việt…"*

Acknowledges the desire, then names the real problem (too many brands, no way to choose).
That is the actual competitive bar for a written hook — and only one advertiser in 340
reaches it.

## Corpus profile (103 door-business ads, accessory sellers removed)

- **Mekong Delta mentions: 2** (Vĩnh Long ×1, Bến Tre ×1). Cần Thơ: **0**.
- **Ad age:** 2026 ×64 · 2025 ×25 · 2024 ×12 · earlier ×2. High churn — only ~14 door ads
  have survived more than a year, and those are the only creatives with a real performance
  signal behind them.
- **Video: 11%.** The category is image-dominated. Whether that is because video fails or
  because nobody tries it is **not answerable from this data** — but it means video is
  uncontested attention if HTP ever builds the capture habit.
- **Top advertisers by ad count are B2B parts sellers to the trade** (Tuấn pk nhôm kính ×9,
  dao cắt kính, máy làm cửa nhôm, phụ kiện WIN), not consumer door installers.

## What this means for HTP's copy

The market is loud, undifferentiated, discount-led, and writes for crawlers. Three moves
follow directly from the data:

1. **Open with pay-after-install.** It is the only claim in this research that literally
   nobody else makes — 0/24 websites, and absent from the paid sweep too. It is also the
   exact antidote to the customer's documented fear.
2. **Replace every superlative with a checkable number.** In a field of 19 self-declared
   number-ones, "chưa một khách nào gọi lại vì sai vật tư trong 21 năm" is the only kind of
   sentence that can still be believed.
3. **Stop selling the free survey as the hook.** Sell *same-day* — unclaimed by all 24.
4. **Put the hotline in the body of anything paid.** 208/340 ads do it; it is the
   convention VN buyers expect.
5. **Trust content is the open lane in ads, not just on the website.** Only 4% of door ads
   state a warranty at all. An ad built on the guarantee stack would be structurally
   unlike every competitor ad in the feed.

---

# Part 3 — Google Ads Transparency Center (2026-08-08)

Public, no login, region-filtered to Vietnam. Searches by **advertiser or domain** (not by
keyword), so this queries the same 24 competitor domains from Part 1. Counts are all-time
ads served through Google — Search, YouTube, Display, Maps.

| Domain | Google ads | Note |
|---|---|---|
| **thosuacua.com** | **98** | repair specialist — most-advertised in the sample |
| cuacuonalpha.com | 39 | |
| **adoor.com.vn** | **37** | **HTP's direct Cần Thơ competitor** |
| cuacuonsg.com | 28 | Á Châu |
| xingfavietnam.com.vn | 27 | |
| austdoorvina.com | 19 | |
| kinhcuongluc.com.vn | 17 | |
| nhomkinhdaiphuc.com | 10 | |
| hethongcua.com.vn · vuacuacuon.com · cuacuonthudo.vn · xingfa.vn | 4 / 2 / 2 / 2 | |
| cuacuoncantho.vn · vietdungcantho.vn | **0** | the other two Cần Thơ locals |
| novadoor.vn · achaudoor.vn · namtienwindow.vn | 0 | |
| **hungthanhphat.vn** | **0** | |

## 🔴 The channels are inverted — and this corrects Part 2

| | Facebook | Google |
|---|---|---|
| **Repair** (`sửa cửa cuốn`) | ~26 ads nationally — near-empty | `thosuacua.com` alone runs **98** — the most contested category found |
| **Cần Thơ** | **0** door advertisers | **Adoor: 37** |

Part 2 concluded *"repair is the emptiest lane in the country — write repair copy first."*
**That was true of Facebook and wrong as a general claim.** On Google, repair is the *most*
advertised segment in the entire research.

The explanation is intent, and it is obvious in hindsight: **nobody scrolls Facebook looking
for a door repairman.** A door breaks, and the owner searches. Repair is a search behaviour;
new-install and inspiration are browse behaviours. The channel follows the intent.

What survives from Part 2 is the *copy* finding, not the *channel* finding: the one repair
advertiser on Facebook writes "NHANH CHÓNG - UY TÍN - CHẤT LƯỢNG", and repair is where pain
hooks work. Write the repair copy — then put it on **Google and GBP**, not Facebook.

## The actual competitive gap

**HTP runs 0 Google ads. Adoor runs 37.**

Adoor is the Cần Thơ competitor that publishes full price tables (Part 1), ranks for the
local terms, and is the one buying search intent. The other two Cần Thơ locals — Quốc Hải
and Việt Dũng — run **0**, same as HTP.

So the local picture is precise: **HTP is not losing to "the market." It is losing search
intent to exactly one competitor**, while an entire second channel (Facebook, Cần Thơ) sits
empty and uncontested.

This is consistent with `client-acquisition-sprint.md` §1.3 calling Google Ads "the only
channel that produces customers this week" — now with a named opponent and a measured spend
signal behind it.

## Adoor teardown — all 36 live Google creatives

Advertiser: **`AR09112583123526221825` — CÔNG TY CỔ PHẦN ĐẦU TƯ ACORP GROUP VIỆT NAM**
(the legal entity behind adoor.com.vn). Creatives render as generated images in the
transparency UI, so they were read visually, not scraped.

### 🔴 Adoor is not a Cần Thơ local competitor

This is the reframe. Their own ad copy says: *"chi nhánh 3 miền Bắc Trung Nam, thi công
toàn quốc"*, *"hệ thống phân phối toàn quốc, chứng chỉ ISO"*, *"Thiết kế tiêu chuẩn châu
Âu"*. `adoor.com.vn/cua-cuon-can-tho/` — the page Part 1 treated as a local rival — is one
city page in a **national programmatic SEO + ads operation**.

HTP is not losing search intent to a local shop. It is losing it to a national brand
running city-targeted landing pages across Vietnam. That changes the response: you cannot
out-spend them, and you do not need to — see the weaknesses below.

### Verbatim Search ad copy

| Headline | Description |
|---|---|
| Tổng Hợp Top 49+ Mẫu Cửa Nhôm Kính Xingfa Đẹp Nhất Adoor 2026 | *Đa dạng Sang trọng Hiện đại Phù hợp với mọi công trình kiến trúc. Hotline tư vấn 0915676764* |
| Báo Giá Cửa Kính Cường Lực Adoor Mới Nhất 2026 – Giá Tốt | *Đa dạng mẫu mã Thi công nhanh **Bảo hành trọn đời*** |
| Báo Giá Cửa Kính Tự Động Adoor Mới Nhất - Lắp Đặt Nhanh 2026 | *Thương hiệu yêu thích tin dùng hàng đầu tại Việt Nam, tiêu chuẩn ISO… **Giá chỉ B. Dịch vụ hạng A. Chăm sóc hạng A. Chất lượng hạng A.*** |
| Báo Giá Cửa Cổng Tự Động Adoor Mới Nhất 2026 | ***ưu đãi từ 5-15% trong tháng này**… cách chọn motor tiết kiệm* |
| **Mẫu cửa nhôm Slim 2026 - Báo giá cửa Slim cho Đại Lý** | *Thương hiệu cửa cao cấp Top đầu thị trường, hệ thống phân phối toàn quốc, chứng chỉ ISO* |
| 35+ Mẫu cửa nhôm Xingfa Việt Nam đẹp nhất hiện nay 2026 | + sitelinks; promo tag *"Cửa nhôm cao cấp giảm giá 15%"* |
| Bảng Giá Giếng Trời Tự Động Thông Minh Adoor | *báo giá theo m², rõ chi phí lắp đặt, motor, remote… Top thương hiệu #1 về cửa* |

Display / YouTube creatives carry the brand slogan **"NHÀ ĐẸP NHỜ CỬA — CỬA ĐẸP LÀ ADOOR"**,
plus *"Giải pháp cửa hàng đầu"* with a **"Nhận báo giá"** button, and a dealer banner:
**"CHIẾT KHẤU LÊN ĐẾN XX% GIÁ TRỊ ĐƠN HÀNG"**.

### ⚠️ The most dangerous finding: they advertise for dealers

One Search ad is explicitly **"Báo giá cửa Slim cho Đại Lý"**, and a display creative offers
**"chiết khấu lên đến XX% giá trị đơn hàng"**.

**Dealers are ~70% of HTP's revenue** (`.agents/product-marketing.md`). Adoor is running a
funded, national dealer-recruitment campaign into exactly that base. This is a bigger threat
than the retail keyword competition, and nothing in HTP's current plans addresses it.

### Their weaknesses — all exploitable

1. **The copy is machine-generated nonsense.** *"Giá chỉ B. Dịch vụ hạng A. Chăm sóc hạng A.
   Chất lượng hạng A."* appears across multiple ads — Google's automated asset generation,
   and it reads as spam to a Vietnamese reader. A human-written ad beats it outright.
2. **Zero local proof.** Nothing in 36 creatives says Cần Thơ. It is all *toàn quốc*. A
   national brand cannot credibly say "bên em ở 235–237 Võ Văn Kiệt, ghé xưởng xem".
3. **No risk reversal.** *"Bảo hành trọn đời"* is a big but unfalsifiable claim — lifetime
   warranty on what, under which conditions? There is **no 100% compensation, no CO/CQ per
   door, no pay-after-install** anywhere in their campaign.
4. **Discount-trained buyers.** 10%, 15%, *"5-15% trong tháng này"* — a permanent rolling
   promo teaches customers to wait for the next one.
5. **Different core segment.** Their spend skews to automation and premium — cửa tự động,
   cổng tự động, giếng trời, cường lực. HTP's cửa cuốn/cửa kéo retail core is comparatively
   under-defended.

### Their strengths — respect these

Full-funnel (Search + Display + YouTube + Demand Gen) · a memorable rhyming slogan · ISO and
European-standard trust markers · lifetime-warranty claim that beats the 5-year market
standard · a working dealer-recruitment machine.

### What HTP should do with this

Do not fight on keywords, budget, or breadth. Fight where a national advertiser structurally
cannot follow:

- **Local specificity** — the address, the xưởng, the family, 21 years in Cần Thơ.
- **The guarantee stack** — bồi thường 100%, CO/CQ, lắp xong mới thanh toán. Adoor has none of it.
- **Human copy** — literally any real sentence outperforms *"Giá chỉ B. Dịch vụ hạng A."*
- **Defend the dealers first.** They are 70% of revenue and under active national attack.

## TikTok — no ad transparency exists for Vietnam

**TikTok has no searchable ad library for Vietnam.** This is a platform limitation, not an
access problem, and it should not be re-attempted:

- **Creative Center "Top Ads" is reachable without login.** (An earlier note here said it
  was login-gated — that was wrong. The site redirects narrow viewports to a `/pad/` layout
  that renders no cards, and the header shows "Log in / Sign up" links even when browsing
  anonymously. Resizing to 1680px renders the cards fine.)
- **But Top Ads is a curated showcase, not a library.** It surfaces high-spend consumer
  categories for Vietnam — Charity, Cosmetics, Women's Clothing, Dietary Supplements,
  Financial Services. No home-improvement or construction ads appear, and a Cần Thơ door
  business never will.
- **Its keyword search cannot be driven programmatically** — the input accepts a value but
  the result set does not change (React state isn't updated by synthetic events).
- **TikTok's Commercial Content Library — the real ad archive — covers the EU only**, under
  the DSA. Vietnam is out of scope.

**Conclusion: competitor TikTok ads are not researchable for this market by any means.**
Meta and Google are the only two platforms with usable ad transparency for Vietnam, and both
are now covered.

The realistic TikTok question for HTP is **organic**, not paid — what door/trade content
gets views in Vietnam — which is a different research method (content search, not an ad
library) and is still open. The 11% video share from Part 2 remains the only video signal
in this research.

## Deliberate gaps in this research

- **Supply-side only.** Both parts measure what sellers say — not what buyers respond to.
  Prevalence proves convention, not effectiveness. Long-running ads are the one weak
  performance signal available.
- **Not yet done:** competitor Google/Maps reviews (voice-of-customer + competitors' failure
  modes as stated by their own customers), and Cần Thơ Facebook groups where buyers ask for
  recommendations. Both are demand-side and would correct this bias.
- **Ad Library shows only currently-active ads.** Dead creatives — the failures — are
  invisible, so this over-samples what survived.

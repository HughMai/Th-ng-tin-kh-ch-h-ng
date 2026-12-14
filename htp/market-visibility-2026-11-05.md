# Cần Thơ door market, who wins online, and cuacuoncuakeocantho.com traffic (2026-11-05)

**Method:** live Google measurement today (clean headed Edge, `hl=vi&gl=vn&pws=0`, 9 queries), Google Maps place panels,
direct fetches of every site named, RDAP/WHOIS, Wayback CDX, plus web research for the industry section.
Raw SERP evidence: [`research/serp-2026-11-05.txt`](research/serp-2026-11-05.txt). Re-run weekly: `bash htp/research/serp-snapshot.sh`.
Builds on [`competitor-analysis.md`](competitor-analysis.md) (07-19), [`competitor-copy-teardown.md`](competitor-copy-teardown.md) (08-07),
[`serp-measurement-2026-08-09.md`](serp-measurement-2026-08-09.md).

---

## TL;DR

1. **cuacuoncuakeocantho.com is Phát Minh Châu** (Công ty TNHH MTV SX-TM-DV Phát Minh Châu, MST 1801412180, est. 2015).
   It is **not** the same business as cuacuoncuakeocantho.vn.
2. **Its traffic can't be measured from outside, and probably isn't measured inside either:** the site carries no analytics tag.
   Similarweb blocks scripted lookups (403), Ahrefs' free checker sits behind a Cloudflare human check, and the Similarweb/Ahrefs
   connectors aren't authorised. **Estimate: roughly 100–400 visits/month, low confidence** (model in §2).
3. **The website isn't what makes them dangerous. Their Google Maps listing is.** "Cửa cuốn, cửa kéo Cần Thơ" (3,7★, 13 reviews),
   which links to the .com, is **#1 in the map pack on 4 of 7 money queries**. HTP's listing is better on paper (**5,0★, 23 reviews**)
   and appears in **0 of 5** map packs.
4. **How HTP presents itself online:** we have the best website in the market and the weakest distribution.
   That means 1 organic page-1 spot (#9, "cửa kéo cần thơ"), one money page indexed as *"Application error"*, no analytics, no ads,
   1 Facebook page with 160+ followers against Phát Minh Châu's three or more (2K+ / 350+ / 160+), and the old domain `hungthanhphatdoor.com`
   still live and **expiring 24/11/2026**.
5. **The market** is big, mature and slow-growing nationally (~4%/yr). Cần Thơ is the exception: the July 2025 merger roughly tripled
   the addressable area, and the 2026 expressways are pulling new building along the corridors. Buyers find door shops through
   **Maps, Facebook and Zalo**, not through company websites.

---

## 1. The site you asked about: cuacuoncuakeocantho.com

| | |
|---|---|
| Owner | **Phát Minh Châu**: legal entity Công ty TNHH MTV SX-TM-DV Phát Minh Châu, MST 1801412180, registered 13/08/2015 |
| Contacts | Hotline 0901 010 258 · Zalo 0946 399 212 · cuacuoncuakeosangphatnd@gmail.com |
| Locations | Showroom 131 Đường 3/2 (P. Tân An) · office 601 Nguyễn Văn Linh (Long Tuyền, Bình Thủy) · xưởng 299 Nguyễn Văn Linh (Thới An Đông) · **a branch in Bạc Liêu** |
| Domain age | Registered **2017-09-07** (P.A. Vietnam); archived every year since 2017 |
| Network | Same company also runs **cuakeocantho.vn** (a mirror of the .com), **phatminhchau.com.vn** and phatminhchau.vn (down). FB: "Cửa Cuốn - Cửa Kéo Cần Thơ" (2K+ followers; posts Phát Minh Châu job ads), "@cuacuoncuakeocantho" (350+), "Phát Minh Châu \| Bac Lieu" (160+). TikTok and YouTube linked |
| Brands sold | Mitadoor / Titadoor (German-tech khe thoáng), plus Úc and Đài Loan, cửa kéo, phụ kiện |
| Proof they show | B2B chain and institutional work: **FPT Shop chain, Nhà thuốc Trung Sơn chain, Sân vận động Bạc Liêu, chợ Châu Phú (An Giang)**, KDC Hồng Phát. Posts about joining the **Hiệp hội Cửa Việt Nam** and **Hội Xây dựng Cần Thơ** |
| Site build | Custom PHP. 75 URLs in sitemap (≈25 product, 7 project, a few news). Its `lastmod` is auto-stamped, so it says nothing about freshness |
| Site quality | Weak. `<title>` is just "PHÁT MINH CHÂU", there is **no meta description**, and **raw template code (`@phpif … ?>?>`) is visible on the homepage 5×**. No published prices. Schema: Organization only |
| Tracking | **None**: no GA4, GTM, Ads or Pixel tag. They are not measuring their own site |

**How it gets visitors:** Google Maps sends the clicks. On the organic results the website ranks only for its own brand name
(#1 for "phát minh châu cửa cuốn"). Their **Facebook page** "Cửa Cuốn - Cửa Kéo Cần Thơ" does reach organic page 1, at #5–6
on 3 generic queries.

---

## 2. Traffic: what we can and can't know

**What blocks a hard number.** No public counter exists. The site has no analytics, so the owner can't see it either.
Third-party panels are gated (above). For a site this small, Similarweb would most likely report "not enough data" anyway.

**What I measured today:**

| Query | Their map-pack position | Their website, organic | Their FB page, organic |
|---|---|---|---|
| cửa cuốn cần thơ | **#1** | – | #6 |
| cửa kéo cần thơ | **#1** | – | #5 |
| sửa cửa cuốn cần thơ | **#1** | – | – |
| lắp đặt cửa cuốn cần thơ | **#1** | – | – |
| cửa cuốn đài loan cần thơ | (no pack) | – | #6 |
| cửa kéo đài loan cần thơ | (no pack) | – | – |
| cửa nhôm kính cần thơ | not in pack | – | – |
| phát minh châu cửa cuốn | – | **#1** | #2 |

**Estimate model (assumptions are mine and unverified; I have no Keyword Planner access):**

| Step | Range |
|---|---|
| Monthly searches across the 4 queries they hold #1 for, plus variants | 1,500 – 4,000 *(assumption)* |
| × share of searchers acting on map listing #1 (call, directions, website) | 10 – 20% → **150 – 800 listing actions/mo** |
| × share of those actions that are website clicks | 20 – 35% → 30 – 280 visits |
| + brand searches, Facebook and direct | 50 – 150 visits |
| **≈ website visits/month** | **≈ 100 – 400** |

**What to watch instead:** the 150–800 monthly *listing actions* (calls, directions, Zalo). Those are the leads HTP is losing,
and they come from the Maps listing, not the website.

**How to get real numbers if we need them:** (a) authorise the Similarweb or Ahrefs connector; (b) open
ahrefs.com/traffic-checker yourself, tick the human check and enter the domain (≈2 min, organic-only estimate);
(c) for HTP's own site, **pull GSC Performance** (we have access; last pulled in July: 17 clicks / 831 impressions over 3 months).

---

## 3. Google today: who shows up for HTP's money queries

| Query | Paid ads | Map pack top 3 | Organic top results (notable) | HTP |
|---|---|---|---|---|
| cửa cuốn cần thơ | Phú Thành (cuanhomxingfacantho.com), cuacuonthienan.com, cuacuonmientay.com | **PMC 3,7(13)** · .vn 4,5(8) · Miền Tây 4,5(24) | adoor #1, .vn #2, canthoreview #3, Quốc Hải #5 | absent |
| cửa kéo cần thơ | Phú Thành | **PMC** · .vn · Phát Thành Đạt 4,9(81) | .vn #1, cuacuoncantho.com.vn #4, canthoreview #6 | **#9** (bảng giá cửa kéo) |
| sửa cửa cuốn cần thơ | cuacuonthienan, suacuacuoncantho | **PMC** · MTDoor 4,1(37) · Huy Thành Phát 5,0(7) | 24/7 repair sites #1–3 (suacuacuonnhanh24h, thaithinhgroup, thosuacua), canthoreview #4 | absent |
| lắp đặt cửa cuốn cần thơ | none | **PMC** · MTDoor · Miền Tây | .vn #1, adoor #2, Quốc Hải #3 | absent |
| cửa cuốn đài loan cần thơ | Phú Thành, cuacuonthienan | (none) | .vn #1, cuacuoncantho.com.vn #4, adoor #5 | absent |
| cửa nhôm kính cần thơ | Phú Thành | Thiện 4,8(5) · Minh Ngọc 5,0(2) · CP VL Cửa Nhôm CT 4,8(6) | canthoreview #1, minhtandoor #2, dichvucantho #3 | absent |
| cửa kéo đài loan cần thơ | Phú Thành | (none) | .vn #1 and #5, cuacuoncantho.com.vn #2 | absent |

PMC = Phát Minh Châu. ".vn" = cuacuoncuakeocantho.vn (GBP "Cửa kéo đài loan cần thơ", 0766 900 990, 18 Nguyễn Văn Linh).
Quốc Hải = cuacuoncantho.vn. cuacuoncantho.com.vn is a different site whose owner I haven't identified.

**Patterns:**
- **Four rivals are paying for these clicks.** Phú Thành runs ads on 5 of 7 queries. The .vn site has a Google Ads tag installed, so it has run ads before or still does. HTP runs none.
- **canthoreview.vn appears on all 7 queries.** One toplist inclusion would put HTP on page 1 across the board. That request has been overdue since July.
- **Map-pack winners don't have the best reviews.** PMC holds #1 at 3,7★/13 while Phát Thành Đạt has 4,9★/81. A listing name that matches the query, plus proximity, is beating review quality.
- Measured from this machine. A phone in a different phường can see a different pack order, because proximity is a ranking factor.

---

## 4. HTP vs Phát Minh Châu: online presence side by side

| | **HTP** | **Phát Minh Châu** |
|---|---|---|
| In business | 2005 (21 years) | Company 2015, website 2017 |
| Main site | hungthanhphat.vn: Next.js, 147 URLs, price tables, FAQ and rich schema on every money page, the strongest site in the market ([`onpage-vs-competitors.md`](onpage-vs-competitors.md)) | cuacuoncuakeocantho.com: thin, broken template code, no meta description |
| Extra domains | hungthanhphatdoor.com: old site, still live and indexable, **expires 2026-11-24** | 3 more domains, one a mirror |
| Analytics | **None** (GA4/Ads/Pixel code shipped 08-09 but IDs never set in Vercel) | None |
| Google Business Profile | **5,0★ (23)**, "Nhà cung cấp cửa" | 3,7★ (13), "Văn phòng công ty", keyword name |
| Map pack, 7 money queries | **0** | **#1 on 4** |
| Organic page 1, 7 generic queries | **1** (#9) | 3 (via FB page) |
| Facebook | 1 page, 160+ followers (+ a dormant old page) | 3 pages: 2K+, 350+, 160+ |
| Paid search | none | none |
| Geographic reach shown | Cần Thơ | Cần Thơ + Bạc Liêu branch + An Giang projects |
| Positioning | Retail trust offer: pay after install, bồi thường 100%, 21 years, real price table | B2B chains and institutions, association memberships, German-tech brands |

**HTP problems found today:**
- 🔴 **`site:hungthanhphat.vn/cua-nhom` returns a page Google indexed as "Application error: a client-side exception has occurred".** `/cua-nhom-kinh-can-tho` is the only live URL under that path and it renders fine now, so Google most likely stored a crashed render of the **nhôm kính money page**. Confirm with GSC URL Inspection. This would also explain HTP's absence on "cửa nhôm kính cần thơ".
- 🔴 **hungthanhphatdoor.com expires in 19 days.** It shows HTP's name and address. If it lapses, a domain-drop buyer gets a site customers will trust as HTP's. It was flagged in August for a 301 to hungthanhphat.vn and is still serving 200.
- 🟠 Still no analytics, three months after the code shipped. Every traffic question about our own site has to go through GSC until this is fixed.

---

## 5. The industry: Vietnam, then Cần Thơ

### Vietnam
- **Size:** ≈ **USD 1.04 bn** for doors and windows in 2025, forecast ~4%/yr to 2034 ([IMARC](https://www.imarcgroup.com/vietnam-doors-windows-market)). Publishers disagree wildly (TechSci put 2022 at USD 4.66 bn), so read it as *large, mature, slow-growing*, not as a precise figure.
- **Structure:** one national giant plus long tails. Austdoor was reported at **35–40% of cửa cuốn** with 200+ dealers ([BrandsVietnam](https://www.brandsvietnam.com/5284-Chien-luoc-mo-rong-cua-ong-chu-Austdoor); old figure, ~2013–14). Then challenger brands (Mitadoor, Titadoor, Alpha, Adoor, Novadoor), Xingfa-profile aluminium for nhôm kính, and thousands of local fabricators.
- **Product direction:** ventilated (khe thoáng) German-tech slats replacing solid panels; rolling-code remotes and obstacle-reversing sensors becoming standard ([VietnamNet](https://vietnamnet.vn/cua-cuon-khe-thoang-lua-chon-cua-kien-truc-nha-hien-dai-481641.html)). The Đài Loan tier is still the volume product at the bottom.
- **How the trade sells online** (24-site teardown, Aug): 18/24 publish a price per m², 20/24 state a warranty, 16/24 run promos, 19/24 make superlative claims. **0/24 offer pay-after-install; 1/24 has a compensation clause.** Those two gaps are still HTP's to own.

### Cần Thơ
- **The city got much bigger.** Since 1/7/2025 Cần Thơ includes Hậu Giang and Sóc Trăng: **≈ 4.2 million people, 6,361 km², 103 xã/phường** (31 phường, 72 xã) ([thuvienphapluat](https://thuvienphapluat.vn/hoi-dap-phap-luat/sau-sap-nhap-tp-can-tho-con-quan-khong-138055401.html)). Searches from Vị Thanh or Sóc Trăng now count as "Cần Thơ" searches, and rivals are already working the wider area (PMC: Bạc Liêu branch, An Giang projects).
- **Infrastructure-led building:** the Cần Thơ–Cà Mau expressway opened in 2026 (sources give Jan or Apr) and Châu Đốc–Cần Thơ–Sóc Trăng is targeted for mid-2026 ([mekongasean](https://mekongasean.vn/chinh-thuc-thong-xe-toan-tuyen-cao-toc-can-tho-ca-mau-50965.html), [baodautu](https://baodautu.vn/cham-nhat-ngay-3112026-phai-hoan-thanh-du-an-cao-toc-can-tho-ca-mau-d475587.html)). Property is expected to keep recovering through 2026–27 ([Vietnam Finance](https://vietnamfinance.vn/de-xuat-phuong-an-dau-tu-tuyen-cao-toc-can-tho--ca-mau-d67766.html)). New shophouses and houses along the corridors mean cửa cuốn plus nhôm kính shopfront demand. I found no official building-permit counts.
- **A unified 2026 land price table** replaces the three old provincial tables ([thuviennhadat](https://thuviennhadat.vn/phap-ly-nha-dat/04-vi-tri-dat-o-quy-dinh-trong-bang-gia-dat-can-tho-2026-gom-nhung-gi-733344.html)).
- **Local competition, four tiers:** (1) national brands and their dealers (Austdoor via Việt Dũng/Tâm Nguyên, Adoor, Alpha); (2) local fabricators (Phát Minh Châu, Quốc Hải, MTDoor, Phát Thành Đạt, Miền Tây, Phú Thành, HTP); (3) repair SEO farms (thosuacua, suacuacuonnhanh24h, "15 phút tới"); (4) nhôm kính shops. Tiers 1 and 3 win organic search. Tier 2 wins Maps. **No tier-2 rival measured so far has a website as strong as HTP's** (July on-page audit, plus PMC today).

---

## 6. Correction to earlier docs

[`gbp-redressal-pack.md`](gbp-redressal-pack.md) (line 40) and [`serp-measurement-2026-08-09.md`](serp-measurement-2026-08-09.md) (line 73)
say the GBP **"Cửa cuốn, cửa kéo Cần Thơ"** belongs to the owner of `cuacuoncuakeocantho.vn`. **That is wrong.** The Maps panel links
to **cuacuoncuakeocantho.com**, with phone 0946 399 212 and address 601 Nguyễn Văn Linh, which makes it **Phát Minh Châu's**.
The *conclusion* (don't report it) probably still holds, but for a different reason: PMC uses "Cửa Cuốn - Cửa Kéo Cần Thơ" as the
name of its 2K-follower Facebook page and its domain, so it is at least arguably a consistent trading name. That isn't a clean case.
The listing **"Cửa kéo đài loan cần thơ"** (the .vn, 0766 900 990, no other brand name found) has not been assessed.

---

## 7. What to do, ranked by leverage

Hormozi lens: *$100M Leads*, **More → Better → New**. HTP's problem isn't the offer (the best in the market, §5) or the site
(also the best). Too few people see either. Fix the leaks first, then do **more** of the cheapest proof
(reviews, per the **Proof Checklist**: "newest = most credible… show breadth + recency"). Buy clicks only once they can be measured.

| # | Action | Why | Effort |
|---|---|---|---|
| 1 | **Before 24/11:** renew `hungthanhphatdoor.com` and point it (301) at hungthanhphat.vn | A lapsed domain with HTP's name and address is a gift to anyone | 15 min |
| 2 | **GSC → URL Inspection `/cua-nhom-kinh-can-tho` → Request indexing**; check the Pages report for other "Application error" titles | A money page is indexed as a crash | 5 min |
| 3 | **Set the GA4 ID in Vercel and redeploy**, then pull GSC Performance for the last 3 months | Without it we can't answer "how much traffic do *we* get" | 20 min |
| 4 | **Reviews 23 → 50 by 31/12.** Ask on every handover, reply to every one, aim for photos | Maps is where the leads are; the #1 there has 13 reviews | ongoing |
| 5 | **canthoreview.vn listing.** Call, don't email | On page 1 for all 7 money queries | 30 min |
| 6 | Google Ads on "cửa cuốn / sửa cửa cuốn cần thơ", **after #3** | 4 rivals buy these clicks and HTP is absent from the page | per `paid-acquisition-plan.md` |
| 7 | Run `bash htp/research/serp-snapshot.sh` every Monday and diff against this week | This is the competitor tracking: map-pack positions, review counts, who's buying ads | 3 min/wk |

**Not recommended:** renaming HTP's GBP to a keyword ("Cửa cuốn Cần Thơ – HTP"). It works for PMC but breaks Google's
name guidelines and puts a 5★ listing at risk of suspension.

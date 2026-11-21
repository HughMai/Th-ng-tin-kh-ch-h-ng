# Local SEO Analysis: hungthanhphat.vn (2026-11-19)

**Method:** live fetch of the home page, /cua-cuon-can-tho, 5 district pages, 10 /cong-trinh pages, robots.txt and
sitemap.xml (148 URLs). JSON-LD parsed, visible NAP extracted, 5-word-shingle overlap measured between pages, RDAP lookup
on the old domain. GBP, ranking and Ads data are reused from [`visibility-check-2026-11-16.md`](visibility-check-2026-11-16.md)
and [`gbp-maps-ranking.md`](gbp-maps-ranking.md) (3 days old). No fresh Maps/SERP run. Read-only: nothing was changed.

## Local SEO Score: 64/100

| Dimension | Weight | Score | Why |
|---|---|---|---|
| GBP signals | 25 | 17 | Verified, keyword name holding, Maps embed + CID in `sameAs`, hours shown. But the sign may not match the new name, posting cadence isn't visible, and the profile is in no Search map pack |
| Reviews & reputation | 20 | 11 | 5,0★ is the best in the field, but only 23 reviews (MTDoor 37, Phát Thành Đạt 81), none since 14/11, and a **self-written "Mai Hugh" review breaks Google policy** |
| Local on-page | 20 | 15 | City+service in every title and H1, NAP in the footer, `tel:` and Zalo links, a dedicated page per service, district pages pass the swap test. Held back by 123 thin, templated /cong-trinh pages and 22/148 indexed |
| NAP & citations | 15 | 8 | Address consistent everywhere. Phone is not: GBP primary 0913, schema primary 0963, Google's cached snippets still show 0945. The old domain lapses in 5 days. Apple/OSM pack written, but there's no record it was filed |
| Local schema | 10 | 8 | `HomeAndConstructionBusiness` with geo (6 dp), hours, areaServed, Service, FAQPage, Breadcrumb. Ward and postcode are stale; telephone disagrees with the GBP |
| Local links & authority | 10 | 5 | Authorised-dealer line on the home page, some press/toplist work ([`backlink-analysis.md`](backlink-analysis.md)). No chamber/association or local news links detected |

**Business type:** Hybrid. Showroom + workshop at 235–237 Võ Văn Kiệt, Bình Thủy, and installs across Cần Thơ and the Mekong Delta.
**Vertical:** Home services (door manufacturer / installer). The closest schema type is `HomeAndConstructionBusiness`; schema.org has no door-specific subtype, so the current choice is right.

---

## Top 10 actions

| # | Priority | Action | Why |
|---|---|---|---|
| 1 | **Critical, by Mon 23/11** | **Renew hungthanhphatdoor.com** (P.A. Việt Nam). RDAP: expires **24/11/2026 03:57 UTC**, still not renewed today. Then 301 every path to hungthanhphat.vn | It ranks #2–#3 for the brand query. If it lapses, a competitor or squatter can catch HTP's brand traffic |
| 2 | **Critical** | **Delete the "Mai Hugh" review** on the GBP (written from the managing account) | Owner-written reviews are fake engagement under Google policy. It can trigger review removal or a suspension that hides all 23 real reviews |
| 3 | **Critical** | **Make the storefront sign match the GBP name** "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát". Take dated street photos for `htp/brand/` | The keyword name is what got HTP into Maps (#5–8 on short queries). A mismatched sign is the most likely cause of a revert or suspension ([`gbp-maps-ranking.md`](gbp-maps-ranking.md) §3) |
| 4 | High | **Pick one primary phone.** GBP primary = 0913 574 077 (also Zalo + the Ads call extension). Set schema `telephone` to `+84913574077`, add 0963 021 639 as the GBP "additional phone". Keep the website's CTA as it is | Google cross-checks the GBP phone against the website. Right now they disagree |
| 5 | High | **Restart review velocity:** ask at every handover with the QR in `htp/review-qr/`. Aim for 1–2 a week, never a gap over 2–3 weeks. Target 40 to pass MTDoor | Review count and recency are the lever HTP lacks. The rating is already the best |
| 6 | High | **Fix the schema address** (patch below): drop the abolished "Phường An Thới" and check the postcode | Since 1/7/2025, An Thới has been part of phường Bình Thủy. `90000` looks wrong for Cần Thơ (likely `94000`, verify on mabuuchinh.vn) |
| 7 | High | **Thin out /cong-trinh:** 123 pages, ~360 words each, 45–86% shared text. Write 150–250 unique words + 3–5 photos for the best 20–30 jobs, and set the rest to `noindex` (or fold them into one gallery) until they have content | Google has indexed 22/148. The templated pages spend crawl attention that /cua-cuon-can-tho (never crawled) needs |
| 8 | Medium | **Request indexing** in GSC for /cua-cuon-can-tho, /cua-keo-can-tho, /cua-nhom-kinh-can-tho and the 5 district pages. Link to them from the home hero | These pages carry the money queries |
| 9 | Medium | **File the citations already drafted** in [`map-listings-pack.md`](map-listings-pack.md): Apple Business Connect, OpenStreetMap, then Foursquare and Trang Vàng. Log the date in [`search-domination-plan.md`](search-domination-plan.md) §11 | AI assistants and Apple Maps don't read the GBP. They read these. (Bing Places likely doesn't serve Vietnam; skip it if VN isn't in the country list) |
| 10 | Medium | **One GBP post + 3 tagged job photos a week** (cửa cuốn / cửa kéo / nhôm kính, captioned with ward names) | Activity signal for the profile, and fresh proof for searchers |

---

## GBP checklist

| Signal | Status |
|---|---|
| Profile verified, website linked | ✅ |
| Name contains the products | ✅ live on Maps, but ⚠️ Profile Manager shows a different saved name ("Hưng Thành Phát Door - Cửa cuốn, cửa kéo, nhôm kính"). Confirm which name is saved |
| Primary category | ✅ Door manufacturer / supplier. Secondaries: stair contractor, glass & mirror shop |
| Maps embed on site | ✅ footer + home page; CID `0xb1d3630ae8534a1b` in `sameAs` and `hasMap` |
| Hours on site = GBP | ✅ 08:00–17:30 Mon–Sat. ("Nghe máy 7:30–17:30 mỗi ngày" on service pages is the phone line's hours, not the showroom's. It's intentional and doesn't conflict) |
| Posts / photos cadence | ❓ not visible from the site; no weekly rhythm logged |
| Q&A | Being retired by Google. The site's FAQ blocks already cover it ✅ |
| Website link target | Home page. Test `/cua-cuon-can-tho` later, one change at a time ([`gbp-maps-ranking.md`](gbp-maps-ranking.md) §8) |

## Review health

| | |
|---|---|
| Rating / count | **5,0★ · 23** (best rating in the local set; count is mid-pack) |
| Velocity | 0 new since 14/11 |
| Owner responses | Check the dashboard. Use `/htp-review` to draft replies for every review |
| Policy risk | "Mai Hugh" self-review: **delete** |
| On-site | "5.0 · 23 đánh giá Google" badge + quoted reviews ✅. Don't add `aggregateRating` to schema: Google ignores self-served ratings on a business's own LocalBusiness markup |
| Other platforms | Facebook page (in `sameAs`). No other review platform detected |

## NAP consistency

| Source | Name | Address | Phone |
|---|---|---|---|
| GBP (16/11) | Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát | 235–237 Võ Văn Kiệt, Bình Thủy | **0913 574 077** |
| Site footer | Hưng Thành Phát Door | 235 - 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ | 0963 021 639 (tư vấn) · 0913 574 077 (kỹ thuật) |
| JSON-LD | Hưng Thành Phát Door | 235-237 Võ Văn Kiệt, **Phường An Thới** · postcode **90000** | **0963021639** |
| Google cached snippets | | | **0945 042 345** on /cua-cuon-nhom-can-tho and /bang-gia-cua-keo-can-tho (recrawl requested 16/11) |
| `context/business-htp.md`, root `CLAUDE.md` | | **230** Võ Văn Kiệt | |

The address agrees everywhere that customers or Google see it. "230" exists only in the internal docs; correct them if
230 isn't a separate property. A brand name that differs from the keyword-rich GBP name is fine.

## Location pages: doorway check

| Page set | Pages | Words | Overlap between pages | Verdict |
|---|---|---|---|---|
| /cua-cuon-{binh-thuy, ninh-kieu, cai-rang, o-mon, thot-not} | 5 | 890–950 | 20–26% (≈75% unique) | ✅ passes the swap test |
| /cong-trinh/* (sample of 10) | 123 | 336–419 | 45–86% | ⚠️ templated thin pages. See action #7 |

## Ready-to-use schema fix

`Website-HTP/app/layout.tsx` (around line 120–140; local checkout is 6 commits behind origin/main, so pull first):

```ts
telephone: "+84913574077",          // = GBP primary
address: {
  "@type": "PostalAddress",
  streetAddress: "235-237 Võ Văn Kiệt",
  addressLocality: "Phường Bình Thủy",
  addressRegion: "Cần Thơ",
  postalCode: "94000",              // verify on mabuuchinh.vn before shipping
  addressCountry: "VN",
},
```

In `contactPoint`, put 0913 first and keep 0963 as the second entry. The ward list on `/cua-cuon-binh-thuy`
(line 77, "Phường An Thới", …) is fine as service-area copy; customers still use the old ward names.

## Limitations

Not assessed: geo-grid rank (reused the 16/11 three-point snapshot instead), a full backlink profile and domain authority,
GBP Insights split by calls/directions, live local-pack positions today, and whether the Apple/OSM listings exist.
Paid tools that fill these gaps: Local Falcon or BrightLocal for the geo-grid, Ahrefs/Moz for links. Next tracked
re-check: **21/11** (`bash htp/research/maps-rank-snapshot.sh`).

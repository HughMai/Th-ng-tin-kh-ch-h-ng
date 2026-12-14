# GBP & Google Maps ranking tracker

Living log for HTP's Google Business Profile: every change made to the listing, and where it ranks on
Google Maps and in the Google Search map pack afterwards. **Append; don't overwrite.** Each check adds
a dated column to §4 and §5. Each listing edit adds a row to §2.

Raw evidence: `htp/research/maps-rank-<date>.txt` (Maps lists) and `htp/research/serp-<date>.txt` (Search page 1).
Earlier context: [`gbp-seo-audit.md`](gbp-seo-audit.md) (07-2026), [`search-domination-plan.md`](search-domination-plan.md),
[`market-visibility-2026-11-05.md`](market-visibility-2026-11-05.md).

---

## 1. The listing today (checked 2026-11-14)

| | |
|---|---|
| **Name (live on Maps)** | **Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát** |
| Previous name | Hưng Thành Phát Door |
| Category shown on Maps | Nhà sản xuất cửa (Door manufacturer). *The July audit recorded the primary as Nhà cung cấp cửa (Door supplier). Check the dashboard to see whether the primary changed or Maps is just showing a secondary.* |
| Rating | 5,0★ · 23 reviews |
| Maps link | <https://www.google.com/maps?cid=12813694263297788443> |
| IDs | CID `12813694263297788443` (`0xb1d3630ae8534a1b`) · KG `/g/11lwgjdghy` · pin 10.04850, 105.75742 |
| Website on listing | hungthanhphat.vn (per the July audit) |

---

## 2. Change log: every edit to the listing

| Date | Field | From → To | Why | By | What to watch |
|---|---|---|---|---|---|
| 2026-07-23 | Secondary categories | + Stair contractor, + Glass & mirror shop | Cover the sign's service list | Hughie | No movement measured by 07-28 |
| **≤ 2026-11-14** | **Name** | Hưng Thành Phát Door → **Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát** | Maps finds businesses mainly by matching words in the business name. Without "cửa cuốn" in it, HTP didn't show up for category searches at all | Hughie | Name reverted by Google, a "suspended" email, or a re-verification request. See §3 |

*Add a row for every future edit (name, category, hours, phone, website link, address), even small ones,
so rank changes can be traced to a cause.*

---

## 3. ⚠️ Risk: does the storefront sign match the new name?

Google's rule is that the GBP name must be the name customers see in the real world (sign, invoices,
letterhead). Product words are fine **if** they are part of that real name.

- The 07-21 sign photo reads `CÔNG TY TNHH SX - TM - DV HƯNG THÀNH PHÁT`. "Cửa cuốn, cửa kéo, nhôm" appear only
  in the services line under it. Both earlier plans said **change the sign first, then the GBP name**
  (`gbp-seo-audit.md`, `search-domination-plan.md` §B, `3x-plan-2026-11-13.md` §"Maps").
- If the sign hasn't changed, the listing is exposed. A competitor's "suggest an edit", a Google review or a
  redressal report can revert the name or suspend the listing. **A suspension hides all 23 five-star reviews
  until reinstated.**
- **Close the gap:** put up a sign or banner that reads *exactly* "Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát".
  Take dated photos from the street (sign, door, house number) and keep them in `htp/brand/`. That is the
  proof Google asks for on reinstatement.
- Don't edit the name again while it settles. Every name edit sends the listing back to review.
- Don't file redressal reports against competitors' keyword names until the sign matches. A complaint invites
  the same scrutiny of HTP's own listing.
- Directory listings ([`map-listings-pack.md`](map-listings-pack.md)) still use "Hưng Thành Phát Door". Leave them
  on the brand name; citations don't need the product words.

---

## 4. Google Maps rank: the list a user sees after searching in the Maps app

Rank = position among **non-sponsored** results (ads excluded). `–` = not in the first ~40.
Three search viewpoints, because Maps ranks by distance from the person searching:
**BT** = showroom, Bình Thủy (10.0485, 105.7574) · **NK** = Ninh Kiều centre (10.0340, 105.7860) · **CR** = Cái Răng (10.0000, 105.7750).

Before the rename (07-2026 audit): HTP was **not returned for any category query**. The top 8 for "cửa cuốn"
included a spring-roll shop and a dried-shrimp stall, and HTP wasn't among them.

| Query | 11-14 BT | 11-14 NK | 11-14 CR | 11-16 BT/NK/CR | 11-21 BT/NK/CR | 11-28 BT/NK/CR | 12-07 BT/NK/CR | 12-12 |
|---|---|---|---|---|---|---|---|---|
| cửa cuốn cần thơ | 19 | 18 | – | 25/26/– | | 12/12/20 || 13/14/20 | |
| cửa kéo cần thơ | 17 | 17 | 27 | 20/19/32 | | **8/8**/13 || **8/7**/14 | |
| cửa nhôm kính cần thơ | 13 | 14 | 25 | 13/14/23 | | **5/5**/12 || **5/5**/11 | |
| nhôm kính cần thơ | 17 | 17 | – | 16/17/– | | **6/7**/– || **7/8**/– | |
| sửa cửa cuốn cần thơ | 17 | 15 | – | 15/15/– | | **7/7**/– || **6/6**/14 | |
| lắp đặt cửa cuốn cần thơ | **7** | **7** | 13 | **8/8**/14 | | **5/5/8** || **5/5/8** | |
| cửa cuốn đài loan cần thơ | – | – | – | –/–/– | | –/–/– || –/–/– | |
| cửa kéo đài loan cần thơ | – | – | – | –/–/– | | –/–/– || –/–/– | |
| cửa cuốn | **8** | **8** | 21 | **9/8**/23 | | **6/6**/12 || **6/6**/14 | |
| cửa kéo | **8** | **8** | 20 | **9/8**/19 | | **4/4/7** || **4/4/8** | |
| nhôm kính | **5** | **5** | 11 | **5/5**/10 | | **4/4/9** || **4/4/9** | |
| cửa cuốn bình thủy | **5** | **5** | **5** | **5/5/6** | | **4/4/4** || **4/4/4** | |

**Who's on top (BT, 11-14):**

| Query family | #1 | #2 | #3 |
|---|---|---|---|
| cửa cuốn / cửa kéo / lắp đặt (+ cần thơ) | Cửa cuốn, cửa kéo Cần Thơ 3,7★(13) | Cửa cuốn Miền Tây 4,5★(24) | Cửa Cuốn Austdoor Miền Tây 4,7★(12) |
| sửa cửa cuốn cần thơ | MTDoor 4,1★(37) | Cửa cuốn, cửa kéo Cần Thơ | Austdoor Miền Tây |
| (cửa) nhôm kính cần thơ | Nhôm Kiếng Thiện 4,8★(5) | Cơ sở gia công Nhôm, Xingfa, Kính 3,5★(2) | Hoàng Huynh Owin 5,0★(2) |
| …đài loan cần thơ | Cửa kéo đài loan cần thơ 4,5★(8) | Cửa cuốn, cửa kéo Cần Thơ | (only 2–3 results returned) |

---

## 5. Google Search map pack: the 3 places shown on the normal results page

Most searchers never open Maps; they see these 3. Source: `research/serp-2026-11-14.txt`.

| Query | 11-14: HTP in pack? | Pack (11-14) | 11-16 | 11-21 | 11-28 | 12-07 | 12-12 |
|---|---|---|---|---|---|---|---|
| cửa cuốn cần thơ | ❌ | Cửa cuốn, cửa kéo Cần Thơ · Cửa cuốn Miền Tây · Cửa kéo đài loan cần thơ | ❌ (Cửa cuốn, cửa kéo Cần Thơ · MTDoor · Cửa cuốn Miền Tây) | | ✅ **#3** (Cửa cuốn, cửa kéo Cần Thơ · Cửa cuốn Miền Tây · **HTP**) || ✅ #3 (same 3) | |
| cửa kéo cần thơ | ❌ | Cửa cuốn, cửa kéo Cần Thơ · Cửa kéo đài loan cần thơ · Phát Thành Đạt 4,9★(81) | ❌ (same 3) | | ❌ (same 3) || ❌ (same 3) | |
| sửa cửa cuốn cần thơ | ❌ | MTDoor · Cửa cuốn, cửa kéo Cần Thơ · Huy Thành Phát 5,0★(7) | ❌ (same 3) | | ❌ (same 3) || ❌ (Cửa cuốn, cửa kéo Cần Thơ · MTDoor · Huy Thành Phát) | |
| lắp đặt cửa cuốn cần thơ | ❌ | Cửa cuốn, cửa kéo Cần Thơ · Nhôm Kính Cường Lực - Cửa Cuốn · MTDoor | ❌ (MTDoor · Cửa cuốn, cửa kéo Cần Thơ · Cửa cuốn Miền Tây) | | ❌ (Austdoor Miền Tây · Cửa cuốn, cửa kéo Cần Thơ · MTDoor) || ✅ **#2** (Cửa cuốn, cửa kéo Cần Thơ · **HTP** · MTDoor) | |
| cửa nhôm kính cần thơ | ❌ | Thái Thịnh 5,0★(29) · Nhôm Kiếng Thiện · Minh Ngọc | ❌ (Thái Thịnh · Nhôm Kiếng Thiện · CTCP Vật Liệu Cửa Nhôm Cần Thơ 4,8★(6)) | | ❌ (Thái Thịnh · Nhôm Kiếng Thiện · Minh Ngọc) || ❌ (Nhôm Kiếng Thiện · Thái Thịnh 5,0★(50) · CTCP Vật Liệu Cửa Nhôm Cần Thơ) | |
| cửa cuốn / cửa kéo đài loan cần thơ | (no pack) | | (no pack) | | (no pack) || (no pack) | |

Website, organic (same day): hungthanhphat.vn **#8** for "cửa kéo cần thơ" (bảng giá cửa kéo), **#9** for
"lắp đặt cửa cuốn cần thơ" (báo giá cửa cuốn), #1 for "hưng thành phát cửa cuốn".

---

## 6. What the baseline says

1. **The rename already works for retrieval.** HTP went from invisible to #5–8 on the short searches
   ("cửa cuốn", "cửa kéo", "nhôm kính", "cửa cuốn bình thủy") and #7 for "lắp đặt cửa cuốn cần thơ",
   from both the showroom and downtown. Google has already indexed the new name.
2. **"…cần thơ" searches still favour names that contain "Cần Thơ".** "Cửa cuốn, cửa kéo Cần Thơ" holds
   #1 at 3,7★ with 13 reviews. Don't add "Cần Thơ" to HTP's name; that would be stuffing with no sign
   to back it. Win these searches on reviews and activity instead (§8).
3. **Reviews are not what's holding HTP back.** HTP has the best rating in the field (5,0★/23), and #1 has
   3,7★. But review *count* helps ranking: MTDoor has 37, Phát Thành Đạt 81.
4. **Distance matters.** From Cái Răng, HTP drops out on half the queries. That's normal; Bình Thủy +
   Ninh Kiều is the realistic catchment for Maps.
5. **The rename is hours or days old.** Rankings usually move for 2–4 weeks after a name change. Judge it on
   the 12-12 column, not this one.

**Proposed bar for "the rename worked":** by 12-12, HTP is in the Search map pack (§5) for at least one
"… cần thơ" money query, and in the Maps top 10 for "cửa cuốn cần thơ" from BT.

---

## 7. How to re-check

Run these one at a time, never two copies at once (a second copy drives the same browser and corrupts the file).
They take ~13 min and ~2 min.

```bash
bash htp/research/maps-rank-snapshot.sh                         # → research/maps-rank-<date>.txt (§4)
PYTHONIOENCODING=utf-8 bash htp/research/serp-snapshot.sh       # → research/serp-<date>.txt (§5)
```

Then fill the next column in §4/§5 and add one line to §9. Check dates: **11-21 · 11-28 · 12-12**, then the first
Monday of each month. If Google shows a captcha, solve it in the open Edge window and re-run.

Rankings are a leading signal. Leads are the outcome. Once a month, copy the GBP **Performance** numbers into §8
(business.google.com → Performance; owner login needed).

---

## 8. GBP Performance (from the dashboard, monthly)

| Month | Calls | Direction requests | Website clicks | Profile views / searches | Notes |
|---|---|---|---|---|---|
| 2026-10 (before rename) | | | | | **47 interactions**, all types (Jun 53 · Jul 50 · Aug 45 · Sep 47). Per-type split not read yet: open Performance → Calls / Directions / Website clicks by hand |
| 2026-11 | | | | | rename ≤ 11-14 · **28 interactions** to date (read 11-16) |

Jun–Nov 2026 (read 11-16): 2,147 people viewed the profile (Search mobile 49% · Maps mobile 35% · Search desktop 9% ·
Maps desktop 7%); 456 searches showed it. Route: Business Profile Manager → "See your profile" → Performance (a dialog
on Google Search).

**If rankings stall, try these in order:**
1. Sign matches the name (§3). Protection first.
2. Review count: keep asking every finished job (`htp/review-qr/`). Target 40+ to pass MTDoor's 37.
3. Weekly GBP post + new job photos tagged by product (cửa cuốn / cửa kéo / nhôm kính).
4. Re-check categories so every product line has one. Keep the primary on the biggest money product.
5. Point the GBP website link to `/cua-cuon-can-tho` instead of the homepage. Test one change at a time and log it in §2.

---

## 9. Check log

- **2026-11-14:** baseline (this doc). New name live on Maps; Maps top 10 on 5 of 12 queries from BT; in no Search map pack yet.
- **2026-11-16:** interim check, part of [`visibility-check-2026-11-16.md`](visibility-check-2026-11-16.md). Name holding on
  Maps; still 23 reviews. Maps flat except "cửa cuốn cần thơ" 19→25 (BT) and 18→26 (NK); that query's top 10 is unchanged,
  so it's tail noise this soon after the rename. Still in no Search map pack. No Maps ads from anyone (11-14: Saigondoor,
  Austdoor). Organic: #9 "cửa kéo cần thơ" (was #8), out of the top 10 for "lắp đặt cửa cuốn cần thơ" (was #9). Business
  Profile Manager lists the name as "Hưng Thành Phát Door - Cửa cuốn, cửa kéo, nhôm kính", which isn't the Maps name: check
  Edit profile → Business name. The "Mai Hugh" test review is still up.
- **2026-11-28:** full check; the 11-21 check didn't run. Raw: `research/maps-rank-2026-11-28.txt`, `research/serp-2026-11-28.txt`,
  no captcha. **Maps up on every query HTP appears in, from all 3 points**; Maps top 10 from BT on 9 of 12 queries (11-16: 5).
  "cửa cuốn cần thơ" 25→12 (BT), 26→12 (NK), and #20 from CR (was absent). The top 10s hold the same names as 11-16
  (checked "cửa nhôm kính cần thơ" and "cửa kéo cần thơ"): HTP passed them, nobody dropped out. Reviews still 5,0★/23;
  Thái Thịnh went 29→47 in 12 days. **First Search map pack: #3 for "cửa cuốn cần thơ"**, so the first half of the
  12-12 bar (§6) is met; the second ("cửa cuốn cần thơ" in the Maps top 10 from BT) is at #12. Search ads are back
  (none on 11-16): cuanhomxingfacantho.com on all 7 money queries, plus cuacuonthienan.com, cuacuonmientay.com,
  congxepinoxvingate.com, congxeptannhatphat.com. No HTP ad on any of the 9 searches, but Hughie confirmed the ads are
  running. That's expected: nhôm kính and sửa chữa are paused, and the live groups had 36–56% impression share on 25/11.
  Organic: hungthanhphat.vn #10 "cửa kéo cần thơ" (was #9);
  brand search "hưng thành phát cửa cuốn" #4 (was #1), behind hungthanhphatdoor.com at #1. That domain is renewed to
  2027-11-24 (Verisign RDAP) but serves a page titled "Suspend hungthanhphatdoor.com" (Session 62: DNS to Vercel + 301 map).
- **2026-12-07:** extra check with the Google Ads review ([`ads/ads-review-2026-12-07.md`](ads/ads-review-2026-12-07.md)). Raw: `research/maps-rank-2026-12-07.txt`,
  `research/serp-2026-12-07.txt`, no captcha. Maps flat vs 11-28 (within ±2 everywhere; "sửa cửa cuốn cần thơ" back in from CR at #14). Reviews
  still 5,0★/23; Thái Thịnh 47→50. Search map pack: held #3 "cửa cuốn cần thơ", **new #2 "lắp đặt cửa cuốn cần thơ"**. Organic: #8
  "cửa kéo cần thơ" (11-28 #10), #7 "sửa cửa cuốn cần thơ" (new). Brand search #1 is `hungthanhphatdoor.com`, which serves a hosting
  "Suspend" page (domain renewed to 2027-11-24).

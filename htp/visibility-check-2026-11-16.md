# HTP visibility check: SEO, Google Business Profile, Google Ads (2026-11-16)

**Checked:** Mon 16/11/2026, 15:50–16:45 ICT, by Claude at Hughie's request. **Read-only:** nothing was changed in
Google Ads, the GBP, Search Console, the website or the CRM.
**Sources:** Google Ads 214-275-7239 (UI, saved login), Search Console (`sc-domain:hungthanhphat.vn`), Business Profile
Manager and the owner panel, a crawl of all 148 sitemap URLs, one read-only CRM query, the ads-review payloads on the
VPS, and fresh snapshots `research/maps-rank-2026-11-16.txt` and `research/serp-2026-11-16.txt`.
**Searched from:** Google places this PC at *Tân An, Bình Thủy, Cần Thơ* (by IP), inside both campaigns' targeting.
The live searches below are what a customer near the showroom sees.
Earlier baselines: [`gbp-maps-ranking.md`](gbp-maps-ranking.md) (14/11), [`market-visibility-2026-11-05.md`](market-visibility-2026-11-05.md).

---

## 0. Short version

| Area | Verdict |
|---|---|
| **Google Ads** | Running, but **₫46,256 left** with auto-reload off, so it stops around tomorrow morning. ₫1.07M spent → **3 form leads in the CRM** (all Sat 14/11). Nhôm kính takes most of the money for no leads; cửa cuốn converts best but is bid below page 1. The repair campaign barely serves. |
| **Ad presence** | Intermittent: HTP got **38%** of the searches it was eligible for (9–15/11). The GBP **is** linked (account-level location asset, on about half the impressions), so the ads are eligible for Maps; neither Maps spot check caught an HTP pin. Live searches from Bình Thủy at 16:10 showed **no ads at all** (HTP's or anyone's). *(Corrected 16/11 evening; see §7.)* |
| **GBP** | Healthy and holding the new name. 5,0★ but stuck at **23 reviews**. About 47 interactions a month, flat. In no Search map pack yet. |
| **SEO** | Technically clean, but Google has indexed **22 of 148 pages**, and **/cua-cuon-can-tho has never been crawled**. Organic brings ~20 clicks a month. The old site **hungthanhphatdoor.com expires 24/11**. |

**Do today:**
1. **Top up Google Ads** (or turn on auto-reload). ₫46,256 left at 16:20. The two campaigns can spend ₫200k/day + 8% VAT ≈ ₫216k/day, so ₫1.5M buys about a week.
2. **Renew hungthanhphatdoor.com** (registrar P.A. Việt Nam, expires **Tue 24/11/2026**) and 301 it to hungthanhphat.vn. It ranks #2 and #3 for "hưng thành phát cửa cuốn". Once it expires the old site goes dark; if it isn't recovered in the registrar's grace period, anyone can register it and catch HTP's brand searches.
3. **Call back the 3 ad leads from Sat 14/11** (1 cửa cuốn, 2 cửa kéo). The CRM still shows them at "lead" with no báo giá.

---

## 1. Google Ads performance

### Money and leads, 7–16/11 (16/11 partial, to ~16:00)

| | |
|---|---|
| Spend | ₫1,074,824 (Werich) + ₫0 (SUA-CT) · 166 clicks · avg CPC ₫6,475 · CTR 14.9% |
| Google conversions | 5 (call / Zalo / form taps on the site), all on Sat 14/11 → ₫214,965 each |
| **CRM leads** (`source_detail = google_ads`) | **3**, all on 14/11 (cửa cuốn ×1, cửa kéo ×2). None on 15–16/11. All still at stage "lead", 0 quotes, 0 orders |
| Taps on the ad's own call button (0913 574 077) | 8. Google can't count these as conversions in Vietnam (no forwarding numbers); only Dad's call log knows what they were |
| Balance | ₫55,904 at 15:55 → **₫46,256 at 16:20**. Auto-reload not set up. November: ₫1,153,744 net cost against ₫1,200,000 paid |

Daily (Werich): 9/11 ₫166k · 10/11 ₫159k · 11/11 ₫148k · 12/11 ₫130k · 13/11 paused · 14/11 ₫178k (5 conv.) · 15/11 ₫162k · 16/11 ₫132k so far.

Cost per CRM lead so far: **₫358k** (installs target ₫500k, runbook §7). Three leads is too few to judge. The 54 clicks since the split (15–16/11) have produced no form lead yet; Google's GA4 imports lag about a day, so its own count may still move.

### Where the money went, 9–15/11 (Werich)

| Ad group | Max CPC | Clicks | Cost | Conv. | Cost / conv. |
|---|---|---|---|---|---|
| Cửa cuốn | ₫10,000 | 10 | ₫66,910 | **3** | **₫22,303** |
| Cửa kéo | ₫5,000 | 28 | ₫173,881 | 2 | ₫86,941 |
| Nhôm kính | ₫5,000 | 85 | **₫475,016 (50%)** | 0 | — |
| Sửa chữa (paused 15/11) | — | 20 | ₫227,144 | 0 | — |

**Since the split (15–16/11, Manual CPC):** 54 clicks, ₫293,834, 0 conversions. Nhôm kính still takes **64%**
(37 clicks, ₫187,048). Cửa cuốn got only 50 impressions; its average CPC (₫9,658) sits at the ₫10k cap.
The three ad groups share one ₫150k budget (spent in full on 15/11, ₫132k by 16:00 on 16/11), so every đồng nhôm kính's
cheap, plentiful clicks take is one cửa cuốn can't spend. Cửa cuốn's low volume is mostly its bid, though (next section).

Nhôm kính's clicks are mostly xingfa research: "giá cửa nhôm xingfa", "màu xingfa", "xingfa 4 cánh", "kích thước
cửa chính 4 cánh nhôm xingfa", "báo giá cửa nhôm xingfa hệ 1000". Since launch it has taken about ₫660k and 120 clicks
for 0 leads; at the account's 3% rate, 3–4 would be expected by now.

### Keywords (9–15/11)

- **Best keyword in the account: [cửa cuốn cần thơ] (exact)**: 48 impressions, 3 clicks, 2 conversions (₫8,622 each). "lắp đặt cửa cuốn": 1 click, 1 conversion.
- **Most cửa cuốn keywords are "Below first page bid" at ₫10k.** Google's first-page estimates: cửa cuốn đài loan ₫11.3k · giá cửa cuốn ₫12.6k · báo giá cửa cuốn ₫14.0k · cửa cuốn khe thoáng ₫15.8k · tấm liền ₫16.2k · công nghệ đức ₫16.4k · cửa cuốn nhôm ₫20.2k · lắp đặt cửa cuốn ₫25.8k.
- Cửa kéo at ₫5k: "cửa kéo" needs ₫17.3k (it still brought both cửa kéo conversions); "cửa xếp" needs ₫54k.
- The five broad nhôm kính phrases ("nhôm kính", "cửa nhôm xingfa", "cửa nhôm kính", "cửa nhôm kính giá bao nhiêu", "cửa xingfa") took ₫451k of the group's ₫475k.
- Too rare to serve ("Low search volume"): "cửa cuốn giá rẻ cần thơ", [báo giá cửa cuốn cần thơ], "lắp cửa kéo cần thơ", [lắp đặt cửa kéo cần thơ].

### SUA-CT (repairs, 10 km)

The ad is approved ("Eligible"; campaign "Eligible (Learning)") but got **2 impressions and 0 clicks in two days**. At
a ₫4k cap it loses almost every auction; repair clicks averaged ₫11.4k under the old setup. The runbook's own trigger,
"if it stops serving, raise the cap before widening the radius", has fired.

### Plumbing

- The daily review script works: a payload reached the VPS every morning at 07:20 (10/11 → 15/11). `ads-intake` up 4 days, `ads-review.path` waiting.
- All Werich ads approved (ad strength "Average"); nothing disapproved. 20 of 38 sitelinks show **"Eligible (Limited) – Policy (Local services)"** (the cửa cuốn and repair ones). They serve, but not everywhere.
- **Location asset: linked.** Source "Business Profile: mth9703@gmail.com – All locations selected" at account level; the asset (Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát, 235–237 Võ Văn Kiệt) showed on 484 of 998 impressions with 26 clicks (9–15/11). Location assets don't appear in the all-assets view; filter Asset type → Location.

---

## 2. Are the ads showing?

**Partly.** Eligible for Maps, but no HTP pin seen there yet.

- **Search, 9–15/11 (Auction insights):** HTP's impression share was **37.8%**: top of page 70% of the time, first ad 39%. The other ~62% was lost to bid and budget.
- **Right now:** at 16:08–16:10, from Bình Thủy, Google showed **no ads at all** on any of the 9 tracked searches (the ad slot was empty), neither HTP's nor anyone else's. Werich was at ₫131,873 of its ₫150k day. On 14/11 the same check found cuacuonthienan.com, cuacuonmientay.com, congxepinoxvingate.com and congxeptannhatphat.com.
- **Google Maps: eligible, not seen.** The GBP has been linked to Google Ads as an account-level location asset all along (see §1, Plumbing), which is what Maps ads need. Neither Maps snapshot (12 searches × 3 viewpoints, on 14/11 and 16/11) caught an HTP pin. On 14/11 Saigondoor Cần Thơ and Austdoor Miền Tây had paid pins; today nobody had one. (The GBP panel's "Your ad is not set up" refers to Google's own Smart-campaign offer, not to this link.)
- **Who HTP meets in its auctions** (each under 10% share): cuacuoncantho.vn and cuacuonmientay24h.com (each ranks above HTP ~80% of the times they meet), cuacuoncuakeo.vn, eurowindow.biz, shopee.vn.
- **Tomorrow:** no ads at all once the balance runs out.

Google's *Ad preview and diagnosis* tool didn't work here. Every query containing "cửa" or "sửa" returned "no keywords
matched", even for live keywords with impressions. Only "nhôm kính" worked ("probably being shown at times, but not on
this preview"). The evidence above comes from Auction insights and live searches instead.

---

## 3. Google Business Profile

| | |
|---|---|
| Status | Verified · profile strength "Looks good" · nothing pending ("You've caught up") |
| Name on Maps | Cửa cuốn, cửa kéo, nhôm kính Hưng Thành Phát (holding since the rename) |
| Name in Business Profile Manager | **"Hưng Thành Phát Door - Cửa cuốn, cửa kéo, nhôm kính"**, not the Maps name. Open Edit profile → Business name and confirm which one is saved |
| Rating | 5,0★ · **23 reviews, none new since 14/11** |
| Phone | 0913 574 077. The website's main number (and its schema) is 0963 021 639 |
| Address | 235–237 Võ Văn Kiệt, Bình Thủy. Matches the website schema (the root `CLAUDE.md` says "230"; that's the doc's error) |
| "Mai Hugh" test review | **Still there**, shown first in the owner panel, with an Edit link (it was written from the account that manages the profile). Google bans reviews by the owner; delete it |

### Performance (owner panel, Jun–Nov 2026)

| Jun | Jul | Aug | Sep | Oct | Nov (to date) |
|---|---|---|---|---|---|
| 53 | 50 | 45 | 47 | 47 | 28 |

Interactions = calls, direction requests, website clicks and bookings. 2,147 people viewed the profile (Search mobile
49%, Maps mobile 35%, Search desktop 9%, Maps desktop 7%); 456 searches showed it. The calls / directions split didn't
render for the automated browser; read it by hand under Performance → Calls / Directions.

### Maps rank (position among non-ad results; BT = showroom, NK = Ninh Kiều, CR = Cái Răng)

| Query | 14/11 BT/NK/CR | 16/11 BT/NK/CR |
|---|---|---|
| cửa cuốn cần thơ | 19/18/– | **25/26/–** |
| cửa kéo cần thơ | 17/17/27 | 20/19/32 |
| cửa nhôm kính cần thơ | 13/14/25 | 13/14/23 |
| nhôm kính cần thơ | 17/17/– | 16/17/– |
| sửa cửa cuốn cần thơ | 17/15/– | 15/15/– |
| lắp đặt cửa cuốn cần thơ | 7/7/13 | 8/8/14 |
| cửa cuốn | 8/8/21 | 9/8/23 |
| cửa kéo | 8/8/20 | 9/8/19 |
| nhôm kính | 5/5/11 | 5/5/10 |
| cửa cuốn bình thủy | 5/5/5 | 5/5/6 |
| cửa cuốn / cửa kéo đài loan cần thơ | – | – |

The top 10 for "cửa cuốn cần thơ" didn't change; HTP's slip is in the 15–25 tail, where the order shuffles day to day.
Two days after the baseline this is noise; judge the rename on 12/12 as planned.

**Search map pack:** HTP is in none of the 5 money searches (same as 14/11). The packs go to Cửa cuốn, cửa kéo Cần Thơ
(3,7★/13), MTDoor (4,1★/37), Cửa cuốn Miền Tây (4,5★/25), Cửa kéo đài loan cần thơ (4,5★/8), Phát Thành Đạt (4,9★/81),
Huy Thành Phát (5,0★/7) and, for nhôm kính, Thái Thịnh (5,0★/29).

---

## 4. SEO (hungthanhphat.vn)

### Traffic (Search Console)

- 3 months (15/8–14/11): **70 clicks**, 3,080 impressions, CTR 2.3%, average position 10.5.
- Last 28 days: **20 clicks** (previous 28: 22). Impressions 1,260 (757), but the rise is mostly the junk English query "doors".
- Money searches, average position: sửa cửa cuốn cần thơ **12.9** (was 19.9, improving) · cửa cuốn cần thơ 22.9 · cua keo can tho 23.3 · nhôm kính cần thơ 46.7 (3-month).
- Pages that bring clicks (3 months): homepage 16 · /sua-chua-cua-cuon-can-tho 13 · /lan-can-nhom-kinh-can-tho 7 · /bang-gia-cua-nhom-kinh-can-tho 7 (position 5.5) · /bao-gia-cua-cuon-can-tho 6 · /cua-cuon-thot-not 5.
- Live search today: **#9** for "cửa kéo cần thơ" (bảng giá page; #8 on 14/11), **out of the top 10** for "lắp đặt cửa cuốn cần thơ" (#9 on 14/11), #1 for "hưng thành phát cửa cuốn".

### The big problem: Google hasn't indexed most of the site

Search Console (data to 13/11): **22 pages indexed, 132 not.**

- **124 "Discovered – currently not indexed"**: Google knows these URLs but hasn't fetched them. They are 120 of the 122 `/cong-trinh/` job pages, plus **/cua-cuon-can-tho**, /san-pham, /cong-trinh and /phu-kien-cua-cuon-can-tho.
- URL Inspection on **/cua-cuon-can-tho: "URL is not on Google."** Found via the sitemap, never crawled, no referring page detected. It went live on 1/8 and is linked from the homepage, /san-pham and every footer, so this isn't a linking bug. **The page that should rank for "cửa cuốn cần thơ" isn't in Google's index at all.**
- What did get indexed is mostly older pages (e.g. /cua-keo-can-tho, live since May). Almost everything added in August is still waiting.
- Likely cause: a young domain with few links gets little crawling, and August also added 123 thin pages (~580 words each, mostly template; 21 of them share one description). That spends Google's small crawl allowance on photo pages.
- Also: /blog/cach-bao-tri-cua-cuon is "crawled – not indexed"; one stale "redirect error" (/sua-chua-cua-cuon-can-tho/ with a trailing slash, since 5/8).

### Technical crawl (all 148 sitemap URLs): clean

All return 200 with no redirects, one H1 each, titles, descriptions and canonicals everywhere. Schema is on every page
(HomeAndConstructionBusiness, plus Service, FAQPage, BreadcrumbList on the product pages). The `/lp` pages are noindex
and out of the sitemap, the 404 is a real 404, www → apex is a 301, robots.txt is open. No manual actions, no security
issues. Small items: 137 descriptions run over 160 characters (cut off in results); sitemap `lastmod` stops at 4/11;
Core Web Vitals has too little traffic to report. PageSpeed wasn't measured (the API returned 429).

### Brand search

For "hưng thành phát cửa cuốn": hungthanhphat.vn #1, **hungthanhphatdoor.com #2 and #3** (old site, `index,follow`,
no link to the new one, **expires 24/11/2026**). Google's snippets for /cua-cuon-nhom-can-tho and
/bang-gia-cua-keo-can-tho still show the old **0945 042 345**; the live pages are clean, Google just hasn't recrawled
them. A directory page (googlemediavn.com) still lists 105 Đường 3/2. A "Nhôm Kính Hưng Thành Phát" Facebook page selling
in Đồng Nai (85K followers, different phone numbers) appears to be another company with the same name.

---

## 5. What to do, in order

| # | Action | Who | Why |
|---|---|---|---|
| 1 | Top up Google Ads (or turn on auto-reload) | Hughie | ₫46k left; ads stop ~tomorrow morning |
| 2 | Renew hungthanhphatdoor.com, then 301 it to hungthanhphat.vn | Hughie (registrar login) | Expires 24/11; ranks #2–3 on the brand search. Its history should pass to the new site, not to a squatter |
| 3 | Call the 3 ad leads from 14/11 and log the outcome in the CRM | Family | They're the only proof so far that the ads make money |
| 4 | Search Console → URL Inspection → **Request indexing** for /cua-cuon-can-tho, /san-pham, /phu-kien-cua-cuon-can-tho, /cong-trinh, /cua-cuon-nhom-can-tho, /bang-gia-cua-keo-can-tho | Claude, on a yes (~10 min) | The main cửa cuốn page has never been crawled; the last two refresh the old-number snippets |
| 5 | Ads: Cửa cuốn ₫10k → **₫15k**; SUA-CT cap ₫4k → **₫10k**; nhôm kính: pause the 5 broad phrases (keep the exact "…cần thơ" ones), or move it to its own ~₫30k/day campaign so it can't starve cửa cuốn | Hughie decides; Claude can apply | Moves money from the 0-lead group to the one that converts. Both raises are the runbook's own triggers |
| 6 | ~~Link the GBP to Google Ads (location asset)~~ | — | **Not needed:** already linked at account level (found 16/11 evening, §7) |
| 7 | GBP tidy-up: delete the "Mai Hugh" review; confirm the saved business name; pick one primary phone (the other as "additional") | Hughie | Policy risk; name/phone consistency between GBP and site |
| 8 | Job pages: take the 122 `/cong-trinh/` pages out of the sitemap (lightest), or noindex them, or fold them into ~5 gallery pages (best) | Website change, proposal only | Points Google's small crawl budget at the money pages |
| 9 | Reviews: ask after every finished job (`htp/review-qr/`); target 40+ to pass MTDoor's 37 | Family | No new review since 14/11; review count is the lever for the map pack |
| 10 | Fix the showroom number in root `CLAUDE.md` (230 → 235–237 Võ Văn Kiệt) | Claude | Accuracy |

---

## 6. Method and evidence

- **Google Ads:** UI via `playwright-cli -s=ads` (saved login). Ranges: all time (7–16/11), last 7 days (9–15/11), Sun–today (15–16/11), today (16/11 to ~16:00; Google's stats lag up to 3 h). Pages that worked: `/aw/insights/auctioninsights?campaignId=…`, `/aw/diagnostic/AdPreview`, `/aw/assetreport/associations?assetType=all`, `/aw/billing/summary`.
- **CRM:** one query against `htp.db` opened `mode=ro`; counts, dates and stages only.
- **Search Console / GBP:** owner login, read only. GSC: `/performance/search-analytics?…&num_of_months=3&breakdown=query|page`, `/index`, inspection through the search box. GBP: Business Profile Manager → "See your profile" opens the owner panel on Google Search; Performance is a dialog there.
- **Crawl:** Python over `sitemap.xml` (148 URLs + 3 checks). Old domain: HTTP check plus RDAP (`rdap.verisign.com`).
- **Snapshots:** `research/maps-rank-2026-11-16.txt` (3 viewpoints × 12 searches), `research/serp-2026-11-16.txt` (9 searches), both by the scripts in `research/`.
- **Not done:** PageSpeed (API 429), the per-type GBP split, the Ads Transparency Center.

---

## 7. Update, 16/11 evening: actions Hughie approved

**Request indexing (Search Console → URL Inspection), all accepted ("URL was added to a priority crawl queue"):**

| URL | Before | Result |
|---|---|---|
| /cua-cuon-can-tho | Not on Google: discovered, never crawled | Indexing requested |
| /san-pham | Not on Google: discovered, never crawled | Indexing requested |
| /phu-kien-cua-cuon-can-tho | Not on Google: discovered, never crawled | Indexing requested |
| /cong-trinh | Not on Google: "URL is unknown to Google" | Indexing requested |
| /cua-cuon-nhom-can-tho | Indexed (snippet shows the old 0945 number) | Recrawl requested |
| /bang-gia-cua-keo-can-tho | Indexed (snippet shows the old 0945 number) | Recrawl requested |

Re-inspect in about a week. If /cua-cuon-can-tho is still "Discovered", the job-page fix (§5 #8) moves up.

**GBP ↔ Google Ads:** the link already existed. The first read used the all-assets view, which doesn't list location assets,
so "no location asset" in the first version of this report was wrong. While linking, Claude added an account-level
location group ("HTP showroom Binh Thuy", the same single location), then found the existing Business Profile source and
removed the duplicate. Read back after reload: the original source and the location asset are in place, unchanged.
The empty location group may remain in the account's library; it is attached to nothing.

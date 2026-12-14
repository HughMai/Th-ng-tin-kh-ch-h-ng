# Google Ads + Google ranking check (7/12/2026)

**§0–§5 were read live without changing anything; the changes Hughie then approved are in §6.** Google Ads 214-275-7239 (Edge profile `google-ads`): campaigns, ad groups, keywords, search terms with the matched keyword, ads, locations and change history, all time (7/11–7/12) and last 7 days (30/11–6/12). Live `/lp` pages fetched as text. Rankings: `research/serp-2026-12-07.txt` and `research/maps-rank-2026-12-07.txt` (same scripts as 28/11, no captcha). Raw Ads CSVs: `keyword-data/*-2026-12-07.csv`.

"Tap" = a Google conversion: a call, Zalo or form tap on an `/lp` page.

---

## 0. The answer

- **Cửa cuốn ads answer what people search. Cửa kéo ads don't.** All time cửa cuốn costs ₫166k a tap (₫1.99M, 12 taps); cửa kéo ₫369k (₫1.47M, 4 taps). Last 7 days cửa kéo took **₫795k of ₫1.25M (64%) for 60 clicks and 0 taps**, after the 1/12 bid raise to ₫15k.
- Three cửa kéo leaks, all fixable in the account: **"Đài Loan"** searches (34 clicks, ₫249k, 0 taps) get an ad and a page that never say Đài Loan; the **"cửa xếp"** keyword buys folding plastic/glass doors HTP doesn't make (28 clicks, ₫266k, 0 taps); the ad says **"Thép"** where buyers type **"sắt"**.
- **Someone changed Werich today, 11:13–13:55, on the shared login** (not in any session log): Manual CPC → **Maximize conversions**, Search partners on, Cà Mau off. Details and risks in §3.
- **Rankings:** Maps flat since 28/11. HTP is in the Search map pack at **#3 for "cửa cuốn cần thơ"** (held) and **#2 for "lắp đặt cửa cuốn cần thơ"** (new). Organic: #8 "cửa kéo cần thơ" (was #10), #7 "sửa cửa cuốn cần thơ" (was not in the top 10).
- **The brand search's #1 result is broken:** `hungthanhphatdoor.com` (renewed to 24/11/2027) shows a hosting "Suspend" page.

---

## 1. What the ads bought

| Ad group | Live? | All time: cost / clicks / taps | ₫ per tap | Last 7 days: cost / clicks / taps |
|---|---|---|---|---|
| Cửa cuốn | yes | ₫1,991k / 177 / 12 | ₫166k | ₫450k / 33 / 1 |
| Cửa kéo | yes | ₫1,474k / 190 / 4 | ₫369k | **₫795k / 60 / 0** |
| Nhôm kính | paused 18/11 | ₫661k / 124 / 0 | — | — |
| Sửa chữa (Werich, old broad) | paused 15/11 | ₫227k / 20 / 0 | — | — |
| SUA-CT Sửa chữa | yes | ₫10k / 4 / 2 | ₫5k | ₫7k / 2 / 1 |
| **Total** | | **₫4.36M / 515 / 18** | ₫242k | **₫1.25M / 95 / 2** |

Last 7 days by province (Werich): An Giang ₫330k, Vĩnh Long ₫278k, Đồng Tháp ₫277k, all 0 taps; Cần Thơ ₫226k, 1 tap. Lost impression share to budget 58%.

Best keyword all time: **[cửa cuốn cần thơ]**, 13 clicks, 5 taps (₫27k a tap). Worst: "cửa xếp", 28 clicks, 0.

Google hides low-volume searches: **200 of 515 clicks (39%)** and 40 of last week's 95 are "other search terms". Everything in §2 covers the other 61%.

---

## 2. Do the ads answer the search?

Method: each of the 163 visible search terms with a click was traced keyword → ad → landing page (two keywords have their own page: "cửa cuốn khe thoáng" and "cửa cuốn mitadoor"). Then the product searched and every specific word (brand, material, type, price) was looked up in that ad's 15 headlines and 4 descriptions and in the page text.

| What people typed | Clicks / cost / taps (all time) | Ad says it? | Page says it? | Verdict |
|---|---|---|---|---|
| cửa kéo + **Đài Loan** (17 variants) | 34 / ₫249k / 0 | no | no | ❌ The two Đài Loan keywords bring them, nothing answers. Competitors lead with it: cuacuoncuakeocantho.vn "Cửa Kéo Đài Loan Tại Cần Thơ", and on Maps a listing named "Cửa kéo đài loan cần thơ" |
| **cửa xếp** nhựa, trượt, lùa xếp, kính xếp, chống muỗi, vách ngăn | 12 of the keyword's 14 visible clicks | — | — | ❌ Wrong product: folding plastic, glass or partition doors |
| cửa kéo + **sắt** | 30 / ₫243k / 0 | no ("Thép") | yes | ⚠️ Buyers say sắt; on 25/11, 11 of 33 open terms said sắt and 0 said thép |
| cửa cuốn + **Austdoor** | 12 / ₫145k / 0 | no | no | ❌ unless HTP sells Austdoor (open since 25/11) |
| cửa cuốn **kéo tay** | 14 / ₫181k / 0 | no | FAQ only | ⚠️ |
| cửa cuốn **tự động / điện** | 16 / ₫186k / 0.5 | no | yes | OK |
| cửa cuốn + **giá, bao nhiêu, m²** | 56 / ₫632k / 2.3 | yes | yes (₫500k / 1.03M / 1.7M per m²) | OK. Price searches tap 4.1% vs 9.9% for the rest; that is shopper intent, the page does answer |
| sửa cửa cuốn cần thơ (SUA-CT) | 4 / ₫10k / 2 | yes | yes | ✅ |
| nhôm kính / xingfa / cửa cuốn sent to the repair page | 10 / ₫108k / 0 | — | — | Old broad "Sua chua" group, before the 15/11 split. Fixed |

Last week alone, cửa kéo's visible clicks were 31 (₫412k): 9 folding/plastic, 8 Đài Loan, 10 sắt, 0 taps.

---

## 3. Today's changes to Werich (7/12, Web client, same login)

| Time | Change | What it means |
|---|---|---|
| 11:13 | Cửa kéo ad-group max CPC lowered | No effect any more: Maximize conversions ignores ad-group bids |
| 11:14 | Applied recommendation "Target CPA": **Manual CPC → Maximize conversions**, target ₫257,998 | Google now sets every bid to get taps. Status "Learning" |
| 11:18 | Added Cần Thơ city, Ô Môn, Cờ Đỏ; **removed Cà Mau** | The three are inside the Cần Thơ province already targeted: no effect. Cà Mau had 2 of 8 taps on 25/11 |
| 11:24 | Target CPA removed | Plain Maximize conversions: it will spend the full ₫225k/day |
| 13:55 | **Opted into Search partners** | Clicks from Google's partner sites; for local trades these usually tap less |

Risks: Google learns from 18 taps in 30 days, and a tap is not a job. Each further change restarts learning. Search partners can't be judged until the "Network" segment has a week of data.

---

## 4. Google ranking

**Maps** (rank among non-ad places; showroom Bình Thủy / Ninh Kiều / Cái Răng):

| Query | 28/11 | 7/12 |
|---|---|---|
| cửa cuốn cần thơ | 12/12/20 | 13/14/20 |
| cửa kéo cần thơ | 8/8/13 | 8/7/14 |
| cửa nhôm kính cần thơ | 5/5/12 | 5/5/11 |
| sửa cửa cuốn cần thơ | 7/7/– | 6/6/14 |
| lắp đặt cửa cuốn cần thơ | 5/5/8 | 5/5/8 |
| cửa cuốn / cửa kéo / nhôm kính | 6/6/12 · 4/4/7 · 4/4/9 | 6/6/14 · 4/4/8 · 4/4/9 |
| …đài loan cần thơ | – | – (Maps opens the competitor "Cửa kéo đài loan cần thơ") |

Reviews still 5,0★/23. Thái Thịnh (nhôm kính pack) is at 50.

**Search map pack:** #3 "cửa cuốn cần thơ" (Cửa cuốn, cửa kéo Cần Thơ · Cửa cuốn Miền Tây · HTP), **#2 "lắp đặt cửa cuốn cần thơ"** (Cửa cuốn, cửa kéo Cần Thơ · HTP · MTDoor). Not in the pack for cửa kéo, sửa, nhôm kính.

**Organic:** #8 "cửa kéo cần thơ" (`/cua-keo-can-tho`), #7 "sửa cửa cuốn cần thơ" (`/sua-chua-cua-cuon-...`), not on page 1 for "cửa cuốn cần thơ", "lắp đặt…", "cửa nhôm kính cần thơ" or the Đài Loan queries. Brand "hưng thành phát cửa cuốn": #1 `hungthanhphatdoor.com` (suspended page), #2 `hungthanhphat.vn` (was #4).

**Ads on the page (one sample, 14:00):** competitors' ads on 5 of 9 searches (cuacuoncantho.com.vn, cuanhomxingfacantho.com, cuacuonthienan.com, suacuacuoncantho.com, minhtandoor.com). HTP's ad showed on none. One look from one PC proves little; the campaign loses 58% of impressions to budget and is in learning.

---

## 5. What to do, in order

1. **Ask Dad: is HTP's cửa kéo what buyers call "cửa kéo Đài Loan"?** Yes → add the headline "Cửa Kéo Đài Loan Cần Thơ" and one line on `/lp/cua-keo-can-tho`. No → add "đài loan" as a negative in Cửa kéo and pause [cửa kéo đài loan] and "giá cửa kéo đài loan".
2. **Pause the "cửa xếp" keyword.** 0 taps in 28 clicks; "cửa kéo" and "cửa sắt kéo" already cover iron folding gates.
3. **Swap the headline "Cửa Kéo Thép, Nhôm, Inox" for "Cửa Kéo Sắt, Nhôm, Inox".**
4. **Austdoor:** if HTP doesn't sell it, add "austdoor" and "titadoor" as negatives.
5. **Cửa cuốn:** add the headline "Có Cửa Cuốn Kéo Tay" (the page already answers it).
6. **Point `hungthanhphatdoor.com` at the new site:** DNS to Vercel and a 301 to hungthanhphat.vn (open since Session 62).
7. **Leave bidding alone until about 21/12**, then compare cost per tap and per CRM lead with the Manual CPC weeks, and check the Search partners rows (Segment → Network).

Items 2, 3 and 5 are account edits that take minutes; 1 and 4 need a fact from Dad first; 6 needs the registrar login.

**Status 7/12 evening:** 1–5 done (§6). 6 and 7 open. **8/12:** 7 is superseded: Werich is back on Manual CPC (₫38k clicks on the switch day; Session 140).

---

## 6. Applied 7/12 (Hughie: "yes it is cửa kéo đài loan. block austdoor and titadoor")

Every change below was read back from the account or the live site after saving.

| Where | Change | Why |
|---|---|---|
| Werich, campaign negatives | Phrase **austdoor**, **titadoor**, **nhựa**, **nhua** | HTP doesn't sell those brands or plastic doors. The plain and accented forms are both needed because negatives don't match close variants. They are set on Werich only, so SUA-CT can still show for Austdoor repair searches |
| Cửa kéo keywords | **"cửa xếp" paused** | 0 taps in 28 clicks, mostly plastic, glass or partition doors |
| Cửa kéo RSA (adId 831017667504) | "Cửa Kéo Thép, Nhôm, Inox" → **"Cửa Kéo Sắt, Nhôm, Inox"**; "Xưởng Thật Từ 2005" → **"Cửa Kéo Đài Loan Cần Thơ"**, pinned to position 1 beside "Cửa Kéo Cần Thơ", so Google picks one of the two for each search | Buyers say sắt and Đài Loan. Ad strength went from Poor to Average; status Eligible |
| Cửa cuốn RSA (adId 831073402963) | "Gửi Kích Thước, Nhận Giá Zalo" → **"Có Cửa Cuốn Kéo Tay"** | 14 kéo tay clicks met an ad without the words. Status Eligible |
| `/lp/cua-keo-can-tho` | Hero line: "Cửa kéo **Đài Loan** sắt, nhôm, inox làm tại xưởng Bình Thủy…" | The ad's Đài Loan promise now appears on the page |
| `/cua-keo-can-tho` (organic) | Title "Cửa Kéo Cần Thơ — **Đài Loan, Sắt**, Nhôm, Inox" (was "Thép, Nhôm, Inox"). H1 now starts "Cửa Kéo **Đài Loan** Cần Thơ —" | Aims at the Đài Loan searches, where the site isn't on page 1. "Cửa Kéo Cần Thơ" stays first in the title because the page ranks #8 for it |

Website commit `23ff021` on Website-HTP main (Vercel). It passed tsc, next build and 159 e2e tests, including the phone first-screen checks.

**Kept as is:** the cửa kéo RSA descriptions still say "thép" (not asked for). Search partners stay on (Hughie kept it). No new keywords: phrase match already brings in the Đài Loan, sắt and kéo tay variants, and what was missing was the ad and page text.

**Check about 21/12** (with item 7): cửa kéo cost per tap and the share of Đài Loan searches that tap; whether "Cửa Kéo Cần Thơ" is still about #8 and whether `/cua-keo-can-tho` appears for "cửa kéo đài loan cần thơ".

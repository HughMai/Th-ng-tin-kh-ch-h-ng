# HTP's ads and landing pages, scored against Sabri Suby's 9 Google Ads hacks

**Written:** 2026-11-13 · **Owner:** Hughie · **Built by:** Claude Opus 5.5 (agy check returned FALLBACK, so done on the Claude plan)

**Video:** [Watch This Before You Spend Another $1 on Google Ads](https://www.youtube.com/watch?v=PfCjBcYOdHw), Sabri Suby (King Kong), 21 min, uploaded 6/11/2026. Timestamps below are from its chapters. The English captions are auto-generated and in places read like a translation (e.g. "AI reviews" for AI Overviews), so his points are paraphrased, not quoted.

**Checked against:**
- the 14 live `/lp` pages (`74af0b9`, see [`landing-pages.md`](landing-pages.md));
- the RSA and launch CSVs;
- [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md) and the decisions log.

**The Google Ads account itself wasn't opened from here.** Account items are scored as documented, and the ones marked "confirm" need a look in the account.

---

## Score: 2 done, 6 partly, 1 rightly not yet

| # | His hack | Where HTP stands | Score |
|---|---|---|---|
| 1 | AI Overviews eat clicks (0:00) | Not checked; low risk for local buying searches | ◐ |
| 2 | Turn off Google's defaults (1:21) | Done | ✅ |
| 3 | Match type by time vs money; work the search terms (2:59) | Done, and automated | ✅ |
| 4 | Keep the brand out of non-brand campaigns (4:24) | Probably done; confirm | ◐ |
| 5 | Relevance makes clicks cheaper (6:08) | Strong pages; the ad text and FAQ lag | ◐ |
| 6 | Write ads for humans, sell the click (8:58) | Ads are factual; the two-step offer isn't in them; no ad test | ◐ |
| 7 | Take all the space on the results page (11:24) | Every asset type used; callouts aren't proof | ◐ |
| 8 | The diagnostic ladder (14:31) | Most rungs measurable; three gaps | ◐ |
| 9 | Scale on maximum lead value, not a budget (17:34) | Not yet, correctly | ○ |

---

## The nine, one by one

### 1. AI Overviews eat clicks · ◐
**He says:** clicks fall when an AI Overview sits above the ads (he puts it at 15% → 8% CTR). Search your 10 biggest keywords by hand, drop the ones that show an Overview, and move the money to buying searches.

**HTP:**
- The keywords are local and transactional (`cửa cuốn cần thơ`, `sửa cửa cuốn`), the kind least likely to get an Overview.
- CTR was 13.4% on 7–10 Nov, close to his healthy figure.
- Nobody has checked.

**Next:** run the top 10 keywords through Ad Preview and Diagnosis once (`adtest=on`, so no impressions are counted) and note any Overview.

### 2. Turn off Google's defaults · ✅
**He says:** switch off PMax, search partners, display network, broad match, auto-targeting and "presence or interest" locations, and ignore the Google rep's calls.

**HTP** ([runbook](SETUP-RUNBOOK.md) §3a and the 10/11 note):
- Search only, with Search Partners and Display unticked; Presence location targeting.
- AI Max and automatically created assets off; no PMax.
- All broad keywords paused since 10/11.
- Google's recommendations ignored by rule ([conversion plan](conversion-plan-2026-11-11.md) §2).

**Confirm:** auto-apply recommendations is off. The 20 mi radius (instead of the planned 15 km) is still an open item.

### 3. Match type by time vs money, then work the search terms · ✅
**He says:** with more time than money, start on exact match. Every day, move converting search terms to exact and add the rest as negatives.

**HTP:**
- Exact and phrase only.
- The [daily review agent](agent/README.md) reads the search terms every morning and posts:
  - paste-ready negatives (it can add up to 10 a day itself);
  - "add as keyword" for terms that brought a lead.
- That is his routine, automated.

**Next:** when a term brings a lead, add it as exact the same day. The report suggests it, but a person adds it.

### 4. Keep the brand out of non-brand campaigns · ◐
**He says:** non-brand campaigns quietly match brand searches, which looks good but wastes money. Add a negative list of the brand name, abbreviations and misspellings, and exclude existing customers.

**HTP:**
- The C1 import that became `Werich` carried "hưng thành phát" and "hung thanh phat" as phrase negatives.
- No brand campaign is live.
- No customer list is uploaded.

**Next:**
- Confirm both negatives are on `Werich` (two minutes in Shared library / campaign negatives). Add "htp door" and "hungthanhphat".
- Check whether the account qualifies for Customer Match before planning a customer exclusion.

### 5. Relevance makes clicks cheaper · ◐
**He says:**
- Put the keyword in the ad and a variant of it in the page headline, but sell on the first half of the page.
- Scatter keyword variants through the subheadings.
- Build an FAQ from the questions people search (his "scroll to the bottom of the results page"), because it raises relevance and cuts the cost per click.

**What HTP does well:**
- The keyword leads the ads and opens all 14 H1s.
- Offer, proof and guarantees sit above the fold on every page: the ask ends 391–595 px down a 844 px phone screen.
- Every page has 5–8 FAQ.
- These were built on 11–13/11, so this is the strongest part of the setup.

**What lags:**
- **The ads still promise a full price list that the pages stopped showing on 13/11.**
  - The import CSVs carry "Giá Niêm Yết Rõ Từng Mục" and "Bảng Giá Nhôm Kính Tham Khảo" as headlines, and the C2 plan lists the callout "Bảng giá công khai".
  - Since `74af0b9` the `/lp` pages show one "từ" price and gate the rest.
  - The decisions log (13/11) already names this as a risk. By his logic it costs on every click.
- **The H2s carry the keyword only in the closing heading.** The other headings are answers ("3 ĐÚNG…", "3 bước…"), which suits people but gives Google less to match.
- **The FAQ is built from objections** (deposit, materials, lateness), not from what people search.
- **Nhôm kính showed "low Ad Rank" on 10/11** even with no competitor. That was before its `/lp` page existed, so check its Quality Score parts again.

**Next:**
1. Reword the price-list promises in ads, callouts and the "Bảng giá" sitelinks to what the page now does, e.g. "Nhận Bảng Giá Qua Zalo".
2. Add 2–3 FAQ per product from the search-terms report and Google's "Mọi người cũng hỏi" box.
3. After 14 days, read the Quality Score parts in the daily report.

### 6. Write ads for humans and sell the click · ◐
**He says:**
- Most advertisers cram keywords. Write like a tabloid journalist instead: specific, with curiosity.
- Offer a two-step funnel, a free thing in exchange for the click (his example: a divorce lawyer's checklist).
- Sell the click, not the product.
- Run one new variation next to the existing ads and let the numbers decide.

**HTP:**
- Each ad group's RSA is full (15 headlines, 4 descriptions) but factual and keyword-led: "Cửa Cuốn Cần Thơ · Xưởng Cửa Cuốn Từ 2005 · Khảo Sát Miễn Phí".
- The install ads ask no questions; only the repair ad does ("Cửa Cuốn Kẹt? Gọi Bên Em").
- **None of the 76 ad lines mentions Zalo or the 1–2 minute price list.** That is HTP's two-step offer: the pages are built around it and the ads never sell it.
- No ad test is running.

**Next:** this is the first test to run, and it needs no website change ([`landing-pages.md`](landing-pages.md) §7.6 #1 and #2). Add headlines that sell the click, "Nhận Bảng Giá Qua Zalo Trong 1–2 Phút", or the second opinion from the swipe file, and split them against today's ads with Ad variations.

### 7. Take all the space on the results page · ◐
**He says:**
- Use every asset: the call asset, sitelinks and callouts. His trick is sitelinks pointing at sections of one page.
- Write sitelink text as questions that make people click.
- Use callouts as proof ("5,000 customers").

**HTP:**
- A call asset (0913), 4 sitelinks per ad group, callouts, structured snippets, and the location asset (Google profile linked) are all in place.
- Each sitelink lands on its *own* `/lp` page, which beats his anchor trick and is what Google wants.

**Where it falls short:**
- The callouts are features, not proof ("Khảo sát miễn phí", which the [copy rubric](../copy-rubric.md) already calls weak; "Bảng giá công khai", now untrue).
- The sitelink text describes the page instead of raising a question.

**Next:**
- Callouts that are proof and true today: "Làm Cửa Từ 2005", "Cọc 30%, Lắp Xong Mới Trả", "Trễ Hẹn Giảm 1%/Ngày". Not "Xưởng Bình Thủy Từ 2005": the shop moved to Bình Thủy in 2022.
- Leave "500+ Công Trình" out until it's settled.

### 8. The diagnostic ladder · ◐
**He says:** "Google Ads doesn't work" is never the diagnosis; find the rung that breaks.
1. Clicks but no leads: are people staying on the page? If they stay, the offer or the form is the problem. Check the form on a phone.
2. Leads but no sales: record the calls and listen. How fast is each lead called back? Is a salesperson answering, not an admin?
3. Are leads reaching the quote stage? If not, the offer is weaker than the biggest advertisers'. Make it twice as good.

**HTP, rung by rung:**

| Rung | Measurable? | State |
|---|---|---|
| Clicks → time on page | ✅ GA4 per page | Before `/lp`: 36% engaged, 19 s (7–10 Nov). After the rebuild: §6.1 of the registry, due 28/11 |
| Form works on a phone | ✅ | One field, on the first screen of all 14 pages. A Cloudflare "Xác minh bạn là con người" checkbox can appear inside the form card: seen on 1 of 14 loads by an automated browser. Watch form starts against submits. |
| Lead → called back, by whom, how fast | ◐ | Dad answers the ads' number (0913), but the pages' call buttons ring **0963 021 639**: two numbers. Time-to-first-contact isn't logged. Calls aren't recorded (taps only). |
| Lead → quote → job | ◐ | The CRM holds quotes and orders, but nothing ties them to the ad and page yet ([`landing-pages.md`](landing-pages.md) §5) |
| Offer vs the market | ✅ | Compared: [competitor teardown](../competitor-copy-teardown.md) (Vietnam) and the [swipe file](lp-swipe-file-2026-11-13.md) (worldwide) |

**Next:**
- Decide which phone answers ad traffic and put that one number on both the ads and the pages.
- Log the time to first contact on each web lead in the CRM.

### 9. Scale on maximum lead value, not a budget · ○
**He says:** work out revenue per lead from 12 months of books, take off the profit you want, and that's your maximum cost per lead. Then let an automated rule raise the budget 10% a day while results beat it. Check daily.

**HTP:**
- A fixed 5tr₫/month cap (Dad).
- Maximize clicks until 15 or more real leads in 30 days (runbook §7).
- The runbook has the breakeven (one install job ≈ 3,46tr₫ gross profit), but not the close rate of an *ad* lead. Two ad leads so far.

**Next:** once 15+ ad leads have a CRM outcome:

> maximum cost per lead = gross profit per job × close rate × (1 − target margin)

For example, 3,46tr₫ × 25% × 50% ≈ 430.000₫, where 25% is a placeholder until it's measured. Until then his rule has nothing to stand on, so keep the cap.

---

## Where HTP shouldn't follow him

- **"You don't need a budget."** It assumes tracking that already proves what a lead is worth. HTP has two ad leads.
- **"Phrase match if you have more money than time."** HTP has neither to spare: ₫150.000 a day across 4 ad groups. Exact and phrase, with the daily search-term review, is the cheap way.
- **A lead-magnet download as the two-step funnel.** HTP's version already exists (number → catalog and price list on Zalo in 1–2 minutes). The gap is that the ads don't say so. A second freebie would add a step.

---

## This week, in order

1. **Ads stop promising a public price list** (hack 5, 7): one edit to headlines, callouts and the "Bảng giá" sitelinks.
2. **One phone number for ad traffic** (hack 8): Dad's call.
3. **Check the brand negatives on `Werich`** (hack 4).
4. **Start the first ad test** (hack 6): the Zalo price-list angle via Ad variations. Log it in [`landing-pages.md`](landing-pages.md) §7.5 before it starts.

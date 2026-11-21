# Google Ads campaign types, account structure, match types and bidding for a ~100K VND/day local service account (HTP, Cần Thơ): 2025–2026 evidence

Research date 2026-11-07. Labels used below: **[G]** = Google first-party page. **[SNIPPET]** = the fact came from a search-result summary and the page itself was not opened, so verify before quoting. **[OLD]** = source older than 2024. **[US]** = US-market data or practitioner context that may not carry over to Vietnam. Plan references point to `htp/paid-acquisition-plan.md` §3 and `htp/ads/README.md`.

---

## 1. Search vs Performance Max vs Smart campaigns vs AI Max for Search (and 2026 changes): which to run, and when to add PMax?

### Takeaway
Launch a standard **Search** campaign with **AI Max left off**. By late 2026 Google has closed or is closing every "simple" alternative: new Smart campaign creation was blocked from August 2026, call-only ads can no longer be created, and Dynamic Search Ads, automatically created assets and the campaign-level broad match setting are being folded into AI Max. Google positions PMax as a *complement* to keyword Search, not a replacement. Independent practitioners say PMax only makes sense once Search has strong conversion data you can trust.

### Cited Findings
**Smart campaigns / Smart Mode**
- New Smart campaigns can't be created since 3 Aug 2026, according to the Google Ads API feature-deprecation page. Existing Smart campaigns keep serving and can still be edited. — [Relevant Audience, 16 Aug 2026](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/) (a secondary summary of first-party pages)
- Search Engine Land (June 2026): "Google Ads API to stop supporting new Smart Campaign creation". The page returned 403, so this is the headline only. — [Search Engine Land](https://searchengineland.com/google-ads-api-to-stop-supporting-new-smart-campaign-creation-480999). Levy Online gives a different cutoff, 23 Sep 2026. — [Levy Online](https://www.levyonline.com/blog/google-smart-campaigns/) [SNIPPET]. **The two dates conflict and it is unclear whether the block covers the UI or only the API.**
- Google started phasing Smart campaigns out in favour of PMax in 2024. — [Search Engine Land, 2024](https://searchengineland.com/google-phases-out-smart-campaigns-in-favor-of-performance-max-444794)
- New accounts start in Smart Mode. "Switch to Expert Mode" sits at the bottom of the New campaign page, and "Create an account without a campaign" skips campaign creation. — [G] [Google Ads Help 6366720](https://support.google.com/adwords/answer/6366720?hl=en-AU) [SNIPPET]. Some accounts stay stuck in Smart Mode after switching. — [FeedArmy](https://feedarmy.com/kb/how-to-fix-google-ads-stuck-in-smart-mode-even-after-switching-to-expert-mode/) [SNIPPET]

**Retirements that matter for a call-driven local business**
- Call-only ads: "**February 2026**: All options to create a new call-only ad will be removed. **February 2027**: All existing call-only ads will stop receiving impressions." Google says to replace them with responsive search ads (RSAs) plus call assets. — [G] [Google Ads Help 16598240 (3 Oct 2025)](https://support.google.com/google-ads/answer/16598240?hl=en)
- Enhanced CPC (eCPC) "is no longer available for Search and Display campaigns" from the week of 31 March 2025. Campaigns that weren't migrated "are now effectively using Manual CPC". — [G] [Google Ads Help 2464964](https://support.google.com/google-ads/answer/2464964?hl=en)

**AI Max for Search**
- AI Max is a feature suite inside a Search campaign, not a separate campaign type. It has three features: **search term matching**, **text customization** (formerly automatically created assets, ACA) and **final URL expansion**. It left beta in April 2026. Google claims an "average of 7% more conversions or conversion value at a similar CPA/ROAS" with the full suite compared with search term matching alone. That is Google's own figure. — [G] [Google Ads & Commerce blog, 15 Apr 2026, updated 11 Jun 2026](https://blog.google/products/ads-commerce/dsa-upgrade-to-ai-max-2026/)
- Auto-upgrades from September 2026, per the same post:
  - ACA campaigns move to AI Max with search term matching and text customization on.
  - Campaigns using the campaign-level broad match setting move to AI Max with search term matching on.
  - The DSA sunset and auto-upgrade were pushed back to **February 2027** (11 June 2026 update).

  — [G] [Google blog](https://blog.google/products/ads-commerce/dsa-upgrade-to-ai-max-2026/)
- Relevant Audience adds detail:
  - Creating new campaign-level broad match settings or legacy ACA was blocked on 3 Aug 2026.
  - Phase-1 migration ran 1–30 Sep 2026. Migrated broad-match-setting campaigns arrive with text customization off and final URL expansion off.
  - DSA migrates 1–28 Feb 2027.
  - Google Help 13389795 still shows the old DSA date and conflicts with the newer Developer Blog.

  — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)
- AI Max controls:
  - "locations of interest" at ad-group level, available only in AI Max
  - brand controls at campaign and ad-group level
  - URL controls, and the option to remove generated assets
  - Search term matching "can toggle it off in the ad group settings"
  - The search terms report gains headline/URL and "source" columns

  — [G] [How AI Max for Search campaigns works, Help 15910187](https://support.google.com/google-ads/answer/15910187?hl=en); [G] [About AI Max, Help 15910366](https://support.google.com/google-ads/answer/15910366?hl=en)

**Language targeting removed (2026 change)**
- Google Ads Developer Blog (13 Aug 2026), as quoted by Relevant Audience: "For Search and AI Max for Search campaigns, the campaign-level language targeting setting will be removed". The removal happened in late Sep 2026.
  - Matching now uses the language of your ads and landing pages plus Google's understanding of the languages a user reads.
  - When several of your campaigns are eligible for the same query, "an AI based ad group prioritisation step decides between them".

  — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/) (secondary; the Developer Blog itself was not opened)

**Performance Max**
- PMax serves across YouTube, Display, Search, Discover, Gmail and Maps from one campaign. Google says you can "use Performance Max to complement your keyword-based Search campaigns". — [G] [About Performance Max, Help 10724817](https://support.google.com/google-ads/answer/10724817?hl=en)
- "There is no published, Google-backed head-to-head showing that PMax beats Search or the reverse for lead generation." A Search campaign "wins the auction tie-break when an exact-match keyword fits the query". — [FlashCrafter, 2026](https://www.flashcrafter.ai/learn/google-ads/pmax-vs-search-campaigns) [US]
- In the US, Local Services Ads are being consolidated into "Performance Max campaigns with pay-per-lead goals". These show only on Search and Maps, and you pay only for valid leads (FlashCrafter citing Google Help 17213585). — [FlashCrafter](https://www.flashcrafter.ai/learn/google-ads/pmax-vs-search-campaigns) [US]. The plan already notes Local Services Ads are believed unavailable in Vietnam.
- Groove Media (lead gen, 2026):
  - PMax "makes sense when you have strong conversion data".
  - The most common mistake is running it "without the data it needs to learn, or without the controls to stop it wasting budget on brand searches and junk placements".
  - It "often competes with the Search campaign it was meant to complement" and spends on low-intent Display.

  — [Groove Media](https://groovemedia.io/post/performance-max-vs-search-campaigns-lead-gen) [US]
- PMax settings to exclude Search Partners and Display were still labelled "Alpha" as of Oct 2026. — [PPC Land](https://ppc.land/googles-pmax-opt-out-for-display-and-partners-still-in-alpha-after-5-months/) [SNIPPET]

### Inferences
- In Nov 2026 the real choice for HTP is between three options: Search with AI Max off, Search with AI Max on, or PMax. For a first-time advertiser with zero conversion history and a claims register to protect, only **Search with AI Max off** keeps all three of these:
  - control over which queries trigger ads (no search term matching)
  - control over landing pages (no final URL expansion)
  - control over ad text (no text customization)
- PMax at ~100K₫/day (roughly US$4/day; approximate FX) would be split across six surfaces. Display and Partner inventory can't yet be reliably excluded (still alpha). The budget would be too thin to learn from and too blended to measure.
- **When to add PMax:** only when both of these hold:
  - the Search repair campaign has about 30+ primary conversions in a 30-day window that the CRM confirms were real jobs (not just call/Zalo button taps)
  - there is *extra* budget for a separate test, so PMax doesn't take money from Search

  The ~30 figure borrows Google's 30-conversion evaluation guidance for tCPA (§3) and Adalysis's tCPA threshold. No source gives a PMax threshold for Vietnam.
- **AI Max:** revisit only after Search is stable. Test it as an experiment in one campaign, with brand controls and URL exclusions set.
- **Smart campaigns:** not an option any more. If the account-creation wizard pushes a Smart or PMax campaign, switch to Expert Mode and create the account without a campaign.

### Gaps
- Whether a new Search campaign created in the UI in Nov 2026 has AI Max pre-ticked was not found. Check at creation.
- Whether the Smart-campaign creation block covers the UI or only the API, and which date is right (3 Aug vs 23 Sep 2026).
- No Vietnam or Southeast Asia evidence comparing PMax and Search for local services.

---

## 2. How do match types behave in 2025–2026, and is exact + phrase still right for a tiny new account?

### Takeaway
Yes, exact + phrase is still right for HTP's launch. All three match types are now meaning-based:
- **exact** = "same meaning or same intent"
- **phrase** = "includes the meaning"
- **broad** = "related" searches; it is Google's default match type, and Google itself says broad "critically" needs Smart Bidding

The plan starts on Maximize Clicks, which isn't Smart Bidding. Independent 2025–2026 data (Optmyzr, Adalysis) still shows exact as the most efficient match type, phrase as the strongest in lead gen, and broad losing ground in lead gen.

### Cited Findings
- Google's definitions:
  - **Broad:** "Ads may show on searches that are related to your keyword, which can include searches that don't contain the direct meaning of your keywords". It is "the default match type that all your keywords are assigned". It may use "the user's recent search activities", landing-page and asset content, and other keywords in the ad group. "**It's critical to use Smart Bidding with broad match.**"
  - **Phrase:** "searches that include the meaning of your keyword… can be implied".
  - **Exact:** "searches that have the same meaning or same intent as the keyword".

  — [G] [About keyword matching options, Help 7478529](https://support.google.com/google-ads/answer/7478529?hl=en)
- Adalysis (Brad Geddes, 16 Sep 2025), match-type definitions and caveats:
  - Exact: "word order or spelling doesn't matter… with some notable exceptions, such as matching to other brands".
  - Phrase: Google's matching for phrase "is very inconsistent from account to account".
  - Broad: its main benefit is extra signals in automated bidding (e.g., the user's previous search history) that "Google hasn't made… available to any other match types". "Broad match signals for bid purposes aren't used in manual campaigns."

  — [Adalysis](https://adalysis.com/blog/the-complete-match-type-performance-study-the-best-match-types-by-bid-method/) [US]
- Adalysis recommendations by bid method:
  - **Manual CPC because of low volume:** "start with exact match and phrase match"; add broad only if you can't spend the budget.
  - **Max Clicks with a CPA focus:** "start with exact and broad match keywords. If your campaigns consistently have more than 10 conversions per month, you should switch to Max Conversion bidding. For more than 30 conversions per month, switch to Target CPA".
  - **Target CPA:** exact first, then phrase, then broad.
  - **Brand on Target Impression Share:** exact first; "Broad match risks showing your ads for other brands".

  — [Adalysis](https://adalysis.com/blog/the-complete-match-type-performance-study-the-best-match-types-by-bid-method/) [US]
- Optmyzr (Fred Vallaeys, 11 May 2026):
  - Exact match lost about 9.5–10 points of spend share between 2022 and 2026, and broad is now the dominant match type by budget.
  - "Across the board, exact match leads on efficiency."
  - Phrase has the largest share of non-brand spend and "consistently punches above its weight on conversions".
  - In lead gen, phrase "holds the largest share of both spend and conversions", while broad "loses its footing more noticeably in lead gen than in e-commerce".

  — [Optmyzr](https://www.optmyzr.com/blog/google-ads-match-type-performance/) [US]
- Optmyzr's Nov 2024 keyword analysis (992,028 keywords, 15,491 accounts):
  - exact had the highest ROAS (415%) and CTR (21.6%)
  - phrase had the highest conversion rate (9.31%)
  - broad had the highest CPC and CPA

  — [Optmyzr](https://www.optmyzr.com/blog/choose-best-google-ads-keyword-match-type/) [SNIPPET; numbers not checked on the page] [US]
- The campaign-level "broad match keywords" setting no longer exists. Creation was blocked on 3 Aug 2026 and existing campaigns migrated to AI Max in Sept 2026. — [G] [Help 13389795](https://support.google.com/google-ads/answer/13389795?hl=en); [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)
- AI Max search term matching works on top of your keywords, expanding "upon your existing keywords" to "find more relevant and high-performing search queries". It switches on whenever AI Max is turned on. — [G] [Help 15910187](https://support.google.com/google-ads/answer/15910187?hl=en)

### Inferences
- **Exact + phrase is right for the Maximize Clicks phase.**
  - Maximize Clicks bids for clicks, not conversions. Broad would lose the one advantage Google and Adalysis credit it with (Smart Bidding signals) and keep all of its looseness.
  - Google says broad needs Smart Bidding.
  - Adalysis's "exact + broad on Max Clicks" comes from mostly US, English accounts with active search-term pruning. It's a poor fit for a first-time operator working in Vietnamese, where the plan already saw "cửa cuốn" return a spring-roll shop.
- Because exact now means "same meaning", word-order and paraphrase variants are already covered. Several of the 43 keywords are near-duplicates of each other (e.g., `[sửa cửa cuốn]` vs `[sửa cửa cuốn cần thơ]` under Presence-only geo). You can trim the list without losing reach, but confirm with the search terms report after 2–3 weeks.
- Phrase matching is "very inconsistent" (Adalysis). Review the search terms report at least weekly in the first month and feed waste into negatives.
- **Broad match test:** only after a campaign is on Maximize Conversions with about 30 conversions in 30 days, and only as a controlled experiment in one ad group. Turning on AI Max adds broad-like search term matching anyway, so treat "turn on AI Max" and "add broad" as the same decision.

### Gaps
- No independent study on how well Google matches Vietnamese-language queries.
- Not documented: whether queries typed without diacritics (e.g., "sua cua cuon can tho", which is common in Vietnam) count as close variants of accented exact-match keywords. Check the search terms report.

---

## 3. Bidding with near-zero conversion data: Maximize Clicks + CPC cap vs Manual CPC vs Maximize Conversions; minimum volumes, learning periods, resets

### Takeaway
eCPC is gone (March 2025), so the options are Manual CPC, Maximize Clicks with a max CPC cap, Maximize Conversions, or Target CPA. In 2026 Google says two things:
- Target CPA "can start… with no conversion history".
- The "Learning" status lasts at most 7 days and is **not** triggered by budget or target changes.

Practitioners (Adalysis 2025) still advise this path: Maximize Clicks → Maximize Conversions once a campaign passes about 10 conversions/month → Target CPA past 30/month. The plan's sequence fits that evidence. It needs three tweaks: count conversions per campaign per 30 days, account for how bid adjustments behave, and handle the August 2026 change to target-based bidding.

### Cited Findings
- Maximize Clicks "sets your bids to help get as many clicks as possible within your budget" and "doesn't optimize towards impression share". The optional **maximum CPC bid limit** caps bids. "**Bid adjustments apply on top of the maximum CPC bid limit you've set.**" — [G] [Help 6268626](https://support.google.com/google-ads/answer/6268626?hl=en)
- Maximize Conversions "will try to fully spend your average daily budget, so if you're currently spending much less than your budget, Maximize conversions could increase spend significantly". "Your existing bid adjustments aren't used. There is one exception: You can still set device bid adjustments to -100%." — [G] [Help 7381968](https://support.google.com/google-ads/answer/7381968?hl=en)
- Target CPA (Help 6268632):
  - "Advertisers can start using Target CPA with no conversion history, and Target CPA is effective for campaigns of all sizes."
  - The recommended target is "the average CPA from the last 30 days".
  - "For evaluation, we recommend you measure performance for the last 30 days, including at least 30 conversions."
  - Be comfortable spending "up to 2 times your average daily budget".

  — [G] [Help 6268632](https://support.google.com/google-ads/answer/6268632?hl=en)
- Since June 2026, "Maximize conversions with a Target CPA" is labelled simply "Target CPA". Bidding behaviour is unchanged. — [G] [Help 7381968](https://support.google.com/google-ads/answer/7381968?hl=en)
- From **17 Aug 2026**, budget-limited campaigns on tCPA/tROAS "more consistently perform toward your bid target". A campaign that had been beating its target because the budget throttled it can drift up toward the stated target. A Bid Target Adjustment Tool has been available since 6 July 2026. — [G] [Help 6268632](https://support.google.com/google-ads/answer/6268632?hl=en); [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)
- Google rewrote its Smart Bidding learning page in Oct 2026 (now "About Smart Bidding learning"):
  - "Learning" status shows "for up to 7 days", and "your ads continue to run and serve as normal".
  - Triggers: a new or reactivated strategy; a composition change (campaigns, ad groups or keywords added to or removed from the strategy); a significant change of conversion goal.
  - "Updates to budgets, ROI targets, or targeting settings take effect in the next auction, but **never trigger 'Learning' status**." Creative edits don't trigger it either.
  - Best practices: one consistent primary conversion goal; "Ensure daily budgets are sufficient"; "Consolidate ad groups and campaigns where possible to pool conversion data"; avoid several target changes within one conversion cycle.

  — [G] [Help 13020501](https://support.google.com/google-ads/answer/13020501?hl=en); [Search Engine Roundtable](https://www.seroundtable.com/google-ads-updates-smart-bidding-doc-42345.html)
- **Conflict:** practitioner blogs still treat budget changes above 20% (or 30%) as learning resets. — [Dotidot](https://www.dotidot.io/post/google-ads-learning-period-tips-to-avoid-resets) [SNIPPET]; [groas.ai, 2026](https://groas.ai/post/google-ads-learning-phase-2026-duration-resets-protect-roas-cpa) [SNIPPET]. Google's Oct 2026 page contradicts this, at least for the status itself.
- Adalysis thresholds: Max Clicks → Max Conversions above 10 conversions/month → Target CPA above 30/month. — [Adalysis, Sep 2025](https://adalysis.com/blog/the-complete-match-type-performance-study-the-best-match-types-by-bid-method/) [US]
- Google: "slightly lowering your bids in campaigns that are marked 'limited by budget' could potentially help you earn more clicks." — [G] [Help 2375418](https://support.google.com/google-ads/answer/2375418?hl=en)

### Inferences
- **The plan's sequence is supported**: Maximize Clicks with an 8,000₫ cap → Maximize Conversions at 15–20 conversions → tCPA at 30+. Its thresholds sit between Adalysis (10/30) and Google's evaluation guidance (30). Tighten the wording to "**≥15 primary conversions in the last 30 days in that campaign**", not a cumulative account total.
- **Mobile +20% interacts with the cap.**
  - Under Maximize Clicks, adjustments apply on top of the cap, so mobile clicks can cost up to about 9,600₫.
  - Once the campaign moves to Maximize Conversions or tCPA, the +20% is silently ignored.
  - Either drop the adjustment, or treat 9,600₫ as the real mobile cap when judging CPCs.
- **Manual CPC** (without eCPC) is a valid alternative. It gives per-keyword bid control but more work, and no auction-time signals. For a first-timer, Maximize Clicks with a cap is simpler. No study compares the two for Vietnam.
- **Maximize Conversions from day one** is allowed, but the primary conversions would be `call_click` and `form_submit`. With near-zero data the system would optimise toward button taps. Google's own advice ("single, consistent conversion goal") means the primary action must be a real lead. Conversion definition is another researcher's scope; flag it there.
- **Timing:** C1 alone gets roughly 12–20 clicks/day (§4). At an assumed 5–10% conversion rate (not Vietnam-sourced), 15–20 conversions takes about 3–6 weeks, not the "weeks 1–2" the plan implies.
- **When switching to tCPA**, set the target at about the actual 30-day CPA, not an aspirational one. Because of the Aug 2026 change, a loose target lets a budget-limited campaign drift up to it.
- **Learning:** budget changes no longer reset learning, so the "never touch the budget" folklore matters less. Structural changes still trigger up to 7 days of Learning: switching strategy, adding or removing keywords and ad groups, or changing the primary goal. Batch those changes.

### Gaps
- The full text of Google's "Changes to target based bid strategies" page (Help 17061251) was not opened.
- No Vietnam data on conversion rates for door or repair searches, so the threshold timing is an estimate.
- Not confirmed whether Maximize Conversions in Search lets you set any CPC ceiling.

---

## 4. How many campaigns and ad groups can ~3–4M VND/month support? Consolidation vs segmentation; repair-only first?

### Takeaway
At ~100K₫/day the evidence supports **one non-brand Search campaign (repair) with 2–4 tight ad groups**, plus, optionally, a brand campaign that will spend almost nothing. Three things point this way: Google's own "consolidate to pool conversion data" advice, practitioner heuristics of 10–15+ clicks per day per campaign, and the plan's own CPC cap.

The plan's four budgets add up to **210K₫/day ≈ 6.4M₫/month, about double the stated 3–4M₫**. Launching all four would leave C2/C3 with about 6 clicks/day and C4 with about 1. Starting with repair only is better supported.

### Cited Findings
- On a daily budget you won't be charged more than daily budget × 30.4 in a month. — [G] [Google Ads Việt Nam: campaign budget](https://business.google.com/vn/google-ads/campaign-budget/) [SNIPPET]. Daily spend can reach up to 2× the average daily budget. — [G] [Help 6268632](https://support.google.com/google-ads/answer/6268632?hl=en)
- Campaign **total budgets** (a fixed amount over a date range) suit campaigns with set start and end dates, such as Search campaigns. — [G] [Google Ads Việt Nam announcement](https://business.google.com/vn/accelerate/announcements/campaign-total-budgets/) [SNIPPET]; [MediaPost](https://www.mediapost.com/publications/article/412088) [SNIPPET]
- Google: "Consolidate ad groups and campaigns where possible to pool conversion data into larger datasets for optimization"; "Ensure daily budgets are sufficient." — [G] [Help 13020501](https://support.google.com/google-ads/answer/13020501?hl=en)
- Practitioner heuristic: budget for a "bare minimum of 10 clicks per day", or 10–15 clicks/day. — [Buzzsprout podcast transcript](https://www.buzzsprout.com/2295853/16217074/transcript) [SNIPPET]; [Mega Digital budget guide](https://megadigital.ai/en/blog/google-ads-budget) [SNIPPET] [US]
- On small budgets, focus on one product or offer. Too many campaigns, ads and keywords dilute the budget and leave patchy data; consolidate for faster learning. — [Nestscale](https://nestscale.com/blog/google-ads-low-budget.html) [SNIPPET]; [Digital Darts](https://www.digitaldarts.com.au/google-ads-small-budget-shopify) [SNIPPET] [US/AU, ecommerce-leaning]
- Vietnam CPC reference (2019): local-service categories (car wash, phone repair) averaged **10,677đ/click**, and the average suggested bid was 3,325đ/click. — [Brands Vietnam / 3F, 2019](https://www.brandsvietnam.com/congdong/topic/20489-du-lieu-thi-truong-digital-marketing-2019-co-gi-quot-hot-quot) [OLD] [SNIPPET]
- Since late Sept 2026, when several campaigns are eligible for the same query, Google's AI ad-group prioritisation decides which one serves. — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)

### Inferences
- **Budget arithmetic (from the plan's own numbers):**
  - C1 100K + C2 50K + C3 50K + C4 10K = 210K₫/day × 30.4 ≈ **6.38M₫/month**.
  - At the stated 3–4M₫/month (≈100–130K₫/day), **C1 alone uses the whole budget**.
- **Clicks:**
  - With the 8,000₫ cap, 100K₫/day buys at least 12.5 clicks/day, more if the average CPC sits below the cap: about 380+ clicks/month.
  - At an assumed 5–10% lead rate, that's about 19–38 conversions/month, enough for C1 to reach Maximize Conversions in roughly a month.
  - Split four ways, C2 and C3 at 50K would get about 6 clicks/day. New-install buyers also research for 2–8 weeks (the plan's own §3.1 table), so their conversions arrive later. Those campaigns would sit on Maximize Clicks for months and C4 would barely serve.
- **The 8,000₫ cap may be below market.** The only Vietnam figure found (2019) is a 10,677đ average for local services. If C1 shows "limited by bid" or low impression share in week 1, raise the cap rather than adding campaigns. Check Keyword Planner bid ranges in the VND account before launch.
- **Recommended sequence:**
  - **Phase 1:** C1 Sửa chữa only at about 100K₫/day. Optionally add C4 brand as exact-match only with a tiny budget; it spends only when someone searches the brand.
  - **Phase 2:** add a new-install campaign when the budget rises or once C1 is on Maximize Conversions. Cửa cuốn mới + cửa kéo come first because they are 76% of revenue.
  - **Phase 3:** nhôm kính, which is 14% of revenue.
- **Contradiction inside the plan:** §3.2 says "Nhôm kính is revenue line #1 (fb-copy.md)", but the revenue split in the brief puts nhôm kính third at about 14%, behind cửa cuốn (44%) and cửa kéo (32%). Reconcile the data source before giving C3 the same budget as C2.
- **Ad groups:** the README has 12 ad groups across 4 campaigns for 43 keywords, about 3.6 keywords per ad group. For C1 alone, 2–4 ad groups is plenty, e.g.:
  - general repair
  - motor
  - remote / lò xo / bình lưu điện
  - cửa kéo repair

  Each needs its own RSA and landing-page match. More ad groups don't help Maximize Clicks, and they split the thin data.
- **Overlap:** with Google's AI ad-group prioritisation choosing between campaigns, keywords that overlap (e.g., C2 `[cửa cuốn cần thơ]` vs C1 phrase `"thợ sửa cửa cuốn cần thơ"`) are another reason to run fewer campaigns, or to add cross-negatives such as repair verbs ("sửa", "thay", "hỏng", "kẹt") in C2 when it launches.
- **Hard monthly cap:** if the account offers campaign total budgets for Search, a fixed 30-day total (e.g., 3.0M₫) is the simplest way to guarantee the test can't overspend.

### Gaps
- Real 2026 CPCs for the C1 keywords in Cần Thơ are unknown. They need Keyword Planner in a VND account.
- No Vietnam conversion-rate data for door or repair search traffic.
- No 2025–2026 Vietnamese agency guide with concrete small-budget structures was found. Vietnamese searches returned only Google's VN budget pages and 2019 data.

---

## 5. Default settings that waste money, and where each lives in the 2026 UI

### Takeaway
For a Search-only launch, HTP must:
- turn off **Display Network** and **Search Partners**
- set the location option to **"Presence"**
- leave **AI Max** off (that keeps search term matching, text customization and final URL expansion off)
- turn **off every auto-apply recommendation**
- load the account-level negatives

Several of these settings changed in 2025–2026. "Search interest" location targeting is gone, the campaign-level broad match setting is retired, automatically created assets are now "text customization" inside AI Max, and campaign-level **language targeting no longer exists** for Search.

### Cited Findings
- **Location options:**
  - "Presence or Interest" is the "default and recommended option", and "Most campaigns will notice a decrease in impressions when switching away from the default".
  - "Search interest" can no longer be set as a positive target for Search, Display or Shopping, and location exclusions are forced to "Presence". Advertisers can't opt out of this migration.

  — [G] [About advanced location options, Help 1722038](https://support.google.com/google-ads/answer/1722038?hl=en)
- **Auto-apply recommendations:** the setting is account-wide. You can pick bundles ("Maintain your ads" or "Grow your business") or individual types. The queue sits at the bottom of the main "Recommendations" page, opted-in types show in the "Manage" and "History" tabs, and it "can be turned on or off at any time by updating your auto-apply settings". — [G] [Help 10279006](https://support.google.com/google-ads/answer/10279006?hl=en)
- **Text customization** (formerly automatically created assets):
  - It is "a campaign-level setting that is available through AI Max". It generates headlines and descriptions from "your domain, landing page, existing ads, and keywords".
  - "You must opt-in to AI Max to use this feature."
  - Google tells advertisers to "Ensure your website content is accurate, not misleading".

  — [G] [Help 11259373](https://support.google.com/google-ads/answer/11259373?hl=en)
- **Final URL expansion** is an AI Max feature, with URL controls to restrict where traffic is sent. — [G] [Google blog](https://blog.google/products/ads-commerce/dsa-upgrade-to-ai-max-2026/); [G] [Help 15910187](https://support.google.com/google-ads/answer/15910187?hl=en)
- **Search term matching** (the broad-like expansion) "can [be toggled] off in the ad group settings". — [G] [Help 15910187](https://support.google.com/google-ads/answer/15910187?hl=en)
- **Campaign-level broad match setting:** creation was blocked on 3 Aug 2026 and campaigns migrated to AI Max in Sept 2026. — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/); [G] [Help 13389795](https://support.google.com/google-ads/answer/13389795?hl=en)
- **Search Partners:** many accounts leave it on because the option "is quickly selected in campaign settings or simply overlooked", and in 2026 Partners "often underperform" on intent and conversion. — [SEO-Day, 2026](https://www.seo-day.de/news/article/why-you-should-opt-out-of-google-search-partners?lang=en). Search Engine Land published "Google search partners: why opt out" in 2026. — [Search Engine Land](https://searchengineland.com/google-search-partners-why-opt-out-481830) (403; title only)
- Google once tested removing the ability to opt Search campaigns out of Search Partners and Display. — [Search Engine Roundtable](https://www.seroundtable.com/google-ads-setting-search-partners-display-network-34930.html) [OLD, likely pre-2024]
- **Language targeting** for Search campaigns was removed in late Sept 2026. — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)

### Inferences
Settings checklist for HTP's first Search campaign. **Paths marked "verify" were not confirmed on a Google page in this pass.**

| Setting | Default per sources | HTP value at launch | Where it lives (2026) | Why |
|---|---|---|---|---|
| Google Display Network (on a Search campaign) | Plan README and practitioners say on by default (not confirmed on a Google page) | **Off** | Campaign → Settings → Networks (verify) | Display clicks on a 100K₫/day budget take money from high-intent search |
| Google Search Partners | Often left on | **Off** for the first 60–90 days | Campaign → Settings → Networks (verify) | Weaker intent; not measurable at this volume |
| Location option | "Presence or Interest" (Google default and recommendation) | **Presence** | Campaign settings → Locations → Location options | Local service; "interest" adds HCM and out-of-area researchers. This goes against Google's own recommendation, deliberately |
| Language | **Removed** for Search (late Sep 2026) | n/a | — | Write Vietnamese ads and send them to Vietnamese pages |
| AI Max (search term matching, text customization, final URL expansion) | Off unless opted in, or inherited from migrated legacy settings | **Off** | Campaign settings → AI Max. Search term matching can also be toggled per ad group | Keeps control of queries, ad text and landing pages |
| Campaign-level "broad match keywords" setting | Retired | n/a | — | Folded into AI Max |
| Auto-apply recommendations | Default not confirmed | **All off** | Recommendations page → auto-apply settings (Manage/History tabs) | Stops Google adding keywords, broad match or budget-raising changes on its own (exact recommendation names not verified) |
| Account-level negative keywords | Empty | Load on day one | Account settings → "Negative keywords" (§7) | Blocks universal junk queries before the first impression |
| Device bid adjustment | None | Skip the +20%, or treat ~9,600₫ as the real mobile cap | Campaign → Devices | §3: it stacks on the Maximize Clicks cap and is ignored under Maximize Conversions |

- **Why text customization specifically must stay off for HTP:** generated assets are built from the landing page. The README notes the live site still shows "500+ Công Trình Cần Thơ", which the 2026-11-06 fact-check banned from ads. Text customization could put that claim back into the ads automatically.
- **Recommendation prompts:** expect "add keywords" / "use broad match" style recommendations and an AI Max upgrade prompt. Dismiss them during the Maximize Clicks phase. Each structural change also triggers up to 7 days of Learning once Smart Bidding is in use (§3).

### Gaps
- A Google page confirming that Display and Search Partners are on by default for new Search campaigns in Nov 2026 was not found.
- A 2023 claim that Display and Search Partners only spend unspent Search budget was not verified against current docs.
- Exact 2026 UI paths for Networks and the AI Max toggle were not confirmed, and neither was AI Max's default state at campaign creation.

---

## 6. Responsive search ads in 2026: ads per ad group, pinning trade-offs, Ad Strength vs actual performance, minimum assets

### Takeaway
The rules:
- An RSA needs 3–15 headlines and 2–4 descriptions.
- An ad group can have at most **3 enabled RSAs**.
- Ad Strength is a writing aid; Google says it "isn't used to calculate Ad Rank, Quality Score, or auction wins".

Optmyzr's 2026 data (about 20,000 accounts) found that "Average" Ad Strength ads had the best CPA and "Excellent" ads the worst. Partial pinning won, and headlines under 20 characters roughly halved CPA.

The plan's one RSA per ad group, 15 headlines and pinned H1 is well aligned. Two improvements: add more short headlines, and pin 2–3 alternatives to position 1 instead of one.

### Cited Findings
- Each RSA needs a minimum of 3 and up to 15 headlines, and a minimum of 2 and up to 4 descriptions. Headlines are limited to 30 characters, descriptions to 90 and each path field to 15. At least one headline and one description show in any given ad. — [G] [About responsive search ads, Help 7684791](https://support.google.com/google-ads/answer/7684791?hl=en)
- "3 enabled responsive search ads per ad group" — [G] [Account limits, Help 6372658](https://support.google.com/google-ads/answer/6372658?hl=en)
- "The Ad strength rating of an ad doesn't directly influence your ad's serving eligibility." "Ad Strength is a feedback tool for asset diversity and combination testing. It isn't used to calculate Ad Rank, Quality Score, or auction wins." — [G] [About Ad Strength, Help 9921843](https://support.google.com/google-ads/answer/9921843?hl=en)
- Optmyzr 2026 (about 20,000 accounts):
  - "Average" Ad Strength ads: best CPA ($12.43), highest conversion rate (12.65%), most conversions per impression (1.40%).
  - "Excellent" ads: worst CPA ($28.68) and lowest conversion rate (4.97%).
  - "Poor" ads: best ROAS (327.65%).
  - Headlines under 20 characters: CPA $9.35 vs $18.27, CTR 11.77% vs 10.52%, conversion rate 10.39% vs 8.61%.
  - "Accounts with some pinned ads achieve the highest ROAS and lowest CPA."

  — [Optmyzr](https://www.optmyzr.com/blog/google-rsa-performance-study/) [US; ecommerce and lead gen mixed]
- Google's own guidance is to avoid pinning unless text must appear in a fixed position, such as a disclaimer. — [Lebesgue](https://lebesgue.io/google-ads/why-you-shouldnt-pin-headlines-amp-descriptions-in-google-ads) [SNIPPET; secondary citation of Google]
- A small test (two accounts, 30 days) found unpinned RSAs had a CTR of 13.87% vs 8.94% for pinned ones. — [Brawn Media](https://brawnmediany.com/blog/to-pin-headlines-or-not-to-pin-that-is-the-question/) [SNIPPET; tiny sample]
- Call-only ads are replaced by "responsive search ads with call assets". — [G] [Help 16598240](https://support.google.com/google-ads/answer/16598240?hl=en)

### Inferences
- **Plan supported:** 15 headlines plus 4 descriptions per RSA, H1 pinned (partial pinning), and call assets instead of call-only ads. Call-only ads can't be created any more anyway.
- **Pinning:** pin **2–3** location/service headlines to position 1 instead of only one, so Google can still rotate (e.g., "Sửa Cửa Cuốn Cần Thơ" and "Thợ Sửa Cửa Cuốn Cần Thơ"). Leave positions 2–3 unpinned. Ignore the Ad Strength drop this causes.
- **Short headlines:** add or keep several headlines under 20 characters, since that's where Optmyzr saw the CPA gap. Already in the plan:
  - "Gọi 0945 042 345" (16)
  - "Thợ Đến Trong Ngày" (18)
  - "Xưởng Thật 21 Năm" (17)

  "Sửa Cửa Cuốn Cần Thơ" is exactly 20. Many of the other headlines are 20–28 characters.
- **Ads per ad group:** one RSA per ad group is right at 12–20 clicks/day. Two or three would split impressions, and no ad test would reach significance for months. Add a second RSA only once an ad group gets 1,000+ impressions a month (rule of thumb, not sourced).
- Don't chase "Excellent". With Ad Strength not used in the auction and "Average" ads converting best in 2026 data, copy accuracy (the claims register) matters more than the score.

### Gaps
- No Vietnamese-language RSA performance data. Optmyzr's figures are mostly US and English.
- Not explicitly confirmed in sources: whether accented Vietnamese characters count as one character each. Probably yes, since only double-width scripts count as two.

---

## 7. Account-level negative keyword lists (limits), and is a brand-defense campaign worth it when HTP already ranks #1 organically?

### Takeaway
Put universal junk (jobs, DIY, other cities) in the **account-level negative keyword list**: up to 1,000 terms, in Account settings → Negative keywords. Use shared lists or campaign negatives for product-line sculpting.

On brand, Google's own [OLD] 2012 data found only about **50%** of ad clicks are incremental when the advertiser already holds the top organic result. Seer (2025) lists "ranking #1 organically" and "no competitors in Auction Insights" as reasons to test pulling back. Even so, at HTP's scale an **exact-match** brand campaign costs almost nothing and is a reasonable cheap hedge. Verify it with Auction Insights after 2–4 weeks and a pause test.

### Cited Findings
- **Account-level negatives:**
  - A "single account-level list that applies negative keywords across relevant search and shopping inventory in all campaigns". It covers "Search, Performance Max, App, Shopping, Smart, and Local campaigns".
  - It's managed in "Account Settings" under the "Negative keywords" section.

  — [G] [About account-level negative keywords, Help 11396330](https://support.google.com/google-ads/answer/11396330?hl=en). Limit: **1,000 negative keywords per account**. — same page [SNIPPET for the number]
- **Separate limits for shared lists and campaigns** (these don't conflict with the 1,000 above; they're different mechanisms):
  - 20 shared negative keyword lists per account
  - 5,000 keywords per list
  - 10,000 negative keywords per campaign
  - 1,000 for Display and Video campaigns

  — [G] [Account limits, Help 6372658](https://support.google.com/google-ads/answer/6372658?hl=en)
- PMax campaign negative keyword limit raised to 10,000. — [PPC Land](https://ppc.land/google-raises-negative-keywords-limit-to-10-000-for-performance-max-campaigns/) [SNIPPET; title]
- **Brand incrementality:** in a meta-analysis of 390 Search Ads Pause studies, "on average, 50% of the ad clicks that occur with a top rank organic result are incremental". The figure is 100% when there is no organic result, and an earlier study found 89% on average. — [G] [Google Research, 2012](https://research.google/pubs/impact-of-ranking-of-organic-search-results-on-the-incrementality-of-search-ads/) [OLD; the results page has changed a lot since]
- **Seer (June 2025)**, five signals that it's time to test pulling back on brand:
  1. "You're Ranking #1 Organically"
  2. branded spend at 20–30%+ of the paid budget
  3. "Low Competitive Pressure" (check Auction Insights)
  4. efficiency matters more than volume
  5. full-funnel (CRM) visibility

  The bottom line: "test it". — [Seer Interactive](https://www.seerinteractive.com/insights/are-you-cannibalizing-your-own-branded-search) [US]
- For brand keywords, "start with exact match… Broad match risks showing your ads for other brands." — [Adalysis](https://adalysis.com/blog/the-complete-match-type-performance-study-the-best-match-types-by-bid-method/) [US]
- AI Max includes brand controls at campaign and ad-group level (inclusions and exclusions). — [G] [Help 15910187](https://support.google.com/google-ads/answer/15910187?hl=en)
- Brand bidding mainly pays off when competitors bid on your name; small brands have little at stake either way. — [Dotidot](https://www.dotidot.io/post/brand-bidding-google-ads-when-to-bid) [SNIPPET]

### Inferences
- **The plan's 39 negatives fit easily** within the 1,000 account-level cap. Several entries are risky at *account* level, because negatives with no match symbol act as negative broad: any query containing all the terms is blocked. This is standard behaviour but wasn't re-verified in this pass.
  - **"cũ"** blocks high-intent repair queries such as "sửa cửa cuốn cũ" and "thay motor cửa cuốn cũ". Use phrase negatives like "cửa cuốn cũ" + "thanh lý" instead.
  - **"cửa kính lùa"** (sliding glass door) is nhôm kính territory. As an account-level negative it would block future C3 traffic. Move it to the C1/C2 campaign level.
  - **"cửa tự động"** is the same issue if HTP ever sells automatic doors. Make it a campaign-level negative.
  - **"miễn phí"** blocks "kiểm tra miễn phí" style queries, which match the free-inspection offer the plan uses on Meta.
  - Recommended split:
    - **account level:** universal junk (tuyển dụng, việc làm, lương, học nghề, tự làm, cách làm, hướng dẫn, bản vẽ, autocad, revit, file cad, other city names)
    - **shared list or campaign level:** product-line sculpting (cửa gỗ, cửa nhựa, cửa thép chống cháy, cửa tự động, cửa kính lùa)
- **The brand campaign is worth keeping, with changes:**
  - It costs close to nothing because it only spends when someone searches the brand.
  - "Hưng Thành Phát" is a generic, auspicious-sounding business name (an inference, not checked). Phrase match `"hưng thành phát"` will likely catch unrelated companies with the same name.
  - Switch C4 to exact match plus modifier combinations: `[hưng thành phát]`, `[cửa cuốn hưng thành phát]`, `[hưng thành phát cần thơ]`, `[hưng thành phát door]`.
  - Add the brand terms as negatives in C1, so brand searches don't inflate C1's conversion data.
- **Test the plan's reasoning that competitors can bid on HTP's name.** Check Auction Insights on C4 after 2–4 weeks. If no competitor appears and brand clicks are a trivial share of spend, run Seer's test: pause C4 for 2–4 weeks and watch total calls and Zalo messages. Given Google's ~50% incrementality figure at organic #1, expect some of those brand clicks would have reached the site anyway.

### Gaps
- Brand search volume for "hưng thành phát" in Cần Thơ is unknown (Keyword Planner).
- Whether competitors bid on HTP's name will only show in Auction Insights after launch.
- No 2024–2026 incrementality study specific to small local businesses was found. The best first-party figure dates from 2012.
- Negative-keyword match behaviour with Vietnamese diacritics (accented vs unaccented negatives) is not documented in the sources found.

---

## 8. Which parts of the current HTP plan (§3 and the ads/README) does the evidence support or contradict?

### Takeaway
The plan's direction is sound and well supported: Search only, repair first, exact + phrase, Maximize Clicks with a cap leading to Smart Bidding, Presence-only geo, account-level negatives, and RSAs with call assets. Its biggest errors are elsewhere:
- **budget arithmetic:** 4 campaigns cost about 6.4M₫/month against a 3–4M₫ budget
- **a setting that no longer exists:** language
- **missing protections:** Search Partners, auto-apply, AI Max/text customization
- **a few self-defeating negatives**
- **a contradictory revenue claim** that inflates the priority of nhôm kính

### Cited Findings
- The sources for every row below are cited in §1–§7. The main ones:
  - [G] [Help 13020501](https://support.google.com/google-ads/answer/13020501?hl=en) (consolidation; learning)
  - [G] [Help 6268626](https://support.google.com/google-ads/answer/6268626?hl=en) (bid adjustments stack on the Maximize Clicks cap)
  - [G] [Help 7381968](https://support.google.com/google-ads/answer/7381968?hl=en) (bid adjustments ignored under Maximize Conversions)
  - [G] [Help 1722038](https://support.google.com/google-ads/answer/1722038?hl=en) (Presence still available; Search interest removed)
  - [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/) (language targeting removed; campaign broad match retired)
  - [G] [Help 11259373](https://support.google.com/google-ads/answer/11259373?hl=en) (text customization)
  - [Adalysis](https://adalysis.com/blog/the-complete-match-type-performance-study-the-best-match-types-by-bid-method/) (thresholds; match types)
  - [Optmyzr RSA study](https://www.optmyzr.com/blog/google-rsa-performance-study/)
  - [G] [Help 11396330](https://support.google.com/google-ads/answer/11396330?hl=en)

### Inferences
| Plan element | Verdict | Evidence / fix |
|---|---|---|
| Search campaigns only, no PMax/Smart | **Supported** | Smart campaign creation closed (2026). Google calls PMax a complement to Search. Practitioners say PMax needs strong data (§1) |
| Repair first | **Supported** | Fastest conversion loop, so C1 reaches Smart Bidding thresholds soonest (§4) |
| 4 campaigns at once (C1 100K, C2 50K, C3 50K, C4 10K) | **Contradicted** | Totals ~6.4M₫/month, about 2× the stated budget. Splitting starves C2–C4 (~6 and ~1 clicks/day). Launch C1 plus an exact-match C4 only; add new-install later (§4) |
| "Nhôm kính is revenue line #1" | **Contradicted by HTP's own data** | Nhôm kính is ~14% of revenue (3rd). Make it the last campaign added, not equal to C2 (§4) |
| Exact + phrase only; no broad | **Supported** | Google: broad needs Smart Bidding, and Maximize Clicks isn't. Optmyzr 2026: exact most efficient, phrase strong in lead gen (§2) |
| Maximize Clicks with 8,000₫ cap → Maximize Conversions at 15–20 conversions → tCPA at 30+ | **Supported, refine** | Count per campaign per 30 days. Expect 3–6 weeks, not 2. The cap may be below the local market (2019 avg ~10.7K₫), so raise it if "limited by bid". Set tCPA at the actual 30-day CPA because of the Aug 2026 change (§3) |
| Mobile bid +20% | **Partly contradicted** | Under Maximize Clicks it stacks on the cap (~9,600₫ effective); under Maximize Conversions/tCPA it's ignored (§3) |
| Presence-only location option | **Supported** (against Google's default recommendation) | Still selectable; "Search interest" removed in 2025–26 (§5) |
| "Language: Vietnamese" | **Outdated** | Campaign-level language targeting was removed from Search in late Sep 2026. Delete it from the README checklist (§1, §5) |
| "Uncheck Display Network" | **Supported** | Add **Search Partners off**, **auto-apply off** and **AI Max off** (text customization could put banned claims back in) (§5) |
| Account-level negatives on day one | **Supported, fix entries** | Fits the 1,000 cap. Move "cửa kính lùa"/"cửa tự động" to campaign level. Replace "cũ" with phrase negatives. Reconsider "miễn phí" (§7) |
| C4 brand, phrase match, 10K/day | **Partly supported** | Keep it cheap, but use exact plus product/city modifiers. Add brand negatives in C1. Check Auction Insights, then run a pause test (§7) |
| 12 ad groups / 12 RSAs, 15 headlines, pin H1 | **Mostly supported** | Fold C1 into 2–4 ad groups. Keep 1 RSA each. Pin 2–3 position-1 options. Add short (<20 char) headlines. Ignore Ad Strength (§6) |
| Call asset (no call-only ads) | **Supported** | Call-only creation ended Feb 2026; existing ones stop serving Feb 2027 (§1) |
| Weekly checks implied by "be aggressive with exact match early" | **Supported** | Phrase matching is "very inconsistent" (Adalysis), so review search terms weekly in month 1 (§2) |

### Gaps
- The biggest unknown for every recommendation above is HTP's real CPC level in Cần Thơ. Run Keyword Planner in the new VND account before launch, and re-check §4's click maths against it.
- Whether the business will accept a 3–4M₫/month cap or fund the plan's 6.4M₫. If the larger budget is real, a second campaign (new installs: cửa cuốn + cửa kéo) becomes viable at launch.
- The quality of the primary conversion (whether `call_click` reflects real calls) decides when Smart Bidding is safe. That's covered by the conversion-tracking researcher, not here.

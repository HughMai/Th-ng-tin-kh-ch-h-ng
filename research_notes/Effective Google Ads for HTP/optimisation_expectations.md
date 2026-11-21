# Running a tiny local-service Google Ads account after launch: optimisation routine, benchmarks, budget sufficiency, kill/scale rules, failure modes, SEO interplay and speed-to-lead (evidence as of Nov 2026, applied to HTP)

Scope: this file covers post-launch operation only. Campaign structure and bidding setup, Maps/assets/geo, conversion tracking/privacy, and Vietnam billing/legal/click fraud are covered by other researchers. Tags used: **[OLD: year]** = source older than 2024, possibly outdated. **[US]** = US-centric evidence that may not transfer to Cần Thơ. **(via search summary)** = the figure came from a search-engine summary of the page because the page itself could not be fetched (403, paywall or JavaScript-only), so it is lower confidence. USD↔VND comparisons use an *assumed* ~26,000 VND/USD for illustration only; that rate is not sourced, so check the current rate. HTP facts come from the assignment brief and from `C:/Users/mth97/Enki/htp/paid-acquisition-plan.md` (cited as "plan §x") and `C:/Users/mth97/Enki/htp/ads/README.md` (cited as "ads README").

---

## 1. A weekly/monthly routine that fits ~1 hour a week, what not to touch during learning, and how long a new account takes to stabilise

### Takeaway
Google's current documentation says the "Learning" label lasts **at most 7 days** and that **budget, creative and targeting edits never trigger it**. What actually stabilises a tiny account is conversion *volume*: Google says to evaluate over ≥2 weeks or 2 conversion cycles, and over periods with ≥30 conversions. So a 60-minute Monday should mostly go on lead-follow-up reconciliation and the search terms report, and very little on bids. For HTP's C1 at 100K VND/day, the first defensible campaign-level verdict arrives around weeks 4–10, not week 2–3.

### Cited Findings
- "Learning" status "signals recent structural changes to a campaign or bid strategy… you may see a 'Learning' status… for up to 7 days, your ads continue to run and serve as normal"; "Learning status never lasts more than 7 days." — [Google Ads Help: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- Learning is triggered only by structural changes: a **composition change** (campaigns, ad groups or keywords added to or removed from the bid strategy), a **goal change** (conversion goals or actions significantly changed), or a new/portfolio bid strategy. "Changes to budgets, targets, creatives, or targeting settings (such as location or audience) never remove your historical data or trigger 'Learning' status." Budget updates "take effect in the next auction." — [Google Ads Help: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- "Smart Bidding performance typically converges to your new goal within 1 to 2 conversion cycles"; afterwards "evaluate performance over 2 conversion cycles or a 2 week window (whichever is longer) accounting for conversion delay." — [Google Ads Help: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- "Very restrictive settings, such as tight targets, low daily budgets, or narrow targeting, can slow down campaign ramp-up"; "new campaigns or bid strategies lacking historical data may experience temporary performance fluctuations"; "Avoid making multiple target changes within a single conversion cycle unless there is a clear business need." — [Google Ads Help: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- Older and other Google guidance framed calibration as roughly **50 conversion events or 3 conversion cycles**. That framing still appears in Demand Gen help (via search summary), but the current Search Smart Bidding page no longer uses it. — [Google Ads Help: Create a Demand Gen campaign](https://support.google.com/google-ads/answer/13695389?hl=en-GB)
- For Target CPA, "we recommend you measure performance for the last 30 days, including at least 30 conversions"; "measure performance over periods that have at least 30 conversions." — [Google Ads Help: About Target CPA bidding](https://support.google.com/google-ads/answer/6268632?hl=en)
- From **17 Aug 2026**, Google changed how Target CPA/ROAS bid on budget-limited campaigns ("may cause temporary performance and traffic fluctuations"). A Bid Target Adjustment Tool has been available since 6 Jul 2026. — [Google Ads Help: About Target CPA bidding](https://support.google.com/google-ads/answer/6268632?hl=en)
- Spend pacing: Google asks advertisers to be "comfortable spending up to 2 times your average daily budget" on a given day ([Target CPA help](https://support.google.com/google-ads/answer/6268632?hl=en)). The monthly charging limit is "30.4 times your average daily budget" — [Google Ads Help: About average daily budgets](https://support.google.com/google-ads/answer/6385083?hl=en)
- Recommendations: "You might not find any recommendations if your ads recently started running." — [Google Ads Help: About recommendations](https://support.google.com/google-ads/answer/3448398?hl=en)
- Optimization score: "Your account can reach an optimization score of 100% by applying or dismissing all recommendations". "If your campaign is using Maximize Clicks and is reporting conversions, you may see a recommendation to adopt… target CPA." — [Google Ads Help: About optimization score](https://support.google.com/google-ads/answer/9061546?hl=en)
- Recommendations that can be **auto-applied** include "Add broad match keywords", "Add keywords", "Set a bidding strategy target", "Remove redundant keywords", "Remove non-serving keywords" and "Remove conflicting negative keywords". Budget raising is not included. From 26 Jan 2026 "Add responsive search ads" no longer auto-applies. Queued items can be reviewed and dismissed. — [Google Ads Help: About applying recommendations automatically](https://support.google.com/google-ads/answer/10279006?hl=en)
- Practitioner view (undated): keyword recommendations "deserve the most scrutiny". They are often broad-match variants that "increase your reach and spend", and broad match plus Smart Bidding "works best for large accounts with extensive conversion data. Smaller accounts often see wasted spend on tangential searches." Bid/budget recommendations are "usually safe" given sufficient conversion data. Check a positive trend "over at least 14 days" before accepting a budget increase. — [Dotidot: Google Ads Recommendations: What to Accept or Ignore](https://www.dotidot.io/post/google-ads-recommendations-what-to-accept-or-ignore)
- Practitioner view (undated): turn auto-apply off and "check it again next month, because Google has a habit of re-enabling auto-apply settings after account updates" (this is an unverified practitioner claim). Dismiss "Expand your reach with Display Network" and "Create a Performance Max campaign". Automated bidding needs "30 to 50+ per month" conversions. Raise the budget only after confirming current spend converts profitably. "Dismissing a recommendation gives you the exact same score boost as applying it", which is consistent with Google's own page above. — [Verde Media](https://verdemedia.com/blog/google-ads-recommendations-accept-or-ignore)
- The search terms report lists only terms "used by a significant number of people". Low-volume queries "are omitted… to keep with our standards on data privacy" and are grouped into subthemes or "other queries" in search terms insights. — [Google Ads Help: About the search terms report](https://support.google.com/google-ads/answer/2472708?hl=en)
- Google recommends "at least 2 responsive search ads (RSA) with 'Good' or 'Excellent' Ad Strength per ad group". — [Google Ads Help: About Ad Strength](https://support.google.com/google-ads/answer/9921843?hl=en)
- "While you don't want to constantly make changes within your Google Ads account, you do want to make regular optimizations." — [LocaliQ: 2026 Search Advertising Benchmarks](https://localiq.com/blog/search-advertising-benchmarks/)

### Inferences
**Proposed 60-minute Monday routine (HTP, solo operator):**

| Min | Task | Rule of action |
|---|---|---|
| 0–10 | **Lead reconciliation.** Compare the last 7 days of Google Ads conversions with CRM leads and the phone/Zalo log. Every paid lead must show its first-response time and a quote status. | Any paid lead without a response or quote gets fixed **before** any account change. That is HTP's known failure: 5 web leads and 0 quotes in Oct 2026 (brief). |
| 10–25 | **Search terms** (7 days, all campaigns). Add off-intent terms as negatives (jobs, DIY, other cities, other products, the "spring roll" class from plan §3.2). Add real converting terms as exact keywords. Tag SEO candidates (see §6). | Negate on intent, not on spend. An obviously wrong term is negated the first time it appears. |
| 25–35 | **Rolling 28-day numbers per campaign**: spend, *real* leads (plan §5 definition), CPL vs that campaign's own target, "Limited by budget" status, impression share lost to budget/rank. | Apply the gates in §4. Never act on 7-day CPL alone. |
| 35–45 | **Recommendations + auto-apply check.** Dismiss broad match, Display expansion, PMax, tCPA (until §4 thresholds) and budget raises (unless the campaign is profitable *and* budget-limited). Accept fixes such as disapprovals and conflicting negatives, and accept asset suggestions only after reading the text. | Dismissing raises the score as much as applying. The score is not a KPI. |
| 45–50 | **Ads/assets sanity.** Check disapprovals. The call-asset schedule must equal the hours someone actually answers. Prices in ads must equal prices on the page (ads README already flags this). | — |
| 50–60 | **Change log.** Record date, change, reason, and what to check and when. Make at most one material change per campaign per week. | Readability of results beats optimisation speed at this volume. |

**Monthly add-on (first Monday, about +30 min):**
- Compute CAC per campaign from CRM jobs won (plan §5) and reset the targets.
- Export 90 days of search terms, then cluster them and pick **one** page to build or upgrade (§6).
- Do a landing-page physical check: load on a mid-range Android over 4G, then tap call, Zalo and the form, and verify prices.
- Review RSA asset labels and replace clear losers.
- Check Quality Score components as a diagnostic only.
- Re-check the auto-apply settings.
- Reallocate budget between campaigns in steps (§4).

**Don't-touch rules:**
- (a) After switching to Maximise Conversions/tCPA or changing primary conversion actions, make no further strategy, target or goal changes for ≥2 weeks. Google says Learning lasts ≤7 days and evaluation needs ≥2 weeks or 2 conversion cycles.
- (b) Budget and creative edits *are* allowed because they don't trigger Learning, but each one makes the following week's numbers harder to read. Bundle them on Mondays and log them.
- (c) The plan's weeks 1–2 use Maximise Clicks, which is not a conversion-based Smart Bidding strategy, so "learning" is not the constraint then. Data volume is.

**First-90-days expectations for C1 at 100K VND/day.** Ranges assume CPC 3,000–10,000 VND and click→conversion 4–8%, the US door/home-improvement medians from §3. Those rates are unverified for Vietnam, and *platform* conversions overstate *real* leads if `call_click` taps are counted.

| Window | What happens | Cumulative C1 clicks / platform conv. | Decisions allowed |
|---|---|---|---|
| Days 1–3 | First impressions and clicks. Check disapprovals, pacing (a day can spend up to 2×), that the call asset rings, and that test conversions fire. | ~30–100 / 1–8 | Settings errors only |
| Days 4–14 | First negatives and first real leads. | ~140–470 / 6–37 | "100 clicks, 0 conversions" sanity check (§4); negatives |
| Weeks 3–6 | Recommendation to adopt tCPA appears. Plan considers Maximise Conversions. | ~420–1,400 / 17–112 | Keyword-level spend kills (§4). Strategy switch only once ≥15–20 *real* leads exist (≥30 is safer). |
| Weeks 7–13 | C1 likely has ≥30 conversions, which gives the first defensible CPL. tCPA is possible if ≥30 conversions fall in a 30-day window. C2/C3 at 50K/day are still thin. | ~900–3,000 / 35–240 | C1 scale or kill. C2/C3 spend-based kills only. |

- "Stabilised" for HTP means two consecutive 28-day windows with ≥30 real leads, the same CPL band, and no structural changes in between. For C1 that is plausibly month 2–3. For C2/C3 at 50K/day it is plausibly month 4–6+ (§4 maths).

### Gaps
- Google publishes no time-to-stabilise figure for a brand-new account on Maximise Clicks. The 7-day/1–2-cycle guidance is for Smart Bidding.
- No 2025–2026 practitioner study was found quantifying how often Google re-enables auto-apply. That claim stays unverified.
- The ratio of platform conversions (`call_click`, `zalo_click`, `form_submit`) to real leads for HTP is unknown until the first weeks are reconciled.

---

## 2. Quality Score / Ad Rank levers for local service ads, and landing-page factors that lift lead conversion

### Takeaway
Google scores ad/landing-page quality on relevance to the query, on whether the page meets the expectations the ad created, and on ease of navigation. Ad Strength and optimization score are *not* auction inputs. The best-evidenced landing-page factor is load speed (Portent 2022: lead-gen pages loading in 1 s convert 3× better than at 5 s). No rigorous 2025–2026 study isolating click-to-call/messaging buttons, price transparency, reviews or form length for home services was found. For those, HTP's current pages (prices, photos, sticky call/Zalo bar, short forms) rest on plausible practice rather than measured lift.

### Cited Findings
- Quality Score is "a diagnostic tool". It is scored 1–10 at keyword level from three components: **expected CTR**, **ad relevance** ("how closely your ad matches the intent behind a user's search") and **landing page experience** ("how relevant and useful your landing page is to people who click your ad"). Each is rated above/average/below "based on a comparison with other advertisers whose ads showed for the exact same search over the last 90 days." — [Google Ads Help: About Quality Score](https://support.google.com/google-ads/answer/6167118?hl=en)
- Ad Rank is based on six factors. Those captured verbatim here: **your bid**; **the quality of your ads and landing page** ("the usefulness and relevance of your ad and landing page, the expectations users have about your landing page based on the clicked ad creative, ease of landing page navigation, as well as other Search Quality signals"); **Ad Rank thresholds** ("minimum thresholds that an ad must achieve to show"); **competitiveness of the auction**; **context of the search** ("the search terms…, the person's location…, the type of device…, the time of the search…, other ads and search results"). Quality also determines whether an ad is eligible "to appear at all". — [Google Ads Help: About Ad Rank](https://support.google.com/google-ads/answer/1722122?hl=en)
- Ad Strength "isn't used to calculate Ad Rank, Quality Score, or auction wins". Google nonetheless claims "advertisers who improve Ad Strength for their responsive search ads from 'Poor' to 'Excellent' see 15% more conversions on average". This is Google's own data and Google is an interested party. — [Google Ads Help: About Ad Strength](https://support.google.com/google-ads/answer/9921843?hl=en)
- Site speed, lead-generation sites: "A site that loads in 1 second has a conversion rate 3x higher than a site that loads in 5 seconds" and "5x higher than a site that loads in 10 seconds". "At anything above 5-second page load time, you're talking about roughly half the conversion rate of a fast website." 82% of pages measured loaded in ≤5 s. **[OLD: updated Apr 2022] [US]** — [Portent: Site Speed is (Still) Impacting Your Conversion Rate](https://www.portent.com/blog/analytics/research-site-speed-hurting-everyones-revenue.htm)
- Landing-page conversion benchmark: "The median conversion rate across all industries is 6.6%". Nine industries range from 3.8% to 12.3%. This is a cross-industry figure, not home-services specific. — [Unbounce Conversion Benchmark Report](https://unbounce.com/conversion-benchmark-report/)
- Vietnam network and device context: 85.6M internet users (Oct 2025); 137M cellular connections, equal to 134% of the population; 100% of connections are 3G/4G/5G "broadband"; median cellular download speed 152.17 Mbps at end-2025. — [DataReportal: Digital 2026 Vietnam](https://datareportal.com/reports/digital-2026-vietnam)
- Zalo is Vietnam's default messaging channel. VNG reported 79.2M monthly active users in Q3 2025, about 2.1B messages/day (via search summary) — [The Investor](https://theinvestor.vn/vietnams-tech-unicorn-vng-books-30-profit-surge-in-q3-on-strong-gaming-business-d17497.html). Coverage of full-year 2025 gives 79.6M MAU (via search summary) — [Tuoi Tre News](https://news.tuoitre.vn/vietnams-80-million-user-messaging-giant-zalo-puts-spotlight-on-parent-vngs-business-103251229150347905.htm). Wikipedia gives ~83.1M for Q1 2026, which is unverified — [Wikipedia: Zalo](https://en.wikipedia.org/wiki/Zalo)
- LocaliQ advice for home services: "Mix in some long-tail key phrases that are hyper-relevant to what you sell, and don't forget to include negative keywords." — [LocaliQ: Home Services Search Advertising Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/)

### Inferences
**Levers ranked for HTP:**
1. **Message match is the main lever.** Google explicitly scores "the expectations users have about your landing page based on the clicked ad creative". Every ad promise (*từ 300.000đ*, *thợ đến trong ngày*, *sửa xong mới thanh toán*, *không phí đi lại*) must be visible above the fold on mobile on the page that ad lands on. Fault-specific ad groups (motor, remote, lò xo, kẹt ray) should land on, or anchor-link to, the matching fault section.
2. **Expected CTR:** specific price, location (Bình Thủy · Ninh Kiều), same-day service, and the 5.0★ via the location asset (plan §3.5). Exact/phrase-only matching keeps CTR high because the ads show only on close queries.
3. **Speed:** with Vietnamese mobile networks at about 152 Mbps median, a slow page is a page-weight problem (uncompressed project photos, chat widgets, tag scripts), not a network problem. Aim for ~1–2 s on a mid-range Android, the steep part of Portent's curve.
4. **Call/Zalo bar:** right for Vietnam, since Zalo reaches roughly 80M users. The issue is measurement, not prominence: taps (`call_click`/`zalo_click`) are not leads. Reconcile them weekly against real calls and threads.
5. **Forms:** keep name, phone and the problem, with an optional photo. No current evidence quantifies the field-count effect for this market (see Gaps).
6. **Proof** (real project photos, workshop since 2005, 5.0★) is plausible and already in place. Its lift is unmeasured.

**Other points:**
- **Don't chase Ad Strength "Excellent" or optimization score for their own sake.** Neither is an auction factor. Note the ads README loads 12 RSAs across 12 ad groups, which is 1 RSA per ad group, while Google recommends ≥2 per ad group. At HTP's volume a second RSA splits thin impressions, so this is a low-priority divergence, not a defect.
- **QS check monthly:** act only on a component rated "Below average". Ad relevance points to ad-group/keyword fit. LP experience points to the page and message match. Expected CTR points to headlines and assets.

### Gaps
- No 2025–2026 controlled evidence was found on lead-conversion lift from (a) sticky click-to-call bars, (b) messaging (Zalo/WhatsApp) buttons, (c) published prices, (d) reviews/badges, or (e) form length for home services. BrightLocal's review survey and Think with Google's mobile-speed page could not be fetched (no usable content returned). The widely quoted "53% of mobile visits abandon after 3 s" (Google, 2016–17) was **not verified** here and is old.
- Unbounce's industry-level figure for home improvement was not captured.

---

## 3. Benchmarks (CTR, CPC, CVR, CPL) for home services/home improvement, and how to translate them to Vietnam

### Takeaway
The latest LocaliQ/WordStream data (2026 edition, US, medians) puts **Home & Home Improvement at CTR 6.47%, CPC $8.33, CVR 8.05%, CPL $90.92**. The 2025 home-services sub-benchmarks show **Doors & Windows Sales at CVR 4.41% and CPL $200.34**, versus **Garages at CVR 5.66% and CPL $81.45**. Only the *ratios* (CTR, CVR, the relative cost of install vs repair) can loosely transfer to Cần Thơ. Dollar CPC/CPL figures are 1–2 orders of magnitude off HTP's 8,000 VND (~$0.30) cap and should not be used as targets. No reliable 2025–2026 Vietnam CPC/CPL benchmark was found.

### Cited Findings
- LocaliQ's 2026 search benchmarks are built "in partnership with WordStream by LocaliQ" from customer campaigns on Google Ads and Microsoft Ads. All-industry 2026 averages: **CPC $5.42**, **CTR 6.64%**, **CVR 8.18%**, **CPL $66.69**. — [LocaliQ: 2026 Search Advertising Benchmarks](https://localiq.com/blog/search-advertising-benchmarks/)
- **Home & Home Improvement (2026): CPC $8.33 · CTR 6.47% · CVR 8.05% · CPL $90.92.** **[US]** — [LocaliQ: 2026 Search Advertising Benchmarks](https://localiq.com/blog/search-advertising-benchmarks/)
- LocaliQ home-services 2025 report: "a sample of 3,211 US-based search advertising campaigns from home services businesses running between April 1, 2024, and March 21, 2025… 'Averages' are technically median figures… All currency values are posted in USD." **[US]** — [LocaliQ: Home Services Search Advertising Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/)
- Sub-categories closest to HTP (2025): **Doors & Windows Sales: CTR 5.52%, CPC $8.76, CVR 4.41%, CPL $200.34. Garages: CTR 7.25%, CPC $5.75, CVR 5.66%, CPL $81.45.** Handyman Services: CTR 6.51%, CPC $7.10, CVR 13.45%, CPL $54.05. Construction & Contractors (General): CTR 6.48%, CPC $5.31, CVR 2.61%, CPL $165.67. Doors & Windows Sales has among the lowest CVRs and the second-highest CPL of all home-services sub-categories. — [LocaliQ: Home Services Search Advertising Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/)
- Trend: "Cost per click (CPC) increased for 75% of home services businesses." Pools & Spas and Doors & Windows Sales saw CPC increases "over 46%". CTR rose for 88% of home-services businesses, by 13.95% on average year on year. — [LocaliQ: Home Services Search Advertising Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/)
- LocaliQ's own caveat: "the real test is how you perform against your previous results." — [LocaliQ: Home Services Search Advertising Benchmarks](https://localiq.com/blog/home-services-search-advertising-benchmarks/)
- Conflict to flag: secondary blogs label "$90.92 CPL / $7.85 CPC" as the 2025 *home-services overall* figure, and cite a 2025 all-industry CPL of $70.11 (via search summary) — [WordStream benchmarks page](https://www.wordstream.com/resources/google-ads-industry-benchmarks) (403 when fetched). The identical $90.92 appears on LocaliQ's 2026 page as the Home & Home Improvement median, so the secondary blogs may have mislabelled it. Use the LocaliQ pages directly.
- Landing-page median conversion rate across industries is 6.6% (Unbounce). This is a cross-check on the 4–8% search CVR band, not a like-for-like metric. — [Unbounce Conversion Benchmark Report](https://unbounce.com/conversion-benchmark-report/)
- Vietnam: the only public CPC figures found are very old. A 2016 article put average Vietnamese CPC at about 1,000 VND, and a cited 2015 ranking put Vietnam at $0.03 vs Singapore $0.30 and Australia $0.48 (via search summary). **[OLD: 2015–16]** — [Brandsvietnam](https://www.brandsvietnam.com/10387-Gia-quang-cao-truc-tuyen-o-Viet-Nam-gan-nhu-thap-nhat-the-gioi)
- Statista's Vietnam search-advertising outlook exists but its values are paywalled (masked in the fetched page). — [Statista: Search Advertising – Vietnam](https://www.statista.com/outlook/amo/advertising/search-advertising/vietnam)

### Inferences
**How to translate:**
- **Currency metrics don't transfer.** The US Home & Home Improvement CPC of $8.33 is about 216,000 VND at the assumed rate, roughly 27× HTP's 8,000 VND cap. A US CPL of $90.92 (≈2.4M VND) would be a nonsensical target for a 300K–4M VND repair. Set CPL targets from HTP's own margins (§4).
- **Ratio metrics transfer loosely**, as sanity bands only. Language, device mix, the Zalo-first contact habit and *what counts as a conversion* all differ.
  - CTR on exact/phrase local service keywords: about 5.5–7.5% (US door/garage medians).
  - Click→real-lead rate: about 4–6% for door installs/garages, up to ~8% for home improvement overall.
- **Relative shape transfers best.** US data says door/window *sales* convert worse (4.41%) and cost ~2.5× more per lead ($200.34 vs $81.45) than garage-door services. Expect HTP's C2/C3 (installs, research intent) to show lower CVR and higher CPL than C1 (repair, urgent intent). That supports the plan's repair-first priority (plan §3.1) *and* argues for separate CPL targets per campaign type.
- **Practical "good" bands for HTP's first 90 days**, each to be replaced by HTP's own 28-day baseline as soon as it exists:

| Metric | Concern if | Roughly fine if |
|---|---|---|
| CTR | < 3% | ≥ 5% |
| Click→real lead | < 2% after ≥150 clicks | ≥ 4% |
| CPL | above the campaign's own target (§4) | — |
| First response | > 15 min in hours | ≤ 5 min |

- **Self-baselining** (LocaliQ's own advice) matters more than any external benchmark because the Vietnamese auction is far thinner.

### Gaps
- No reliable 2025–2026 Google Ads CPC, CTR, CVR or CPL benchmark for Vietnam or Southeast Asian home services was found. Statista is paywalled and Vietnamese agency pages found only gave 2015–16 data. Use Keyword Planner bid ranges for Cần Thơ, then 2–4 weeks of actual data.
- The WordStream benchmark page and the Search Engine Land coverage returned HTTP 403, so the 2026 report's data window and sample size could not be confirmed from the primary page.

---

## 4. Budget sufficiency: can ~100K VND/day learn anything, how much data a decision needs, and practitioners' kill/scale rules

### Takeaway
At 100K VND/day and CPC 3,000–10,000 VND, C1 buys **300–1,000 clicks/month**. That is enough to reach **~12–80 platform conversions/month** at 4–8% CVR, so C1 *can* learn within 1–2 months. **7-day CPL rules are statistically fragile at this volume**: when expected conversions are under ~8/week, a campaign that is exactly on target gets "paused" 10–37% of the time by chance. Practitioners gate keyword kills on **spend ≥2–3× target CPA with zero conversions**, and Google evaluates on **≥30 conversions**. Splitting the budget across C2/C3 at 50K/day starves them: 30 conversions would take months.

### Cited Findings
- Google: "measure performance over periods that have at least 30 conversions" (Target CPA). — [Google Ads Help: About Target CPA bidding](https://support.google.com/google-ads/answer/6268632?hl=en)
- Google: "low daily budgets… can slow down campaign ramp-up". Budget changes "take effect immediately and allow campaigns to scale without triggering 'Learning' status." — [Google Ads Help: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- Optmyzr: "For direct-response campaigns, a keyword that spends 2–3x your target CPA without converting should be flagged for review." "For higher-ticket products or long sales cycles, you can stretch the threshold to 4–5x CPA." "The 'right' threshold depends on factors like target CPA, product price point, and campaign goals". It advises to "diagnose before you pause". — [Optmyzr: Google Ads Keywords Not Converting?](https://www.optmyzr.com/blog/google-ads-keywords-not-converting/)
- Opteo's pause-keyword check requires a non-converting keyword to have spent 3× the CPA target (via search summary) — [Opteo docs: Pause Keyword](https://opteo.com/docs/en/articles/11769301-pause-keyword). AdGradr uses ≥2× CPA with zero conversions as the point "past which random variation alone does not explain the absence of conversions" (via search summary) — [AdGradr: Spend Without Conversions](https://adgradr-docs.pages.dev/google/core/wasted-spend/)
- Counterpoint: Metric Theory argues for optimising "bad" ad groups rather than reflexively pausing them (via search summary). — [Metric Theory](https://metrictheory.com/?p=5202)
- Automated bidding needs "30 to 50+ per month" conversions. "Switching to automated bidding on a campaign that gets 5 conversions a month gives the algorithm almost nothing to learn from." — [Verde Media](https://verdemedia.com/blog/google-ads-recommendations-accept-or-ignore)
- Before accepting a budget increase, "check whether the campaign has a positive… trend over at least 14 days." — [Dotidot](https://www.dotidot.io/post/google-ads-recommendations-what-to-accept-or-ignore)
- Daily spend can reach 2× the average daily budget, within a monthly cap of 30.4× the daily budget. — [Target CPA help](https://support.google.com/google-ads/answer/6268632?hl=en); [About average daily budgets](https://support.google.com/google-ads/answer/6385083?hl=en)

### Inferences
All maths below was computed for this note (Poisson/binomial). The CVRs are the §3 US medians, used as assumptions.

**Volume at 100K VND/day (C1 alone):**

| Avg CPC | Clicks/day | Clicks/month | Conv/month @4% | @8% |
|---|---|---|---|---|
| 3,000 VND | 33 | 1,000 | 40 | 80 |
| 5,000 VND | 20 | 600 | 24 | 48 |
| 8,000 VND (cap) | 12.5 | 375 | 15 | 30 |
| 10,000 VND | 10 | 300 | 12 | 24 |

- C2 or C3 at 50K/day at ~8,000 VND gives about 190 clicks/month, or ~8 conversions/month at 4.4% (the Doors & Windows median). Reaching 30 conversions would take **about 4 months per campaign**.

**"Zero conversions after 100 clicks":**

| True CVR | Chance of 0 conversions in 100 clicks |
|---|---|
| 1% | 36.6% |
| 2% | 13.3% |
| 3% | 4.8% |
| 5% | 0.6% |
| 8% | ≈0% |

- Clicks needed before a zero result is <5% likely: 149 clicks at 2% CVR, 99 at 3%, 59 at 5%, 36 at 8%.

**Weekly vs 4-weekly CPL rules** (C1 spend 700K VND/week vs 2.8M VND/4 weeks):
- "False pause" = the observed CPL exceeds 2× target although the true CPL equals target.
- "False scale" = the observed CPL is at or below target although the true CPL is 2× target.

| Target CPL | Expected conv/week | 7-day false pause | 7-day false scale | 28-day false pause | 28-day false scale |
|---|---|---|---|---|---|
| 90,000 VND | 7.8 | 4.9% | 4.5% | 0.1% | ~0% |
| 180,000 VND | 3.9 | 10.0% | 13.3% | 1.3% | 0.6% |
| 300,000 VND | 2.3 | 32.3% | 11.3% | 4.5% | 2.1% |
| 700,000 VND | 1.0 | 36.8% | 39.3% | 9.2% | 14.3% |

**Uncertainty of a CPL measured on N conversions** (95% Poisson interval): with N=5 the true CPL could be 0.43–3.10× the observed; N=10 gives 0.54–2.09×; N=15 gives 0.61–1.79×; N=30 gives 0.70–1.48×; N=50 gives 0.76–1.35×. This is why Google's "≥30 conversions" is a sensible bar for a *firm* verdict, and ~10 is the minimum for a *directional* one.

**HTP's target CPL is the bigger problem.** Breakeven CPL = gross profit per job × lead→job rate.

| Case | Inputs | Breakeven CPL | 2×-payback target |
|---|---|---|---|
| Plan placeholder | 900K ticket × 50% × 40% | 180K | 90K |
| Higher-ticket repair | 2M × 50% × 40% | 400K | 200K |
| Install | 16.8M avg order × 20.6% margin ≈ 3.46M GP/job; × 25% close | ≈865K | ≈433K |
| Install, lower close | same GP/job; × 15% close | ≈519K | ≈260K |

- A single ≤90K target would "kill" install campaigns that are profitable at 3–5× that CPL. **C1 and C2/C3 need separate targets.** All inputs except the average order and margin are placeholders that the CRM must confirm.

**Recommended gates for HTP**, replacing the 7-day rules for Google:
- **A. Tracking sanity:** ≥100 clicks and 0 conversions → test tracking first (submit the form, tap call/Zalo, check conversion status). Then check search terms and the phone log. The rule is sound at expected CVR ≥3%.
- **B. Keyword/ad-group kill:** spend ≥3× the campaign's target CPL with 0 real leads → pause or rework. Use 3× while tracking is new, 2× once it's proven, and 4–5× for install keywords (Optmyzr's high-ticket band). For C1 at a 90–200K target this is only 270–600K VND, i.e. 3–6 days of budget, so it is cheap and fast.
- **C. Campaign verdict:** use rolling 28 days only. ≥10 real leads gives a directional read; ≥30 gives a firm one.
- **D. Scale:** all of the following must hold, with steps ≥2 weeks apart: rolling-28-day CPL ≤ target with ≥10 leads; *and* the campaign is "Limited by budget" or losing impression share to budget, since otherwise a bigger budget won't spend; *and* the speed-to-lead SLA was met (§7). Then +20–30%.
- **E. Campaign pause:** rolling-28-day CPL >2× target with ≥10 leads, or spend ≥5× target with <2 leads.
- **F. Budget concentration:** run C1 (+ the tiny C4 brand campaign) alone until C1 has ~30 real leads. Add C3/C2 afterwards, judged only by gates B and E until they accumulate leads.

**Testing feasibility at this volume** (two-proportion test, 95%/80% power):
- Detecting a CTR lift from 6% to 8% needs about 2,550 impressions per variant. That is **feasible**.
- Detecting a landing-page CVR lift from 4% to 6% needs about 1,860 clicks per variant. That is about **6 months of C1 traffic, so infeasible**.
- So test headlines/assets on CTR, and change landing pages only for large, obvious fixes, without expecting statistical proof.

### Gaps
- No primary or practitioner source was fetched for the commonly repeated "change budgets by ≤20–30% at a time" rule for Google Search. Google's current documentation says budget changes don't trigger Learning, so the residual rationale is risk control and readable comparisons, not algorithm resets.
- No Adalysis/Brad Geddes ad-testing thresholds were retrieved.
- The real CVR in Cần Thơ is unknown. All volume maths uses US medians.

---

## 5. Common failure modes of first-time small-business accounts, with a prevention for each

### Takeaway
The most expensive first-timer failures are operational, not algorithmic: leads not followed up, accepting Google's growth recommendations, optimising on noise, switching to Smart Bidding on micro-conversions, and spreading a tiny budget across many campaigns. HTP already has evidence of the first one (Oct 2026: 5 web leads, 0 quotes). Community postmortems (Reddit r/PPC) could not be retrieved, so this list relies on Google documentation, practitioner write-ups and statistics.

### Cited Findings
- HTP's own record: in Oct 2026 the CRM held 5 website leads with zero quotes sent (assignment brief).
- Lead value decays quickly. Thumbtack: pros responding within 30 min are 25% more likely to be hired than those responding within 3 h (via search summary) — [Thumbtack: 3 takeaways from the 2025 Pro Summit](https://www.thumbtack.com/guide/content/3-takeaways-from-the-2025-pro-summit). MIT/InsideSales: a "21-fold decrease in the odds of qualifying" from 5 to 30 min **[OLD: 2007] [US]** — [Lead Response Management Study](https://www.leadresponsemanagement.org/lrm_study)
- Depending on match options, search terms "might be different from your keyword list". — [Google Ads Help: About the search terms report](https://support.google.com/google-ads/answer/2472708?hl=en)
- Auto-apply can add broad-match keywords and set bid targets — [Google Ads Help: auto-apply](https://support.google.com/google-ads/answer/10279006?hl=en). Smaller accounts "often see wasted spend on tangential searches" from broad-match recommendations — [Dotidot](https://www.dotidot.io/post/google-ads-recommendations-what-to-accept-or-ignore). Display expansion "is going to flood your account with cheap, low-intent impressions" — [Verde Media](https://verdemedia.com/blog/google-ads-recommendations-accept-or-ignore)
- Google recommends tCPA as soon as a Maximize Clicks campaign reports conversions — [Google Ads Help: optimization score](https://support.google.com/google-ads/answer/9061546?hl=en). Practitioners want 30–50+ conversions/month first — [Verde Media](https://verdemedia.com/blog/google-ads-recommendations-accept-or-ignore)
- Low daily budgets slow ramp-up — [Google Ads Help: Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- A day's spend can reach 2× budget — [Target CPA help](https://support.google.com/google-ads/answer/6268632?hl=en)
- Low-volume search terms are hidden — [search terms report help](https://support.google.com/google-ads/answer/2472708?hl=en)
- Optimization score reaches 100% by dismissing everything ([Google](https://support.google.com/google-ads/answer/9061546?hl=en)). Ad Strength is not an auction factor ([Google](https://support.google.com/google-ads/answer/9921843?hl=en)). Quality Score is "a diagnostic tool" ([Google](https://support.google.com/google-ads/answer/6167118?hl=en)).
- Ads must clear "minimum thresholds… to show" — [Google Ads Help: About Ad Rank](https://support.google.com/google-ads/answer/1722122?hl=en)
- "Diagnose before you pause" — [Optmyzr](https://www.optmyzr.com/blog/google-ads-keywords-not-converting/)

### Inferences
| # | Failure mode | Prevention for HTP |
|---|---|---|
| 1 | **Paid leads not followed up** (already happening) | Speed-to-lead SLA and alerts (§7). The Monday routine starts with lead reconciliation. No budget increase until the SLA holds for 4 straight weeks. |
| 2 | **Paying for off-intent searches** ("cửa cuốn" → spring rolls, jobs, DIY, other cities) | Exact/phrase only (plan §8). Account-level negatives on day 1 (already built). Weekly search-terms pass. |
| 3 | **Accepting Google's growth recommendations / auto-apply** (broad match, Display, PMax, early tCPA, budget raises) | Auto-apply off, re-checked monthly. Dismiss by default and accept only fixes. Ignore the score. |
| 4 | **Optimising on noise** (7-day CPL on 1–4 conversions; daily tinkering) | Rolling-28-day verdicts, conversion-count gates (§4), one change per campaign per week, change log. |
| 5 | **Smart Bidding too early or on micro-conversions** (`call_click` taps, not calls) | Switch only at ≥15–20 *real* leads (≥30 preferred). Make sure the primary conversions are real-lead events (tracking researcher to confirm the definitions). |
| 6 | **Budget spread too thin** (C1–C4 = 210K/day split four ways) | Concentrate on C1 first; add campaigns only when C1 has a verdict (§4 gate F). |
| 7 | **Spend surprises** (a 200K day on a 100K budget) | Expect it. Judge spend monthly against the 30.4× cap, not daily. |
| 8 | **Max CPC cap too low → ads rarely show** (8,000 VND is unverified for Cần Thơ) | Check impression share lost to rank in week 1–2. If high and CTR is good, raise the cap in steps. |
| 9 | **Treating diagnostics as KPIs** (optimization score, Ad Strength, QS) | KPIs are real leads, CPL vs own target, CAC from CRM, and response time. |
| 10 | **Pausing too fast, or never** | Spend-based gate B plus diagnosis (search terms, page, phone log) before pausing. |
| 11 | **Ad/page mismatch** (ad price ≠ page price; ad claims not on the page) | Monthly check. The ads README already ties ad prices to the live FAQ. |
| 12 | **Ads running when nobody answers** (07:00–08:00 and 17:30–19:00 shoulders) | Ad schedule and call-asset schedule only cover hours when someone picks up within minutes. Otherwise trim to 08:00–17:30. |
| 13 | **Expecting ads to fix organic/Maps rank** | Not how Google works (§6). Keep the sign/GBP track separate (plan §6). |

### Gaps
- **Reddit r/PPC could not be accessed.** Direct JSON and RSS fetches returned HTTP 403 "Blocked", and the web-search tool cannot index reddit.com. Google Ads Community threads and Vietnamese Facebook groups/forums were not reached either. No 2025–2026 community postmortems are included.
- Agency claims circulating in search results, such as "small businesses waste ~25% of PPC budget" (attributed to WordStream) or "30–60% of SMB spend goes to irrelevant queries", could not be traced to primary data. They are excluded as unverified.

---

## 6. The ads→SEO flywheel, and whether running Google Ads affects organic or Maps rankings

### Takeaway
Google states plainly that advertising buys no organic placement ("no one can buy better placement in organic Search results") and that "there's no way to request or pay for a better local ranking". The plan's "separate systems" position is correct. The flywheel is **informational**: the search terms report shows which phrases Cần Thơ customers use and which ones convert. That evidence can steer SEO page-building, but Google hides low-volume terms, so a tiny account will see fewer qualifying terms than the plan's "3+ times and converts" rule assumes.

### Cited Findings
- "Because we only sell ad space, no one can buy better placement in organic Search results. Advertisers are also not given special advantages or ranking boosts, in keeping with our 'Honest Results' policy." — [Google: How Search Works – Ads on Search](https://www.google.com/search/howsearchworks/our-approach/ads-on-search/)
- "There's no way to request or pay for a better local ranking on Google." "Local results are mainly based on relevance, distance, and popularity" (current wording). — [Google Business Profile Help: Tips to improve your local ranking](https://support.google.com/business/answer/7091?hl=en)
- Google's "Search Ads Pause Studies" (400+ paused accounts) found that "on average, the incremental ad clicks percentage across verticals is 89%". In other words, 89% of ad-driven visits were not replaced by organic clicks when ads were paused. This is Google-run research, so the source is interested. **[OLD: 2011] [US]** — [Google Research: Incremental Clicks Impact of Search Advertising](https://research.google/pubs/incremental-clicks-impact-of-search-advertising/)
- The search terms report shows terms "used by a significant number of people". Low-volume queries are omitted for privacy and aggregated into subthemes or "other queries". — [Google Ads Help: About the search terms report](https://support.google.com/google-ads/answer/2472708?hl=en)
- Practitioner: because most organic keyword data in Google Analytics shows as "(not provided)", paid search-term data can fill the gap. That includes which ad copy works for a term, which can inform page titles and meta descriptions (via search summary; undated). — [Screaming Frog: Leveraging Paid Data for SEO Insights](https://www.screamingfrog.co.uk/leveraging-paid-data-for-seo-insights/)
- Vendor: converting transactional search terms show "where to build or upgrade money pages", and can be clustered into content briefs (via search summary; vendor with a commercial interest). — [Ranked.ai](https://www.ranked.ai/blog/post/turn-ppc-search-term-reports-into-an-seo-content-and-landing-page-roadmap)
- Search-term data is incomplete and should be tracked separately from full performance data (via search summary). **[OLD: 2020]** — [Search Engine Journal](https://www.searchenginejournal.com/manage-ppc-campaigns-without-complete-search-terms-data/383368/)

### Inferences
- **Plan §8 ("Expect ads to lift organic rank → don't") is supported** by Google's own statements for both web results and local/Maps ranking. The Maps ad via the location asset (plan §3.5) is a *paid* placement and does not move the organic map-pack, so the sign/GBP-name track (plan §6) remains the only organic Maps lever.
- **Possible indirect effects are speculative, not evidenced.** More paid jobs could mean more Google reviews, and "popularity" is a stated local-ranking factor. No study was found showing that ads lift local rank through this path.
- **Make the flywheel rule fit a small account.** "Appears 3+ times and converts" will rarely fire at 300–1,000 clicks/month with privacy thresholds. A more workable monthly rule:
  - (a) Export 90 days of search terms *plus* the search terms insights categories.
  - (b) Cluster them by problem or product, e.g. specific faults such as "cửa cuốn kêu to", "motor cửa cuốn không chạy", "remote mất sóng".
  - (c) Cross-check each cluster against Google Search Console queries for hungthanhphat.vn.
  - (d) Build or upgrade one page per month for the cluster with the most real leads, or, if none has leads, the most impressions.
- **Ad copy feeds SEO titles.** The headlines with the highest CTR (price, same-day, *sửa xong mới thanh toán*) are tested candidates for page titles and meta descriptions on the matching SEO pages.
- **Pausing ads ≠ "free" organic traffic.** The (old, Google-run) 89% figure suggests paid clicks are largely additional to organic. For HTP, whose organic Maps visibility is blocked (plan §6), the paid share is likely even more additional. That inference is not measured.

### Gaps
- No independent 2024–2026 study was found on the relationship between paid and organic local rankings. Google's statements are the only authoritative position.
- No Vietnamese-language evidence on using search-term data for SEO was found.

---

## 7. Speed-to-lead: how response time affects conversion, and simple ways a family business can answer paid leads within minutes

### Takeaway
Every credible study points the same way: contact within minutes, not hours. The most relevant recent data point is Thumbtack 2025, home services: responding within 30 min makes a pro **25% more likely to be hired** than responding within 3 h. The famous HBR/MIT figures (≈7× better qualification within an hour; 21× worse odds from 5 to 30 min) are 2007–2011, US and B2B-heavy, so treat them as direction, not size. For HTP, response speed is the binding constraint: with 0 quotes on 5 web leads, the *effective* CPL of any ad spend is unbounded until follow-up is fixed.

### Cited Findings
- HBR, "The Short Life of Online Sales Leads" (Oldroyd, McElheran, Elkington): an audit of **2,241 US companies**. Firms that tried to contact a lead within an hour were nearly **7×** as likely to qualify it as firms trying an hour later, and **>60×** as likely as firms waiting 24 h or longer. The primary text is paywalled; the figures come from secondary coverage (via search summary). **[OLD: 2011] [US]** — [BYU ScholarsArchive record](https://scholarsarchive.byu.edu/facpub/9711); [SmartCompany (2011)](https://www.smartcompany.com.au/marketing/20110704-are-you-letting-online-leads-go-cold/); [CBS News](https://www.cbsnews.com/news/online-sales-leads-how-long-are-they-hot/); [HBR article page](https://hbr.org/2011/03/the-short-life-of-online-sales-leads)
- The often-quoted "42-hour average response time" from the HBR study could not be confirmed from the HBR text. One analysis notes it is an average among firms that responded within 30 days (via search summary). — [CIENCE: The 42-hour problem](https://www.cience.com/programmable-revenue/issue-01/the-42-hour-problem/)
- MIT/InsideSales Lead Response Management Study:
  - Contact likelihood shows a "10-fold decrease" after the first hour, and the odds of qualifying fall "by over six times" in the same period.
  - There is a "21-fold decrease in the odds of qualifying a prospect if the response time stretched from 5 to 30 minutes", and qualification drops "fourfold between 5 and 10 minutes".
  - After 20 hours, extra call attempts hurt.
  - **[OLD: 2007] [US]** — [Lead Response Management Study](https://www.leadresponsemanagement.org/lrm_study)
- Thumbtack (2025 Pro Summit): "pros who respond to a lead within thirty minutes are 25% more likely to get hired than those who respond within three hours" (via search summary; the page renders by JavaScript only). **[US], home services** — [Thumbtack](https://www.thumbtack.com/guide/content/3-takeaways-from-the-2025-pro-summit)
- Vendor data: Chili Piper's 2025 benchmark of 4M form submissions reportedly found a 66.7% meeting-booking rate for instant response vs 30% for standard follow-up. It is B2B, unverified and vendor-sourced. — [GetNextPhone summary](https://www.getnextphone.com/blog/speed-to-lead)
- Vendor data: Aloware's 2026 benchmark reports a ~42-hour median response time for B2B inbound leads, with ~35% waiting >24 h (via search summary; vendor; may echo HBR). — [Aloware](https://aloware.com/blog/lead-response-time-benchmarks)
- Zalo, ~79M MAU in 2025, is the channel Vietnamese customers already use to message businesses. — [The Investor](https://theinvestor.vn/vietnams-tech-unicorn-vng-books-30-profit-surge-in-q3-on-strong-gaming-business-d17497.html) (via search summary)

### Inferences
**Simple speed-to-lead system for a family workshop (no new software required):**
1. **Calls (most paid leads):**
   - Schedule the call asset and the ads only for hours when Dad or Hughie answers within ~3 rings.
   - Call back every missed call within 5 minutes. Google's forwarding number logs calls, so missed ones can be found.
   - Agree a one-line script that captures address, fault and a photo request via Zalo.
2. **Website forms:** every `form_submit` triggers an instant push to a shared family Zalo group *and* to a phone that actually rings. The repo's current branch is `htp-crm/zalo-work-bot`, which suggests a Zalo bot is already in progress, and routing new paid leads into it is the obvious first use. Target: first contact within 5 minutes during working hours.
3. **Zalo threads:** reply within 5 minutes with a template ("Bên em nhận rồi, thợ gọi lại trong 10 phút — anh/chị gửi giúp em ảnh cửa và địa chỉ nhé"). Outside hours, use an auto-reply that promises a callback by 08:00, and work through those threads first thing.
4. **Quotes:** repairs get a price range on the first call, which the published "từ 300.000đ" prices make easy. Installs get a written báo giá within 24 h, logged in the CRM. The October failure was at exactly this step.
5. **Measurement:** the CRM stores first-response minutes and the time the quote was sent for every lead. The Monday routine reviews them first. Make it a rule: **no budget increase while any paid lead in the last 28 days lacks a response within the SLA.**

**Why this outranks ad tuning:**
- If ~1 in 4 leads becomes a job when answered fast, and fewer when answered slowly (Thumbtack's 25% relative uplift), then fixing follow-up raises revenue per lead immediately.
- Bid or landing-page tweaks cannot be proven at this volume (§4).
- This is in line with the Hormozi "speed to lead" principle in Hughie's own playbook, though that is not evidence in itself.

### Gaps
- No peer-reviewed 2023–2026 study of speed-to-lead was found. Recent figures are vendor-sourced.
- No Vietnam-specific data on response-time expectations for Zalo/phone leads was found.
- Velocify's frequently quoted "+391% conversion when calling within 1 minute" (2012) could not be traced to a primary page in this session and is excluded.

---

## 8. Plan check: which parts of HTP's current plan the evidence supports or contradicts

### Takeaway
The plan's guardrails are well supported: exact/phrase only, no PMax or broad match first, no Smart Bidding on zero data, "ads don't lift organic", the repair-first priority, and "don't judge before 30 conversions". Four things are contradicted or need changing:
- the "Google re-learns on big budget jumps" rationale (Google says budget changes never trigger Learning);
- the 7-day CPL triggers (statistically fragile at HTP's volume);
- one placeholder ≤90K VND CPL target applied to every campaign (wrong for installs);
- an internal budget inconsistency (the campaign table sums to 210K/day ≈ 6.4M VND/month vs "~4.2M at full tilt").

### Cited Findings
- Budget/target/creative/targeting changes "never… trigger 'Learning' status"; evaluate over ≥2 weeks or 2 conversion cycles — [Google: About Smart Bidding learning](https://support.google.com/google-ads/answer/13020501?hl=en)
- Evaluate tCPA over periods with ≥30 conversions — [Google: About Target CPA bidding](https://support.google.com/google-ads/answer/6268632?hl=en)
- Keyword review/pause trigger at 2–3× target CPA spend without conversion (4–5× for high-ticket) — [Optmyzr](https://www.optmyzr.com/blog/google-ads-keywords-not-converting/)
- No paid organic or local ranking advantage — [Google: Ads on Search](https://www.google.com/search/howsearchworks/our-approach/ads-on-search/); [GBP Help](https://support.google.com/business/answer/7091?hl=en)
- Broad-match recommendations waste spend in small accounts; automated bidding wants 30–50+ conversions/month; dismiss PMax/Display pushes — [Dotidot](https://www.dotidot.io/post/google-ads-recommendations-what-to-accept-or-ignore); [Verde Media](https://verdemedia.com/blog/google-ads-recommendations-accept-or-ignore)
- Low-volume search terms are hidden for privacy — [Google: search terms report](https://support.google.com/google-ads/answer/2472708?hl=en)
- Door/window *sales* convert at 4.41% with a $200.34 CPL vs garages at 5.66%/$81.45 (US medians) — [LocaliQ home services 2025](https://localiq.com/blog/home-services-search-advertising-benchmarks/)
- Speed-to-lead decay — [Thumbtack 2025](https://www.thumbtack.com/guide/content/3-takeaways-from-the-2025-pro-summit); [LRM study](https://www.leadresponsemanagement.org/lrm_study) **[OLD: 2007]**

### Inferences
| Plan element (location) | Verdict | Why / fix |
|---|---|---|
| Review CPL every Monday (§5) | **Supported** as a cadence | Keep it, but decide on rolling 28-day windows and conversion counts, not the last 7 days. |
| "+30% budget if CPL ≤ target for 7 days… Google re-learns on big jumps" (§5) | **Rationale contradicted for Google; rule partly OK** | Google says budget changes never trigger Learning. Steps of +20–30% are still sensible for risk control. The 7-day window gives a 4–39% false-scale chance depending on the target (§4). Also require "Limited by budget" (otherwise more budget won't spend) and the SLA to be met. |
| "CPL 1–2× target → hold; fix landing page/creative, not the bid" (§5) | **Mostly supported** | Landing-page CVR changes can't be statistically confirmed at this volume (§4). Make only large, obvious fixes; test creative on CTR. |
| "Pause if CPL > 2× target for 7 days" (§5) | **Statistically fragile** | False-pause risk is 10–37% when weekly expected conversions are ≤4. Replace with spend-based gate B (≥3× target CPL, 0 real leads) and the 28-day gate E. |
| "Zero conversions after 100 clicks = tracking broken, not the ad" (§5) | **Sound as a trigger; diagnosis overconfident** | At a true CVR ≥3%, zero in 100 clicks is ≤4.8% likely, so check tracking first. But off-intent search terms, a broken page or unanswered phones produce the same signal. |
| "Search term appears 3+ times and converts → build the page" (§5) | **Supported in principle; will rarely fire** | Google hides low-volume terms. Use 90-day clusters, search terms insights and Search Console, and build one page per month (§6). |
| "Don't judge a channel before 30 conversions" (brief) | **Supported** | Matches Google's tCPA guidance and the CI maths (N=30 → 0.70–1.48×). Pair it with spend-based kills so thin campaigns (C2/C3 at 50K/day ≈ 8 conv/month) don't run for months unjudged. |
| Weeks 1–2 Maximise Clicks with an 8,000 VND cap; Maximise Conversions at 15–20 conv; tCPA at 30+ (§3.3, ads README) | **Partly supported** | The order is right. 15–20 is aggressive vs practitioners' 30–50/month, and the conversions must be real leads, not `call_click` taps. The 8,000 VND cap is unverified for Cần Thơ, so watch impression share lost to rank. |
| Target CPL ≤ 90,000 VND (§5 worked example) | **Contradicted for installs; unconfirmed for repairs** | Built on placeholders (900K ticket, 50% margin). With the real 16.8M average order and 20.6% margin, install breakeven CPL is ≈520–865K at 15–25% close. Set separate C1 and C2/C3 targets from the CRM. |
| Budgets: C1 100K, C2 50K, C3 50K, C4 10K/day (§3.2, ads README) vs "~4.2tr/month Google at full tilt; start at half" (§7) vs brief's "100K/day ≈ 3M/month to start" | **Internally inconsistent** | The table sums to 210K/day ≈ 6.4M VND/month (×30.4), about 1.5× the stated full-tilt figure. Pick one number. Concentrate on C1 until it has ~30 real leads. |
| "Week 4 first kill/scale review"; "know within three weeks whether the unit economics work" (§7) | **Over-optimistic** | By week 3–4, C1 may have ~10–60 platform conversions and C2/C3 far fewer. CAC needs jobs to close, and installs take 2–8 weeks (plan §3.1). Realistic: a directional C1 read in weeks 4–6, a firm read in weeks 7–13. |
| Ad schedule 07:00–19:00 Mon–Sat vs business hours 08:00–17:30 (§3.2) | **Conditionally supported** | Only if someone answers within minutes in the shoulder hours (speed-to-lead evidence). Otherwise trim it. |
| No broad match day one; no PMax first; no Smart Bidding with zero conversions (§8) | **Supported** | Practitioners agree for small accounts, and Google's auto-apply can add broad match, so keep auto-apply off. |
| "Expect ads to lift organic rank → don't" (§8) | **Supported** | Google states no organic or local ranking advantage for advertisers. |
| CPL defined as a call >60 s or a Zalo thread with an address (§5) | **Supported (good definition)** | Reconcile weekly against platform conversions, which include taps. |
| Repair-first (C1) priority (§3.1) | **Supported** by the relative benchmarks | US door/window *sales* convert worse and cost ~2.5× more per lead than garage services. Urgent repair intent is the cheaper place to learn. |

### Gaps
- The plan's real inputs (average repair ticket, repair margin, lead→job rate by campaign) are still unconfirmed in the CRM (plan §5 says so). Every verdict above that depends on the target CPL is provisional until they are confirmed.
- No Vietnam-specific evidence exists to validate the 8,000 VND max-CPC cap or the 3,000–10,000 VND CPC range.

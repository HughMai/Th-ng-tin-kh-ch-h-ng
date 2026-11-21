# HTP Google Ads: conversion plan

**Written:** 2026-11-11 · **Owner:** Hughie · **Campaign:** `Werich` (account 214-275-7239), 4 ad groups

**Research:** two videos by Jono Catliff. He spent $177K on Google Ads for a service business and reports ~20% landing-page conversion.
- Video 1: [`jono-catliff-google-ads-automate.txt`](../../references/transcripts/jono-catliff-google-ads-automate.txt)
- Video 2: [`jono-catliff-website-cro.txt`](../../references/transcripts/jono-catliff-website-cro.txt)
- `[v2 18:16]` means video 2 at 18:16.

**Data:**
- Google Ads and GA4, Nov 7–10 (`decisions/log.md`, 2026-11-11).
- A fetch of the 4 live ad landing pages on 11-11.
- `market-research-2026-11-10.md`.

**Works with:** [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md). The runbook's §7 gates still decide budget and bidding. This plan covers what happens after the click.

---

## 1. What "terrible" actually is

| Step | Nov 7–10 | What it means |
|---|---|---|
| Impressions → clicks | 253 → 34, CTR 13.4% | Healthy: people click the ads |
| Clicks → sessions | 44 GA4 sessions, 16 engaged (36%), 19s average | Most visitors leave within seconds |
| Sessions → lead taps | 2 taps (1 call, 1 Zalo) and 0 forms, so 5.9% of clicks | Inside the runbook's 3–8% guess |
| Lead → conversation | Unknown. Both taps rang Mom's 0945, not Dad's phone | **Not measured** |
| Conversation → job | Unknown | **Not measured** |

**The 0.00% in Google Ads was never a real number.** No conversion goals were imported until this afternoon, so Ads would have shown 0 whatever happened.

**34 clicks can't tell good from bad.** For 2 leads in 34 clicks, the 95% range is **1.6% to 19%**.

**The real leaks happen after the click, not in the ad:**
1. **Wrong phone.** Both ad leads went to Mom's 0945, and nothing records whether anyone followed up. 0945 came off the site today.
2. **Mismatched traffic (fixed 11-10).** On Nov 7–9, 89% of spend went on broad nhôm kính and cửa kéo searches. Every one of them saw the repair ad and landed on the homepage. That breaks the first rule in both videos.
3. **Form leads don't reach the family.** `/api/contact` notifies Hughie's Telegram, an email and the CRM. `lead_api_submit` skips the Zalo-group ping on purpose (`product/htp-crm/app.py:428`). The family hears about a web lead only from the CRM's Hôm nay list or from Hughie.
4. **The ad pages are SEO pages.**
   - Each has 59–71 links (a 25-link menu and a 33-link footer) and 1,400–2,100 words.
   - Three of the four show no reviews, although the GBP is 5.0★ from 23 reviews. None has a video.
   - The nhôm kính H1 doesn't contain the keyword.
   - The cửa cuốn ad promises "Giá Niêm Yết Rõ Từng Mục", but the page shows no prices.
5. **Funds.** ₫140,317 is left and auto-reload is off, so the ads stop tomorrow.

**Hormozi lens: the Value Equation** (*$100M Offers*): Value = (Dream Outcome × Perceived Likelihood) / (Time Delay × Effort & Sacrifice).
- **Perceived likelihood** is the weakest lever: there's no proof on the pages.
- **Time delay:** web leads wait to be forwarded.
- **Effort:** already low, with a 2-field form and a sticky call/Zalo bar.

## 2. What the videos teach, and what we adapt

**Follow:**
- **One message from search to call.** The search, the ad, the landing page and the follow-up call all say the same thing [v1 09:05–12:06, v2 36:30–39:32]. HTP's ads already lead headline 1 with the keyword, but the pages don't all match it yet.
- **Ad pages have no menu and no footer.** Only two actions exist: call or fill in the form [v2 13:15–15:15].
- **Less copy.** People read about 10% of a page: the headline, a subheadline and 3 points. Pages that need length for SEO hide the rest in accordions [v2 09:10–11:13].
- **A founder video.** 45 seconds, selling yourself rather than the service. It took him from 10% to 15% conversion, +33% leads [v2 17:15–21:16].
- **Video testimonials.** Phone-shot is fine. Nine of them cut his cost per lead from $200 to $30 [v2 25:20–28:23].
- **The FAQ answers objections.** Ask callers what nearly stopped them [v2 22:16–23:17].
- **Mobile first.** 64% of visitors are on mobile, so give them one sticky CTA [v2 16:15–17:15, 40:34].
- **Page speed.** Going from 1s to 2s load roughly halves conversions [v2 41:34–42:34].
- **Speed to lead.** Call within 60 seconds for about 4× the sales. The average business takes 48 hours [v1 46:33, v2 65:52].
- **Optimise for paying customers.** Carry the gclid in hidden fields into the CRM, then upload won jobs to Ads [v1 55:38–59:41].
- **Ignore Google's recommendations and the optimisation score.** They are built to raise spend [v1 02:03].

**Adapt (don't copy as is):**
- **Split testing** is his S-tier, but it needs **~434 visitors per version** to tell 5% from 10%. That's about 3 months of all HTP's ad traffic. Use session recordings and callers' answers until there's enough volume. He says himself that you can do everything right and still not crack 5% [v2 47:36].
- **"Start on Maximize Conversions"** [v1 29:16] doesn't fit an account with 0 recorded conversions. Stay on Maximize Clicks until the runbook §7 gate: ≥15 real leads in 30 days.
- **Remarketing (RLSA)** [v1 47:33–53:36] needs about 1,000 visitors in 30 days before a search list serves. HTP gets about 300.
- **City × service ad groups** [v1 09:05] don't pay here: Cần Thơ district searches are too thin for ads. That's SEO work, and the district pages already exist.

## 3. The plan

### Phase 0: today and tomorrow, stop the leaks (≈1 hour)

**0.1 Test-call both hotlines.**
- **Do:**
  - Ring 0963 021 639 and 0913 574 077 from an outside phone during ad hours.
  - In August's log, 0963 was a "legacy number, staff or dead: unknown"; today it leads every ad page. If whoever holds it doesn't answer within about 4 rings on every ad day, put 0913 first on the ad pages until they can.
  - Set the ad schedule to the hours someone answers (the GBP closes at 17:30).
- **Why:** *Lead Nurture*, Pillar I (Availability). A lead who can't reach you goes to whoever answers.
- **Done when:** both numbers are answered, and 0963's holder is named in `.agents/product-marketing.md`.

**0.2 Ping the family Zalo group on every website form lead.**
- **Do:** add the ping, and change "Gọi lại trong 15 phút" to **"trong 5 phút"**.
- **Why:** *Lead Nurture*, Pillar II (Speed): "A 391% increase in sales conversions occurs when leads are contacted within the first 60 seconds" (Velocify). Hormozi's gold standard is to "contact all leads in five minutes or less".
- **Done when:** a TEST form lead reaches the group in under 10 seconds.

**0.3 Follow up the two ad leads.**
- **Do:** ask Mom about the unknown caller and the Zalo message since Nov 7. Log each outcome in the CRM with source Google.
- **Why:** these two are the only real conversion data so far.
- **Done when:** both leads have an outcome.

**0.4 Keep the ads funded.**
- **Do:** top up or turn on auto-reload, so the approved 5tr₫/month keeps running. The fixes below don't need the ads paused.
- **Why:** *Lead Nurture*: "Volume negates luck." A first verdict needs about 10 real leads.
- **Done when:** there are funds for at least 14 days.

**0.5 Deploy the repair-page rework.**
- **Do:** rebase `fix/ads-landing-repair` onto today's `main`, which changed numbers and prices, and deploy it. It sets the H1 to the keyword, puts call and Zalo on the first screen and adds a proof strip.
- **Why:** it's already built, and 92/92 e2e passed before the rebase.
- **Done when:** it's live and e2e is green after the rebase.

### Phase 1: this week, one ad-only page per ad group

Build 4 `noindex` pages and point each ad's Final URL (with its utm) at its own page:

| Ad group | Page |
|---|---|
| `Sua chua` | repairs |
| `Cua cuon` | cửa cuốn |
| `Cua keo` | cửa kéo |
| `Nhom kinh` | nhôm kính |

Leave the current pages as they are. They carry the SEO and AEO work.

**First phone screen (360×740), top to bottom:**

**1. The H1 is the search term:**
- "Sửa Cửa Cuốn Cần Thơ — Thợ Đến Trong Ngày"
- "Cửa Cuốn Cần Thơ — Xưởng Thật Từ 2005"
- "Cửa Kéo Cần Thơ — …"
- "**Cửa Nhôm Kính Cần Thơ** — …". The live H1 has no keyword, which probably feeds its "low Ad Rank".

**2. One offer line, using today's unified terms:**
- **Installs:** "Đo & báo giá tận nơi miễn phí · Đặt cọc 30%, lắp xong mới thanh toán · Sai vật tư bồi thường 100%"
- **Repairs:** "Báo giá trước khi sửa · Sửa xong mới thanh toán · Miễn phí đi lại nội thành". Keep "trong ngày" only if Dad confirms it; that question has been open since 11-09.

**3. One proof line:** "★ 5.0 · 23 đánh giá Google · Xưởng tại 235-237 Võ Văn Kiệt, Bình Thủy từ 2005"

**4. Two buttons:**
- **Gọi ngay** is the primary.
- **Nhắn Zalo — gửi ảnh cửa**: sending a photo saves the customer describing the door.

The form (name and phone) sits directly below the buttons, and the sticky call/Zalo bar stays.

**Below the first screen:**
- 3 verbatim Google reviews, each with name and date.
- 6 real job photos from `cong-trinh`.
- The price table. On cửa cuốn this is required, because the ad promises listed prices.
- 4–6 FAQ accordions: price, deposit, how long it takes, warranty, and whether HTP travels to the provinces.

**Remove:**
- The menu: keep the logo and the hotline.
- The footer link farm: keep the address and the hotline.
- Any visible copy beyond about 300 words.

**Also fix the existing cửa cuốn page.** Its H1 still says "Trả Đủ Vào Ngày Lắp Đặt", which contradicts today's 30%-deposit policy.

**Sources:**
- No menu or footer [v2 13:15]; less is more [v2 09:10]; the headline matches the keyword [v1 43:32].
- *$100M Leads*: "A confused mind doesn't buy." Only ask them to do one thing per call to action. A good CTA has "1) what to do and 2) reasons to do it *right now*."
- Use urgency only if it's real. For example, "gọi trước 16h, thợ đến trong ngày", but only if Dad can honour it.

**Done when:**
- Each ad points at its own page.
- e2e confirms the H1 contains the keyword, and call and Zalo are on the first 360×740 screen.
- Lighthouse mobile LCP is under 2.5s on all 4 pages.
- 48 hours later, re-read nhôm kính's Quality Score parts: expected CTR, ad relevance, landing page experience.

### Phase 2: the next 2–3 weeks, S-tier proof shot on a phone

**1. Dad, 45 seconds, in the xưởng.**
- **Cover:** who he is, since 2005, and 3 reasons:
  - HTP makes the doors itself.
  - Prices are given in writing first.
  - Wrong materials mean 100% compensation.
- **Close with:** "gọi trực tiếp cho tôi".
- Shoot 10 or more takes, because a bad video hurts conversion [v2 19:16–21:16].

**2. 3–5 customer clips, 30 seconds each, filmed at handover.**
- **Ask:** "Trước khi lắp, nhà mình bị gì? Giờ thế nào?"
- **Why:** *Proof Checklist*: "Your promise is not a differentiator. Your proof is."
- Get specific before-and-after pain from the same kind of customer (nhà phố, cửa hàng).

**3. 10-second clips of a door running after install.** *Proof Checklist*: "Whenever possible, show, don't tell."

Load each video as a poster image that plays on tap, so the page stays fast.

**Done when:** the founder video and at least 3 testimonials are on all 4 ad pages.

### Ongoing: judge on jobs, not on Google's column

- **Log every paid lead in the CRM:** time in, minutes to the first call, báo giá yes/no, đơn hàng yes/no.
  - **Cost per won job** is the verdict (runbook §7).
  - Take a directional read at 10 real leads and a firm verdict at 30.
- **Make one change per week.** Don't judge a page on fewer than about 100 clicks.
- **Add Microsoft Clarity** for free recordings and heatmaps, and add it to `chinh-sach-bao-mat`.
  - Watch 20 sessions a week and fix where people stall [v2 64:50].
  - At HTP's volume this replaces A/B tests.
- **Ask every new customer two questions:** the runbook's source question, and "Điều gì làm anh/chị phân vân trước khi gọi?" Each new answer becomes an FAQ entry [v2 22:16].
- **Account checks** (mostly in the runbook already):
  - Read the search terms daily for the first 14 days.
  - Pin the keyword headline to position 1 if it isn't [v1 37:28].
  - Chase the 5 policy-blocked keywords. `sửa cửa cuốn` is the biggest repair search.
  - Dismiss "Missing enough relevant keywords": it's Google asking for broad match.
  - Keep Display, PMax and Search partners off.
- **Later (runbook §8.1):**
  - Upload won jobs by gclid with their gross profit, then switch bidding per §7 [v1 58:40].
  - If ad calls still can't be told apart from other calls after 2 weeks, get one ads-only number (runbook §5).

## 4. Decisions for Hughie

1. **Which number comes first on the ad pages, 0963 or 0913?** Recommend whichever passes the test in 0.1. Use 0913 (Dad) if 0963's holder can't cover ad hours.
2. **Ad-only pages, or edit the SEO pages?** Recommend ad-only (`noindex`), which leaves the SEO and AEO pages untouched.
3. **Ping the Zalo group for web leads, accepting that Hughie sees each lead twice (Telegram and Zalo)?** Recommend yes.
4. **How much to top up?** Recommend auto-reload, or ≈₫2,3tr (14 days × ₫150K plus 8% VAT).

## 5. Notes

- **Citation fix.** Three log entries cite "Hormozi, *$100M Leads* (leaky bucket)", but that phrase isn't in the corpus. The source for "fix the leak before buying more traffic" is the *Lead Nurture* playbook, Pillars I and II.
- **Leverage.** HTP's first-response times are a real speed-to-lead case study for the electrician pitch, so log them.
- **Optional, after Phase 1.** Connect Claude Code to the Google Ads API [v1 11:06–18:08]. The Monday hour would become a 10-minute audit: search terms to negatives, plus Quality Score. It's a `/level-up` candidate, not a priority.

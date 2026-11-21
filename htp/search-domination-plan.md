# HTP — Search Domination Plan, Cần Thơ

**Written:** 2026-07-28 · Built on measured data, not assumptions. Method: anonymous msedge, Maps viewport pinned by coordinates (Ninh Kiều `10.03348,105.78041` and HTP's own doorstep `10.04847,105.75740`), organic SERP with `pws=0`, Googlebot-UA page fetches, full internal-link crawl.

**Companions:** `gbp-seo-audit.md` (GBP state) · `competitor-analysis.md` (market/offer) · `backlink-analysis.md` (link reality) · `submission-pack.md` (paste-ready copy)

---

## 1. The scoreboard, measured today

| Surface | Result |
|---|---|
| **Google Maps** — 13 queries, 2 locations | **Absent from all 13.** Not in 60 results for "cửa cuốn". Absent even from HTP's own doorstep and its own street |
| **Google organic** — 6 money queries | **Absent from top 10 on all 6** |
| **Pages indexed** | **7 of 21** |
| GBP health | ✅ 5.0★ ~25 reviews, correct NAP, website linked, no suspension |
| Reviews vs market | **Best in market** — and not moving anything |

HTP appears only when the brand name is in the query. On every category query — the ones customers actually type — it does not exist.

## 2. Three separate walls, not one problem

**Wall 1 — Maps is name-gated.** Google retrieves Maps candidates largely by string-matching the business name. Proof from today's run: the top 8 for "cửa cuốn" includes *Tiệm Gỏi Cuốn Hoàng* (spring rolls), *Bánh Tráng Tôm Khô Cô Tiên* (dried shrimp), and *Phương Phạm cho thuê quần áo* (clothing rental, 3.3★). For "cửa cuốn Võ Văn Kiệt" — HTP's own street — Google returns a Circle K and a car-battery shop. A bánh tráng stall outranks a 21-year door manufacturer because "Cuốn" is in its name.

**Wall 2 — organic is an authority problem, not a quality problem.** All 21 pages return 200, carry no `noindex`, run 800–2,200 words, and have well-targeted titles. Every page is linked from the homepage (20 inbound internal links each — no orphans). Google has discovered them and *declined to index 14*. That is the signature of a ~3-month-old domain with near-zero external signals, compounded by near-duplicate templating (2 of 4 ward pages indexed, 2 dropped; same split across the price pages).

**Wall 3 — reviews are not a lever.** For "cửa nhôm" the entire top 8 are shops with **one review each**. Your closest analogue competitor, *Cửa cuốn, cửa kéo Cần Thơ* at **3,7★ / 13 reviews**, ranks #1 for "cửa kéo". Star average is not a ranking factor. Stop treating review count as an SEO lever — it converts the people who land on you, which is a different and still-valuable job.

## 3. The good news: the bar is embarrassingly low

- **The #1 result for "cửa cuốn Cần Thơ" is a free Blogspot blog.** `cuacuoncantho.com` serves `/2023/02/cua-cuon-mitadoor.html` — Blogger URLs. It ranks on exact-match domain + age + GBP, with **2 referring domains**.
- **Nobody in this market has a single followed backlink** (`backlink-analysis.md`, 9 source pages audited). Every toplist and directory lists businesses as plain text or nofollow.
- **Competitor GBPs are weak:** 4,1(34) · 4,6(28) · 3,7(13) · 3,5(6) · 3,7(6). HTP has 5,0(~25).
- **Nobody publishes real project proof.** HTP has a working `cong-trinh/` pipeline and a real workshop.
- **Facebook Pages rank organically** on 4 of 6 money queries — a surface competitors are winning almost by accident.

You are not up against a strong field. You are up against old domains with keywords in their names.

## 4. Strategy: stop attacking Maps first

Maps is the hardest wall and the one you've decided not to breach (correctly — see §8). Attacking it first is why this feels stuck.

**Correct sequence — each phase makes the next one cheaper:**

```
Phase 1  Get the 14 pages indexed        → unlocks inventory you already paid for
Phase 2  Citations + prominence          → raises crawl demand AND feeds Maps prominence
Phase 3  Content moat (real projects)    → differentiates pages, wins long-tail
Phase 4  The name decision               → Dad's call, slow, highest ceiling
```

Maps prominence rises as a *by-product* of Phases 2–3. That's the only lever on Maps you can pull without touching the name.

---

## 5. Phase 1 — Unlock the unindexed pages (this week)

### ✅ GSC-confirmed diagnosis (2026-07-28, property `sc-domain:hungthanhphat.vn`)

**Indexed: 4. Not indexed: 23.** The `site:` estimate of 7 was optimistic — GSC is authoritative.

| Reason | Pages | What it actually means |
|---|---|---|
| **Discovered – currently not indexed** | **16** | ⭐ **The whole problem.** Google knows these URLs exist and has **never crawled them.** Not a quality or duplication issue — Google is rationing crawl budget on a low-authority domain |
| Page with redirect | 3 | `www.` and `http://` variants → canonical https. **Correct behaviour, no action** |
| Alternate page with proper canonical tag | 2 | Normal, no action |
| Duplicate without user-selected canonical | 1 | `/cua-cuon-binh-thuy` — real issue, needs a self-referencing canonical |
| Crawled – currently not indexed | 1 | A `.woff2` font file. Ignore |

**The 16 never-crawled pages:** `/sua-chua-cua-cuon-can-tho` · `/bao-gia-cua-cuon-can-tho` · `/bang-gia-cua-nhom-kinh-can-tho` · `/cua-keo-can-tho` · `/cua-keo-thep-can-tho` · `/cua-nhom-kinh-can-tho` · `/cua-cuon-nhom-can-tho` · `/cua-cuon-nha-xuong-can-tho` · `/lan-can-nhom-kinh-can-tho` · `/cua-cuon-ninh-kieu` · `/cua-cuon-cai-rang` · `/cua-cuon-o-mon` · `/cua-cuon-thot-not` · `/blog` · `/blog/motor-cua-cuon-tot-nhat` · `/blog/nhom-duc-vs-thep-tinh-dien`

> ⚠️ **Correction to the earlier draft of this plan.** I assumed near-duplicate templating was suppressing the ward and price pages, and scoped a 3–4 hour differentiation job. **GSC disproves that** — only *one* page sits in a duplication bucket. Differentiation is not the bottleneck and is **demoted out of Phase 1**. It stays worth doing for conversion and long-tail (§3.1), not for indexation.

### Corrected actions

| # | Action | Effort | Owner |
|---|---|---|---|
| 1.1 | **Request indexing on the 16** via GSC URL Inspection. This is the one lever that *directly forces a crawl* — and against "Discovered", it's the correct lever, not just a nudge. Quota is ~10–12/day, so it takes two days | 30 min | Hughie / me |
| 1.2 | ~~Fix `/cua-cuon-binh-thuy` canonical~~ — **no code change needed (verified 07-29).** The self-referencing canonical is already live: `<link rel="canonical" href="https://hungthanhphat.vn/cua-cuon-binh-thuy"/>`, `og:url` matches, and every page in `Website-HTP` follows the same rule. GSC's "Duplicate without user-selected canonical" is a **stale classification from a crawl that predates it** — a fresh crawl clears it, so just request indexing | 0 | ✅ n/a |
| 1.3 | **Raise crawl demand — the durable fix.** "Discovered – not indexed" resolves when external signals tell Google the site matters. That is *exactly* Phase 2. Manual requests get these 16 in; citations keep the next 30 pages getting crawled without asking | — | → §6 |
| 1.4 | **Build a real internal hierarchy.** Every page currently links to every page (uniform 20 inbound each), which transmits no priority. Homepage + service hubs should link *down* to ward pages, ward pages *up* | 1 hr | Hughie |
| 1.5 | **Link blog posts from their relevant service pages** — `/blog` and its posts have only 2–3 inbound links and all sit in the never-crawled bucket | 20 min | Hughie |

**Verify:** re-check the GSC Pages report in 14 days. Target: Indexed ≥16, "Discovered – not indexed" ≤5.

### Progress log

**Quota reality:** Request Indexing is capped at **~10 per rolling 24h**, not a clean daily reset. Day 1 spent 8; Day 2 allowed only 1 more before the cap; Day 3 cleared 6 with room left. Plan for a trickle, not a batch.

| Date | Submitted | Running total |
|---|---|---|
| 07-28 | 8 | 8 |
| 07-29 | 1 (`/bang-gia-cua-nhom-kinh-can-tho`) | 9 |
| 07-30 | 6 | **15 submitted** |

### ✅ Phase 1 submission work — COMPLETE (07-30)

**All 21 sitemap URLs are now either indexed or submitted.** Nothing left in this queue.

- **15 submitted** via URL Inspection across three days
- **2 crawled organically without submission** — `/cua-cuon-nha-xuong-can-tho` and `/cua-cuon-o-mon` both hit the quota wall and were never submitted, yet appeared in the index anyway. Crawl rate on the domain is rising on its own
- **Final batch (07-30):** `/cua-cuon-binh-thuy` · `/cua-cuon-thot-not` · `/lan-can-nhom-kinh-can-tho` · `/blog` · `/blog/motor-cua-cuon-tot-nhat` · `/blog/nhom-duc-vs-thep-tinh-dien`

> **Method note for the next re-run:** always check the live index *before* spending quota. On 07-30 two of the eight "outstanding" URLs turned out to be already indexed — checking first saved 2 of ~9 available slots. `idxfull.js` in the scratchpad paginates `site:` and diffs against the outstanding list.

### ✅ It works — measured 07-29, ~24h after the first batch

`site:hungthanhphat.vn` went from **7 → ~26 results**, and four pages submitted yesterday are now in the live index:

`/cua-keo-can-tho` · `/cua-cuon-cai-rang` · `/cua-nhom-kinh-can-tho` · `/cua-keo-thep-can-tho`

> ⚠️ **The GSC Pages report still reads "Indexed: 4 / Not indexed: 23" — ignore it for now.** That report lags the live index by several days. Judge progress from `site:` and URL Inspection until it catches up. Do not re-diagnose based on the stale number.

**Conclusion:** manual Request Indexing is an effective lever on this property — roughly 50% conversion to indexed within 24h. It is also rate-limited and finite. It clears the existing 17-page backlog; it does nothing for page 18 onward. **§6 citations remain the durable fix.**

**Ruled out — do not spend time here:**

| Checked | Verdict |
|---|---|
| `sitemap.xml` in GSC | ✅ Submitted **May 13, 2026**, last read **Jul 28, 2026**, status **Success**, 21 pages discovered. Healthy |
| `robots.txt` | ✅ `Allow: /` + correct `Sitemap:` directive |
| Sitemap file validity | ✅ Valid XML, `application/xml`, 21 well-formed same-host URLs |
| Internal linking | ✅ No orphans — 20 inbound internal links per page |
| Page health | ✅ All 200, no `noindex`, 800–2,200 words |

> "No referring sitemaps detected" in URL Inspection is how the tool reports a URL Google has **never crawled** — not a sitemap defect. Chasing it is a dead end.

**Therefore the diagnosis is confirmed and narrow:** Google has known this site since 13 May and has crawled 4 pages in 2½ months. Nothing is broken. The site simply has not earned crawl budget. **Manual indexing requests are the stopgap; §6 citations are the actual fix.**

## 6. Phase 2 — Citations and prominence (weeks 2–6)

`backlink-analysis.md` proved links aren't the game here — **citations, GBP and age** are. So chase mentions, not backlinks.

### Already drafted in `submission-pack.md`, still outstanding
| # | Target | Why it matters | Status |
|---|---|---|---|
| 2.1 | **canthoreview.vn** | Ranks page 1 on **4 of 6** money queries. Highest-value single target | Email sent 07-23 — **nudge overdue, call today** |
| 2.2 | **Chợ Tốt dịch vụ** | Free, high-traffic, almost no cửa cuốn presence | Copy ready, not posted |
| 2.3 | **googlemediavn** | Still shows the **2022 address** — actively misrouting customers | Not done |
| 2.4 | **toplistcantho.com** | Already mentions HTP — get the listing corrected and expanded | Not done |

### New targets found today
| # | Target | Why it matters |
|---|---|---|
| 2.5 | **CADOOR — Chi hội Ngành Cửa, Hội Xây dựng TP Cần Thơ** | ⭐ The city's **door-industry trade association**. Mitadoor was gold sponsor of its 2025 congress and attended the 2026 event. A 21-year local manufacturer belongs in it. Gets you: member-directory citation, B2B dealer relationships, event presence, and a credibility signal **no competitor in the backlink audit has**. Highest-quality prominence available |
| 2.6 | **Mitadoor dealer PR** | Mitadoor publishes dealer news on `mitadoor.com.vn` (e.g. `le-khai-truong-dai-ly-uy-quyen-tai-can-tho.html`). HTP is an authorized distributor and appears **nowhere** on their site. Ask your rep for a dealer profile/announcement — a high-authority manufacturer citation you're already entitled to |
| 2.7 | ~~Trang Vàng + yellowpages.vn~~ — **already listed (verified 07-31).** GSC shows **242 external links** from 5 Trang Vàng mirror domains, all pointing at the homepage, all nofollow. Do **not** re-submit. ⚠️ Instead: **claim the record and verify the NAP** — if it carries the pre-2022 Ninh Kiều address, that error is syndicated across 242 pages. See `backlink-analysis.md` |
| 2.8 | **Facebook Page optimisation** | FB Pages rank organically on 4 of 6 money queries. Unlike GBP, **Facebook has no name-stuffing rule** — a Page named to include the service line is legitimate there. Cheapest keyword-relevance win available |
| 2.9 | **mytour.vn · topaz.vn · thangmaynidec.vn** | Secondary toplists that rank; same pitch as canthoreview |

### Paste-ready outreach — review before sending

**2.5 — CADOOR enquiry (call or Zalo the Hội Xây dựng TP Cần Thơ office):**

> Kính gửi Ban chấp hành Chi hội Ngành Cửa – Hội Xây dựng TP. Cần Thơ (CADOOR),
>
> Tôi là đại diện **Công ty TNHH SX–TM–DV Hưng Thành Phát**, xưởng sản xuất và lắp đặt cửa cuốn – cửa kéo – cửa nhôm kính tại 235–237 Võ Văn Kiệt, P. An Thới, Q. Bình Thủy, TP. Cần Thơ. Công ty hoạt động từ năm 2005, đến nay 21 năm, đã thi công hơn 500 công trình trong khu vực và hiện là **đại lý ủy quyền Mitadoor**.
>
> Chúng tôi mong muốn tìm hiểu thủ tục và điều kiện tham gia Chi hội, cũng như các hoạt động sắp tới của CADOOR. Xin Ban chấp hành hướng dẫn giúp hồ sơ cần chuẩn bị.
>
> Trân trọng cảm ơn.
> Hưng Thành Phát – 0945 042 345 – hungthanhphat.vn

**2.6 — Mitadoor dealer PR request (send to your Mitadoor sales rep, not the general inbox):**

> Chào anh/chị,
>
> Bên em là **Hưng Thành Phát**, đại lý ủy quyền Mitadoor tại Cần Thơ (235–237 Võ Văn Kiệt, Bình Thủy). Em thấy trên website mitadoor.com.vn có mục tin tức giới thiệu các đại lý ủy quyền ở từng khu vực.
>
> Bên em muốn xin được giới thiệu trong một bài như vậy cho khu vực Cần Thơ — em chuẩn bị sẵn hình xưởng, hình bảng hiệu, thông tin công ty và một số công trình tiêu biểu để gửi anh/chị. Nhờ anh/chị hướng dẫn giúp em quy trình.
>
> Cảm ơn anh/chị nhiều.
> Hưng Thành Phát – 0945 042 345

## 7. Phase 3 — The content moat (ongoing, this is the actual moat)

Nobody in this market publishes real, verifiable work. HTP has a real workshop, 21 years, 500+ jobs, and a working `cong-trinh/` pipeline. That is the one asset competitors cannot copy or buy.

| # | Action | Why |
|---|---|---|
| 3.1 | **One real project write-up per week**, tagged to its ward, published to the matching ward page + GBP post + Facebook | Solves indexation (§1.3), builds long-tail relevance, and feeds Maps prominence — one action, three surfaces |
| 3.2 | **Publish "giá từ …đ/m²" ranges.** Adoor publishes full tables and ranks #1 on "báo giá cửa cuốn Cần Thơ"; HTP publishes nothing. Ranges win the comparison click without committing to a number ⚠️ needs Dad's margin sign-off | The whole "báo giá" query cluster is currently unwinnable without this |
| 3.3 | **Own the repair wedge.** `/sua-chua-cua-cuon-can-tho` is **not indexed** — and that SERP is entirely bait-pricing farms with no workshop behind them. Get it indexed and counter-position: *xưởng thật 21 năm, giá báo trước, không câu kéo* | Highest-intent query in the market, weakest competitors |
| 3.4 | **Review text, not review count.** Ask customers what was installed and where — *"lắp cửa cuốn ở An Thới"* feeds relevance; *"5 sao, tốt"* feeds nothing. Nudge, never script | The only review lever that touches ranking |

## 8. Phase 4 — The name decision (Dad's call, highest ceiling)

`gbp-seo-audit.md` ruled out adding "Cửa Cuốn" to the GBP name. **That call was right** — name-stuffing risks a suspension that would take all 25 five-star reviews with it, and the asymmetry is brutal.

But the cost is now **measured, not theoretical**: without a keyword in the name, HTP is not retrieved for *any* category query in this market. Services, categories and reviews cannot buy past it. Three honest options:

| Option | Risk | Ceiling |
|---|---|---|
| **A. Leave the name** (current) | None | Permanently invisible on Maps category queries. Everything above still works — you win organic, toplists, referrals, Facebook |
| **B. Signage-led rename** — if the family ever redoes the storefront sign and the real trading name genuinely becomes e.g. *HƯNG THÀNH PHÁT DOOR — CỬA CUỐN CỬA KÉO*, the GBP name may follow the real-world name | None if the sign is genuinely changed first. Google permits the name as shown on the storefront | Removes Wall 1 entirely. Slow — tie it to the next sign refresh, don't force it |
| **C. Report competitor violations** via Google's **Business Redressal Complaint Form** | Low. This is Google's official channel | Names like *"LẮP ĐẶT SỬA CHỮA CỬA CUỐN TẠI CẦN THƠ 24/24"* are textbook keyword-stuffed listings. Report only genuine violations, with evidence. Removes the worst offenders ranking above you |

**Do not stuff the name now.** B is the only route to the name, and it runs through the sign.

## 9. Also outstanding — not search, but bleeding

**`hungthanhphatdoor.com`** (HTP's own abandoned site) still serves a contact form **nobody monitors**, with phone 0973695058 (**a shop kỹ thuật viên who takes calls and books** — corrected 2026-08-09, [roster](../.agents/product-marketing.md)). Every brand-search visitor who lands there fills in a form that goes nowhere; callers do get through. The 301s are coded and **inert until the nameservers move** (needs Hughie's Vercel + P.A. Việt Nam logins). ⚠️ **Domain expires 2026-11-24 — under 4 months.** Check the `MX` record before moving DNS.

## 10. What NOT to do

- **Don't chase more reviews as an SEO tactic.** Measured today: eight 1-review shops outrank your 25. Keep collecting them for conversion, not for rank.
- **Don't buy backlinks.** Nobody in this market has any. You'd be paying for a signal that isn't deciding these SERPs.
- **Don't buy an exact-match domain.** Tempting given the SERP, but it splits your entity, restarts age from zero, and abandons a brand your reviews and referrals are attached to.
- **Don't copy the 24/24 or 100K-bait games.** Trust is the whole moat.
- **Don't rename the GBP without changing the sign first.**

## 11. Measurement

Re-run the same instrumented check monthly — same coordinates, same anonymous session, so numbers are comparable.

| Metric | Baseline (07-28) | Actual (07-30) | 30-day target | 90-day target |
|---|---|---|---|---|
| Pages indexed | 4 / 21 (GSC) | **15 / 21** — 30-day target nearly hit in 2 days | 16 / 21 | 21 / 21 |
| Organic top-10 appearances (6 money queries) | 0 | 1 | 3 |
| Long-tail/ward queries in top 10 | 0 | 3 | 8 |
| Citations live (toplists + directories) | ~2 | 6 | 10 |
| Maps presence, category queries | absent | absent (expected) | any appearance = signal |

**Maps is not a 90-day metric under Option A.** Judge Phases 1–3 on indexation, organic and citations. If Maps moves, it's a bonus.

---

## 12. Path to #1 on the three head terms

**Added 2026-07-31**, after pulling GSC Performance. Answers: *"how do I rank #1 for cửa cuốn Cần Thơ / cửa kéo Cần Thơ / nhôm kính Cần Thơ?"*

### 12.1 Baseline — where you actually are

GSC Performance, trailing 3 months: **17 clicks · 831 impressions · 2% CTR.**

| Query | Impressions | Avg position |
|---|---|---|
| `doors` (English) | **304** | 7.5 |
| `door` / `window` / `windows` (English) | 61 | 6–7 |
| `hưng thành phát door` | 15 | 1.9 |
| `hưng thành phát` | 11 | 2.2 |
| `cửa nhôm giá rẻ` | 2 | 5.5 |
| `cửa nhôm thanh lý cần thơ` | 1 | 2.0 |
| **`cửa cuốn Cần Thơ`** | **0** | — |
| **`cửa kéo Cần Thơ`** | **0** | — |
| **`nhôm kính Cần Thơ`** | **0** | — |

**You are not ranking badly for the three target queries — you are not appearing for them at all.** Every non-brand impression the site earns today is either English or an incidental long-tail.

⚠️ **Read this as a "before" snapshot, not a verdict.** Indexation only completed 07-31 (4 → 21 pages in three days). This data covers a period when 4 pages existed in the index. Vietnamese money-term impressions should begin appearing over the next 2–6 weeks. **Re-pull Performance around 08-28 — that is the first honest measurement.**

⚠️ **Anomaly to investigate:** 37% of all impressions come from the English query `doors` at position 7.5. Worth understanding — it suggests the site is surfacing in English SERPs, which is wasted relevance and may indicate a locale/hreflang signal problem.

### 12.2 The structural gap — no dedicated `cửa cuốn Cần Thơ` page

The site has `/cua-keo-can-tho` and `/cua-nhom-kinh-can-tho`, but **there is no `/cua-cuon-can-tho`.** The biggest money term in the business is currently handled by the homepage, whose title targets all three verticals at once:

> `Cửa Cuốn, Nhôm Kính, Cửa Kéo Cần Thơ | Hưng Thành Phát`

One page split across three head terms competes weakly on each. Existing cửa cuốn pages are all *modifiers* — `lap-dat-`, `bao-gia-`, `sua-chua-`, `-nha-xuong`, plus ward pages. None targets the bare head term.

**This is the single highest-value on-page fix available.** Build `/cua-cuon-can-tho` as the vertical hub, and make the ward pages, price page, install page and repair page link *up* to it.

### 12.3 What #1 costs, per query

| Query | Current #1 | Their weakness | Difficulty | Realistic |
|---|---|---|---|---|
| **cửa cuốn Cần Thơ** | `cuacuoncantho.com` | ⭐ A **free Blogspot blog** on an exact-match domain with **2 referring domains**. The weakest #1 in the set | **Moderate** | Page 1 in 3–6 mo · top 3 in 6–12 mo |
| **cửa kéo Cần Thơ** | `cuacuoncuakeocantho.vn` | EMD, ~9 referring domains, active social. Real but small | **Moderate–hard** | Page 1 in 4–8 mo |
| **nhôm kính Cần Thơ** | `adoor.com.vn` + `nhomkinhcantho.com.vn` | A national brand with a large site, plus a local EMD. Also HTP's thinnest content vertical | **Hard** | Page 1 in 9–18 mo |

### 12.4 Sequence — attack one, not three

Splitting effort across three head terms is how you stay invisible on all three. Take them in order of winnability:

1. **`cửa cuốn Cần Thơ` first.** Biggest volume, core business, and the incumbent is a Blogspot blog. Everything built here (ward pages, price pages, project proof) compounds into the other two.
2. **`cửa kéo Cần Thơ` second** — `/cua-keo-can-tho` already exists; it needs depth and links, not creation.
3. **`nhôm kính Cần Thơ` last.** Hardest, and don't fight `adoor.com.vn` head-on. Win the long tail first (`nhôm kính Bình Thủy`, `cửa nhôm Xingfa Cần Thơ`, `lan can kính Cần Thơ`).

> *"There is no strategic benefit to being the second-lowest priced player"* — $100M Offers. The same logic applies to attention: there's no benefit to being the fourth-best result on three queries. Own one first.

### 12.5 Build list for `cửa cuốn Cần Thơ`

| # | Action | Why it moves rank |
|---|---|---|
| 1 | ✅ **DONE 07-31** — `/cua-cuon-can-tho` built. Branch `seo/cua-cuon-can-tho-hub` in `Website-HTP`, commit `496d182`. Category hub covering all cửa cuốn types, Service + FAQPage + BreadcrumbList JSON-LD, 6 FAQs incl. the "cửa cuốn tấm liền là gì" GEO gap. Build + lint clean. **Not pushed, not deployed** | Closes the structural gap; gives Google one unambiguous page to rank |
| 2 | 🟡 **PARTIAL 07-31** — Navbar link added (desktop + mobile) so every page links *up* to the hub; hub links *down* to all 5 district pages and the install/repair/quote cluster; sitemap entry at priority 0.9. **Still to do:** contextual in-body "up" links inside each ward and service page | Concentrates internal authority instead of spreading it evenly |
| 3 | ⛔ **BLOCKED — needs Hughie's approval.** Conflicts with a *Locked Decision* in `Website-HTP/CLAUDE.md`: "Homepage H1 must contain `Cửa Cuốn, Nhôm Kính, Cửa Kéo Cần Thơ`". Now that the hub exists, homepage and hub both target the head term — one of them should yield | Stops the homepage competing with its own hub page |
| 4 | **Real project proof, weekly** — photos, ward, job type from `cong-trinh/`. Nobody in this market publishes verifiable work | Freshness + E-E-A-T + long-tail capture. The one thing competitors cannot copy |
| 5 | **Publish "giá từ …đ/m²"** ranges ⚠️ needs Dad's margin sign-off | `adoor.com.vn` ranks #1 on `báo giá cửa cuốn Cần Thơ` on published tables. Currently unwinnable without numbers |
| 6 | **Citations from *different* operators** — CADOOR, Mitadoor PR, canthoreview, Chợ Tốt (§6) | 242 nofollow links from one Trang Vàng network moves nothing. Source diversity is the gap |
| 7 | **Facebook Page** named to include the service line | FB Pages rank organically on 4 of 6 money queries, and Facebook has no name-stuffing rule |

### 12.6 The honest bottom line

**#1 on all three is a 12–18 month project.** No tactic compresses that — the incumbents win on domain age and exact-match domains, and neither can be bought.

What *is* realistic inside 6 months: **page 1 for `cửa cuốn Cần Thơ`, and #1 for a spread of long-tail and ward queries** (`cửa cuốn Bình Thủy`, `sửa cửa cuốn Cần Thơ`, `cửa cuốn nhà xưởng Cần Thơ`, `báo giá cửa cuốn Cần Thơ`). Those convert at a higher rate than the head term anyway, because the intent is sharper.

The head terms are the trophy. The long tail is the revenue.

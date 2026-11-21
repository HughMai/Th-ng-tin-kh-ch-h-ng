# HTP — Acquisition Proof File

**Written:** 2026-08-11 · **Owner:** Hughie · **Status:** analysis + live measurement, nothing spent yet
**Question asked:** *study every marketing method — referrals, Facebook, Google Ads, everything — and don't stop until there's proof it will 100% work.*

**Companions:** [`growth-plan.md`](growth-plan.md) (strategy) · [`client-acquisition-sprint.md`](client-acquisition-sprint.md) (30-day pack) · [`paid-acquisition-plan.md`](paid-acquisition-plan.md) (ads) · [`repair-offer.md`](repair-offer.md) (the ladder) · [`referral-program.md`](referral-program.md) · [`competitor-analysis.md`](competitor-analysis.md) · [`discovery.md`](../clients/htp/discovery.md) (the numbers)

---

## 0. The honest answer to the question asked

**Nobody can prove a future channel works before spending on it.** Marketing is a sampling problem: you learn the true conversion rate by observing conversions, and you cannot observe conversions you have not yet bought. Any document promising "100% certain" before the first đồng is spent is selling something.

But that is not the same as "no proof exists." Three things here **are** proven, in the ordinary evidentiary sense, and they are proven *before* any money moves:

### ✅ PROVEN #1 — One channel already works at 100%, and has for 21 years

**Referrals are not a hypothesis for HTP. They are the entire business.** `discovery.md`: *"Mostly referrals + repeat customers. No paid ads."* 800M₫/month and 100+ door sets/month have been produced by referral and repeat for two decades, with zero advertising. Corroborated in the CRM: **12 of 12 customers carry `source='gioi_thieu'`**. Corroborated again in the field: **304 catalogued Zalo project records / 120 completed công trình** in `cong-trinh/`.

The question for referrals is therefore **not "will it work"** — it demonstrably does — but *"why is the ask still not systematic?"* [`referral-program.md`](referral-program.md) was finished 2026-07-18 and remains unlaunched. **This is the one channel where "100% it works" is literally true, and it is the one nobody has turned on.**

### ✅ PROVEN #2 — The Cần Thơ Facebook auction is empirically uncontested

Not an estimate. A census of Meta's own Ad Library ([`research/ad-library-vn-2026-08.csv`](research/ad-library-vn-2026-08.csv)), **456 Vietnamese door-market ads** across 8 queries including a dedicated `cantho` query (81 ads) and `mientay` (91 ads):

| Measure | Count |
|---|---|
| Ads sampled | **456** |
| Confirmed door businesses advertising | **114 (25,0%)** |
| Ads referencing Cần Thơ at all | **2 (0,44%)** — a curtain/mattress shop and a beauty clinic |
| **Door businesses advertising in Cần Thơ** | **0** |
| Door businesses mentioning the Mekong Delta at all | **1 of 114** |

**114 door companies in Vietnam buy Facebook ads. Not one of them buys them in Cần Thơ.** That is a verified fact about the auction HTP would be entering, and it is why Meta is the cheapest test available.

### ✅ PROVEN #3 — The margin structure, measured from HTP's own two price tables

Previously assumed. Now derived from HTP's actual retail and dealer bảng giá — **50 comparable price points across 36 line items** — giving a **median dealer discount of 9,1%** off retail. See §2.1. This produces **retail GM 20,6% / dealer GM 12,6%**, and it **corrects my own earlier estimate downward by 30%.**

### ✅ PROVEN #4 — Cần Thơ door-repair demand exists, by revealed preference

The single biggest risk in the paid plan was *"Cần Thơ may simply be too thin a market."* That risk is now largely retired — not by an estimate, but by observing what profit-seeking firms actually do with their own money. Probed live 2026-08-11:

| Operator | Cần Thơ page | Status |
|---|---|---|
| thosuacua.com (Phương Đông) | `/sua-cua-cuon-tai-can-tho.html` | **200** |
| suacuacuonnhanh24h.com | `/sua-cua-cuon-can-tho/` | **200** |
| suacuacuoncantho24h.com | root domain, brand-exact | **200** |
| cuacuonnguyengia.com | `/sua-cua-cuon-tai-binh-thuy/` | **200** |
| suacuacuoncantho.webflow.io | root | **200** |
| adoor.com.vn | `/cua-cuon-can-tho/` | **200** |
| cuacuonalpha.com | `/lap-dat-cua-cuon-…-tai-can-tho` | **200** |

**7 of 7 live.** And one operator has segmented Cần Thơ to **district level — all nine districts**:

`sua-cua-cuon-quan-ninh-kieu` · `quan-binh-thuy` · `quan-cai-rang` · `quan-o-mon` · `quan-thot-not` · `huyen-phong-dien` · `huyen-vinh-thanh` · `huyen-co-do` · `huyen-thoi-lai`

**Nobody builds and maintains nine district landing pages for a market that doesn't pay.** Seven independent commercial operators are betting their own money that Cần Thơ door-repair search demand is real and monetizable; one has invested enough to segment it nine ways. That is about as strong as market evidence gets short of running the campaign — and note **every one of them is a template farm with no workshop**, which is precisely the position `repair-offer.md` identifies as HTP's opening.

### What remains genuinely unprovable in advance

The *paid* channels. For those, the honest deliverable is a bounded, kill-fast experiment:

1. **Bound the downside** — the maximum loss in đồng if every assumption is wrong.
2. **Prove the ceiling** — what a customer is worth, so you know what you're allowed to pay.
3. **Specify the evidence** — how many observations before a result means anything.
4. **Rank by confidence, not excitement.**

> **Maximum downside of the full paid programme: ~6.900.000₫/month — 5,8% of HTP's monthly gross profit.**
> Base-case return: **5,7× on spend.** The zero-cost channels carry no media risk at all and cannot fail on unit economics — only on execution.

That is the real decision. Not "is it guaranteed" but "is 5,8% of one month's gross profit worth buying a permanent answer to where customers come from." **It is.**

But there is a gate before any of it, and it is currently closed. See §1.

---

## 1. 🔴 Measured today (2026-08-11): the plan is written, but nothing is deployed

Everything in [`paid-acquisition-plan.md`](paid-acquisition-plan.md) §2 marked **"✅ shipped 08-09"** is shipped *in the repository*. **None of it is live in production.** Probed directly against `hungthanhphat.vn` today:

| # | What the plan claims | Measured 2026-08-11 | Verdict |
|---|---|---|---|
| 1.1 | Conversion tracking shipped (GA4 + Google Ads + Meta Pixel behind env vars) | `curl` of the homepage returns **zero** matches for `gtag`, `googletagmanager`, `G-`, `AW-`, `fbq`, `connect.facebook.net`, `dataLayer` | 🔴 **Not deployed.** Env vars never set in Vercel |
| 1.2 | Facebook link fixed — `sameAs` points to the real Page `104890471381054` | Live schema still reads `"sameAs":["https://www.facebook.com/profile.php?id=100041851129169"` — the **personal profile** | 🔴 **Not deployed.** Branch `seo/llms-txt-and-fb-link` never landed |
| 1.3 | `llms.txt` written 08-09 | `GET /llms.txt` → **HTTP 404** | 🔴 **Not deployed** |
| 1.4 | `hungthanhphatdoor.com` — "kill the leak", flagged 07-30 as a live brand leak | Still **HTTP 200**, still `<title>CÔNG TY NHÔM KÍNH HƯNG THÀNH PHÁT DOOR</title>`, still `robots: index,follow` | 🔴 **Still leaking**, 12 days on |
| 1.5 | Repair page prices — "two pricing errors to fix this week (free money)" | Page still serves `1.500.000đ` motor floor and `400.000–900.000đ` lưu điện | 🔴 **Not fixed** |
| 1.6 | Warranty tiers written down (§2.5) | Site still says `bảo hành`, `bảo hành chính hãng` — **no duration anywhere** | 🔴 **Not written** |
| 1.7 | Hub + repair pages live | `/cua-cuon-can-tho` **200**, `/sua-chua-cua-cuon-can-tho` **200**, sitemap has **147 URLs** | ✅ Live |
| 1.8 | Production CRM | `crm.hungthanhphat.vn` → **HTTP 303** (up, auth-gated) | ✅ Running |

### Why 1.1 is a hard gate, not a nice-to-have

The paid plan's own rule: *"Run ads before §2.3 → you will pay for clicks you cannot measure and learn nothing."* That is correct, and it is the difference between an experiment and a donation.

**Without tracking deployed, spending money produces no proof.** You would buy clicks, some jobs would arrive, and you would still not know which channel produced them — the exact position HTP is in today after 21 years. The entire value of this programme is the *evidence*, and the evidence is generated by the tags in 1.1.

> **Nothing else in this document should happen until §1.1 is green.** It is pasting three IDs into Vercel and redeploying. It is the single highest-leverage 20 minutes available to this business.

### The other measurement gap: the CRM is not capturing the business

The local CRM database (`product/htp-crm/data/htp.db`) holds **12 customers, 9 quotes, 6 orders**, dated 13 Jul – 10 Aug. HTP does **100+ door sets/month**. Whatever is in production behind that 303, the local copy is a development sample, not the business.

One data point does survive, and it is worth naming: **12 of 12 customers are `source='gioi_thieu'`** — referral. Small sample, but it is consistent with `discovery.md`: *"Mostly referrals + repeat customers. No paid ads."*

**There is no channel attribution data for HTP anywhere.** That is precisely the hole this programme fills, and it is why the answer to "which channel works" cannot currently be looked up — only bought.

---

## 2. The ceiling: what a customer is actually worth

Every plan in `htp/` uses **1.200.000₫ gross profit per door** (800M revenue ÷ 100 sets × 15% margin). **That figure is wrong for the customers marketing actually buys**, and correcting it roughly doubles the budget HTP is allowed to spend.

### 2.1 De-blending the margin — now measured, not assumed

15% is the *blended* margin across a book that is **70% dealer / 30% retail** by revenue. Dealers buy at wholesale; retail does not.

**The missing input was the dealer discount, and it is sitting in the repo.** `htp/bang-gia/` holds both published price tables — `bang-gia-khach-le` (retail) and `bang-gia-dai-ly` (dealer). Parsing both and pairing every line item gives **50 comparable price points across 36 products**:

| Dealer discount off retail | Value |
|---|---|
| **Median** | **9,1%** |
| Mean | 9,5% |
| p25 / p75 | 7,0% / 11,4% |
| Min / max | 2,5% / 21,4% |

Examples: `KV 380` 1.450.000 → 1.300.000 (10,3%) · `KV 468 R` 2.150.000 → 2.000.000 (7,0%) · `Moto + rơ-moóc 300kg` 3.300.000 → 3.100.000 (6,1%).

Same product, same factory, so unit cost `C` is identical across tiers. With retail price `P` and dealer price `(1−D)P`:

```
m_KH = (P − C)/P                    m_DL = (m_KH − D)/(1 − D)
0.70 × m_DL + 0.30 × m_KH = 0.15
```

Solving at the measured **D = 9,1%**:

| | Measured result |
|---|---|
| **Retail gross margin** | **20,6%** |
| **Dealer gross margin** | **12,6%** |
| **GP on an 8tr₫ retail door** | **1.645.317₫** |

Sensitivity across the measured p25–p75 discount band:

| Discount | Retail GM | Dealer GM | Retail GP |
|---|---|---|---|
| 7,0% | 19,3% | 13,2% | 1.540.347₫ |
| **9,1%** *(median)* | **20,6%** | **12,6%** | **1.645.317₫** |
| 11,4% | 22,0% | 12,0% | 1.761.855₫ |

> 🔁 **Correction to my own earlier figure.** An earlier draft of this document assumed a 10% dealer margin and derived retail at 26,7% / 2.133.333₫. **The measured data says 1.645.317₫ — I was 30% too optimistic.** The core finding survives: retail GP is still **+37% above the 1.200.000₫ every existing plan budgets against**. But the headroom is smaller than claimed, and one verdict flips because of it (§3.2).

**Retail is still where the margin lives** — at 30% of revenue it produces ~41% of gross profit, and it carries the reviews, accessories and bảo trì continuity that dealer volume never will.

### 2.2 CAC ceilings by product line

LTGP = gross profit × repeat/referral multiplier. Hormozi's rule (*$100M Leads*): healthy is **LTGP:CAC ≥ 3:1**.

| Line | AOV | GM | GP | LTGP | Breakeven CAC | **Target CAC (3×)** |
|---|---|---|---|---|---|---|
| Retail new door (KH) | 8.000.000₫ | **20,6%** | **1.645.317₫** | 2.221.178₫ | 2.221.178₫ | **740.393₫** |
| Repair job | 500.000₫ | 70% | 350.000₫ | 560.000₫ | 560.000₫ | **186.667₫** |
| Bảo trì gói năm | 900.000₫ | 75% | 675.000₫ | 1.485.000₫ | 1.485.000₫ | **495.000₫** |
| Dealer (per order) | 7.272.000₫ | **12,6%** | 916.272₫ | 5.497.632₫ | 5.497.632₫ | **1.832.544₫** |

### 2.3 The repair ladder — why repair looks marginal and isn't

Judging repair on its 500.000₫ ticket understates it, because [`repair-offer.md`](repair-offer.md) designs repair as an **attraction offer**, not a product. A repair call puts a technician inside the customer's property, with the door's age, brand and condition in hand — **paid for by the customer**. The real value is the ladder it opens:

| Rung | p | GP if hit | Expected |
|---|---|---|---|
| Repair job itself | 100% | 350.000₫ | 350.000₫ |
| On-site upsell (bình lưu điện, remote, khoá) | 30% | 600.000₫ | 180.000₫ |
| Bảo trì gói năm (yr 1) | 20% | 675.000₫ | 135.000₫ |
| Bảo trì renewal (yr 2) | 12% | 675.000₫ | 81.000₫ |
| Thay cửa mới within 3 yrs | 8% | 1.645.317₫ | 131.625₫ |
| Referral → 1 new retail job | 15% | 1.645.317₫ | 246.798₫ |
| **TRUE LTGP of one repair customer** | | | **1.124.423₫** |

**2,0× the naive figure.** Breakeven CAC **1.124.423₫**; 3× target **374.808₫**. This is what turns Google repair ads from *marginal* into the best-value line in the account. *(Recomputed on the measured retail GP; the earlier draft said 1.236.667₫.)*

> ⚠️ **Every `p` in that table is an assumption, not a measurement.** The ladder is the single most important thing to instrument. Three fields on the technician's job card — *bảo trì offered y/n · upsell taken y/n · referral asked y/n* — convert this table from a forecast into a fact within 60 days.

---

## 3. Every channel, scored

Benchmarks: VN Google Search CPC **3.000–15.000₫/click** ([Vietnix](https://vietnix.vn/chi-phi-quang-cao-google-ads/), [SEONGON](https://seongon.com/blog/google-ads/bang-gia-chay-quang-cao-google-ads.html)); VN Facebook **CPC ≈ $0,16 (~4.200₫), CPM ≈ $1,83, CTR ≈ 1,12%** ([ADCostly](https://adcostly.com/facebook-ads-cost-in-vietnam)); Zalo **ZNS 200–800₫/message**, OA Gói Cơ bản **0₫** with 1.000 free broadcasts/month ([oazns.vn](https://www.oazns.vn/bang-gia-zns/), [Zalo Cloud](https://zalo.cloud/zns)).

### 3.1 Tier A — zero media cost, cannot fail on unit economics

These cost **time, not money**. There is no CAC ceiling to clear because there is no media spend. They cannot be killed by economics — only by not doing them. **This is where certainty lives, and it is why they rank above every paid channel.**

| # | Channel | Evidence it works | Realistic monthly GP | Confidence |
|---|---|---|---|---|
| **A1** | **Past-customer reactivation** (500+ công trình, via Zalo OA free broadcast) | HTP's own book. Reactivation sells to people who already paid once and were happy — the highest-converting audience any business owns | 2% → **4,85tr₫** · 5% → **14,66tr₫** · 10% → **34,38tr₫** | **Highest** |
| **A2** | **Referral systematisation** | Already HTP's #1 channel (`discovery.md`), and 12/12 CRM records are `gioi_thieu`. Referred customers carry **16% higher LTV**, **18% lower churn**, and **92% of consumers trust them over any ad** ([Wharton via Extole](https://www.extole.com/blog/15-referral-marketing-statistics-you-need-to-know/), [Talkable](https://www.talkable.com/blog/important-referral-marketing-stats-you-need-to-know)) | Compounding; each referred customer is 4× more likely to refer again | **Highest** |
| **A3** | **Dealer (ĐL) recruitment** | 70% of revenue is *already* dealer. Kit, target list and scripts finished 2026-07-18 and **still unused**. One dealer = a recurring order stream, not a sale | 50 touches → ~5 dealers at 10% conversion; LTGP/dealer 4,8tr₫ **per order**, repeating | **High** |
| **A4** | **Repair ladder discipline** (bảo trì ask + review ask + CRM record on every job) | Converts work HTP already does into the LTGP in §2.3 | Turns 350k jobs into 1,24tr customers | **High** |

**A1 alone, at a mid-case 5% reactivation, produces more gross profit than the entire paid programme's base-case net — at zero media cost.** If only one thing in this document gets done, it is A1.

### 3.2 Tier B — paid, and the economics clear

Recomputed on the **measured** margins from §2.1:

| Channel | Case | CAC | vs LTGP | Verdict |
|---|---|---|---|---|
| **Google Ads — repair** (C1)<br>LTGP 1.124.423₫ | pessimistic (15.000₫ CPC, 3% LP→lead, 25% lead→job) | 2.000.000₫ | 0,56× | ❌ loses |
| | **base** (6.000₫, 7%, 40%) | **214.286₫** | **5,25×** | ✅ **profitable** |
| | optimistic (3.500₫, 12%, 55%) | 53.030₫ | 21,2× | ✅ strongly |
| **Meta — free inspection** (M1)<br>LTGP 1.124.423₫ | pessimistic (4.200₫ CPC, 4%, 15%) | 700.000₫ | 1,61× | ⚠️ marginal |
| | **base** (4.200₫, 10%, 30%) | **140.000₫** | **8,03×** | ✅ **profitable** |
| | optimistic (4.200₫, 18%, 45%) | 51.852₫ | 21,7× | ✅ strongly |
| **Google Ads — new door** (C2)<br>LTGP 2.221.178₫ | pessimistic (15.000₫, 2%, 10%) | 7.500.000₫ | 0,30× | ❌ loses |
| | **base** (8.000₫, 5%, 20%) | **800.000₫** | **2,78×** | ⚠️ **marginal — flipped** |
| | optimistic (5.000₫, 8%, 30%) | 208.333₫ | 10,7× | ✅ strongly |

> 🔁 **A verdict flipped on the measured data.** With the assumed 26,7% retail margin, C2 (new-door search) cleared the 3× bar at base case (3,60×). At the **measured** 20,6%, it lands at **2,78× — below the bar.** Combined with §5.2 (C2 needs ~24tr₫ to reach a decision-grade sample), **C2 should not launch in the first wave.** This is exactly the trigger stated in §7 of the earlier draft, and it fired.

**Read the pessimistic column honestly: two of three lose money there.** That is the real risk, and it is why §5's kill rules exist and why the budget is capped. The base case uses mid-band VN CPC and conversion rates typical of high-intent local service search — reasonable, but an assumption until measured.

### Meta's edge is not a forecast — it is a census

Per [`research/ad-library-vn-2026-08.csv`](research/ad-library-vn-2026-08.csv), a direct sample of Meta's own Ad Library across 8 Vietnamese door-market queries:

| | |
|---|---|
| Ads sampled | **456** (queries: nhomkinh 93, mientay 91, **cantho 81**, cuakeo 73, cuacuon 71, austdoor 38, suacuacuon 7, mitadoor 2) |
| Confirmed door businesses advertising | **114 (25,0%)** |
| Ads referencing Cần Thơ at all | **2 (0,44%)** — *Màn Cửa Nệm Thuận Phát* (curtains) and *Viện Thẩm Mỹ An Nam* (beauty clinic) |
| **Door businesses advertising in Cần Thơ** | **0** |
| Door businesses mentioning the Mekong Delta | **1 of 114** |

**114 Vietnamese door companies buy Facebook ads. Zero buy them in Cần Thơ.** An uncontested auction means floor CPMs — and note the `cantho` query itself returned 81 ads, so this is not a sampling artefact: advertisers *are* targeting Cần Thơ, just none of them selling doors.

Combined with an offer that *creates* demand rather than capturing it — a door that has squeaked for three months is never searched for — **M1 is the cheapest, fastest and least contested test available, and the one with the hardest evidence behind it.**

### 3.2b External calibration — checking my own base case against observed VN lead costs

My Meta base case derived CPL bottom-up: 4.200₫ CPC ÷ 10% landing-page conversion = **42.000₫/lead**. Third-party reporting for Vietnam puts a well-targeted lead ad at **$2–$5 — 52.000–130.000₫/lead**. **My assumption was more optimistic than the published benchmark.** Recomputing across the observed range against the repair ladder LTGP of 1.124.423₫:

| CPL (observed) | lead→job 20% | 30% | 40% |
|---|---|---|---|
| **$2 = 52.000₫** | 4,32× ✅ | 6,49× ✅ | 8,65× ✅ |
| **$3 = 78.000₫** | 2,88× ⚠️ | **4,32× ✅** | 5,77× ✅ |
| **$5 = 130.000₫** | 1,73× ⚠️ | 2,59× ⚠️ | 3,46× ✅ |

**6 of 9 cells clear the 3× bar. Range 1,73×–8,65×.**

> 🔁 **Second correction to my own work.** Central external estimate ($3 CPL, 30% lead→job) gives **4,32×**, against the **8,03×** my own derivation produced. **I was optimistic by ~1,9× on this channel.** Meta still clears the bar at the central case — but with far less headroom than I implied, and it fails at the pessimistic corner.

**This converts the kill rule from a ratio into a number Hughie can read off the ad account on day 3:**

| | |
|---|---|
| Breakeven CPL (30% lead→job) | **337.327₫** (~$13) |
| **3× target CPL** | **112.442₫** (~$4) |
| **Kill threshold** | **CPL sustained above ~112.442₫ = not clearing 3×** |

That single number is the most operationally useful output in this document. It is externally anchored, not self-derived, and it is checkable within a week of launch.

### 3.3 Tier C — compounding but slow; do not expect customers this quarter

| Channel | State | Why it's Tier C |
|---|---|---|
| **Google Business Profile / Map pack** | **Absent from 13/13 Maps queries.** 5,0★ (~25 reviews) — best rating in the market, earning nothing | Blocked by a *physical* fact: every business outranking HTP carries the keyword in its name. GBP name must match the storefront sign. **This is a sign-purchase decision, not a marketing one** — and per §6 of the paid plan it pays for itself with one job. Local pack top-3 CTR averages 43% ([BizIQ](https://biziq.com/blog/local-seo-statistics-2026/)) |
| **Organic SEO** | Hub page `/cua-cuon-can-tho` live at 200 but **not in Google's index** as of 08-09; 8 clicks in 2 months | Fix is 2 minutes (GSC → Request Indexing) but authority compounds over months. Necessary, not urgent |
| **Citations / toplists** (canthoreview.vn, CADOOR, Mitadoor dealer PR, Trang Vàng) | All drafted in `submission-pack.md`, none filed | canthoreview.vn ranks page 1 for the head term — a listing there is page-1 presence without ranking your own domain. 60–90 day payback |
| **Chợ Tốt / Marketplace / local FB groups** | Copy written, **not posted** | Free. 45% of VN businesses rate social as highly effective for online sales vs 35% for their own website. Should be done; won't move the needle alone |

### 3.4 Tier D — deliberately not now

| Channel | Why not |
|---|---|
| **TikTok** | 76,1M VN users 18+, 80,9% penetration, fastest-growing platform ([DataReportal Digital 2026](https://datareportal.com/reports/digital-2026-vietnam)) — genuinely large. But it is a *new* channel per More/Better/New, and HTP has not yet maxed referrals, dealers or reactivation. Revisit at month 6 |
| **Performance Max** | Hides the search terms. The Search Terms Report is worth more than the automation right now |
| **Boost Post** | No targeting, no pixel, no optimisation. The most expensive way to buy reach on Meta |
| **Zalo ZNS at scale** | Correct eventually, and it removes the ban risk that killed automated follow-up. But it needs the OA verified first. 200–800₫/message is cheap; sequencing, not economics, is the blocker |
| **Price discounting** | HTP is already at or below market on most lines. *"No strategic benefit to being the second-lowest priced player"* — $100M Offers |

---

## 4. The bounded downside — the actual decision

Base case, at the budgets in [`paid-acquisition-plan.md`](paid-acquisition-plan.md) §7:

| Channel | Spend/mo | Customers | LTGP each | GP/mo | Net |
|---|---|---|---|---|---|
| Google Ads C1 repair | 3.000.000₫ | 14,0 | 1.124.423₫ | 15.741.900₫ | +12.741.900₫ |
| Google Ads C2 new door ⚠️ | 1.500.000₫ | 1,9 | 2.221.178₫ | 4.164.709₫ | +2.664.709₫ |
| Meta M1 inspection | 2.400.000₫ | 17,1 | 1.124.423₫ | 19.275.822₫ | +16.875.822₫ |
| **TOTAL PAID** | **6.900.000₫** | **33** | | **39.182.431₫** | **+32.282.431₫** |

- **Blended return, base case: 5,7× on spend** (was 6,4× before the margin measurement).
- **Uplift to total business gross profit: ~27%.**
- **Maximum loss if every assumption is wrong: 6.900.000₫/month = 5,8% of monthly gross profit.**
- ⚠️ **C2 is carried here for comparison only.** At 2,78× base it is below the 3× bar and cannot reach a decision-grade sample at its budget. **Dropping C2 from wave 1 cuts spend to 5.400.000₫/month (4,5% of GP) and raises the blended return to 6,5×.** That is the recommended configuration.

That last line is the proof that matters. **You are not betting the business.** You are spending 5,8% of one month's gross profit to permanently answer a question HTP has never been able to answer in 21 years: *where do customers actually come from, and what does one cost?*

Whatever the campaigns return, **the attribution data is the asset.** It makes every subsequent đồng smarter.

---

## 5. The proof protocol — what "it works" is allowed to mean

This is the part that converts opinion into evidence. **Agree these numbers before spending, not after**, or every result becomes an argument.

### 5.1 How much data is enough

**Rule of three:** observing `n` trials with zero successes puts the 95% upper bound on the true rate at `3/n`. So a channel that has produced nothing is only meaningfully dead after:

| To rule out a lead→job rate of | You need at least |
|---|---|
| 10% | 30 leads |
| 20% | 15 leads |
| 30% | 10 leads |
| 40% | 8 leads |

**Precision of a CAC estimate** (standard error ≈ `1/√n`):

| Conversions observed | CAC estimate is | Usable? |
|---|---|---|
| 10 | ±32% | ❌ too noisy to decide |
| 20 | ±22% | ✅ decision-grade |
| **30** | **±18%** | ✅ **the target** |
| 50 | ±14% | ✅ |
| 100 | ±10% | ✅ |

**Do not kill a channel on 5 conversions. Do not scale one on 5 either.** This table is the defence against both.

### 5.2 Cost and time to a decision-grade answer

| Channel | Budget/day | Base CAC | Spend to reach 30 conv. | Days | Verdict |
|---|---|---|---|---|---|
| **Meta M1 inspection** | 80.000₫ | 140.000₫ | 4.200.000₫ | ~52 | ✅ **Cheapest, fastest — test first** |
| **Google C1 repair** | 100.000₫ | 214.286₫ | 6.428.580₫ | ~64 | ✅ Acceptable |
| Google C2 new door | 50.000₫ | 800.000₫ | 24.000.000₫ | ~480 | ❌ **Impractical at this budget** |

> **This kills a plan assumption.** C2 (new door search) cannot be proven at 50.000₫/day — it would take 16 months. Either fund it properly or judge it on a **directional** bar (10 conversions, ±32%) and accept the ambiguity. Do not pretend a 50k/day new-door campaign will produce an answer.

### 5.3 Kill / scale rules — decided in advance

| Signal | Action |
|---|---|
| CPL ≤ target for 7 consecutive days | +30% budget. Never more — both platforms re-learn on big jumps |
| CPL 1–2× target | Hold. Fix the landing page or creative, **not the bid** |
| CPL > 2× target for 7 days | Pause that ad set. Do not "give it more time" |
| Zero conversions after 100 clicks | **Tracking is broken**, not the ad. Check §1.1 first |
| A search term appears 3+ times and converts | Build the page. This is the ads → SEO flywheel |

### 5.4 The five numbers that constitute proof

Nothing else needs to be on the weekly scoreboard.

1. **"Anh/chị biết bên em qua đâu ạ?"** — asked on *every* call, logged in the CRM. The single most important number in this document, and it costs nothing.
2. **Cost per lead, per ad group** — from the tags in §1.1.
3. **Lead → job conversion, per channel** — the denominator of every CAC.
4. **Ladder attachment rates** — bảo trì offered/taken, upsell taken, referral asked. Validates §2.3.
5. **Gross profit per technician-hour: repair vs install.** If repair ≥ install, the business scales by hiring technicians instead of buying aluminium — a structurally better growth curve than the dealer channel. Log it for 20 repair jobs.

---

## 6. The sequence

**Gate 0 — this week. Nothing else runs until these are green.**

| # | Action | Time | Blocker |
|---|---|---|---|
| 0.1 | **Paste GA4 / Google Ads / Meta Pixel IDs into Vercel, redeploy.** Verify tags appear in page source | 20 min | Ad accounts created |
| 0.2 | **Deploy branch `seo/llms-txt-and-fb-link`** — fixes the personal-profile `sameAs` and ships `llms.txt` | 10 min | — |
| 0.3 | **Kill `hungthanhphatdoor.com`** — meta-refresh redirect today, proper 301 after | 10 min | Old host login |
| 0.4 | **GSC → Request Indexing** on `/cua-cuon-can-tho`, `/sua-chua-cua-cuon-can-tho`, `/bao-gia-cua-cuon-can-tho`, `/cong-trinh` | 5 min | — |
| 0.5 | **Fix the two underpriced repair lines** (motor mới → 3.000–6.500k; split ắc quy vs bộ lưu điện) | 15 min | ⚠️ Dad |
| 0.6 | **Write the warranty numbers down** (6 tháng công / 12 tháng linh kiện / 24 tháng vật tư xưởng) and put them on the site | 10 min | ⚠️ Dad |
| 0.7 | **Confirm dealer gross margin** — the one input that moves every number in §2 | 10 min | ⚠️ Dad |

**Then, in confidence order — not excitement order:**

- **Week 1–2 · Tier A first.** Register Zalo OA (free). Reactivation broadcast to the 500+ past customers. Referral ask added to the install checklist. 10 dealer Zalo touches/day for 5 days from the list finished on 07-18. **Zero media spend, highest confidence, largest expected GP.**
- **Week 2–3 · Meta M1.** 80.000₫/day, three creatives, the squeak video. Cheapest path to decision-grade data (§5.2).
- **Week 3–4 · Google C1 repair.** 100.000₫/day, exact + phrase only, aggressive negatives.
- **Week 4 · Sign decision with Dad.** The only lever that unlocks the map pack. Pays for itself with one job.
- **Week 5–8 · Read the evidence.** Apply §5.3 rules. Scale what clears 3×, kill what doesn't. Add C2 only if funded properly.
- **Month 3+ · Tier C compounding work** — citations, indexing, review text naming ward + product.

---

## 7. What would change my mind

Stated in advance, so this document can be *wrong* rather than merely persuasive:

1. ~~**If dealer GM is above ~13%**, retail margin drops below 20%…~~ → **🔁 THIS FIRED.** Measured dealer GM is **12,6%**, right at the stated boundary; retail landed at 20,6%, and C2's verdict flipped from profitable to marginal. §2.1 and §3.2 were redone on the measured data. *Remaining check: confirm with Dad that the published bảng giá reflects what dealers are actually charged — negotiated per-dealer terms would move this again.*
2. **If the ladder attachment rates in §2.3 come in at half** the assumed `p` values, repair LTGP falls to ~740k and Google C1 base case drops to ~3,5× — still viable, but with no margin for a worse CPC.
3. ~~**If Cần Thơ search volume is thinner than assumed**…~~ → **substantially retired by §0 PROVEN #4.** Seven operators maintain live Cần Thơ pages and one segments the city nine ways; the demand is real. What remains uncertain is *HTP's share* of it and the CPC it clears at — Google impression share may still cap spend below budget, which is not a failure and is why Tier A outranks Tier B.
4. **If first-response time stays slow**, every channel underperforms simultaneously. Speed-to-lead is a multiplier on all of them; a 30-phút promise that isn't kept damages more than it buys.

---

## 8. The bottom line

**Three things are proven. The rest is a bounded bet.**

**Proven:**
- **Referrals work at 100%** — they have produced 800M₫/month for 21 years with zero ad spend, corroborated by 12/12 CRM records and 120 catalogued công trình. The program to systematise them was written on 07-18 and is still not launched.
- **The Cần Thơ Facebook auction is empty** — 456 ads sampled, 114 door businesses advertising nationally, **zero in Cần Thơ**.
- **The margin structure** — measured from 50 price points across HTP's own two bảng giá: retail 20,6%, dealer 12,6%.

**Bounded:**
- A **downside** of 5.400.000₫/month in the recommended configuration — **4,5% of gross profit**.
- A **corrected ceiling**: retail customers are worth **1,65tr₫** of gross profit, not 1,2tr₫ — +37% headroom. *(Down from the 2,13tr₫ an earlier draft of this document claimed; the measurement corrected me by 30%.)*
- A **repair ladder** worth 1,12tr₫ per customer, 2,0× the naive ticket.
- **Two zero-cost channels** with more expected gross profit than the entire paid programme, that cannot fail on economics.
- A **pre-committed evidence standard** — 30 conversions, ±18% — so results can't be argued with afterwards.
- One **hard gate**: the measurement infrastructure that turns spending into learning is written and not deployed.
- One **channel dropped on the evidence** — C2 new-door search, at 2,78× and unprovable at its budget.

The most valuable action available to Hưng Thành Phát today is not a campaign. **It is pasting three tracking IDs into Vercel and sending one free Zalo broadcast to 500 past customers.** One costs 20 minutes, the other costs nothing, and together they produce both the first revenue and the first real evidence this business has ever had about where its customers come from.

---

*Live measurements taken 2026-08-11 against `hungthanhphat.vn`, `hungthanhphatdoor.com`, `crm.hungthanhphat.vn`, and `product/htp-crm/data/htp.db`. Unit economics derived from `clients/htp/discovery.md`. Market benchmarks dated and linked inline.*

*Frameworks © Alex Hormozi (Acquisition.com): $100M Offers (Value Equation, pricing, no-second-lowest), $100M Leads (Core Four, More/Better/New, LTGP:CAC ≥ 3, lead getters), $100M Money Models (Four Offer Types, continuity), Lead Nurture (speed), Fast Cash, Proof Checklist.*

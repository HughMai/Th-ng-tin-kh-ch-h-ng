# Cần Thơ Venture Analysis — 5 businesses, roasted

**Date:** 2026-07-31
**Question asked:** Given HTP and the relationships around it, what's the opportunity to start my own business in Cần Thơ instead of managing my parents' company?
**Method:** desk research (verified, sourced below) + `/roast` 5-persona council (Contrarian, Expansionist, Logician, Researcher, Buyer) + Judge verdicts.

---

## 0. The finding that reframes the whole question

The brief handed to the council said "two months selling to Australian electricians, zero clients." That was wrong, and I verified it against the repo:

- `outreach/leads.md` — 9 leads. Every row: `Status = new`, `Touches = 0`, `Replied? = N`, sourced `2026-05-22`. **Ten weeks. Zero contacts.**
- `clients/prospects.csv` — 35 researched prospects. `call_test_result` and `form_test_result` columns: **empty on every row.**

There was no failed sales campaign. There was a lead tracker, a tier system, a scoring rubric, an `/outreach` skill and a `build-crm.py` dashboard — built for a campaign that was never run.

**Consequence:** every strategic conclusion drawn from "Australia didn't work" rests on n = 0. The binding constraint has never been measured once.

**Second correction (Logician):** 120M VND/month is *gross profit*, not family income. Back out ~52M in crew wages (6–7 × ~8M) plus showroom, vehicles, transport, powder coating and admin (~20–30M) and the family's real net is **~40–50M VND/month**. Anchoring on 120M biases toward capital-heavy ideas that can't be funded.

**Third correction (Researcher):** Cần Thơ's 2025 GRDP growth came in at **7.23%, missing target by 2.77 points**, with the city citing land-procedure bottlenecks and weak industrial output post-merger. The 10–10.5% 2026 target is an aspiration off a miss, not momentum. The 281,675 tỷ GRDP figure could not be independently verified.

---

## 1. The area — Cần Thơ, 2026

| Factor | Reading | Verified |
|---|---|---|
| Scale | Merged with Hậu Giang + Sóc Trăng 2025 → **4.2M people, 6,361 km²**, GRDP/capita ~85M VND/yr | [baochinhphu](https://baochinhphu.vn/can-tho-danh-gia-tang-truong-2025-va-dat-muc-tieu-grdp-10105-nam-2026-102251206140932413.htm) |
| Growth | 2025 actual **7.23% (missed target)**; 2026 target 10–10.5% | [vneconomy](https://vneconomy.vn/kinh-te-can-tho-nam-2025-khong-dat-muc-tieu-de-ra.htm) |
| Industry | **13 IZs / 3,000 ha / 348 projects / 165,000 tỷ revenue 2025 (+14%)**; **15 more IZs (5,800 ha) planned 2026–30** | [thuonghieucongluan](https://thuonghieucongluan.com.vn/can-tho-giai-doan-2026-2030-se-phat-trien-moi-15-khu-cong-nghiep-a311458.html) |
| VSIP Cần Thơ | 900 ha, USD 3.5B. **Phase 1 only ~28% complete**; first tenant (Bestway, USD 100M, 5,000 jobs) starts Aug 2026. Revenue curve is **2027–28**, not 2026 | [cafef](https://cafef.vn/du-an-khu-cong-nghiep-vsip-du-kien-thu-hut-35-ty-usd-tao-viec-lam-cho-100000-nguoi-hien-co-tien-do-ra-sao-188260320144345759.chn) |
| Roads | Cần Thơ–Cà Mau done Jan 2026; Châu Đốc–Cần Thơ–Sóc Trăng through-traffic 30/6/2026 | [baochinhphu](https://baochinhphu.vn/thu-tuong-thong-xe-toan-tuyen-cao-toc-chau-doc-can-tho-soc-trang-vao-30-6-2026-102251228182908946.htm) |
| Housing | 3,000 social-housing units targeted 2026; 16,900 by 2030 | [baodautu](https://amp.baodautu.vn/can-tho-dat-muc-tieu-co-them-3000-can-nha-o-xa-hoi-trong-nam-2026-d542901.html) |
| Cold chain | 11.8–14% CAGR. Local cold stores ~10,000 t each, **owner-use only, none available for rent** — structurally underbuilt | [imarc](https://www.imarcgroup.com/vietnam-cold-chain-logistics-market) · [baocantho](https://baocantho.com.vn/dau-tu-he-thong-kho-lanh-ton-tru-hang-nong-thuy-san-a13871.html) |
| Tax reform | Thuế khoán abolished 1/1/2026 — **but** tax-free threshold walked up to **1 tỷ VND/yr**, so **~80% of hộ kinh doanh owe nothing and file once a year**. E-filing rate already **99.6%** | [kienthuc](https://kienthuc.net.vn/ho-kinh-doanh-lo-kho-ke-khai-thue-bo-tai-chinh-noi-gi-post1626116.html) |
| Solar | Decree 243/2026 (26/6/2026): surplus-sale cap 20%→50%, price caps removed | [baochinhphu](https://baochinhphu.vn/dien-mat-troi-mai-nha-nang-ty-le-san-luong-dien-du-duoc-phep-ban-len-toi-50-102260627163140525.htm) |
| Fire safety | Decree 105/2025 (1/7/2025): fire-resistant components must be **certified before market circulation** | [oaarc](https://oaarc.vn/tin-tuc/6-diem-moi-nghi-dinh-105-2025-nd-cp.html) |
| Construction labour | Demand +50% in 2026; 400–500k worker/yr national shortfall; 75% untrained | [vacc](https://vacc.vn/nguon-nhan-luc-nganh-xay-dung-kho-khan-va-thach-thuc/) |

### The competitive read for each lane

- **Door software:** already crowded and price-collapsed — QmSoft, KiotSoft, PhuLoiSoft, TPSoft, VZSoft, Adaline, Sapo, MISA eShop, Nhanh.vn. Published prices **137k–370k VND/month**; Sapo runs a listicle of *free* nhôm kính tools; AhaDoor gives away cutting-optimisation software and Excel files. KiotViet: 270k/mo, 300,000+ stores. **Gap:** every one is retail-POS-first; **none models công nợ đại lý** — the actual pain in this trade.
- **Solar:** incumbents are physically in Cần Thơ already — Việt Nam Solar (warehouse, Thốt Nốt), DAT Group (branch, Bùi Quang Trinh), Solar Brano, Vũ Phong (500+ MWp built). Commercial ~8.5–10 triệu/kWp vs retail 12–16 triệu/kWp — a 2x spread is the fingerprint of a price war. Winning model is **zero-capex PPA/ESCO** (SolarBK, Lithaco, ETEK) = a balance-sheet business.
- **Fire doors:** burn testing is **100–200 triệu VND per model**, valid only for that model and lot, re-tested from zero if any component fails. Decree 105/2025 makes this a moat *around incumbents*. Every named manufacturer is Hanoi/HCMC/Bình Dương.
- **High-speed / cold-room doors:** **no certification gate.** Import-dominated (DoorHan, Hörmann via Vinadoo/Vinadock), domestic assemblers in Hanoi/HCMC. 40 triệu → hundreds of triệu per unit. Nearest supply is ~1,800 km away with ~5-week lead times.
- **Bookkeeping:** MISA gifts eShop **free for life** under 1 tỷ; HCMC tax dept signed 29 partners doing free door-to-door onboarding; incumbents publish 300k–3M/mo rate cards; and **accounting services leave the conditional-business list on 1/7/2026**, flooding supply.

---

## 2. The five candidates

| # | Business | Reward | Risk | Why it's a good idea |
|---|---|---|---|---|
| 1 | **Cross-border AI automation studio** (AU/Western SMBs, delivered from Cần Thơ) | 1 client @ USD 2,000/mo = 52.6M VND > family's entire net. 3 clients clears 120M. ~90% margin, ~zero capital, breakeven at 0.1 clients | AU SMB retainer median is $500–1,000/mo, not $2–3k. Upwork clients −6% YoY; AI/ML most saturated category, 5–7% proposal reply. 43% of B2B churn in first 90 days. Buyer wants local presence he deleted by moving | Only idea where the math closes with a customer count one person can physically reach, he owns the client, and no family capital is at risk |
| 2 | **Vertical SaaS for door / nhôm kính workshops** | 97% gross margin, zero CAC via Dad's dealer list, path to purchasing spread + receivables financing | Price band already collapsed to 137–370k. Needs ~240 shops for 120M; warm pool is 100–200; solo onboarding caps it at 40–80. **Dealers won't put real books in software owned by their supplier's son** | The one unserved feature in the whole category is công nợ đại lý, and he has the only production reference site in Vietnam (100+ door sets/month) |
| 3 | **Rooftop solar EPC for Mekong SME factories** | 8 commercial jobs/yr ≈ the family's entire annual gross profit. Decree 243/2026 just re-rated the asset class | 100kWp job = 800–900M of equipment bought before payment; ~440–540M funding gap per project + 10% retention held 12 months. Crew is HTP's constraint, not spare capacity. Roof access is ~5% of the required competence | Real demand, real policy unlock, warm customer list of factory owners HTP has sold doors to for 21 years |
| 4 | **Certified fire-rated + specialty industrial doors** | 300M order × 35% = 105M gross profit — **one order ≈ the family's whole month from 100+ door sets** | Fire doors: 100–200 triệu per burn test per model, 6–18 months pre-revenue, tender terms (90–180 days + retention). The certification moat locks *him* out too | Escapes the 15%-margin dealer squeeze by moving to a channel where specification, not price, decides |
| 5 | **Sổ sách & hoá đơn compliance concierge** | 30/4/2026 legal deadline, ~2M businesses, deepest possible data position | Threshold raised to 1 tỷ → 80% owe nothing. MISA free for life. 99.6% already e-filing. Deregulation floods supply 1/7/2026. Needs a đại lý thuế licence he doesn't hold | The forcing function is real — it's just already been absorbed |

---

## 3. Verdicts

### Idea 1 — Cross-border AI automation studio → **RESHAPE** (confidence: medium)
Best arithmetic on the board against the worst buyer. Every offshore-to-Australia firm that actually sells (Fair Developers, Tech Ops Asia, Mass Outsourcer) leads with "onsite Australian management" — the market has already priced the answer: Western SMBs buy offshore delivery *wrapped in local risk absorption*, which is the exact thing he deleted by moving to Cần Thơ.
**Reshape:** stop selling to end-customers. Sell **delivery capacity to Australian agencies** that already own the client relationship and already carry the risk. Bill the $25–60/hr band with near-zero CAC. Secondary lane: the **Vietnamese-Australian corridor** (~330k people, nail salons/restaurants/bakeries) — the only place his bilingualism is causal, and he's already built a QR ordering app for exactly that customer.
**48-hour test:** work the 9 untouched leads *first* (free, and it's the only way to get a real number on his close rate); then message 20 AU agencies offering white-label delivery with the HTP ERP as the case study.
`Contrarian 3 · Expansionist 8 · Logician 7 · Researcher 6 · Buyer 3`

### Idea 2 — Vertical SaaS for door workshops → **RESHAPE** (confidence: high)
Kill the SaaS company; keep the software. The Buyer's unsaid line is structural and unfixable by product work: *"Đưa sổ cho người bán hàng cho mình là dại"* — handing your books to your supplier is stupid. A dealer will not put real prices, real margins and real receivables into a database owned by his supplier's son. He'll enter fake data or nothing. This also kills the "sell it to the distributor" variant, because the distributor *is* the supplier.
**Reshape:** ship it free to dealers as an HTP perk that exposes only their HTP công nợ line (which they already know HTP sees), and monetise it as **share-of-wallet lock-in on the 560M VND/month dealer channel**, not as 300k/month subscriptions. Same buyer scored 4/10 to pay and **8/10 to use it free**.
**48-hour test:** offer it free to 3 dealers with a written data-isolation clause and see if they enter real numbers by day 14.
`Contrarian 3 · Expansionist 9 · Logician 5 · Researcher 5 · Buyer 4`

### Idea 3 — Rooftop solar EPC → **KILL** (confidence: high)
Internally contradictory: the ticket size that makes it worth doing is the ticket size that makes it unfundable. Each project won deepens the hole until retention clears 12 months later — the textbook way to go bankrupt while profitable, on a business whose real net is 40–50M/month. Every claimed edge is counterfeit: the crew is 100% occupied producing the family's entire revenue, roof access is ~5% of solar competence, and Decree 243 is a starting gun every incumbent also heard. The buyer wants a funded PPA with someone else's balance sheet behind it and scored buying EPC from him **2/10**.
This is the only idea with a mechanism for destroying 21 years of someone else's work. Kill it today, and don't let it return as "just a small 5kWp pilot for one dealer."
`Contrarian 2 · Expansionist 8 · Logician 3 · Researcher 4 · Buyer 2`

### Idea 4 — Industrial doors → **GO, re-scoped** (confidence: medium-high)
**Drop fire doors. Keep high-speed and cold-room doors.** This split is the single best finding of the council. Fire doors sit behind a 100–200 triệu-per-model burn test that Decree 105/2025 just made stricter — a moat built around incumbents and against him. High-speed and cold-room doors have **no certification gate at all**, every supplier is 1,800 km away with 5-week lead times, and the buyer said he'd pay a **5% premium for same-week service** and would take the meeting *starting Monday*.
Structural fit: HTP already rolls steel doors and runs an install crew; cold chain is 11.8–14% CAGR; Sóc Trăng's seafood processing is now inside Cần Thơ; 13 IZs with 15 more planned. And it's the one lane where his software actually attaches — service contracts, uptime monitoring, response SLAs on doors that bleed money by the hour when they fail.
**Start as agent + service, not manufacturer.** Take regional resale/service for an existing brand, build a service book on doors already installed in the Delta, then backward-integrate into fabrication once there's revenue. That fits "no capital."
**48-hour test:** call 10 Delta cold stores and seafood plants and ask one question — "when your high-speed door fails, who comes, and how long do you wait?" Count the answers over 3 days.
`Contrarian 4 · Expansionist 7 · Logician 4 · Researcher 7 · Buyer 7`

### Idea 5 — Compliance concierge → **KILL** (confidence: high)
Every vector moved against it in the last twelve months: the obligation was legislated away for 80% of the target (1 tỷ threshold), the tooling is free for life (MISA "Cất Cánh"), 99.6% already e-file, incumbents with 14 years of local trust publish 300k rate cards, supply floods on 1/7/2026 when accounting leaves the conditional-business list, and he can't legally be the filer of record without a đại lý thuế licence.
And the buyer's unsaid objection is the whole business: *"Chú không sợ làm sổ. Chú sợ làm sổ **đúng**."* — I'm not afraid of bookkeeping, I'm afraid of *accurate* bookkeeping. The neighbourhood accountant's real job is knowing which number to show. A 22-year-old who does it properly hands the client a bigger tax bill and calls it correct.
`Contrarian 2 · Expansionist 4 · Logician 3 · Researcher 2 · Buyer 2`

---

## 4. The contradicting belief

**What he believes:** *"I need to pick the right business to start so I can be independent of my parents' company."*

**What the council says, unanimously and from five different directions:**

**(a) He has never once tested whether a stranger will pay him.** Nine leads, zero touches, ten weeks. He built the sales *system* instead of selling, because building is where he's competent and safe and a cold call is where he isn't. Then he read the silence as market rejection. He is not choosing a business — he is choosing which product to hide inside next. Four of five ideas quietly run on Dad's relationships.

**(b) The thing he thinks is his edge is the thing whose price is collapsing.** Shipping fast with AI made him 5x faster and made ten thousand others 5x faster too. Build capability just stopped being scarce — that's *why* he shipped four systems in three months, and precisely why it can't be a moat. The scarce asset is twenty years of Delta trade relationships, and it isn't his.

**(c) The real contradiction — and the answer to his actual question:** he thinks he's selling solutions. Every one of the five buyers is buying the same thing: **the transfer of risk onto someone who'll still be standing when it goes wrong.** *Who maintains this in year two. Who fixes the inverter in year six. If the inspection fails it's my head. What if HTP sees my books. Who eats it if the tax office comes back.* Five industries, one question: **"Khi có chuyện, ai chịu?"**

Risk absorption is a function of balance sheet, team depth and years survived. He has none of the three. The only risk-absorption capacity available to him is his father's twenty-one years — which means **the independence he wants and the credibility he needs point in opposite directions.** Leaving HTP is exactly what makes four of these five ideas unsellable.

That's the decision, and it isn't "which business." It's whether to spend the next two years *buying* risk-absorption capacity of his own (which starts with making one stranger pay him, and can start today for free), or to compound the capacity that already exists (which means the answer to "instead of managing my parents' business" is *not yet*).

**Two traps on the way:**
1. He will mistake Vietnamese politeness for pipeline. *"Để tui coi lại," "để tui bàn với bà xã," "hôm nào rảnh ghé chơi"* are all no — and because he's the supplier's son, nobody will ever tell him no to his face. Ideas 2 and 3 are therefore the **most** dangerous validation signals on this list, not the least.
2. He is pricing against value; every one of these buyers is pricing against the cheapest visible human substitute — an apprentice's wage, chị Loan's 200k, the niece who studied accounting, the free KiotViet module.

---

## 5. The move nobody proposed

**~25,000 historical door installations sit uncontacted.** 100+ sets/month × 12 × 21 years. `product/htp-crm/import_so_cu.py` and `mau-nhap-so-cu.csv` are sitting half-finished in the repo right now.

He built a Vietnamese-capable AI voice + SMS agent and pointed it at strangers in Australia while a two-decade warm list — attached to a name every one of those customers already trusts, in a city that just grew to 4.2M — sits in paper notebooks.

- Service / upgrade reactivation: 5,000 contactable × 2% × 8M VND ≈ **800M VND** — a full extra month of revenue at zero ad spend.
- It triple-scores: cash now, real conversion data on the speed-to-lead product, and the only case study that would actually sell Idea 1 in Australia.

This is textbook *$100M Leads* — warm outreach to people who already know you is the fastest lead source that exists, and Fast Cash says reactivate the list before buying a single new lead. He built the machine and aimed it at the coldest possible audience.

**Also unpriced:** HTP runs daily on his software and pays him nothing. Even 5M VND/month makes him a paying reference customer with a real invoice.

---

## Council scores at a glance

| Idea | Contrarian | Expansionist | Logician | Researcher | Buyer | Verdict |
|---|---|---|---|---|---|---|
| 1 AI studio (cross-border) | 3 | 8 | 7 | 6 | 3 | RESHAPE |
| 2 Door-trade SaaS | 3 | 9 | 5 | 5 | 4 | RESHAPE |
| 3 Solar EPC | 2 | 8 | 3 | 4 | 2 | **KILL** |
| 4 Industrial doors (re-scoped) | 4 | 7 | 4 | 7 | 7 | **GO** |
| 5 Compliance concierge | 2 | 4 | 3 | 2 | 2 | **KILL** |

# 01b · Fact-check
## Verdict: FIX

Checked 01-researcher.md (as of 2026-10-21) against `python htp-agency/tools/crm_stats.py` on prod-snapshot-2026-10-21.db (the only and newest snapshot), read-only queries on the same file (`mode=ro`), store.py / views.py / templates_vi.py, and the brief files. Both orchestrator corrections (count check and review batch) were re-verified and hold.

| # | Claim (short) | Check | Status |
|---|---|---|---|
| 1 | Count check: 95 = every order; screen shows 61 = 4 cho_san_xuat + 57 dang_san_xuat; 34 dang_lap archived | Toolkit stages 4 / 57 / 34; store.py:1528–1548 (orders_active = stage ≠ dang_lap; orders_completed = dang_lap) | ✅ |
| 2 | Read list: snapshot (14 tables), GOAL.md, .agents/product-marketing.md, store.py, views.py; htp.db not used | sqlite_master = 14 entries (incl. sqlite_sequence); files exist; memory §1 says htp.db is demo | ✅ |
| 3 | 95 orders, 1,594M gross | Toolkit: 95 orders, 1,593.9M | ✅ |
| 4 | value_vnd includes 10% VAT on 82 orders | VAT on 82 of 95 orders; pre-VAT line sum 1,494.2M implies VAT 99.7M (10% of 997M) | ✅ |
| 5 | About 1,494M before VAT at line-item level | Sum of order_items.thanh_tien = 1,494.2M | ✅ |
| 6 | Window 17 Jul → 20 Oct, about 3.1 months | First and last order dates; 96 days inclusive | ✅ |
| 7 | About 30 orders and 510M per month | Toolkit: 498.1M per 30 days over 96 days (memory §3: about 500M). 510 = 1,594 ÷ 3.1 months | ⚠️ time-window difference, not decision-changing. Use 498M (about 500M) |
| 8 | Monthly: Jul 23 / 393M · Aug 21 / 401M · Sep 23 / 545M · Oct 28 / 255M | Toolkit by month: 23 / 393.2 · 21 / 400.8 · 23 / 544.5 · 28 / 255.4 | ✅ |
| 9 | Average 16.8M, median 9.1M | Toolkit: avg 16.8M, median 9.1M | ✅ |
| 10 | 51 orders (54%) under 10M = 17% of value | 51 orders (53.7%); value share 17.2% | ✅ |
| 11 | 4 orders of 50M or more = 576M (36%) | Toolkit 576.3M (36%) | ✅ |
| 12 | Without those 4, base is flat at 225–280M per month | Excluding ≥50M: Jul 224.8 · Aug 280.3 · Sep 257.1 · Oct 255.4 | ✅ |
| 13 | October: 28 orders in 20 days, pace about 43 | 28 orders in 1–20 Oct; 28 ÷ 20 × 31 = 43.4 | ✅ |
| 14 | Oct smallest median ticket (8.1M) vs 12.9M in Aug | Oct median 8.08M ✓. Aug median is 13.57M (21 orders; the 11th value). 12.9 is the mean of the 10th and 11th values (12.25 and 13.57) | ❌ Aug median is 13.6M |
| 15 | Brief: about 800M per month and 100+ door sets per month | clients/htp/discovery.md:14–15 (800M/month, 100+ sets); .agents/product-marketing.md:182 (100+ sets/month) | ✅ |
| 16 | CRM shows "about 510M" per month | Same as row 7 | ⚠️ see row 7 |
| 17 | "About 35 door units per month (126 in total)" | Product-column door units = 126 (cửa cuốn 45 + cửa kéo 77 + nhôm kính 4) ✓. By month: Jul 22 · Aug 35 · Sep 38 · Oct 31 (20 days). 126 ÷ 3.1 months = 41. The 35 is the Aug–Oct mean (34.7), an unstated window | ⚠️ window definition. Full-window rate is about 40 per month (39 per 30 days). Use 40 and label the window |
| 18 | About 35–40% of revenue and about 60% of units never reach the CRM | Revenue 510 vs brief 800 → 36% missing. Units about 40 vs 100+ → about 60% missing | ✅ |
| 19 | Products (% by order label): cửa cuốn 30 / 41% · cửa kéo 56 / 32% · khác 8 / 27% · nhôm kính 1 / 0.3% | Counts ✓. Percentages are shares of value (40.5 · 32.3 · 26.9 · 0.25). Shares by orders would be 32 · 59 · 8 · 1 | ⚠️ basis not labelled (values are right). Say "% of value" |
| 20 | "Khác" hides a 5-door Austdoor cửa cuốn job (191M) and a kính mặt dựng + mái tôn project (168M) | Orders 191.00M (KH; 5 cửa cuốn lines under product khac) and 168.37M (ĐL; 6 nhôm/tôn lines; text has "mặt dựng" and "mái tôn") | ✅ |
| 21 | Line mix pre-VAT: cuốn 44% · kéo 32% · nhôm kính/kính/alu 14% · phụ kiện 8% · sửa chữa <1% | Toolkit item mix: cuốn 44.0 ✓ · kéo 31.9 ✓ · nhôm/alu/tôn 12.2 + nhom_kinh 2.1 = 14.3 ✓ · phụ kiện 134.7M = 9.0% ✗ · dịch vụ/sửa 0.5% ✓ | ❌ phụ kiện is 9%. The 8% figure leaves the breakdown at 98% |
| 22 | Brief calls nhôm kính the "#1 revenue line" | .agents/product-marketing.md:59 | ✅ |
| 23 | VAT on 82 of 95 (86%) and 69% of value; KH 64/73, ĐL 18/22 | 82/95 ✓; VAT value 68.8% ✓; KH 64/73 ✓; ĐL 18/22 ✓ | ✅ |
| 24 | KH 73 orders / 1,196M (75%) · ĐL 22 orders / 398M (25%) | Toolkit ✓ | ✅ |
| 25 | "From 13 of 14 dealers" | 14 dealer records, 13 with orders ✓ (records basis). Merged by phone: 12 unique dealer phones, all 12 bought | ✅ records basis. Say so |
| 26 | Brief's "~30/70" KH/ĐL | .agents/product-marketing.md:9 ("~30% KH / 70% ĐL by revenue") | ✅ |
| 27 | Dealer ledger charges (424M) roughly match dealer order value | All-time charges 424.2M = 393.9M tied to orders + 30.3M with no order. Dealer order value 397.9M | ⚠️ 424M includes 30.3M not tied to an order. Order-linked 394M ≈ 398M |
| 28 | By customer ID: 10 of 81 buyers have 2+ orders, worth 34% of revenue | 10 ✓ · 81 ✓ · 34.4% ✓ | ✅ |
| 29 | 8 phone numbers shared across 19 customer records; one phone on 5 KH records | All records: 8 phones across 22 records (toolkit; memory §2 says 22). Records with orders: 21. KH-only with orders: 18. 19 is not reproducible. The 5-record KH phone ✓ (all 5 have orders) | ❌ 22 records (21 with orders) |
| 30 | Merged by phone: 68 real buyers, 15 repeat (22%) = 48% of revenue | 68 ✓ · 15 ✓ (22%) · 47.8% ✓ | ✅ |
| 31 | Median gap between repeat orders is 18 days | Merged by phone: 17 days (27 gaps). By customer record: 18.0 days (14 gaps) | ⚠️ basis: 18 is by record. Merged basis is 17 (not decision-changing) |
| 32 | Top 10 customers = 52% (7 KH, 3 ĐL); top 3 = 33%; top 1 = 13% | By record: 51.6% · 32.6% · 12.8%; KH/ĐL 7/3 ✓. Merged by phone: top 10 = 55.1%; top 3 and top 1 unchanged | ⚠️ basis: 52% is by record. Merged-by-phone (memory standard) = 55% |
| 33 | "Of the 13 dealers who bought, 7 bought only once. One dealer has 5 orders" | By record: 13 dealers, 8 bought once. By phone: 12 dealers, 7 bought once. Max 5 ✓ (second by phone is 4) | ❌ "7 of 13" mixes bases. Use 8 of 13 (records) or 7 of 12 (phones) |
| 34 | "All 82 buyers are tagged gioi_thieu" | 82 gioi_thieu customer records; 81 have orders (buyers by record); 1 has none. The other 5 records are khac | ❌ 81 buyers. 82 is the record count |
| 35 | Intake dropdown has no default selected, so "Giới thiệu" is saved unless changed (views.py:1164) | SOURCE_LABELS lists gioi_thieu first (templates_vi.py:23). Options are built at views.py:1164. The source select (id c_source) at views.py:1215 has no blank or selected option, so the first option is saved | ✅ (the select is at views.py:1215; line 1164 builds its options) |
| 36 | No attribution and no value-per-source data | source_detail filled on 4 of 87 records, all of them leads; no buyer has one | ✅ |
| 37 | Only non-default sources: 5 leads (4 from website form, 1 khác); none converted; two are 63 and 73 days old | 5 KH records, all source khac; 0 orders. source_detail = website on 4 (ages 63, 14, 1, 1). The 73-day lead has no detail | ✅ |
| 38 | Unconverted website-form leads: 5 (2 older than 60 days), 0% converted | 4 website-form leads (ages 63, 14, 1, 1; one over 60 days). The two over-60-day leads are one website lead and one khac lead. 0 orders ✓ | ❌ 4 website-form leads (5 non-referral leads in total) |
| 39 | Cửa cuốn (45 lines): Đài Loan 21 · Úc 17 · Đức 7 | 45 = product-column cua_cuon lines ✓; origins 21 / 17 / 7 ✓. Toolkit item_kind (item-text basis) gives 52 lines: 7 more sit under khac orders, including the 191M job | ⚠️ basis: product column 45 vs item text 52. Say which |
| 40 | Đài Loan mostly 8zem · Úc tole màu 5.2zem · Đức KV 432R / KV 380 | 8zem on 19 of 21 · 5.2zem on 16 of 17 · KV432 4 and KV380 3 of 7 | ✅ |
| 41 | Cửa cuốn colours: xanh 21, kem 19, ghi 5 | mau_sac (45 lines): xanh 21 · kem 19 · ghi 4 + "ghi sần" 1 | ✅ |
| 42 | Median size 3.69 × 3.6 m = 12 m² | Median width 3.69 m ✓, height 3.60 m ✓, median area 12.01 m² ✓. The product of the two medians is 13.3, so the "=" is wrong | ⚠️ wording: write "median area 12 m²" |
| 43 | 33 of 45 are 10–25 m² | 33 ✓ | ✅ |
| 44 | About 600k VND/m² | Median per-line price/m² = 600k ✓. Area-weighted = 781k. Basis not stated | ⚠️ state basis (the two differ by 30%) |
| 45 | Cửa kéo (65 lines / 77 units) | 65 ✓ · 77 ✓ | ✅ |
| 46 | Có lá 41 / Không lá 22 | 41 ✓ · 22 ✓; 2 lines blank (41 + 22 + 2 = 65) | ✅ (add the 2 blanks) |
| 47 | Thickness mostly 1.2ly (14), 1ly (12), 1.4ly (11) | All 65 lines (mau): 1.2ly 16 · 1ly 15 · 1.4ly 13; 21 lines have no thickness. Có lá lines only: 14 · 12 · 6. The 14 and 12 match that subset; 11 matches neither | ❌ use 16 / 15 / 13 (lines) |
| 48 | U colour: kem 20, xanh 17, ghi 10, xám xingfa 7 | U colour from mau_sac: kem 20 ✓ · xanh 17 ✓ · ghi 10 ✓ · xám xingfa 8 ✗ · xám bình thường 6 · trắng 3 · xám kem 1 (65 in total) | ❌ xám xingfa is 8. The list omits 11 lines |
| 49 | Kéo median 9.4 m²; 38 of 65 under 10 m² | Median area 9.44 ✓; under 10 m² = 38 ✓ | ✅ |
| 50 | About 680k VND/m² (kéo) | Median per-line price/m² (qty-weighted) = 680k ✓. Area-weighted 700k; no-qty median 720k | ✅ (basis is median per line. Say so) |
| 51 | Accessories: 33 orders with a cửa cuốn line · 18 motor/remote · 4 battery · 14 motorized without battery | Toolkit accessories: 33 · 18 · 4 · 14 (KH 12, ĐL 2) | ✅ (keyword match on item text, per toolkit) |
| 52 | 104 of 110 cuốn/kéo lines (95%) priced by hand | Product-column lines 45 + 65 = 110; is_manual_price = 104 ✓ | ✅ (item-text basis gives 111 of 117) |
| 53 | 101 quotes: 94 won, 7 lost, 0 open | 101 ✓ · 94 ✓ · 7 ✓ · no open quotes ✓ | ✅ |
| 54 | 91 of 95 orders created the same day as their quote | Toolkit 91 of 95 | ✅ |
| 55 | "93% conversion" is an artifact | 94 / 101 = 93.1% | ✅ |
| 56 | last_contact_date blank on 96 of 101 | 96 blank, 5 filled | ✅ |
| 57 | Lost: 7 quotes / 114M | 7 ✓ · 113.85M ✓ | ✅ |
| 58 | Lost reasons: gia_cao 3, khác 2, blank 2 | Toolkit ✓ | ✅ |
| 59 | Three KH quotes worth 87M lost 15–20 Oct | Lost 15–20 Oct (updated_at): 3 KH, 87.1M ✓. Toolkit's 14-day window gives 4 quotes / 95.3M, adding a quote lost 8 Oct that is order-linked | ✅ (stated window matches) |
| 60 | Two cửa cuốn quotes of 50M and 35M | 49.5M and 35.4M ✓ (both KH cửa cuốn) | ✅ |
| 61 | Two of the three marked gia_cao | 35.4M and 2.2M ✓ | ✅ |
| 62 | One lost quote still linked to an order (data glitch) | 8 Oct, 8.15M, order_id set ✓ | ✅ |
| 63 | 57 orders in dang_san_xuat (median 33 days old, 29 older than 30) | Toolkit 57 · 33 · 29 ✓ | ✅ |
| 64 | Fabrication takes 3–7 days | memory §2 (not a DB field) | ✅ (source: memory §2) |
| 65 | install_date blank on 83 of 95 | 83 ✓ (12 set, all dang_lap) | ✅ |
| 66 | Review, check-in and warranty nudges all require install_date (store.py:1770–1808) | Check-in store.py:1770; expiry 1786–1787; review 1806. Review also needs stage dang_lap, KH, and the REVIEW_ASK_DAYS window (14 per memory §2) | ✅ |
| 67 | "So at most 12 orders can ever trigger them" | 12 orders have install_date today (all dang_lap). Orders entered later with an install_date will also qualify, so "ever" is wrong | ⚠️ write "at most 12 today" |
| 68 | Reviews requested 7 of 95; last 10 Aug; none in 10 weeks | 7 ✓ · 2026-08-10 ✓ · 72 days ≈ 10 weeks ✓ | ✅ |
| 69 | Check-ins 1 · warranty-expiry notices 0 · service calls 0 | 1 · 0 · 0 ✓ | ✅ |
| 70 | All 95 orders show 24-month warranty (the default) | warranty_months = 24 on all 95 | ✅ |
| 71 | Address blank on 85 of 87; email 0; Zalo-linked 0 of 87; every record has a phone | 85 ✓ · 0 ✓ · 0 ✓ · phone blank on 0 ✓ | ✅ |
| 72 | 51 of 73 KH orders fully paid | Toolkit ✓ | ✅ |
| 73 | 9 dealers owe 146.7M | 9 ledger records owe 146.73M ✓. Merged by phone that is 7 dealers | ⚠️ basis: records. Amount ✓ |
| 74 | 7 of them have never logged a payment | 7 records with no payment rows = 6 dealers by phone | ⚠️ basis: records |
| 75 | Their oldest charges are 80–93 days old | The 7 never-paid records: 16, 58, 70, 80, 83, 89, 89 days (range 16–89). All 9 owing records: 16–93 | ❌ 16–89 days |
| 76 | Fridays hold 31% of orders | 29 of 95 = 30.5% | ✅ |
| 77 | 2 Oct alone has 9 | 9 ✓ (2 Oct 2026 is a Friday) | ✅ |
| 78 | Sundays have 1 | 1 ✓ | ✅ |
| 79 | created_at is the entry date, not the sale date | Consistent with same-day quote entry (91 of 95) and Friday clustering | ✅ (inference) |
| 80 | 7 line items under 50k VND (one at 2,820 VND) | 7 ✓ (range 500 to 6,355; 2,820 present) | ✅ |
| 81 | "One 0-VND order" | No order or line is 0 VND. Smallest order 3,015 VND; 3 orders under 10,000 VND | ❌ |
| 82 | Repeat / multi-site buyers (merged by phone): 15 buyers · 48% of revenue | As row 30 | ✅ |
| 83 | KH orders never asked for a review: 66 orders / 49 phones; only 16 / 15 installed (dang_lap) | Toolkit: 66 / 49; 16 / 15 ✓. Orchestrator correction re-verified | ✅ |
| 84 | The 16 installed are "ready to ask now" | Stage-eligible. The automatic queue also needs install_date within REVIEW_ASK_DAYS, so the rest need a manual batch (memory §2) | ✅ |
| 85 | "The other 50 are still in production" | 50 = KH never-asked orders at stage cho_san_xuat or dang_san_xuat. That is the CRM stage; memory §2 says stages lag and many are probably installed | ⚠️ say "CRM stage: in production (may be installed)" |
| 86 | Motorized cửa cuốn, no backup battery: 14 orders; attach 4 of 33 | 14 ✓ (KH 12, ĐL 2) · 4 of 33 ✓ | ✅ |
| 87 | One-time dealers: 7 of 13 buying dealers | See row 33 | ❌ see row 33 |
| 88 | Recent lost KH quotes: 3 · 87M (15–20 Oct); 2 marked gia_cao | See rows 59 and 61 | ✅ |
| 89 | Unconverted website-form leads: 5 (2 older than 60 days); 0% converted | See row 38. 0 orders ✓ | ❌ see row 38 |
| 90 | CRM about 510M and about 35 units per month vs brief 800M and 100+ | See rows 7 and 17 | ⚠️ |
| 91 | KH/ĐL 75/25 (CRM) vs brief 30/70 | Rows 24 and 26 | ✅ |
| 92 | Lead source is a UI default; real source unknown | Row 35 | ✅ |
| 93 | Real quote→order rate unknown (unsent and pending quotes not logged) | Consistent with row 54; no unsent-quote data in the snapshot | ✅ |
| 94 | Whether the 8 shared phones are one buyer, a contractor or a family | Not checkable from the snapshot | ⚠️ unverifiable |
| 95 | No competitor or customer-voice data: no service calls, 15 Zalo events, no review text | service_calls 0 ✓ · zalo_events 15 ✓ · no review text in touches ✓ | ✅ |
| 96 | Notes 1: "Source is 100% default" | All 81 buyers are gioi_thieu, and only 4 records carry source_detail. The dropdown default is the likely cause but cannot be proven per record | ⚠️ inference |
| 97 | Notes 1: "the quote pipeline only records wins" | 94 won and 7 lost are both logged (rows 53 and 57) | ❌ losses are logged. What is missing is unsent or open quotes |
| 98 | Notes 1: 87% of orders have no install date | 83 / 95 = 87.4% | ✅ |
| 99 | Notes 2: 22% of buyers bring 48% of revenue, with an 18-day median | 22% ✓ · 48% ✓. 18 days is by record; merged gives 17 (row 31) | ⚠️ basis |
| 100 | Notes 3: 66 KH never asked, 14 motorized without battery, 3 lost quotes worth 87M "from this week" | 66 ✓ · 14 ✓ · 87M ✓. 15–20 Oct spans last week (today is Wed 21 Oct) | ⚠️ wording |
| 101 | Privacy scan, all five campaign files | Phone patterns (0 followed by 9 digits, +84, spaced variants): no hits in any file. Name patterns: no hits in 01-researcher.md. Outside 01: honorific examples with first names at 03-writer.md:73 and 04-strategist-review.md:15 | ❌ outside 01. Those two files need FIX (replace with placeholders, or confirm they are not customers) |

## Fixes required (only if FIX)
- Row 14: Aug median ticket 12.9M → 13.6M (Aug 2026: 21 orders; the 11th value is 13.57M; 12.9 is the mean of the 10th and 11th).
- Row 21: phụ kiện share 8% → 9% (134.7M of 1,494.2M pre-VAT, crm_stats item mix). Breakdown: cuốn 44 · kéo 32 · nhôm kính 14 · phụ kiện 9 · dịch vụ/sửa 0.5 · unlabelled 0.3.
- Rows 33 and 87: "7 of 13 dealers bought once" → 8 of 13 dealer records, or 7 of 12 dealer phones (merged). Pick one and label it. "One dealer has 5 orders" stands.
- Row 75: the 7 never-paid dealer ledger records are 16–89 days old (16, 58, 70, 80, 83, 89, 89), not 80–93. The 80–93 range belongs to the older owing records in the wider group of 9.
- Row 29: shared phones → 8 phones across 22 customer records (21 with orders), not 19.
- Row 34: "All 82 buyers" → "All 81 buyers (customer records with orders) are gioi_thieu. 82 is the number of gioi_thieu records (one has no orders)."
- Rows 38 and 89: website-form leads → 4 (source_detail "website"; ages 63, 14, 1, 1). Non-referral leads total 5 (4 website form + 1 khác, 73 days old). "Two older than 60 days" applies to the five together.
- Row 47: kéo thickness (lines): 1.2ly 16 · 1ly 15 · 1.4ly 13; 21 lines have no thickness. Not 14 / 12 / 11.
- Row 48: U colour xám xingfa = 8, not 7. Also state the omitted colours (xám bình thường 6, trắng 3, xám kem 1).
- Row 81: no 0-VND order. Replace with "3 orders under 10,000 VND (smallest 3,015 VND)".
- Row 97: "The quote log holds closed quotes (94 won, 7 lost); unsent and open quotes are not logged."
- Row 101: 03-writer.md:73 and 04-strategist-review.md:15 use first names as honorific examples. Replace with placeholders, or confirm they are not customer names. 01-researcher.md is clean.

Labels required on ⚠️ rows (non-blocking):
- Rows 7, 16, 90: use 498M per 30 days (about 500M), or name the 3.1-month divisor.
- Row 17: "about 35" → about 40 per month (126 units over 3.1 months). If 35 stays, call it the Aug–Oct mean.
- Row 19: say "% of value".
- Row 27: 424M includes 30.3M with no order.
- Rows 31 and 99: median gap is 17 days merged by phone (18 by record).
- Row 32: top 10 = 55% merged by phone (52% by record).
- Row 39: say "45 lines (product column)", or use 52 (item text).
- Row 42: write "median area 12 m²", not "3.69 × 3.6 = 12 m²".
- Row 44: "about 600k" is the median per line; area-weighted is 781k.
- Row 67: "at most 12 today".
- Rows 73 and 74: "9 ledger records (7 dealers by phone)" and "7 records (6 dealers)".
- Row 85: "CRM stage: in production (may be installed)".
- Row 100: "last week", not "this week".

## Unverifiable (Strategist must treat as unconfirmed)
- The 50 KH orders at cho_san_xuat / dang_san_xuat are "still in production": the CRM stage says so, but they may already be installed (memory §2). Family to confirm.
- "Source is 100% default" for every buyer: inferred from the dropdown default. Per-record defaulting cannot be proven.
- The contractor reading of multi-record KH phones ("buying for several sites at retail price"). Also whether the 8 shared phones are one buyer, a contractor or a family.
- CRM completeness: whether dealer orders, small repairs or technician bookings sit off-CRM (about 510M and about 40 units vs 800M and 100+). Hughie to confirm.
- Which KH/ĐL split is right: CRM 75/25 vs brief 30/70. Hughie to confirm.
- Fabrication time of 3–7 days: memory §2 only; not in the snapshot.
- Real quote→order conversion: no data on unsent or pending quotes.
- 800M/month comes from clients/htp/discovery.md (undated). 100+ sets/month comes from .agents/product-marketing.md. Neither is cross-checked elsewhere.

## Notes for memory
- Units: memory §3 "~35 units/month" is an Aug–Oct mean. Full-window product-column door units are 126 over 96 days, about 40 per 30 days. Suggest "about 40 a month (126 units, 17 Jul–20 Oct)".
- Cửa cuốn basis: product column cua_cuon = 45 lines; crm_stats item_kind gives 52 (7 extra sit under khac orders, including the 191M 5-door job). Accessory counts use the 33-order item-text basis. Name the basis in every claim.
- Dealers: 14 dealer records = 12 unique phones (two phones each sit on two records). Ledger: 9 owing records = 7 dealers by phone; 7 never-paid records = 6 dealers.
- Repeat gap and top-10 share: merged by phone gives 17 days and 55%; by record gives 18 days and 52%. Use merged, per memory §2.
- Lead attribution: untagged web leads save as source khac with source_detail "website" (store.py:1899–1900). 4 of the 5 non-referral leads carry it; the 73-day khac lead does not.
- Lost-quote windows: crm_stats "lost in last 14 days" = 4 quotes / 95.3M, including an order-linked quote lost 8 Oct. 15–20 Oct = 3 quotes / 87.1M. One lost DL quote has value 0 (data glitch).
- Monthly median: Aug = 13.6M (21 orders). Take the middle value for an odd count; do not average the two middle values.
- Price per m²: basis matters. Cửa cuốn median per line 600k vs area-weighted 781k; kéo 680k vs 700k.
- Data quality: 3 orders under 10,000 VND (minimum 3,015). 22 of 34 dang_lap orders have no install_date.
- Field map for order_items: kéo thickness is in mau ("1.2ly"); U colour is the "u:" part of mau_sac; lá is in cong_nghe ("Có lá" / "Không lá"); 2 kéo lines have blank cong_nghe.
- crm_stats accessories battery regex includes bare "bình", so it can over-count. Check before quoting "bình lưu điện".

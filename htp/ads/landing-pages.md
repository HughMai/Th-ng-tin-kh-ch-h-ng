# HTP ad landing pages: registry, measurement and test log

**Owner:** Hughie · **Last verified:** 2026-11-14, against Website-HTP `origin/main` `f33fc89` and the live pages · **Built by:** Claude Opus 5.5 (agy check returned FALLBACK, so done on the Claude plan)

**What this is:** the one place that says which ad landing pages exist, what each is made of, which ads send it traffic, how a lead gets credited to it, and every change and test made to it. Plans and their reasons stay in their own docs (§8). This file holds the current state and the history.

**Keeping it true:**
- Any change to an `/lp` page, the template or an ad's destination adds a line to §6.2 in the same session, with the commit.
- Every test gets a card in §7.5 *before* it starts.
- After each deploy, check §2 and the appendix against the live pages, and take a new set of snapshots (§6.3).

---

## 1. The short version

- **14 pages** under `hungthanhphat.vn/lp/*`. All are `noindex`, with no menu, built from one template (`components/lp/AdLanding.tsx`) and one data file (`lib/lp-data.ts`). 10 install pages ask for a Zalo number; 4 repair pages ask for a call.
- **Every Google Ads ad and all 19 sitelinks land on these pages** (since 12/11/2026). Since 15/11 the ads run in two campaigns: `Werich` (Cua cuon, Cua keo, Nhom kinh across miền Tây) and `SUA-CT` (Sua chua within 10 km). The ads and Final URLs are unchanged. See [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md), 2026-11-15 block.
- **A lead can already be traced to its page.** A form lead carries the page and the form's position, a tap carries its position, and each Google Ads form conversion carries the CRM lead id.
- **Not testable yet.** Nothing carries a variant id, and the CRM never learns which ad, sitelink or keyword brought the lead. §5 lists the fixes to make before the first *page* test. Ad tests can start now, because Google Ads reports them itself.
- **At HTP's traffic, test ads before pages, and the template before single pages** (§7.1).

---

## 2. The pages

| ID | Page (`/lp/…`) | Traffic in | Ask | H1 promise, after the keyword | First screen |
|---|---|---|---|---|---|
| LP01 | `cua-cuon-can-tho` | Ad · ad group **Cua cuon** | Zalo form | Lắp Xong, Chạy Thử Mới Trả Tiền | [snapshot](lp-snapshots/2026-11-14/cua-cuon-can-tho.jpg) |
| LP02 | `cua-keo-can-tho` | Ad · **Cua keo** | Zalo form | Lắp Xong, Chạy Thử Mới Trả Tiền | [snapshot](lp-snapshots/2026-11-14/cua-keo-can-tho.jpg) |
| LP03 | `cua-nhom-kinh-can-tho` | Ad · **Nhom kinh** | Zalo form | Lắp Xong, Chạy Thử Mới Trả Tiền | [snapshot](lp-snapshots/2026-11-14/cua-nhom-kinh-can-tho.jpg) |
| LP04 | `sua-cua-cuon-can-tho` | Ad · **Sua chua** | Call | Thợ Đến Trong Ngày, Sửa Xong Mới Trả Tiền | [snapshot](lp-snapshots/2026-11-14/sua-cua-cuon-can-tho.jpg) |
| LP05 | `bang-gia-cua-cuon-can-tho` | Sitelink "Bảng giá cửa cuốn" · Cua cuon | Zalo form (price list) | Biết Giá Cuối Trước Khi Làm | [snapshot](lp-snapshots/2026-11-14/bang-gia-cua-cuon-can-tho.jpg) |
| LP06 | `cua-cuon-nhom-khe-thoang-can-tho` | Sitelink "Cửa cuốn nhôm khe thoáng" · Cua cuon | Zalo form | Đóng Cửa Vẫn Thoáng Gió, Chạy Êm | [snapshot](lp-snapshots/2026-11-14/cua-cuon-nhom-khe-thoang-can-tho.jpg) |
| LP07 | `cua-cuon-nha-xuong-can-tho` | Sitelink "Cửa cuốn nhà xưởng" · Cua cuon | Zalo form | Khổ 3–12m, Lắp Ngoài Giờ Sản Xuất | [snapshot](lp-snapshots/2026-11-14/cua-cuon-nha-xuong-can-tho.jpg) |
| LP08 | `bang-gia-cua-keo-can-tho` | Sitelink "Bảng giá cửa kéo" · Cua keo | Zalo form (price list) | Đã Gồm Vật Tư Và Lắp Đặt | [snapshot](lp-snapshots/2026-11-14/bang-gia-cua-keo-can-tho.jpg) |
| LP09 | `cua-keo-thep-can-tho` | Sitelink "Cửa kéo thép Đài Loan" · Cua keo | Zalo form | Không Cần Motor, Mất Điện Vẫn Mở | [snapshot](lp-snapshots/2026-11-14/cua-keo-thep-can-tho.jpg) |
| LP10 | `lan-can-cau-thang-kinh-can-tho` | Sitelink "Lan can, cầu thang kính" · Nhom kinh | Zalo form | Kính Cường Lực, Trọn Gói 3–5 Ngày | [snapshot](lp-snapshots/2026-11-14/lan-can-cau-thang-kinh-can-tho.jpg) |
| LP11 | `bang-gia-nhom-kinh-can-tho` | Sitelink "Bảng giá nhôm kính" · Nhom kinh | Zalo form (price list) | Đã Gồm Kính 8 Ly Và Công Lắp | [snapshot](lp-snapshots/2026-11-14/bang-gia-nhom-kinh-can-tho.jpg) |
| LP12 | `sua-cua-keo-can-tho` | Sitelink "Sửa cửa kéo" · Sua chua | Call | Sửa Tại Chỗ, Xong Mới Trả Tiền | [snapshot](lp-snapshots/2026-11-14/sua-cua-keo-can-tho.jpg) |
| LP13 | `remote-binh-luu-dien-cua-cuon-can-tho` | Sitelink "Remote, bình lưu điện" · Sua chua | Call | Cúp Điện Vẫn Mở Được Cửa | [snapshot](lp-snapshots/2026-11-14/remote-binh-luu-dien-cua-cuon-can-tho.jpg) |
| LP14 | `sua-motor-cua-cuon-can-tho` | Sitelink "Sửa, thay motor cửa cuốn" · Sua chua | Call | Sửa Được Thì Sửa, Không Ép Thay Mới | [snapshot](lp-snapshots/2026-11-14/sua-motor-cua-cuon-can-tho.jpg) |

- **The other 9 sitelinks** link the ad groups to each other's `/lp` pages: no sitelink lands on its own ad's page (decisions log, 12/11). The exact list lives only in the account (Assets → Sitelinks). Export it into this table at the next account review.
- **Checked daily (17/11):** the daily review's `🔗 Where ads land now` section counts every serving ad and sitelink and names any that lands outside `/lp`. Its `📞 Taps by page` lines mark non-`/lp` pages with their last click date, and add a 🚩 if that click came after 12/11. The `/cua-…-can-tho` rows in that table are clicks from 11–12/11, before the switch, unless they carry a 🚩.
- **Verified in the account (17/11, Landing pages report by day, 10–16/11):** every click on `/cua-nhom-kinh-can-tho` (34), `/cua-keo-can-tho` (14), `/cua-cuon-can-tho` (5), `/bang-gia-cua-keo-can-tho`, `/cong-trinh` and the homepage fell on 10–12/11, none on 13/11 or later. All 8 ads (4 Werich, 4 in SUA-CT) have `/lp` Final URLs, and every sitelink-tagged click since then landed on `/lp`.
- **Keyword:** every H1 opens with the page's keyword ("Cửa Cuốn Cần Thơ — …"), and the closing heading repeats it. The full first-screen copy of each page is in the appendix.

---

## 3. What every page is made of

Phone order, top to bottom. Test cards name these IDs ("change E6 on all install pages").

| ID | Element | Install pages (form) | Repair pages (call) | In code | Tap label (`source`) |
|---|---|---|---|---|---|
| E1 | Brand band, then compact bar | The logo at 88px on a phone (116px until 26/11, which pushed the form button below an iPhone's first screen), "Hơn 20 năm được tin tưởng khắp miền Tây" on one line at 16px, ★ 5.0 · 23 đánh giá Google, call button. Not sticky: once it scrolls away a slim bar (small logo + call) slides in (14/11) | same | `BrandBar`, `CompactBar` | `lp_topbar` |
| E2 | Proof chip | Removed 14/11: the brand band (E1) carries the name and the Google score | — | — | — |
| E3 | H1 | keyword (white) + promise (amber) | same | `keyword`, `promise` | — |
| E4 | Price teaser | one or two "từ …" prices | same | `priceTeaser` | — |
| E5 | Sub-line | the mechanism ("cắt tại xưởng Bình Thủy, nên…") | the symptoms, in the customer's words | `sub` | — |
| E6 | **The ask** | Zalo card: title, hours note, one field, button, 3 ticks, the privacy line (14/11), a review quote | Call button + "Nhắn Zalo — gửi video cửa đang lỗi", 3–4 ticks, hours, a review quote | `ZaloQuoteCard` / `CallButton` + `ZaloButton` | `lp_hero` (card: `lp_form`) |
| E7 | Hero photo | a real job, captioned | same | `hero` | — |
| E8 | Proof wall | a review sentence as the heading, 4 Google reviews, job photos | same | `ProofWall` `#lp-cong-trinh` | `lp_photos` (desktop ask) |
| E15 | The shop (14/11) | Storefront sign photo (old phone numbers retouched out), "Làm cửa cho người miền Tây từ 2005", 2005 → 2022, Mitadoor dealer line, "Nhận lắp toàn miền Tây – Đồng bằng sông Cửu Long", Thắng Võ Minh's review | same | `ShopStory` `#lp-cua-hang` (also on the homepage, without the 2005 line) | — |
| E9 | Promises | **3 ĐÚNG**: đúng giá, đúng vật tư, đúng hẹn | repair promises | `promises` `#lp-cam-ket` | — |
| E10 | Steps | "3 bước, phần của anh/chị chỉ là ghi số Zalo" | "3 bước, từ cuộc gọi đến khi cửa chạy lại" | `steps` `#lp-quy-trinh` | `lp_steps` (desktop ask) |
| E11 | FAQ | 6–8 questions, folded | 5–6 questions | `faq` `#lp-hoi-dap` | — |
| E12 | Closing ask | the same form, ticks, review, hours | call + Zalo, ticks, review | `closing` `#lp-goi-ngay` | `lp_closing` |
| E13 | Mini footer | address, hours, "Phục vụ toàn miền Tây…", privacy | same | `MiniFooter` | `footer` |
| E14 | Phone bottom bar | Zalo-number bar, shown once the hero card scrolls away | call + Zalo bar | `ZaloStickyBar` / `LpStickyBar` | form: `lp_<slug> · thanh dưới`; taps: `sticky_bar` |

Desktop and tablet also get mid-page asks (`lp_photos`, `lp_steps`) and a quote sheet (`lp_sheet`).

**Shared kits:** one edit changes every page that uses the kit, which makes them the natural unit for a test.

| Kit | Used by | Text now |
|---|---|---|
| `AD_FORM` | install pages except bảng giá | `LP_FORM`'s "Ghi số Zalo, 30 phút có giá trọn gói cho cửa nhà mình" / "Nhận giá trọn gói", note "Gửi sau 17:30, 9 giờ sáng mai có giá" (26/11; was "Trong giờ làm việc, 7:30–17:30 mỗi ngày", which `LP_FORM` still shows on the organic pages and /san-pham) |
| `PRICE_FORM` | LP05, LP08, LP11 | "Ghi số Zalo, nhận bảng giá đầy đủ trong 1–2 phút" / "Nhận bảng giá" |
| `in30` (step 1) | the 10 install pages | "Gửi thêm … : trong 30 phút (giờ làm việc) có giá trọn gói." (14/11) |
| `INSTALL_CHECKS` | the 10 install pages | 3 ĐÚNG (14/11): Giá chốt không phát sinh · Sai vật tư, đền 100% hợp đồng · Trễ hẹn lắp, giảm 1% mỗi ngày |
| `REPAIR_CHECKS` | LP04, LP12 | Báo giá trước khi sửa · Không tính phí đi lại trong Cần Thơ · Hư lại trong 30 ngày: sửa lại miễn công (14/11; "sửa xong mới trả tiền" is in their H1) |
| `REPAIR_CHECKS_PAY` | LP13, LP14 | the same three plus "Sửa xong mới thanh toán", which their H1s don't carry |
| `THREE_DUNG` | install pages | the 3 ĐÚNG block, including "trễ hẹn giảm 1%/ngày, tối đa 10%" |
| `FAQ_DEPOSIT`, `FAQ_MATERIALS`, `FAQ_LATE`, `faqWarranty` | install pages | deposit, CO/CQ, late penalty, warranty "theo kỳ hạn tiêu chuẩn của nhà sản xuất" (cửa kéo, nhôm kính, lan can) |
| `FAQ_WARRANTY_CUON` | LP01, LP05, LP06, LP07 | "Nan cửa bảo hành 5 năm; motor và phụ kiện bảo hành 1 năm, tính từ ngày bàn giao…" (Hughie, 14/11) |
| `FAQ_MIEN_TAY` | the 10 install pages | "Có lắp ở các tỉnh miền Tây không?" → toàn miền Tây – ĐBSCL; đo, báo giá miễn phí in Cần Thơ only (14/11) |
| Reviews and wall quotes | install / repair sets | 4 Google reviews each; the wall quote is Cương Trương Kim's (install) or Tien My Vo's (repair) |

**Claims on the first screen and where they stand:**

| Claim | Where | Status |
|---|---|---|
| ★ 5.0 · 23 đánh giá Google | E1, E6 | Matches the Google profile on 10/11. Update it when the count changes. |
| "Hơn 20 năm được tin tưởng khắp miền Tây" | E1, all 14 pages + homepage | Hughie, 14/11 (2005 → 2026 is 21 năm). |
| 500+ công trình | E8 (proof wall), all 14 pages | ⚠️ The 06/11 fact-check banned this count from the ads for lack of records ([`README.md`](README.md)). Off the first screen since 14/11, still on the page. Prove it or remove it before any page test. |
| "Đơn vị đầu tiên sản xuất và lắp đặt cửa cuốn tại Cần Thơ" | E15 (2005 line), LP01 meta description | No source on file. The copy rubric needs one for a claim to be first, and the amended advertising law (in force 1/1/2026) asks for proof of "nhất"-type claims. Keep the 2005 registration on file. |
| "Thợ đến trong ngày" | LP04 H1, repair steps | Confirmed by Hughie for Cần Thơ, 14/11 ([`lp-offer-2026-11-14.md`](lp-offer-2026-11-14.md) §6). |
| 30 phút có giá trọn gói | E6 (LP_FORM), step 1 | Hughie sends the total himself, in working hours (14/11). Everything rests on him answering Zalo all day. |
| Hư lại trong 30 ngày: sửa lại miễn công | Repair ticks, promises, FAQ | Confirmed by Hughie, 14/11: same fault, no labour charge. |
| Trễ hẹn giảm 1%/ngày, tối đa 10% | E6 tick, E9, FAQ | Backed by the công ty contract (`hopdong.py` Điều 3, 12/11). ⚠️ Not on the báo giá yet, so a homeowner has no paper with the date (offer doc §5.3 #2). |
| Bảo hành | FAQ | Cửa cuốn pages: nan cửa 5 năm, motor và phụ kiện 1 năm (Hughie, 14/11). Other pages: "theo kỳ hạn tiêu chuẩn của nhà sản xuất". ⚠️ The CRM báo giá still prints "[XX] tháng" (offer doc §5.3 #1). |
| "xưởng Bình Thủy từ 2005" | removed 14/11 | The shop opened in 2005 at 105 Đường 3/2 and moved to 235–237 Võ Văn Kiệt, Bình Thủy, in 2022 (Session 19). E15 tells it that way. |

---

## 4. How visits, taps and leads are counted

### 4.1 Events

| Event | Fires when | Carries | Sent to |
|---|---|---|---|
| `form_submit` | the CRM has confirmed it received the lead | `source`: `lp_<slug>` (hero card, closing form) or `lp_<slug> · thanh dưới` (phone bar); the CRM `lead_id` as Ads `transaction_id` | GA4 (imported into Google Ads as Primary, count One); native Ads tag if its label is set (value 300.000₫); Meta `Lead` |
| `call_click` | any `tel:` tap | `source`: the nearest `data-track` (§3), else `header` / `footer` / `inline` | GA4 → Ads (value 100.000₫); Meta `Contact` |
| `zalo_click` | any Zalo link tap | the same | the same |

GA4 adds the page URL to every event, so each event belongs to a page.

A tap shows intent, not that a call or chat happened. Real calls aren't recorded anywhere: Vietnam has no Google forwarding numbers. Ask callers where they found HTP, and log it in the CRM.

Code: `lib/track.ts`, `components/LeadClickTracker.tsx`, `hooks/useLeadSubmit.tsx`.

### 4.2 What reaches the CRM with a form lead
- **Fields:** name, phone, `need`, `sourcePage` (the form's `source`), catalog flag, and `utm_source` / `utm_medium` / `utm_campaign` (the first tagged visit, kept 90 days).
- **Only inside the free-text `note`:** gclid / gbraid / wbraid (the latest ad click), `lead_id`, and `landing` (the first tagged page).
- **Not captured:**
  - `utm_content`, so a sitelink lead and an ad lead look the same;
  - the keyword, ad id and match type;
  - any variant id.

Code: `lib/attribution.ts`, `app/api/contact/route.ts`.

### 4.3 Tags on the ads now
- **Ads:** `?utm_source=google&utm_medium=cpc&utm_campaign=<ad group>` (e.g. `sua-chua`).
- **Sitelinks:** the same, plus `utm_content=sitelink` (all 19).

---

## 5. Before the first page test

Ad tests (§7.2) are judged inside Google Ads and can start today. A page test needs these first:

1. **A variant id from end to end.**
   - A `v` URL parameter, set by the Google Ads experiment's Final URL suffix, picks the variant the `/lp` page renders.
   - It is stored in `lib/attribution.ts`, sent in every `trackLead` call, and sent with every lead.
   - Without it, neither GA4 nor the CRM can tell A from B.
2. **Which ad, sitelink and keyword.**
   - Add `utm_content` and `utm_term` to `Attribution` and to the `/api/contact` schema.
   - Set an account-level Final URL suffix with ValueTrack, e.g. `kw={keyword}&mt={matchtype}&ad={creative}`, and capture it the same way.
   - Sitelinks keep `utm_content=sitelink`.
3. **Real CRM columns** for `landing`, `v` and the fields above, instead of text in `note`, so leads can be grouped by page, variant and ad.
4. **GA4 custom dimensions** (Admin → Custom definitions, event scope) for `source`, and later `v`. Parameters that aren't registered don't appear in reports.
5. **The baseline** in §6.1, recorded before anything else changes.

Settle the "500+ công trình" claim (§3) at the same time.

---

## 6. History

### 6.1 Baseline

| Window | Scope | Numbers | Source |
|---|---|---|---|
| 7–10 Nov 2026 (before `/lp`) | whole account | 253 impressions · 34 clicks · CTR 13.4% · ₫324,642 · 44 GA4 sessions · 16 engaged (36%) · 19 s average · 2 lead taps (1 call, 1 Zalo) · 0 forms | [`conversion-plan-2026-11-11.md`](conversion-plan-2026-11-11.md) §1 |
| 10 Nov 2026 | ad positions | Cua keo #1 (only advertiser) · Cua cuon #3 of 3 · Sua chua #3 · Nhom kinh not showing ("low Ad Rank", no competitors) | [`market-research-2026-11-10.md`](market-research-2026-11-10.md) |

**After the rebuild, 13–27 Nov 2026:** fill this in on 28/11.

| Page | Ad clicks | Sessions | Engaged % | `form_submit` | `call_click` | `zalo_click` | CRM leads | Quotes | Jobs |
|---|---|---|---|---|---|---|---|---|---|
| LP01 cửa cuốn | | | | | | | | | |
| LP02 cửa kéo | | | | | | | | | |
| LP03 nhôm kính | | | | | | | | | |
| LP04 sửa cửa cuốn | | | | | | | | | |
| LP05–LP14 (sitelinks, together) | | | | | | | | | |
| **All** | | | | | | | | | |

**How to pull it:**
- **GA4:** Explore → Free form. Rows: *Landing page + query string*. Columns: *Event name*. Filter: *Session source / medium* = `google / cpc`. Metrics: *Sessions*, *Event count*.
- **Google Ads:** clicks per final URL.
- **CRM:** leads whose `note` contains `landing:/lp/…` (until fix 3 in §5), then their quotes and orders.

### 6.2 Change log

| Date | Change | Pages | Where |
|---|---|---|---|
| 2026-11-10 | Account restructured into 1 campaign `Werich` with 4 ad groups; broad keywords paused | — | Google Ads ([`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md) note of 10/11) |
| 2026-11-11 | GA4 `form_submit`, `call_click`, `zalo_click` imported as Primary conversions | — | Google Ads (runbook note of 11/11) |
| 2026-11-12 | First 4 ad pages; Zalo catalog form site-wide | LP01–LP04 | `710d4ea` |
| 2026-11-12 | 10 sitelink pages; catalog terms for motor, bình lưu điện, free measuring | LP05–LP14 | `8c3a03d`, `4f63964`, `8af8039`, `678c786` |
| 2026-11-12 (evening) | 4 ads' Final URLs moved to their own `/lp` page; 19 sitelinks rebuilt onto `/lp` pages with `utm_content=sitelink`; contract Điều 3 gets the late penalty | all | Google Ads; CRM `hopdong.py` ([decisions log](../../decisions/log.md), 12/11) |
| 2026-11-13 | Value Equation rebuild: proof chip, H1 = keyword + outcome + time, ticks under every ask, proof wall, 3 steps | all | `02dc893` |
| 2026-11-13 | Price gate: one "từ" price per family; sticky call header | all | `9a70d8d` |
| 2026-11-13 | No price section left on the `/lp` pages | all | `74af0b9` |
| 2026-11-14 (15:25) | Session 19 + the offer pass ([`lp-offer-2026-11-14.md`](lp-offer-2026-11-14.md) §3, no Tết parts), shipped together on Hughie's word before T-2026-00 closed: the brand band (E1) replaces the top bar and proof chip; the shop section with the sign (E15, old phone numbers retouched out); new H1s on LP01–05, LP07, LP11–14; "Chỉ cọc 30%." sub-lines; 30-minute form title and step 1; 3 ĐÚNG ticks; cửa cuốn warranty terms; the miền Tây FAQ; repair ticks with the 30-day re-fix; the privacy line back under every form, at 14px. The homepage got the brand band, the 30-minute hero form and the shop section on the same commit. | all + homepage | `f33fc89` |
| 2026-11-14 (evening) | The logo in E1 and the compact bar links to the homepage (the only way off the page besides call, Zalo, reviews and directions). Photo-wall labels (E8) say "… bên em đã giao và lắp đặt khắp các tỉnh miền Tây". The p67 photo is cửa kéo, not cửa cuốn: off LP07, fixed in the job library. Homepage H1 promise → "Uy Tín, Chất Lượng Hàng Đầu". | all + homepage | `a92bc61` |

### 6.3 Snapshots
- [`lp-snapshots/2026-11-13/`](lp-snapshots/2026-11-13/): the first phone screen (390×844) of all 14 pages as of `74af0b9`.
- [`lp-snapshots/2026-11-14/`](lp-snapshots/2026-11-14/): the same 14 screens as of `f33fc89`, taken from the live site after the deploy.
- They were taken with analytics requests blocked, so they don't count as visits.
- Take a new dated set after every change, at the same size. A test card links the control's snapshot.

---

## 7. How to test

### 7.1 What HTP's traffic can detect
95% confidence and 80% power; traffic at the 7–10 Nov rate, about 1,900 impressions and 250–300 ad clicks a month across the account.

| Test | Detects | Needs, per version | Time at today's traffic |
|---|---|---|---|
| Ad click-through (counts impressions) | 13% → 18% | 822 impressions | ≈ 1 month, all 4 ad groups together |
| Ad click-through | 13% → 15.6% (a 20% lift) | 2,845 impressions | ≈ 3 months |
| Page lead rate (counts clicks) | 5% → 10% | 435 clicks | ≈ 3 months, all pages together |
| Page lead rate | 10% → 15% | 686 clicks | ≈ 4–5 months |
| Page lead rate | 5% → 7.5% | 1,471 clicks | ≈ 10 months |

Three rules follow:
1. **Ads first.** An ad test counts impressions, about 6× more than clicks, so it ends about 6× sooner.
2. **The template, not a page.** Change a shared element or kit (E2–E6, E9, E11, E14, §3) on every install page at once, so all their traffic counts toward one answer. A single sitelink page gets a few clicks a month and will never finish a test.
3. **Only big changes.** At this volume only differences of 1.5–2× show up. Test a different offer, ask or proof, not a synonym in the button.

### 7.2 How to split the traffic
- **Ads:** Google Ads → Experiments → Ad variations. It changes text across all 4 ad groups, splits 50/50 and reports significance. If the option is gone, use a custom experiment with the trial arm's ads edited.
  - A second RSA in the same ad group is not a clean test, because Google's rotation picks a favourite early.
- **Pages:** Experiments → Custom experiment on `Werich`, 50/50, cookie-based split. The trial arm gets the Final URL suffix `v=b` (§5 fix 1). Google reports clicks and conversions per arm; GA4 and the CRM split by `v`.
- **Don't run an ad test and a page test on the same traffic.** Don't change bids, budget or keywords during a test; if one must change, note it on the card.

### 7.3 Rules for every test
- One hypothesis per test, and one element group changed.
- Fix the sample size before starting (§7.1). Run at least 14 days, in whole weeks. Don't stop early because one arm looks ahead.
- **Primary metric:** leads per click per arm (`form_submit` + `call_click` + `zalo_click`).
- **Guardrail:** quotes per lead in the CRM. A variant that brings more junk leads loses.
- No significant difference at the planned sample means keep the control (or the simpler version), and log "no difference". That is a result.
- Seasonal changes, like "lắp trước Tết", can't be split-tested cleanly. Log them in §6.2 as dated changes.

### 7.4 Test card (copy one per test into §7.5)

```
### T-2026-NN · <short name>
- Status: planned / running / done
- Hypothesis: Because <evidence>, changing <element IDs> on <pages> from <control> to <variant> will raise <metric> by about <x>.
- Type: ad (Ad variations) / page (custom experiment, v=b)
- Scope: <ad groups or LP IDs>
- Control: <exact text, or the snapshot link>
- Variant: <exact text, or the snapshot link>
- Primary metric / guardrail:
- Sample per arm / expected end date:
- Start · end · commits:
- Result per arm: impressions or clicks, leads, rate; quotes
- Decision and follow-up:
```

### 7.5 Test log

| ID | Dates | What | Result | Decision |
|---|---|---|---|---|
| T-2026-00 | 14/11 → 28/11 (restarted) | The 13/11 rebuild (`02dc893`, `9a70d8d`, `74af0b9`) and the 14/11 offer pass (`f33fc89`) as one change, on all 14 pages | A before/after comparison, not a split test: the 14 days before 13/11 against 14/11–28/11 (§6.1). The rebuild was live alone for one day only, so its own effect can't be separated from the offer pass. | — |

### 7.6 First candidates

| # | Type | Idea | Element | Source |
|---|---|---|---|---|
| 1 | Ad | Name the two-step offer in headlines: "Nhận bảng giá qua Zalo trong 1–2 phút" | ad text | [video review](video-review-2026-11-13.md) hack 6 |
| 2 | Ad | Second opinion: "Đã có báo giá chỗ khác? Gửi Zalo, bên em xem giúp" | ad text | [swipe file](lp-swipe-file-2026-11-13.md) H1 |
| 3 | Page (template) | The ask: "gửi ảnh cửa + kích thước qua Zalo" against today's card title | E6 | swipe file move 2 |
| 4 | Page (template) | The "câu nên hỏi trước khi đặt cửa" checklist above 3 ĐÚNG | E9 | swipe file move 1 |
| 5 | Page (template) | Ba/mẹ's photo and two sentences in their own words, in the proof wall | E8 | swipe file move 3 |

---

## 8. Related docs
- **Why the pages are built this way:** [`conversion-plan-2026-11-11.md`](conversion-plan-2026-11-11.md), [`sitelink-landing-plan-2026-11-12.md`](sitelink-landing-plan-2026-11-12.md), [`lp-hormozi-rebuild-2026-11-13.md`](lp-hormozi-rebuild-2026-11-13.md), [`price-gate-2026-11-13.md`](price-gate-2026-11-13.md).
- **What to try next:** [`lp-swipe-file-2026-11-13.md`](lp-swipe-file-2026-11-13.md); the scorecard against Sabri Suby's video, [`video-review-2026-11-13.md`](video-review-2026-11-13.md).
- **Account setup and conversions:** [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md). The daily search-term review: [`agent/README.md`](agent/README.md).
- **Code (Website-HTP):** `lib/lp-data.ts`, `components/lp/AdLanding.tsx`, `lib/track.ts`, `lib/attribution.ts`, `app/api/contact/route.ts`, `hooks/useLeadSubmit.tsx`.

---

## Appendix A: each page's first-screen copy now (`f33fc89`, read from the live pages on 14/11)

| ID | H1 | Price teaser (E4) | Sub-line (E5) | Form title (E6) | FAQ |
|---|---|---|---|---|---|
| LP01 | Cửa Cuốn Cần Thơ — Lắp Xong, Chạy Thử Mới Trả Tiền | Giá niêm yết từ 500.000đ/m² — đã gồm vật tư và công lắp | Chỉ cọc 30%. Cửa cắt tại xưởng Bình Thủy, thợ của xưởng mang đến lắp. Báo giá bao nhiêu, lắp xong trả đúng bấy nhiêu. | LP_FORM | 7 |
| LP02 | Cửa Kéo Cần Thơ — Lắp Xong, Chạy Thử Mới Trả Tiền | Giá niêm yết từ 540.000đ/m² — đã gồm vật tư và công lắp | Chỉ cọc 30%. Thép, nhôm, inox làm tại xưởng Bình Thủy, thợ của xưởng mang đến lắp. Báo giá bao nhiêu, lắp xong trả đúng bấy nhiêu. | LP_FORM | 8 |
| LP03 | Cửa Nhôm Kính Cần Thơ — Lắp Xong, Chạy Thử Mới Trả Tiền | Vách kính từ 1.200.000đ/m² · cửa sổ từ 2.000.000đ/m² | Chỉ cọc 30%. Đo tận nơi, gia công tại xưởng Bình Thủy theo đúng số đo. Báo giá bao nhiêu, lắp xong trả đúng bấy nhiêu. | LP_FORM | 8 |
| LP04 | Sửa Cửa Cuốn Cần Thơ — Thợ Đến Trong Ngày, Sửa Xong Mới Trả Tiền | Sửa remote từ 100.000đ · sửa motor từ 300.000đ | Motor cháy, cửa kẹt giữa chừng, remote không ăn, lò xo yếu: phần lớn sửa xong ngay tại chỗ, kể cả cửa nơi khác lắp. | call | 5 |
| LP05 | Bảng Giá Cửa Cuốn Cần Thơ — Biết Giá Cuối Trước Khi Làm | Từ 500.000đ/m² · motor + remote từ 3.300.000đ/bộ | Giá/m² chưa gồm motor, bình lưu điện, khóa và VAT. Báo giá bên em ghi đủ từng khoản, chốt rồi không phát sinh. | PRICE_FORM | 8 |
| LP06 | Cửa Cuốn Nhôm Khe Thoáng Cần Thơ — Đóng Cửa Vẫn Thoáng Gió, Chạy Êm | 17 mẫu nan khe thoáng · từ 1.450.000đ/m² | Lỗ thoáng dập sẵn trên nan nhôm công nghệ Đức. Chọn mẫu có gioong hoặc lông nheo giữa các nan thì cửa chạy êm, bớt ồn. | LP_FORM | 7 |
| LP07 | Cửa Cuốn Nhà Xưởng Cần Thơ — Khổ 3–12m, Lắp Ngoài Giờ Sản Xuất | Tole siêu trường từ 800.000đ/m² · tole Đài Loan từ 500.000đ/m² | Chỉ cọc 30%. Cửa cắt tại xưởng Bình Thủy cho nhà xưởng, kho hàng, garage xe tải; lắp 1–2 ngày, bên anh/chị không phải dừng việc. | LP_FORM | 9 |
| LP08 | Bảng Giá Cửa Kéo Cần Thơ — Đã Gồm Vật Tư Và Lắp Đặt | Từ 540.000đ/m² — đã gồm vật tư và công lắp | Tính theo m² (rộng × cao), chưa VAT. Bảng giá ghi rõ từng độ dày, có lá và không lá; đã chốt giá thì không phát sinh thêm. | PRICE_FORM | 8 |
| LP09 | Cửa Kéo Thép Cần Thơ — Không Cần Motor, Mất Điện Vẫn Mở | Từ 540.000đ/m² — đã gồm vật tư và công lắp | Không có remote để mất, không có bình lưu điện để chai. Gia công tại xưởng Bình Thủy, lắp tại nhà trong 3–5 giờ. | LP_FORM | 9 |
| LP10 | Lan Can, Cầu Thang Kính Cần Thơ — Kính Cường Lực, Trọn Gói 3–5 Ngày | Từ 1.950.000đ/m² mặt lan can · kính cường lực 8–12mm | Kính 8–12mm, lỡ có vỡ cũng chỉ thành hạt nhỏ, không thành mảnh sắc. Gia công theo số đo thực tế, lắp xong trong 1 ngày. | LP_FORM | 9 |
| LP11 | Bảng Giá Nhôm Kính Cần Thơ — Đã Gồm Kính 8 Ly Và Công Lắp | Vách kính từ 1.200.000đ/m² · cửa sổ từ 2.000.000đ/m² | Chưa VAT. Kính mờ, kính hộp báo giá riêng, ghi rõ trước khi làm; đã chốt giá thì không phát sinh thêm. | PRICE_FORM | 9 |
| LP12 | Sửa Cửa Kéo Cần Thơ — Sửa Tại Chỗ, Xong Mới Trả Tiền | Chỉnh ray từ 150.000đ · thay con lăn từ 100.000đ | Kẹt ray, nặng tay, lệch bánh xe, khóa ngang không chốt được: thường xong trong 30–60 phút. | call | 5 |
| LP13 | Remote, Bình Lưu Điện Cửa Cuốn Cần Thơ — Cúp Điện Vẫn Mở Được Cửa | Cài lại remote từ 100.000đ · bình lưu điện báo giá theo loại | Remote bấm không ăn, cúp điện là cửa đứng im vì bình đã chai: thợ đến tận nhà, kể cả cửa nơi khác lắp. | call | 6 |
| LP14 | Sửa Motor Cửa Cuốn Cần Thơ — Sửa Được Thì Sửa, Không Ép Thay Mới | Sửa motor từ 300.000đ · thay motor mới từ 3.300.000đ | Motor cháy, nóng, kêu to, cửa chạy khựng: thợ kiểm tra cuộn dây, tụ, bo mạch ngay tại nhà, kể cả cửa nơi khác lắp. | call | 6 |

On a 390×844 phone the brand band takes the first 225 px, and the hero's submit or call button ends 499–727 px from the top: the ask is still on the first screen on every page.

## Appendix B: each page's first-screen copy before 14/11 (`74af0b9`, the "before" side of T-2026-00)

| ID | H1 | Price teaser (E4) | Sub-line (E5) | Form title (E6) | FAQ |
|---|---|---|---|---|---|
| LP01 | Cửa Cuốn Cần Thơ — Biết Giá Trước, Lắp Tại Nhà 3–5 Giờ | Giá niêm yết từ 500.000đ/m² — đã gồm vật tư và công lắp | Đơn vị đầu tiên làm cửa cuốn tại Cần Thơ, từ 2005. Cửa cắt tại xưởng Bình Thủy, nên giá báo trước là giá chốt. | LP_FORM | 7 |
| LP02 | Cửa Kéo Cần Thơ — Biết Giá Trước, Lắp Tại Nhà 3–5 Giờ | Giá niêm yết từ 540.000đ/m² — đã gồm vật tư và công lắp | Cửa kéo thép, nhôm, inox làm tại xưởng Bình Thủy từ 2005, nên giá báo trước là giá chốt. | LP_FORM | 7 |
| LP03 | Cửa Nhôm Kính Cần Thơ — Biết Giá Trước, Lắp Trong 1–2 Ngày | Vách kính từ 1.200.000đ/m² · cửa sổ từ 2.000.000đ/m² | Cửa đi, cửa sổ, vách kính, lan can: đo tận nơi, gia công tại xưởng Bình Thủy, nên giá báo trước là giá chốt. | LP_FORM | 7 |
| LP04 | Sửa Cửa Cuốn Cần Thơ — Có Mặt Trong Ngày, Báo Giá Trước | Sửa remote từ 100.000đ · sửa motor từ 300.000đ | Motor cháy, cửa kẹt giữa chừng, remote không ăn, lò xo yếu: sửa tại chỗ, cả cửa không do bên em lắp. | call | 5 |
| LP05 | Bảng Giá Cửa Cuốn Cần Thơ — Niêm Yết Theo m², Đã Gồm Công Lắp | Từ 500.000đ/m² · motor + remote từ 3.300.000đ/bộ | Đã gồm vật tư và công lắp, chưa VAT. Motor tính riêng theo bộ, chọn tải theo diện tích cửa. | PRICE_FORM | 7 |
| LP06 | Cửa Cuốn Nhôm Khe Thoáng Cần Thơ — Đóng Cửa Vẫn Thoáng Gió, Chạy Êm | 17 mẫu nan khe thoáng · từ 1.450.000đ/m² | Khe thoáng là lỗ dập trên nan nhôm công nghệ Đức. Mẫu có gioong, lông nheo giữa các nan chạy êm, bớt ồn. | LP_FORM | 6 |
| LP07 | Cửa Cuốn Nhà Xưởng Cần Thơ — Khổ 3–12m, Lắp Trong 1–2 Ngày | Tole siêu trường từ 800.000đ/m² · tole Đài Loan từ 500.000đ/m² | Cho nhà xưởng, kho hàng, garage xe tải, làm tại xưởng Bình Thủy từ 2005. Thi công ngoài giờ sản xuất nếu cần. | LP_FORM | 8 |
| LP08 | Bảng Giá Cửa Kéo Cần Thơ — Đã Gồm Vật Tư Và Lắp Đặt | Từ 540.000đ/m² — đã gồm vật tư và công lắp | Giá theo m² diện tích cửa (rộng × cao), chưa VAT. Thợ đo tận nơi, báo giá rõ từng mục trước khi làm. | PRICE_FORM | 7 |
| LP09 | Cửa Kéo Thép Cần Thơ — Không Cần Motor, Mất Điện Vẫn Mở | Từ 540.000đ/m² — đã gồm vật tư và công lắp | Đóng mở bằng tay, không motor, không mạch điện. Làm tại xưởng Bình Thủy từ 2005, lắp tiêu chuẩn 3–5 giờ. | LP_FORM | 8 |
| LP10 | Lan Can, Cầu Thang Kính Cần Thơ — Kính Cường Lực, Trọn Gói 3–5 Ngày | Từ 1.950.000đ/m² mặt lan can · kính cường lực 8–12mm | Cầu thang, ban công: kính cường lực 8–12mm, tay vịn gỗ hoặc nhôm, gia công theo số đo thực tế tại xưởng. | LP_FORM | 8 |
| LP11 | Bảng Giá Nhôm Kính Cần Thơ — Niêm Yết Theo m², Đã Gồm Công Lắp | Vách kính từ 1.200.000đ/m² · cửa sổ từ 2.000.000đ/m² | Cửa nhôm đã gồm kính trắng 8 ly, chưa VAT. Thợ đo và báo giá tận nơi, miễn phí nội thành Cần Thơ. | PRICE_FORM | 8 |
| LP12 | Sửa Cửa Kéo Cần Thơ — Chỉnh Ray, Thay Bánh Xe Tại Chỗ | Chỉnh ray từ 150.000đ · thay con lăn từ 100.000đ | Kẹt ray, nặng tay, lệch bánh xe, khóa ngang không chốt được: thường xong trong 30–60 phút. | call | 5 |
| LP13 | Remote, Bình Lưu Điện Cửa Cuốn Cần Thơ — Cài Lại Remote Tận Nhà, Thay Bình Bị Chai | Cài lại remote từ 100.000đ · bình lưu điện báo giá theo loại | Remote bấm không ăn, mất điện là cửa đứng im vì bình đã chai: đến tận nhà, cả cửa không do bên em lắp. | call | 6 |
| LP14 | Sửa Motor Cửa Cuốn Cần Thơ — Thợ Đến Trong Ngày, Báo Giá Trước | Sửa motor từ 300.000đ · thay motor mới từ 3.300.000đ | Motor cháy, nóng, kêu to, cửa chạy chậm hoặc khựng: kiểm tra cuộn dây, tụ điện, bo mạch ngay tại chỗ. | call | 6 |

On a 390×844 phone, the hero's submit or call button ends 391–595 px from the top on every page: the ask is always on the first screen.

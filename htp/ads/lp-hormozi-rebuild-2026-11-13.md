# HTP ad landing pages: Hormozi rebuild

**Written:** 2026-11-13 · **Owner:** Hughie · **Built by:** Claude Opus 5.5 (agy check returned FALLBACK, so planned and built on the Claude plan)

**Status:** live 2026-11-13 (Website-HTP `02dc893`, fast-forward from `678c786`). All 14 `/lp/*` pages, which means every page a Google Ads ad or sitelink in `Werich` lands on.

**Source brief:** a breakdown video of Alex Hormozi's landing-page approach (pasted by Hughie 13/11), plus outside research on lead-gen pages that collect a phone number (sources at the end).

**Works with:** [`conversion-plan-2026-11-11.md`](conversion-plan-2026-11-11.md) (why ad-only pages) and [`sitelink-landing-plan-2026-11-12.md`](sitelink-landing-plan-2026-11-12.md) (one page per sitelink). Their rules still hold: the H1 opens with the search or sitelink term, one ask per page, no menu, `noindex`.

---

## 1. What the video says, and what HTP does with it

| Hormozi point | On the HTP pages now |
|---|---|
| 80–90% of the effort goes above the fold: it's the only part every visitor sees, and 90% of his tests are headline or image tests. | The first 360×740 phone screen now holds one element per Value Equation lever (§2). e2e checks the guarantees start on that screen on all 14 pages. |
| **Dream outcome** in the headline: answer "why should I care?" (the "so that" principle). | H1 = search term + the result and its time: "Cửa Cuốn Cần Thơ — Biết Giá Trước, Lắp Tại Nhà 3–5 Giờ". The sub-line gives the reason: "Cửa cắt tại xưởng Bình Thủy, **nên** giá báo trước là giá chốt." |
| **Perceived likelihood**, part 1: proof above the fold, as visual as possible, stacked rather than rationed, never in a carousel. | A Google score + "500+ công trình từ 2005" line before the H1. Below the fold, a proof wall: all 4 real reviews interleaved with 4 real job photos, every one visible. |
| **Perceived likelihood**, part 2: risk reversal, shown as ticks or badges directly under the CTA button. | Three ticked guarantees under every ask: hero card, desktop sheet, closing form; on repair pages, under the call button. |
| **Time delay**: put how fast in the headline or sub-headline. | Times in the H1 ("3–5 Giờ", "1–2 Ngày", "Có Mặt Trong Ngày"), and the form title names the wait: "Ghi số Zalo, nhận báo giá trong 1–2 phút". |
| **Effort & sacrifice**: the sub-headline makes it feel effortless; "how it works" has 3–4 steps, not 5–6. | Steps cut from 4 to 3, titled "3 bước, phần của anh/chị chỉ là ghi số Zalo". Step 3 is "Lắp xong mới trả tiền". |
| Headlines carry the message on their own, because people scan. | "Khách ở Cần Thơ nói gì" → a customer's own sentence: “Đúng tiến độ, dọn dẹp sạch sẽ sau khi hoàn thành”. "Câu hỏi khách hay hỏi" → "Không phải trả hết tiền trước, và những câu khách hay hỏi". |
| Test one thing a week, but only with enough traffic (~40–50k visitors/month). Below that, make bigger changes based on proven practice. | HTP gets ~300 ad visitors a month, so this is the bigger change. No A/B test is possible yet (§5). |

## 2. The first phone screen, top to bottom

1. Logo + call button (header).
2. ★ 5.0 · 23 đánh giá Google · 500+ công trình từ 2005. **Likelihood.**
3. H1: keyword, then outcome + time. **Dream outcome, time delay.**
4. Price teaser (amber), unchanged.
5. One-sentence sub-line: the mechanism, and what the visitor no longer has to do. **Effort.**
6. The ask:
   - Install pages: the form card. "Ghi số Zalo, nhận báo giá trong 1–2 phút", the field and the button, then the ticks:
     - Đo, báo giá miễn phí nội thành
     - Cọc 30%, lắp xong mới thanh toán
     - Sai vật tư, đền 100% hợp đồng
     - (**Risk.**) Under the ticks: the rating and a real review sentence.
   - Repair pages: call button + Zalo, then the ticks:
     - Báo giá trước khi sửa
     - Sửa xong mới thanh toán
     - Không tính phí đi lại trong Cần Thơ

Measured at 360×740: the submit or call button ends at 432–595px on every page, and every tick line fits on one line.

## 3. The 14 headlines

| Page | H1 promise (after the keyword) | Source of the claim on the live site |
|---|---|---|
| cua-cuon-can-tho | Biết Giá Trước, Lắp Tại Nhà 3–5 Giờ | "Lắp tại chỗ khoảng 3–5 giờ"; "Giá đã chốt thì không phát sinh" |
| cua-keo-can-tho | Biết Giá Trước, Lắp Tại Nhà 3–5 Giờ | "Lắp đặt cửa kéo tiêu chuẩn mất 3–5 giờ" |
| cua-nhom-kinh-can-tho | Biết Giá Trước, Lắp Trong 1–2 Ngày | "Cửa đi, cửa sổ tiêu chuẩn lắp trong 1–2 ngày" |
| sua-cua-cuon-can-tho | Có Mặt Trong Ngày, Báo Giá Trước | "kỹ thuật viên có mặt trong ngày" (repair pages, since before 11/11) |
| bang-gia-cua-cuon-can-tho | Niêm Yết Theo m², Đã Gồm Công Lắp | price tables: "đã gồm vật tư và công lắp đặt" |
| cua-cuon-nhom-khe-thoang-can-tho | Đóng Cửa Vẫn Thoáng Gió, Chạy Êm | "cửa đóng rồi gió và ánh sáng vẫn vào nhà"; gioong / lông nheo "chạy êm" |
| cua-cuon-nha-xuong-can-tho | Khổ 3–12m, Lắp Trong 1–2 Ngày | `/cua-cuon-nha-xuong-can-tho`: "khổ 3–12m"; "cửa khổ lớn 1–2 ngày" |
| bang-gia-cua-keo-can-tho | Đã Gồm Vật Tư Và Lắp Đặt | unchanged |
| cua-keo-thep-can-tho | Không Cần Motor, Mất Điện Vẫn Mở | "không motor, không mạch điện, nên mất điện vẫn đóng mở" |
| lan-can-cau-thang-kinh-can-tho | Kính Cường Lực, Trọn Gói 3–5 Ngày | "Thường 3–5 ngày làm việc từ khi đo đến khi lắp xong" |
| bang-gia-nhom-kinh-can-tho | Niêm Yết Theo m², Đã Gồm Công Lắp | "đã gồm công lắp đặt; cửa nhôm đã gồm kính trắng 8 ly" |
| sua-cua-keo-can-tho | Chỉnh Ray, Thay Bánh Xe Tại Chỗ | unchanged; the sub-line adds "thường xong trong 30–60 phút" |
| remote-binh-luu-dien-cua-cuon-can-tho | Cài Lại Remote Tận Nhà, Thay Bình Bị Chai | unchanged |
| sua-motor-cua-cuon-can-tho | Thợ Đến Trong Ngày, Báo Giá Trước | "đến tận nơi trong ngày" |

Nothing new is promised: every claim, time and price was already on the live site. Non-breaking spaces keep each promise breaking at its comma on a 360px phone.

## 4. What the research added

- **Third-party proof beside the form, with a count.** Apexure's SmartRoof teardown puts a Google star badge in the hero CTA area, because it is verifiable while on-page testimonials are self-selected. Its plumbing teardown calls the job count "the most underused trust signal" ("5,400 completed jobs"). → the proof line before the H1.
- **Reviews right before the form.** Apexure places a real, named review directly above the form, "where commitment anxiety peaks". → the proof wall sits before the steps and prices, and a review sentence sits under every form.
- **The ask in three places.** Gutter Guard America puts the estimate CTA in the sticky header, the hero and after the testimonials. HTP already has the hero card, the sticky Zalo bar, the mid-page rows and the closing form.
- **Emergency work calls; planned work fills a form.** Kept: repair pages are call-first, install pages are form-first.
- **Phone fields are abandoned when people don't see why the number is needed** (Zuko; Baymard: 89% type phone numbers in a format other than the one asked for). → the form title says what the number is for and how fast the answer comes. The field already accepts spaces, dots and +84.
- **Don't write "we won't spam you".** In Aagaard's test, "100% privacy – we will never spam you" cut sign-ups by 18.7%. → no privacy promise; a real customer's "tư vấn thật tâm, không ép mua" answers the fear instead.
- **Multi-step forms win at 4+ fields, not at 1.** Most of the claimed lift comes from long forms. HTP's form has one field, so it stays one step.
- **Badges under the CTA:** reported lifts range from a single case study's +30% to a test where a security badge *lowered* conversions. Treat them as directional. They are used here because each tick is a specific, falsifiable promise, not a generic badge.

## 5. What to watch (there is no A/B test at this volume)

- HTP's ad traffic is ~300 visits a month. Telling a 5% page from a 10% page needs ~434 visitors per version, so a split test would take about three months. Judge the rebuild on the same numbers as before: leads per page in GA4 (`lp_form`, `lp_hero`, `sticky_zalo`, `lp_closing`) and the CRM, then cost per won job.
- Compare the 14 days before and after 13/11 per page. Don't change a page again before about 100 clicks.
- The one-test-a-week cadence starts once monthly ad traffic is in the thousands. The first candidates are headline and image, per the video.

## 6. Calls made for Hughie to confirm or reverse

1. **Ticks inside the form card.** On 12/11 Hughie cut the card to title + field + button. The ticks are the video's main above-the-fold change. They are guarantees, not the consent line or sub-title he removed. To undo, drop `checks={page.checks}` in `AdLanding.tsx`.
2. **Form title on the ad pages** says "trong 1–2 phút" instead of "ngay lập tức": a number instead of an adjective, taken from the success message. The site-wide card (`INSTALL_FORM`) is unchanged.
3. **"Có mặt / Thợ đến trong ngày" now leads the repair H1s.** It was already on the repair pages, but the 11/11 plan flagged it as unconfirmed by Dad. If he can't hold it, change the two repair promises in `lib/lp-data.ts` back to "Báo Giá Trước, Sửa Xong Mới Thanh Toán".
4. **Cương Trương Kim's review mentions cửa cuốn and now shows on the cửa kéo and nhôm kính pages too**, as the proof wall shows every real review. Phan Thị Hồng Nhung's stays off: it repeats Cương's sentences almost word for word.

## Sources

- [Apexure: SmartRoof lead-gen page breakdown](https://www.apexure.com/landing-page-examples/smartroof-landing-page)
- [Apexure: Gutter Guard America breakdown](https://www.apexure.com/landing-page-examples/gutter-guard-america-landing-page)
- [Apexure: plumbing repair page breakdown](https://www.apexure.com/landing-page-examples/plumbing-repair-landing-page)
- [Apexure: Service Pros breakdown](https://www.apexure.com/landing-page-examples/service-pros-landing-page)
- [Zuko: optimizing the phone number field](https://www.zuko.io/blog/optimizing-the-phone-number-field-on-forms)
- [Unbounce: failed A/B tests (Aagaard's privacy-line result)](https://unbounce.com/a-b-testing/failed-ab-test-results/)
- [CXL: A/B testing opt-in forms](https://cxl.com/blog/ab-testing-forms/)
- [Zuko: single-page vs multi-step forms](https://zuko.io/blog/single-page-or-multi-step-form)
- [Flint: landing page trust signal statistics](https://www.flint.com/blog/landing-page-trust-signal-conversion-statistics)

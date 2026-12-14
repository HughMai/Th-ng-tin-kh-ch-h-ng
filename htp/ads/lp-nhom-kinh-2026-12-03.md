# Nhôm kính ad page: pick the door, then Zalo (03/12/2026)

**Status:** a localhost sample on Website-HTP branch `feat/lp-nhom-kinh-sample` (worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, not committed). Not deployed, not in any ad. URL: `/lp/cua-nhom-kinh-xingfa-can-tho`.

## Why the current page gets nothing

- `/lp/cua-nhom-kinh-can-tho` took 124 clicks and 0 taps before the ad group was paused (`ads-review-2026-11-25.md`).
- The searchers are still comparing designs: "xingfa" is in 11 of the ad group's search terms, with "cửa đi 2 cánh", "4 cánh" and "kích thước cửa chính 4 cánh".
- The page answers none of that. Its promise, "Lắp Xong, Chạy Thử Mới Trả Tiền", is a cửa cuốn promise (a glass door has nothing to run). The first screen shows no door. The price line leads with vách kính and cửa sổ, and the word Xingfa is missing. The only thing to do is type a phone number.

## What the research says, and how strong it is

| Claim | Evidence | Strength |
|---|---|---|
| The page must repeat what the searcher typed (message match, information scent) | NN/g, [information foraging](https://nngroup.com/articles/information-foraging/) and [wrong scent costs sales](https://www.nngroup.com/articles/wrong-information-scent-costs-sales/); CXL on [message match](https://cxl.com/high-user-engagement/) | Strong as a principle; no door-shop test |
| A few easy steps before the phone ask lift conversion | Vendor figures only: a roofing vendor's 14.2% vs 2.1% ([LanderLab](https://landerlab.io/blog/multi-step-form-for-roofing-leads)), one AC company 7.62% → 13.13% ([case study](https://medium.com/@jenningscreate/case-study-stans-ac-multi-step-form-25ee54cfb5aa)). A review of these numbers finds most have no primary source, and one A/B test found no difference ([splitforms](https://splitforms.com/blog/multi-step-form-vs-single-form), [HubSpot](https://blog.hubspot.com/marketing/multi-step-forms)) | Weak |
| Showing progress already made raises completion | Nunes & Drèze 2006, *Journal of Consumer Research* 32(4) ([abstract](https://ideas.repec.org/a/oup/jconrs/v32y2006i4p504-512.html)). Loyalty cards, not forms | Peer-reviewed, indirect |
| What "good" looks like | Unbounce home improvement: median 2.6%, top quarter 19.5% ([Unbounce](https://unbounce.com/industry/home-improvement/); edition not stated) | Benchmark only |
| Zalo is the right channel for the ask | 80.2 million monthly users, Q1 2026 ([Vietnamnet](https://vietnamnet.vn/en/zalo-can-compete-on-equal-footing-with-foreign-ott-platforms-official-2551092.html)) | Strong |
| The local bar is low | [cuanhomxingfacantho.com](https://cuanhomxingfacantho.com/) (Phú Thành): no prices ("Liên hệ báo giá"), a hotline as the ask, Zalo as a bare icon, "cam kết sản phẩm chính hãng" | Direct look |

Nobody has published a controlled test of "pick a design, then the phone number" for door or window shops. The design rests on message match, which is well supported, and on small first steps, which are plausible. HTP's own numbers have to decide it.

## What the sample does

1. **H1:** "Cửa Nhôm Kính Cần Thơ" + "Sai Vật Tư, Đền 100% Hợp Đồng". The fear a nhôm kính buyer has is a thin or swapped profile, so the promise is the 3 ĐÚNG's đúng vật tư.
2. **Price:** "Cửa đi từ 2.100.000đ/m², gồm kính và công lắp" under the H1, one "từ" price (price gate of 13/11), on one line down to a 360px phone. "Cửa đi" has to stay: vách kính and cửa sổ have their own rates, so a bare "từ 2.100.000đ" would misstate the lowest price. The caption under the photos adds that the glass is 8 ly clear and the price is before VAT.
3. **First screen = the catalogue:** under the heading "Chọn kiểu cửa nhôm hệ Xingfa" (Xingfa is the word the searchers typed), five photos from HTP's own jobs to tap (4 cánh, 2 cánh, cửa sổ, cửa lùa, vách kính) and a sixth tile, "Kiểu khác", that names cửa 1 cánh, kính bản lề sàn and mặt dựng. Both rows end inside a 390×664 iPhone screen.
4. **Size:** the heading names the chosen door ("Cửa đi 4 cánh khoảng bao nhiêu mét?"), with "Đổi kiểu" beside it. Width × height (reads "3,2", "3.2" and "320" as 3,2 m) and số bộ, or "Chưa đo? Thợ đến đo miễn phí trong Cần Thơ". A drawing of the chosen door redraws at the typed size. On a phone, tapping a size field brings the drawing up under the header, so the drawing and both fields stay above the keyboard. No price is calculated.
5. **Zalo:** the site's one-field form. The CRM lead's need names the door: "Cửa nhôm kính · Cửa đi 4 cánh · rộng 3,2 m × cao 2,6 m (khoảng 8,32 m²) · 2 bộ", or "… · chưa đo, nhờ thợ đến đo · …". Once the number is in, all three steps show as done, and the "Ghi số Zalo" prompt and the "Sửa" link go away, leaving the site's usual "Đã nhận số" box.
6. **Copy rules on this page:** "nhôm hệ Xingfa" only, no CO/CQ, no "chính hãng" (Hughie, 03/12). "Đóng mở thử" replaces "chạy thử", as in the 26/11 Meta ad copy (session 76). The ĐÚNG VẬT TƯ card says the quote names the aluminium and its thickness.
7. **Below the hero:** the template's existing sections (dated job photos, reviews, the shop story, 3 ĐÚNG, steps, FAQ with a new Xingfa answer, closing form).

Code: `components/lp/DoorPicker.tsx` (new), `components/lp/AdLanding.tsx` (`PickerHero`), `lib/lp-data.ts` (new entry + `LpDoor`), `components/LeadForm.tsx` (optional `onSent`, so the picker knows the lead went in), `public/picker/vach-kinh-nk33.jpg` (the vách kính tile: job nk33's photo cropped to the glass, because the full photo shows a compactor and a saw on the floor), `e2e/nhom-kinh-picker.spec.ts`, `PRODUCT.md`.

## Decisions waiting

1. **Which URL the ad uses.** Recommended: point the paused Nhom kinh ad group at the new URL and keep the old page as it is, so the old URL stays the fallback.
2. **Dad:** is HTP's "Nhôm Nhập" genuine Xingfa, with papers? Until he says yes, the page says "nhôm hệ Xingfa" only.
3. **Still on the live pages, open since 06/11:** CO/CQ in the 3 ĐÚNG card and in FAQ_MATERIALS (the live nhôm kính page shows both), "500+ công trình" in the proof line, and "Đơn vị đầu tiên… tại Cần Thơ" in the shop story. The sample removes the CO/CQ lines for its own page only. It still shows "500+" and "đầu tiên" because they sit in the shared template.
4. **The quote has to match the promise.** Step 1 tells the visitor the 30-minute price is for the door and size they picked. Whoever answers on Zalo should quote from the lead's need line.
5. **The small uppercase line above the job-photo heading** ("CỬA NHÔM KÍNH BÊN EM ĐÃ LẮP, CÓ NGÀY VÀ NƠI LẮP") is on every ad page. The design review counts it as a defect. Removing it changes the shared template, so it waits for a yes.
6. **The "Kiểu khác" tile has no photo** because HTP has no job photo of a kính bản lề sàn door or a mặt dựng. Take one at the next such job and it can go in.
7. **The website's DESIGN.md** doesn't describe the picker yet (step card, photo tiles, progress strip, door drawing), and it was left unchanged. Two choices come first. The step labels are 13px, a size the type scale doesn't have; 14px may wrap the strip on a 360px phone. The drawing's door handles use the darker amber #F59E0B, which DESIGN.md keeps for icons. Keep both and record them, or fold them into 14px and amber-400. Then this entry can go in:
   > **Ad-page step card (`/lp/*`).** A white card (`rounded-2xl`, soft lift `0 8px 32px rgba(0,0,0,.28)`) on the navy hero. Progress strip of 20px dots: navy with an amber numeral for the current step, emerald-600 with a tick when done, slate-100 ahead. Choice tiles are square photos from HTP's own jobs (12px corners, `brand/10` inset hairline, one-line semibold label), never stock. Drawings are navy lines with brand.200 guides and a brand.50 fill, dashed until the input is valid. Steps change with a 300ms fade-up, turned off under reduced motion. Only "từ" prices; the card never multiplies a size by a price.

## How to judge it

- HTP's volume is too small for an A/B test. Run the new URL on the same ad group and budget and read it after about 150 clicks, which is past the old page's 124 clicks with 0 taps.
- Count leads with source `lp_cua-nhom-kinh-xingfa-can-tho` in the CRM, and compare leads per click with the cửa cuốn pages over the same weeks. The need line shows how many gave a size and how many chose "chưa đo".
- **Not built:** per-step tracking (how many tap a door but never leave a number). The CRM sees finished leads only.
- **Not tried on a real phone yet:** the keyboard step was checked in a browser shrunk to 390×400 to stand in for an open keyboard. Try the size step on an iPhone before the ad goes live.

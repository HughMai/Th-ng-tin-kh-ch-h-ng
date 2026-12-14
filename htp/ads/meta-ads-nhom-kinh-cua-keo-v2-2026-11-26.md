# HTP Meta ads v2: cửa nhôm kính (3) + cửa kéo sắt (4) (2026-11-26)

> **Superseded by v3** ([`meta-ads-nhom-kinh-cua-keo-v3-2026-11-26.md`](meta-ads-nhom-kinh-cua-keo-v3-2026-11-26.md)): Hughie found v2 too wordy with too many claims and asked for plain, photo-led ads in the style of Melbourne Aluminium Windows. Don't upload the v2 PNGs.

**Written:** 2026-11-26 · **Owner:** Hughie · **Built by:** Claude Opus 5.5 (research, copy, layout); images generated in the Gemini web app (Tự động)
**Status:** 7 creatives made, not launched. Replaces v1 ([`meta-ads-nhom-kinh-cua-keo-2026-11-26.md`](meta-ads-nhom-kinh-cua-keo-2026-11-26.md)), which Hughie rejected as unusable. Copy rewritten the same day (second pass, §4) after Hughie found the first v2 copy AI-sounding; images re-rendered.
**Files:** [`creatives/2026-11-26-v2/`](creatives/2026-11-26-v2/) (PNGs, `src/ads.html`, prompts) · data: [`../research/ad-library-nk-keo-world-2026-11-26.json`](../research/ad-library-nk-keo-world-2026-11-26.json)
**Works with:** [`../copy-rubric.md`](../copy-rubric.md) · `Website-HTP/lib/lp-data.ts` (every claim) · `product/htp-crm/app.py` `CATALOG_LINES` (headline routing)

## TL;DR

- **Why v1 failed:** one flyer template (navy header, a raw job photo with ladders and power lines, a logo footer) on every ad; research that collected copy but never looked at how the leaders' ads are designed; and HTP's strongest claim, *lắp xong, chạy thử rồi mới trả tiền*, led none of them.
- **Research:** 835 live ads from 22 exact-phrase Ad Library searches in the UK, Australia, New Zealand, the US, Singapore, Hong Kong, Taiwan, Japan and Korea (26/11), plus v1's list and three expert sources.
- **What the leaders do:** the photo sells, the copy goes in the caption, and the image carries one claim plus one proof (a price, a warranty or review badge, years in business).
- **v2:** AI photos composed with room for the text, one claim per ad, HTP's own colours (espresso and gold from the logo) and the uniform's Barlow Condensed. Every ad is labelled *Ảnh minh họa* and carries one HTP-only claim. Every headline contains "nhôm kính" or "cửa kéo" so the Messenger bot sends the right catalog.

| Ad | Headline on image | Research pattern | HTP claim |
|---|---|---|---|
| N1 | Lắp xong, đóng mở thử rồi mới trả tiền | Photo is the ad (Melbourne Aluminium Windows, 1,899 days) + review badge (New Wave) | Pay after install (rubric lane #1) |
| N2 | Kịp lắp trước Tết | "Bifold doors from £699" (Grosvenor, 296 d) + seasonal deadline | Published price incl. kính 8 ly and công lắp; xưởng 3–5 ngày |
| N3 | Nhôm mấy ly là đủ? | Teach before you sell (Ecostar) + checkable proof (Crimsafe) | CO/CQ, đền 100% hợp đồng (lanes #2, #3) |
| K1 | Khóa cửa rồi, nhà vẫn thoáng | Safe without blocking the breeze (Screen Whiz 431 d, Den Defenders, Affordable Fence) | Từ 540.000đ/m² incl. công lắp |
| K2 | Kéo thử, khóa thử rồi mới trả tiền (on the shop's own signboard) | Talk to the people who build them (Online Security Gates) | Pay after install, 3–5 giờ |
| K3 | Cúp điện cả xóm, cửa vẫn mở được | Demonstration of the benefit (Crimsafe proof style) | No motor, no bình lưu điện (cua-keo-thep page promise) |
| K4 | Chụp gửi bên em, 30 phút có giá | Send us a photo of your old gate (HDDoor, SteelHome) + old gates rust (SteelHome 419 d) | 30 phút có giá trọn gói (lane #4) |

![v2 overview](creatives/2026-11-26-v2/v2-overview.jpg)

## 1. What v1 got wrong

1. **It looked like a flyer.** All seven used the same frame: a navy band with a yellow headline, a job photo in the middle, a white footer with the 3D logo and a giant phone number. The photos showed ladders, wires and reflections. No leader in any market runs that layout.
2. **The research stopped at the words.** v1 quoted long-running captions but never opened the images, so it borrowed claims and missed the design: one clean photo, one claim, one proof.
3. **It buried the best claim.** The copy rubric says to lead with *lắp xong mới trả tiền* (0 of 24 competitors say it), and it is the H1 of both landing pages. v1 used it only in captions.

## 2. What leaders in developed markets run (Ad Library, 26/11)

Days are how long the ad has run, a proxy for an ad that works rather than proof. Links open the ad in the Ad Library.

### Nhôm kính (aluminium windows and doors)

| Pattern | Evidence | Used in |
|---|---|---|
| The photo is the ad; the words go in the caption | [Melbourne Aluminium Windows AU, 1,899 d](https://www.facebook.com/ads/library/?id=389385459331065): one bright room, wall-to-wall glass, no text. [JUST Aluminium UK, 175 d](https://www.facebook.com/ads/library/?id=27595546636717191); [Cozyspace SG, 406 d](https://www.facebook.com/ads/library/?id=773726122149659) | N1, N2 |
| One price on the photo | [Grosvenor Aluminium UK, 296 d](https://www.facebook.com/ads/library/?id=1052620637063884): "Bifold doors from £699 + VAT per leaf" in one green disc. [JUST Aluminium UK, 175 d](https://www.facebook.com/ads/library/?id=2226062421478066): "Ultra-slim bifolds from £495 per leaf". [F1 Aluglass, 98 d](https://www.facebook.com/ads/library/?id=1762333578225996): "From RM59/sqft" + 10-year warranty seal | N2 |
| Big condensed headline + one badge | [New Wave Doors UK, 351 d](https://www.facebook.com/ads/library/?id=3489139131224517): "Built for life. Styled for now." + 25-year warranty + Trustpilot ★★★★★ | N1, all headlines |
| We make it ourselves | [Window Factory NZ, 331 d](https://www.facebook.com/ads/library/?id=858636660235298): "45 years of experience and in-house manufacturing". F1 Aluglass: "terus dari kilang" (straight from the factory). [Window Factory Outlet US](https://www.facebook.com/ads/library/?id=1624266169381164): "since we are the factory" | xưởng Bình Thủy line on every ad |
| Before and after | [Nano-Clear NZ, 134 d](https://www.facebook.com/ads/library/?id=1512727486709782): "From faded to modern" split image | not used (needs real photos) |
| Seasonal deadline | Wynstan AU (Crimsafe dealer): "12 weeks of Christmas". Territory Homes AU: "in your new home before Christmas?" | N2 (Tết) |

### Cửa kéo (steel security doors and gates)

Folding steel gates barely advertise in rich countries (SG "trellis gate" 0 ads, JP 伸縮門扉 0, TW 伸縮門 2, UK "security grilles" 7; HK 鐵閘 is mostly digital locks). The nearest matches are Australian and US security doors and Singapore HDB gates.

| Pattern | Evidence | Used in |
|---|---|---|
| Safe without blocking the breeze | [Screen Whiz AU, 431 d](https://www.facebook.com/ads/library/?id=1416745259413797): "Keep your home safe without blocking the breeze or view" (and 85 d: "without compromising on fresh air"). [Den Defenders US, 78 d](https://www.facebook.com/ads/library/?id=1121301203783705): "lets the breeze in while keeping bugs and burglars out". [Affordable Fence & Gates US, 83 d](https://www.facebook.com/ads/library/?id=1389705730034412): "Fresh air. Zero compromise on security." | K1 |
| Price from + offer stack + made locally | [SteelHome SG, 616 d](https://www.facebook.com/ads/library/?id=2124852677956732): "HDB door gates from $488 · FREE installation · FREE dismantling and disposal of old gate · Made in Singapore" | K1, K3 price line |
| Send us a photo of your old gate | [HDDoor SG, 42 d](https://www.facebook.com/ads/library/?id=1755173759508719): "PM us your old gate photo". [SteelHome SG, 157 d](https://www.facebook.com/ads/library/?id=1558232542605146): "send us a quick photo of your current gate via WhatsApp" | K4 |
| Old gates weren't built for our weather | [SteelHome SG, 419 d](https://www.facebook.com/ads/library/?id=1430364161396201): "rust stains or making noise when you open it" | K4 kicker |
| Talk to the people who build them | [Online Security Gates UK, 59 d](https://www.facebook.com/ads/library/?id=1631442971940622): "Speak to us before you buy". [58 d](https://www.facebook.com/ads/library/?id=29126035436988730): "From order to installed, step by step" | K2 |
| One proof badge | [Westral AU, 417 d](https://www.facebook.com/ads/library/?id=944085497948718): factory direct, 53 years, Crime Stoppers badge. [Davcon AU, 196 d](https://www.facebook.com/ads/library/?id=1345281264243505): 30-year seal, "20,000+ families". [Casey Screens AU, 285 d](https://www.facebook.com/ads/library/?id=1607019193944070): Google 5-star badge | Google 5.0★ strip |
| The brand as a badge | [Hi-Light (Crimsafe dealer) AU, 560 d](https://www.facebook.com/ads/library/?id=680401134601240): a doormat reading "This house is protected by Crimsafe" | idea in §6 |

### Expert sources

- **Crimsafe** (AU category leader): "No Gimmicks" rests on a University of Queensland test (over 7× the force the Australian standard requires); the BCM "Regret" TV campaign asks "When will you regret not insisting on Crimsafe?" ([B&T, 2017](https://www.bandt.com.au/crimsafe-launches-new-national-tv-advertising-campaign-bcm/)). HTP has no lab test, so its proof is the contract: đền 100%, trễ 1%/ngày, pay after install.
- **Merged Media**, window and door Facebook advertising (Aug 2025, [merged.ca](https://merged.ca/window-door-facebook-advertising/)): build each ad around one decision; a single image makes "one clear point about a finished result"; stock photos should not be presented as a completed client project. Hence the *Ảnh minh họa* tag.
- **Blue Corona** ([bluecorona.com](https://www.bluecorona.com/blog/facebook-ads-window-door-companies/), 2016): window and door buyers phone rather than fill in forms, so the phone stays in every caption.

Contact sheet of the nine most useful competitor creatives: [`creatives/2026-11-26-v2/research-competitor-winners.jpg`](creatives/2026-11-26-v2/research-competitor-winners.jpg).

## 3. Design rules for v2

- 1080×1350. Each AI photo was prompted with empty space where the text goes (a ceiling, a night sky, a blank signboard), so the text sits in the picture instead of on a band.
- Headline: Barlow Condensed 800, uppercase (the uniform's font, `htp/brand/dong-phuc/fonts`). Line height 1.12, so a dấu nặng on line one clears the marks of line two.
- Body: Be Vietnam Pro. Colours from the logo: espresso `#1C140E`, gold `#E9B44C`, dark gold `#7E4F12` on light grounds. Logo: the one-colour embroidery logo recoloured white.
- One proof strip at most: logo, one claim, one proof (Google 5.0★ from 23 reviews, checked 10/11; xưởng Bình Thủy từ 2005).
- *Ảnh minh họa* on all seven. No phone number on the image; phone and address go in the caption.

## 4. The ads

Copy below is the second pass (26/11). Hughie found the first v2 copy AI-sounding, so every caption and the text on the images were rewritten with the humanizer and copywriting skills, then rechecked against the rubric (no banned phrases, one HTP-only lane each) and the live site. Rules to keep for the next ads:

- Captions talk like the shop: bên em / anh chị, everyday southern words (cúp điện, xài, ra vô, tiếng), and one real situation per ad (paying in full and then finding the door sticks; a hot noon with the grandmother and kids at home; a shop gate pulled open and shut several times a day).
- Each caption has its own shape and its own ask. The first pass ran the same three beats and ended on "Nhắn tin để nhận bảng giá" seven times.
- On the image, plain statements: no staged punctuation ("Cúp điện? Kéo tay là mở."), no lines translated from English ads ("gió vẫn vào nhà" came from Screen Whiz, and "gió vào nhà" can read as a draught), no "chỉ" before the deposit, no "·" kicker stacks. Use the test that fits the door: đóng mở thử for nhôm kính, kéo thử and khóa thử for cửa kéo (chạy thử is for motors).
- Meta headlines are one phrase, not "Category: claim".
- Ranges in captions use a hyphen (3-5), the way people type them.

Button on all: **Gửi tin nhắn**. Primary text ends with the NAP block:

```
📞 0963 021 639
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```

### N1. Lắp xong, đóng mở thử rồi mới trả tiền
`n1-nhom-kinh-lap-xong-dong-mo-thu-moi-tra-tien-1080x1350.png`. A sunlit townhouse living room, slim charcoal sliding doors open to a courtyard.

- **Primary:** Trả đủ tiền rồi mới thấy cửa kẹt, cửa hở thì kêu thợ quay lại cực lắm. Ở bên em, anh chị cọc trước 30%. Lắp xong, anh chị đóng mở thử từng cánh, khóa thử, thấy ổn rồi mới trả phần còn lại.

  Báo giá bao nhiêu, lắp xong trả đúng bấy nhiêu. Anh chị nhắn kích thước ô cửa, bên em gửi bảng giá nhôm kính.
- **Headline:** Cửa nhôm kính lắp xong mới trả tiền
- **Description:** Xưởng Bình Thủy, làm cửa từ 2005
- **Sources:** THREE_DUNG (cọc 30%, nghiệm thu), cua-nhom-kinh-can-tho sub (báo giá bao nhiêu, trả đúng bấy nhiêu), `lib/reviews.ts` GOOGLE_RATING.

### N2. Kịp lắp trước Tết
`n2-nhom-kinh-kip-lap-truoc-tet-1080x1350.png`. A townhouse at blue hour, four-panel glass door, mai vàng and red lanterns.

- **Primary:** Tính thay cửa nhôm kính cho kịp Tết thì đặt sớm cho chắc. Cửa làm tại xưởng Bình Thủy mất khoảng 3-5 ngày làm việc, cửa đi với cửa sổ loại thường lắp 1-2 ngày là xong.

  Nhôm Việt thì cửa đi từ 2.100.000đ/m², cửa sổ từ 2.000.000đ/m², đã tính kính trắng 8 ly và công lắp, chưa có VAT.

  Trong nội thành Cần Thơ, thợ tới tận nhà đo không lấy tiền. Nhắn bên em để hẹn ngày đo.
- **Headline:** Cửa đi nhôm kính từ 2,1 triệu/m²
- **Description:** Đã gồm kính 8 ly và công lắp
- **Sources:** bảng giá applied from 11/11/2026 (`bang-gia-data.ts` NHOM_KINH, nhôm Việt 1.2 ly), FAQ_NK_TIME, FAQ_NK_PRICE.

### N3. Nhôm mấy ly là đủ?
`n3-nhom-kinh-nhom-may-ly-la-du-1080x1350.png`. A studio shot of three cut aluminium profiles, labelled 1.2 / 1.4 / 2.0 ly.

- **Primary:** Cửa trong nhà ít va chạm thì nhôm 1.2 ly là đủ. Cửa đi chính ngày nào cũng đóng mở thì nên lên 1.4 ly, còn cửa mặt tiền cánh lớn thì dùng 2.0 ly cho cứng, chịu va đập.

  Báo giá bên em ghi rõ từng bộ dùng nhôm mấy ly, có giấy CO/CQ đi kèm. Lắp sai vật tư đã cam kết, bên em đền 100% giá trị hợp đồng.

  Anh chị chụp mấy ô cửa trong nhà gửi qua, bên em chỉ cho chỗ nào nên dùng loại nào.
- **Headline:** Nhôm kính sai vật tư, bên em đền 100%
- **Description:** Giấy CO/CQ cho từng bộ cửa
- **Sources:** `bang-gia-specs.ts` NHOM_DAY_GOI_Y, THREE_DUNG, FAQ_MATERIALS.

### K1. Khóa cửa rồi, nhà vẫn thoáng
`k1-cua-keo-khoa-cua-nha-van-thoang-1080x1350.png`. A grandmother and child in a sunny front room; the không-lá gate is locked and the curtain lifts in the breeze.

- **Primary:** Trưa nắng muốn mở cửa cho thoáng mà để bà với mấy đứa nhỏ ở nhà thì không yên tâm. Cửa kéo không lá khóa lại rồi mà gió với ánh sáng vẫn vào nhà.

  Loại không lá giá thấp hơn loại có lá, từ 540.000đ/m², đã gồm vật tư và công lắp, chưa VAT. Cửa làm tại xưởng Bình Thủy, thợ tới lắp 3-5 tiếng là xong.

  Anh chị chụp mặt tiền nhà gửi bên em để nhận giá.
- **Headline:** Cửa kéo sắt không lá từ 540.000đ/m²
- **Description:** Đã gồm vật tư và công lắp
- **Sources:** FAQ_KEO_LA, `bang-gia-data.ts` CUA_KEO (U 6 zem không lá 540.000), FAQ_KEO_TIME.

### K2. Kéo thử, khóa thử rồi mới trả tiền
`k2-cua-keo-keo-thu-khoa-thu-moi-tra-tien-1080x1350.png`. A shopfront at dusk after rain; the headline is the shop's own signboard.

- **Primary:** Cửa kéo mặt tiền ngày nào cũng kéo ra kéo vô mấy lần, nên lúc nhận cửa phải thử cho kỹ. Đặt cửa bên em, anh chị cọc trước 30%. Thợ của xưởng lắp 3-5 tiếng là xong, anh chị kéo thử, khóa thử, thấy êm rồi mới trả phần còn lại.

  Giá chốt trong báo giá đã gồm vật tư và công lắp, lắp xong không phát sinh. Thanh U có mấy độ dày, mỗi loại một giá, anh chị cho bên em xin bề ngang, chiều cao cửa để báo cho đúng.
- **Headline:** Cửa kéo sắt lắp xong mới trả tiền
- **Description:** Cọc 30%, lắp tại nhà 3-5 giờ
- **Sources:** cua-keo-can-tho promise and sub, THREE_DUNG, keoSteps.

### K3. Cúp điện cả xóm, cửa vẫn mở được
`k3-cua-keo-cup-dien-ca-xom-van-mo-1080x1350.png`. A power cut at night: a woman opens her gate by phone light while the neighbour's roller shutter stays shut.

- **Primary:** Cửa kéo sắt đóng mở bằng tay, không xài motor, nên cúp điện thì nhà mình vẫn ra vô bình thường. Khỏi lo mất remote hay bình lưu điện bị chai.

  Giá từ 540.000đ/m², tính luôn vật tư và công lắp, chưa VAT. Muốn xem bảng giá đủ các loại thì anh chị nhắn bên em một tiếng.
- **Headline:** Cửa kéo sắt, cúp điện vẫn mở được
- **Description:** Từ 540.000đ/m², đã gồm công lắp
- **Sources:** cua-keo-thep-can-tho promise, sub and FAQ.

### K4. Chụp gửi bên em, 30 phút có giá
`k4-cua-keo-chup-gui-30-phut-co-gia-1080x1350.png`. A hand photographs an old, rusty green gate.

- **Primary:** Cửa kéo cũ rỉ sét, kéo nặng tay, muốn biết thay cái mới hết bao nhiêu thì anh chị chụp mặt tiền, đo bề ngang với chiều cao rồi nhắn bên em. Trong giờ làm việc, 30 phút là có giá trọn gói, đã gồm vật tư và công lắp.

  Cửa mới làm tại xưởng Bình Thủy, thợ tới lắp mất 3-5 tiếng.
- **Headline:** Gửi ảnh cửa kéo cũ, 30 phút có giá
- **Description:** Giá trọn gói, đã gồm công lắp
- **Sources:** `lp-data.ts` in30() ("trong 30 phút (giờ làm việc) có giá trọn gói"), FAQ_KEO_TIME.

### Headline routing (do not break)

The Messenger bot reads the ad headline (`ads_context_data.ad_title`), strips accents and matches `CATALOG_LINES` in `product/htp-crm/app.py`: "cua keo" → cửa kéo, "nhom kinh"/"lan can" → nhôm kính, "cua cuon"/"motor" → cửa cuốn. More than one match sends the full catalog. So every headline above names its line, and no cửa kéo headline says "motor" or "cửa cuốn" (K3's caption may; only the headline is matched).

## 5. Before launch

1. **Messenger replies.** K4 promises a price in 30 minutes during working hours; someone has to answer Messenger that fast. The 14/11 items still hold for every Meta ad: the duplicate Page, one person answering within 5 minutes, and the expired FB_USER_TOKEN.
2. **N2 and Tết.** The ad promises no date. If Dad gives a last order date that still gets installed before Tết, add it to the caption ("đặt trước …"); a dated deadline is stronger than "đặt sớm".
3. **The images are illustrations.** They show product types HTP sells (nhôm kính sliding and four-panel doors, cửa kéo có lá and không lá) and carry *Ảnh minh họa*. As real jobs are photographed at this quality (content-machine), swap them in; real beats illustrated once the photo is good.
4. **v1 is superseded.** Don't upload n1–n3 or k1–k4 from `creatives/2026-11-26/`.
5. **Prices** come from the 11/11/2026 bảng giá. If it changes, N2, K1 and K3 change with it.

Run plan, unchanged from v1: ad set C (nhôm kính: N1, N2, N3) and ad set D (cửa kéo: K1–K4), objective Messages, Cần Thơ +10 km, ages 25–60, Advantage+ placements, ₫80k–100k a day each; judge each set at 30 conversations.

## 6. Research ideas that need Dad first

- **Free removal of the old gate / trade-in** (SteelHome, HDDoor run it for months). "Tháo cửa cũ miễn phí khi thay cửa mới" only if HTP really does it.
- **The brand as a badge** (Crimsafe doormat, 560 days): a small "Hưng Thành Phát lắp" plate on every gate HTP installs. It advertises on every street and becomes a real ad photo later.
- **Warranty years on the image** (New Wave 25 years, F1 Aluglass 10 years). Cửa kéo and nhôm kính warranty terms are not set yet (`faqWarranty()` in lp-data.ts); once Dad sets them, add a seal.

## 7. How it was made

- **Ad Library scrape:** [`tools/adlib.py`](../../tools/adlib.py) (Python Playwright on the installed Edge, headed, en-US, logged out). 22 searches, 835 ads, saved without images to `htp/research/ad-library-nk-keo-world-2026-11-26.json`.
- **Images:** [`tools/gemini_img.py`](../../tools/gemini_img.py) drives the Gemini web app over the `gemini_web.py` CDP session. Prompts in `creatives/2026-11-26-v2/src/prompts/`; the cửa kéo prompts attach the real job photo p56 as a structure reference only.
- **Layout:** `creatives/2026-11-26-v2/src/ads.html`; re-render with `python -I src/render.py <path-to-src> [ids]` (writes `src/out/`).

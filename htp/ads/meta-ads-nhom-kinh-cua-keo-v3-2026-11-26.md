# HTP Meta ads v3: cửa nhôm kính (3) + cửa kéo sắt (3), plain (2026-11-26)

**Written:** 2026-11-26 · **Owner:** Hughie · **Built by:** Claude Opus 5.5; three new photos made in the Gemini web app (Tự động)
**Status:** 6 creatives made, not launched. Replaces v2 ([`meta-ads-nhom-kinh-cua-keo-v2-2026-11-26.md`](meta-ads-nhom-kinh-cua-keo-v2-2026-11-26.md)). N1, N2, N3 and K2 now use retouched real job photos (§3); K1 and K3 are still illustrations. Review page: private artifact `RyG6jsEGBcCc97XVUBEB5E` (version 5, with the before/after sheets).
**Files:** [`creatives/2026-11-26-v3/`](creatives/2026-11-26-v3/) (6 PNGs, `v3-overview.jpg`, `copy.json`, `src/` with `ads.html`, `render.py`, photos, prompts) · research: [`../research/ads-plain-factory-renovation-2026-11-26.md`](../research/ads-plain-factory-renovation-2026-11-26.md)
**Works with:** [`../copy-rubric.md`](../copy-rubric.md) · `Website-HTP/lib/lp-data.ts` (every fact) · `product/htp-crm/app.py` `CATALOG_LINES` (headline routing)

## TL;DR

- **Why v3:** Hughie liked Melbourne Aluminium Windows' photo-only ad (AU, running 1,899 days) and the "we make it ourselves" line of Window Factory NZ and F1 Aluglass, and found v2 too wordy with too many claims.
- **The look:** the photo is the ad. On it there's only the logo, one line verbatim from the site, "Làm tại xưởng Bình Thủy từ 2005", and a small tag: *Công trình thực tế* on the four retouched real job photos, *Ảnh minh họa* on the two illustrations. No headline, price, badge or proof strip.
- **The words:** one or two plain sentences per caption: who makes it (xưởng Bình Thủy since 2005, thợ của xưởng lắp), plus one practical fact when the ad needs it (install time for the renovation ads, the Tết lead time).
- **The research** went beyond Facebook: China (Bilibili, renovation campaigns, premium and local posters), Japan (YKK AP, LIXIL window renovation) and award-winning creative work. See the research doc.

| Ad | Job | Photo | Meta headline |
|---|---|---|---|
| N1 | We make it | **Real**, Cái Răng: black four-panel doors onto a balcony | Cửa nhôm kính làm tại xưởng Bình Thủy |
| N2 | Replace the old one | **Real**, Ô Môn: black window with a grille in a white tiled room | Thay cửa nhôm kính, lắp 1-2 ngày |
| N3 | Before Tết | **Real**: three-storey townhouse, relit for early evening | Cửa nhôm kính, đặt sớm cho kịp Tết |
| K1 | We make it | Illustration: tube house with bougainvillea, new không-lá gate | Cửa kéo sắt làm tại xưởng Bình Thủy |
| K2 | Replace the old one | **Real**: pale grey cửa kéo on a tiled shopfront | Thay cửa kéo, lắp 3-5 giờ là xong |
| K3 | Không lá stays airy | Illustration: grandmother and child behind a locked không-lá gate | Cửa kéo không lá, khóa rồi vẫn thoáng |

![v3 overview](creatives/2026-11-26-v3/v3-overview.jpg)

## 1. Design rules

- 1080×1350. Full-bleed photo, bright and calm, product in plain view: Melbourne's one-room composition.
- Lockup: the one-colour logo at 220px (espresso on light photos, white on N3's evening) and the maker line in Be Vietnam Pro 500 at 34px, which reads at about 13px when Meta shows the ad 400px wide on a phone. It goes where the photo is calm: top-left on K3, bottom-left on N1, N2, N3 and K1, one row along the concrete on K2.
- A small tag on every image: *Công trình thực tế* on the four real photos, *Ảnh minh họa* on the two illustrations.
- Nothing else on the image.

## 2. The ads

Button on all: **Gửi tin nhắn**. Primary text ends with the NAP block:

```
📞 0963 021 639
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```

Description on all: **Hưng Thành Phát, 235-237 Võ Văn Kiệt**. The same copy is in [`creatives/2026-11-26-v3/copy.json`](creatives/2026-11-26-v3/copy.json).

### N1. We make it
`n1-nhom-kinh-xuong-binh-thuy-1080x1350.png`
- **Primary:** Anh chị đang tìm chỗ làm cửa nhôm kính ở Cần Thơ? Hưng Thành Phát làm cửa tại xưởng Bình Thủy từ 2005, thợ của xưởng mang đến lắp tận nhà. Bộ cửa trong ảnh bên em lắp ở Cái Răng.
- **Headline:** Cửa nhôm kính làm tại xưởng Bình Thủy

### N2. Replace the old one
`n2-nhom-kinh-thay-cua-cu-1080x1350.png`
- **Primary:** Thay cửa sổ, cửa đi cũ bằng cửa nhôm kính: thợ của xưởng Bình Thủy tới đo tận nhà, cửa làm xong thì lắp 1-2 ngày. Bộ cửa sổ trong ảnh bên em lắp ở Ô Môn.
- **Headline:** Thay cửa nhôm kính, lắp 1-2 ngày

### N3. Before Tết
`n3-nhom-kinh-kip-tet-1080x1350.png`
- **Primary:** Thay cửa nhôm kính cho kịp Tết thì đặt sớm cho chắc. Cửa làm tại xưởng Bình Thủy khoảng 3-5 ngày, lắp 1-2 ngày.
- **Headline:** Cửa nhôm kính, đặt sớm cho kịp Tết

### K1. We make it
`k1-cua-keo-xuong-binh-thuy-1080x1350.png`
- **Primary:** Cửa kéo sắt bên em làm tại xưởng Bình Thủy từ 2005, thợ của xưởng mang đến lắp tận nhà. Anh chị ở Cần Thơ cần làm cửa kéo thì nhắn bên em.
- **Headline:** Cửa kéo sắt làm tại xưởng Bình Thủy

### K2. Replace the old one
`k2-cua-keo-thay-cua-cu-1080x1350.png`
- **Primary:** Cửa kéo cũ kéo nặng tay, muốn thay cái mới? Thợ của xưởng Bình Thủy tới đo, làm tại xưởng rồi mang đến lắp, 3-5 tiếng là xong.
- **Headline:** Thay cửa kéo, lắp 3-5 giờ là xong

### K3. Không lá stays airy
`k3-cua-keo-khong-la-thoang-1080x1350.png`
- **Primary:** Cửa kéo không lá khóa lại rồi mà gió với ánh sáng vẫn vào nhà. Làm tại xưởng Bình Thủy, lắp tại nhà 3-5 tiếng.
- **Headline:** Cửa kéo không lá, khóa rồi vẫn thoáng

**Sources** (`Website-HTP/lib/lp-data.ts`): "làm tại xưởng Bình Thủy từ 2005" and "thợ của xưởng mang đến lắp" (cửa kéo and cửa cuốn pages); "đo tận nơi" (THREE_DUNG, steps); FAQ_NK_TIME (3–5 working days at the xưởng, cửa đi and cửa sổ tiêu chuẩn lắp 1–2 ngày); FAQ_KEO_TIME and keoSteps (cửa kéo 3–5 giờ); FAQ_KEO_LA (không lá lets wind and light in).

### Headline routing (do not break)

The Messenger bot reads the ad headline, strips accents and matches `CATALOG_LINES`: "cua keo" → cửa kéo, "nhom kinh"/"lan can" → nhôm kính, "cua cuon"/"motor" → cửa cuốn; more than one match sends the full catalog. All six were run through the bot's own `catalog_line` logic: N1–N3 → nhôm kính, K1–K3 → cửa kéo.

## 3. Real photos, retouched

Hughie asked to use real job photos and make them look like ads. The rule: **the scene can be cleaned and relit, the product cannot change.** Clutter, workers, ladders, the Timemark stamp, sky and light may be edited; the door, window or gate must keep its panels, divisions, link pattern, colour and proportions. Each retouch was put next to its original before use; the sheets are in [`creatives/2026-11-26-v3/real-photo-checks/`](creatives/2026-11-26-v3/real-photo-checks/).

| Ad | Source (`htp/cong-trinh/projects/`) | What was retouched | Check |
|---|---|---|---|
| N1 | `nk06-duong-1b-cai-rang/n008.jpg`, Cái Răng, 28/10/2025 | Timemark stamp filled first (OpenCV), then in Gemini: stool, sack and billboards removed, blue sky, even light | Pass: same 4 panels, 3 transom panes, handle position, balcony and railing |
| N2 | `nk07-rach-ba-se-o-mon/n012.jpg`, Ô Môn, 04/10/2025 | Timemark stamp filled first (OpenCV), then in Gemini: broom and blue object removed, wall and floor cleaned, blue sky, even light | Pass: same 3×3 transom grille, the two vertical bars (centre and right sash), eight horizontal bars at the same uneven spacing, handle position |
| N3 | `nk27-nha-kinh-be-nuoc/n065.jpg` | Plank ramp and debris removed, relit as early evening with interior lights on (the lit rooms behind the glass are Gemini's) | Pass: same folding doors, side window, balcony glass and frames |
| K2 | `p55-keo-trang-chau-cay/m126.jpg` | Boxes, plastic, tools and a house-number sign removed, light evened | Pass: same two leaves and six rows of X-links at the same spacing |
| K1 (rejected) | `p54-nha-xanh-keo-xanh/m125.jpg` | Ladders and the man removed | **Fail:** Gemini redrew the links as plain paired X's; the real gate has X's with diamond openings. Kept the illustration |

- **Gemini refuses anything that reads as watermark removal** ("can't generate unsafe images"), even HTP's own Timemark stamp. Fill the stamp locally first (`cv2.inpaint`), then ask only for the clean-up.
- **Gemini's image limit** ran out after N1 on the first pass. N2 went through after the reset (26/11, about 17:00). Four K1 retries that afternoon failed on Gemini's side (two generic errors, one "temporary service overload", one stalled reply), so K1 is still the illustration. Next try: crop `m125.jpg` to the box (0, 100, 880, 1200), which drops the man at the right edge and keeps the whole gate, and delete "the man at the right edge, " from `real-k1.txt`. A plain crop of p56 (`m127/m128`) can't clear the plank and motorbike without cutting the gate.
- **The tag** is *Công trình thực tế*: the job and the product are real; the scene was cleaned. Don't use "ảnh thật 100%" or "chưa chỉnh sửa".
- **For Dad:** confirm nk27 and p55 are HTP jobs (both are loose photos in the library with no date or place; N1 and N2 carry HTP's own Timemark stamp) and that the retouched N1, N2, N3 and K2 show his doors as built.
- **The AI label (Hughie's call, open):** Vietnam's AI Law 134/2025/QH15 (in force 1/3/2026) asks for a visible label on AI-edited content that could confuse people about what is real (see `scroll-stopping-ads-2026-11-26.md`). *Công trình thực tế* is true of the job and the door, but these photos were edited with AI and N3's lit rooms are made up. One option: *Công trình thực tế, ảnh chỉnh sửa bằng AI*. The Mitadoor video (Session 80) already carries *Ảnh minh họa và giọng đọc tạo bằng AI*.

## 4. What was cut, and where it still lives

Cut from the ads, by Hughie's call ("too much text and unnecessary claim"): price-from, cọc 30%, lắp xong mới trả tiền, CO/CQ and đền 100%, the 30-minute quote, the Google 5.0★ strip, the thickness guide. All of it is still true and still on the landing pages, so whoever answers Messenger can bring it up once someone writes in. *Lắp xong mới trả tiền* remains HTP's one claim nobody else in the market makes (copy rubric lane #1). If the plain set gets messages but they don't turn into jobs, it's the first thing to add back, as one caption sentence and not on the image.

## 5. Before launch

1. **Messenger replies.** v3 makes no 30-minute promise, but every ad still sends people to Messenger: name the person who answers. The 14/11 items still stand: the duplicate Page, a reply within 5 minutes, FB_USER_TOKEN (expired 24/11).
2. **N3 and Tết.** Ask Dad for the last order date that still gets installed before Tết; a date beats "đặt sớm".
3. **Dad's eye on the photos.** The four real ones: that nk27 and p55 are HTP jobs, and that the retouched doors, window and gate are his as built (§3). The two illustrations (K1, K3): that the gates look like HTP's.
4. **Real workshop photos for the next round.** The research's strongest unused idea is the xưởng itself (China's most-watched door content is "how it's made"): profiles being cut, a gate being assembled. A phone and an afternoon.
5. **The AI label.** Decide whether the four retouched photos say they were edited with AI (§3) before launch; the law already applies.

Run plan, unchanged: ad set C (nhôm kính: N1–N3) and D (cửa kéo: K1–K3), objective Messages, Cần Thơ +10 km, ages 25–60, Advantage+ placements, ₫80k–100k a day each; judge each set at 30 conversations.

## 6. How it was made

- Illustrations: `tools/gemini_img.py` with `src/prompts/n-view.txt`, `k-front.txt`, `k-airy.txt` (cửa kéo prompts attach the real gate photo p56 as a structure reference). `n-living`, `n-tet`, `k-shop` are kept in `src/img/` as spares.
- Real photos: `tools/gemini_img.py gen src/prompts/real-<id>.txt src/img/real-<id>.png --attach <original>`; for stamped photos, fill the Timemark areas first with OpenCV `cv2.inpaint` (regions read off a grid of the original). Check every result side by side with its original before use.
- Layout: `src/ads.html`; re-render with `python -I src/render.py <path-to-src> [ids]` (writes `src/out/`).

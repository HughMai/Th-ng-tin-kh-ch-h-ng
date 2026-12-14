# Nhôm kính page: "Tự chọn mẫu" configurator (03/12/2026)

**Status:** localhost only, on Website-HTP branch `feat/lp-nhom-kinh-sample` (worktree `C:\Users\mth97\Website-HTP-nhom-kinh`, not committed, not deployed). URL: `http://localhost:3005/cua-nhom-kinh-can-tho`, section `#thu-vien-mau` under the hero. The same branch holds the ad-page sample (`lp-nhom-kinh-2026-12-03.md`). A second round the same day (last section) replaced the layout, added photo-real previews, the arched types and more options.

## What changed

The 13-photo grid on `/cua-nhom-kinh-can-tho` is replaced by a configurator. The visitor picks:

| Group | Choices |
|---|---|
| Kiểu cửa (16) | Cửa đi: mở quay 4/2/1 cánh, mở trượt (lùa), xếp trượt, **trượt quay**, **lùa hệ Slim**, kính bản lề sàn, **kính trượt không bản lề**. Cửa sổ, vách: mở quay 2/1/4 cánh, mở trượt 2 cánh, mở hất 2/1 cánh, vách kính cố định |
| Màu nhôm | xám ghi, đen, trắng sứ, nâu cafe, vân gỗ. On a frameless glass door this becomes the fitting finish: inox bạc, đen, vàng |
| Kính | không hoa văn: trong, mờ, xám khói, màu trà, phản quang. Hoa văn: sọc, giọt nước, caro. Then the build: cường lực 8 ly, 10 ly, 12 ly (frameless only), kính dán an toàn |
| Phụ kiện | handles and locks that fit the type (tay gạt khóa đa điểm, khóa vân tay, tay nắm lùa khóa móc, tay nắm âm, tay nắm H dài, tay nắm âm tròn, tay nắm cửa sổ) and the handle colour (đen, bạc, trắng, vàng đồng) |

- An SVG drawing of the door redraws with every tap: frame colour or wood grain, glass texture, handle, opening arrows.
- Photo tiles show what each colour, glass and handle looks like.
- The pick goes to the CRM as the lead's need, for example `Mẫu tự chọn: Cửa đi trượt quay · nhôm đen · kính hoa văn caro, kính dán an toàn · tay gạt khóa đa điểm màu bạc`, source `Cửa nhôm kính · tự chọn mẫu`. Hughie sees exactly which door to price.
- Choices that don't fit a type are swapped for ones that do (a frameless door gets 10 ly, not 8 ly), and the visitor's earlier pick comes back when they switch back.
- (First round, replaced by the step layout in the last section.) On a phone, the drawing and four tabs (each naming the current pick) stay pinned under the header, and one group of choices shows under them at a time, so every tap changes something on screen. They let go at the send card. On a desktop, the drawing stays in view on the left with every group listed on the right.
- The page's sticky "Nhận giá" bar steps aside over the section (`data-hides-zalo-bar`, `components/ZaloStickyBar.tsx`), because it would send a lead without the pick.
- No prices in the configurator (price gate). The 8 ly note says the page's "từ" price is for that glass.

Code: `components/NhomKinhConfigurator.tsx`, `components/NhomKinhDrawing.tsx`, `lib/nhom-kinh-config.ts` (all options and the lead wording live here), `app/cua-nhom-kinh-can-tho/page.tsx`. Test: `e2e/nhom-kinh-configurator.spec.ts` (replaces `e2e/nhom-kinh-gallery.spec.ts`). The old grid still runs on `/san-pham` (`lib/nhom-kinh-gallery.ts`).

## Research, and how strong it is

| Claim | Evidence | Strength |
|---|---|---|
| Show each option as a picture, not a word | Baymard, [interactive colour swatches on mobile](https://baymard.com/research-articles/mobile-interactive-color-swatches): horizontal swatch rows work on phones; most sites fail to show every colour variant | Strong (large usability studies, retail) |
| People value a product more when they configured it themselves | Franke, Schreier & Kaiser 2010, *Management Science* ("I designed it myself" effect) | Strong in lab and field studies; not tested on doors |
| Too many choices at once lowers the value of configuring | Dellaert & Stremersch 2005, [*JMR*](https://journals.sagepub.com/doi/10.1509/jmkr.42.2.219.62293): utility rises with options, complexity cuts it | Strong; hence one group at a time on phones |
| Order and defaults steer the choice | Levav, Heitmann, Herrmann & Iyengar 2010, [*JPE*](https://business.columbia.edu/sites/default/files-efs/pubfiles/2619/Levav%2C%20Heitmann%20et%20al%20JPE.pdf) (car configurator field experiment) | Strong; the default glass is the 8 ly the page's "từ" price is for, so the starting door isn't the dearest |
| Good defaults keep people from feeling lost | NN/g customization features report | Medium (expert review) |
| What Vietnamese sellers list | Xingfa colours: [pswindow](https://pswindow.vn/mau-cua-nhom-xingfa-nhom-xingfa-co-may-mau.html), [davidoor](https://davidoor.vn/mau-nhom-xingfa.html). Patterned glass: [Eurowindow, 13 patterns](https://eurowindow.biz/tu-van/mau-kinh-hoa-van-dep.html). Slim (frame about 16 mm, no bottom track): [Heckler](https://heckler.com.vn/cua-nhom-slim-la-gi/), [Heckler lùa không ray dưới](https://heckler.com.vn/san-pham/cua-lua-slim-khong-ray-duoi/). Trượt quay: [Nhôm Trường Thành](https://nhomtruongthanh.vn/he-truot-quay-xf-gold-door/), [LHD](https://lhdgroup.vn/cau-tao-va-co-che-van-hanh-cua-nhom-truot-quay/). Kinlong hardware: [pswindow](https://pswindow.vn/bao-gia-phu-kien-kinlong-cho-cua-nhom-xingfa.html) | Market listing, not HTP stock |

None of this is a test on HTP's own traffic. Watch how many leads arrive with "Mẫu tự chọn:" once it ships.

## Hughie or Dad must confirm before it goes live

1. **Stock:** that HTP offers each colour, glass look, handle and finish listed. They are market-standard lists, not HTP's price list. Remove what HTP can't supply in `lib/nhom-kinh-config.ts`.
2. **Types:** whether HTP builds trượt quay, lùa Slim and kính trượt không bản lề.
3. **"Trượt không bản lề":** I read it as a frameless tempered-glass panel hung from a top rail on rollers (the sliding twin of kính bản lề sàn). If Hughie meant something else, the drawing and the photo change.
4. **Glass builds and brands:** cường lực 8/10/12 ly, kính dán, and Kinlong/Draho/Cmech come from `context/business-htp.md`.

## Images

- 23 new images in `public/tu-chon-nhom-kinh/`: 3 type photos (trượt quay, kính bản lề sàn, kính trượt không bản lề), 5 colour close-ups, 8 glass close-ups, 7 handle close-ups.
- Made with Gemini image generation through the Gemini web app (Hughie's subscription, `tools/gemini_web.py`), because the free API image quota was spent that day.
- Colour and glass shots are edits of one base photo each, so only that one thing changes between tiles.
- Every image carries the HTP DOOR badge top-left and an "Ảnh minh họa" label, and has its prompt embedded in the file (impeccable provenance).
- The other type photos are the old site's catalogue photos (`public/thu-vien-nhom-kinh/x01–x12`); `x13` (lùa Slim) is a real job, Ô Môn 04/10/2025. The section footnote says which is real and links `/cong-trinh`. Replace a generated photo with a real HTP job photo as soon as one exists.

## Second round, same day: phone and PC, photo-real previews, arches, hoa văn đồng, more phụ kiện

Hughie asked for:
- easier scrolling on phones and easier choosing on PC;
- more phụ kiện and hoa văn ("hoa văn đồng", "phụ kiện dấu khớp nối" and the like);
- a hyper-realistic picture of the visitor's own pick in place of illustrations;
- the arched types (uốn vòm);
- one scene like the reference living room (`htp/ai-images/2026-11-06/03-cua-nhom-kinh-phong-khach.png`), seen from outside looking in, to serve as the frame and background for every door and window.

### Layout

| | Phone | PC |
|---|---|---|
| Structure | Four steps (Kiểu cửa, Màu nhôm, Kính, Phụ kiện), each button naming its current pick, with row tabs inside a step | Same steps |
| Preview | 16:9 above the steps; nothing pinned any more, so the page scrolls freely | Sticky on the left, 16:10, summary under it |
| Choices | One sideways row of tiles; a step fits one 390×664 screen above the call bar, so a tap and its effect stay in view | Each step in a 4-column grid that fits without scrolling; hovering a tile fetches its render |
| Moving on | "Tiếp" walks the steps; "Xong, gửi mẫu này" scrolls to the send card | Same, and the Zalo field gets the focus |

The row tabs inside each step:

| Step | Rows |
|---|---|
| Kiểu cửa | Cửa đi · Cửa sổ, vách · Kiểu vòm · Kính không khung |
| Kính | Không hoa văn · Hoa văn · Hoa văn đồng · Loại kính |
| Phụ kiện | Tay nắm, khóa · Bản lề · Thêm · Màu tay nắm |

The preview is the photo-real render of the exact pick when one exists and crossfades on change. Otherwise the drawing stands in. "Xem bản vẽ" switches to the drawing, which shows the opening directions.

### New options

| Group | Added |
|---|---|
| Kiểu vòm | cửa đi 2 cánh vòm bán nguyệt, cửa đi 4 cánh vòm cánh cung, cửa sổ 2 cánh vòm bán nguyệt, ô kính cố định vòm cánh cung ([wecowindow](https://wecowindow.com/cua-nhom-uon-vom/#52_Phan_loai_theo_hinh_dang_vom)) |
| Kính | hoa văn gợn sóng and bông hoa ([Eurowindow](https://eurowindow.biz/tu-van/mau-kinh-hoa-van-dep.html)); kính hộp hoa văn đồng and kính hộp nan đồng ([pswindow](https://pswindow.vn/cua-nhom-kinh-hoa-dong.html), [nan đồng](https://pswindow.vn/cua-nhom-kinh-hop-nan-dong.html)), which force the build to kính hộp and aren't offered on frameless doors; the build "Kính hộp" |
| Phụ kiện | bản lề 3D or bản lề âm on hinged aluminium doors ([hbodoor](https://www.hbodoor.com/tin-tuc/tin-chuyen-nganh/ban-le-cua-nhom-xingfa-1)); tay co thủy lực; lưới chống muỗi |

I read "dấu khớp nối" as hidden hinges (bản lề âm, giấu bản lề). The lead names everything, for example `Mẫu tự chọn: Cửa đi 4 cánh vòm cánh cung · nhôm xám ghi · kính hộp hoa văn đồng · tay gạt khóa đa điểm màu đen · bản lề âm · thêm tay co thủy lực, lưới chống muỗi`.

The drawing gained arched heads, the new glass textures, hinge knuckles (they vanish with bản lề âm), the closer and the screen.

### The scene

- **Base** (`htp/ai-images/2026-12-03-nhom-kinh/canh-nen.png`): an edit of the reference photo, turned around. The camera stands in the garden about 7 m out, at eye level, and looks in through the door; late-afternoon light, interior lights on.
- **Types:** each is an edit of the base ("replace only the door…, keep the garden, the plants, the living room… exactly the same").
- **Colour and glass:** each variant is an edit of its type's render, so only the door changes between photos.
- **Site files:** cropped 16:10 at the same place, so a crossfade never moves the garden. The HTP DOOR badge and "Ảnh mô phỏng" sit 7% in from the edges, because a phone shows 16:9. Two widths, 1200 and 720 px, under `public/tu-chon-nhom-kinh/canh/`, with the prompt embedded. `lib/nhom-kinh-anh.ts` lists which renders exist.
- **Type tiles:** square crops of the type renders.
- **Pipeline:** `htp/ads/nhom-kinh-render/README.md`.

### Can every visitor see their own door as a photo?

Yes, with Gemini's image API, which is paid (the image models have no free API tier, hence the earlier 429s). Every combination is 1,140 images: 18 aluminium types × 5 colours × 12 glass looks, plus 2 frameless types × 3 finishes × 10 glass looks. Prices are from [ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing), checked 03/12.

| | Render every combination once (recommended) | Render a combination when a visitor first picks it |
|---|---|---|
| How | Batch API, files served by the site | API call from the site, then cached |
| Cost | About $19 with Nano Banana 2.1 in Batch ($0.0168 per 1K image), about $74 with Nano Banana Pro in Batch | $0.034 to $0.134 per new combination |
| Visitor waits | No | 10 to 20 s the first time |
| Checked before anyone sees it | Yes | No |
| Needs | Billing on the Gemini key | Billing, and the key on Vercel |

Recommendation: render everything once. The cost is fixed, Hughie can check every photo, and the visitor never waits. Try 20 images on each model first to compare them with the web-app renders. Not started, because billing is Hughie's call.

What exists now is a demo set made through the Gemini web app: every type in xám ghi with kính trong (inox on the frameless doors), and the default door in all 5 colours × kính trong, mờ, sọc and hoa văn đồng. Every other pick shows the drawing.

### Hughie or Dad must also confirm

5. Whether HTP sells kính hộp hoa văn đồng and nan đồng, bản lề âm (and which hinge is standard), tay co thủy lực and lưới chống muỗi, and builds the four arched types.
6. That "dấu khớp nối" means bản lề âm. If it means something else, such as a joint cover, the option changes.
7. Whether to render every combination (about $19 to $74, billing on the Gemini key) or keep the demo set.


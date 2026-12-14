# HTP Meta ads: Hunonic switch + 3 door ads (2026-11-26)

**Written:** 2026-11-26 · **Owner:** Hughie · **Built by:** Claude Opus 5.5; Gemini (browser, Tự động) reviewed the concepts and drew 5 scenes
**Status:** 7 creatives made, not launched. **1/12:** Hughie asked to push the Hunonic set. H1 to H3 copy refreshed (humanizer pass, headlines carry "Công tắc" for the bot), run plan in §3, preview at https://claude.ai/artifact/CYyB2VsoKSdreS2ViEfE2J. He approved it and said push to live. The Messenger bot fix went live the same day. Launch with `python htp/ads/meta_launch_hunonic.py`, which creates everything paused, then `--activate <campaign_id>`. A new 60-day `FB_USER_TOKEN` is in `.env`. In account `act_2936657853382235` (HTP Door - Ads, Visa *2106), campaign `120259032615160339` and ad set `120259032615370339` exist, both paused and with no ads yet. Meta refuses the creatives while the HTP Automation app is in Development mode (100/1885183). Once Hughie switches the app to Live, run `--account act_2936657853382235 --campaign 120259032615160339`, then `--activate 120259032615160339`. **8/12 (Session 142):** the offer fix (TL;DR) is live in that campaign's ad set `120259032615370339`: new H2 `120259134717410339` on, new H1 `120259134718030339` and H3 `120259134718330339` paused like the old ones, old H2 `120259095508060339` paused. ₫150k/day until 12/12 22:00, set before; untouched.
**Works with:** [`meta-static-ads-2026-11-14.md`](meta-static-ads-2026-11-14.md) (ads #1, #2, swipe method) · [`../copy-rubric.md`](../copy-rubric.md) · Session 58 (Hunonic dealer offer) · [`../research/ad-library-smart-door-2026-11-26.json`](../research/ad-library-smart-door-2026-11-26.json)

## TL;DR

- **Hunonic set (A):** H1 "Mở cửa cuốn bằng điện thoại" (Hughie's three pains: remote, pin, extra remotes), H2 "Nhà 5 người: 5 cái remote, 5 cục pin", H3 "Cúp Wi-Fi, cửa vẫn mở được" ("Không đục tường, không đi lại dây" until Hughie dropped that claim on 1/12). H4 "Về quê ăn Tết, cửa nhà đóng chưa?" runs 15/1 to 5/2/2027.
- **Offer fix (8/12):** the first run (5 to 8/12) got 14 chats and no job. 9 of the 14 opened with "how much?", heard a bare 800k plus "cho em xin số điện thoại", and never wrote again. 4 asked whether their door would take it, and none went out to photograph the motor. The ads sold "Hunonic Datic", a model anyone can price-check at ₫625k on hunonic.com. Now the ads and buttons sell HTP's install: 800k for the switch and the work, about an hour at the house, pay once the door runs, an at-home swap within the year. Each button answer ends on one easy question (bấm remote? / khu nào?), the AI's first step, not a phone number.
- **Door set (B):** O1 bình lưu điện "Cúp điện, cửa cuốn vẫn lên", O2 on-time promise "Lắp trễ 1 ngày, bên em giảm 1%", O3 khe thoáng "Đóng cửa cuốn, nhà vẫn có gió" (real job photo).
- **Evidence:** every angle copies a pattern still running in the US/AU/UK/DE Ad Library (§1). Hunonic claims are quoted from its [product page](https://hunonic.com/san-pham/cong-tac-cua-cuon-datic-smart-door-mau-den/); HTP claims are already live on hungthanhphat.vn.
- **AI images are labelled.** Gemini scenes carry "Ảnh minh họa"; the real job carries "Công trình bên em lắp". All text, the logo and the phone screens are HTML, so diacritics are exact.
- **Blocker:** the Messenger bot sends Hunonic ad clicks the smart-lock greeting (§3, item 1).

## 1. What developed-market leaders run (Ad Library, 26/11)

| Pattern | Who runs it (days live) | Used in |
|---|---|---|
| "Did I close it?" answered on the phone | [The Garage Door Guys AU, 458 days](https://www.facebook.com/ads/library/?id=761786199802818): "Say goodbye to worrying about forgetting to close it, just check on your phone". [Security Garage Doors AU, 493 days](https://www.facebook.com/ads/library/?id=1270144854896990): "Tired of worrying if your garage is locked?" [ADT US, 113 days](https://www.facebook.com/ads/library/?id=932774836569085): "Did You Close the Garage?" [SnapDoor AU](https://www.facebook.com/ads/library/?id=1831527084552393): "TIRED OF WONDERING IF YOU LEFT THE GARAGE OPEN?" | H4 |
| Life moments, not specs | [Merlin AU, 147 days](https://www.facebook.com/ads/library/?id=1967334270421155), the market leader, in several versions: "Tap, open, go: rain, rush, or late nights", beside a hand on the opener and the house. Another Merlin ad names "school runs, weekend adventures". | H1 |
| From your phone, from anywhere | [Clopay for LiftMaster US, 157 days](https://www.facebook.com/ads/library/?id=1003911039230618): "Open, close, and monitor your garage from anywhere". Clopay has 24 active LiftMaster ads with that line. | H1 |
| No building work | [Somfy DE](https://www.facebook.com/ads/library/?id=1815104846177674): "Ohne Kabel und ohne Baustelle". [Jokazon NL, 904 days](https://www.facebook.com/ads/library/?id=1119013345848210): no more cables through the wall or window frame. | H3 until 1/12 (dropped) |
| Maker's brand, local installer | Somfy ends on "your Somfy dealer shows you how", and Clopay runs LiftMaster's ads with "Find a dealer". HTP would play that local role for Hunonic in Cần Thơ. | H1 to H4 |
| Remotes are a cost people count | [Roll Right UK, 303 days](https://www.facebook.com/ads/library/?id=870463582643601) lists "✅ 3 Remotes" in what the price includes. [Eden MY, 65 days](https://www.facebook.com/ads/library/?id=1780925596551356): one remote for the gate, another set for the shutter, now one app. | H2 |
| Power-cut education | [Elisa BR, 125 days](https://www.facebook.com/ads/library/?id=1427103049475336): "Do you know how to open your roller door when the power goes out?" Somfy DE: "Keine Sonne? Kein Problem." | O1 |
| Heat | [KoolDoor AU, 801 days](https://www.facebook.com/ads/library/?id=885188833508502): "Feeling the heat in your garage?" | O3 |
| A guarantee with a number in the headline | [A South African door company, 189 days](https://www.facebook.com/ads/library/?id=1600467757709937): "NO DEPOSIT. ONLY PAY AFTER INSTALLATION", which HTP ads #1 and #2 already use. Roll Right UK: "survey to fitted in under 2 weeks". | O2 |

**Vietnam, for contrast**

- About 26% of Meta ad spend on "cửa cuốn" in Vietnam comes from sellers of spare remotes and CR2032 batteries (copy rubric §4b). The pain H1 and H2 target supports a whole ad category.
- The best hook in 340 Vietnamese door ads came from a smart-switch seller: "Vĩnh biệt nỗi lo mất chìa khóa cửa cuốn".
- The two Vietnamese switch ads in the swipe file, including Hunonic's own dealer in Vĩnh Phúc, are feature lists. Neither shows one family's day.
- No door business in Cần Thơ ran Meta ads at the 14/11 check, so HTP would have the local auction to itself.

## 2. The ads

### H1. Mở cửa cuốn bằng điện thoại

**File:** [`creatives/2026-11-26/h1-hunonic-mo-bang-dien-thoai-1080x1350.png`](creatives/2026-11-26/h1-hunonic-mo-bang-dien-thoai-1080x1350.png) · **Set:** A (Hunonic)

- **Angle:** Your brief, head-on: no walking around to find the remote, no batteries, no extra remotes for each person. The caption opens on a moment (cooking upstairs, a guest at the door), the way Merlin sells moments instead of specs.
- **Borrowed from:** Merlin AU, the market leader, runs several versions of "Tap, open, go: rain, rush, or late nights". LiftMaster ads through Clopay dealers (US, 157 days, 4 versions): "Open, close, and monitor your garage from anywhere".
- **Image:** Scene by Gemini, labelled Ảnh minh họa. The phone screen is HTP's own drawing, not the Hunonic App.
- **Claims:**
  - Mỗi người mở bằng điện thoại của mình: Hunonic product page: "Chia sẻ người dùng: Không giới hạn"
  - Cúp Wi-Fi vẫn mở bằng Bluetooth: "điều khiển cục bộ ngay cả khi mất mạng"
  - Thấy cửa mở bao nhiêu phần trăm, ai mở: "bao nhiêu %, ai mở cửa chỉ trong 1 giây"
  - Bảo hành 1 đổi 1 trong một năm nếu lỗi do nhà sản xuất: HTP's own term (Hughie, 1/12). It's also on the badge, top right of the image.
  - **8/12 offer**, all Hughie's own answers (Session 133, `product/htp-crm/messenger_ai.md`): 800k gồm công tắc và công lắp · lắp khoảng 1 tiếng · lắp xong bấm thử, chạy được rồi mới trả tiền · lỗi nhà sản xuất trong 1 năm thì qua tận nhà đổi cái mới.

**Note:** The Messenger bot routes this headline to the cửa cuốn price list. Fix the bot first (Launch, item 1).

Primary text:
```
Đang nấu cơm trên lầu, khách tới gọi cửa, remote cửa cuốn thì nằm dưới nhà.

Bên em lắp công tắc Wi-Fi Hunonic cho cửa cuốn ở Cần Thơ. Ba mẹ, con cái ai cũng mở cửa bằng điện thoại của mình, đứng đâu bấm đó. Khỏi đi tìm remote, khỏi thay pin, cũng khỏi làm thêm remote cho từng người.

800k gồm công tắc và công lắp, làm tại nhà khoảng 1 tiếng. Lắp xong anh/chị bấm thử, cửa chạy được rồi mới trả tiền. Trong 1 năm có lỗi do nhà sản xuất thì bên em qua tận nhà đổi cái mới.

📞 0974 387 181
💬 Zalo: https://zalo.me/0974387181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Công tắc Wi-Fi 800k, chạy rồi mới trả tiền` · Description: `Lắp tận nhà ở Cần Thơ` · Button: `Gửi tin nhắn`

### H2. Nhà 5 người: 5 cái remote, 5 cục pin

**File:** [`creatives/2026-11-26/h2-hunonic-nha-5-nguoi-1080x1350.png`](creatives/2026-11-26/h2-hunonic-nha-5-nguoi-1080x1350.png) · **Set:** A (Hunonic)

- **Angle:** The family count. Gemini scored it 8.5 of 10 and called it the best evergreen Hunonic angle, because every household can count its own remotes.
- **Borrowed from:** Roll Right UK (303 days) lists "✅ 3 Remotes" as included value, so buyers count remotes. Eden autogates MY: "one remote for the gate, another for the shutter… now all in one app".
- **Image:** Flat-lay by Gemini, labelled Ảnh minh họa.
- **Claims:**
  - Chia sẻ cho bao nhiêu người cũng được: "Chia sẻ người dùng: Không giới hạn"
  - Thu hồi quyền trên app: "thu hồi quyền truy cập chỉ với một thao tác"
  - App lưu ai mở cửa, lúc mấy giờ: "lưu lại lịch sử thao tác theo từng tài khoản người dùng"
  - Bảo hành 1 đổi 1 trong một năm nếu lỗi do nhà sản xuất: HTP's own term (Hughie, 1/12). It's also on the badge, top right of the image.
  - **8/12 offer**, all Hughie's own answers (Session 133, `product/htp-crm/messenger_ai.md`): 800k gồm công tắc và công lắp · lắp xong bấm thử, chạy được rồi mới trả tiền · lỗi nhà sản xuất trong 1 năm thì qua tận nhà đổi cái mới.

Primary text:
```
Nhà 5 người xài cửa cuốn có 2 cách: làm thêm remote cho từng người, hoặc cả nhà xài chung 1 cái rồi đi tìm nó.

Bên em lắp công tắc Wi-Fi Hunonic để mỗi người mở cửa bằng điện thoại của mình. Chia quyền cho bao nhiêu người cũng được, kể cả người giúp việc. Ai không dùng nữa thì thu hồi quyền trên app, khỏi đi đòi lại remote.

800k gồm công tắc và công lắp, làm tại nhà ở Cần Thơ. Lắp xong anh/chị bấm thử, cửa chạy được rồi mới trả tiền. Trong 1 năm có lỗi do nhà sản xuất thì bên em qua tận nhà đổi cái mới.

📞 0974 387 181
💬 Zalo: https://zalo.me/0974387181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Công tắc Wi-Fi 800k, chạy rồi mới trả tiền` · Description: `Chia quyền cho cả nhà trên app` · Button: `Gửi tin nhắn`

### H3. Cúp Wi-Fi, cửa vẫn mở được

**File:** [`creatives/2026-11-26/h3-hunonic-cup-wifi-1080x1350.png`](creatives/2026-11-26/h3-hunonic-cup-wifi-1080x1350.png) · **Set:** A (Hunonic)

- **Angle (1/12):** Answers the Wi-Fi worry before anyone asks: Bluetooth near the door, the app from anywhere. It replaces "Không đục tường, không đi lại dây". On 1/12 Hughie dropped that wording from every caption, headline and image. In Session 73, Gemini scored a comment-reply version of this idea ("Cúp wifi thì mở cửa sao shop?") 4.5 of 10 for cold audiences, so H3 is the most likely of the three to lose. If it does, Meta moves the budget to the ad that wins.
- **Borrowed from:** the objection itself, which is also a Messenger quick question ("Cúp Wi-Fi thì mở cửa sao?"). The closest developed-market pattern is power-cut education (Elisa BR, 125 days), the one O1 uses.
- **Image:** the same Gemini switch (Ảnh minh họa). New text: "Cúp Wi-Fi, cửa vẫn mở được", subline "Đứng gần cửa thì mở bằng Bluetooth trên điện thoại. / Có Wi-Fi thì ở xa cũng mở được.", callout "Công tắc Wi-Fi Hunonic Datic" and footer "Nhắn Zalo 0974 387 181". Swap in a photo of the real Datic when the units arrive.
- **Claims:**
  - Cúp Wi-Fi vẫn mở bằng Bluetooth khi đứng gần cửa: "điều khiển cục bộ ngay cả khi mất mạng" (Bluetooth checked on the product page, 26/11)
  - Ở xa vẫn mở được, thấy cửa mở bao nhiêu % và ai vừa mở: the app's remote control, "bao nhiêu %, ai mở cửa chỉ trong 1 giây"
  - Hợp với hầu hết motor phổ biến ở Việt Nam: "tương thích hoàn toàn với hầu hết các mô-tơ cửa cuốn phổ biến tại Việt Nam"
  - Bảo hành 1 đổi 1 trong một năm nếu lỗi do nhà sản xuất: HTP's own term (Hughie, 1/12). It's also on the badge, top right of the image.
  - **8/12 offer**, all Hughie's own answers (Session 133, `product/htp-crm/messenger_ai.md`): remote cũ vẫn xài bình thường · 800k gồm công tắc và công lắp · lắp xong bấm thử, chạy được rồi mới trả tiền · lỗi nhà sản xuất trong 1 năm thì qua tận nhà đổi cái mới. "Hợp với hầu hết motor" left the caption: the pay-after promise answers the fit worry better.

Primary text:
```
Mở cửa cuốn bằng điện thoại, lỡ cúp Wi-Fi thì sao?

Cúp Wi-Fi thì anh/chị đứng gần cửa vẫn mở được bằng Bluetooth trên điện thoại. Có Wi-Fi thì ở xa cũng mở được, trên app còn thấy cửa đang mở bao nhiêu phần trăm và ai vừa mở. Remote cũ vẫn xài bình thường.

Bên em lắp công tắc Wi-Fi Hunonic ở Cần Thơ, 800k gồm công tắc và công lắp tại nhà. Lắp xong anh/chị bấm thử, cửa chạy được rồi mới trả tiền. Trong 1 năm có lỗi do nhà sản xuất thì bên em qua tận nhà đổi cái mới.

📞 0974 387 181
💬 Zalo: https://zalo.me/0974387181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Công tắc Wi-Fi 800k, chạy rồi mới trả tiền` · Description: `Cúp Wi-Fi vẫn mở bằng Bluetooth` · Button: `Gửi tin nhắn`

### H4. Về quê ăn Tết, cửa nhà đóng chưa?

**File:** [`creatives/2026-11-26/h4-hunonic-tet-cua-dong-chua-1080x1350.png`](creatives/2026-11-26/h4-hunonic-tet-cua-dong-chua-1080x1350.png) · **Set:** A (Hunonic)

- **Angle:** Seasonal, and Gemini's top pick (9 of 10): a ground-floor shop left shut for Tết is the strongest reason to want the door's status on the phone. Run it 15/1 to 5/2/2027; Tết is 6/2.
- **Borrowed from:** ADT US: "Did You Close the Garage?". The Garage Door Guys AU (458 days) and Security Garage Doors AU (493 days) both lead with the same worry.
- **Image:** Scene by Gemini, labelled Ảnh minh họa. The notification card is HTP's own drawing.
- **Claims:**
  - Mở app thấy cửa đóng hay mở, bao nhiêu phần trăm, ai đóng: "bao nhiêu %, ai mở cửa" plus the per-user history
  - Lỡ quên thì đóng từ xa: remote open/close from the app
  - Cửa bị đóng mở bất thường, điện thoại báo liền: "Cảnh báo ngay lập tức khi cửa cuốn được đóng/mở bất thường". No ad claims an alert on every open.

**Note:** Schedule 15/1 to 5/2/2027 as its own ad, so its date-bound caption never runs in December.

Primary text:
```
Về quê ăn Tết, ngồi trên xe rồi mới nhớ: cửa cuốn nhà ở Cần Thơ đóng chưa ta?

Có công tắc cửa cuốn Wi-Fi Hunonic Datic, anh/chị mở app là thấy cửa đang đóng hay mở bao nhiêu phần trăm, ai đóng lần cuối. Lỡ quên thì đóng từ xa. Cửa bị đóng mở bất thường, điện thoại báo liền.

Nhà nào muốn lắp trước Tết thì nhắn sớm để bên em xếp lịch.

Bên em bảo hành 1 đổi 1 trong một năm nếu do lỗi của nhà sản xuất.

📞 0974 387 181
💬 Zalo: https://zalo.me/0974387181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Đi Tết xa, xem cửa cuốn trên điện thoại` · Description: `Công tắc Wi-Fi Hunonic · lắp trước Tết` · Button: `Gửi tin nhắn`

### O1. Cúp điện, cửa cuốn vẫn lên

**File:** [`creatives/2026-11-26/o1-binh-luu-dien-cup-dien-1080x1350.png`](creatives/2026-11-26/o1-binh-luu-dien-cup-dien-1080x1350.png) · **Set:** B (doors)

- **Angle:** The bình lưu điện as an add-on and a repair. It was second on the 14/11 next-ads list and feeds the bình attach target.
- **Borrowed from:** Elisa, Brazilian roller doors (125 days): "Do you know how to open your roller door when the power goes out?". Somfy DE: "Keine Sonne? Kein Problem."
- **Image:** Night scene by Gemini, labelled Ảnh minh họa.
- **Claims:**
  - Thường 5 đến 10 lần, tùy dung lượng bình: Website-HTP lib/bang-gia-specs.ts (PHU_KIEN_DUNG_CHO.binh)
  - Bình chai chỉ còn một hai lần: lib/lp-data.ts, FAQ "Sao biết bình lưu điện đã chai?"
  - Thay tận nhà, cả cửa không do bên em lắp; báo giá trước, làm xong mới trả: lib/lp-data.ts, remote-binh-luu-dien-cua-cuon-can-tho

**Note:** The copy rubric (§3) puts repair copy on Google first. This ad sells the bình as a product, so Facebook fits; if budget is tight, it can wait.

Primary text:
```
Cúp điện lúc 6 giờ chiều, xe còn ngoài đường, cửa cuốn đứng im.

Nhà ở Cần Thơ xài cửa cuốn motor nên có bình lưu điện. Bình còn tốt thì cúp điện cửa vẫn đóng mở được, thường 5 đến 10 lần tùy dung lượng bình. Bình đã chai thường chỉ còn một hai lần, hoặc cúp điện là cửa đứng im luôn.

Bên em thay bình lưu điện tận nhà, cả cửa không do bên em lắp. Báo giá trước, làm xong mới trả tiền.

📲 Nhắn hiệu motor hoặc ảnh hộp điều khiển, bên em báo loại bình hợp với cửa nhà mình.
📞 0974 387 181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Cúp điện, cửa cuốn vẫn lên` · Description: `Thay bình lưu điện tận nhà ở Cần Thơ` · Button: `Gửi tin nhắn`

### O2. Lắp trễ 1 ngày, bên em giảm 1%

**File:** [`creatives/2026-11-26/o2-dung-hen-tre-1-ngay-giam-1-1080x1350.png`](creatives/2026-11-26/o2-dung-hen-tre-1-ngay-giam-1-1080x1350.png) · **Set:** B (doors)

- **Angle:** The on-time leg of 3 ĐÚNG. None of 456 Vietnamese door ads promises a date with money behind it. The calendar shows the rule at a glance.
- **Borrowed from:** A South African door company (189 days) heads its ad with a guarantee: "ONLY PAY AFTER INSTALLATION". Roll Right UK: "From survey to fitted in under 2 weeks".
- **Image:** No photo. The calendar is drawn in HTML and marked Ví dụ.
- **Claims:**
  - 1% mỗi ngày trễ, tối đa 10%, trừ mưa bão, thiên tai: lib/lp-data.ts THREE_DUNG and FAQ_LATE, live on hungthanhphat.vn
  - Cọc 30%, nghiệm thu rồi mới trả phần còn lại: lib/lp-data.ts FAQ_DEPOSIT

**Note:** The promise is already on the site. An ad sends more people to hold you to it in the Tết rush, so check with Dad that the crew can keep dates.

Primary text:
```
Nhà sắp dọn vô ở mà cửa chưa lắp, thợ hẹn tới hẹn lui.

Ở Cần Thơ, bên em ghi ngày lắp vào hợp đồng. Lắp trễ so với ngày đó, Hưng Thành Phát giảm 1% giá trị hợp đồng cho mỗi ngày trễ, tối đa 10%. Không tính ngày mưa bão, thiên tai.

Cửa cắt tại xưởng Bình Thủy, thợ của xưởng mang tới lắp. Đặt cọc 30%, lắp xong chạy thử, nghiệm thu rồi mới trả phần còn lại.

📏 Nhắn kích thước cửa (ngang × cao) hoặc ảnh ô cửa, bên em báo giá.
📞 0974 387 181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Lắp trễ 1 ngày, giảm 1% hợp đồng` · Description: `Xưởng Bình Thủy · làm cửa từ 2005` · Button: `Gửi tin nhắn`

### O3. Đóng cửa cuốn, nhà vẫn có gió

**File:** [`creatives/2026-11-26/o3-khe-thoang-van-co-gio-1080x1350.png`](creatives/2026-11-26/o3-khe-thoang-van-co-gio-1080x1350.png) · **Set:** B (doors)

- **Angle:** Heat, the Cần Thơ afternoon problem, shown on a real HTP job (p01-cc-nan-bac).
- **Borrowed from:** KoolDoor AU (801 days): "Feeling the heat in your garage?"
- **Image:** Real HTP job photo, labelled Công trình bên em lắp.
- **Claims:**
  - Lỗ dập trên nan cho gió và ánh sáng vào khi cửa đóng: lib/lp-data.ts, FAQ "Khe thoáng, gioong, lông nheo là gì?"
  - Gioong, lông nheo chạy êm, bớt ồn: lib/lp-data.ts, khe thoáng page

Primary text:
```
Chiều nắng hắt vô mặt tiền, kéo cửa cuốn xuống kín mít thì trong nhà hầm.

Ở Cần Thơ, bên em làm cửa cuốn nan nhôm khe thoáng: lỗ dập trên nan cho gió và ánh sáng vào khi cửa đóng. Kéo cửa xuống giữa trưa vẫn thoáng, xe trong nhà vẫn khóa. Mẫu có gioong, lông nheo giữa các nan chạy êm, bớt ồn.

Cửa cắt tại xưởng Bình Thủy, thợ của xưởng mang tới lắp. Cọc 30%, lắp xong chạy thử mới trả phần còn lại.

📏 Nhắn kích thước ô cửa (ngang × cao), bên em gửi mẫu nan khe thoáng và báo giá.
📞 0974 387 181
📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
```
Headline: `Cửa cuốn khe thoáng, đóng cửa vẫn có gió` · Description: `Xưởng Bình Thủy, Cần Thơ` · Button: `Gửi tin nhắn`

## 3. Before launch

1. **Messenger bot routing.** Ad titles with "Hunonic" get the smart-lock greeting and the question "Khóa lắp cho cửa gì". Titles with "cửa cuốn" get the cửa cuốn price list and a door-size question. A switch lead needs neither. **1/12: fixed, live since about 08:25 UTC.** `messenger.py` has a `cong-tac` line (công tắc, hunonic, datic, smart door, wifi) after `khoa` and before `cua-cuon`: switch greeting, asks for a photo of the motor or switch, no catalog. CRM smoke suite 53/53. Before the deploy, the live file matched git HEAD. The new live file's sha256 starts `a57dbffa`. Rollback: copy `/opt/htp-crm/messenger.py.bak-2026-12-01-congtac` back, then `docker compose up -d --build app`. **Found 1/12:** the live CRM has 0 `fb_in` events since 24/11. The app is in Development mode, so Meta only sends Messenger webhooks for people with a role on the app. Even in Live mode, replying to strangers needs Advanced Access to `pages_messaging` (App Review and business verification). Until then the family answers ad leads in Meta Business Suite; the ad's own welcome message and quick questions don't depend on the app.
2. **Units, price and dealer terms.** There are no units in hand, no HTP price and no agreement. Session 58's advice stands: 2 or 3 units on HTP's terms, a showroom test with Tin Bình An, and a decision on 18/12. Until then the ads state no price and no warranty.
3. **A real photo for H3.** Replace Gemini's generic switch with the real Datic on the showroom wall once the units arrive.
4. **Warranty in writing.** Hunonic's page says 12 months in the spec table and 6 months in the warranty section. Get the real term from Hunonic in writing before any ad mentions it. **1/12:** Hughie set HTP's own term: 1 đổi 1 for one year if the fault is the manufacturer's. It's in the H1 to H4 captions and on the badge on the H1 to H3 images (`src/ads.html` `.bh`). If Hunonic only covers 6 months, HTP carries months 7 to 12. H4's image still needs the badge and the Zalo footer before 15/1.
5. **O2 at ad volume.** The 1%-per-day promise is live on the site. Confirm with Dad that the crew can keep contract dates through the Tết rush.
6. **Still open from 14/11.** The duplicate Page, one named person answering within 5 minutes, the Messages objective, the meta tag in the CRM, and FB_USER_TOKEN (expired 24/11, so the ad account can't be read).
7. **Gemini subscription.** On the account the browser uses, 4 Hydrogen, 4 Neon and 4 Carbon are all locked and only Tự động works, with an upgrade prompt at 489.000 ₫/tháng. The routing in CLAUDE.md assumes Neon and Hydrogen.

**Run plan**

- Ad set A (Hunonic): H1, H2 and H3 together. Objective Messages to Messenger, Cần Thơ +10 km, ages 25 to 60, Advantage+ placements, ₫80k to ₫100k a day (the 14/11 plan).
  - **1/12 version:** Engagement → Messenger, maximise conversations. Location: pin at the xưởng (10.0477682, 105.7590847), radius 20 km, people living in or recently in the area. Not the "Cần Thơ" location: since 1/7/2025 Cần Thơ includes Hậu Giang and Sóc Trăng. The pin covers Ninh Kiều, Cái Răng, Trà Nóc, Bình Minh, Phong Điền and Ô Môn (about 16 km) and leaves out Ngã Bảy, Vĩnh Long and Thốt Nốt. Ages 25 to 60, Advantage+ placements, ₫100k a day for 7 days (about ₫700k), review at 30 conversations.
  - **Message template:** greeting "Dạ Hưng Thành Phát ở Bình Thủy đây ạ. Anh/chị bấm câu hỏi bên dưới hoặc nhắn thẳng cho bên em nha." Questions: "Cửa nhà mình lắp được không?", "Giá lắp bao nhiêu?", "Cúp Wi-Fi thì mở cửa sao?" (the last one routes to `cong-tac` even without an ad title). **5/12:** each question now has its own answer (`ANSWERS` in `meta_launch_hunonic.py`: fit, trọn gói 800k + 1 đổi 1, Bluetooth), put on the live H1 to H3 with `--answers <campaign_id> --send`; Meta sends it the moment the button is tapped, no app needed. **8/12:** new buttons "Cửa cuốn nhà mình lắp được không?", "800k gồm những gì?" and "Khi nào qua lắp được?". The price is in the ad now, and nobody tapped the Wi-Fi question. Each answer carries the pay-after promise and ends on one easy question, not a phone number. The old three stay in `messenger.AD_ANSWERED`, so first-run chats still read as Meta's.
  - **Headlines:** each carries "Công tắc" or "Hunonic" so `detect_line` picks the switch line from `ads_context_data.ad_title`.
  - **Zalo (Hughie, 1/12):** every caption carries `💬 Zalo: https://zalo.me/0974387181`, the Zalo bot's burner account. The 📲 photo asks (H1, H2), H3's "Motor nhà mình có hợp không…" paragraph and H2's "Bên em lắp ngay chỗ công tắc cũ…" line are cut. Hughie then dropped "không đục tường / lắp ngay chỗ công tắc cũ" everywhere. That changed H1's description, rebuilt H3 on a new angle (see H3) and cut a sentence from H4's caption. Image footers (`src/ads.html` `.l1` on #h1 to #h3) now read "Nhắn Zalo 0974 387 181". They used to read "Lắp tại Cần Thơ, không đục tường" (H1, H2) and "Gửi ảnh motor, bên em xem trước" (H3). The three PNGs were re-rendered in place. Later on 1/12 Hughie had the Zalo line taken off the images as well. The footer is now "Xưởng Bình Thủy · làm cửa từ 2005" plus the hotline, with no `.l1` line; the captions keep the Zalo link. The bot (`zalo-bot/bot.js` `onDirectMessage`) never replies to a DM: it forwards the Zalo name and text to Khách Hàng qua web. So someone has to answer on that Zalo, and the account must let strangers find it by phone number.
- H4 runs as its own ad from 15/1 to 5/2/2027.
- Ad set B (doors): O1, O2 and O3. O2 also fits beside ads #1 and #2 (lắp xong mới trả tiền).
- Judge each set at 30 conversations, not before (14/11 rule).
- Stories and Reels: Advantage+ adapts the 4:5. No 9:16 versions were made this round.

## 4. How it was made

- **Research:** Meta Ad Library, logged out, headed Edge (`playwright-cli`): 9 exact-phrase searches (myQ, smart garage, open your garage, roller door app, Somfy) in US/AU/GB/FR/DE → 461 active ads in `../research/ad-library-smart-door-2026-11-26.json`. Read with the 13/11 world capture (1,646 ads). Unordered keyword search is noise (">50,000 results" for myQ); use `search_type=keyword_exact_phrase`.
- **Gemini (browser subscription via `tools/gemini_web.py`'s Edge profile):** concept review in `creatives/2026-11-26/src/gemini-critique.md` (brief: `src/neon-brief.md`). It scored H4 9/10, H2 8.5/10, H1 6/10 and the comment-reply idea 4.5/10; that idea was replaced by H3. Five scenes from the prompts in `src/prompts/`. **4 Hydrogen, 4 Neon and 4 Carbon are locked on the account** (upgrade prompt 489.000 ₫/tháng); only Tự động runs. `gemini_web.py ask --model neon` now stops on that upgrade dialog.
- **Getting images out of Gemini:** generated images are `blob:` URLs that Gemini revokes after load, so neither page `fetch` nor Playwright's request context can read them. Drawing the loaded `<img>` onto a canvas works (same-origin blob, so the canvas isn't tainted). Output is 928×1152 (about 4:5).
- **Rendering:** `src/ads.html` holds all 7 creatives as fixed 1080×1350 sections; serve the folder (`python -m http.server`, because `playwright-cli` blocks `file:`) and screenshot each `#id`. Font: Be Vietnam Pro.
- **Copy:** copy rubric §2/§4/§4b/§5 checked by script (banned words, superlatives, dashes, 80 to 150 words, hotline, Cần Thơ in line 1 or 2), then the humanizer pass (it removed three triads).
- **Marketing-for-Engineers** (goabstract, archived 2020): a link list. Used: AdEspresso (one focal point, 2 or 3 colours per image) and Copyhackers (test images while the copy stays fixed).

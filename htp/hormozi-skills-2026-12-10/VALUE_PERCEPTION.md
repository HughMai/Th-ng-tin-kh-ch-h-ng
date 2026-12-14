# VALUE_PERCEPTION.md: make the báo giá look like what HTP actually gives

**Skill:** `hormozi-skills:value-perception` · **Applied to:** the retail báo giá (the one document every buyer holds while deciding) and the names of what HTP sells · **Date:** Thu 10 Dec 2026
**Data:** `product/htp-crm/baogia.py` read today; `pricing.py`; the competitor scout of 23 Jul ([`../competitor-pricing.md`](../competitor-pricing.md)); [`../copy-rubric.md`](../copy-rubric.md). **Status:** proposal; no template was changed.

## 1. Current perception issues

- **It reads as a price list.** The báo giá opens with "…xin gửi bảng báo giá như sau", then rows of codes, then four short terms at the bottom. HTP's rarest promises arrive last, in the smallest type.
- **Parts are named the way the xưởng names them:** "Moto + rmoc 300kg", "KV 432 R", "Bình Tích Điện". The buyer can't see what each part does for them.
- **The warranty looks weak:** "12 tháng" against a market where 11 of 12 sites that state a term say 5 năm (rubric §3).
- **Extras are invisible** unless someone types them, so a buyer never learns a battery exists until the first power cut.

## 2. Naming

| Today | Proposed | Why |
|---|---|---|
| Moto + rmoc 300kg | Motor 300kg + remote chống dò mã | Says what it is and why it's safe (rolling-code remotes, `context/business-htp.md`) |
| Bình Tích Điện | Bình lưu điện: cúp điện cửa vẫn mở được | The outcome is the name |
| KV 432 R | Cửa cuốn khe thoáng KV 432 R (nan nhôm, có lỗ thoáng) | Keep the code for comparison, add the plain words |
| (nothing) | **3 ĐÚNG** for the guarantee block | Already the evergreen name; put it on paper |
| Bảo trì miễn phí | Lần bảo trì đầu tiên: vệ sinh ray, tra dầu, chỉnh lò xo, kiểm tra remote và bình lưu điện | Rubric §3b: name the contents, never "bảo trì" alone |
| Kiểm tra cửa | Phiếu kiểm tra 8 điểm, có ảnh (ray, lá cửa, trục cuốn, mô tơ, lò xo, bình lưu điện, remote, công tắc) | The phiếu is the product (rubric §3b) |
| Sửa cửa | **Cứu Cửa** (live name since the 14 Nov offer doc) | Keep |

Configurations for every cửa cuốn quote, named by what they do rather than Gold/Silver/Bronze:
- **Kéo tay**
- **Có motor**
- **Có motor, cúp điện vẫn mở**

## 3. Packaging: the same báo giá in a different order

| Order | Block | Content (all already in the CRM) |
|---|---|---|
| 1 | Giá chốt cho cửa nhà anh/chị | One total, VAT stated plainly next to it; the install date ⚠️ until đúng hẹn is on the báo giá |
| 2 | Bên em cam kết bằng văn bản (3 ĐÚNG) | Đúng vật tư: CO/CQ, đền 100% giá trị hợp đồng · Đúng hẹn: ngày lắp ghi trên giấy, trễ giảm 1% mỗi ngày, tối đa 10% · Đúng tiền: cọc 30%, lắp xong chạy thử mới trả phần còn lại · Bảo hành: nan 5 năm, motor và phụ kiện 1 năm |
| 3 | Chi tiết từng món | Today's rows, with the plain names from §2 |
| 4 | Thêm nếu cần | Bình lưu điện, remote thêm, khóa, each with its table price |
| 5 | Sau khi lắp | Hồ sơ cửa trên Zalo; lần bảo trì đầu tiên ⚠️; bên em nhắn trước khi hết bảo hành |

Every line in blocks 1–2 is a term already decided (14 Nov) or already printed. Only the order changes.

## 4. Framing

| Before (feature) | After (outcome) |
|---|---|
| Moto + rmoc 300kg: 3.300.000 | Motor 300kg + remote chống dò mã: mở cửa không cần xuống xe |
| Bình Tích Điện: 2.200.000 | Bình lưu điện: cúp điện vẫn mở được cửa, khỏi kẹt hàng trong tiệm |
| Có mặt khảo sát trong ngày | Đo trong ngày ở Cần Thơ, không tính phí đi lại |
| Đặt cọc 30%, lắp đặt xong mới thanh toán | Cọc 30%. Cửa chạy êm, ký nghiệm thu rồi mới trả 70% |

## 5. Value stack order

1. The door, cut in HTP's own xưởng to the measured size.
2. The 3 ĐÚNG guarantees and the warranty in years.
3. After-sale: hồ sơ cửa, the first bảo trì visit, the warranty reminder.
4. The add-on menu.

Guarantees go second because they are what no competitor matches. Today they come last.

## 6. Anchoring

- **The cost of the problem,** not a competitor's number: "cúp điện mà cửa không mở là mất một buổi bán"; "sửa motor từ 300.000đ, thay motor mới từ 3.300.000đ" (both real HTP prices, repair page).
- **Brand list prices only after a like-for-like check.** HTP's motors sell at 3.3–4.0M against 6.4–8.1M for Austdoor YH motors (competitor scout §6). That anchor is strong, but quote it only once someone confirms the Hùng Thịnh SH400/SH600 is a fair comparison. Otherwise it's a claim HTP can't stand behind ⚠️.
- **VAT:** show the total with VAT as the big number and the pre-VAT price under it, or the reverse, but state which one it is. Competitors' teaser prices exclude VAT, so an unlabelled HTP total looks 10% dearer for the same door.

## 7. Contrast

- Cúp điện: cửa kẹt, hàng trong tiệm ra không được → có bình lưu điện, cửa vẫn mở.
- Báo giá một dòng "trọn gói" → báo giá ghi từng món, so được với chỗ khác.
- Trả hết rồi mới thấy cửa → thấy cửa chạy rồi mới trả 70%.

## 8. Hidden value made explicit

| HTP does this today | Buyer sees it? | Say it as |
|---|---|---|
| Free travel and measuring inside Cần Thơ | No (8 of 24 competitors shout free shipping) | "Đo và đi lại trong Cần Thơ không tính phí" |
| CO/CQ for every door | Only in the terms | Hand it over at install, photo in hồ sơ cửa |
| The same xưởng does the warranty | No | "Bảo hành do chính xưởng làm cửa nhà mình" |
| Itemised quote that compares easily | Implicit | The anti angle: "Hỏi luôn đã gồm ray, motor, công lắp chưa" |
| 21 years in Bình Thủy, 500+ công trình | On the site | On the báo giá header |

## 9. Simplicity

- Put block 1 (total, date) where a phone shows it without scrolling. Most báo giá are read on Zalo.
- Three named configurations instead of a parts list (§2).
- One warranty sentence instead of three different numbers ([`OFFER_AUDIT.md`](OFFER_AUDIT.md) §3).

## 10. Result

Nothing here adds cost. The báo giá stops being a price list and starts carrying HTP's case: the guarantees on top, parts named by what they do, the battery offered every time, and the after-sale promised in writing.

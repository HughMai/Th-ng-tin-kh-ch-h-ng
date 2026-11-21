# FB Page cleanup — Hưng Thành Phát Door

Audit của 61 bài trên Page (2020-09-28 → nay), chạy 2026-08-07 qua Graph API.
Page: `104890471381054` · 166 followers.

**Nguyên tắc: KHÔNG xoá hàng loạt.** Page 5 năm tuổi là tài sản (tuổi Page + kho ảnh
công trình thật). Với người lạ ghé Page, chỉ ~6 bài trên cùng là quan trọng — đăng đều
sẽ đẩy bài cũ xuống nhanh hơn nhiều so với xoá. Chỉ xoá thứ **Google vẫn đọc dù nằm sâu**:
địa chỉ và số điện thoại sai.

---

## 🔴 Ưu tiên 1 — NAP sai (xoá hoặc sửa, 8 bài)

Page đang công khai **4 địa chỉ** và **5 số điện thoại** khác nhau. Đây là lỗi
NAP consistency mà `gbp-seo-audit.md` đã cảnh báo — Google đọc hết, và nó dìm thứ hạng
local. Đây là lý do phải dọn, không phải vì bài xấu.

Địa chỉ đã từng đăng: `105 Đường 3/2, P. Lê Lợi` · `105 đg 3/2, p. Hưng Lợi` ·
`281 Võ Văn Kiệt` · `235–237 Võ Văn Kiệt` (đúng, hiện tại)
→ hai bài ghi **cùng số 105 Đường 3/2 nhưng khác phường**.

Số đã từng đăng: `0945042345` (đúng) · `0913574077` (phụ, đúng) · `0963021639` ·
`0967680161` · `093574077` (thiếu 1 số).

| Ngày | Vấn đề | Link |
|---|---|---|
| 2022-02-12 | `105 đường 3/2` + số lạ `0963021639` | [bài](https://www.facebook.com/1860209888717364/posts/436104458259652) |
| 2021-11-29 | số lạ `0963021639` | [bài](https://www.facebook.com/1860209888717364/posts/386355033234595) |
| 2021-06-26 | `093574077` (sai số) + `0967680161` | [bài](https://www.facebook.com/1860209888717364/posts/278455007357932) |
| 2021-05-24 | `105 đg 3/2` **và** `281 Võ Văn Kiệt` cùng lúc | [bài](https://www.facebook.com/1860209888717364/posts/256388886231211) |
| 2021-03-29 | `105 đường 3/2, p. Hưng Lợi` | [bài](https://www.facebook.com/1860209888717364/posts/219437839926316) |
| 2021-01-19 | `105 đg 3/2, p. hưng lợi` | [bài](https://www.facebook.com/1860209888717364/posts/172963371240430) |
| 2020-09-30 | `105 Đường 3-2, P. Lê Lợi` + link `hungthanhphatdoor.com` (site chết) | [bài](https://www.facebook.com/1860209888717364/posts/106489567887811) |
| 2020-09-28 | link `hungthanhphatdoor.com/index.php` (site chết) | [bài](https://www.facebook.com/1860209888717364/posts/104899841380117) |

> Bài 2020-09-30 và 2020-09-28 có **ảnh công trình thật**. Nếu tiếc ảnh: sửa caption
> (bỏ địa chỉ cũ + link chết) thay vì xoá. Sửa nhanh hơn và giữ được ảnh.

## 🟠 Ưu tiên 2 — lạc nghề (xoá, 2 bài)

| Ngày | Vấn đề | Link |
|---|---|---|
| 2021-09-15 | Rao bán **4 nền đất** KDC Ngân Thuận — không liên quan cửa | [bài](https://www.facebook.com/1860209888717364/posts/333989331804499) |
| 2023-10-24 | *"Hàng chuẩn nước Pháp các nữ xinh đẹp tin dùng"* — mỹ phẩm? Đây là **bài mới nhất trước hôm nay**, người lạ thấy đầu tiên | [bài](https://www.facebook.com/1860209888717364/posts/1057042652367429) |

## 🟡 Ưu tiên 3 — lỗi chính tả trong bài còn hiển thị

`Lỗ lực` → **Nỗ lực** (3 bài: 2021-03-20, 2022-02-28, 2021-01-19) ·
`nhu cầy` → nhu cầu · `về đính` → về đích · `che trở` → che chở · `rễ thở` → dễ thở.
Sửa được thì sửa, không thì để — sẽ bị đẩy xuống.

## ⚪ Để nguyên — bài tâm sự / động lực của mẹ

~15 bài kiểu *"Bình yên từ nội tâm"*, *"Cùng nhau sống thuận với thiên nhiên"*,
*"Cho đi là nhận được"* (2020–2023).

**Đừng xoá.** Đó là giọng của mẹ, đã 3–5 năm, nằm rất sâu. Google không phạt vì nó, và
đăng đều 3 bài/tuần sẽ đẩy hết xuống dưới trong 2 tuần. Xoá chỉ tốn thời gian và mất lòng.

## ✅ Giữ và tận dụng — ảnh công trình cũ

2020-11-23 (4 album) · 2021-04-23 (5 bài ảnh) · 2021-03-28 · 2023-07-01 (2 album).
Đây là kho ảnh công trình 2020–2023 **chưa từng được dùng lại**. Sau khi dọn xong,
tải về và cho vào `content-machine/inbox/` — thêm hàng chục bài nữa cho `publish.py`.

---

## Việc phải làm bằng tay (API không làm được)

| Việc | Ở đâu | Vì sao phải tay |
|---|---|---|
| **Ghim bài tin cậy** (đăng 2026-08-07) | Page → bài → ⋯ → Ghim | API trả `#100 insufficient permissions` (New Pages Experience) |
| **Đổi tên Page** → `Hưng Thành Phát Door — Cửa Cuốn, Cửa Kéo, Nhôm Kính Cần Thơ` | Cài đặt Page → Tên | Đổi tên phải qua duyệt của Meta |
| **Đặt username** → `@cuacuonhungthanhphat` | Cài đặt Page → Tên người dùng | API trả `#3 no capability`. Hiện Page **chưa có** link đẹp — vẫn là dãy số |
| **Thêm hạng mục** Door Supplier · Window Installation Service | Cài đặt Page → Hạng mục | Đang chỉ có "Công ty xây dựng" |
| **Tin nhắn trả lời tự động** | Meta Business Suite → Hộp thư → Tự động hoá | Nội dung có sẵn ở `client-acquisition-sprint.md` §1.2 |
| **Xoá/sửa các bài ở trên** | Từng bài → ⋯ | Không tự động xoá — đây là Page của mẹ |

## ✅ ĐÃ THỰC HIỆN (2026-08-07)

### Hồ sơ Page
- **Số điện thoại**: `0913 574 077` → `0945 042 345` (hotline chính)
- **Địa chỉ**: trước đây **để trống** → `235–237 Võ Văn Kiệt, Cần Thơ`
- **Mô tả**: trước đây **để trống** → mô tả đầy đủ 21 năm / 500+ công trình / cam kết
- **Bài tin cậy**: đã đăng (chờ ghim tay)

### Dọn bài — 61 bài → 38 bài
- **Đã xoá 24 bài**: 2 bài lạc nghề (mỹ phẩm, bán đất) + 22 bài tâm sự/động lực.
- **Đã sửa caption 7 bài** kinh doanh có NAP sai — giữ nguyên ảnh công trình, chỉ thay
  địa chỉ/số cũ bằng NAP chuẩn.
- **Giữ nguyên 23 album ảnh không caption** — đây là kho ảnh 2020–2023 để tái sử dụng.
- **Giữ 4 bài** từng bị xếp nhầm vào "tâm sự" nhưng thật ra là bài kinh doanh
  (*"Bên mình làm rất đa dạng"*, *"Hệ vát cạnh đẹp mà giá tốt"*, *"nhận làm lắp đặt các
  loại cửa… ĐBSCL"*, *"Cần tư vấn xin gọi 0945042345"*).

**Sao lưu đầy đủ trước khi xoá**: [`fb-page-backup-2026-08-07.json`](fb-page-backup-2026-08-07.json)
— 61 bài, đủ nội dung + link + URL ảnh. Facebook không có Undo, file này là bản gốc duy nhất.

### ⚠️ Còn 1 bài phải sửa bằng tay
[2021-05-24](https://www.facebook.com/1860209888717364/posts/256388886231211) —
*"Hưng Thành Phát 105đg 3/2 Cần Thơ đt : 0913574077 hoặc 281 võ văn kiệt đt : 0945042345"*

Đây là bài **sai NAP nặng nhất** (2 địa chỉ cũ trong 1 bài) nhưng là bài ảnh kiểu cũ,
API trả `(#100) Failed to edit object`. Sửa 1 chạm trên điện thoại — thay caption bằng:

```
Hưng Thành Phát Door — cửa cuốn, cửa kéo, nhôm kính, kính cường lực.

📞 0945 042 345 · 235–237 Võ Văn Kiệt, P. Bình Thủy, TP. Cần Thơ · hungthanhphat.vn
```

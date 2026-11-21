# Bảng giá HTP — khách lẻ (KH) và đại lý (ĐL)

**Written:** 2026-08-11 · Giá lấy thẳng từ `product/htp-crm/pricing.py` — **không gõ tay ở đây.**
Companion: [`../flyers/`](../flyers) (tờ rơi A5) · logic tính giá: [`BAOGIA-PRICING-LOGIC.md`](../../product/htp-crm/BAOGIA-PRICING-LOGIC.md)

| File | What it is |
|---|---|
| `generate.py` | Sinh cả 2 bảng giá (HTML **và PDF**, tự báo lỗi nếu trang tràn). Giá: CRM `pricing.py` (chỉ đọc) + `../gia_them.py` |
| `bang-gia-khach-le.pdf` · `.html` | **Giá khách lẻ (lắp ráp).** 3 trang A4 |
| `bang-gia-dai-ly.pdf` · `.html` | **Giá đại lý (giao).** Giống hệt bản trên, chỉ khác con số |
| `qr-zalo.png` | QR → zalo.me/0913574077 (chép từ `../flyers/`), in ở trang 3 |
| `gia-lap-giao.xlsx` · `gia_lap_giao.py` | **1 sheet Excel: giá lắp (KH) + giá giao ĐL** cho mọi mục trên catalog 4 trang (danh sách đọc từ `../catalog/generate.py`). Ô vàng = chưa có giá, ghi tay. Sửa giá xong chạy lại `PYTHONIOENCODING=utf-8 python gia_lap_giao.py` |

**Cập nhật 2026-11-04:** thêm tole mạ màu / sơn tĩnh điện / siêu trường, song ngang thép & Inox,
DNC Series 01–07 (vào nhóm Úc, gồm ray dẫn hướng · lô cuốn · giá đỡ), phụ kiện cửa kéo (máng treo,
bản lề xoay, ác Inox). **Giá KH chép đúng bảng DNC; giá ĐL chưa có → in "Liên hệ".** Có giá đại lý thì
điền vào cột ĐL trong `htp/gia_them.py` rồi chạy lại. Thêm nội dung nên bảng giá thành **3 trang**:
cửa cuốn · cửa kéo + phụ kiện + nhôm kính · ví dụ, cần biết, vì sao chọn HTP, QR Zalo.

## Cách in

**Đưa file PDF cho tiệm in.** Khổ **A4, in màu, in 2 mặt**: tờ 1 = trang 1 (cửa cuốn) + trang 2
(cửa kéo, phụ kiện, nhôm kính); tờ 2 = trang 3 một mặt. Giấy 100–120gsm là đủ.

## Sửa giá — chỉ sửa một chỗ

Giá **không** nằm trong file này. Sửa trong `product/htp-crm/pricing.py`
(dict `_PRICES_KH` / `_PRICES_DL`, `_MOTOR_COST_*`, `_ACCESSORY_COST_*`), rồi chạy lại:

```bash
cd htp/bang-gia
PYTHONIOENCODING=utf-8 python generate.py
```

Sửa xong nhớ **in lại PDF** (xem lệnh trong `../flyers/README.md`).
Làm vậy thì bảng giá in ra và giá trong CRM **không bao giờ lệch nhau** — ba sửa giá một
chỗ, báo giá và tờ giấy đưa khách tự khớp. Nếu gõ tay vào file HTML, sớm muộn hai nơi sẽ lệch.

## Đã kiểm tra

- Cả 2 file PDF ra đúng **2 trang, khổ A4 210×297mm**, không tràn, không cắt chữ.
- Mọi con số trong bảng đều **do `pricing.py` tính ra**, kể cả ví dụ ở cuối trang 2
  (gọi thẳng `line_total()`, `motor_cost()`, `vat_amount()` — không cộng tay).
- Hai bản **chỉ khác nhau ở con số** — kiểm bằng máy: che hết số thì hai file trùng khít.
- Sửa lỗi `<td class="p" class="tbd">` (trùng thuộc tính `class`) khiến dòng **Liên hệ**
  trước đây không được tô màu nhấn. Giờ hiện đúng.

## ⚠️ Ba việc phải quyết trước khi phát rộng

### 1. Hai bản nhìn y hệt nhau — không còn dấu phân biệt

Theo yêu cầu của Hughie (2026-08-11), cả hai bản **chỉ ghi "BẢNG GIÁ"**, cùng một màu, không
đóng dấu "lưu hành nội bộ". Phân biệt bằng con số.

Đổi lại, rủi ro cầm nhầm là thật: chiết khấu ĐL trung bình **9,8%**, có dòng tới **21,4%**,
trong khi biên lợi nhuận gộp chỉ ~15%. Khách lẻ cầm nhầm bảng ĐL là lỗ nguyên đơn.

**Cách chắc nhất:** để bản ĐL ở xưởng, gửi riêng qua Zalo cho từng đại lý — đừng cầm theo khi
đi phát tờ rơi. Nếu phải in cả hai, in trên **giấy khác màu**.

**Số để kiểm tra nhanh:** cửa cuốn Đức **KV 380** — khách lẻ **1.450.000**, đại lý **1.300.000**.

### 2. Bốn dòng đang chiết khấu sâu hơn cả biên lợi nhuận

Biên lợi nhuận gộp của HTP khoảng **15%** (`clients/htp/discovery.md`). Bốn dòng này chiết
khấu cho đại lý **nhiều hơn 15%**, nghĩa là nhiều khả năng đang bán dưới giá vốn:

| Dòng | KH | ĐL | Chiết khấu |
|---|---|---|---|
| Cửa cuốn công nghệ Úc — Tole màu 5.2 zem | 700 | 550 | **21,4%** |
| Cửa cuốn Đài Loan — 6zem | 500 | 400 | **20,0%** |
| Cửa cuốn Đài Loan — 8zem | 560 | 460 | **17,9%** |
| Cửa kéo Không lá — 1.4ly | 800 | 660 | **17,5%** |

Đây **không phải lỗi in** — số này lấy đúng từ `pricing.py`, tức là CRM đang báo giá như vậy.
Có thể ba cố ý (hàng kéo khách, hoặc mấy dòng này biên cao hơn 15%), cũng có thể là giá cũ
chưa cập nhật. **Hỏi ba trước khi in bản ĐL.** Ngược lại, Maxpro và Máng cover chỉ chiết khấu
3,4% — đại lý sẽ thấy mỏng.

Ghi chú: `.agents/product-marketing.md` v5 ghi chiết khấu ĐL là "10–15%". Con số thật trong
`pricing.py` là **3,4% – 21,4%**, trung bình 9,8%. Tài liệu đang sai, nên sửa lại.

### 3. Ba dòng chưa có giá

Đang in là **"Liên hệ"** vì `pricing.py` không có giá — CRM cũng bắt nhập tay khi gặp mấy dòng này:

| Dòng | Thiếu ở |
|---|---|
| Cửa kéo **1.6ly** (cả có lá và không lá) | Cả KH và ĐL |
| Cửa cuốn Úc **Tole màu 5.2 zem blusc** | Chỉ thiếu giá ĐL (KH có: 900) |

Nếu thật sự có bán mấy loại này, thêm giá vào `pricing.py` rồi chạy lại — vừa hết "Liên hệ"
trên bảng giá, vừa hết phải nhập tay trong CRM.

## Một điều cần cân nhắc

Toàn bộ định vị của HTP là **"không cạnh tranh bằng giá"** — thắng bằng bảo chứng và uy tín
(`.agents/product-marketing.md` §Differentiation). Đưa khách một bảng giá đầy đủ là **mời họ
so từng dòng** với mấy chỗ báo giá mồi kiểu "từ 100K".

Vì vậy bảng giá này đặt **cam kết ngay cạnh con số** — mỗi trang đều có "lắp xong mới thanh
toán", "bồi thường 200%", "báo giá trước không phát sinh". Người ta so giá thì cũng phải đọc
luôn thứ mà chỗ khác không dám in.

Cách dùng an toàn nhất: **tờ rơi phát rộng, bảng giá chỉ đưa người thật sự hỏi.** Tờ rơi đã
có mã QR dẫn tới bảng giá trên web — ai quan tâm giá sẽ tự quét, và lần đó còn đo được trong GA4.

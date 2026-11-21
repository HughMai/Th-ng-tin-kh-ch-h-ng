# Catalog báo giá HTP

**Cập nhật 2026-11-10 (theo Hughie): 4 trang thay vì 6.**
- Giá mới: 13 mẫu nan Đức (`GIA_DUC` trong `htp/gia_them.py`, thắng giá CRM), tole sơn tĩnh điện
  700k / 800k / 1.000k, tole siêu trường 800k / 920k / 1.100k, song ngang thép mắc võng 900k / song vuông 1.100k,
  motor Úc **5.500.000** (`MOTOR_UC_KH`; CRM vẫn ghi 4.500.000), nay là một dòng trong bảng motor.
- Bỏ khỏi catalog: ô "Mẫu khác" (CT 5222 R, NO1), tole mạ màu, song ngang Inox, song tròn (chưa có giá),
  cả khối DNC Series, phụ kiện cửa kéo, mọi dòng phụ phí cửa nhỏ. Dữ liệu vẫn giữ trong `gia_them.py`
  vì bảng giá (`htp/bang-gia/`) còn đọc.
- Bình tích điện: 2 loại **YH, SH**, ô giá để trống để viết tay.
- Cửa cuốn công nghệ Úc: ảnh đầu dòng vẫn là ảnh minh họa (cùng kiểu các mục khác), thêm **dải 5 ô màu chụp
  mẫu tole thật** (`anh-mau/uc-1..5.jpg`, cắt từ IMG_8146–8151), ô cao 15mm để thấy gân tole.
- AL503 = 1.650.000 (Hughie, 10/11 lần 2) → không còn mẫu nào "Liên hệ báo giá".
- Làm bằng Claude Opus 5.5 (high) qua `agy` (gói Gemini) đến khi hết lượt, Claude Code làm nốt CSS + dàn trang.

**Cập nhật:** 2026-11-04 (lần 2) — **thiết kế lại** theo thương hiệu HTP (không còn giống mẫu DNC Door)
và **thêm sản phẩm mới** theo bảng giá DNC Hughie gửi (`Downloads/ewq`).
Theo yêu cầu của Hughie, catalog **không ghi cách tính giá** (không có ví dụ tính tiền).

**Thiết kế:** màu và chữ lấy từ website HTP (`Website-HTP/DESIGN.md`): navy `#0A2540` + vàng hổ phách
`#FBBF24`, một họ chữ Inter (đã kèm trong `fonts/`, in không cần mạng). Hình duy nhất của cả catalog là
**cái nan cửa cuốn**: mỗi mục mở bằng một nan navy có mép vàng, giá nằm trên một nan. Cam kết "lắp xong
mới thanh toán / bồi thường 200%" ghi đầy đủ một lần ở bìa, các trang sau là một dải chân trang.
(04/11 lần 3, theo Hughie: bỏ xấp nan mục lục + dải vàng "khảo sát miễn phí" ở bìa, bỏ phiếu hẹn khảo sát
ở trang cuối.)

**Sản phẩm mới (04/11/2026), giá KH chép đúng bảng DNC:** cửa cuốn tole mạ màu, tole sơn tĩnh điện,
tole siêu trường, song ngang mắc võng thép sơn tĩnh điện, song ngang Inox, cửa cuốn Úc DNC Series 01–07
(gồm ray dẫn hướng · lô cuốn · giá đỡ), phụ kiện cửa kéo (máng treo, bản lề xoay 1/2 cánh, ác Inox).
Giá các dòng này nằm ở **`htp/gia_them.py`**, chưa có trong CRM → **báo giá trong CRM phải nhập đơn
giá tay** cho chúng. Khi ba thêm vào `pricing.py` thì xóa dòng tương ứng ở `gia_them.py`.
Song ngang, 3 dòng tole mới và phụ kiện cửa kéo chưa có ảnh thật: dùng **ảnh AI** (`anh-ai/tole_ma_mau`,
`tole_son_tinh_dien`, `tole_sieu_truong`, `song_ngang_thep`, `song_ngang_inox`, `phu_kien_keo`), tạo
04/11/2026 bằng `google/gemini-3-pro-image` qua OpenRouter, lấy ảnh nhỏ trong bảng giá DNC làm mẫu dáng
sản phẩm. Chụp mẫu thật ở showroom thì thay vào cùng tên file.

| File | Là gì |
|---|---|
| `trang/catalog-htp-trang-1..4.jpg` | **Gửi Zalo.** 4 ảnh A4, 200 dpi |
| `catalog-htp.pdf` | **Đưa tiệm in.** A4 dọc, 4 trang = 2 tờ in 2 mặt. Đang mở trong Foxit thì `generate.py` báo lỗi, đóng file rồi chạy lại |
| `generate.py` | Sinh HTML → PDF → JPG. Giá: `product/htp-crm/pricing.py` (bảng KH, chỉ đọc) + `htp/gia_them.py` (dòng mới) |
| `fonts/` | Inter (latin + vietnamese, woff2) — chữ thương hiệu, nhúng sẵn |
| `export_web.py` | Đưa catalog lên website hungthanhphat.vn — giá + ảnh mẫu nan sang repo `Website-HTP` (xem mục dưới) |
| `tach_nen.py` | Xử lý ảnh chụp mẫu nan → `anh-mau/` |
| `anh-mau/` | 37 ảnh mẫu nan thật, 1800px. `_goc` = ảnh nghiêng đã tách nền trắng; `_mat` = ảnh thẳng mặt cắt sát nan. `uc-1..5` = mặt tole Úc thật (5 màu), 1600px |
| `anh-ai/` | Ảnh AI cho các trang chưa có ảnh thật (tấm liền, tole, song ngang, cửa kéo + phụ kiện, motor, nhôm kính) |
| `anh/` | Ảnh nén cho PDF. `generate.py` tự tạo |

## Nội dung 4 trang (từ 10/11/2026)
1. **Bìa** (tên, cam kết, showroom) + 10 mẫu nan Đức đầu tiên.
2. **Cửa cuốn nan nhôm công nghệ Đức** (tiếp): 9 mẫu + ô ghi chú — 19 mẫu tổng, ảnh chụp mẫu thật (Kovidoor, Mitadoor, Alumdoor, OneDoor). Mỗi thẻ có ảnh nghiêng (biên dạng nan) và ảnh thẳng mặt (chữ in, lỗ thoáng). OT70 chưa chụp nghiêng: ảnh trên là chính ảnh thẳng mặt đã tách nền (`GOC_FROM_FRONT` trong `tach_nen.py`). Dưới lưới: **motor & phụ kiện cửa cuốn** (motor 300/400/500kg + motor Úc, bình tích điện YH/SH, khóa ngang).
3. **Cửa cuốn tấm liền & song ngang**: Đài Loan, Úc 5.2 zem (ảnh tole thật), Inox 304, tole sơn tĩnh điện, tole siêu trường, song ngang thép sơn tĩnh điện.
4. **Cửa kéo** + **nhôm kính**.

Trang 2 vừa khít (ảnh thẻ nhỏ hơn trang 1 một chút: `.p2 .c-img 29mm`). Thêm dòng vào trang 2 thì phải bớt chỗ khác, không thì `generate.py` báo tràn.

Bản trước khi thiết kế lại (5 trang, kiểu DNC) được lưu ngoài repo, trong thư mục tạm của phiên Claude ngày 04/11/2026.

## Chụp thêm mẫu nan mới
1. Chụp 2 ảnh mỗi mẫu:
   - **ảnh nghiêng**, đặt tên theo mã, ví dụ `KV412.jpeg`;
   - **ảnh thẳng mặt**, thêm đuôi `-1`, ví dụ `KV412-1.jpeg`.
2. Chạy:
   ```bash
   cd htp/catalog
   python tach_nen.py "C:/Users/mth97/Pictures/HEIC Conversions/Express"
   ```
   - Ảnh nghiêng được tách nền bằng mô hình BiRefNet (~930MB, tự tải lần đầu, ~20 giây/ảnh).
   - Ảnh thẳng mặt được cắt theo khung trong `CROP_MAT`. Mẫu mới chưa có khung thì máy tự dò; nếu cắt lệch, thêm khung vào `CROP_MAT`.
3. Thêm mẫu vào `DUC_MODELS` trong `generate.py`.
4. Chạy `PYTHONIOENCODING=utf-8 python generate.py`. Trang nào bị tràn thì lệnh báo lỗi, không ra file hỏng.
5. Chạy `PYTHONIOENCODING=utf-8 python export_web.py` để website có mẫu mới. Có nguồn thông số (trang hãng) thì thêm vào `Website-HTP/lib/bang-gia-specs.ts`.

## Đưa lên website (hungthanhphat.vn)
> **10/11/2026: `export_web.py` đã khớp catalog 4 trang.** Cùng giá (`GIA_DUC` thắng CRM, motor Úc `MOTOR_UC_KH`
> 5.500.000) và cùng các khối đã bỏ: ô "Mẫu khác", tole mạ màu, song ngang Inox, song tròn, DNC Series, phụ kiện
> cửa kéo, phụ phí cửa nhỏ — không xuất lên web. Hai chỗ web ghi "Liên hệ" thay vì in giá:
> **tole sơn tĩnh điện** (Hughie 10/11: web để trống giá, catalog in vẫn in 700k / 800k / 1.000k — `WEB_KHONG_GIA`)
> và **bình tích điện YH / SH** (catalog in để trống ô giá). Úc có thêm dải 5 ảnh tole thật (`UC_SWATCHES`).

```bash
cd htp/catalog
PYTHONIOENCODING=utf-8 python export_web.py
```
- Ghi `Website-HTP/lib/bang-gia-data.ts` (giá, máy sinh — **không sửa tay**) và `Website-HTP/public/bang-gia/nan/*.webp` (43 ảnh: 38 ảnh mẫu nan + 5 ảnh tole Úc).
  Giá lấy từ `pricing.py` (bảng KH) **và** `htp/gia_them.py` (`GIA_DUC`, `MOTOR_UC_KH`, tole sơn tĩnh điện / siêu trường, song ngang thép). Ngưỡng tải motor (12 / 14,5m²) hỏi thẳng hàm CRM `resolve_motor_label`, không chép tay.
- Bốn trang dùng file này:
  - `/bao-gia-cua-cuon-can-tho`: 19 mẫu nan (lọc theo nhu cầu), tấm liền 5 nhóm (Úc kèm dải 5 ảnh tole thật), song ngang thép.
  - `/bang-gia-cua-nhom-kinh-can-tho`
  - `/bang-gia-phu-kien-can-tho` (**mới 04/11**): motor, bình tích điện YH / SH, khóa ngang, có ô chọn motor theo khổ cửa.
  - `/bang-gia-cua-keo-can-tho`
  Trang sản phẩm `/phu-kien-cua-cuon-can-tho` cũng đọc giá motor / khóa / bình từ file này.
- **Ba sửa giá trong CRM → chạy `generate.py` (PDF) và `export_web.py` (web)** → in và web khớp nhau.
- Website **thêm** phần nghiên cứu mà catalog in không có: độ dày, kiểu lỗ thoáng, nên dùng cho đâu — nằm ở `Website-HTP/lib/bang-gia-specs.ts`, viết tay, ghi nguồn (mitadoor.com.vn, alumdoor.vn, onedoor.com.vn, tra cứu 04/11/2026). Kovidoor là dòng Đức của Mitadoor; trang hãng không truy cập được nên thông số KV lấy từ bảng kỹ thuật 3 đại lý đăng trùng khớp (honghuyphat.com, cuacuonsg.com, mitadoordanang.com). MT5222R còn trống: chỉ 1 đại lý ghi móc 1.1mm / chân 1.3mm — đo mẫu thật rồi điền.
- Ảnh AI (`anh-ai/`) **chỉ** lên 3 trang bảng giá, cho sản phẩm chưa có ảnh thật (motor, motor Úc, bình, khóa, song ngang thép, Maxpro). Danh sách ở `MINH_HOA` trong `export_web.py` → `public/bang-gia/minh-hoa/`, mỗi ảnh luôn ghi "Minh họa". **Không bao giờ** đưa vào thư viện công trình hay trang sản phẩm: các trang đó hứa "ảnh thực tế, không phải ảnh mẫu" (`Website-HTP/public/products/README.txt`). Chụp được ảnh thật thì bỏ tên khỏi `MINH_HOA` và thay ảnh trên trang.
- "Áp dụng từ" trên web lấy ngày tạo `catalog-htp.pdf`, nên web và bản in luôn cùng ngày.

## ⚠️ Cần ba trả lời trước khi phát
1. ~~Giá cho 14 mẫu "Liên hệ báo giá"~~ → **10/11/2026: Hughie gửi đủ giá 14 mẫu** (`GIA_DUC` trong `gia_them.py`).
   Ba thêm các giá này vào `_PRICES_KH` trong `pricing.py`
   (đúng tên ở cột cuối `DUC_MODELS`, ví dụ `"Cửa cuốn công nghệ Đức|X205R": 1600`) thì xóa dòng tương ứng ở `GIA_DUC`,
   để CRM báo giá cùng số với catalog. Tương tự motor Úc: CRM 4.500.000, catalog 5.500.000.
2. **KV380R có phải "KV 380" trong CRM không?** Trên nan in **KV380R**. Catalog đang lấy giá 1.450.000 của "KV 380".
3. ~~**CT5122 (mẫu nan) và CT 5222 R (CRM, 2.200.000) có phải một mẫu không?**~~ **Không — hai mẫu khác nhau** (mitadoor.com.vn, 04/11/2026): CT5122 thuộc dòng tiêu chuẩn (móc 1.1mm, chân 1.1mm, 2 chân 1 vít); CT5222R thuộc dòng cao cấp (móc 1.2mm, chân 1.6mm, lông nheo chống ồn). Giữ hai dòng riêng như hiện tại; CT5122 vẫn cần giá riêng.
4. **Không ghi số năm bảo hành**, vì chưa chốt. Dải vàng chỉ in 2 cam kết đã công khai.

Thông số trên thẻ chỉ ghi những gì **in trên nan**: độ dày Alumdoor, nhôm 6063-T5 của OneDoor, dòng High class / Superior / Deluxe của Mitadoor. Không ghi gì khác.

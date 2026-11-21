# Bản đồ khu vực — nhà thầu & nội thất ĐBSCL

**File:** `htp/territory-map.csv` — 786 công ty, có SĐT, 6 tỉnh.
**Nguồn:** Google Maps (Places API). Chạy lại: `python tools/firecrawl/collect_dealers_mekong.py`

Đây **không phải** danh sách gọi lạnh. Đây là bản đồ khu vực để ba gọi — người ta
biết tên ba, nên cuộc gọi là ấm. Việc của Hughie là danh sách + bảng + cột kết quả.
Việc của ba là điện thoại.

## Mở bằng Google Sheets

File → Import → Upload → chọn `territory-map.csv` → Replace spreadsheet.
File đã lưu UTF-8 nên tiếng Việt hiển thị đúng, không bị lỗi font.

## Các cột

| Cột | Nghĩa |
|---|---|
| `tinh` / `khu_vuc` | Tỉnh và phường/quận. Lọc theo `tinh` để chia vùng gọi. |
| `ten` / `sdt` / `dia_chi` | Tên công ty, số điện thoại, địa chỉ |
| `loai` | nhà thầu / nội thất / thiết kế nội thất / xây dựng dân dụng |
| `uu_tien` | **cao** = công ty có đăng ký, đúng ngành → gọi trước. trung bình → gọi sau. thấp → để cuối. |
| `google_type` | Google phân loại: `general_contractor`, `furniture_store`, `building_materials_store`… |
| `so_danh_gia` / `diem` | Số đánh giá Google. **Chỉ tham khảo** — ở đây số đánh giá cao không có nghĩa là công ty lớn. |
| `ngay_goi` / `ket_qua` / `ghi_chu` | **Ba điền vào đây.** Ngày gọi, kết quả, ghi chú. |

## Cách làm

1. Lọc `uu_tien = cao` (280 dòng), rồi lọc thêm 1 tỉnh.
2. Gọi 30 cuộc. Điền `ngay_goi` + `ket_qua` mỗi cuộc.
3. Dừng lại xem: 30 cuộc ra bao nhiêu cuộc hẹn?

Nếu 30 cuộc không ra gì thì mất 1 ngày, và biết được kênh này không đúng —
biết trước khi xây thêm gì lên trên nó.

## Lưu ý

- Đã loại các công ty trùng với `htp/dealer-targets.csv` (danh sách nhôm kính ba đã có).
  Hai danh sách dùng song song, không trùng nhau.
- **Hậu Giang và Sóc Trăng** chỉ có 6 dòng — không phải thiếu dữ liệu. Sau sáp nhập
  tỉnh 2025, Google ghi địa chỉ hai nơi này thành "Cần Thơ", nên chúng nằm trong 336
  dòng Cần Thơ. Xem cột `dia_chi` để biết chính xác.
- Còn vài dòng sai ngành (gas, yến sào, cấp thoát nước) — dưới 1%, bỏ qua khi gặp.

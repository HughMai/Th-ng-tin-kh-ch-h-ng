# Logic Báo Giá — HTP CRM

Tài liệu này giải thích **toàn bộ cách tính giá** trong hệ thống báo giá, viết bằng
tiếng Việt để dễ đối chiếu và sửa. Code thật nằm ở [pricing.py](pricing.py) (bảng
giá + công thức) và [baogia.py](baogia.py) (xuất file Excel). Sửa số liệu ở đây
xong thì phải cập nhật lại trong `pricing.py` — file này KHÔNG tự động chạy vào hệ
thống, nó chỉ là bản tham chiếu.

> Nguồn gốc: toàn bộ logic được "port" (chuyển) nguyên bản từ công cụ báo giá gốc
> (`customer_form/index.html`). Công thức gốc tính ra đơn vị "nghìn đồng", CRM này
> quy đổi sang **đồng thật (VND)**.
>
> **Cập nhật 2026-07-17:** đối chiếu lại với bản gốc chính xác của công cụ (do
> Hughie cung cấp) và phát hiện bản port trước đó có **mẫu bịa** không tồn tại
> trong bảng giá thật (Cửa Cuốn Đức: KV 412, OT 70, LQ 71, CT 5122, MT 500 R,
> CT 5222 không-R) và **loại cửa bịa** "Nhôm Xingfa" (không có trong công cụ gốc).
> Tất cả đã được sửa lại đúng theo bản gốc — xem chi tiết bên dưới.

---

## 1. Hai loại khách hàng: KH và ĐL

Mọi bảng giá đều có **2 cột giá riêng**:

- **KH** = Khách hàng lẻ (giá bán ra, cao hơn)
- **DL** = Đại lý (giá sỉ, thấp hơn)

Khi lập báo giá, chọn `customer_type` là `"KH"` hoặc `"DL"` — hệ thống tự lấy
đúng bảng giá tương ứng.

**Đổi loại khách (Sửa thông tin, từ 30/11/2026):** đổi KH ↔ ĐL thì mọi báo giá
**chưa chốt** của khách tự tính lại theo bảng giá mới (`store.reprice_open_quotes`):
cửa theo bảng giá lấy giá mới; phụ kiện thêm nhanh (motor, bình tích điện) còn
đúng giá bảng cũ thì sang giá bảng mới (`pricing.gia_nhanh`); phụ kiện kiểu cũ của
báo giá cũng theo. Giữ nguyên: giá đặc biệt / thành tiền sửa tay, phụ kiện đã gõ
giá khác, cửa không có giá ở bảng mới, đơn đã chốt (tiền đã nằm trên đơn hoặc sổ
nợ) và báo giá nhanh chỉ có tổng tiền. Sửa thông tin mà không đổi loại thì không
tính lại gì.

---

## 2. Các loại cửa (DOOR_CONFIG)

Hệ thống có **3 loại cửa** (đã bỏ "Nhôm Xingfa" — loại này không có trong công cụ
gốc, là mục bịa thêm), mỗi loại có các trường lựa chọn riêng (loại → mẫu):

### 2.1 Cửa Cuốn (`cua_cuon`)
Chọn **Công nghệ** trước, rồi chọn **Mẫu** tương ứng:

| Công nghệ | Các mẫu |
|---|---|
| Cửa cuốn công nghệ Đức | 19 mẫu trong catalog cùng CT 5222 R và NO1 |
| Inox | 6zem, 8zem |
| Cửa cuốn công nghệ Đài Loan | 6zem, 8zem, 1ly |
| Cửa cuốn công nghệ Úc | Tole màu 5.2 zem, Tole màu 5.2 zem blusc |
| Tole sơn tĩnh điện | 0.6mm, 0.8mm, 1.0mm |
| Tole siêu trường | 1.0mm, 1.2mm, 1.4mm |
| Song ngang thép sơn tĩnh điện | Mắc võng, Song vuông |

`CUON_CATALOG_KH` trong `pricing.py` chứa các mức giá KH bổ sung từ catalog.
Nhập giá tay cho mẫu thiếu giá ở bảng đang chọn, gồm các dòng bổ sung khi báo giá ĐL.

### 2.2 Cửa Kéo (`cua_keo`)
Chọn **Loại**: Có lá / Không lá, rồi chọn **Mẫu**: 6zem, 8zem, 1ly, 1.2ly,
1.4ly, 1.6ly.

*(Không đổi — khớp bản gốc.)*

### 2.3 Cửa Nhôm Kính (`nhom_kinh`) — theo kiểu cửa (từ 24/11/2026)
Chọn **Kiểu cửa** (tên chung, như trang hungthanhphat.vn/san-pham), rồi **Chọn
mẫu (bảng giá)**. Kiểu cửa là tên in trên báo giá / biên nhận / hóa đơn và là
hình minh họa; mẫu chỉ chọn dòng giá ở mục 3.3 — kiểu cửa **không có giá riêng**:

| Kiểu cửa | Chọn mẫu → dòng giá |
|---|---|
| Cửa đi mở quay 1 / 2 / 4 cánh, mở trượt 2 / 4 cánh, xếp trượt | Nhôm Việt 1.2 / 1.4 / 2.0ly, Nhôm Nhập 1.4 / 2.0ly → "Cửa đi …"; Nhôm Maxpro hệ 55 / 65 / 83 |
| Cửa sổ mở quay 1 / 2 / 4 cánh, mở trượt 2 cánh, mở hất 1 / 2 cánh | Nhôm Việt 1.2 / 1.4ly, Nhôm Nhập 1.4ly → "Cửa sổ …"; Nhôm Maxpro hệ 55 / 65 / 83 |
| Vách kính cố định | Nhôm Việt 1.2 / 1.4ly, Nhôm Nhập 1.4ly → "Vách kính …" |
| Cửa kính bản lề sàn 1 / 2 cánh | Kính 10 ly / 12 ly |
| Lan can kính cầu thang / ban công | Tay gỗ, Tay nhôm 3D 2×2 / 3×3 / 4×4, Máng cover |

VD: "Cửa sổ mở hất 2 cánh" + "Nhôm Việt 1.4ly" tính theo giá "Nhôm Việt|Cửa sổ
1.4ly". Mẫu đầu tiên là **"— Nhập giá tay —"** (mẫu trống, chọn sẵn): ô đơn giá tay
hiện ngay, dòng in chỉ tên kiểu cửa — nhôm kính tạm thời báo giá tay (Hughie,
24/11/2026); chọn 1 mẫu ở trên nếu muốn theo bảng giá. **Kính và phụ kiện nhập tay**: kính ghi ở Ghi chú (in ngay dưới tên trên
chứng từ), phụ kiện là các dòng phụ kiện của cửa (mục 6). Bảng kiểu → mẫu → dòng
giá ở `pricing.NK_KIEU` / `_NK_MAU`.

Dòng lưu **trước 24/11/2026** giữ Phân loại / mẫu cũ dưới đây: vẫn tính giá, mở
sửa vẫn hiện đúng giá trị cũ, và `htp/catalog` vẫn in giá nhôm kính theo bảng này.
Kiểu cửa không cho chọn các phân loại cũ cho dòng mới.

| Phân loại (cũ) | Các mẫu |
|---|---|
| Nhôm Việt | Cửa đi 1.2ly, Cửa đi 1.4ly, Cửa đi 2.0ly, Cửa sổ 1.2ly, Cửa sổ 1.4ly, Vách kính 1.2ly, Vách kính 1.4ly |
| Nhôm Nhập | Cửa đi 1.4ly, Cửa đi 2.0ly, Cửa sổ 1.4ly, Vách kính 1.4ly |
| Nhôm Maxpro | Hệ 55, Hệ 65, Hệ 83 |
| Cửa kính bản lề sàn | 10 ly, 12 ly |
| Lan can cầu thang | Tay gỗ, Tay nhôm 3D 2×2, Tay nhôm 3D 3×3, Tay nhôm 3D 4×4, Máng cover |

Tất cả các mẫu trên **đều có giá trong bảng** (mục 3.3) — không còn phải nhập
tay như trước.

---

## 3. Bảng giá theo m² (đơn vị: nghìn đồng/m²)

Mỗi số trong bảng là **giá / m² tính bằng nghìn đồng**. Ví dụ `1450` nghĩa là
1.450.000đ/m².

### 3.1 Cửa Kéo

| Mẫu | Có lá (KH) | Có lá (ĐL) | Không lá (KH) | Không lá (ĐL) |
|---|---|---|---|---|
| 6zem | 640 | 560 | 540 | 480 |
| 8zem | 700 | 620 | 600 | 540 |
| 1ly | 760 | 680 | 660 | 600 |
| 1.2ly | 820 | 740 | 720 | 620 |
| 1.4ly | 900 | 820 | 800 | 660 |

### 3.2 Cửa Cuốn

**Công nghệ Đức**
| Mẫu | KH | ĐL |
|---|---|---|
| KV 380 R | 1.450 | 1.300 |
| KV 422 R | 1.750 | 1.600 |
| KV 432 R | 1.950 | 1.800 |
| KV 468 R | 2.150 | 2.000 |
| CT 5222 R | 2.200 | 2.100 |
| MT 5222 R | 2.300 | 2.200 |

**Inox**: 6zem — KH 1.700 / ĐL 1.600 · 8zem — KH 1.900 / ĐL 1.800

**Công nghệ Đài Loan**: 6zem — KH 500 / ĐL 400 · 8zem — KH 560 / ĐL 460 ·
1ly — KH 780 / ĐL 700

**Công nghệ Úc**: Tole màu 5.2 zem — KH 700 / ĐL 550 · Tole màu 5.2 zem
blusc — KH 900 *(ĐL không có giá riêng cho "blusc" — dùng giá "Tole màu 5.2
zem" thường, hoặc nhập tay nếu khách ĐL yêu cầu đúng loại blusc)*

### 3.3 Cửa Nhôm Kính (cập nhật giá KH 11/11/2026)

**Nhôm Việt**
| Mẫu | KH | ĐL |
|---|---|---|
| Cửa đi 1.2ly | 2.100 | 2.000 |
| Cửa đi 1.4ly | 2.200 | 2.200 |
| Cửa đi 2.0ly | 2.300 | 2.400 |
| Cửa sổ 1.2ly | 2.000 | 1.900 |
| Cửa sổ 1.4ly | 2.100 | 2.100 |
| Vách kính 1.2ly | 1.200 | 1.200 |
| Vách kính 1.4ly | 1.300 | 1.300 |

**Nhôm Nhập**
| Mẫu | KH | ĐL |
|---|---|---|
| Cửa đi 1.4ly | 2.400 | 2.400 |
| Cửa đi 2.0ly | 2.500 | 2.600 |
| Cửa sổ 1.4ly | 2.300 | 2.300 |
| Vách kính 1.4ly | 1.700 | 1.500 |

**Nhôm Maxpro**
| Hệ | KH | ĐL |
|---|---|---|
| Hệ 55 | 4.000 | 3.800 |
| Hệ 65 | 4.600 | 4.400 |
| Hệ 83 | 5.800 | 5.600 |

**Cửa kính bản lề sàn**
| Độ dày | KH | ĐL |
|---|---|---|
| 10 ly | 1.250 | 1.300 |
| 12 ly | 1.350 | 1.450 |

**Lan can cầu thang**
| Mẫu | KH | ĐL |
|---|---|---|
| Tay gỗ | 1.950 | 1.750 |
| Tay nhôm 3D 2×2 | 2.050 | 1.850 |
| Tay nhôm 3D 3×3 | 2.300 | 2.100 |
| Tay nhôm 3D 4×4 | 2.600 | 2.400 |
| Máng cover | 5.800 | 5.600 |

### 3.4 Cách sửa giá
Sửa trực tiếp 2 dict `_PRICES_KH` và `_PRICES_DL` trong `pricing.py`. Key có
định dạng:
- Cửa Kéo: `"Cửa Kéo|<Loại> - <Mẫu>"` ví dụ `"Cửa Kéo|Có lá - 6zem"`
- Các loại khác: `"<Phân loại/Công nghệ>|<Mẫu>"` ví dụ
  `"Cửa cuốn công nghệ Đức|KV 380"`, `"Nhôm Maxpro|Hệ 55"`

Nếu thêm mẫu mới, phải thêm **cả 2 chỗ**: option trong `DOOR_CONFIG` (để hiện
lên dropdown) VÀ giá trong `_PRICES_KH`/`_PRICES_DL` (để tính được tiền) —
nếu chỉ thêm 1 chỗ thì mẫu đó sẽ chọn được nhưng không tính ra giá (rơi vào
mục 4, phải nhập tay). Nhôm kính: thêm giá vào 2 bảng, rồi thêm 1 dòng
`"<mẫu>": "<dòng giá>"` vào nhóm của nó trong `_NK_MAU` — mọi kiểu cửa của nhóm
tự có mẫu đó.

---

## 4. Nhập tay — "Giá đặc biệt" (đơn giá đ/m² × diện tích)

Nhập tay có 2 đường vào, cùng 1 cách tính:

1. **Không khớp bảng giá:** nếu tổ hợp (loại cửa + công nghệ/phân loại + mẫu)
   không khớp key nào, dòng đó bắt buộc nhập tay.
2. **Giá đặc biệt (tùy chọn):** tick ô **"Giá đặc biệt (nhập tay)"** trên từng
   cửa để ép nhập tay **kể cả khi bảng giá CÓ giá** — dùng khi ba muốn tính giá
   riêng (thấp hơn) cho khách quen.

Số nhập vào là **đơn giá (đ/m²)**, hệ thống nhân với diện tích:
`thành_tiền = đơn_giá × ngang_mm × cao_mm / 1_000_000` (`is_manual_price = true`),
**không cộng phụ phí** (cửa nhỏ / Úc). Đây là công thức `pricing.manual_line_total()`,
mirror ở JS preview cả 2 form (wizard Bước 2/3 và form thêm/sửa hạng mục).

Lưu ý: chỉ `thành_tiền` được lưu (DB không có cột đơn giá). Khi **sửa** 1 dòng
nhập tay, đơn giá hiển thị được suy ngược: `đơn_giá = thành_tiền / diện_tích`.

---

## 5. Công thức tính tiền 1 cửa (bảng giá m²)

Với các cửa CÓ giá trong bảng (mục 3), công thức là:

```
Diện tích (m²)  = Ngang(mm) × Cao(mm) / 1.000.000

Thành tiền (đ)  = Giá_bảng(nghìn/m²) × Ngang(mm) × Cao(mm) / 1.000
                  + Phụ phí cửa nhỏ
                  + Phụ phí Úc (nếu có)
```

Ví dụ: Cửa Cuốn Đức KV 380 (giá KH = 1.450), kích thước 3000×2200mm
→ diện tích = 6.6 m² → giá gốc = 1450 × 3000 × 2200 / 1000 = **9.570.000đ**.
Vì 5m² ≤ 6.6m² < 8m² nên có phụ phí cửa nhỏ = 20.000đ/m² × 6.6m² = +132.000đ;
không phải công nghệ Úc nên không có phụ phí Úc → **Thành tiền = 9.702.000đ**.

### 5.1 Phụ phí cửa nhỏ (mọi loại cửa TRỪ Cửa Nhôm Kính)

Dựa vào diện tích m²:

| Diện tích | Phụ phí |
|---|---|
| < 5 m² | +40.000đ / m² |
| 5 m² – < 8 m² | +20.000đ / m² |
| ≥ 8 m² | 0 |

Cửa Nhôm Kính (`nhom_kinh`) **không** áp dụng phụ phí này — mọi phân loại con
của nó (Nhôm Việt/Nhôm Nhập/Nhôm Maxpro/Cửa kính bản lề sàn/Lan can cầu
thang) đều miễn phụ phí cửa nhỏ.

### 5.2 Phụ phí Cửa Cuốn công nghệ Úc

Nếu công nghệ = "Cửa cuốn công nghệ Úc" **và** diện tích < 8 m²:
→ cộng thêm **+600.000đ** (phí cố định, không nhân theo m²).

### 5.3 Đơn giá hiển thị trên báo giá (cột "Đơn giá")

```
Đơn giá/m² hiển thị = Giá_bảng × 1.000 + Phụ_phí_cửa_nhỏ_mỗi_m²
```
(Phụ phí Úc là phí cố định nên không gộp vào đơn giá/m², chỉ cộng thẳng vào
"Thành tiền".)

---

## 6. Phụ kiện — theo TỪNG cửa (từ 18/11/2026)

Phụ kiện nằm **dưới từng cửa**, không còn là 1 mục chung của báo giá. Mỗi cửa
có danh sách dòng phụ kiện riêng: **tên · số lượng · đơn giá** — chủ yếu gõ tay,
giá nhập bao nhiêu tính bấy nhiêu: `thành_tiền = SL × đơn_giá`. Đơn giá **0** =
**"Đã bao gồm"** (in đúng chữ đó, như mẫu nhôm kính — VD "Phụ kiện đồng bộ: 8
bản lề, 1 bộ khóa đa điểm").

Các nút chọn nhanh điền sẵn tên và giá, sửa lại được:

| Nút | Tên điền sẵn | Giá KH | Giá ĐL |
|---|---|---|---|
| + Motor + remote | theo diện tích **cửa đó**: < 12 m² → "Motor + remote 300kg" | 3.300.000 | 3.100.000 |
| | 12 – < 14.5 m² → "Motor + remote 400kg" | 3.500.000 | 3.300.000 |
| | ≥ 14.5 m² → "Motor + remote 500kg" | 4.000.000 | 3.900.000 |
| | Cửa cuốn công nghệ Úc → "Motor + remote Úc" | 5.500.000 | 4.300.000 |
| + Bình tích điện | "Bình tích điện" | 2.200.000 | 2.000.000 |
| + Phụ kiện cửa cuốn | Khóa ngang (tole) | 350.000 | 300.000 |
| | Khóa ngang (Úc) | 450.000 | 400.000 |
| | Bình tích điện YH / SH | Nhập tay | Nhập tay |
| + Phụ kiện nhôm kính (15/12/2026) | Kính trong cường lực 8 ly | 0 (đã bao gồm) | 0 |
| | Kính mờ cường lực 8 ly (+70.000đ/m²) | 70.000 × m² cửa đó | như KH |
| | Phụ kiện Candy | 0 (đã bao gồm) | 0 |
| | Lưới chống muỗi | 650.000 / bộ | như KH |
| | Khung bảo vệ (850.000đ/m²) | 850.000 × m² cửa đó | như KH |

Kính cường lực **tấm lẻ** (kính bàn, ốp bếp…) không phải phụ kiện: chọn Cửa
Nhôm Kính → Kiểu cửa **"Kính cường lực"** → mẫu **8 ly (450k/m²)** / **10 ly
(500k/m²)**, tính theo m² như mọi dòng bảng giá. Phòng / số cửa ghi ở **Ghi
chú** của cửa: báo giá in nó thành dòng thứ hai ngay dưới tên cửa.

Nút **"+ Phụ kiện khác"** thêm 1 dòng trống để gõ tay. SL điền sẵn = số
lượng của cửa. Dòng chọn nhanh **chưa ai sửa** sẽ tự đổi theo cửa (đổi kích
thước, số lượng, KH/ĐL); gõ vào dòng nào thì dòng đó giữ nguyên như đã gõ.
Mỗi dòng bắt buộc có tên **và** giá (ghi 0 nếu đã bao gồm) — để trống giá thì
không lưu được, tránh in nhầm "Đã bao gồm".

Trên **báo giá (Excel), biên nhận, hóa đơn**: mỗi phụ kiện in thành 1 dòng
"Phụ kiện: …" ở cột **Nội dung sản phẩm**, ngay dưới cửa của nó (hình minh họa
của cửa kéo dài xuống các dòng phụ kiện). Khi chốt, mỗi dòng thành 1 hạng mục
hóa đơn gắn với cửa đó (`order_items.parent_id`).

Lưu ở: `quote_items.phu_kien` (JSON `[{ten, sl, gia}]`). Hàm trong `pricing.py`:
`phu_kien_nhanh()` (giá điền sẵn), `clean_phu_kien()`, `phu_kien_of()`,
`phu_kien_total()`, `with_phu_kien()`.

### 6.0 Chi phí khác — không thuộc cửa nào

Phí vận chuyển, công tháo lắp, sửa chữa không có cửa mới… ghi ở ô **"Chi phí
khác"** của báo giá (mỗi dòng: `tên - số tiền`, hoặc `tên x2 - số tiền`), lưu
trong `quotes.accessories` dạng `"<tên> x<SL> =<giá>"`. In ở nhóm **"II. PHỤ
KIỆN & KHÁC"** sau các cửa.

### Phụ kiện kiểu cũ (báo giá trước 18/11/2026)

Báo giá cũ lưu phụ kiện chung trong `quotes.accessories` theo danh mục 5 món
(Moto + rmoc, Moto + rmoc Úc, Khóa ngang (tole), Khóa ngang (Úc), Bình Tích
Điện) — vẫn **tính giá y như trước** theo mục 6.1–6.2 dưới đây và in ở nhóm
"II. PHỤ KIỆN & KHÁC". Form không còn ô chọn 5 món này. Mở ô "Chi phí khác"
của 1 báo giá cũ sẽ thấy các món đó đã đổi thành dòng có giá sẵn, nên lưu lại
không mất tiền.

### 6.1 Motor — tính theo TỪNG bộ Cửa Cuốn (kiểu cũ)

Motor **không** có 1 giá cố định — giá phụ thuộc **diện tích của từng cửa cuốn**
trong báo giá (mỗi cửa cuốn cần 1 bộ moto riêng, tier chọn theo diện tích cửa đó):

| "Moto + rmoc" theo diện tích | Tier |
|---|---|
| < 12 m² | 300kg |
| 12 – < 14.5 m² | 400kg |
| ≥ 14.5 m² | 500kg |

"Moto + rmoc Úc" luôn là 1 tier cố định (không phụ thuộc diện tích).

**Giá motor (full VND):**

| Tier | Giá KH | Giá ĐL |
|---|---|---|
| Moto + rmoc 300kg | 3.300.000 | 3.100.000 |
| Moto + rmoc 400kg | 3.500.000 | 3.300.000 |
| Moto + rmoc 500kg | 4.000.000 | 3.900.000 |
| Moto + rmoc Úc | 4.500.000 | 4.300.000 |

Nếu báo giá có nhiều cửa cuốn + chọn moto cho từng cửa, hệ thống tự tính
tổng theo từng cửa (mỗi cửa 1 bộ, tier riêng theo diện tích cửa đó), rồi gộp
theo tier khi in ra Excel (ví dụ 2 cửa cùng ra tier 300kg thì in 1 dòng SL=2).

### 6.2 Phụ kiện không phải motor — tính 1 lần / báo giá (kiểu cũ, không nhân diện tích)

| Phụ kiện | Giá KH | Giá ĐL |
|---|---|---|
| Khóa ngang (tole) | 350.000 | 300.000 |
| Khóa ngang (Úc) | 450.000 | 400.000 |
| Bình Tích Điện | 2.200.000 | 2.000.000 |

Số lượng (SL) nhân trực tiếp vào giá (giá × SL).

### 6.3 "Chi phí khác" (tự do)

Dòng tự nhập tên + giá VND, không tra bảng — giá nhập bao nhiêu tính bấy
nhiêu × SL.

### 6.4 Cách sửa giá phụ kiện
Sửa trong `pricing.py` (dùng chung cho giá điền sẵn của nút chọn nhanh và báo giá cũ):
- Motor: `_MOTOR_COST_KH`, `_MOTOR_COST_DL`
- Phụ kiện khác (bình tích điện, khóa): `_ACCESSORY_COST_KH`, `_ACCESSORY_COST_DL`
- Ngưỡng diện tích motor (12 / 14.5 m²): `_MOTOR_TIERS`

---

## 7. Tổng cộng báo giá (file Excel xuất ra)

```
Cộng tiền hàng   = Tổng "Thành tiền" các cửa  +  Phụ kiện của từng cửa
                   +  Chi phí khác (và phụ kiện kiểu cũ) của báo giá
Thuế VAT (10%)   = round(Cộng tiền hàng × 0.10)   ← 0đ nếu báo giá chọn "không VAT"
TỔNG CỘNG        = Cộng tiền hàng + Thuế VAT
```

### 7.1 Có / không xuất VAT

Không phải đơn nào cũng xuất hoá đơn VAT (khách lẻ hay xin "giá không VAT"), nên
VAT là **tuỳ chọn từng báo giá**:

- Bật/tắt ở ô **"Xuất hóa đơn VAT (10%)"** khi lập báo giá — cả trên trang
  **Thông tin chung** (báo giá nhiều hạng mục) lẫn **bước 3 của "Khách hàng
  mới"** (tiếp nhận khách). Mặc định **BẬT**.
- Sửa lại lúc nào cũng được ở thẻ **"Thuế"** trên trang báo giá — **trước khi
  chốt**. Sau khi chốt báo giá bị khoá, đổi thuế ở mục **"Sửa thuế (VAT)"** trên
  trang đơn hàng — thao tác này **đồng bộ ngược** cờ VAT về báo giá gốc, nên file
  Excel xuất lại từ báo giá cũng khớp (không còn lệch).
- Khi tắt: dòng VAT **biến mất hẳn** khỏi bảng tổng kết, file Excel và hoá đơn
  (không in "0đ" — in 0đ chỉ làm khách thắc mắc).

Luồng dữ liệu:

| Nơi lưu | Ý nghĩa |
|---|---|
| `quotes.apply_vat` | 1/0 — mặc định 1. `quotes.value_vnd` **luôn là giá trước VAT**, không đổi theo cờ này. |
| `orders.apply_vat` | Sao chép từ báo giá lúc chốt. `orders.value_vnd` = tiền khách thật sự nợ → **đã gồm VAT** nếu cờ bật, **bằng đúng tiền hàng** nếu tắt. |

Đổi thuế trên đơn hàng sẽ tính lại `orders.value_vnd` (nên **còn nợ** của khách lẻ
tự động chạy theo). Với **đại lý**, sổ nợ đã bị ghi nợ số tiền gồm VAT lúc chốt —
`debt_entries` là sổ ghi-thêm-only (như sổ giấy), nên hệ thống **ghi thêm 1 dòng
điều chỉnh** ("Điều chỉnh VAT đơn hàng #N") chứ không sửa dòng ghi nợ cũ.
Làm tròn ("Làm tròn đơn hàng #N") và thêm / sửa / xóa hạng mục sau chốt ("Sửa
hạng mục đơn hàng #N", từ 26/11/2026) cũng vậy. Chỉ áp dụng cho đơn đại lý **có
trong sổ nợ** (có dòng sổ nợ ghi số đơn); đơn chốt lúc khách còn là KH thì tiền
nằm trên đơn, như khách lẻ.

Từ 02/12/2026 báo giá **đi theo đơn hàng** sau chốt (`store.sync_quote_from_order`):
báo giá đã chốt thì khóa, nên mọi sửa đổi (hạng mục, phụ kiện, VAT, làm tròn) làm
trên đơn, và báo giá được ghi lại y như đơn — cửa (có kích thước) thành hạng mục
báo giá kèm phụ kiện của nó, dòng không kích thước thành chi phí khác. Tổng trên báo
giá luôn bằng giá đơn. Ngày chốt (`quotes.updated_at`) giữ nguyên.

Biên nhận / hoá đơn của đơn đại lý lấy "Đặt trước / Đã thanh toán" từ sổ nợ
(`store.doc_paid`): số còn nợ trong sổ được tính cho đơn **mới nhất trước** (trả
tiền thì trừ đơn cũ trước, như sổ giấy). Ví dụ anh Cường: đơn 10.263.500, sổ nợ
còn 1.000.000 → Đặt trước 9.263.500.

Từ 02/12/2026, tiền có ghi số đơn (cọc từ báo giá, Thu tiền ở trang đơn, Điều chỉnh
trên thẻ đơn) trừ vào chính đơn đó trước, dư thì trừ đơn cũ: mỗi đơn nhận phần nợ
không quá số các dòng sổ nợ ghi số đơn đó còn lại (ghi nợ − trả). Phần sổ còn nợ mà
không dòng nào giải thích được (ghi nợ gõ tay không ghi số đơn) vẫn tính cho đơn mới
nhất trước. Ví dụ Quí Tân Quế: nhôm 56.481.600 rồi cửa kéo 2.535.000, trả 2.535.000
trên đơn cửa kéo → hoá đơn cửa kéo Đã thanh toán 2.535.000, Còn lại 0.

Các báo giá / đơn hàng có từ trước khi thêm tính năng này đều mặc định `apply_vat = 1`
— không có gì thay đổi so với trước.

Số tiền cũng được đọc thành **chữ tiếng Việt** ở cuối báo giá (ví dụ
"Mười ba triệu, bốn trăm bốn mươi hai nghìn đồng chẵn") — hàm `doc_so_tien()`.

Với các dòng giá thủ công (mục 4), "Thành tiền" lấy đúng số đã nhập, "Đơn giá"
hiển thị = Thành tiền / Diện tích (chỉ để hiển thị, không dùng để tính lại).

---

## 8. Tóm tắt luồng tính giá 1 dòng cửa

```
1. Có giá trong bảng (mục 3) cho tổ hợp product/công nghệ/mẫu + loại KH?
   CÓ  → Đơn giá/m² = giá bảng × 1.000
         + Phụ phí cửa nhỏ (mục 5.1, trừ Nhôm Kính)
         Thành tiền = Đơn giá/m² × Diện tích + Phụ phí Úc cố định (mục 5.2)
   KHÔNG → Bắt buộc nhập "Thành tiền" thủ công (mục 4)

2. Cộng phụ kiện của cửa đó (mục 6) — SL × đơn giá từng dòng, giá gõ tay.

3. Cộng chi phí khác của báo giá (mục 6.0; báo giá cũ: phụ kiện kiểu cũ).

4. Tổng cộng = (Tổng thành tiền cửa + phụ kiện + chi phí khác) × 1.10 (VAT)
               — × 1.00 nếu báo giá chọn "không xuất VAT" (mục 7.1)
```

---

## 9. File liên quan trong code

| File | Vai trò |
|---|---|
| `pricing.py` | Bảng giá + toàn bộ công thức (single source of truth), gồm `VAT_RATE` và `vat_amount()` |
| `baogia.py` | Xuất báo giá ra file Excel (.xlsx), gọi lại các hàm trong `pricing.py` |
| `app.py` | Tính giá khi lưu báo giá qua form (dòng ~343, ~670) |
| `views.py` | Hiển thị form chọn loại cửa / mẫu / phụ kiện |
| `store.py` | Lưu tổng giá trị báo giá vào DB (dòng ~799) |

⚠️ Bảng `quote_items`/`order_items` trong `store.py` vẫn còn cho phép giá trị
`'xingfa'` ở cấp CHECK constraint (lịch sử cũ) nhưng **không còn dropdown nào
tạo ra giá trị này nữa** — an toàn, không cần sửa schema.

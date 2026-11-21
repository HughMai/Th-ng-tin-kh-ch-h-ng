"""Sản phẩm thêm vào catalog + bảng giá ngày 04/11/2026, CHƯA có trong CRM.

Nguồn: bảng giá DNC Door Hughie gửi (Downloads/ewq), chép đúng tên, quy cách và giá.
- Giá KH = giá lắp ráp (khách lẻ), đã gồm vận chuyển + lắp đặt, chưa VAT.
- Giá ĐL = giá giao (đại lý): CHƯA CÓ → None → bảng giá đại lý in "Liên hệ".

Vì CRM (product/htp-crm/pricing.py) chưa có các dòng này, báo giá trong CRM
phải nhập đơn giá tay cho chúng. Khi ba thêm giá vào pricing.py thì xóa dòng
tương ứng ở đây, để giá chỉ nằm một chỗ.

Đọc bởi: htp/catalog/generate.py và htp/bang-gia/generate.py.

10/11/2026: Hughie gửi giá mới — giá 13 mẫu nan Đức (GIA_DUC), giá mới cho tole sơn tĩnh điện,
tole siêu trường, song ngang thép, và motor Úc (MOTOR_UC_KH). Giá KH = None nghĩa là chưa có giá:
catalog không in dòng đó, bảng giá in "Liên hệ".
"""

# Giá KH (đ/m²) cho mẫu nan công nghệ Đức mà CRM chưa có giá — Hughie gửi 10/11/2026.
# Khóa = tên mẫu trong CRM (cột cuối của DUC_MODELS trong catalog/generate.py).
# Có giá ở đây thì catalog dùng giá này, kể cả khi CRM có giá khác.
# Xóa dòng khi ba đã thêm giá vào CRM (product/htp-crm/pricing.py).
GIA_DUC = {
    "KV412": 1_500_000,
    "VIS 46R": 2_300_000,
    "VIS 50R": 3_500_000,
    "X205R": 1_600_000,
    "SD5231": 3_700_000,
    "MT502R": 2_200_000,
    "CT5122": 1_600_000,
    "OT70": 1_050_000,
    "AL70": 1_030_000,
    "AL503": 1_650_000,  # Hughie 10/11/2026 (lần 2)
    "AL75 khe thoáng": 2_200_000,
    "AL-VIP50": 1_900_000,
    "B5": 1_500_000,
    "B7": 1_700_000,
}

# Motor + rmoc Úc, đ/bộ, giá KH. Giá của Hughie 10/11/2026; CRM vẫn ghi 4.500.000
# ("Moto + rmoc Úc" trong pricing.py). Catalog dùng giá này. Xóa khi ba sửa giá trong CRM.
MOTOR_UC_KH = 5_500_000

# (tên, ảnh trong catalog/anh/ hoặc None, các ý đặc điểm, [(mẫu, giá KH đ/m² | None, giá ĐL đ/m² | None)])
# Tole mạ màu: catalog không in nữa (Hughie 10/11/2026), giữ lại cho bảng giá.
TOLE = [
    ("Cửa cuốn tole mạ màu", "tole_ma_mau",
     ["Tole mạ màu có độ bền cao.",
      "Có thể sử dụng bằng tay hoặc motor.",
      "Kích thước tối đa: 6 dem (4m × 4m), 8 dem (6m × 4m), 1 ly.",
      "Sử dụng phù hợp cho cửa nhà kho, Kios."],
     [("0.6mm (6 dem)", 865_000, None),
      ("0.8mm (8 dem)", 1_000_000, None),
      ("1.0mm (1 ly)", 1_120_000, None)]),
    ("Cửa cuốn tole sơn tĩnh điện", "tole_son_tinh_dien",
     ["Tăng độ bền màu, hạn chế tối đa trầy xước.",
      "Khả năng bảo vệ công trình cao.",
      "Kích thước tối đa: 6 dem (4m × 4m), 8 dem (6m × 4m), 1 ly.",
      "Sử dụng cho nhà kho, Kios, garage ô tô."],
     [("0.6mm (6 dem)", 700_000, None),     # giá 10/11/2026
      ("0.8mm (8 dem)", 800_000, None),
      ("1.0mm (1 ly)", 1_000_000, None)]),
    ("Cửa cuốn tole siêu trường", "tole_sieu_truong",
     ["Tăng độ bền màu, hạn chế tối đa trầy xước.",
      "Khả năng bảo vệ công trình cao.",
      "Sử dụng cho nhà xưởng, kho bãi, khu công nghiệp."],
     [("1.0mm (1 ly)", 800_000, None),      # giá 10/11/2026
      ("1.2mm (1.2 ly)", 920_000, None),
      ("1.4mm (1.4 ly)", 1_100_000, None)]),
]

SONG_NGANG = [
    ("Cửa cuốn song ngang, mắc võng thép sơn tĩnh điện", "song_ngang_thep",
     ["Mắc võng thép sơn tĩnh điện Ø14, dày 1.2mm, tối đa 6m × 5m.",
      "Song vuông 13 × 26, dày 1.2mm, tối đa 7m × 5m.",
      "Sử dụng cho trung tâm thương mại, ngân hàng."],
     [("Mắc võng", 900_000, None),          # giá 10/11/2026
      ("Song tròn", None, None),            # 10/11/2026: giá cũ 1.900.000 hết hiệu lực, chưa có giá mới
      ("Song vuông", 1_100_000, None)]),
    # Song ngang Inox: catalog không in nữa (Hughie 10/11/2026), giữ lại cho bảng giá.
    ("Cửa cuốn song ngang Inox", "song_ngang_inox",
     ["Mắc võng Ø14 Inox 304, dày 1mm, tối đa 6m × 5m.",
      "Song tròn Ø19 Inox 304, dày 0.9mm, tối đa 6m × 5m.",
      "Song vuông 13 × 26, Inox 304, dày 0.9mm, tối đa 7m × 5m.",
      "Song vuông 20 × 20, Inox 304, dày 0.9mm, tối đa 7m × 5m.",
      "Sử dụng cho trung tâm thương mại, ngân hàng."],
     [("Mắc võng", 3_280_000, None),
      ("Song tròn", 3_300_000, None),
      ("Song vuông 13 × 26", 3_710_000, None),
      ("Song vuông 20 × 20", 3_880_000, None)]),
]
# Phụ phí riêng của 5 dòng trên (theo bảng nguồn): cửa dưới 8m² cộng 800.000đ/bộ.
PHU_PHI_NHO = 800_000

# Cửa cuốn tấm liền, giá đã gồm phụ kiện "ray dẫn hướng – lô cuốn – giá đỡ"
# (lá, ray thép, trục cuốn, kệ đỡ chữ A). Xếp vào nhóm công nghệ Úc.
# Catalog không in nữa (Hughie 10/11/2026), giữ lại cho bảng giá.
# (mẫu, vật liệu, sơn, kích thước tối đa, màu, giá KH, giá ĐL)
DNC_SERIES = [
    ("DNC Series 01", "Thép LD Việt Nhật, dày 0.42 – 0.45mm", "Sơn mờ phủ Polyester",
     "C 4.5m × R 6.0m", "Vàng kem – Xanh ngọc, Kem sữa – Xám ghi", 1_250_000, None),
    ("DNC Series 02", "Thép mạ màu Sysco – CNS Taiwan AZ050, dày 0.46 – 0.49mm",
     "Sơn mờ 2 mặt phủ Polyester", "C 4.6m × R 6.0m",
     "Trắng – Xanh, Xanh – Xám, Kem – Xám", 1_420_000, None),
    ("DNC Series 03", "Thép mạ HK MCPP080 – BlueScope Steel, dày 0.50mm",
     "Sơn mờ 2 mặt phủ Polyester", "C 4.9m × R 6.2m",
     "Vàng kem, Xanh lá – Xám (mặt trái)", 1_710_000, None),
    ("DNC Series 05", "Thép mạ HK AZ100 APEX – BlueScope Steel, dày 0.51mm",
     "Sơn mờ 2 mặt phủ Polyester", "C 4.9m × R 6.2m",
     "Vàng kem, Xanh lá – Xám (mặt trái)", 1_750_000, None),
    ("DNC Series 06", "Thép COLORBOND ULT Activate – BlueScope Steel, dày 0.53mm",
     "Sơn mờ 2 mặt phủ Polyester", "C 5.0m × R 6.2m",
     "Vàng kem, Trắng, Xanh lá – Xám (mặt trái)", 1_935_000, None),
    ("DNC Series 07", "Thép mạ HK AL Zn, dày 0.55 – 0.58mm", "Sơn tĩnh điện 2 mặt",
     "C 4.9m × R 6.2m",
     "Ghi sần, Vàng kem, Cà phê, Trắng, Xám Xingfa, Xanh dương, Xanh ngọc", 1_490_000, None),
]

# Lựa chọn thêm cho cửa kéo. (tên, ĐVT, giá KH, giá ĐL)
# Catalog không in nữa (Hughie 10/11/2026), giữ lại cho bảng giá.
PHU_KIEN_KEO = [
    ("Máng treo", "mét", 420_000, None),
    ("Bản lề xoay 1 cánh", "bộ", 2_250_000, None),
    ("Bản lề xoay 2 cánh", "bộ", 4_500_000, None),
    ("Ác Inox", "mét", 95_000, None),
]


def gia(kh: int | None, dl: int | None, tier: str) -> int | None:
    """Giá theo bảng: KH (lắp ráp) hoặc DL (giao). None = chưa có giá."""
    return dl if tier == "DL" else kh

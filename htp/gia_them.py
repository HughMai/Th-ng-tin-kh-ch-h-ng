"""Mô tả sản phẩm và các dòng bảng giá ngoài catalog nhập từ bảng DNC.

Nguồn: bảng giá DNC Door Hughie gửi (Downloads/ewq), chép đúng tên, quy cách và giá.
- Giá KH = giá lắp ráp (khách lẻ), đã gồm vận chuyển + lắp đặt, chưa VAT.
- Giá ĐL = giá giao (đại lý): CHƯA CÓ → None → bảng giá đại lý in "Liên hệ".

Giá của các dòng đang in trong catalog đọc từ CRM. Giá KH = None thì catalog
bỏ dòng đó và bảng giá in "Liên hệ".
"""
import pricing


def _crm_price(cn: str, mau: str, tier: str) -> int | None:
    value = pricing.get_price("cua_cuon", cn, mau, tier)
    return value * 1000 if value is not None else None


def _crm_variants(cn: str, *models: str) -> list[tuple[str, int | None, int | None]]:
    return [(m, _crm_price(cn, m, "KH"), _crm_price(cn, m, "DL"))
            for m in (models or pricing.CUON_CATALOG_KH[cn])]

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
     _crm_variants("Tole sơn tĩnh điện")),
    ("Cửa cuốn tole siêu trường", "tole_sieu_truong",
     ["Tăng độ bền màu, hạn chế tối đa trầy xước.",
      "Khả năng bảo vệ công trình cao.",
      "Sử dụng cho nhà xưởng, kho bãi, khu công nghiệp."],
     _crm_variants("Tole siêu trường")),
]

SONG_NGANG = [
    ("Cửa cuốn song ngang, mắc võng thép sơn tĩnh điện", "song_ngang_thep",
     ["Mắc võng thép sơn tĩnh điện Ø14, dày 1.2mm, tối đa 6m × 5m.",
      "Song vuông 13 × 26, dày 1.2mm, tối đa 7m × 5m.",
      "Sử dụng cho trung tâm thương mại, ngân hàng."],
     _crm_variants("Song ngang thép sơn tĩnh điện", "Mắc võng", "Song tròn", "Song vuông")),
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

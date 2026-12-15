"""Báo giá price calculator — ported from the original standalone tool
(customer_form/index.html). Refreshed 2026-07-17 against a corrected copy of
that tool (Hughie's Downloads/index.html) — the previous port had several
fabricated Cửa Cuốn Đức mẫu with no real-world price and a placeholder Cửa
Nhôm Kính config; both are now replaced with the real mẫu list + full price
tables, and the fabricated standalone "Nhôm Xingfa" door type (never part of
the source tool) has been removed.

Single source of truth for both (1) rendering the cascading <select> options
in the multi-item quote form, and (2) authoritatively computing price on
POST. Same principle as product/qr-menu/app.py's api_order: never trust a
client-submitted price when get_price() finds a table match — the client-side
preview in the item form is UX only.

Formula note: the original JS computed `price * ngang_mm * cao_mm / 1_000_000`
and treated the raw output as "nghìn đồng" shorthand (a KV380 door at
3000x2200mm came out to "9570", read by the family as 9.570.000đ). This CRM
stores true VND, so the divisor here is 1000, not 1_000_000 — confirmed with
the business owner (line_total(1450, 3000, 2200) == 9_570_000).
"""
import json
import re

# Most số lượng a single hạng mục may carry (đại lý batch orders). Shared so the
# server validator (app._parse_qty) and the client steppers (views) can't drift.
MAX_SO_LUONG = 99

# Nhôm kính by its general name (Hughie, 24/11/2026), as hungthanhphat.vn/san-pham
# names them. The kiểu is what the documents print and what doc_draw draws;
# "Chọn mẫu" is the bảng giá row it reads (hệ nhôm + độ dày, kính, tay vịn), the
# same rows the old Phân loại → mẫu picked. Kính and phụ kiện are typed by hand:
# ghi chú, and the cửa's own phụ kiện lines.
NK_KIEU = {  # kiểu cửa -> its bảng giá group in _NK_MAU
    **dict.fromkeys(("Cửa đi mở quay 1 cánh", "Cửa đi mở quay 2 cánh", "Cửa đi mở quay 4 cánh",
                     "Cửa đi mở trượt 2 cánh", "Cửa đi mở trượt 4 cánh", "Cửa đi xếp trượt"), "di"),
    **dict.fromkeys(("Cửa sổ mở quay 1 cánh", "Cửa sổ mở quay 2 cánh", "Cửa sổ mở quay 4 cánh",
                     "Cửa sổ mở trượt 2 cánh", "Cửa sổ mở hất 1 cánh", "Cửa sổ mở hất 2 cánh"), "so"),
    "Vách kính cố định": "vach",
    "Cửa kính bản lề sàn 1 cánh": "san", "Cửa kính bản lề sàn 2 cánh": "san",
    "Lan can kính cầu thang": "lan_can", "Lan can kính ban công": "lan_can",
    "Cửa đi composite": "composite",
    "Kính cường lực": "kinh",  # a tấm kính on its own: kính bàn, ốp bếp (15/12/2026)
}
_MAXPRO = {f"Nhôm Maxpro hệ {he}": f"Nhôm Maxpro|Hệ {he}" for he in (55, 65, 83)}
_NK_MAU = {  # group -> {"Chọn mẫu" option: the bảng giá row it reads}
    "di": {"Nhôm Việt 1.2ly": "Nhôm Việt|Cửa đi 1.2ly", "Nhôm Việt 1.4ly": "Nhôm Việt|Cửa đi 1.4ly",
           "Nhôm Việt 2.0ly": "Nhôm Việt|Cửa đi 2.0ly", "Nhôm Nhập 1.4ly": "Nhôm Nhập|Cửa đi 1.4ly",
           "Nhôm Nhập 2.0ly": "Nhôm Nhập|Cửa đi 2.0ly", **_MAXPRO},
    "so": {"Nhôm Việt 1.2ly": "Nhôm Việt|Cửa sổ 1.2ly", "Nhôm Việt 1.4ly": "Nhôm Việt|Cửa sổ 1.4ly",
           "Nhôm Nhập 1.4ly": "Nhôm Nhập|Cửa sổ 1.4ly", **_MAXPRO},
    "vach": {"Nhôm Việt 1.2ly": "Nhôm Việt|Vách kính 1.2ly",
             "Nhôm Việt 1.4ly": "Nhôm Việt|Vách kính 1.4ly",
             "Nhôm Nhập 1.4ly": "Nhôm Nhập|Vách kính 1.4ly"},
    "san": {"Kính 10 ly": "Cửa kính bản lề sàn|10 ly", "Kính 12 ly": "Cửa kính bản lề sàn|12 ly"},
    "lan_can": {m: f"Lan can cầu thang|{m}" for m in (
        "Tay gỗ", "Tay nhôm 3D 2*2", "Tay nhôm 3D 3*3", "Tay nhôm 3D 4*4", "Máng cover")},
    "composite": {},  # no bảng giá yet: nhập giá tay (Hughie, 01/12/2026)
    "kinh": {m: f"Kính cường lực|{m}" for m in ("8 ly", "10 ly")},
}
# The old Phân loại -> mẫu lists, read off the same rows: an old line's edit form
# still lists its mẫu, and htp/catalog prints its nhôm kính price rows by them.
_NK_CU: dict[str, list[str]] = {}
for _row in (row for g in _NK_MAU.values() for row in g.values()):
    _cn, _mau = _row.split("|")
    if _mau not in _NK_CU.setdefault(_cn, [""]):
        _NK_CU[_cn].append(_mau)

RAY_MANG_TREO = "Máng treo"
RAY_MANG_OPTIONS = ("Ray thường", RAY_MANG_TREO)
RAY_MANG_AUTO = "Theo ghi chú/phụ kiện"

CUON_DUC = "Cửa cuốn công nghệ Đức"
CUON_CATALOG_KH = {
    CUON_DUC: {
        "KV412": 1500, "VIS 46R": 2300, "VIS 50R": 3500, "X205R": 1600,
        "SD5231": 3700, "MT502R": 2200, "CT5122": 1600, "OT70": 1050,
        "AL70": 1030, "AL503": 1650, "AL75 khe thoáng": 2200,
        "AL-VIP50": 1900, "B5": 1500, "B7": 1700,
    },
    "Tole sơn tĩnh điện": {"0.6mm (6 dem)": 700, "0.8mm (8 dem)": 800, "1.0mm (1 ly)": 1000},
    "Tole siêu trường": {"1.0mm (1 ly)": 800, "1.2mm (1.2 ly)": 920, "1.4mm (1.4 ly)": 1100},
    "Song ngang thép sơn tĩnh điện": {"Mắc võng": 900, "Song vuông": 1100},
}
_CUON_MAU = {
    "Cửa cuốn công nghệ Úc": ["", "Tole màu 5.2 zem", "Tole màu 5.2 zem blusc"],
    CUON_DUC: ["", "KV 380", "KV 422 R", "KV 432 R", "KV 468 R", "MT 5222 R",
               *CUON_CATALOG_KH[CUON_DUC], "CT 5222 R", "NO1"],
    "Cửa cuốn công nghệ Đài Loan": ["", "6zem", "8zem", "1ly"],
    "Inox": ["", "6zem", "8zem"],
    **{cn: ["", *models] for cn, models in CUON_CATALOG_KH.items() if cn != CUON_DUC},
}

DOOR_CONFIG = {
    "cua_cuon": {
        "label": "Cửa Cuốn",
        "fields": [
            {"key": "cong_nghe", "label": "Công nghệ", "type": "select",
             "options": ["", *_CUON_MAU]},
            {"key": "mau", "label": "Chọn loại", "type": "select-dynamic", "depends_on": "cong_nghe",
             "option_map": _CUON_MAU},
        ],
    },
    "cua_keo": {
        "label": "Cửa Kéo",
        "fields": [
            {"key": "cong_nghe", "label": "Loại", "type": "select", "options": ["", "Có lá", "Không lá"]},
            {"key": "mau", "label": "Chọn mẫu", "type": "select",
             "options": ["", "6zem", "8zem", "1ly", "1.2ly", "1.4ly", "1.6ly"]},
            # Not priced: picks số cánh for the sổ xưởng (so_xuong_keo) — có khóa = 1 cánh.
            {"key": "khoa", "label": "Trong khóa (trống = 2 cánh)", "type": "select",
             "options": ["", "phải", "trái"]},
            {"key": "ray_mang", "label": "Loại ray máng", "type": "select",
             "options": [RAY_MANG_AUTO, *RAY_MANG_OPTIONS]},
        ],
    },
    # Lines saved before 24/11/2026 keep their old Phân loại / mẫu ("Nhôm Việt" /
    # "Cửa đi 1.4ly"): their bảng giá rows below are unchanged, and option_map
    # keeps their mẫu lists (_NK_CU), which Kiểu cửa never offers a new line.
    "nhom_kinh": {
        "label": "Cửa Nhôm Kính",
        "fields": [
            {"key": "cong_nghe", "label": "Kiểu cửa", "type": "select", "options": ["", *NK_KIEU]},
            # "blank": the empty mẫu is a real choice, priced by hand (Hughie,
            # 24/11/2026: nhôm kính is nhập giá tay for now); the line prints the kiểu alone.
            {"key": "mau", "label": "Chọn mẫu (bảng giá)", "type": "select-dynamic",
             "depends_on": "cong_nghe", "blank": "— Nhập giá tay —",
             "option_map": {**{kieu: ["", *_NK_MAU[g]] for kieu, g in NK_KIEU.items()},
                            **_NK_CU}},
        ],
    },
}

# Bảng giá from the original calculator plus the Cửa cuốn retail catalog.
# Models without a price in a tier use the existing manual price field.
_PRICES_KH = {
    "Cửa Kéo|Có lá - 6zem": 640, "Cửa Kéo|Có lá - 8zem": 700, "Cửa Kéo|Có lá - 1ly": 760,
    "Cửa Kéo|Có lá - 1.2ly": 820, "Cửa Kéo|Có lá - 1.4ly": 900,
    "Cửa Kéo|Không lá - 6zem": 540, "Cửa Kéo|Không lá - 8zem": 600, "Cửa Kéo|Không lá - 1ly": 660,
    "Cửa Kéo|Không lá - 1.2ly": 720, "Cửa Kéo|Không lá - 1.4ly": 800,
    "Cửa cuốn công nghệ Đức|KV 380": 1450, "Cửa cuốn công nghệ Đức|KV 422 R": 1750,
    "Cửa cuốn công nghệ Đức|KV 432 R": 1950,
    "Cửa cuốn công nghệ Đức|KV 468 R": 2150, "Cửa cuốn công nghệ Đức|CT 5222 R": 2200,
    "Cửa cuốn công nghệ Đức|MT 5222 R": 2300,
    "Inox|6zem": 1700, "Inox|8zem": 1900,
    "Cửa cuốn công nghệ Đài Loan|6zem": 500, "Cửa cuốn công nghệ Đài Loan|8zem": 560,
    "Cửa cuốn công nghệ Đài Loan|1ly": 780,
    "Cửa cuốn công nghệ Úc|Tole màu 5.2 zem": 700, "Cửa cuốn công nghệ Úc|Tole màu 5.2 zem blusc": 900,
    **{f"{cn}|{mau}": price for cn, models in CUON_CATALOG_KH.items() for mau, price in models.items()},
    # Nhôm Việt
    "Nhôm Việt|Cửa đi 1.2ly": 2100, "Nhôm Việt|Cửa đi 1.4ly": 2200, "Nhôm Việt|Cửa đi 2.0ly": 2300,
    "Nhôm Việt|Cửa sổ 1.2ly": 2000, "Nhôm Việt|Cửa sổ 1.4ly": 2100,
    "Nhôm Việt|Vách kính 1.2ly": 1200, "Nhôm Việt|Vách kính 1.4ly": 1300,
    # Nhôm Nhập
    "Nhôm Nhập|Cửa đi 1.4ly": 2400, "Nhôm Nhập|Cửa đi 2.0ly": 2500,
    "Nhôm Nhập|Cửa sổ 1.4ly": 2300, "Nhôm Nhập|Vách kính 1.4ly": 1700,
    # Nhôm Maxpro
    "Nhôm Maxpro|Hệ 55": 4000, "Nhôm Maxpro|Hệ 65": 4600, "Nhôm Maxpro|Hệ 83": 5800,
    # Cửa kính bản lề sàn
    "Cửa kính bản lề sàn|10 ly": 1250, "Cửa kính bản lề sàn|12 ly": 1350,
    # Lan can cầu thang
    "Lan can cầu thang|Tay gỗ": 1950, "Lan can cầu thang|Tay nhôm 3D 2*2": 2050,
    "Lan can cầu thang|Tay nhôm 3D 3*3": 2300, "Lan can cầu thang|Tay nhôm 3D 4*4": 2600,
    "Lan can cầu thang|Máng cover": 5800,
    # Kính cường lực tấm lẻ (Hughie, 15/12/2026)
    "Kính cường lực|8 ly": 450, "Kính cường lực|10 ly": 500,
}
_PRICES_DL = {
    "Cửa Kéo|Có lá - 6zem": 560, "Cửa Kéo|Có lá - 8zem": 620, "Cửa Kéo|Có lá - 1ly": 680,
    "Cửa Kéo|Có lá - 1.2ly": 740, "Cửa Kéo|Có lá - 1.4ly": 820,
    "Cửa Kéo|Không lá - 6zem": 480, "Cửa Kéo|Không lá - 8zem": 540, "Cửa Kéo|Không lá - 1ly": 600,
    "Cửa Kéo|Không lá - 1.2ly": 620, "Cửa Kéo|Không lá - 1.4ly": 660,
    "Cửa cuốn công nghệ Đức|KV 380": 1300, "Cửa cuốn công nghệ Đức|KV 422 R": 1600,
    "Cửa cuốn công nghệ Đức|KV 432 R": 1800, "Cửa cuốn công nghệ Đức|KV 468 R": 2000,
    "Cửa cuốn công nghệ Đức|CT 5222 R": 2100, "Cửa cuốn công nghệ Đức|MT 5222 R": 2200,
    "Inox|6zem": 1600, "Inox|8zem": 1800,
    "Cửa cuốn công nghệ Đài Loan|6zem": 400, "Cửa cuốn công nghệ Đài Loan|8zem": 460,
    "Cửa cuốn công nghệ Đài Loan|1ly": 700,
    "Cửa cuốn công nghệ Úc|Tole màu 5.2 zem": 550,
    # Nhôm Việt
    "Nhôm Việt|Cửa đi 1.2ly": 2000, "Nhôm Việt|Cửa đi 1.4ly": 2200, "Nhôm Việt|Cửa đi 2.0ly": 2400,
    "Nhôm Việt|Cửa sổ 1.2ly": 1900, "Nhôm Việt|Cửa sổ 1.4ly": 2100,
    "Nhôm Việt|Vách kính 1.2ly": 1200, "Nhôm Việt|Vách kính 1.4ly": 1300,
    # Nhôm Nhập
    "Nhôm Nhập|Cửa đi 1.4ly": 2400, "Nhôm Nhập|Cửa đi 2.0ly": 2600,
    "Nhôm Nhập|Cửa sổ 1.4ly": 2300, "Nhôm Nhập|Vách kính 1.4ly": 1500,
    # Nhôm Maxpro
    "Nhôm Maxpro|Hệ 55": 3800, "Nhôm Maxpro|Hệ 65": 4400, "Nhôm Maxpro|Hệ 83": 5600,
    # Cửa kính bản lề sàn
    "Cửa kính bản lề sàn|10 ly": 1300, "Cửa kính bản lề sàn|12 ly": 1450,
    # Lan can cầu thang
    "Lan can cầu thang|Tay gỗ": 1750, "Lan can cầu thang|Tay nhôm 3D 2*2": 1850,
    "Lan can cầu thang|Tay nhôm 3D 3*3": 2100, "Lan can cầu thang|Tay nhôm 3D 4*4": 2400,
    "Lan can cầu thang|Máng cover": 5600,
    # shortcut: ĐL pays the KH price for kính lẻ until Hughie gives a ĐL one
    "Kính cường lực|8 ly": 450, "Kính cường lực|10 ly": 500,
}
# Each kiểu cửa × its "Chọn mẫu" reads the row above it names, so a kiểu adds no
# price of its own: "Cửa sổ mở hất 2 cánh|Nhôm Việt 1.4ly" = "Nhôm Việt|Cửa sổ 1.4ly".
for _table in (_PRICES_KH, _PRICES_DL):
    _table.update({f"{kieu}|{mau}": _table[row] for kieu, g in NK_KIEU.items()
                   for mau, row in _NK_MAU[g].items() if row in _table})


def _price_key(product: str, cong_nghe: str, mau: str) -> str:
    if product == "cua_keo":
        return f"Cửa Kéo|{cong_nghe} - {mau}"
    return f"{cong_nghe}|{mau}"


def get_price(product: str, cong_nghe: str, mau: str, customer_type: str) -> int | None:
    """Per-unit table price, or None if there's no exact match (caller must
    fall back to a required manual VND field in that case)."""
    table = _PRICES_DL if customer_type == "DL" else _PRICES_KH
    return table.get(_price_key(product, cong_nghe or "", mau or ""))


def area_m2(ngang_mm: int, cao_mm: int) -> float:
    """Door area in m² from millimetre dimensions."""
    return (ngang_mm or 0) * (cao_mm or 0) / 1_000_000


def get_surcharges(product: str, cong_nghe: str, area: float) -> tuple[int, int]:
    """Small-door + Úc-tech surcharges as (per_sqm_vnd, flat_vnd), both FULL VND.

    Ported from the Apps Script ``getSurcharges_``: every door except Cửa Nhôm
    Kính carries a per-m² small-size surcharge (+40k under 5m², +20k under 8m²),
    and a Cửa cuốn công nghệ Úc under 8m² carries a flat +600k."""
    per_sqm = 0
    if product != "nhom_kinh":
        if area < 5:
            per_sqm = 40_000
        elif area < 8:
            per_sqm = 20_000
    flat = 600_000 if (cong_nghe == "Cửa cuốn công nghệ Úc" and area < 8) else 0
    return per_sqm, flat


def line_total(price_per_unit: int, ngang_mm: int, cao_mm: int,
               per_sqm_vnd: int = 0, flat_vnd: int = 0) -> int:
    """Door line total: table price × area, plus the small-door per-m² surcharge
    and any flat fee. ``price_per_unit`` is the scaled table price (×1000 = đ/m²);
    the surcharge args are FULL VND from ``get_surcharges``. With both surcharges
    at their 0 default this is the original ``price × ngang × cao / 1000``."""
    base = price_per_unit * ngang_mm * cao_mm // 1000
    surcharge = per_sqm_vnd * ngang_mm * cao_mm // 1_000_000  # per_sqm_vnd × area_m²
    return base + surcharge + flat_vnd


def manual_line_total(dongia_per_m2: int, ngang_mm: int, cao_mm: int) -> int:
    """Special hand-entered price: đơn giá in FULL đ/m² × door area, no catalog
    surcharges (it's a negotiated all-in rate). đơn giá here is NOT the ×1000
    scaled table value — it's full VND per m², e.g. 1_300_000."""
    return (dongia_per_m2 or 0) * (ngang_mm or 0) * (cao_mm or 0) // 1_000_000


# VAT on the Cộng tiền hàng. Not every job is billed with tax — khách lẻ often
# want the giá không VAT — so it's opt-out per báo giá (quotes.apply_vat) and per
# đơn hàng (orders.apply_vat). Every place that shows tax goes through
# vat_amount(): the báo giá summary, the xlsx, the hóa đơn, and
# store.recompute_order_value.
VAT_RATE = 0.1


def vat_amount(subtotal: int, apply_vat: bool = True) -> int:
    """Thuế VAT for a pre-VAT subtotal — 0đ when the quote/order opted out."""
    return round(subtotal * VAT_RATE) if apply_vat else 0


# Làm tròn tổng tiền (Hughie, 24/11/2026): a báo giá / đơn hàng may round its
# tổng (after VAT) down or up, kept as quotes.lam_tron / orders.lam_tron =
# '<xuong|len>:<bước>'. The rule is stored, not an amount, so the tổng stays
# round when a cửa is added or edited afterwards.
# Or a tổng typed by hand (Hughie, 03/12/2026), kept with the total it was typed
# for as 'tay:<tổng>@<gốc>' (05/12). It applies only while the total is still that
# gốc: once a hạng mục or VAT changes it, the typed tổng drops and the page asks
# for it again. Kept as the difference, it carried a discount sized for a 10tr
# đơn onto the 1.2tr left after its cửa was deleted (audit 05/12).
LAM_TRON_BUOC = {1_000: "nghìn", 10_000: "chục nghìn", 100_000: "trăm nghìn",
                 1_000_000: "triệu"}


def lam_tron_hop_le(mode) -> str:
    """``mode`` if it is a rule we offer or a 'tay:<tổng>@<gốc>', else '' (không làm tròn)."""
    huong, _, buoc = (mode or "").partition(":")
    if huong == "tay":
        tong, _, goc = buoc.partition("@")
        return mode if tong.isdecimal() and goc.isdecimal() and int(goc) else ""
    return mode if huong in ("xuong", "len") and buoc.isdigit() and int(buoc) in LAM_TRON_BUOC else ""


def tong_tien(cong: int, apply_vat: bool, lam_tron: str = "") -> tuple[int, int, int]:
    """(VAT, làm tròn, tổng tiền) for a Cộng tiền hàng. Every page and document
    that prints a tổng goes through here, so they can never disagree."""
    vat = vat_amount(cong, apply_vat)
    total = cong + vat
    mode = lam_tron_hop_le(lam_tron)
    if not mode:
        return vat, 0, total
    huong, buoc = mode.split(":")
    if huong == "tay":
        tong, goc = (int(x) for x in buoc.split("@"))
        return (vat, tong - total, tong) if goc == total else (vat, 0, total)
    step = int(buoc)
    rounded = (-(-total // step) if huong == "len" else total // step) * step
    return vat, rounded - total, rounded


# is_manual_price on a cửa line: 0 = bảng giá, 1 = đơn giá tay (đ/m²), and
# MANUAL_TOTAL = thành tiền tay — the family typed what one bộ costs (a tiny
# nhôm kính charged as 1 m²), so no m² maths may reprice it.
MANUAL_TOTAL = 2


# ── Phụ kiện của báo giá (quotes.accessories) — the pre-18/11/2026 model ──
# One string per báo giá: "<label> x<qty>" catalog parts (priced below, ported
# from the Apps Script calculator) and "<tên> x<qty> =<amount>" lines typed by
# hand, comma-joined. Phụ kiện now belong to each cửa (see "Phụ kiện theo cửa"
# at the end); this string still prices every báo giá made before that, and
# holds the job-level chi phí khác that belong to no cửa (vận chuyển, công
# tháo lắp, a repair with no new cửa).

# Motor weight tier by the cửa cuốn's area: under 12 m² → 300kg, under 14.5 m²
# → 400kg, else 500kg. Shared by the legacy pricing and the quick-add default.
_MOTOR_TIERS = ((12, "300kg"), (14.5, "400kg"), (None, "500kg"))

# Motor cost by resolved weight tier (full VND). Motors + their ray/rmoc track
# are priced per Cửa Cuốn bộ; the tier is picked from that door's area.
_MOTOR_COST_KH = {"Moto + rmoc 300kg": 3_300_000, "Moto + rmoc 400kg": 3_500_000,
                  "Moto + rmoc 500kg": 4_000_000, "Moto + rmoc Úc": 5_500_000}
_MOTOR_COST_DL = {"Moto + rmoc 300kg": 3_100_000, "Moto + rmoc 400kg": 3_300_000,
                  "Moto + rmoc 500kg": 3_900_000, "Moto + rmoc Úc": 4_300_000}
# Non-motor accessory cost (full VND), charged once per báo giá.
_ACCESSORY_COST_KH = {"Khóa ngang (tole)": 350_000, "Khóa ngang (Úc)": 450_000,
                      "Bình Tích Điện": 2_200_000}
_ACCESSORY_COST_DL = {"Khóa ngang (tole)": 300_000, "Khóa ngang (Úc)": 400_000,
                      "Bình Tích Điện": 2_000_000}
CUON_BATTERY_MODELS = ("YH", "SH")
CUON_LOCKS = ("Khóa ngang (tole)", "Khóa ngang (Úc)")


def resolve_motor_label(item: str, area: float) -> str | None:
    """Map a phụ kiện name to its priced motor tier, or None if it isn't a motor.

    "Moto + rmoc" resolves by the door's area to a 300/400/500kg tier; "Moto +
    rmoc Úc" is a fixed tier. Ported from the Apps Script ``resolveMotorLabel_``."""
    if item == "Moto + rmoc Úc":
        return "Moto + rmoc Úc"
    if item == "Moto + rmoc":
        return next(f"Moto + rmoc {kg}" for limit, kg in _MOTOR_TIERS
                    if limit is None or area < limit)
    return None


def motor_cost(label: str, customer_type: str) -> int:
    return (_MOTOR_COST_DL if customer_type == "DL" else _MOTOR_COST_KH).get(label, 0)


def _legacy_motor_cost(label: str, customer_type: str) -> int:
    # Old quote strings store no price. Keep their original retail Úc rate.
    if label == "Moto + rmoc Úc" and customer_type == "KH":
        return 4_500_000
    return motor_cost(label, customer_type)


def accessory_cost(item: str, customer_type: str) -> int:
    return (_ACCESSORY_COST_DL if customer_type == "DL" else _ACCESSORY_COST_KH).get(item, 0)


def _parse_phukien(accessories_str: str) -> list[tuple[str, int, int | None]]:
    """'Moto + rmoc x1, Lò xo x1 =300000' ->
    [('Moto + rmoc', 1, None), ('Lò xo', 1, 300000)]. A trailing ' =<amount>'
    marks a free-form 'chi phí khác' line carrying its own full-VND price (name
    not in the catalog); catalog parts have price None and are table-looked-up."""
    out = []
    for part in (accessories_str or "").split(", "):
        part = part.strip()
        m = re.match(r"^(.+?) x(\d+)(?: =(\d+))?$", part)
        if m:
            out.append((m.group(1), int(m.group(2)), int(m.group(3)) if m.group(3) else None))
    return out


def extras_of(accessories_str: str) -> list[tuple[str, int, int]]:
    """Free-form 'chi phí khác' entries as (name, qty, per-unit full-VND amount)
    — the parts carrying an explicit '=<amount>' price, not catalog phụ kiện.
    Feeds the editable textarea so extras (including quantity) survive a re-save."""
    return [(name, qty, price) for name, qty, price in _parse_phukien(accessories_str)
            if price is not None]


def calc_phukien(accessories_str: str, items: list, customer_type: str) -> int:
    """Total phụ kiện cost (full VND). Motors are charged per Cửa Cuốn bộ (tier
    picked from each door's area); locks/battery are charged once. Mirrors the
    Apps Script ``calcPhukien_``."""
    parts = _parse_phukien(accessories_str)
    motor_total = 0
    for it in items:
        if it["product"] != "cua_cuon":
            continue
        area = area_m2(it["ngang_mm"], it["cao_mm"])
        so_luong = max(1, it.get("so_luong") or 1)  # one line can be N identical cửa
        for name, qty, price in parts:
            if price is not None:  # free-form extra — not a motor
                continue
            label = resolve_motor_label(name, area)
            if label:
                motor_total += _legacy_motor_cost(label, customer_type) * qty * so_luong
    accessory_total = 0
    for name, qty, price in parts:
        if price is not None:  # free-form 'chi phí khác' — explicit full-VND price
            accessory_total += price * qty
            continue
        if resolve_motor_label(name, 0):  # motor part — already priced per bộ above
            continue
        accessory_total += accessory_cost(name, customer_type) * qty
    return motor_total + accessory_total


def phukien_line_items(accessories_str: str, items: list, customer_type: str) -> list[dict]:
    """Phụ kiện rendered as báo-giá line items: motors grouped by resolved tier
    (each Cửa Cuốn bộ needs its own — including every door on a ×N line),
    accessories listed once. Each dict is {name, qty, unit_cost, total}.
    Mirrors the Apps Script ``buildPhukienLineItems_``."""
    parts = _parse_phukien(accessories_str)
    tiers: dict[str, list[int]] = {}  # label -> [qty, unit_cost]
    for it in items:
        if it["product"] != "cua_cuon":
            continue
        area = area_m2(it["ngang_mm"], it["cao_mm"])
        so_luong = max(1, it.get("so_luong") or 1)
        for name, qty, price in parts:
            if price is not None:  # free-form extra — not a motor
                continue
            label = resolve_motor_label(name, area)
            if not label:
                continue
            if label not in tiers:
                tiers[label] = [0, _legacy_motor_cost(label, customer_type)]
            tiers[label][0] += qty * so_luong
    out = [{"name": lbl, "qty": qty, "unit_cost": uc, "total": uc * qty}
           for lbl, (qty, uc) in tiers.items()]
    for name, qty, price in parts:
        if price is not None:  # free-form 'chi phí khác' — its own full-VND price
            out.append({"name": name, "qty": qty, "unit_cost": price, "total": price * qty})
            continue
        if resolve_motor_label(name, 0):
            continue
        uc = accessory_cost(name, customer_type)
        out.append({"name": name, "qty": qty, "unit_cost": uc, "total": uc * qty})
    return out


# ── Phụ kiện theo cửa (18/11/2026) ──────────────────────────────────────────
# Every cửa carries its own phụ kiện: quote_items.phu_kien is a JSON list of
# {"ten", "sl", "gia"} (SL and giá for the whole line, so thành tiền = SL × giá;
# giá 0 prints "Đã bao gồm", as on the nhôm kính template). The family types
# most of them by hand, so the price is whatever they enter. Two quick-adds
# fill in a line they can still edit: Motor + remote (tier from that cửa's
# area, the Úc motor on a cửa cuốn công nghệ Úc) and Bình tích điện. At chốt
# the lines become order_items rows pointing at their cửa (parent_id).
PK_TEN_MAX = 120  # same cap as a Khác hạng mục's name

# Nhôm kính quick-adds (Hughie, 15/12/2026): tên -> (giá, × m² of its cửa?).
# The cửa's bảng giá already includes kính trong 8 ly and its phụ kiện, so
# those print "Đã bao gồm"; kính mờ and khung bảo vệ go by the cửa's m².
# shortcut: one price for KH and ĐL; split it like the motors if ĐL gets its own.
NK_PHU_KIEN = {
    "Kính trong cường lực 8 ly": (0, False),
    "Kính mờ cường lực 8 ly (+70.000đ/m²)": (70_000, True),
    "Phụ kiện Candy": (0, False),
    "Lưới chống muỗi": (650_000, False),
    "Khung bảo vệ (850.000đ/m²)": (850_000, True),
}


def phu_kien_nhanh(customer_type: str) -> dict:
    """Quick-add defaults the item forms' JS reads (bảng giá ĐL or KH):
    motor rows are [area limit m² or None, tên, giá] picked by the cửa's area."""
    return {
        "motor": [[limit, f"Motor + remote {kg}", motor_cost(f"Moto + rmoc {kg}", customer_type)]
                  for limit, kg in _MOTOR_TIERS],
        "motor_uc": ["Motor + remote Úc", motor_cost("Moto + rmoc Úc", customer_type)],
        "binh": ["Bình tích điện", accessory_cost("Bình Tích Điện", customer_type)],
        "catalog": {**{name: accessory_cost(name, customer_type) for name in CUON_LOCKS},
                    **{f"Bình tích điện {model}": None for model in CUON_BATTERY_MODELS}},
        "nk": NK_PHU_KIEN,
    }


def gia_nhanh(customer_type: str) -> dict:
    """{tên: giá} of the quick-adds on one bảng giá — how a KH ↔ ĐL switch
    spots a phụ kiện line still at the old bảng giá's price."""
    t = phu_kien_nhanh(customer_type)
    return ({ten: gia for _, ten, gia in t["motor"]} | dict([t["motor_uc"], t["binh"]])
            | {ten: gia for ten, gia in t["catalog"].items() if gia is not None})


_CAP_AT = re.compile(r"(^|: |· )(\w)")


def cap_text(s):
    """Capital first letter — and each part of a cửa kéo màu 'U: xanh · Nhíp:
    trắng' → 'U: Xanh · Nhíp: Trắng' — so màu sắc and nội dung start uppercase
    on báo giá / đơn hàng / hóa đơn (Hughie, 23/11/2026). Never lowercases the
    rest: 'Đức', 'KV 380', 'Xingfa' stay as typed."""
    return _CAP_AT.sub(lambda m: m.group(1) + m.group(2).upper(), s) if s else s


def clean_phu_kien(lines) -> list[dict]:
    """Submitted or stored lines -> [{ten, sl, gia, thanh_tien}]: name trimmed
    and capped, starting uppercase, SL clamped to 1…MAX_SO_LUONG, giá whole
    đồng ≥ 0. A line with no name is dropped; junk input never raises."""
    out = []
    for x in lines if isinstance(lines, list) else []:
        if not isinstance(x, dict):
            continue
        ten = cap_text(" ".join(str(x.get("ten") or "").split())[:PK_TEN_MAX])
        if not ten:
            continue
        try:
            sl = min(MAX_SO_LUONG, max(1, int(x.get("sl") or 1)))
        except (ValueError, TypeError):
            sl = 1
        try:
            gia = max(0, int(x.get("gia") or 0))
        except (ValueError, TypeError):
            gia = 0
        out.append({"ten": ten, "sl": sl, "gia": gia, "thanh_tien": sl * gia})
    return out


def encode_phu_kien(lines) -> str | None:
    """Lines -> the quote_items.phu_kien JSON, or None when there are none."""
    clean = [{"ten": x["ten"], "sl": x["sl"], "gia": x["gia"]} for x in clean_phu_kien(lines)]
    return json.dumps(clean, ensure_ascii=False) if clean else None


def phu_kien_of(item: dict) -> list[dict]:
    """One báo giá cửa's phụ kiện as clean lines ([] when none or unreadable)."""
    try:
        return clean_phu_kien(json.loads(item.get("phu_kien") or "[]"))
    except (ValueError, TypeError):
        return []


def phu_kien_total(item: dict) -> int:
    return sum(x["thanh_tien"] for x in phu_kien_of(item))


def with_phu_kien(items: list) -> list:
    """Báo giá cửa lines, each followed by its phụ kiện as invoice rows (product
    'khac', description, so_luong, don_gia, thanh_tien, parent_id) — the rows
    chốt writes onto the đơn hàng, so the biên nhận and hợp đồng read a báo giá
    and a đơn hàng the same way."""
    out = []
    for it in items:
        out.append(it)
        out += [{"product": "khac", "description": x["ten"], "so_luong": x["sl"],
                 "don_gia": x["gia"], "thanh_tien": x["thanh_tien"], "parent_id": it.get("id")}
                for x in phu_kien_of(it)]
    return out


def so_xuong_ngang_options(ngang_mm: int, khoa: str | None = None) -> tuple[int, ...]:
    """Offer the adjacent whole-tấc widths per cánh when two cánh need a choice."""
    ngang_duoi = ngang_mm // 200 * 200
    if khoa or ngang_mm == ngang_duoi:
        return (ngang_mm,)
    return (ngang_duoi, ngang_duoi + 200) if ngang_duoi else (200,)


def so_xuong_keo(ngang_mm: int, cao_mm: int, khoa: str | None = None, *,
                 mang_treo: bool = False, ngang_lam: int | None = None) -> dict:
    """One bộ cửa kéo split into the four xưởng books (Hughie, 24/11/2026).
    Trong khóa phải/trái = 1 cánh; no khóa = 2 cánh.
    For 2 cánh between 200mm steps, the workshop picks ngang làm for lá/U.
    Xuân Ô Môn at 2920mm can use 2800 or 3000mm for two equal cánh.
      Sổ lá:  ngang làm(tấc)×2 − 4×cánh lá, cut cao − 100mm.
      Sổ U:   ngang làm(tấc)×2 − 2×cánh cây, cut cao − 50mm (máng treo: cao − 70mm).
      Sổ ray máng, two numbers per cánh:
        ray_1 = (ngang đo×2.5 + 600 for 1 cánh / 1400 for 2 cánh) ÷ cánh
          For 2 cánh máng treo, ray_1 = (ngang làm×2.5 + 1300) ÷ 2 (Hughie, 11/12/2026).
        ray_2 = ngang đo ÷ cánh − 0.1×(ray_1 − 500)
    Checked against the xưởng's own books: Hiệu Côn Đảo 1500 → 26 lá, 28 U,
    4350 + 1115; Vũ Cái Răng 1600 → 4600 + 1190; Pháo 1100 → 3350 + 815;
    A. Khánh 6000 (2 cánh) → 112 lá, 116 U; Anh Phúc 4400 (2 cánh) → 6200."""
    canh = 1 if khoa else 2
    if ngang_lam is None:
        ngang_lam = ngang_mm
    if ngang_lam not in so_xuong_ngang_options(ngang_mm, khoa):
        raise ValueError("Chọn ngang làm cho cửa hai cánh")
    tac2 = -(-ngang_lam // 50)  # round fractional lá/U up for 1 cánh
    if canh == 2 and mang_treo:
        ray_1 = round((ngang_lam * 2.5 + 1300) / 2)
    else:
        ray_bu = 600 if canh == 1 else 1400
        ray_1 = round((ngang_mm * 2.5 + ray_bu) / canh)
    return {
        "canh": canh, "ngang_lam": ngang_lam,
        "la": max(0, tac2 - 4 * canh), "la_cao": cao_mm - 100,
        "u": max(0, tac2 - 2 * canh), "u_cao": cao_mm - (70 if mang_treo else 50),
        "ray_1": ray_1, "ray_2": round(ngang_mm / canh - 0.1 * (ray_1 - 500)),
    }

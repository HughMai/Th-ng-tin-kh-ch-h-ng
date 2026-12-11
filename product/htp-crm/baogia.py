"""Báo Giá export — renders a quote as an .xlsx in the layout of the nhôm kính
quote Hughie picked on 18/11/2026 (htp/bao-gia-nhom-kinh/), for every product.
The hóa đơn and biên nhận draw the same table in HTML (views._doc_table).

Layout (cols A–J, numbered (1)…(10) under the header):
  A Hình minh họa · B Nội dung sản phẩm · C Màu sắc · D ĐVT ·
  E Rộng · F Cao (mm) · G SL · H Tổng diện tích (m²) · I Đơn giá · J Thành tiền

Sections: company header → customer block → lời chào → the table (I. HẠNG MỤC
CỬA: one block per cửa — its row, then its own phụ kiện as "Phụ kiện: …" rows,
the cửa's drawing from doc_draw spanning the block; II. PHỤ KIỆN & KHÁC for
lines that belong to no cửa; then Cộng tiền hàng / Thuế VAT / TỔNG CỘNG) →
bằng chữ → CAM KẾT & ĐIỀU KHOẢN → Khách hàng + Người báo giá. Door lines with
a table price are recomputed here (đơn giá = table đ/m² + small-door
surcharge; thành tiền = đơn giá×area + flat) so the sheet is internally
consistent; manual-priced lines and phụ kiện use the stored value.
"""
import io
import math
import os
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

import qrcode
from qrcode.image.pil import PilImage
from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.drawing.image import Image as XLImage
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
from openpyxl.drawing.xdr import XDRPositiveSize2D
from PIL import Image
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.units import pixels_to_EMU
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.properties import PageSetupProperties

import doc_draw
import pricing
from store import bao_gia_so

_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

# The family's paper receipt-book header, word for word. One header for every
# document the khách gets: biên nhận, hóa đơn (views._doc_head) and this sheet.
PAPER_HEADER = ("CÔNG TY TNHH SX - TM - DV", "HƯNG THÀNH PHÁT",
                "Chuyên sản xuất và Cung cấp Linh kiện:",
                "Cửa cuốn, cửa kéo Đài Loan, cửa nhôm kính", "BẢO HÀNH 01 NĂM")
_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "logo-htp-door.webp")


def _logo_jpeg(max_w: int = 270, max_h: int = 118):
    """The HTP Door logo for the sheet -> (JPEG buffer, display w, display h), or
    None if the file is missing. xlsx can't hold WebP, and JPEG keeps the
    gradient logo ~10× smaller than PNG; stored at 2× for a crisp print."""
    if not os.path.isfile(_LOGO):
        return None
    im = Image.open(_LOGO).convert("RGB")
    scale = min(max_w / im.width, max_h / im.height)
    w, h = round(im.width * scale), round(im.height * scale)
    buf = io.BytesIO()
    im.resize((w * 2, h * 2), Image.LANCZOS).save(buf, format="JPEG", quality=90)
    buf.seek(0)
    return buf, w, h

# Palette echoes the branded template: navy headers, red total.
_INK = "FF212121"
_NAVY = "FF1A365D"
_RED = "FFC62828"
_GREY = "FF5F6B76"
_WHITE = "FFFFFFFF"
_TINT = "FFE8EEF5"  # (1)…(10) row, group rows, TỔNG CỘNG
_LINE = Side(style="thin", color="FF8A96A3")
_BORDER = Border(_LINE, _LINE, _LINE, _LINE)
_FONT = "Arial"

# The ten columns of the nhôm kính template. ~136 units print at ~75% on A4
# portrait (one page wide), so the 12pt body lands near 9pt on paper; on a
# phone in Zalo the khách zooms the sheet anyway. D/G stay narrow (ĐVT, SL),
# I/J fit the largest realistic đơn giá / tổng cộng ("143,400,000").
_COL_WIDTHS = {"A": 19, "B": 32, "C": 16, "D": 6, "E": 8, "F": 8, "G": 6.5,
               "H": 10.5, "I": 13, "J": 15}
_VND = "#,##0"   # the (đ) unit sits in the header
_VND_GOM = '#,##0;-#,##0;"Đã bao gồm"'  # a phụ kiện at giá 0 is in the cửa's price
_PIC_W = 128     # drawing width in column A, px
_DOOR_MIN_H = 70  # pt: a cửa row is at least this tall, to give its drawing room
_DIEU_KHOAN = (  # the CRM báo giá's terms, unchanged
    ("Chất lượng:", "Sai vật tư đã cam kết, HTP bồi thường 100% giá trị hợp đồng. Có CO/CQ rõ ràng."),
    ("Thanh toán:", "Đặt cọc 30%, lắp đặt xong mới thanh toán."),
    ("Bảo hành:", "Sản phẩm được bảo hành chính hãng 12 tháng kể từ ngày bàn giao."),
    ("Lắp đặt:", "Có mặt khảo sát trong ngày. Nghiệm thu mới thanh toán."),
)
_LOI_CHAO = ("Hưng Thành Phát trân trọng cảm ơn sự quan tâm của Quý khách đến sản phẩm của "
             "xưởng chúng tôi. Căn cứ yêu cầu kỹ thuật và kích thước Quý khách đưa ra, chúng "
             "tôi xin gửi bảng báo giá như sau:")
# Under the bằng chữ of every không-VAT document: báo giá (xlsx + PDF), phiếu
# tính tiền, biên nhận — the paper book wrote "chưa có VAT" on those jobs.
CHUA_VAT = "Giá chưa bao gồm thuế VAT."


def dvt(name: str) -> str:
    """ĐVT for a line with no kích thước: 'bộ' for the catalog phụ kiện
    (motor / mô tơ, khóa, bình tích điện), blank for a free-form chi phí khác."""
    return ("bộ" if (name or "").strip().lower().startswith(("moto", "mô tơ", "khóa", "bình"))
            else "")


def pk_label(ten: str) -> str:
    """A cửa's phụ kiện line in the Nội dung sản phẩm column: 'Phụ kiện: Motor
    + remote 300kg'. A name already reading 'Phụ kiện …' (the nhôm kính
    template's 'Phụ kiện đồng bộ: 4 bản lề, …') prints as typed."""
    ten = (ten or "").strip()
    return ten if ten.lower().startswith("phụ kiện") else f"Phụ kiện: {ten}"


def _lines(text, width_units: float, size: float = 14) -> int:
    """Wrapped line count for ``text`` in a cell ``width_units`` wide. Excel /
    Sheets never auto-fit a row we've given an explicit height, so we estimate:
    ~1.35 width units per Arial char at 14pt (Vietnamese diacritics run wide),
    minus 1 unit of cell padding. Errs on the side of one line too many."""
    s = str(text or "")
    if not s:
        return 1
    per_line = max(1.0, (width_units - 1) / (1.35 * size / 14))
    return sum(max(1, math.ceil(len(part) / per_line)) for part in s.split("\n"))


def _row_h(lines: int, size: float = 12, floor: float = 19) -> float:
    """Row height (pt) for ``lines`` of ``size``-pt text, with breathing room."""
    return max(floor, round(lines * size * 1.3 + 5, 1))
_HIEU_LUC = "15 ngày"  # quote validity shown in the customer block
_SZ = 12  # base body size; table cells and customer fields
_DEPOSIT_PCT = 0.30  # keep in step with "Thanh toán: Đặt cọc 30%" in _DIEU_KHOAN

_DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
_SCALE = ["", "nghìn", "triệu"]  # within one 'tỷ' block (10^0 / 10^3 / 10^6)


def _scale_word(i: int) -> str:
    """Scale name for the i-th group of thousands. Repeats 'tỷ' every 10^9 so a
    fat-fingered total (an extra zero pushing a quote past 999 tỷ) still spells
    out instead of crashing the export. i=3 -> 'tỷ', 4 -> 'nghìn tỷ', 6 -> 'tỷ tỷ'."""
    return (_SCALE[i % 3] + " tỷ" * (i // 3)).strip()


def _ascii_upper(s: str) -> str:
    """'Anh Hùng — Trần Phú' -> 'ANH HUNG TRAN PHU' (safe for a filename)."""
    s = (s or "").replace("Đ", "D").replace("đ", "d")
    nfd = unicodedata.normalize("NFD", s)
    stripped = "".join(c for c in nfd if unicodedata.category(c) != "Mn")
    ascii_only = "".join(c if (c.isalnum() or c in " -_") else " " for c in stripped)
    return " ".join(ascii_only.split()).upper()


def _read_group(num: int, full: bool) -> list[str]:
    """Vietnamese words for a 0–999 group. ``full`` forces 'không trăm' /
    'lẻ' connectors when the group follows a higher, already-spoken group."""
    h, t, u = num // 100, (num // 10) % 10, num % 10
    w: list[str] = []
    if h > 0:
        w += [_DIGITS[h], "trăm"]
    elif full and (t > 0 or u > 0):
        w += ["không", "trăm"]
    if t > 1:
        w += [_DIGITS[t], "mươi"]
        if u == 1:
            w.append("mốt")
        elif u == 5:
            w.append("lăm")
        elif u > 0:
            w.append(_DIGITS[u])
    elif t == 1:
        w.append("mười")
        if u == 5:
            w.append("lăm")
        elif u > 0:
            w.append(_DIGITS[u])
    elif u > 0:
        if h > 0 or full:
            w.append("lẻ")
        w.append(_DIGITS[u])
    return w


def doc_so_tien(n: int) -> str:
    """VND amount as Vietnamese words, e.g. 13_442_000 -> 'Mười ba triệu, bốn
    trăm bốn mươi hai nghìn đồng chẵn'. Used for the 'Bằng chữ' line."""
    n = int(round(n or 0))
    if n <= 0:
        return "Không đồng"
    groups: list[int] = []
    x = n
    while x > 0:
        groups.append(x % 1000)
        x //= 1000
    chunks: list[str] = []
    emitted = False
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0:
            continue
        words = _read_group(g, emitted)
        if i > 0:
            words.append(_scale_word(i))
        chunks.append(" ".join(words))
        emitted = True
    s = ", ".join(chunks)
    return s[0].upper() + s[1:] + " đồng chẵn"


def _describe(item: dict) -> str:
    """'Cửa Cuốn Đức KV 380' — door label + technology (short) + model."""
    if item["product"] == "khac":  # free-form item — its name rides in cong_nghe
        return item.get("cong_nghe") or "Sản phẩm khác"
    if item.get("cong_nghe") in pricing.NK_KIEU:  # nhôm kính by its kiểu cửa
        return " · ".join(p for p in (item["cong_nghe"], item.get("mau")) if p)
    label = pricing.DOOR_CONFIG.get(item["product"], {}).get("label", item["product"])
    parts = [label]
    cong_nghe = item.get("cong_nghe") or ""
    if cong_nghe:
        parts.append(cong_nghe.replace("Cửa cuốn công nghệ ", ""))
    if item.get("mau"):
        parts.append(item["mau"])
    return " ".join(p for p in parts if p)


def _door_line(item: dict, customer_type: str) -> dict:
    """{desc, ngang_m, cao_m, area, so_luong, don_gia, thanh_tien, ghi_chu} for
    one door line. A line can be N identical cửa (đại lý ordering a batch): area
    and đơn giá stay per-door — that's what the customer reads down the SL and
    Đơn giá columns — while thành tiền is the ×N line total."""
    ngang_m = (item["ngang_mm"] or 0) / 1000
    cao_m = (item["cao_mm"] or 0) / 1000
    area = ngang_m * cao_m
    so_luong = max(1, item.get("so_luong") or 1)
    table_price = None
    if not item["is_manual_price"]:
        table_price = pricing.get_price(item["product"], item.get("cong_nghe") or "",
                                        item.get("mau") or "", customer_type)
    if table_price is not None:
        per_sqm, flat = pricing.get_surcharges(item["product"], item.get("cong_nghe") or "", area)
        don_gia = table_price * 1000 + per_sqm  # full đ/m² incl. small-door surcharge
        thanh_tien = pricing.line_total(table_price, item["ngang_mm"], item["cao_mm"],
                                        per_sqm, flat) * so_luong
    else:
        thanh_tien = item["thanh_tien"]  # already the ×N line total
        don_gia = round(thanh_tien / so_luong / area) if area else thanh_tien
    ghi_chu = " · ".join(x for x in (item.get("mau_sac"), item.get("ghi_chu")) if x)
    return {"desc": _describe(item), "ngang_m": ngang_m, "cao_m": cao_m, "area": area,
            "so_luong": so_luong, "don_gia": don_gia, "thanh_tien": thanh_tien,
            "ghi_chu": ghi_chu}


def _tlv(tag: str, value: str) -> str:
    """EMVCo tag-length-value chunk: 2-char tag + 2-digit length + value."""
    return f"{tag}{len(value):02d}{value}"


def _crc16(s: str) -> str:
    """CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection/final xor) —
    the checksum NAPAS requires as the closing field of a VietQR payload. A wrong
    CRC makes every banking app reject the code, so this is covered by a known
    test vector: crc16('123456789') == '29B1'."""
    crc = 0xFFFF
    for byte in s.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def vietqr_payload(bank_bin: str, account: str, amount: int, info: str) -> str:
    """A dynamic VietQR (NAPAS 247) string — scannable by any Vietnamese banking
    app, with the amount and transfer memo pre-filled.

    ``bank_bin`` is the NAPAS bank code (Vietcombank = 970436), ``account`` the
    real account number (bank nicknames/aliases are not part of the standard and
    will not resolve), ``amount`` is đồng, ``info`` the memo — ASCII only, since
    banks mangle Vietnamese diacritics in the transfer description.
    """
    beneficiary = _tlv("00", bank_bin) + _tlv("01", account)
    merchant = (_tlv("00", "A000000727")      # NAPAS GUID
                + _tlv("01", beneficiary)
                + _tlv("02", "QRIBFTTA"))     # transfer to account number
    body = (_tlv("00", "01")                  # payload format indicator
            + _tlv("01", "12")                # 12 = dynamic (carries an amount)
            + _tlv("38", merchant)
            + _tlv("53", "704")               # VND
            + _tlv("54", str(int(amount)))
            + _tlv("58", "VN")
            + _tlv("62", _tlv("08", info)))   # 62-08 = purpose of transaction
    return body + "6304" + _crc16(body + "6304")


def ck_memo(ma: str, phone: str) -> str:
    """Nội dung chuyển khoản: the document's mã + the khách's phone digits —
    'BG-2026-0042', '0901 234 567' -> 'BG20260042 0901234567'. ASCII only
    (banks mangle diacritics), and capped at the 25 chars VietQR's 62-08 allows."""
    digits = "".join(c for c in str(phone or "") if c.isdigit())
    return f'{_ascii_upper(ma).replace("-", "")} {digits}'.strip()[:25]


def pay_note(paid: int, payments) -> str:
    """'cọc 14.000.000đ ngày 30/11/2026; 40.000.000đ ngày 11/12/2026': each cọc / thanh
    toán with its ngày (store.doc_payments), printed beside a document's Đã thanh toán
    so nobody can argue later what came in when (Hughie, 11/12/2026). Inside that row,
    not rows of its own: a full A4 biên nhận stays one page. "" when they don't add up
    to ``paid`` (a đại lý's sổ nợ money that names no đơn): no list beats one that
    doesn't match the total."""
    if not payments or sum(p["amount_vnd"] for p in payments) != paid:
        return ""
    return "; ".join(f'{"cọc " if p["kind"] == "coc" else ""}{p["amount_vnd"]:,}đ ngày '
                     f'{"/".join(reversed(p["pay_date"][:10].split("-")))}'.replace(",", ".")
                     for p in payments)


def _qr_png(payload: str) -> io.BytesIO:
    """VietQR payload -> PNG bytes, ready to drop into the sheet. The Pillow
    factory is pinned explicitly: qrcode silently falls back to a pure-python
    backend when it can't import Pillow, and that one takes no ``format``."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=1)
    qr.add_data(payload)
    qr.make(fit=True)
    buf = io.BytesIO()
    img = qr.make_image(image_factory=PilImage, fill_color="black", back_color="white")
    # qrcode hands back a 1-bit ("mode 1") image. Some mobile PNG decoders skip
    # bit-depth-1 files without erroring, leaving a blank gap where the QR should
    # be. RGB costs ~600 bytes and decodes everywhere.
    img.get_image().convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    return buf


def _signature_png(path: str, max_w: int = 200, max_h: int = 104):
    """Signature image -> (PNG buffer, display w, display h), trimmed to the ink
    and fitted inside max_w × max_h px. None when unset or missing — the báo
    giá then prints a blank signing space, as before. The file lives in data/
    (gitignored, volume-mounted on the VPS), never in the repo or static/: one
    of the repo's remotes is public, and a signature is forgeable."""
    if not path or not os.path.isfile(path):
        return None
    im = Image.open(path).convert("RGBA")
    # Ink = any pixel that is visible and not near-white; crop to it.
    alpha = im.getchannel("A").point(lambda a: 255 if a > 16 else 0)
    light = im.convert("L").point(lambda v: 255 if v < 235 else 0)
    box = Image.composite(light, Image.new("L", im.size, 0), alpha).getbbox()
    if box:
        im = im.crop(box)
    scale = min(max_w / im.width, max_h / im.height)
    w, h = round(im.width * scale), round(im.height * scale)
    # Stored at 3× display size so it stays crisp when zoomed or printed.
    im = im.resize((w * 3, h * 3), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    buf.seek(0)
    return buf, w, h


def build_baogia_xlsx(quote: dict, customer: dict, items: list, company: dict,
                      qr: bool = False, paid: int = 0, payments=()) -> tuple[bytes, str]:
    """Return (xlsx_bytes, filename) for a báo giá. ``quote`` is a store.get_quote
    row (carries customer_name / customer_type / accessories), ``items`` are its
    quote_items, ``company`` is {name, tagline, phone, address, email, website,
    signer, signature, bank_*}; a missing field is simply left off the sheet.
    ``qr`` adds the VietQR for the 30% tạm ứng + thông tin chuyển khoản. Once
    money is in (``paid``, the đơn's after chốt; ``payments`` dated, pay_note)
    Đã thanh toán / Còn lại close the totals and the QR asks for Còn lại.

    Every value is written as a number, not a formula: nothing on the VPS can
    calculate a sheet, and Zalo / phone previews never do."""
    customer_type = quote.get("customer_type") or "KH"
    today = datetime.now(_TZ)
    so = bao_gia_so(quote.get("id"), quote.get("sent_date"))

    wb = Workbook()
    ws = wb.active
    ws.title = "Báo giá"
    ws.sheet_view.showGridLines = False
    for col, width in _COL_WIDTHS.items():
        ws.column_dimensions[col].width = width
    span = lambda cols: sum(_COL_WIDTHS[c] for c in cols)  # noqa: E731
    row = 1

    def put(ref, value=None, *, size=_SZ, bold=False, italic=False, color=_INK,
            h="center", wrap=False, fmt=None, fill=None, box=True):
        """Write and style one cell, or the top-left of a merge ('A1:C1')."""
        first = ref.split(":")[0]
        if ":" in ref:
            ws.merge_cells(ref)
        c = ws[first]
        c.value = value
        c.font = Font(name=_FONT, size=size, bold=bold, italic=italic, color=color)
        c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
        if fmt:
            c.number_format = fmt
        for cells in (ws[ref] if ":" in ref else ((c,),)):
            for x in cells:
                if box:
                    x.border = _BORDER
                if fill:
                    x.fill = PatternFill("solid", fgColor=fill)
        return c

    def rich(*parts):
        """(text, bold) parts -> one rich-text cell value."""
        return CellRichText(*(TextBlock(InlineFont(rFont=_FONT, sz=_SZ, b=b, color=_INK[2:]), t)
                              for t, b in parts if t))

    def height(r, pt):
        ws.row_dimensions[r].height = pt

    def image(buf, w, h, col0, col_off, r0, row_off):
        img = XLImage(buf)
        img.width, img.height = w, h
        img.anchor = OneCellAnchor(
            _from=AnchorMarker(col=col0, colOff=pixels_to_EMU(col_off), row=r0,
                               rowOff=pixels_to_EMU(row_off)),
            ext=XDRPositiveSize2D(pixels_to_EMU(w), pixels_to_EMU(h)))
        ws.add_image(img)

    # ── Company header: the paper book's, as on the biên nhận / hóa đơn ──
    # Logo in A–B beside PAPER_HEADER (centred across C–J), then a rule and the
    # contact lines centred across the sheet.
    hdr = ((12, True, False, 17), (24, True, False, 31), (12, False, True, 17),
           (13, True, False, 19), (12, True, False, 17))  # size, bold, italic, height pt
    for r, (text, (size, bold, italic, h)) in enumerate(zip(PAPER_HEADER, hdr), start=1):
        put(f"C{r}:J{r}", text, size=size, bold=bold, italic=italic, color=_NAVY, box=False)
        height(r, h)
    if logo := _logo_jpeg():
        buf, w, h = logo
        a_b_px = sum(_COL_WIDTHS[c] * 7 + 5 for c in "AB")
        hdr_px = sum(x[3] for x in hdr) * 4 / 3  # row heights are points
        image(buf, w, h, 0, max(0, (a_b_px - w) // 2), 0, max(0, round((hdr_px - h) / 2)))
    row = len(PAPER_HEADER) + 1
    for col in "ABCDEFGHIJ":
        ws[f"{col}{row}"].border = Border(bottom=Side(style="medium", color=_NAVY))
    height(row, 5)
    row += 1
    line1 = "     ".join(p for p in (
        (f'Địa chỉ: {company["address"]}' if company.get("address") else ""),
        (f'Hotline: {company["phone"]}' if company.get("phone") else "")) if p)
    line2 = " | ".join(p for p in (
        (f'Email: {company["email"]}' if company.get("email") else ""),
        (f'Website: {company["website"]}' if company.get("website") else "")) if p)
    for line in (line1, line2):
        if line:
            put(f"A{row}:J{row}", line, size=11.5, color=_GREY, box=False)
            height(row, 17)
            row += 1
    height(row, 8)
    row += 1
    put(f"A{row}:J{row}", "BẢNG BÁO GIÁ", size=20, bold=True, color=_NAVY, box=False)
    height(row, 30)
    row += 1
    height(row, 6)
    row += 1

    # ── Customer block: khách on the left, the báo giá's own refs on the right
    cust_name = (quote.get("customer_name") or customer.get("name") or "—").upper()
    phone = quote.get("phone") or customer.get("phone") or "—"
    for (lab, val), (lab2, val2) in zip(
            (("Kính gửi:", cust_name), ("Địa chỉ:", customer.get("address") or "—"),
             ("Điện thoại:", phone)),
            (("Số báo giá:", so), ("Ngày lập:", today.strftime("%d/%m/%Y")),
             ("Hiệu lực:", _HIEU_LUC))):
        put(f"A{row}", lab, bold=True, h="left", box=False)
        put(f"B{row}:E{row}", val, h="left", wrap=True, box=False)
        put(f"G{row}:H{row}", lab2, bold=True, h="left", box=False)
        put(f"I{row}:J{row}", val2, h="left", box=False)
        height(row, _row_h(_lines(val, span("BCDE"), _SZ)))
        row += 1
    height(row, 6)
    row += 1
    put(f"A{row}:J{row}", _LOI_CHAO, italic=True, h="left", wrap=True, box=False)
    height(row, _row_h(_lines(_LOI_CHAO, span("ABCDEFGHIJ"), _SZ)))
    row += 1
    height(row, 6)
    row += 1

    # ── Table header (Kích thước splits into Rộng / Cao) + the (1)…(10) row.
    # No line with a hình minh họa (khác lines, chi phí khác only): the column
    # is left out and Nội dung sản phẩm takes A:B (Hughie, 24/11/2026).
    with_pic = any(doc_draw.spec_for(i) for i in items)
    name_w = span("B" if with_pic else "AB")

    def name_ref(r):
        return f"B{r}" if with_pic else f"A{r}:B{r}"

    th = dict(size=11, bold=True, color=_WHITE, wrap=True, fill=_NAVY)
    if with_pic:
        put(f"A{row}:A{row + 1}", "Hình minh họa", **th)
    put(f"{'B' if with_pic else 'A'}{row}:B{row + 1}", "Nội dung sản phẩm", **th)
    for col, text in (("C", "Màu sắc"), ("D", "ĐVT"), ("G", "SL"), ("H", "Tổng\ndiện tích\n(m²)"),
                      ("I", "Đơn giá\n(đ)"), ("J", "Thành tiền\n(đ)")):
        put(f"{col}{row}:{col}{row + 1}", text, **th)
    put(f"E{row}:F{row}", "Kích thước (mm)", **th)
    put(f"E{row + 1}", "Rộng", **th)
    put(f"F{row + 1}", "Cao", **th)
    height(row, 28)  # "Kích thước (mm)" wraps to two lines over E:F
    height(row + 1, 20)
    row += 2
    idx = ([f"A{row}"] if with_pic else []) + [name_ref(row)] + [f"{c}{row}" for c in "CDEFGHIJ"]
    for n, ref in enumerate(idx, start=1):
        put(ref, f"({n})", size=9.5, bold=True, color=_NAVY, fill=_TINT)
    height(row, 15)
    row += 1

    def group(text):
        nonlocal row
        put(f"A{row}:J{row}", text, bold=True, color=_NAVY, h="left", fill=_TINT)
        height(row, 20)
        row += 1

    # ── I. HẠNG MỤC CỬA: one block per cửa — its row, then its own phụ kiện
    # ("Phụ kiện: …" in B, priced per line), its drawing merged down A across
    # the block, as on the nhôm kính template. Skipped entirely on a báo giá
    # with no cửa (chi phí khác only): a header with no rows under it looks
    # broken on a document the khách receives.
    door_total = 0
    if items:
        group("I. HẠNG MỤC CỬA")
        for item in items:
            d = _door_line(item, customer_type)
            pk = pricing.phu_kien_of(item)
            area = d["area"] * d["so_luong"]  # tổng diện tích: every cửa on the line
            door_total += d["thanh_tien"] + sum(x["thanh_tien"] for x in pk)
            note, mau_sac = item.get("ghi_chu") or "", item.get("mau_sac") or ""
            lines = max(_lines(d["desc"], name_w, _SZ)
                        + (_lines(note, name_w, _SZ) if note else 0),
                        _lines(mau_sac, _COL_WIDTHS["C"], _SZ))
            pk_h = [_row_h(_lines(pk_label(x["ten"]), name_w, _SZ), floor=21) for x in pk]
            h_pt = _row_h(lines)
            if with_pic:
                # The whole block is at least _DOOR_MIN_H tall, to give the drawing room.
                h_pt = max(_DOOR_MIN_H - sum(pk_h), h_pt)
                put(f"A{row}:A{row + len(pk)}" if pk else f"A{row}")
                pic_h = round((h_pt + sum(pk_h)) * 4 / 3) - 8
                if pic := doc_draw.png(item, _PIC_W, pic_h):
                    image(pic, _PIC_W, pic_h, 0, 5, row - 1, 4)
            height(row, h_pt)
            put(name_ref(row), rich((d["desc"], True), (f"\n{note}" if note else "", False)),
                h="left", wrap=True)
            put(f"C{row}", mau_sac, h="left", wrap=True)
            put(f"D{row}", "m²")
            put(f"E{row}", item["ngang_mm"], fmt=_VND)
            put(f"F{row}", item["cao_mm"], fmt=_VND)
            put(f"G{row}", d["so_luong"])
            put(f"H{row}", round(area, 2), fmt="0.00")
            put(f"I{row}", d["don_gia"], h="right", fmt=_VND)
            put(f"J{row}", d["thanh_tien"], h="right", fmt=_VND)
            for x, pk_pt in zip(pk, pk_h):
                row += 1
                height(row, pk_pt)
                for col in "CEFH":
                    put(f"{col}{row}")
                put(name_ref(row), pk_label(x["ten"]), h="left", wrap=True)
                put(f"D{row}", dvt(x["ten"]))
                put(f"G{row}", x["sl"])
                put(f"I{row}", x["gia"] or None, h="right", fmt=_VND)
                put(f"J{row}", x["thanh_tien"], h="right", fmt=_VND_GOM)
            row += 1

    # ── II. PHỤ KIỆN & KHÁC: the báo giá's own lines that belong to no cửa
    # (an old quote's motors by tier across the cửa cuốn and khóa / bình once;
    # chi phí khác such as vận chuyển), so they follow the cửa blocks.
    pk_items = pricing.phukien_line_items(quote.get("accessories") or "", items, customer_type)
    pk_total = pricing.calc_phukien(quote.get("accessories") or "", items, customer_type)
    if pk_items:
        # Numbering follows whether the cửa rows were drawn — a báo giá with no
        # cửa shouldn't open at "II." with no "I." above it.
        group("II. PHỤ KIỆN & KHÁC" if items else "I. PHỤ KIỆN & KHÁC")
        for pk in pk_items:
            for col in "ACEFH" if with_pic else "CEFH":
                put(f"{col}{row}")
            put(name_ref(row), pk["name"], h="left", wrap=True)
            put(f"D{row}", dvt(pk["name"]))
            put(f"G{row}", pk["qty"])
            put(f"I{row}", pk["unit_cost"], h="right", fmt=_VND)
            put(f"J{row}", pk["total"], h="right", fmt=_VND)
            height(row, _row_h(_lines(pk["name"], name_w, _SZ), floor=21))
            row += 1

    # ── Totals, inside the table. Báo giá không xuất VAT: no tax row at all
    # rather than 0đ — this file goes straight to the customer.
    tong_cong = door_total + pk_total
    apply_vat = bool(quote.get("apply_vat", 1))
    vat, lam, tong_tien = pricing.tong_tien(tong_cong, apply_vat, quote.get("lam_tron"))
    put(f"A{row}:I{row}", "CỘNG TIỀN HÀNG", bold=True, h="left")
    put(f"J{row}", tong_cong, bold=True, h="right", fmt=_VND)
    height(row, 21)
    row += 1
    if apply_vat:
        put(f"A{row}:H{row}", "THUẾ VAT", bold=True, h="left")
        put(f"I{row}", pricing.VAT_RATE, fmt="0%")
        put(f"J{row}", vat, h="right", fmt=_VND)
        height(row, 21)
        row += 1
    if lam:
        put(f"A{row}:I{row}", "LÀM TRÒN", bold=True, h="left")
        put(f"J{row}", lam, h="right", fmt=_VND)
        height(row, 21)
        row += 1
    put(f"A{row}:I{row}", "TỔNG CỘNG", size=13, bold=True, color=_NAVY, h="left", fill=_TINT)
    put(f"J{row}", tong_tien, size=14, bold=True, color=_RED, h="right", fmt=_VND, fill=_TINT)
    height(row, 25)
    row += 1
    con_lai = max(0, tong_tien - paid)
    if paid:
        note = pay_note(paid, payments)
        for label, value in ((rich(("ĐÃ THANH TOÁN", True), (f" ({note})", False)) if note
                              else "ĐÃ THANH TOÁN", paid), ("CÒN LẠI", con_lai)):
            put(f"A{row}:I{row}", label, bold=True, h="left")
            put(f"J{row}", value, bold=True, h="right", fmt=_VND)
            height(row, 21)
            row += 1
    # A large total spells out to ~90 chars; a merged band never auto-fits.
    bang_chu = f"(Bằng chữ: {doc_so_tien(tong_tien)})"
    put(f"A{row}:J{row}", bang_chu, italic=True, h="right", wrap=True, box=False)
    height(row, _row_h(_lines(bang_chu, span("ABCDEFGHIJ"), _SZ)))
    row += 1
    if not apply_vat:
        put(f"A{row}:J{row}", CHUA_VAT, italic=True, h="right", box=False)
        height(row, 19)
        row += 1
    height(row, 6)
    row += 1

    # ── CAM KẾT & ĐIỀU KHOẢN
    put(f"A{row}:J{row}", "CAM KẾT & ĐIỀU KHOẢN", bold=True, color=_NAVY, h="left", box=False)
    height(row, 19)
    row += 1
    for label, text in _DIEU_KHOAN:
        put(f"A{row}:J{row}", rich(("• ", False), (label, True), (f" {text}", False)),
            h="left", wrap=True, box=False)
        height(row, _row_h(_lines(f"• {label} {text}", span("ABCDEFGHIJ"), _SZ), floor=17))
        row += 1

    # ── Kèm mã QR (the "Kèm mã QR chuyển khoản" tick): scan-to-pay the 30%
    # tạm ứng, the code in A beside its typed twin in B–F. The QR is a floating
    # image, and Google Sheets mobile and Zalo's file preview drop those, so the
    # account details must be plain cells too.
    # Once money is in, the 30% tạm ứng is paid: ask for Còn lại, as the biên nhận does.
    ask, ask_label = ((con_lai, "Còn lại:") if paid
                      else (round(tong_tien * _DEPOSIT_PCT), f"Tạm ứng {int(_DEPOSIT_PCT * 100)}%:"))
    if qr and company.get("bank_account") and ask > 0:
        memo = ck_memo(so, phone)
        height(row, 8)
        row += 1
        top = row
        put(f"B{row}:F{row}", "THÔNG TIN CHUYỂN KHOẢN", bold=True, color=_NAVY, h="left", box=False)
        height(row, 21)
        row += 1
        for label, value in (("Ngân hàng:", company.get("bank_name")),
                             ("Số tài khoản:", company["bank_account"]),
                             ("Chủ tài khoản:", (company.get("bank_holder") or "").upper()),
                             (ask_label, f"{ask:,}".replace(",", ".") + "đ"),
                             ("Nội dung CK:", memo)):
            if value:
                put(f"B{row}:F{row}", rich((label, True), (f" {value}", False)), h="left", box=False)
                height(row, 19)
                row += 1
        put(f"A{row}", "Quét mã thanh toán", size=10, bold=True, color=_NAVY, box=False)
        height(row, 16)
        # Square in A over the title + detail rows, centred both ways (heights are pt).
        a_px = _COL_WIDTHS["A"] * 7 + 5
        rows_px = sum(ws.row_dimensions[r].height for r in range(top, row)) * 4 / 3
        side = int(min(a_px, rows_px) - 8)
        image(_qr_png(vietqr_payload(company.get("bank_bin") or "", company["bank_account"],
                                     ask, memo)),
              side, side, 0, (a_px - side) // 2, top - 1, int(rows_px - side) // 2)
        row += 1

    # ── Signatures: khách on the left, người báo giá on the right, like the
    # wet-signed paper báo giá — blank height for the signature and stamp.
    height(row, 8)
    row += 1
    put(f"G{row}:J{row}", f"Cần Thơ, ngày {today.day:02d} tháng {today.month:02d} năm {today.year}",
        italic=True, box=False)
    height(row, 18)
    row += 1
    for first_col, last_col, title in (("A", "C", "KHÁCH HÀNG"), ("G", "J", "NGƯỜI BÁO GIÁ")):
        put(f"{first_col}{row}:{last_col}{row}", title, bold=True, box=False)
        put(f"{first_col}{row + 1}:{last_col}{row + 1}", "(Ký, ghi rõ họ tên)", size=11,
            italic=True, color=_GREY, box=False)
    height(row, 18)
    height(row + 1, 16)
    row += 2
    for r in range(row, row + 3):
        height(r, 28)  # room to sign and stamp
    if sig := _signature_png(company.get("signature") or ""):
        # Centred in G–J over the three signing rows, 4px from the top. One-cell
        # anchor walked to the column the centring offset lands in — Excel
        # ignores a colOff wider than its own column.
        buf, w, h = sig
        col0, off = 6, (sum(_COL_WIDTHS[c] * 7 + 5 for c in "GHIJ") - w) / 2
        while off >= _COL_WIDTHS[get_column_letter(col0 + 1)] * 7 + 5:
            off -= _COL_WIDTHS[get_column_letter(col0 + 1)] * 7 + 5
            col0 += 1
        image(buf, w, h, col0, off, row - 1, 4)
    row += 3
    put(f"G{row}:J{row}", company.get("signer") or "", bold=True, box=False)
    height(row, 18)

    # ── Print setup: one A4 page ─────────────────────────────────────────
    # Without this, Excel prints with its default page setup and the columns
    # spill onto a 2nd/3rd sheet. Scale-to-fit (1 page wide × 1 tall) keeps the
    # whole báo giá on a single page whatever the door count.
    ws.print_area = f"A1:J{row}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = 9  # A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_margins = PageMargins(left=0.2, right=0.2, top=0.35, bottom=0.35,
                                  header=0.15, footer=0.15)
    ws.print_options.horizontalCentered = True

    buf = io.BytesIO()
    wb.save(buf)
    filename = f"{so} - {_ascii_upper(quote.get('customer_name') or customer.get('name'))} - {today.strftime('%d.%m.%y')}.xlsx"
    return buf.getvalue(), filename

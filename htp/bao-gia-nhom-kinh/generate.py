"""Báo giá cửa nhôm kính — HTP's fill-in Excel quote for the nhôm kính line.

Layout copies the nhôm kính quote Hughie liked (18/11/2026): a drawing column,
nội dung sản phẩm, chủng loại kính, ĐVT, Rộng × Cao (mm), SL, tổng diện tích,
đơn giá, thành tiền. Each cửa is two lines: nhôm + kính priced per m², then its
phụ kiện per bộ. Then the totals, "Vật tư sử dụng", điều khoản and signatures.
The header is HTP's one document header (logo + baogia.PAPER_HEADER), the same
as on the CRM's biên nhận / hóa đơn / báo giá.

Four cửa out of the box: cửa đi 4 cánh, cửa đi 2 cánh, cửa đi 1 cánh, cửa sổ
2 cánh. Đơn giá comes from the CRM's pricing.py (KH, Nhôm Nhập), never typed
here. The sheet keeps live formulas: edit Rộng / Cao / SL / Đơn giá and the
diện tích, thành tiền, VAT, tổng cộng and "Bằng chữ" line all follow.

Run:  PYTHONIOENCODING=utf-8 python htp/bao-gia-nhom-kinh/generate.py
Out:  bao-gia-nhom-kinh-HTP.xlsx · .pdf (needs Excel on this PC) · hinh/*.png
"""
import ast
import io
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.drawing.image import Image as XLImage
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils.units import pixels_to_EMU
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.properties import PageSetupProperties
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CRM = HERE.parents[1] / "product" / "htp-crm"
sys.path.insert(0, str(CRM))
import pricing  # noqa: E402  — KH price table, the single source of truth


def _paper_header() -> tuple:
    """baogia.PAPER_HEADER (HTP's one document header), read from the source:
    importing baogia drags in store.py, whose ZoneInfo needs tzdata."""
    for node in ast.parse((CRM / "baogia.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PAPER_HEADER"
                                                for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("PAPER_HEADER not found in product/htp-crm/baogia.py")


def _logo(max_w: int = 270, max_h: int = 118):
    """The CRM's HTP Door logo as JPEG (xlsx can't hold WebP) at 2× for print
    -> (buffer, display w, display h). Same sizing as baogia._logo_jpeg."""
    im = Image.open(CRM / "static" / "logo-htp-door.webp").convert("RGB")
    scale = min(max_w / im.width, max_h / im.height)
    w, h = round(im.width * scale), round(im.height * scale)
    buf = io.BytesIO()
    im.resize((w * 2, h * 2), Image.LANCZOS).save(buf, format="JPEG", quality=90)
    buf.seek(0)
    return buf, w, h


PAPER_HEADER = _paper_header()
OUT_XLSX = HERE / "bao-gia-nhom-kinh-HTP.xlsx"
OUT_PDF = HERE / "bao-gia-nhom-kinh-HTP.pdf"
HINH = HERE / "hinh"

# Contact lines: the defaults of COMPANY in product/htp-crm/app.py (importing
# app.py would boot FastAPI and the DB just to read these strings).
DIA_CHI = "235 - 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ"
HOTLINE = "0963 021 639 | 0913 574 077"
EMAIL = "hungthanhphat6688@gmail.com"
WEBSITE = "hungthanhphat.vn"
NGUOI_BAO_GIA = "Mai Trung Hiếu"
HIEU_LUC = "15 ngày"  # same validity as the CRM báo giá
VAT = 0.10
DOTS = "." * 14


def don_gia(mau: str) -> int:
    """KH đ/m² for a Nhôm Nhập mẫu, straight from the CRM price table."""
    p = pricing.get_price("nhom_kinh", "Nhôm Nhập", mau, "KH")
    if p is None:
        raise SystemExit(f"pricing.py has no KH price for Nhôm Nhập | {mau}")
    return p * 1000


# canh: one entry per leaf as seen from outside. "L"/"R" = hinge side, "*" =
# the leaf with the handle / lock on its free edge. 4 cánh: the outer leaves
# hang on the frame, the middle pair on the outer leaves.
CUA = [
    {"ten": "Cửa đi mở quay 4 cánh", "file": "cua-di-4-canh", "di": True,
     "nhom": "Nhôm nhập khẩu, dày 2.0ly", "mau": "Cửa đi 2.0ly",
     "kinh": "Kính cường lực 8mm trắng trong", "rong": 3000, "cao": 2700, "sl": 1,
     "canh": ["L", "L*", "R", "R"],
     "phu_kien": "Phụ kiện đồng bộ: 16 bản lề, 1 bộ khóa đa điểm, 6 chốt cánh phụ"},
    {"ten": "Cửa đi mở quay 2 cánh", "file": "cua-di-2-canh", "di": True,
     "nhom": "Nhôm nhập khẩu, dày 2.0ly", "mau": "Cửa đi 2.0ly",
     "kinh": "Kính cường lực 8mm trắng trong", "rong": 1400, "cao": 2400, "sl": 1,
     "canh": ["L*", "R"],
     "phu_kien": "Phụ kiện đồng bộ: 8 bản lề, 1 bộ khóa đa điểm, 2 chốt cánh phụ"},
    {"ten": "Cửa đi mở quay 1 cánh", "file": "cua-di-1-canh", "di": True,
     "nhom": "Nhôm nhập khẩu, dày 1.4ly", "mau": "Cửa đi 1.4ly",
     "kinh": "Kính cường lực 8mm trắng trong", "rong": 900, "cao": 2200, "sl": 2,
     "canh": ["L*"],
     "phu_kien": "Phụ kiện đồng bộ: 4 bản lề, 1 bộ khóa đa điểm"},
    {"ten": "Cửa sổ mở quay 2 cánh", "file": "cua-so-2-canh", "di": False,
     "nhom": "Nhôm nhập khẩu, dày 1.4ly", "mau": "Cửa sổ 1.4ly",
     "kinh": "Kính cường lực 8mm trắng trong", "rong": 1200, "cao": 1400, "sl": 2,
     "canh": ["L*", "R"],
     "phu_kien": "Phụ kiện đồng bộ: 4 bản lề chữ A, 1 bộ tay cài đa điểm, 2 chốt cánh phụ"},
]

# ── Look ──────────────────────────────────────────────────────────────────
FONT = "Arial"
NAVY = "1A365D"   # the CRM báo giá's header colour
INK = "212121"
GREY = "5F6B76"
RED = "C62828"
TINT = "E8EEF5"
_LINE = Side(style="thin", color="8A96A3")
BOX = Border(left=_LINE, right=_LINE, top=_LINE, bottom=_LINE)
VND = "#,##0"
VND_DASH = '#,##0;-#,##0;"-"'
VND_GOM = '#,##0;-#,##0;"Đã bao gồm"'     # phụ kiện left at 0 = in the m² price
VND_VAT = '#,##0;-#,##0;"Không tính"'     # VAT rate set to 0%
# Widths in Excel units (1 unit = 7px). ~136 units prints at ~75% on A4
# portrait, so the 12pt body lands at ~9pt on paper.
COLS = {"A": 19, "B": 32, "C": 18, "D": 6, "E": 8, "F": 8,
        "G": 6.5, "H": 10.5, "I": 12.5, "J": 15.5}


def px(letter: str) -> int:
    return round(COLS[letter] * 7 + 5)


def _ttf(size_px: int, bold: bool = False):
    for name in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
        for base in (Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")):
            if (base / name).is_file():
                return ImageFont.truetype(str(base / name), size_px)
    return ImageFont.load_default()


def so_dong(text: str, cols: str, size: float = 12, bold: bool = False) -> int:
    """Lines Excel will wrap ``text`` into across ``cols`` — measured with the
    real Arial metrics. Excel never auto-fits a row we've sized, so the row
    heights below come from this."""
    avail = (sum(px(c) for c in cols) - 9) * 0.96
    f = _ttf(round(size * 4 / 3), bold)
    n = 0
    for para in text.split("\n"):
        n, line = n + 1, ""
        for word in para.split():
            trial = f"{line} {word}".strip()
            if line and f.getlength(trial) > avail:
                n, line = n + 1, word
            else:
                line = trial
    return n


def cao(lines: int, size: float = 12, pad: float = 7) -> float:
    """Row height (pt) for ``lines`` of ``size``-pt Arial."""
    return round(lines * size * 1.25 + pad, 1)


# ── Drawings ──────────────────────────────────────────────────────────────
_PROFILE = (55, 71, 79)
_NHOM = (198, 207, 213)
_KINH = (220, 233, 244)   # the CRM's --brand-tint
_MO = (96, 125, 139)
_DIM = (84, 98, 110)


def ve_cua(cua: dict, w_px: int, h_px: int, path: Path, ss: int = 6, keep: int = 3) -> None:
    """Elevation of one cửa seen from outside, with W / H dimension lines, as a
    PNG ``w_px`` × ``h_px`` (display size, stored at ``keep``× for print).
    Drafting convention as on the sample quote: each leaf's opening lines meet
    at its hinge side. Drawn ``ss``× large, then scaled down for smooth lines."""
    u = ss
    im = Image.new("RGB", (w_px * u, h_px * u), "white")
    d = ImageDraw.Draw(im)
    W, H = im.size
    gap = 15 * u  # room for the dimension lines + labels (below and right)
    s = min((W - 6 * u - gap) / cua["rong"], (H - 6 * u - gap) / cua["cao"])
    x0, y0 = (W - cua["rong"] * s - gap) / 2, (H - cua["cao"] * s - gap) / 2
    x1, y1 = x0 + cua["rong"] * s, y0 + cua["cao"] * s
    lw = round(0.9 * u)

    def rect(a, b, c, e, fill):
        d.rectangle([round(a), round(b), round(c), round(e)], fill=fill, outline=_PROFILE, width=lw)

    k, c = 2.6 * u, 2.2 * u  # frame / sash face, fixed so all four read alike
    rect(x0, y0, x1, y1, _NHOM)
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    cw = (ix1 - ix0) / len(cua["canh"])
    for i, canh in enumerate(cua["canh"]):
        lx0, lx1 = ix0 + i * cw, ix0 + (i + 1) * cw
        rect(lx0, iy0, lx1, iy1, _NHOM)
        gx0, gy0, gx1, gy1 = lx0 + c, iy0 + c, lx1 - c, iy1 - c
        rect(gx0, gy0, gx1, gy1, _KINH)
        left = canh[0] == "L"
        hinge, free = (gx0, gx1) if left else (gx1, gx0)
        d.line([(free, gy0), (hinge, (gy0 + gy1) / 2), (free, gy1)],
               fill=_MO, width=round(0.6 * u), joint="curve")
        if canh.endswith("*"):  # handle on the free edge: door height ~1m, window mid
            tx = lx1 - c / 2 if left else lx0 + c / 2
            ty = y1 - 1050 * s if cua["di"] else (gy0 + gy1) / 2
            tw, th = 1.5 * u, 7 * u
            d.rounded_rectangle([round(tx - tw / 2), round(ty - th / 2),
                                 round(tx + tw / 2), round(ty + th / 2)],
                                radius=round(tw / 2), fill=_PROFILE)

    dl, f = round(0.5 * u), _ttf(9 * u, bold=True)

    def tick(x, y):
        t = 1.6 * u
        d.line([(x - t, y + t), (x + t, y - t)], fill=_DIM, width=round(0.7 * u))

    wy = y1 + 5 * u
    for x in (x0, x1):
        d.line([(x, y1 + 1.5 * u), (x, wy + 2 * u)], fill=_DIM, width=dl)
    d.line([(x0, wy), (x1, wy)], fill=_DIM, width=dl)
    tick(x0, wy), tick(x1, wy)
    d.text(((x0 + x1) / 2, wy + 1.2 * u), "W", font=f, fill=_DIM, anchor="mt")
    hx = x1 + 5 * u
    for y in (y0, y1):
        d.line([(x1 + 1.5 * u, y), (hx + 2 * u, y)], fill=_DIM, width=dl)
    d.line([(hx, y0), (hx, y1)], fill=_DIM, width=dl)
    tick(hx, y0), tick(hx, y1)
    d.text((hx + 1.5 * u, (y0 + y1) / 2), "H", font=f, fill=_DIM, anchor="lm")

    im.resize((w_px * keep, h_px * keep), Image.LANCZOS).save(path, optimize=True)


# ── Sheet ─────────────────────────────────────────────────────────────────
def build(today: date) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Báo giá"
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    for col, width in COLS.items():
        ws.column_dimensions[col].width = width

    def font(size=12, bold=False, italic=False, color=INK):
        return Font(name=FONT, size=size, bold=bold, italic=italic, color=color)

    def put(ref, value=None, *, size=12, bold=False, italic=False, color=INK,
            h="center", wrap=False, fmt=None, fill=None, box=True):
        """Write and style one cell (or the top-left of a merge, ``A1:C1``)."""
        first = ref.split(":")[0]
        if ":" in ref:
            ws.merge_cells(ref)
        c = ws[first]
        c.value = value
        c.font = font(size, bold, italic, color)
        c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
        if fmt:
            c.number_format = fmt
        cells = [x for row in ws[ref] for x in row] if ":" in ref else [c]
        for x in cells:
            if box:
                x.border = BOX
            if fill:
                x.fill = PatternFill("solid", fgColor=fill)
        return c

    def rich(*parts, size=12):
        """CellRichText from (text, style) parts; style: '' / 'b' / 'i' / 'r' (red bold)."""
        blocks = []
        for text, st in parts:
            blocks.append(TextBlock(InlineFont(
                rFont=FONT, sz=size, b="b" in st or "r" in st, i="i" in st,
                color=RED if "r" in st else INK), text))
        return CellRichText(*blocks)

    def height(r, pt):
        ws.row_dimensions[r].height = pt

    # ── Header: logo + the paper receipt-book header, as on every HTP document
    hdr = ((12, True, False, 17), (24, True, False, 31), (12, False, True, 17),
           (13, True, False, 19), (12, True, False, 17))  # size, bold, italic, row pt
    for r, (text, (size, bold, italic, h)) in enumerate(zip(PAPER_HEADER, hdr), start=1):
        put(f"C{r}:J{r}", text, size=size, bold=bold, italic=italic, color=NAVY, box=False)
        height(r, h)
    if (CRM / "static" / "logo-htp-door.webp").is_file():
        buf, w, h = _logo()
        img = XLImage(buf)
        img.width, img.height = w, h
        hdr_px = sum(x[3] for x in hdr) * 4 / 3
        img.anchor = OneCellAnchor(
            _from=AnchorMarker(col=0, colOff=pixels_to_EMU(max(0, (px("A") + px("B") - w) // 2)),
                               row=0, rowOff=pixels_to_EMU(max(0, round((hdr_px - h) / 2)))),
            ext=XDRPositiveSize2D(pixels_to_EMU(w), pixels_to_EMU(h)))
        ws.add_image(img)
    r = len(PAPER_HEADER) + 1
    for col in "ABCDEFGHIJ":
        ws[f"{col}{r}"].border = Border(bottom=Side(style="medium", color=NAVY))
    height(r, 5)
    r += 1
    for line in (f"Địa chỉ: {DIA_CHI}     Hotline: {HOTLINE}",
                 f"Email: {EMAIL}  |  Website: {WEBSITE}"):
        put(f"A{r}:J{r}", line, size=11.5, color=GREY, box=False)
        height(r, 17)
        r += 1
    height(r, 8)
    r += 1
    put(f"A{r}:J{r}", "BÁO GIÁ CỬA NHÔM KÍNH", size=20, bold=True, color=NAVY, box=False)
    height(r, 30)
    r += 1
    height(r, 6)
    r += 1

    # ── Customer block: labels and values in their own cells, so typing a
    # name never wipes its label. Ngày lập is a real date (the signature
    # line reads it).
    ngay_row = None
    for (lab, val), (lab2, val2) in zip(
            (("Kính gửi:", "." * 70), ("Công trình:", "." * 70), ("Điện thoại:", "." * 70)),
            (("Số báo giá:", "." * 22), ("Ngày lập:", today), ("Hiệu lực:", HIEU_LUC))):
        put(f"A{r}", lab, bold=True, h="left", box=False)
        put(f"B{r}:E{r}", val, h="left", box=False)
        put(f"G{r}:H{r}", lab2, bold=True, h="left", box=False)
        c = put(f"I{r}:J{r}", val2, h="left", box=False)
        if isinstance(val2, date):
            c.number_format = "dd/mm/yyyy"
            ngay_row = r
        height(r, 19)
        r += 1
    height(r, 6)
    r += 1
    intro = ("Hưng Thành Phát trân trọng cảm ơn sự quan tâm của "
             "Quý khách đến sản phẩm cửa nhôm kính do xưởng chúng tôi sản xuất và lắp đặt. "
             "Căn cứ yêu cầu kỹ thuật và kích thước Quý khách đưa ra, chúng tôi xin gửi bảng "
             "báo giá hạng mục cửa nhôm kính như sau:")
    put(f"A{r}:J{r}", intro, italic=True, h="left", wrap=True, box=False)
    height(r, cao(so_dong(intro, "ABCDEFGHIJ"), pad=4))
    r += 1
    height(r, 6)
    r += 1

    # ── Table header (two rows: Kích thước splits into Rộng / Cao) + (1)…(10)
    th = dict(size=11, bold=True, color="FFFFFF", wrap=True, fill=NAVY)
    for col, text in (("A", "Hình minh họa"), ("B", "Nội dung sản phẩm"),
                      ("C", "Chủng loại kính"), ("D", "ĐVT"), ("G", "SL\n(bộ)"),
                      ("H", "Tổng\ndiện tích\n(m²)"), ("I", "Đơn giá\n(đ)"),
                      ("J", "Thành tiền\n(đ)")):
        put(f"{col}{r}:{col}{r + 1}", text, **th)
    put(f"E{r}:F{r}", "Kích thước (mm)", **th)
    put(f"E{r + 1}", "Rộng", **th)
    put(f"F{r + 1}", "Cao", **th)
    height(r, 28)  # "Kích thước (mm)" wraps to two lines over E:F
    height(r + 1, 20)
    r += 2
    for i, col in enumerate("ABCDEFGHIJ", start=1):
        put(f"{col}{r}", f"({i})", size=9.5, bold=True, color=NAVY, fill=TINT)
    height(r, 15)
    r += 1

    # ── One block per cửa: m² line + phụ kiện line, drawing spanning both
    HINH.mkdir(exist_ok=True)
    first = r
    for cua in CUA:
        r1, r2 = r, r + 1
        mo_ta = f"- {cua['nhom']}\n- Màu: {DOTS}"
        h1 = cao(max(so_dong(cua["ten"], "B", bold=True) + so_dong(mo_ta, "B"),
                     so_dong(cua["kinh"], "C")))
        h2 = cao(so_dong(cua["phu_kien"], "B"))
        h2 = max(h2, 96 - h1)  # keep the drawing at least ~128px tall
        height(r1, h1)
        height(r2, h2)

        put(f"A{r1}:A{r2}")
        img_w, img_h = px("A") - 10, round((h1 + h2) * 4 / 3) - 8
        png = HINH / f"{cua['file']}.png"
        ve_cua(cua, img_w, img_h, png)
        img = XLImage(str(png))
        img.width, img.height = img_w, img_h
        img.anchor = OneCellAnchor(
            _from=AnchorMarker(col=0, colOff=pixels_to_EMU(5), row=r1 - 1, rowOff=pixels_to_EMU(4)),
            ext=XDRPositiveSize2D(pixels_to_EMU(img_w), pixels_to_EMU(img_h)))
        ws.add_image(img)

        put(f"B{r1}", rich((cua["ten"] + "\n", "b"), (mo_ta, "")), h="left", wrap=True)
        put(f"C{r1}", cua["kinh"], h="left", wrap=True)
        put(f"D{r1}", "m²")
        put(f"E{r1}", cua["rong"], fmt=VND)
        put(f"F{r1}", cua["cao"], fmt=VND)
        put(f"G{r1}", cua["sl"])
        put(f"H{r1}", f"=ROUND(E{r1}*F{r1}*G{r1}/1000000,2)", fmt="0.00")
        put(f"I{r1}", don_gia(cua["mau"]), h="right", fmt=VND)
        put(f"J{r1}", f"=ROUND(H{r1}*I{r1},0)", h="right", fmt=VND_DASH)

        put(f"B{r2}", cua["phu_kien"], h="left", wrap=True)
        for col in "CEFH":
            put(f"{col}{r2}")
        put(f"D{r2}", "bộ")
        put(f"G{r2}", f"=G{r1}")  # one phụ kiện set per cửa
        put(f"I{r2}", None, h="right", fmt=VND)
        put(f"J{r2}", f"=ROUND(G{r2}*I{r2},0)", h="right", fmt=VND_GOM)
        r += 2
    last = r - 1

    # ── Totals
    r_cong = r
    put(f"A{r}:G{r}", "CỘNG TIỀN HÀNG", bold=True, h="left")
    put(f"H{r}", f"=SUM(H{first}:H{last})", bold=True, fmt="0.00")
    put(f"I{r}")
    put(f"J{r}", f"=SUM(J{first}:J{last})", bold=True, h="right", fmt=VND)
    height(r, 21)
    r += 1
    r_vat = r
    put(f"A{r}:H{r}", "THUẾ VAT", bold=True, h="left")
    put(f"I{r}", VAT, fmt="0%")
    put(f"J{r}", f"=ROUND(J{r_cong}*I{r},0)", h="right", fmt=VND_VAT)
    height(r, 21)
    r += 1
    r_tong = r
    put(f"A{r}:I{r}", "TỔNG CỘNG", size=13, bold=True, color=NAVY, h="left", fill=TINT)
    put(f"J{r}", f"=J{r_cong}+J{r_vat}", size=14, bold=True, color=RED, h="right",
        fmt=VND, fill=TINT)
    height(r, 25)
    r += 1
    put(f"A{r}:J{r}", '="(Bằng chữ: "&doc_so!B9&")"', italic=True, h="right", box=False)
    height(r, 20)
    r += 1
    height(r, 6)
    r += 1

    # ── Vật tư sử dụng + điều khoản (terms as on the CRM báo giá / bảng giá)
    notes = (
        ("VẬT TƯ SỬ DỤNG", [
            (("Nhôm: ", "b"), ("profile nhập khẩu", "r"),
             (", độ dày ghi theo từng hạng mục; màu theo lựa chọn của Quý khách.", "")),
            (("Kính: ", "b"), ("kính cường lực trắng trong", "r"),
             (", độ dày ghi theo từng hạng mục.", "")),
            (("Phụ kiện: ", "b"), ("chính hãng, đồng bộ theo từng loại cửa", "r"),
             (" (bản lề, khóa đa điểm, chốt cánh phụ).", "")),
        ]),
        ("ĐIỀU KHOẢN", [
            (("Đơn giá ", "b"), ("gồm vật tư, gia công và lắp đặt hoàn thiện. Khối lượng "
                                "thanh toán theo số đo thực tế tại công trình.", ""),),
            (("Thanh toán: ", "b"), ("đặt cọc 30%; lắp đặt xong, nghiệm thu mới thanh toán "
                                    "phần còn lại.", ""),),
            (("Bảo hành: ", "b"), ("12 tháng kể từ ngày bàn giao. Sai vật tư đã cam kết, HTP "
                                  "bồi thường 100% giá trị hợp đồng. Có CO/CQ rõ ràng.", ""),),
        ]),
    )
    for title, lines in notes:
        put(f"A{r}:J{r}", title, bold=True, color=NAVY, h="left", box=False)
        height(r, 19)
        r += 1
        for parts in lines:
            text = "• " + "".join(t for t, _ in parts)
            put(f"A{r}:J{r}", rich(("• ", ""), *parts), h="left", wrap=True, box=False)
            height(r, cao(so_dong(text, "ABCDEFGHIJ"), pad=3))
            r += 1

    # ── Signatures: khách on the left, người báo giá on the right
    height(r, 8)
    r += 1
    put(f"G{r}:J{r}", f'="Cần Thơ, ngày "&DAY(I{ngay_row})&" tháng "&MONTH(I{ngay_row})'
                      f'&" năm "&YEAR(I{ngay_row})', italic=True, box=False)
    height(r, 18)
    r += 1
    for first_col, last_col, title in (("A", "C", "KHÁCH HÀNG"), ("G", "J", "NGƯỜI BÁO GIÁ")):
        put(f"{first_col}{r}:{last_col}{r}", title, bold=True, box=False)
        put(f"{first_col}{r + 1}:{last_col}{r + 1}", "(Ký, ghi rõ họ tên)", size=11,
            italic=True, color=GREY, box=False)
    height(r, 18)
    height(r + 1, 16)
    r += 2
    for _ in range(3):
        height(r, 20)
        r += 1
    put(f"G{r}:J{r}", NGUOI_BAO_GIA, bold=True, box=False)
    height(r, 18)

    # ── Print: one A4 portrait page, like the CRM báo giá
    ws.print_area = f"A1:J{r}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = 9  # A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_margins = PageMargins(left=0.2, right=0.2, top=0.35, bottom=0.35,
                                  header=0.15, footer=0.15)
    ws.print_options.horizontalCentered = True

    _doc_so_sheet(wb, f"'Báo giá'!J{r_tong}")
    wb.save(OUT_XLSX)


def _doc_so_sheet(wb, total_ref: str) -> None:
    """Hidden helper sheet that spells the total in Vietnamese with plain
    formulas (CHOOSE / MOD / MID — no macros, no LAMBDA), so "Bằng chữ" stays
    right after every edit in Excel, Google Sheets or WPS. Same wording as the
    CRM's baogia.doc_so_tien: 'Năm mươi triệu, bốn trăm bảy mươi nghìn, hai
    trăm đồng chẵn'. Rows 3–6 = groups of three digits: tỷ, triệu, nghìn, đơn vị;
    C = a higher group is non-zero (then '…không trăm…' / '…lẻ…' are spoken)."""
    so = wb.create_sheet("doc_so")
    so.sheet_state = "hidden"
    so["A1"], so["B1"] = "Số tiền", f"=ROUND({total_ref},0)"
    digits = '"không","một","hai","ba","bốn","năm","sáu","bảy","tám","chín"'
    for i, (scale, power) in enumerate((("tỷ", 9), ("triệu", 6), ("nghìn", 3), ("", 0))):
        r = 3 + i
        so[f"A{r}"] = scale
        so[f"B{r}"] = f"=MOD(INT($B$1/10^{power}),1000)"
        so[f"C{r}"] = "=FALSE" if i == 0 else "=OR(" + ",".join(f"B{3 + j}>0" for j in range(i)) + ")"
        so[f"D{r}"] = f"=INT(B{r}/100)"
        so[f"E{r}"] = f"=INT(MOD(B{r},100)/10)"
        so[f"F{r}"] = f"=MOD(B{r},10)"
        so[f"G{r}"] = (
            f'=IF(B{r}=0,"",TRIM('
            f'IF(D{r}>0,CHOOSE(D{r}+1,{digits})&" trăm",IF(C{r},"không trăm",""))'
            f'&" "&IF(E{r}>1,CHOOSE(E{r}+1,{digits})&" mươi",IF(E{r}=1,"mười",'
            f'IF(AND(F{r}>0,OR(D{r}>0,C{r})),"lẻ","")))'
            f'&" "&IF(F{r}=0,"",IF(AND(F{r}=1,E{r}>1),"mốt",IF(AND(F{r}=5,E{r}>0),"lăm",'
            f'CHOOSE(F{r}+1,{digits})))))&IF(A{r}="",""," "&A{r}))')
    so["B8"] = ('=MID(IF(G3="","",", "&G3)&IF(G4="","",", "&G4)'
                '&IF(G5="","",", "&G5)&IF(G6="","",", "&G6),3,500)')
    so["B9"] = '=IF(B1<=0,"Không đồng",UPPER(LEFT(B8,1))&MID(B8,2,500)&" đồng chẵn")'


def finish_in_excel() -> bool:
    """Open the file in Excel once: it calculates every formula and saves the
    results into the file, so previews that never calculate (Zalo, phone
    viewers) show real numbers, then prints the PDF. Skipped without Excel."""
    try:
        import win32com.client
    except ImportError:
        return False
    excel = win32com.client.DispatchEx("Excel.Application")  # own instance
    excel.Visible = False
    excel.DisplayAlerts = False
    # "Scale content for A4 or Letter": on with a Letter default printer, it
    # turns the A4 page into a Letter PDF. Off for the export, then restored.
    map_paper = excel.MapPaperSize
    excel.MapPaperSize = False
    try:
        wb = excel.Workbooks.Open(str(OUT_XLSX))
        excel.CalculateFull()
        wb.Save()
        wb.Worksheets(1).ExportAsFixedFormat(0, str(OUT_PDF))  # 0 = PDF
        wb.Close(False)
    finally:
        excel.MapPaperSize = map_paper
        excel.Quit()
    return True


if __name__ == "__main__":
    build(date.today())
    print(f"xlsx: {OUT_XLSX}")
    if finish_in_excel():
        ws = load_workbook(OUT_XLSX, data_only=True)["Báo giá"]
        for (c,) in ws.iter_rows(min_col=10, max_col=10):  # the bold J cells = totals
            if isinstance(c.value, (int, float)) and c.font.b:
                print(f"  J{c.row}: {c.value:,.0f}")
        for row in ws.iter_rows(values_only=True):
            print(*(f"  {v}" for v in row if isinstance(v, str) and v.startswith("(Bằng chữ")))
        print(f"pdf:  {OUT_PDF}")
    else:
        print("  (no Excel here: open the .xlsx in Excel and save once to cache the totals)")

"""Hợp đồng kinh tế export — renders an đơn hàng (or a báo giá) as the .docx
contract the family signs with công ty customers.

Rare — a handful a year — and until now retyped from the previous contract,
which is how both sample contracts ended up with a VAT line that isn't 10% of
the subtotal and a "Bằng chữ" that doesn't match the total. Every number here
is computed from the CRM's own hạng mục instead.

The boilerplate (căn cứ, Điều 1–8, the Bên A block, the signature row) is
verbatim from the family's template and is identical across every contract
they've sent; only the parties, the QUY CÁCH table and the money vary. Fields
the CRM doesn't hold (MST / STK / đại diện bên B) are typed on the export form
and print as dotted lines when left blank, exactly like the paper template.

Table layout: QUY CÁCH · Đ.V.T · S.L · Đ.GIÁ · T.TIỀN — cửa bill per m² (S.L
is the total area, Đ.GIÁ the đ/m² rate), phụ kiện and sửa chữa lines bill per
bộ (S.L is the count).
"""
import io
from datetime import datetime

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import pricing
from baogia import _ascii_upper, _describe, _door_line, doc_so_tien

_FONT = "Times New Roman"
_SZ = 13          # body — the template's Normal is 14pt, trimmed so the
                  # QUY CÁCH table and Điều 1–8 still land on two pages
_SZ_SMALL = 12    # party blocks and table cells
_TITLE = 18       # "HỢP ĐỒNG KINH TẾ"

# Column widths (cm) across the ~17.8cm printable width.
_COL_W = (8.6, 1.7, 2.0, 2.6, 3.0)

_HEADERS = ("QUY CÁCH", "Đ.V.T", "S.L", "Đ.GIÁ", "T.TIỀN")

# Where the contract is signed — the legal-entity office, which is not the
# same address as the retail brand header on the báo giá.
_NOI_KY = ("số 300D đường Nguyễn Văn Linh P, An Khánh, Q.Ninh Kiều, "
           "TP Cần Thơ")

_CAN_CU = (
    "Căn cứ vào nghị định số 17/HĐBT ngày 16 tháng 01 năm 1990 của Hội đồng "
    "Bộ Trưởng quy định chi tiết thi hành pháp lệnh hợp đồng kinh tế.",
    "Căn cứ vào luật thương mại số 36/2005/QH 11 của quốc hội khóa 11 kỳ họp "
    "thứ 7 được Quốc hội thông qua ngày 14/06/2005.",
    "Căn cứ vào nhu cầu và khả năng của hai bên.",
)

# Điều 2, 4, 6, 7, 8 are fixed terms — they are what the family has always
# signed, so they are not exposed on the export form. Changing a legal term
# is a decision, not a formatting option.
_DIEU_2_MO = "Sản phẩm, vật tư và phụ kiện thay thế được làm mới 100%"
_DIEU_4 = (
    "Sau khi bên A hoàn tất việc lắp đặt, bên B có trách nhiệm kiểm tra và "
    "nghiệm thu cho bên A, trong ngày, nếu không tiến hành nghiệm thu thì coi "
    "như phần nghiệm thu đã hoàn tất. Nếu bên B từ chối nghiệm thu mà tự ý sử "
    "dụng thì xem như đã nghiệm thu hoàn tất.",
    "Sau khi nghiệm thu đưa vào sử dụng, bên A đồng thời chuyển giao tất cả "
    "linh phụ kiện đi kèm theo cửa cho bên B.",
)
_DIEU_6 = (
    "Linh phụ kiện, kỹ thuật lắp đặt bảo hành 01 năm. Không bảo hành các lỗi "
    "do bên sử dụng, do thiên tai, hỏa hoạn hoặc cố ý làm hỏng vv…",
    "Nước sơn bảo hành 5 năm (nếu do lỗi nhà sản xuất).",
)
_DIEU_7 = (
    "Quyền sở hữu sản phẩm thuộc về bên B sau khi bên B đã thanh toán dứt "
    "điểm giá trị hợp đồng cho bên A, trước khi bên B chưa thanh toán hết thì "
    "quyền sở hữu sản phẩm vẫn thuộc bên A.",
)
_DIEU_8 = (
    "Hai bên cam kết thực hiện các điều kiện và điều khoản trong hợp đồng. "
    "Mọi thay đổi nếu có đều phải thông báo bằng văn bản mới có hiệu lực. Bên "
    "gây tổn thất sẽ phải chịu trách nhiệm và bồi thường thiệt hại. Trong "
    "thời gian thực hiện hợp đồng, nếu có xảy ra tranh chấp, hoặc có một bên "
    "vi phạm hợp đồng thì cùng nhau bàn bạc thống nhất trên tinh thần hữu "
    "nghị giúp đỡ tạo điều kiện cho nhau. Trong trường hợp không giải quyết "
    "được thì yêu cầu cơ quan có thẩm quyền giải quyết.",
    # Same promise as the báo giá term (baogia.py _DIEU_KHOAN), Hughie 13/12/2026.
    "Nếu bên A lắp đặt sai vật tư đã cam kết trong hợp đồng, bên A bồi thường "
    "cho bên B 100% giá trị hợp đồng.",
    "Hợp đồng này được lập thành 02 bản có cùng nội dung và giá trị như nhau, "
    "mỗi bên giữ 01 bản và có hiệu lực kể từ ngày ký.",
    "Hợp đồng này được xem là biên bản thanh lý kể từ ngày bên B thanh toán "
    "hết cho bên A tổng số tiền ghi trong hợp đồng.",
    "Hợp đồng sau khi thanh lý vẫn có giá trị bảo hành trong thời gian bảo hành.",
)

# Đ.V.T for a line billed by area vs by unit.
_DVT_M2 = "m²"
_DVT_BO = "bộ"


# ---------------------------------------------------------------- formatting

def _vnd(n) -> str:
    """3525900 -> '3.525.900'. Bare number, no ₫ — matches the paper template."""
    return f"{int(round(n or 0)):,}".replace(",", ".")


def _qty(x) -> str:
    """Vietnamese decimal comma, trailing zeros trimmed: 4.83 -> '4,83',
    3.0624 -> '3,0624', 2.0 -> '2'. Areas print at up to 4dp because that is
    the precision the đơn giá × diện tích arithmetic actually needs to
    reconcile against T.TIỀN."""
    s = f"{float(x):.4f}".rstrip("0").rstrip(".")
    return (s or "0").replace(".", ",")


def _mm(n) -> str:
    """2100 -> '2.100' for the KT: cell."""
    return f"{int(n or 0):,}".replace(",", ".")


def _dots(n: int = 60) -> str:
    return "." * n


def _or_dots(val, n: int = 60) -> str:
    """A blank Bên B field prints as the template's dotted rule, so the family
    can fill it in by hand on the signed copy."""
    return str(val).strip() if val and str(val).strip() else _dots(n)


# ---------------------------------------------------------------- line items

def contract_rows(items: list, accessories: str, customer_type: str) -> list[dict]:
    """The QUY CÁCH table rows for a set of hạng mục.

    Cửa lines carry their kích thước in the description and bill per m²; a
    ×N line prints the batch area (per-door area × N) against the same đ/m²
    rate, so S.L × Đ.GIÁ reconciles to T.TIỀN. Phụ kiện (from the báo giá's
    accessories string) and free-form 'khac' lines bill per bộ.

    ``thanh_tien`` is always taken from the CRM's own pricing — never
    recomputed from the rounded display values.
    """
    rows: list[dict] = []
    for item in items:
        if item.get("product") == "khac" or not (item.get("ngang_mm") and item.get("cao_mm")):
            # Free-form / lump line (sửa chữa, thay khóa, chi phí khác).
            sl = max(1, item.get("so_luong") or 1)
            tt = item.get("thanh_tien") or 0
            rows.append({
                "quy_cach": item.get("description") or item.get("cong_nghe") or "Hạng mục khác",
                "dvt": _DVT_BO,
                "sl": _qty(sl),
                "don_gia": _vnd(item.get("don_gia") if item.get("don_gia") is not None else tt // sl),
                "thanh_tien": tt,
            })
            continue

        d = _door_line(item, customer_type)
        # Comma-separated, as the paper template reads: "01 bộ Kính mờ 8 ly CL,
        # nhôm màu trắng, phụ kiện Candy". The báo giá xlsx uses " · " for the
        # same pair, but a middot in a contract clause looks like a typo.
        extras = ", ".join(x for x in (item.get("mau_sac"), item.get("ghi_chu")) if x)
        quy_cach = (f'{_describe(item).upper()} KT: {_mm(item["ngang_mm"])} x '
                    f'{_mm(item["cao_mm"])} (mm) - {d["so_luong"]:02d} bộ')
        if extras:
            quy_cach += f" {extras}"
        rows.append({
            "quy_cach": quy_cach,
            "dvt": _DVT_M2,
            "sl": _qty(d["area"] * d["so_luong"]),
            "don_gia": _vnd(d["don_gia"]),
            "thanh_tien": d["thanh_tien"],
        })

    for pk in pricing.phukien_line_items(accessories or "", items, customer_type):
        rows.append({
            "quy_cach": pk["name"],
            "dvt": _DVT_BO,
            "sl": _qty(pk["qty"]),
            "don_gia": _vnd(pk.get("unit_cost") or 0),
            "thanh_tien": pk["total"],
        })
    return rows


def noi_dung_cong_viec(items: list) -> str:
    """Điều 1's opening line, built from the loại cửa actually on the job:
    'Bên A nhận gia công, lắp ráp, lắp đặt và sửa chữa cửa kéo, cửa nhôm,
    cửa cuốn'. Falls back to the full list when the job is phụ-kiện only."""
    order = ("cua_keo", "nhom_kinh", "xingfa", "cua_cuon")
    names = {"cua_keo": "cửa kéo", "nhom_kinh": "cửa nhôm",
             "xingfa": "cửa nhôm Xingfa", "cua_cuon": "cửa cuốn"}
    present = {i.get("product") for i in items}
    loai = [names[p] for p in order if p in present]
    if not loai:
        loai = ["cửa kéo", "cửa nhôm", "cửa cuốn"]
    return ("Bên A nhận gia công, lắp ráp, lắp đặt và sửa chữa "
            + ", ".join(loai))


# ---------------------------------------------------------------- docx build

def _style_doc(doc: Document) -> None:
    """Times New Roman body on a Letter page with the template's margins.
    ``eastAsia`` has to be set on the rPr directly — python-docx's Font API
    doesn't expose it, and without it Word substitutes a fallback face for the
    Vietnamese diacritics on some machines."""
    st = doc.styles["Normal"]
    st.font.name = _FONT
    st.font.size = Pt(_SZ)
    rpr = st.element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rpr.set(qn(attr), _FONT)
    pf = st.paragraph_format
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)

    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.59), Cm(27.94)   # Letter, as the template
    s.top_margin = s.right_margin = s.bottom_margin = Cm(2.54)
    s.left_margin = Cm(2.38)


def _p(doc, text="", *, bold=False, italic=False, size=_SZ, align=None,
       after=0, before=0, indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent)
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = _FONT
        r.element.rPr.rFonts.set(qn("w:eastAsia"), _FONT)
    return p


def _field(doc, label: str, value: str, *, width: int = 14, size=_SZ_SMALL):
    """One 'Địa chỉ        : 300D Nguyễn Văn Linh' line. The label is padded to
    a fixed width so the colons stack, which is what the paper form does with
    hand-typed spaces."""
    return _p(doc, f"{label.ljust(width)}: {value}", size=size, indent=0.6)


def _dieu(doc, n: int, title: str):
    _p(doc, f"Điều {n} : {title}", bold=True, size=_SZ, before=8, after=2)


def _set_cell(cell, text: str, *, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT,
              size=_SZ_SMALL):
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    r.font.name = _FONT
    r.element.rPr.rFonts.set(qn("w:eastAsia"), _FONT)


def _build_table(doc, rows: list[dict], tong: int, vat: int, tong_cong: int,
                 apply_vat: bool):
    """QUY CÁCH table + the Tổng / VAT / T/Cộng footer rows."""
    # Đơn không xuất VAT collapses to a single T/Cộng row rather than printing a
    # 0đ tax line — same reasoning as the hóa đơn and the báo giá xlsx.
    footers = [("Tổng", tong, False), (f"VAT ({int(pricing.VAT_RATE * 100)}%)", vat, False)] \
        if apply_vat else []
    lam = tong_cong - tong - vat  # làm tròn tổng tiền (pricing.tong_tien)
    if lam:
        footers = (footers or [("Tổng", tong, False)]) + [("Làm tròn", lam, False)]
    footers.append(("T/Cộng", tong_cong, True))
    t = doc.add_table(rows=1 + len(rows) + len(footers), cols=5)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for r in t.rows:
        for cell, w in zip(r.cells, _COL_W):
            cell.width = Cm(w)

    for c, h in zip(t.rows[0].cells, _HEADERS):
        _set_cell(c, h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for i, row in enumerate(rows, start=1):
        cells = t.rows[i].cells
        _set_cell(cells[0], row["quy_cach"])
        _set_cell(cells[1], row["dvt"], align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell(cells[2], row["sl"], align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell(cells[3], row["don_gia"], align=WD_ALIGN_PARAGRAPH.RIGHT)
        _set_cell(cells[4], _vnd(row["thanh_tien"]), align=WD_ALIGN_PARAGRAPH.RIGHT)

    for offset, (label, amount, bold) in enumerate(footers):
        cells = t.rows[1 + len(rows) + offset].cells
        _set_cell(cells[0], label, bold=bold)
        for c in cells[1:4]:
            _set_cell(c, "")
        _set_cell(cells[4], _vnd(amount), bold=bold, align=WD_ALIGN_PARAGRAPH.RIGHT)
    return t


def build_hop_dong_docx(ctx: dict) -> tuple[bytes, str]:
    """Return (docx_bytes, filename).

    ``ctx`` carries everything already resolved by the caller:
      so, nam, ngay (date str 'YYYY-MM-DD'), ben_a (dict), ben_b (dict),
      rows (from contract_rows), tong, vat, tong_cong, apply_vat,
      noi_dung, so_do, dia_chi_lap, nguoi_nhan, coc_vnd, con_lai, coc_pct,
      so_ngay
    """
    a, b = ctx["ben_a"], ctx["ben_b"]
    doc = Document()
    _style_doc(doc)
    C = WD_ALIGN_PARAGRAPH.CENTER
    J = WD_ALIGN_PARAGRAPH.JUSTIFY

    # ── Quốc hiệu ────────────────────────────────────────────────────────
    _p(doc, "Cộng hòa xã hội chủ nghĩa Việt Nam", bold=True, align=C)
    _p(doc, "Độc Lập – Tự Do – Hạnh Phúc", bold=True, align=C)
    _p(doc, "…………..", align=C, after=10)

    _p(doc, "HỢP ĐỒNG KINH TẾ", bold=True, size=_TITLE, align=C)
    _p(doc, f'Số {ctx["so"]} /{ctx["nam"]}', align=C, after=10)

    for line in _CAN_CU:
        _p(doc, line, align=J, after=2)

    d = datetime.strptime(ctx["ngay"], "%Y-%m-%d")
    _p(doc, f'Hôm nay, ngày {d:%d} tháng {d:%m} năm {d:%Y}, tại {_NOI_KY}. '
            f'Chúng tôi gồm có:', align=J, before=6, after=6)

    # ── Bên A / Bên B ────────────────────────────────────────────────────
    _p(doc, f'Bên A (Bên bán) : {a["name"]}', bold=True, size=_SZ_SMALL, indent=0.6)
    _field(doc, "Địa chỉ", a["address"])
    _field(doc, "Điện thoại", f'{a["phone"]}          Fax: {a["fax"]}')
    _field(doc, "STK", a["stk"])
    _field(doc, "MST", a["mst"])
    _field(doc, "Đại diện", f'{a["dai_dien"]}          Chức vụ : {a["chuc_vu"]}')

    _p(doc, f'Bên B (Bên mua) : {b["name"].upper()}', bold=True, size=_SZ_SMALL,
       indent=0.6, before=6)
    _field(doc, "Địa chỉ", _or_dots(b.get("address"), 70))
    _field(doc, "Điện thoại", _or_dots(b.get("phone"), 70))
    _field(doc, "STK", _or_dots(b.get("stk"), 70))
    _field(doc, "MST", _or_dots(b.get("mst"), 70))
    _field(doc, "Đại diện", f'{_or_dots(b.get("dai_dien"), 24)}   '
                            f'Chức vụ : {_or_dots(b.get("chuc_vu"), 26)}')

    _p(doc, "Sau khi bàn bạc, hai bên thỏa thuận và thống nhất ký kết hợp đồng "
            "kinh tế với các điều khoản như sau :", align=J, before=8, after=4)

    # ── Điều 1: nội dung + bảng ──────────────────────────────────────────
    _dieu(doc, 1, "NỘI DUNG CÔNG VIỆC")
    _p(doc, ctx["noi_dung"], align=J)
    _p(doc, f'- Số đo cụ thể như sau ; {ctx["so_do"]}', align=J, after=4)

    _build_table(doc, ctx["rows"], ctx["tong"], ctx["vat"], ctx["tong_cong"],
                 ctx["apply_vat"])

    _p(doc, f'Bằng chữ: {doc_so_tien(ctx["tong_cong"])}.', italic=True,
       before=4, after=4)

    # ── Điều 2–8 ─────────────────────────────────────────────────────────
    _dieu(doc, 2, "CHẤT LƯỢNG-QUY CÁCH HÀNG HÓA-GIAO NHẬN-KIỂM TRA")
    _p(doc, _DIEU_2_MO, align=J)
    _p(doc, f'Bên A lắp ráp cửa tại địa chỉ do bên B yêu cầu : Đ/C : '
            f'{_or_dots(ctx.get("dia_chi_lap"), 40)}', align=J)
    _p(doc, f'Tên người nhận hàng : {_or_dots(ctx.get("nguoi_nhan"), 45)}', align=J)

    _dieu(doc, 3, "THỜI GIAN LẮP ĐẶT VÀ BÀN GIAO")
    _p(doc, f'Bên A lắp đặt xong trong vòng {ctx["so_ngay"]} ngày kể từ ngày '
            f'hợp đồng có hiệu lực.', align=J)
    # Đúng hẹn guarantee, same wording as the website's /lp pages (Hughie + Dad, 12/11/2026).
    _p(doc, "Nếu bên A lắp đặt chậm trễ so với thời hạn trên, bên A giảm cho bên B "
            "1% giá trị hợp đồng cho mỗi ngày chậm trễ, tối đa 10% giá trị hợp đồng. "
            "Không tính những ngày mưa bão, thiên tai.", align=J)
    _p(doc, "Sản phẩm sau khi được bên A vận chuyển đến nơi lắp đặt, bên B phải "
            "ký phiếu xuất hàng của bên A.", align=J)
    _p(doc, "Phát sinh những trường hợp bất khả kháng như thiên tai, đình công, "
            "bạo động, công trình chưa thể lắp được dẫn đến lắp đặt chậm trễ.",
       align=J)

    _dieu(doc, 4, "NGHIỆM THU")
    for line in _DIEU_4:
        _p(doc, line, align=J)

    _dieu(doc, 5, "PHƯƠNG THỨC THANH TOÁN")
    _p(doc, f'Bên B đặt cọc cho bên A khi ký hợp đồng số tiền là : '
            f'{_vnd(ctx["coc_vnd"])} VND tương đương {ctx["coc_pct"]}% giá trị '
            f'hợp đồng. Lắp đặt hoàn chỉnh bên B thanh toán số tiền còn lại là '
            f'{_vnd(ctx["con_lai"])} VND cho bên A.', align=J)

    _dieu(doc, 6, "CHẾ ĐỘ BẢO HÀNH")
    for line in _DIEU_6:
        _p(doc, line, align=J)

    _dieu(doc, 7, "BẢO LƯU QUYỀN SỬ DỤNG")
    for line in _DIEU_7:
        _p(doc, line, align=J)

    _dieu(doc, 8, "TRÁCH NHIỆM CHUNG")
    for line in _DIEU_8:
        _p(doc, line, align=J)

    # ── Chữ ký ───────────────────────────────────────────────────────────
    sig = doc.add_table(rows=2, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, txt in zip(sig.rows[0].cells, ("ĐẠI DIỆN BÊN A", "ĐẠI DIỆN BÊN B")):
        _set_cell(c, txt, bold=True, align=C, size=_SZ)
    for c in sig.rows[1].cells:
        _set_cell(c, "", align=C)
    sig.rows[1].height = Cm(2.4)
    for r in sig.rows:
        for cell in r.cells:
            cell.width = Cm(8.9)

    buf = io.BytesIO()
    doc.save(buf)
    # ASCII-only, same shape as the báo giá xlsx filename.
    slug = _ascii_upper(b.get("name") or "KHACH")[:40].strip()
    filename = f'HOP DONG {ctx["so"]}-{ctx["nam"]} - {slug} - {d:%d.%m.%y}.docx'
    return buf.getvalue(), filename

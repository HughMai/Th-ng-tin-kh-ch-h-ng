"""HTP hồ sơ thanh toán: biên bản nghiệm thu + phiếu thu (Mẫu 01-TT) / phiếu chi (Mẫu 02-TT), TT133.

    python htp/ho-so-thanh-toan/make_ho_so.py --blank            -> mau/ (blank forms)
    python htp/ho-so-thanh-toan/make_ho_so.py jobs/<job>/job.json -> files next to job.json

Writes DOCX, plus PDF when Microsoft Word is installed. See README.md for job.json.
"""
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
C, L, R = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT

CO = {
    "ten": "CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI DỊCH VỤ HƯNG THÀNH PHÁT",
    "mst": "1800711124",
    "dia_chi": "300D Đường Nguyễn Văn Linh, Phường Tân An, TP. Cần Thơ",
    "dien_thoai": "02923.740.453",
    "giam_doc": "MAI VĂN TRUNG",
}
NOI_LAP = "Cần Thơ"
KET_LUAN_MAC_DINH = [
    "- Bên B đã thi công hoàn thành các hạng mục nêu trên đúng khối lượng, đảm bảo chất lượng và yêu cầu kỹ thuật.",
    "- Sản phẩm sau thi công vận hành bình thường, an toàn khi sử dụng.",
    "- Bên A đồng ý nghiệm thu khối lượng hoàn thành và đưa vào sử dụng.",
]

# ---------------------------------------------------------------- text helpers
_SO = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _ba_so(n, day_du):
    """Read 0..999. day_du: not the leading group, so say 'không trăm' / 'lẻ'."""
    tram, chuc, dv = n // 100, n // 10 % 10, n % 10
    out = []
    if tram or day_du:
        out += [_SO[tram], "trăm"]
    if chuc == 0:
        if dv and out:
            out.append("lẻ")
    elif chuc == 1:
        out.append("mười")
    else:
        out += [_SO[chuc], "mươi"]
    if dv:
        if dv == 1 and chuc > 1:
            out.append("mốt")
        elif dv == 5 and chuc > 0:
            out.append("lăm")
        else:
            out.append(_SO[dv])
    return out


def bang_chu(n):
    """1400000 -> 'Một triệu bốn trăm nghìn đồng'."""
    n = int(n)
    if n == 0:
        return "Không đồng"
    groups = []
    while n:
        groups.append(n % 1000)
        n //= 1000
    units = ["", "nghìn", "triệu", "tỷ", "nghìn tỷ", "triệu tỷ"]
    words = []
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0:
            continue
        words += _ba_so(g, day_du=i != len(groups) - 1)
        if units[i]:
            words.append(units[i])
    s = " ".join(words) + " đồng"
    return s[0].upper() + s[1:]


def tien(n):
    return f"{int(n):,}".replace(",", ".") + " đ"


def ngay_dai(d):
    """'23/10/2026' -> 'ngày 23 tháng 10 năm 2026'; '' -> dotted."""
    if not d:
        return "ngày ....... tháng ....... năm 20......"
    dd, mm, yy = d.split("/")
    return f"ngày {dd} tháng {mm} năm {yy}"


def hoa_don_text(hd, short=False):
    if not hd:
        return ""
    if short:
        return f"Hóa đơn GTGT số {hd['so']} ({hd['ky_hieu']}) ngày {hd['ngay']}"
    return f"HĐ GTGT số {hd['so']}, ký hiệu {hd['ky_hieu']}, ngày {hd['ngay']}"


# ---------------------------------------------------------------- docx helpers
def new_doc(width, height, margins, size):
    doc = Document()
    s = doc.sections[0]
    if width > height:
        s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(width), Cm(height)
    s.top_margin, s.right_margin, s.bottom_margin, s.left_margin = (Cm(m) for m in margins)
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.space_after = Pt(2)
    st.paragraph_format.line_spacing = 1.0
    return doc


def para(container, align=None, after=2, before=0):
    p = container.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.line_spacing = 1.0
    if align is not None:
        p.alignment = align
    return p


def add(p, text, size=None, bold=False, italic=False):
    r = p.add_run(text)
    r.font.name = FONT
    if size:
        r.font.size = Pt(size)
    r.bold, r.italic = bold, italic
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    return r


def dots_to(p, stop_cm, size=None, right=False):
    """Tab with a dot leader up to stop_cm."""
    align = WD_TAB_ALIGNMENT.RIGHT if right else WD_TAB_ALIGNMENT.LEFT
    p.paragraph_format.tab_stops.add_tab_stop(Cm(stop_cm), align, WD_TAB_LEADER.DOTS)
    add(p, "\t", size)


def field(container, label, value, width, size=None, bold_label=False, after=2):
    """'Label: value' or 'Label: ......' to the right margin."""
    p = para(container, after=after)
    add(p, label, size, bold=bold_label)
    if value:
        add(p, " " + value, size, bold=True)
    else:
        dots_to(p, width, size, right=True)
    return p


def borderless(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), "0")
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def layout_table(doc, widths):
    t = doc.add_table(rows=1, cols=len(widths))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borderless(t)
    for c, w in zip(t.rows[0].cells, widths):
        c.width = Cm(w)
    return t


def first(cell, after=1):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.0
    return p


# ---------------------------------------------------------------- biên bản nghiệm thu (A4)
def build_bien_ban(path, job):
    W = 16.7  # 21 - 2.5 - 1.8
    doc = new_doc(21, 29.7, (1.6, 1.8, 1.6, 2.5), 12)
    k = job.get("khach", {})
    hd = job.get("hoa_don")

    p = para(doc, C, after=0); add(p, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", bold=True)
    p = para(doc, C, after=0); add(p, "Độc lập - Tự do - Hạnh phúc", bold=True)
    p = para(doc, C, after=6); add(p, "―――――――――――")
    p = para(doc, R, after=10); add(p, f"{job.get('noi_lap', NOI_LAP)}, {ngay_dai(job.get('ngay'))}", italic=True)
    p = para(doc, C, after=10); add(p, "BIÊN BẢN NGHIỆM THU KHỐI LƯỢNG HOÀN THÀNH", 15, bold=True)

    field(doc, "Công trình:", job.get("cong_trinh"), W)
    field(doc, "Gói thầu:", job.get("goi_thau"), W)
    field(doc, "Số biên bản nghiệm thu:", job.get("so_bbnt"), W)
    field(doc, "Ngày nghiệm thu:", job.get("ngay"), W)
    p = para(doc)
    add(p, "Khối lượng thực hiện: Từ " + ngay_dai(job.get("tu_ngay")) + " đến " + ngay_dai(job.get("den_ngay")))

    p = para(doc, before=6); add(p, "I. CÁC BÊN THAM GIA NGHIỆM THU", bold=True)
    ten_a = k.get("ten", "").upper()
    field(doc, "1. Đại diện Bên A (Bên giao thầu):", ten_a, W, bold_label=True)
    if k.get("mst") or not ten_a:
        field(doc, "Mã số thuế:", k.get("mst"), W)
    field(doc, "Địa chỉ:", k.get("dia_chi"), W)
    reps = k.get("dai_dien") or [{}, {}]
    for rep in reps:
        p = para(doc)
        add(p, "Ông/Bà: ")
        if rep.get("ten"):
            add(p, rep["ten"], bold=True)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(10.2))
            add(p, "\t")
        else:
            dots_to(p, 10.2)
        add(p, " Chức vụ: ")
        if rep.get("chuc_vu"):
            add(p, rep["chuc_vu"], bold=True)
        else:
            dots_to(p, W, right=True)

    p = para(doc); add(p, "2. Đại diện Bên B (Nhà thầu thi công): " + CO["ten"], bold=True)
    p = para(doc); add(p, "Mã số thuế: " + CO["mst"])
    p = para(doc); add(p, "Địa chỉ: " + CO["dia_chi"])
    p = para(doc); add(p, "Điện thoại: " + CO["dien_thoai"])
    p = para(doc)
    add(p, "Ông: "); add(p, CO["giam_doc"], bold=True)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(10.2))
    add(p, "\t Chức vụ: "); add(p, "Giám đốc", bold=True)

    p = para(doc, before=6); add(p, "II. CÁC BÊN THỐNG NHẤT NGHIỆM THU KHỐI LƯỢNG HOÀN THÀNH NHƯ SAU", bold=True)
    rows = job.get("hang_muc") or [{}] * 4
    widths = [1.2, 6.3, 1.6, 2.3, 2.3, 2.3]
    t = doc.add_table(rows=2 + len(rows) + 1, cols=6)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER

    def cell(r, c, text, bold=False, align=C):
        ce = t.cell(r, c)
        pp = first(ce, after=2)
        pp.alignment = align
        add(pp, text, bold=bold)

    for c, h in [(0, "STT"), (1, "HẠNG MỤC CÔNG VIỆC"), (2, "ĐVT"), (5, "GHI CHÚ")]:
        t.cell(0, c).merge(t.cell(1, c))
        cell(0, c, h, bold=True)
    t.cell(0, 3).merge(t.cell(0, 4))
    cell(0, 3, "KHỐI LƯỢNG", bold=True)
    cell(1, 3, "Theo hợp đồng", bold=True)
    cell(1, 4, "Thực tế thi công", bold=True)
    for i, h in enumerate(rows):
        r = 2 + i
        vals = [str(i + 1) if h else "", h.get("ten", ""), h.get("dvt", ""),
                h.get("kl_hd", ""), h.get("kl_tt", ""), h.get("ghi_chu", "")]
        for c, v in enumerate(vals):
            cell(r, c, v, align=L if c == 1 else C)
    last = 2 + len(rows)
    t.cell(last, 0).merge(t.cell(last, 5))
    pp = first(t.cell(last, 0), after=2)
    if job.get("so_tien"):
        txt = f"Tổng giá trị thanh toán: {tien(job['so_tien'])} ({bang_chu(job['so_tien'])})"
        if hd:
            txt += " – theo " + hoa_don_text(hd).replace("HĐ GTGT", "Hóa đơn GTGT")
        add(pp, txt, bold=True)
    else:
        add(pp, "Tổng giá trị thanh toán:", bold=True)
        dots_to(pp, W - 0.4, right=True)
    for row in t.rows:
        for c, w in enumerate(widths):
            row.cells[c].width = Cm(w)

    p = para(doc, before=8); add(p, "III. KẾT LUẬN", bold=True)
    for s in job.get("ket_luan") or KET_LUAN_MAC_DINH:
        p = para(doc); add(p, s)
    p = para(doc); add(p, "Biên bản được lập thành 02 bản có giá trị pháp lý như nhau, mỗi bên giữ 01 bản.")

    para(doc, after=0, before=2)
    t = layout_table(doc, [W / 2, W / 2])
    for ce, title in zip(t.rows[0].cells, ["ĐẠI DIỆN BÊN A", "ĐẠI DIỆN BÊN B"]):
        p = first(ce, after=0); p.alignment = C; add(p, title, bold=True)
        p = para(ce, C, after=0); add(p, "(Ký, ghi rõ họ tên, đóng dấu)", italic=True)
        p = para(ce, C, after=0, before=62)
        if title.endswith("B"):
            add(p, CO["giam_doc"], bold=True)
    doc.save(path)


# ---------------------------------------------------------------- phiếu thu / phiếu chi (A5 ngang)
PHIEU = {  # kind -> mẫu số, tên phiếu, người, lý do ..., cột ký thứ 3
    "thu": ("01", "PHIẾU THU", "người nộp tiền", "nộp", "NGƯỜI NỘP TIỀN"),
    "chi": ("02", "PHIẾU CHI", "người nhận tiền", "chi", "NGƯỜI NHẬN TIỀN"),
}


def build_phieu(path, job, kind="thu"):
    mau, ten_phieu, nguoi, ly_do_lab, ky = PHIEU[kind]
    W = 18.6  # 21 - 2 * 1.2
    doc = new_doc(21, 14.8, (0.8, 1.2, 0.6, 1.2), 12)
    k = job.get("khach" if kind == "thu" else "nguoi_nhan", {})
    pt = job.get("phieu_" + kind, {})
    hd = job.get("hoa_don")
    ck = job.get("chuyen_khoan")  # phiếu chi only: {"tk_nhan", "ngay", "ma_gd"}

    # Header: company (left) / form number (right)
    t = layout_table(doc, [11.6, 7.0])
    lc, rc = t.rows[0].cells
    p = first(lc); add(p, "Đơn vị: ", 10.5, bold=True)
    add(p, "CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI\nDỊCH VỤ HƯNG THÀNH PHÁT", 10.5, bold=True)
    for lab, val, after in [("Mã số thuế: ", CO["mst"], 1), ("Địa chỉ: ", CO["dia_chi"], 1),
                            ("Điện thoại: ", CO["dien_thoai"], 0)]:
        p = para(lc, after=after); add(p, lab, 10.5, bold=True); add(p, val, 10.5)
    p = first(rc); p.alignment = C; add(p, f"Mẫu số {mau} - TT", 11, bold=True)
    p = para(rc, C, after=0)
    add(p, "(Ban hành theo Thông tư số 133/2016/TT-BTC\nngày 26/8/2016 của Bộ Tài chính)", 9.5, italic=True)

    # Title + Quyển số / Số / Nợ / Có
    ngay = ngay_dai(pt.get("ngay"))
    ngay = ngay[0].upper() + ngay[1:]
    t = layout_table(doc, [12.6, 6.0])
    lc, rc = t.rows[0].cells
    p = first(lc); p.alignment = C; p.paragraph_format.space_before = Pt(8)
    add(p, ten_phieu, 17, bold=True)
    p = para(lc, C, after=0); add(p, ngay, 12, italic=True)
    p = first(rc); p.paragraph_format.space_before = Pt(8)
    for i, (lab, val) in enumerate([("Quyển số: ", pt.get("quyen")), ("Số: ", pt.get("so")),
                                    ("Nợ: ", pt.get("no")), ("Có: ", pt.get("co"))]):
        if i:
            p = para(rc, after=1)
        add(p, lab, 11.5)
        if val:
            add(p, val, 11.5, bold=True)
        dots_to(p, 5.9, 11.5, right=True)

    para(doc, after=2)

    # Body
    ten = k.get("ten", "")
    if ten and k.get("mst"):
        ten += f" (MST {k['mst']})"
    ly_do = job.get("noi_dung", "")
    if ly_do and hd:
        ly_do += " – " + hoa_don_text(hd)
    rows = [[(f"Họ và tên {nguoi}:", ten, W)], [("Địa chỉ:", k.get("dia_chi"), W)],
            [(f"Lý do {ly_do_lab}:", ly_do, W)]]
    if kind == "chi":
        if ck is None:  # blank form: tick by hand
            rows.append([("Hình thức:  ☐ Tiền mặt    ☐ Chuyển khoản    vào TK:", "", W)])
        else:
            rows.append([("Hình thức:", "Chuyển khoản", 0), ("    Vào TK:", ck.get("tk_nhan"), W)])
        c = ck or {}
        rows.append([("Ngày chuyển:", c.get("ngay"), 6.8), ("Mã giao dịch / số UNC:", c.get("ma_gd"), W)])
    for row in rows:  # each segment: label, bold value, dots up to stop (0 = none)
        p = para(doc, after=3)
        for lab, val, stop in row:
            add(p, lab)
            if val:
                add(p, " " + val, bold=True)
            if stop:
                dots_to(p, stop, right=stop == W)

    p = para(doc, after=3)
    add(p, "Số tiền:")
    if job.get("so_tien"):
        add(p, " " + tien(job["so_tien"]), bold=True)
    dots_to(p, 6.8)
    add(p, "(Viết bằng chữ):", italic=True)
    if job.get("so_tien"):
        add(p, " " + bang_chu(job["so_tien"]), bold=True, italic=True)
    dots_to(p, W, right=True)

    p = para(doc, after=3)
    add(p, "Kèm theo:")
    if hd:
        kem = (f"02 chứng từ gốc: HĐ GTGT số {hd['so']} + chứng từ chuyển khoản" if ck is not None
               else "01 chứng từ gốc: " + hoa_don_text(hd, short=True))
        add(p, " " + kem, bold=True)
    dots_to(p, W, right=True)

    # Date + signatures
    p = para(doc, R, after=2, before=4); add(p, ngay, 12, italic=True)
    t = layout_table(doc, [W / 3] * 3)
    for ce, (title, note) in zip(t.rows[0].cells, [("GIÁM ĐỐC", "(Ký, họ tên, đóng dấu)"),
                                                  ("NGƯỜI LẬP PHIẾU", "(Ký, họ tên)"),
                                                  (ky, "(Ký, họ tên)")]):
        p = first(ce); p.alignment = C; add(p, title, 11.5, bold=True)
        p = para(ce, C, after=0); add(p, note, 10.5, italic=True)
    para(doc, after=0, before=46 if kind == "thu" else 30)
    p = para(doc, after=0)
    add(p, "Đã nhận đủ số tiền (viết bằng chữ):")
    dots_to(p, W, right=True)
    doc.save(path)


# ---------------------------------------------------------------- PDF via Word
def to_pdf(paths):
    try:
        import win32com.client
    except ImportError:
        print("  (no pywin32 / Word: DOCX only)")
        return
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        for p in paths:
            pdf = p.with_suffix(".pdf")
            d = word.Documents.Open(str(p.resolve()))
            try:
                pages = d.ComputeStatistics(2)
                d.SaveAs(str(pdf.resolve()), 17)
                print(f"  {pdf.name}  ({pages} trang)")
            except Exception:
                print(f"  !! {pdf.name} is open in another program; close it and run again")
            finally:
                d.Close(False)
    finally:
        word.Quit()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    here = Path(__file__).resolve().parent
    if len(sys.argv) == 2 and sys.argv[1] == "--blank":
        out = here / "mau"
        out.mkdir(exist_ok=True)
        files = [out / "bien-ban-nghiem-thu-mau.docx", out / "phieu-thu-mau-01TT.docx",
                 out / "phieu-chi-mau-02TT.docx"]
        build_bien_ban(files[0], {})
        build_phieu(files[1], {})
        build_phieu(files[2], {}, "chi")
    elif len(sys.argv) == 2:
        jp = Path(sys.argv[1]).resolve()
        job = json.loads(jp.read_text(encoding="utf-8"))
        if "phieu_chi" in job:  # paying a supplier: phiếu chi only
            files = [jp.parent / "phieu-chi.docx"]
            build_phieu(files[0], job, "chi")
        else:
            files = [jp.parent / "bien-ban-nghiem-thu.docx", jp.parent / "phieu-thu.docx"]
            build_bien_ban(files[0], job)
            build_phieu(files[1], job)
    else:
        sys.exit(__doc__)
    for f in files:
        print(f"  {f.name}")
    to_pdf(files)


if __name__ == "__main__":
    main()

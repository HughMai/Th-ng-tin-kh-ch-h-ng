"""Một sheet Excel: giá lắp (KH) + giá giao đại lý (ĐL) cho mọi mục đang in trên catalog 4 trang.

Danh sách mục lấy thẳng từ htp/catalog/generate.py, giá lấy từ CRM pricing.py + htp/gia_them.py,
cùng luật với catalog (GIA_DUC, MOTOR_UC_KH thắng CRM). Ô thiếu giá để trống, tô vàng, để ghi tay.

    cd htp/bang-gia && PYTHONIOENCODING=utf-8 python gia_lap_giao.py
"""
import importlib.util
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("catalog_gen", HERE.parent / "catalog" / "generate.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)  # chỉ nạp dữ liệu, không sinh PDF (generate.py có __main__ guard)
P, G = C.P, C.G
OUT = HERE / "gia-lap-giao.xlsx"


def crm(product, cn, mau, tier):
    v = P.get_price(product, cn, mau, tier)
    return v * 1000 if v is not None else None


def build() -> list:
    """[(nhóm, [(sản phẩm, mẫu, ĐVT, KH, ĐL, ghi chú)])] — đúng thứ tự catalog."""
    duc = []
    for code, _pic, brand, _spec, name in C.DUC_MODELS:
        note = ""
        if name in G.GIA_DUC:
            kh, dl = G.GIA_DUC[name], crm("cua_cuon", C.DUC, name, "DL")
            note = "Giá lắp: Hughie 10/11/2026 (gia_them.py), CRM chưa có"
        else:
            kh, dl = crm("cua_cuon", C.DUC, name, "KH"), crm("cua_cuon", C.DUC, name, "DL")
        if code == "KV380R":
            note = "Giả định KV380R = \"KV 380\" trong CRM"
        duc.append((f"Nan nhôm Đức · {brand}", code, "đ/m²", kh, dl, note))

    phu_kien = [("Motor cửa cuốn", lbl.replace("Moto + rmoc ", "Motor "), "đ/bộ",
                 P.motor_cost(lbl, "KH"), P.motor_cost(lbl, "DL"), area)
                for lbl, _kg, area in C.MOTOR_TIERS]
    phu_kien.append(("Motor cửa cuốn", "Motor Úc", "đ/bộ", G.MOTOR_UC_KH,
                     P.motor_cost("Moto + rmoc Úc", "DL"),
                     "ĐL lấy từ CRM, đi với giá lắp cũ 4.500.000 — kiểm tra lại"))
    phu_kien += [("Bình tích điện", b, "đ/bộ", None, None,
                  "Catalog để trống. CRM có 1 dòng chung 2.200.000 / 2.000.000") for b in C.BINH]
    phu_kien += [("Khóa ngang", lbl, "đ/cái", P.accessory_cost(k, "KH"), P.accessory_cost(k, "DL"), "")
                 for lbl, k in [("Cửa cuốn tole", "Khóa ngang (tole)"), ("Cửa cuốn công nghệ Úc", "Khóa ngang (Úc)")]]

    tam = []
    for name, cn, _pic, _b in C.TAM_LIEN:
        for m in C.options("cua_cuon", cn):
            if m.startswith("DNC"):
                continue
            label = C.uc_label(m) if "Úc" in cn else C.zem(m)
            tam.append((name, label, "đ/m²", crm("cua_cuon", cn, m, "KH"), crm("cua_cuon", cn, m, "DL"), ""))
    for name, _pic, _b, variants in G.TOLE + G.SONG_NGANG:
        if name in C.BO_KHOI_CATALOG:
            continue
        for m, kh, dl in variants:
            if kh is not None:  # catalog chỉ in dòng có giá (song tròn chưa có giá → không in)
                tam.append((name, m, "đ/m²", kh, dl, "Giá lắp: gia_them.py (bảng DNC / Hughie 10/11)"))

    keo = [(f"Cửa kéo {loai.lower()}", f"Dày {C.zem(m)}", "đ/m²",
            crm("cua_keo", loai, m, "KH"), crm("cua_keo", loai, m, "DL"), "")
           for loai in ("Có lá", "Không lá") for m in C.options("cua_keo")]

    nhom = [(cn, m, "đ/m²", crm("nhom_kinh", cn, m, "KH"), crm("nhom_kinh", cn, m, "DL"), "")
            for cn, _pic, _note in C.NHOM for m in C.options("nhom_kinh", cn)]

    return [("Cửa cuốn nan nhôm công nghệ Đức", duc), ("Motor & phụ kiện cửa cuốn", phu_kien),
            ("Cửa cuốn tấm liền & song ngang", tam), ("Cửa kéo", keo), ("Cửa nhôm kính", nhom)]


def write(groups) -> int:
    wb = Workbook()
    ws = wb.active
    ws.title = "Giá lắp - giá giao"
    F = "Arial"
    navy, gold = "0A2540", "FBBF24"
    thin = Side(style="thin", color="BFC5CD")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    fill_in = PatternFill("solid", fgColor="FFFF00")
    money = "#,##0;-#,##0;-"

    ws["A1"] = "HƯNG THÀNH PHÁT — GIÁ LẮP (KHÁCH LẺ) & GIÁ GIAO ĐẠI LÝ"
    ws["A1"].font = Font(name=F, size=14, bold=True, color=navy)
    ws["A2"] = (f"Theo catalog 4 trang · lập {date.today():%d/%m/%Y} · giá chưa VAT · "
                "nguồn: CRM pricing.py + htp/gia_them.py")
    ws["A2"].font = Font(name=F, size=9, italic=True, color="555555")
    ws["A3"] = "Ô vàng = chưa có giá, ghi tay. Cột Chiết khấu ĐL tự tính khi đủ hai giá."
    ws["A3"].font = Font(name=F, size=9, bold=True)
    ws["A3"].fill = fill_in

    heads = ["STT", "Sản phẩm", "Mẫu / quy cách", "ĐVT", "Giá lắp (KH)", "Giá giao đại lý (ĐL)",
             "Chiết khấu ĐL", "Ghi chú"]
    hr = 5
    for col, h in enumerate(heads, 1):
        c = ws.cell(hr, col, h)
        c.font = Font(name=F, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=navy)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = box

    r, stt, blanks = hr + 1, 0, 0
    for title, rows in groups:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(heads))
        c = ws.cell(r, 1, title.upper())
        c.font = Font(name=F, size=10, bold=True, color=navy)
        c.fill = PatternFill("solid", fgColor=gold)
        r += 1
        for sp, mau, dvt, kh, dl, note in rows:
            stt += 1
            vals = [stt, sp, mau, dvt, kh, dl,
                    f'=IF(AND(ISNUMBER(E{r}),ISNUMBER(F{r}),E{r}>0),1-F{r}/E{r},"")', note]
            for col, v in enumerate(vals, 1):
                c = ws.cell(r, col, v)
                c.font = Font(name=F, size=10, color="0000FF" if col in (5, 6) else "000000")
                c.border = box
                c.alignment = Alignment(vertical="center", wrap_text=col == 8,
                                        horizontal="center" if col in (1, 4) else None)
            for col in (5, 6):
                c = ws.cell(r, col)
                c.number_format = money
                if c.value is None:
                    c.fill = fill_in
                    blanks += 1
            ws.cell(r, 7).number_format = "0.0%"
            ws.cell(r, 8).font = Font(name=F, size=8, color="555555")
            r += 1

    for col, w in zip("ABCDEFGH", [5, 34, 22, 7, 14, 16, 11, 44]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = ws.cell(hr + 1, 1)
    ws.print_title_rows = f"{hr}:{hr}"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(OUT)
    return stt, blanks


if __name__ == "__main__":
    n, blanks = write(build())
    print(f"{OUT.name}: {n} dòng, {blanks} ô trống cần ghi tay")

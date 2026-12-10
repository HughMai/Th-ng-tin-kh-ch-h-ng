"""Smoke test: Xuất Báo Giá (PDF) + "Giá chưa bao gồm thuế VAT." (Hughie, 08/12/2026).

1. The báo giá page offers Xuất Báo Giá (PDF) beside (Excel) in the same GET
   form, the "Kèm mã QR" tick riding along as qr=1. It opens /bao-gia/{id}/pdf:
   the báo giá on screen with the biên nhận's buttons under it, so on a phone
   Tải PDF opens the share sheet (Hughie, 10/12/2026: the straight download
   didn't work there).
2. /bao-gia/{id}/pdf?pdf=1 prints the xlsx's sections on the biên nhận's
   sheet — BẢNG BÁO GIÁ, Kính gửi / Số báo giá / Ngày lập / Hiệu lực, lời chào,
   the table + Cộng tiền hàng / VAT / Làm tròn / TỔNG CỘNG, bằng chữ, cam kết &
   điều khoản, Khách hàng + Người báo giá — named '<KHÁCH> - BAO GIA <số>.pdf'.
   ?qr=1 adds the VietQR for the 30% tạm ứng, as on the xlsx.
3. Every không-VAT document says "Giá chưa bao gồm thuế VAT." under the bằng
   chữ — báo giá xlsx + PDF, phiếu tính tiền of one đơn or of a khách's đơn —
   and a VAT one doesn't.

weasyprint needs pango (in the Docker image, not on Windows), so a stand-in
records the page the route hands it, and prints the real PDF where it can.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_bao_gia_pdf.py
"""
import base64
import io
import os
import sys
import tempfile
import types
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient
from openpyxl import load_workbook

import app
import baogia
import pricing
import store
import views

try:
    import weasyprint
    _real = weasyprint.HTML
except Exception:  # no pango here
    weasyprint, _real = types.ModuleType("weasyprint"), None
    sys.modules["weasyprint"] = weasyprint


class _Spy:
    """weasyprint.HTML that keeps the page it is handed."""
    page = ""

    def __init__(self, string, base_url):
        _Spy.page = string
        self.doc = _real(string=string, base_url=base_url) if _real else None

    def write_pdf(self):
        return self.doc.write_pdf() if self.doc else b"%PDF-stub"


weasyprint.HTML = _Spy
client = TestClient(app.app)
BANK = app.COMPANY


def money_row(label: str, amount: int) -> str:
    """A summary row closing the document table (views._doc_table, with a hình minh họa)."""
    return f'<th colspan="9">{label}</th><td class="num">{views.fmt_vnd(amount)}</td>'


def pdf_page(url: str) -> str:
    r = client.get(url)
    assert r.status_code == 200 and r.content.startswith(b"%PDF"), (url, r.status_code)
    assert r.headers["content-type"] == "application/pdf"
    return _Spy.page


def xlsx_text(url: str) -> str:
    wb = load_workbook(io.BytesIO(client.get(url).content))
    return " ".join(str(c.value) for row in wb.active.iter_rows() for c in row if c.value)


def add_door(qid: int) -> None:
    r = client.post(f"/bao-gia/{qid}/hang-muc/moi",
                    data={"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức",
                          "mau": "KV 380", "ngang": "2630", "cao": "3500"},
                    follow_redirects=False)
    assert r.status_code == 303, r.text


r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"
cid = store.create_customer("Chị Lan", "0901 234 567", "KH", "gioi_thieu", "12 Trần Phú")
qid = store.create_quote_header(cid, accessories="Bình Tích Điện x1, Hệ thống tự dừng x1 =600000")
add_door(qid)
store.set_quote_vat(qid, False)
q = store.get_quote(qid)
so = store.bao_gia_so(qid, q["sent_date"])
tong = q["value_vnd"]
phone = store.get_customer(cid)["phone"]

# ---- 1. PDF button beside Excel, same form ------------------------------------------
page = client.get(f"/bao-gia/{qid}").text
excel = f'formaction="/bao-gia/{qid}/xuat">Xuất Báo Giá (Excel)</button>'
pdf = f'<button class="btn copy" formaction="/bao-gia/{qid}/pdf">Xuất Báo Giá (PDF)</button>'
assert excel in page and pdf in page, "both export buttons on the báo giá"
assert page.index(excel) < page.index(pdf) < page.index("</form>", page.index(pdf)), "PDF after Excel, in the QR form"
r = client.get(f"/bao-gia/{qid}/pdf")
assert r.status_code == 200 and r.headers["content-type"].startswith("text/html"), r.status_code
actions = ('<div class="row no-print mt-3">\n  <a class="btn done" href="?qr=1">Thêm mã QR chuyển khoản</a>\n</div>\n'
           '<div class="row no-print">\n  <a class="btn copy" href="?pdf=1" download data-share-pdf>Tải PDF báo giá</a>\n'
           f'  <a class="btn done" href="/bao-gia/{qid}">← Về báo giá</a>\n</div>')
assert "BẢNG BÁO GIÁ" in r.text and actions in r.text, "the báo giá on screen, the biên nhận's buttons under it"
r = client.get(f"/bao-gia/{qid}/pdf?qr=1")
assert ('href="?qr=1&amp;pdf=1" download data-share-pdf>Tải PDF báo giá</a>' in r.text
        and "Bỏ mã QR chuyển khoản" in r.text), "the QR tick carries to the page and its PDF"
print("1. Xuất Báo Giá (PDF) beside (Excel), in the Kèm mã QR form; it opens the báo giá with "
      "Thêm mã QR / Tải PDF (share sheet on a phone) / ← Về báo giá OK")

# ---- 2. the báo giá as a PDF, không VAT --------------------------------------------
r = client.get(f"/bao-gia/{qid}/pdf?pdf=1")
assert r.headers["content-disposition"] == f'attachment; filename="CHI LAN - BAO GIA {so}.pdf"', \
    r.headers["content-disposition"]
html = pdf_page(f"/bao-gia/{qid}/pdf?pdf=1")
for needle in ("BẢNG BÁO GIÁ", "<b>Kính gửi:</b> CHỊ LAN", "<b>Địa chỉ:</b> 12 Trần Phú",
               f"<b>Điện thoại:</b> {phone}", f"<b>Số báo giá:</b> {so}",
               f"<b>Ngày lập:</b> {views.fmt_date(store.today_vn())}",
               f"<b>Hiệu lực:</b> {baogia._HIEU_LUC}", baogia._LOI_CHAO, "I. HẠNG MỤC CỬA",
               '<td class="c">2630</td><td class="c">3500</td>', "II. PHỤ KIỆN", "Bình Tích Điện",
               money_row("Cộng tiền hàng:", tong), money_row("TỔNG CỘNG:", tong),
               f"(Bằng chữ: {baogia.doc_so_tien(tong)})", "CAM KẾT &amp; ĐIỀU KHOẢN",
               *(text for _, text in baogia._DIEU_KHOAN), "KHÁCH HÀNG", "NGƯỜI BÁO GIÁ",
               f'{BANK["signer"]}</div></div>', '"static/logo-htp-door.webp"'):
    assert needle in html, f"báo giá PDF missing {needle!r}"
assert html.count(baogia.CHUA_VAT) == 1 and "Thuế VAT" not in html, "không VAT: the note, no tax row"
for needle in ("Mã QR chuyển khoản", "THÔNG TIN CHUYỂN KHOẢN", "CÒN LẠI", "Làm tròn"):
    assert needle not in html, f"báo giá PDF must not carry {needle!r}"
print(f"2. ?pdf=1: the xlsx's sections + the không-VAT note, '<KHÁCH> - BAO GIA <số>.pdf' "
      f"({'real PDF' if _real else 'PDF stubbed, no pango'}) OK")

# ---- 3. ?qr=1: VietQR for the 30% tạm ứng + its typed twin --------------------------
html = pdf_page(f"/bao-gia/{qid}/pdf?qr=1&pdf=1")
tam_ung = round(tong * 0.30)
memo = f"{so.replace('-', '')} 0901234567"
png = baogia._qr_png(baogia.vietqr_payload(BANK["bank_bin"], BANK["bank_account"], tam_ung, memo))
for needle in ("THÔNG TIN CHUYỂN KHOẢN", BANK["bank_account"], f"<b>Tạm ứng 30%:</b> {views.fmt_vnd(tam_ung)}",
               f"<b>Nội dung CK:</b> {memo}", base64.b64encode(png.getvalue()).decode()):
    assert needle in html, f"báo giá PDF ?qr=1 missing {needle[:60]!r}"
print("3. ?qr=1: VietQR + chuyển khoản for Tạm ứng 30% OK")

# ---- 4. VAT + làm tròn: tax and làm tròn rows, no note ------------------------------
store.set_quote_vat(qid, True)
store.set_quote_lam_tron(qid, "len:1000000")
vat, lam, tong_tien = pricing.tong_tien(tong, True, "len:1000000")
assert vat and lam, "the test numbers must exercise both rows"
html = pdf_page(f"/bao-gia/{qid}/pdf?pdf=1")
for needle in (money_row("Thuế VAT (10%):", vat), money_row("Làm tròn:", lam),
               money_row("TỔNG CỘNG:", tong_tien), f"(Bằng chữ: {baogia.doc_so_tien(tong_tien)})"):
    assert needle in html, f"VAT báo giá PDF missing {needle!r}"
assert baogia.CHUA_VAT not in html
print("4. VAT: Thuế VAT + Làm tròn rows, no không-VAT note OK")

# ---- 5. báo giá xlsx: the note only without VAT -------------------------------------
assert baogia.CHUA_VAT not in xlsx_text(f"/bao-gia/{qid}/xuat")
store.set_quote_vat(qid, False)
assert xlsx_text(f"/bao-gia/{qid}/xuat").count(baogia.CHUA_VAT) == 1
print("5. xlsx: 'Giá chưa bao gồm thuế VAT.' only without VAT OK")

# ---- 6. phiếu tính tiền of one đơn ----------------------------------------------------
oid = store.create_order_from_quote(qid)
assert client.get(f"/don-hang/{oid}/hoa-don").text.count(baogia.CHUA_VAT) == 1
store.set_order_vat(oid, True)
assert baogia.CHUA_VAT not in client.get(f"/don-hang/{oid}/hoa-don").text
print("6. phiếu tính tiền: the note only without VAT OK")

# ---- 7. phiếu tính tiền of a khách's đơn: once at the foot, or per đơn when mixed ----
qid2 = store.create_quote_header(cid)
add_door(qid2)
store.set_quote_vat(qid2, False)
oid2 = store.create_order_from_quote(qid2)
url = f"/khach/{cid}/hoa-don?chon=1&don={oid}&don={oid2}"
html = client.get(url).text  # đơn 1 VAT, đơn 2 không
assert html.count(baogia.CHUA_VAT) == 1 and html.index(baogia.CHUA_VAT) < html.index("TỔNG CỘNG (2 đơn)"), \
    "mixed: under the không-VAT đơn's table"
store.set_order_vat(oid, False)
html = client.get(url).text
assert html.count(baogia.CHUA_VAT) == 1 and html.index(baogia.CHUA_VAT) > html.index("Bằng chữ"), \
    "all không VAT: once under the bằng chữ"
store.set_order_vat(oid, True)
store.set_order_vat(oid2, True)
assert baogia.CHUA_VAT not in client.get(url).text
print("7. khách phiếu: note per không-VAT đơn when mixed, once when all, none with VAT OK")

# ---- 8. phụ kiện only prints (no Hình minh họa); nothing -> 400, unknown -> 404 -------
pk_only = store.create_quote_header(cid, accessories="Bình Tích Điện x1")
html = pdf_page(f"/bao-gia/{pk_only}/pdf?pdf=1")
assert "I. PHỤ KIỆN" in html and "Hình minh họa" not in html, "phụ-kiện-only báo giá"
empty = store.create_quote_header(cid)
assert client.get(f"/bao-gia/{empty}/pdf?pdf=1").status_code == 400
assert client.get("/bao-gia/99999/pdf?pdf=1").status_code == 404
print("8. phụ kiện only prints; empty báo giá 400, unknown 404 OK")

print("\nAll báo giá PDF smoke tests passed.")

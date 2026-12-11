"""Smoke test: biên nhận — the family's paper receipt book, printed.

Paper-book header (logo, CÔNG TY TNHH SX - TM - DV, BẢO HÀNH 01 NĂM) with the
current hotline; Số is the báo giá number and Ngày nhận the báo giá's date,
either side of chốt; Ngày giao prints blank to fill in by hand; Đặt trước /
Còn lại come from the cọc on record and stay empty boxes until there is one;
the signer signs Người viết biên nhận. After chốt the báo giá route hands
over to the đơn hàng — the live record. No VietQR or thông tin chuyển khoản on
biên nhận, hóa đơn or báo giá unless asked for: ?qr=1 (the "Kèm mã QR chuyển
khoản" tick / "Thêm mã QR" button) adds them, and the printed QR decodes back
to the VietQR payload.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_bien_nhan.py
"""
import base64
import io
import os
import re
import tempfile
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
import doc_draw
import pricing
import store
import views

client = TestClient(app.app)


def money_row(label: str, amount: int) -> str:
    """A summary row closing the document table (views._doc_table)."""
    return f'<th colspan="9">{label}</th><td class="num">{views.fmt_vnd(amount)}</td>'


def scan(png: bytes) -> str | None:
    """What a phone camera reads off the QR; None without OpenCV (not a dependency)."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return None
    return cv2.QRCodeDetector().detectAndDecode(
        cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR))[0]


def page_qr(html: str) -> bytes:
    m = re.search(r'alt="Mã QR chuyển khoản"[^>]*src="data:image/png;base64,([^"]+)"', html)
    assert m, "no VietQR image on the page"
    return base64.b64decode(m.group(1))


BANK = app.COMPANY
# ---- VietQR payload: NAPAS CRC vector, fields in place ---------------------------
assert baogia._crc16("123456789") == "29B1", "CRC-16/CCITT-FALSE test vector"
_p = baogia.vietqr_payload("970436", "1026903004", 5_040_000, "BG20260001 0901234567")
assert _p.startswith("000201010212") and "0006970436" in _p and "01101026903004" in _p
assert "54075040000" in _p and "0821BG20260001 0901234567" in _p and _p[-4:] == baogia._crc16(_p[:-4])
assert baogia.ck_memo("BG-2026-0042", "0901 234 567 / 0912 345 678") == "BG20260042 09012345670912"
print("0. VietQR payload + CRC vector + memo capped at 25 chars OK")

# ---- family session required: it carries prices and the khách's address --------
r = client.get("/bao-gia/1/bien-nhan", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/login", r.status_code
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"
print("1. biên nhận needs the family session OK")

cid = store.create_customer("Anh Biên Nhận", "0901 234 567", "KH", "gioi_thieu", "12 Trần Phú")
qid = store.create_quote_header(cid, accessories="Bình Tích Điện x1, Hệ thống tự dừng x1 =600000")
r = client.post(f"/bao-gia/{qid}/hang-muc/moi",
                data={"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức",
                      "mau": "KV 380", "ngang": "2630", "cao": "3500", "ghi_chu": "Màu xanh"},
                follow_redirects=False)
assert r.status_code == 303, r.text
q = store.get_quote(qid)
so = store.bao_gia_so(qid, q["sent_date"])
phone = store.get_customer(cid)["phone"]

# ---- the paper layout, filled from the báo giá ----------------------------------
html = client.get(f"/bao-gia/{qid}/bien-nhan").text
for needle in ("BIÊN NHẬN", "ANH BIÊN NHẬN", "12 Trần Phú", phone, so,
               "Hình minh họa", "Kích thước (mm)", "(10)", "I. HẠNG MỤC CỬA",
               '<td class="c">2630</td><td class="c">3500</td>', "Màu xanh",
               'aria-label="Hình minh họa: Cửa cuốn"', "II. PHỤ KIỆN",
               "Bình Tích Điện", "Hệ thống tự dừng", "TỔNG CỘNG", "Bằng chữ",
               "NGƯỜI ĐẶT", "NGƯỜI VIẾT BIÊN NHẬN", 'href="?pdf=1" download'):
    assert needle in html, f"biên nhận missing {needle!r}"
assert f"<b>Ngày nhận:</b> {views.fmt_date(q['sent_date'])}" in html, "Ngày nhận = ngày báo giá"
assert '<b>Ngày giao:</b> <span class="bn-fill"></span>' in html, "Ngày giao is filled in by hand"
assert views.fmt_vnd(q["value_vnd"]) in html
print("2. biên nhận carries the báo giá's khách, hạng mục, phụ kiện and dates OK")

# ---- paper-book header: logo, company block, current hotline --------------------
for needle in ('src="/static/logo-htp-door.webp"', "CÔNG TY TNHH SX - TM - DV", "HƯNG THÀNH PHÁT",
               "Chuyên sản xuất và Cung cấp Linh kiện:", "Cửa cuốn, cửa kéo Đài Loan, cửa nhôm kính",
               "BẢO HÀNH 01 NĂM", "Hotline: 0963 021 639 | 0913 574 077", app.COMPANY["address"]):
    assert needle in html, f"biên nhận header missing {needle!r}"
r = client.get("/static/logo-htp-door.webp")
assert r.status_code == 200 and r.headers["content-type"] == "image/webp", "logo must be served"
print("3. logo + paper-book header + hotline OK")

# ---- không VAT: says so in writing and prints no tax row -------------------------
assert "Giá chưa bao gồm thuế VAT" in html and "Thuế VAT (10%)" not in html
# ---- no cọc yet: Đặt trước 0đ, Còn lại the whole amount — always filled in --------
assert money_row("Đặt trước:", 0) in html
assert money_row("CÒN LẠI:", q["value_vnd"]) in html
# ...and no QR / chuyển khoản block
_NO_PAY = ("Mã QR chuyển khoản", "THÔNG TIN CHUYỂN KHOẢN", "Nội dung CK", "1026903004")
for needle in _NO_PAY:
    assert needle not in html, f"biên nhận must not carry {needle!r}"
assert 'href="?qr=1">Thêm mã QR chuyển khoản' in html, "the QR is offered, off by default"
print("4. không VAT note, Đặt trước 0đ / Còn lại filled, no QR / chuyển khoản OK")

# ---- ?qr=1: VietQR + thông tin chuyển khoản for Còn lại; the PDF keeps it ----------
memo = f"{so.replace('-', '')} 0901234567"
qr_html = client.get(f"/bao-gia/{qid}/bien-nhan?qr=1").text
for needle in ("THÔNG TIN CHUYỂN KHOẢN", BANK["bank_account"], BANK["bank_holder"].upper(),
               f"<b>Số tiền:</b> {views.fmt_vnd(q['value_vnd'])}", f"<b>Nội dung CK:</b> {memo}",
               'href="?qr=1&amp;pdf=1" download', 'href="?qr=0">Bỏ mã QR chuyển khoản'):
    assert needle in qr_html, f"biên nhận ?qr=1 missing {needle!r}"
want = baogia.vietqr_payload(BANK["bank_bin"], BANK["bank_account"], q["value_vnd"], memo)
read = scan(page_qr(qr_html))
assert read in (None, want), f"printed QR reads {read!r}"
print(f"4b. ?qr=1: VietQR for Còn lại + chuyển khoản, PDF keeps it "
      f"({'QR decoded' if read else 'decode SKIPPED, no OpenCV'}) OK")

# ---- the signer signs Người viết biên nhận ------------------------------------------
assert f'{app.COMPANY["signer"]}</div></div>' in html, "signer's name under Người viết biên nhận"
if baogia._signature_png(app.COMPANY.get("signature") or ""):
    assert 'class="inv-sign-img"' in html, "signature image above the name"
print("5. Người viết biên nhận carries the signature + name OK")

# ---- cọc recorded on the báo giá -------------------------------------------------
client.post(f"/bao-gia/{qid}/dat-coc", data={"deposit": "4.000.000"}, follow_redirects=False)
html = client.get(f"/bao-gia/{qid}/bien-nhan").text
assert money_row("Đặt trước:", 4_000_000) in html
con_lai = q["value_vnd"] - 4_000_000
assert money_row("CÒN LẠI:", con_lai) in html
print("6. cọc fills Đặt trước / Còn lại OK")

# ---- VAT ticked: tax row in, and Còn lại counts it --------------------------------
client.post(f"/bao-gia/{qid}/vat", data={"apply_vat": "1"}, follow_redirects=False)
html = client.get(f"/bao-gia/{qid}/bien-nhan").text
tong_tien = q["value_vnd"] + pricing.vat_amount(q["value_vnd"], True)
assert "Thuế VAT (10%)" in html and "Giá chưa bao gồm thuế VAT" not in html
assert money_row("CÒN LẠI:", tong_tien - 4_000_000) in html
quote_page = client.get(f"/bao-gia/{qid}").text
for needle in (f'formaction="/bao-gia/{qid}/bien-nhan"', f'formaction="/bao-gia/{qid}/xuat"',
               '<input type="checkbox" name="qr" value="1">Kèm mã QR chuyển khoản'):
    assert needle in quote_page, f"báo giá page missing {needle!r}"
print("7. VAT row + VAT-inclusive Còn lại, buttons + QR tick on the báo giá OK")

# ---- báo giá Excel: same header, no QR / chuyển khoản ------------------------------
wb = load_workbook(io.BytesIO(client.get(f"/bao-gia/{qid}/xuat").content))
cells = " ".join(str(c.value) for row in wb.active.iter_rows() for c in row if c.value)
for needle in ("THÔNG TIN CHUYỂN KHOẢN", "Nội dung CK", "1026903004", "Quét mã"):
    assert needle not in cells, f"báo giá must not carry {needle!r}"
assert "Hotline: 0963 021 639 | 0913 574 077" in cells, "báo giá must show the current hotline"
for line in baogia.PAPER_HEADER:
    assert line in cells, f"báo giá header missing {line!r}"
has_sig = bool(baogia._signature_png(app.COMPANY.get("signature") or ""))
drawings = sum(1 for i in store.quote_items_for(qid) if doc_draw.spec_for(i))
assert drawings == 1, "the cửa cuốn line gets its hình minh họa"
assert len(wb.active._images) == 1 + has_sig + drawings, \
    "báo giá carries the logo (+ signature) + one drawing per cửa, no VietQR"

# ---- báo giá Excel with the QR tick: VietQR for what the cọc left + its typed twin -----
# (with no cọc yet it asks for the 30% tạm ứng: tests_smoke_ngay_thanh_toan.py)
wb = load_workbook(io.BytesIO(client.get(f"/bao-gia/{qid}/xuat?qr=1").content))
cells = " ".join(str(c.value) for row in wb.active.iter_rows() for c in row if c.value)
con_lai = tong_tien - 4_000_000
for needle in ("THÔNG TIN CHUYỂN KHOẢN", BANK["bank_account"], BANK["bank_holder"].upper(),
               f"Còn lại: {views.fmt_vnd(con_lai)}", f"Nội dung CK: {memo}", "Quét mã thanh toán"):
    assert needle in cells, f"báo giá ?qr=1 missing {needle!r}"
assert "Tạm ứng" not in cells, "the cọc is in: no 30% tạm ứng asked again"
assert len(wb.active._images) == 2 + has_sig + drawings, "+ the VietQR"
want = baogia.vietqr_payload(BANK["bank_bin"], BANK["bank_account"], con_lai, memo)
reads = [scan(img._data()) for img in wb.active._images]
assert reads[0] is None or want in reads, f"no image in the báo giá scans as the VietQR: {reads}"
print("7b. báo giá ?qr=1 after a cọc: VietQR for Còn lại + thông tin chuyển khoản in cells OK")

# ---- chốt: the báo giá hands over to the đơn hàng, same Số and Ngày nhận ---------
oid = store.create_order_from_quote(qid)
r = client.get(f"/bao-gia/{qid}/bien-nhan", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}/bien-nhan"
store.add_order_payment(oid, "thanh_toan", 1_000_000)  # paid more after chốt
html = client.get(f"/don-hang/{oid}/bien-nhan").text
assert so in html and f"<b>Ngày nhận:</b> {views.fmt_date(q['sent_date'])}" in html
d = views.fmt_date(store.today_vn())  # the báo giá's cọc came over at chốt, today
assert money_row(f'Đặt trước <span class="doc-pay">(cọc 4.000.000đ ngày {d}; 1.000.000đ ngày {d})</span>:',
                 5_000_000) in html, "cọc + later payments, each dated"
assert money_row("CÒN LẠI:", tong_tien - 5_000_000) in html
assert f'href="/don-hang/{oid}/bien-nhan"' in client.get(f"/don-hang/{oid}").text
hoa_don = client.get(f"/don-hang/{oid}/hoa-don").text
for needle in _NO_PAY:
    assert needle not in hoa_don, f"hóa đơn must not carry {needle!r}"
assert "Hotline: 0963 021 639 | 0913 574 077" in hoa_don, "hóa đơn must show the current hotline"
for needle in ('src="/static/logo-htp-door.webp"', *baogia.PAPER_HEADER, "KHÁCH HÀNG",
               "NGƯỜI LẬP PHIẾU", 'class="inv-tbl doc"', 'class="dw"'):
    assert needle in hoa_don, f"hóa đơn must carry the biên nhận design: {needle!r}"
print("8. after chốt: Số / Ngày nhận kept, every payment counted; "
      "hotline on báo giá and hóa đơn, no chuyển khoản OK")

# ---- paid in full: Còn lại 0đ ----------------------------------------------------------
store.add_order_payment(oid, "thanh_toan", tong_tien - 5_000_000)
html = client.get(f"/don-hang/{oid}/bien-nhan").text
assert money_row("CÒN LẠI:", 0) in html
qr_html = client.get(f"/bao-gia/{qid}/bien-nhan?qr=1", follow_redirects=False)
assert qr_html.headers["location"] == f"/don-hang/{oid}/bien-nhan?qr=1", "chốt hand-over keeps ?qr=1"
qr_html = client.get(f"/don-hang/{oid}/bien-nhan?qr=1").text
assert "Đã thanh toán đủ" in qr_html and 'alt="Mã QR chuyển khoản"' not in qr_html
print("9. paid in full: Còn lại 0đ; with ?qr=1 'Đã thanh toán đủ', no QR OK")

# ---- nothing to print -> 400 like the Excel export; unknown ids -> 404 -----------
empty = store.create_quote_header(cid)
assert client.get(f"/bao-gia/{empty}/bien-nhan").status_code == 400
assert client.get("/bao-gia/99999/bien-nhan").status_code == 404
assert client.get("/don-hang/99999/bien-nhan").status_code == 404
print("10. empty báo giá 400, unknown ids 404 OK")

# ---- ?pdf=1 downloads the same page as a PDF named '<KHÁCH> - <mã>.pdf' ----------
try:
    import weasyprint  # noqa: F401 — needs pango: present in the Docker image, not on Windows
except Exception:
    print("11. PDF download SKIPPED (weasyprint/pango not installed here)")
else:
    # The chốt báo giá's route hands over to the đơn hàng and must keep ?pdf=1.
    for url in (f"/bao-gia/{qid}/bien-nhan?pdf=1", f"/don-hang/{oid}/hoa-don?pdf=1",
                f"/don-hang/{oid}/hoa-don?qr=1&pdf=1"):
        r = client.get(url)
        assert r.status_code == 200 and r.content.startswith(b"%PDF"), (url, r.status_code)
        assert r.headers["content-type"] == "application/pdf"
        assert r.headers["content-disposition"] == f'attachment; filename="ANH BIEN NHAN - DH{oid}.pdf"', \
            r.headers["content-disposition"]
    print("11. PDF download with khách + mã filename OK")

print("\nAll biên nhận smoke tests passed.")

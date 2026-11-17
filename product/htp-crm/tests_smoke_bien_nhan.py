"""Smoke test: biên nhận — the family's paper receipt book, printed.

Paper-book header (logo, CÔNG TY TNHH SX - TM - DV, BẢO HÀNH 01 NĂM) with the
current hotline; Số is the báo giá number and Ngày nhận the báo giá's date,
either side of chốt; Ngày giao prints blank to fill in by hand; Đặt trước /
Còn lại come from the cọc on record and stay empty boxes until there is one;
the VietQR asks for what's still owed, and the signer signs Người viết biên
nhận. After chốt the báo giá route hands over to the đơn hàng — the live
record. The shop's chuyển khoản account is the same on biên nhận, hóa đơn and
báo giá.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_bien_nhan.py
"""
import io
import os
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
import pricing
import store
import views

client = TestClient(app.app)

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
               "I. HẠNG MỤC CỬA", "2.63 x 3.5", "Màu xanh", "II. PHỤ KIỆN",
               "Bình Tích Điện", "Hệ thống tự dừng", "TỔNG CỘNG", "Bằng chữ",
               "NGƯỜI ĐẶT", "NGƯỜI VIẾT BIÊN NHẬN", "window.print()"):
    assert needle in html, f"biên nhận missing {needle!r}"
assert f"<b>Ngày nhận:</b> {views.fmt_date(q['sent_date'])}" in html, "Ngày nhận = ngày báo giá"
assert '<b>Ngày giao:</b> <span class="bn-fill"></span>' in html, "Ngày giao is filled in by hand"
assert views.fmt_vnd(q["value_vnd"]) in html
print("2. biên nhận carries the báo giá's khách, hạng mục, phụ kiện and dates OK")

# ---- paper-book header: logo, company block, current hotline --------------------
for needle in ('src="/static/logo-htp-door.webp"', "CÔNG TY TNHH SX - TM - DV", "HƯNG THÀNH PHÁT",
               "Chuyên sản xuất và Cung cấp Linh kiện:", "Cửa Cuốn - Cửa Kéo Đài Loan",
               "BẢO HÀNH 01 NĂM", "Hotline: 0963 021 639 | 0913 574 077", app.COMPANY["address"]):
    assert needle in html, f"biên nhận header missing {needle!r}"
r = client.get("/static/logo-htp-door.webp")
assert r.status_code == 200 and r.headers["content-type"] == "image/webp", "logo must be served"
print("3. logo + paper-book header + hotline OK")

# ---- không VAT: says so in writing and prints no tax row -------------------------
assert "Giá chưa bao gồm thuế VAT" in html and "Thuế VAT (10%)" not in html
# ---- no cọc yet: Đặt trước 0đ, Còn lại the whole amount — always filled in --------
assert f"<th>Đặt trước:</th><td>{views.fmt_vnd(0)}</td>" in html
assert f"<th>CÒN LẠI:</th><td>{views.fmt_vnd(q['value_vnd'])}</td>" in html
# ...and the QR asks for the whole amount
memo = f"{so.replace('-', '')} {phone}"
for needle in ('alt="Mã QR chuyển khoản"', "THÔNG TIN CHUYỂN KHOẢN", "1026903004",
               "MAI TRUNG HIẾU", f"<b>Số tiền:</b> {views.fmt_vnd(q['value_vnd'])}", memo):
    assert needle in html, f"chuyển khoản block missing {needle!r}"
print("4. không VAT note, Đặt trước 0đ / Còn lại filled, QR for the full amount OK")

# ---- the signer signs Người viết biên nhận ------------------------------------------
assert f'{app.COMPANY["signer"]}</div></div>' in html, "signer's name under Người viết biên nhận"
if baogia._signature_png(app.COMPANY.get("signature") or ""):
    assert 'class="inv-sign-img"' in html, "signature image above the name"
print("5. Người viết biên nhận carries the signature + name OK")

# ---- cọc recorded on the báo giá -------------------------------------------------
client.post(f"/bao-gia/{qid}/dat-coc", data={"deposit": "4.000.000"}, follow_redirects=False)
html = client.get(f"/bao-gia/{qid}/bien-nhan").text
assert f"<th>Đặt trước:</th><td>{views.fmt_vnd(4_000_000)}</td>" in html
con_lai = q["value_vnd"] - 4_000_000
assert f"<th>CÒN LẠI:</th><td>{views.fmt_vnd(con_lai)}</td>" in html
assert f"<b>Còn lại:</b> {views.fmt_vnd(con_lai)}" in html, "QR asks for what's left"
print("6. cọc fills Đặt trước / Còn lại, QR asks for the rest OK")

# ---- VAT ticked: tax row in, and Còn lại counts it --------------------------------
client.post(f"/bao-gia/{qid}/vat", data={"apply_vat": "1"}, follow_redirects=False)
html = client.get(f"/bao-gia/{qid}/bien-nhan").text
tong_tien = q["value_vnd"] + pricing.vat_amount(q["value_vnd"], True)
assert "Thuế VAT (10%)" in html and "Giá chưa bao gồm thuế VAT" not in html
assert f"<th>CÒN LẠI:</th><td>{views.fmt_vnd(tong_tien - 4_000_000)}</td>" in html
assert f'href="/bao-gia/{qid}/bien-nhan"' in client.get(f"/bao-gia/{qid}").text
print("7. VAT row + VAT-inclusive Còn lại, button on the báo giá OK")

# ---- the same account on the báo giá Excel and the hóa đơn -------------------------
wb = load_workbook(io.BytesIO(client.get(f"/bao-gia/{qid}/xuat").content))
cells = " ".join(str(c.value) for row in wb.active.iter_rows() for c in row if c.value)
assert "1026903004" in cells and "MAI TRUNG HIẾU" in cells, "báo giá must show the new account"
assert "Hotline: 0963 021 639 | 0913 574 077" in cells, "báo giá must show the current hotline"
for line in baogia.PAPER_HEADER:
    assert line in cells, f"báo giá header missing {line!r}"
has_sig = bool(baogia._signature_png(app.COMPANY.get("signature") or ""))
assert len(wb.active._images) == 2 + has_sig, "báo giá carries the logo + VietQR (+ signature)"

# ---- chốt: the báo giá hands over to the đơn hàng, same Số and Ngày nhận ---------
oid = store.create_order_from_quote(qid)
r = client.get(f"/bao-gia/{qid}/bien-nhan", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}/bien-nhan"
store.add_order_payment(oid, "thanh_toan", 1_000_000)  # paid more after chốt
html = client.get(f"/don-hang/{oid}/bien-nhan").text
assert so in html and f"<b>Ngày nhận:</b> {views.fmt_date(q['sent_date'])}" in html
assert f"<th>Đặt trước:</th><td>{views.fmt_vnd(5_000_000)}</td>" in html, "cọc + later payments"
assert f"<th>CÒN LẠI:</th><td>{views.fmt_vnd(tong_tien - 5_000_000)}</td>" in html
assert f'href="/don-hang/{oid}/bien-nhan"' in client.get(f"/don-hang/{oid}").text
hoa_don = client.get(f"/don-hang/{oid}/hoa-don").text
assert "1026903004" in hoa_don and "MAI TRUNG HIẾU" in hoa_don, "hóa đơn must show the new account"
assert "Hotline: 0963 021 639 | 0913 574 077" in hoa_don, "hóa đơn must show the current hotline"
for needle in ('src="/static/logo-htp-door.webp"', *baogia.PAPER_HEADER, "KHÁCH HÀNG",
               "NGƯỜI LẬP HÓA ĐƠN", 'class="bn-money"'):
    assert needle in hoa_don, f"hóa đơn must carry the biên nhận design: {needle!r}"
print("8. after chốt: Số / Ngày nhận kept, every payment counted; "
      "account + hotline on báo giá and hóa đơn OK")

# ---- paid in full: no QR, the block says so -----------------------------------------
store.add_order_payment(oid, "thanh_toan", tong_tien - 5_000_000)
html = client.get(f"/don-hang/{oid}/bien-nhan").text
assert 'alt="Mã QR chuyển khoản"' not in html and "Đã thanh toán đủ" in html
assert f"<th>CÒN LẠI:</th><td>{views.fmt_vnd(0)}</td>" in html
print("9. paid in full drops the QR OK")

# ---- nothing to print -> 400 like the Excel export; unknown ids -> 404 -----------
empty = store.create_quote_header(cid)
assert client.get(f"/bao-gia/{empty}/bien-nhan").status_code == 400
assert client.get("/bao-gia/99999/bien-nhan").status_code == 404
assert client.get("/don-hang/99999/bien-nhan").status_code == 404
print("10. empty báo giá 400, unknown ids 404 OK")

print("\nAll biên nhận smoke tests passed.")

"""Smoke test: the hóa đơn mirrors the báo giá xlsx layout.

One 10-column table (the nhôm kính template): door lines carry their drawing,
Rộng / Cao (mm), SL, Tổng diện tích, Đơn giá (đ/m²), Thành tiền; phụ kiện
follow under their own group row; the totals close the table. No VietQR or
thông tin chuyển khoản unless ?qr=1 ("Thêm mã QR chuyển khoản"), which asks
for what is still owed.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_hoa_don.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient

import app
import store
import views

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"

cid = store.create_customer("Anh Hóa Đơn", "0901 234 567", "KH", "gioi_thieu", "12 Trần Phú")
qid = store.create_quote_header(cid, accessories="Bình Tích Điện x1")
r = client.post(f"/bao-gia/{qid}/hang-muc/moi",
                data={"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức",
                      "mau": "KV 380", "ngang": "3000", "cao": "2200", "so_luong": "2"},
                follow_redirects=False)
assert r.status_code == 303, r.text
oid = store.create_order_from_quote(qid)
o = store.get_order(oid)
assert o["apply_vat"] == 0, "a new đơn hàng is không VAT unless ticked"
door = next(i for i in store.order_items_for(oid) if i["ngang_mm"])

# ---- layout: báo giá columns, phụ kiện table, summary, bằng chữ ---------------
html = client.get(f"/don-hang/{oid}/hoa-don").text
for needle in ("PHIẾU TÍNH TIỀN", "ANH HÓA ĐƠN", "I. HẠNG MỤC CỬA", "II. PHỤ KIỆN",
               "Hình minh họa", "Màu sắc", "Kích thước (mm)", "Tổng diện tích (m²)",
               "Đơn giá", "Thành tiền", '<td class="c">3000</td><td class="c">2200</td>',
               '<td class="c">13.2</td>',  # tổng diện tích: 2 cửa × 6.6 m²
               "Cộng tiền hàng", "TỔNG CỘNG", "Bằng chữ",
               "Bình Tích Điện", "NGƯỜI LẬP PHIẾU", f"HĐ-{o['chot_date'][:4]}-{oid:04d}"):
    assert needle in html, f"hóa đơn missing {needle!r}"
assert html.count('<svg class="dw"') == 1, "one drawing for the one cửa line, none for phụ kiện"
per_m2 = round(door["thanh_tien"] / 2 / 6.6)
assert views.fmt_vnd(per_m2) in html, "door đơn giá must be per m², like the báo giá"
assert "Thuế VAT" not in html, "không-VAT đơn must not print a tax row"
print("1. hóa đơn carries the báo giá columns and sections OK")

# ---- no QR / thông tin chuyển khoản ----------------------------------------------
for needle in ("Mã QR chuyển khoản", "THÔNG TIN CHUYỂN KHOẢN", app.COMPANY["bank_account"],
               "Nội dung CK"):
    assert needle not in html, f"hóa đơn must not carry {needle!r}"
assert views.fmt_vnd(o["value_vnd"]) in html
assert 'href="?qr=1">Thêm mã QR chuyển khoản' in html and 'href="?pdf=1" download' in html
print("2. no VietQR / thông tin chuyển khoản OK")

# ---- ?qr=1: VietQR + thông tin chuyển khoản, memo = số hóa đơn + phone --------------
memo = f"HD{o['chot_date'][:4]}{oid:04d} 0901234567"
html = client.get(f"/don-hang/{oid}/hoa-don?qr=1").text
for needle in ('alt="Mã QR chuyển khoản"', "THÔNG TIN CHUYỂN KHOẢN", app.COMPANY["bank_account"],
               f"<b>Số tiền:</b> {views.fmt_vnd(o['value_vnd'])}", f"<b>Nội dung CK:</b> {memo}",
               'href="?qr=1&amp;pdf=1" download', 'href="?qr=0">Bỏ mã QR chuyển khoản'):
    assert needle in html, f"hóa đơn ?qr=1 missing {needle!r}"
print("2b. ?qr=1 adds the VietQR for the whole amount; PDF link keeps it OK")

# ---- after a cọc: Đã thanh toán / CÒN LẠI ---------------------------------------
store.add_order_payment(oid, "coc", 1_000_000)
html = client.get(f"/don-hang/{oid}/hoa-don").text
assert (f'Đã thanh toán <span class="doc-pay">(cọc 1.000.000đ ngày {views.fmt_date(store.today_vn())})</span>:'
        in html and "CÒN LẠI:" in html), "Đã thanh toán carries the cọc's ngày"
assert views.fmt_vnd(o["value_vnd"] - 1_000_000) in html
html = client.get(f"/don-hang/{oid}/hoa-don?qr=1").text
assert f"<b>Còn lại:</b> {views.fmt_vnd(o['value_vnd'] - 1_000_000)}" in html
assert "Quét mã thanh toán<br>phần còn lại" in html
print("3. partial payment shows Đã thanh toán / CÒN LẠI; the QR asks for Còn lại OK")

# ---- paid in full: CÒN LẠI 0đ ------------------------------------------------------
store.add_order_payment(oid, "thanh_toan", o["value_vnd"] - 1_000_000)
html = client.get(f"/don-hang/{oid}/hoa-don").text
assert f'<th colspan="9">CÒN LẠI:</th><td class="num">{views.fmt_vnd(0)}</td>' in html
html = client.get(f"/don-hang/{oid}/hoa-don?qr=1").text
assert "Đã thanh toán đủ" in html and 'alt="Mã QR chuyển khoản"' not in html
print("4. fully-paid hóa đơn: CÒN LẠI 0đ; ?qr=1 says Đã thanh toán đủ, no QR OK")

# ---- VAT ticked on the đơn hàng: tax row appears -------------------------------
client.post(f"/don-hang/{oid}/vat", data={"apply_vat": "1"}, follow_redirects=False)
assert "Thuế VAT (10%)" in client.get(f"/don-hang/{oid}/hoa-don").text
print("5. ticking VAT adds the tax row OK")

print("\nAll hóa đơn smoke tests passed.")

# The signer's signature (data/chu-ky.png) prints above the name when present.
import baogia as _bg
if _bg._signature_png(app.COMPANY.get("signature") or ""):
    assert 'class="inv-sign-img"' in html, "hóa đơn must show the signature image"
print("signature OK")

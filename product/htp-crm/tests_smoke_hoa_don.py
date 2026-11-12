"""Smoke test: the hóa đơn mirrors the báo giá xlsx layout.

Door lines carry Kích thước / SL / Diện tích / Đơn giá (đ/m²) / Thành tiền;
phụ kiện sit in their own table; the VietQR + thông tin chuyển khoản ask for
what's still owed and disappear once the đơn is paid in full.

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
for needle in ("HÓA ĐƠN", "ANH HÓA ĐƠN", "I. HẠNG MỤC CỬA", "II. PHỤ KIỆN",
               "Kích thước (m)", "Diện tích (m²)", "Đơn giá", "Thành tiền",
               "3 x 2.2", "6.6", "Cộng tiền hàng", "TỔNG CỘNG", "Bằng chữ",
               "Bình Tích Điện", "NGƯỜI LẬP HÓA ĐƠN", f"HĐ-{o['chot_date'][:4]}-{oid:04d}"):
    assert needle in html, f"hóa đơn missing {needle!r}"
per_m2 = round(door["thanh_tien"] / 2 / 6.6)
assert views.fmt_vnd(per_m2) in html, "door đơn giá must be per m², like the báo giá"
assert "Thuế VAT" not in html, "không-VAT đơn must not print a tax row"
print("1. hóa đơn carries the báo giá columns and sections OK")

# ---- QR + thông tin chuyển khoản for the full amount ---------------------------
assert 'alt="Mã QR chuyển khoản"' in html, "hóa đơn must embed the VietQR"
for needle in ("THÔNG TIN CHUYỂN KHOẢN", app.COMPANY["bank_account"],
               f"HD{oid} 0901234567", views.fmt_vnd(o["value_vnd"])):
    assert needle in html, f"payment block missing {needle!r}"
print("2. VietQR + thông tin chuyển khoản OK")

# ---- after a cọc the QR asks for what's left ----------------------------------
store.add_order_payment(oid, "coc", 1_000_000)
html = client.get(f"/don-hang/{oid}/hoa-don").text
assert "Đã thanh toán:" in html and "CÒN LẠI:" in html
assert views.fmt_vnd(o["value_vnd"] - 1_000_000) in html
print("3. partial payment shows Đã thanh toán / CÒN LẠI OK")

# ---- paid in full: no QR, no transfer memo ------------------------------------
store.add_order_payment(oid, "thanh_toan", o["value_vnd"] - 1_000_000)
html = client.get(f"/don-hang/{oid}/hoa-don").text
assert 'alt="Mã QR chuyển khoản"' not in html and "Đã thanh toán đủ" in html
assert "Nội dung CK" not in html
print("4. fully-paid hóa đơn drops the QR OK")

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

"""Smoke test: one hóa đơn for every đơn hàng of a khách / đại lý, and màu sắc /
nội dung starting uppercase on báo giá, đơn hàng and hóa đơn (Hughie, 23/11/2026).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: .venv/Scripts/python.exe tests_smoke_hoa_don_khach.py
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

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"
today = store.today_vn()

# ---- 1. cap_text ----------------------------------------------------------------
assert pricing.cap_text("u: xanh · nhíp: trắng") == "U: Xanh · Nhíp: Trắng"
assert pricing.cap_text("đen nhám, khóa KV") == "Đen nhám, khóa KV", "rest never lowercased"
assert pricing.cap_text("Cửa cuốn công nghệ Đức") == "Cửa cuốn công nghệ Đức"
assert pricing.cap_text("lắp lúc 8:30") == "Lắp lúc 8:30" and pricing.cap_text("") == ""
print("1. cap_text OK")


def door(oid, mau_sac, ghi_chu="", tt=10_000_000):
    return store.add_order_item(oid, product="cua_cuon", description="cửa cuốn kho",
                                ngang_mm=3000, cao_mm=2800, mau_sac=mau_sac, ghi_chu=ghi_chu,
                                thanh_tien=tt)


# ---- 2. khách lẻ with 2 đơn: button + one hóa đơn with every đơn ------------------
kh = store.create_customer("Chị Lan", "0905222111", "KH", "khac", address="12 Trần Phú")
o1 = store.create_order(kh, "cua_cuon", "Cửa cuốn", apply_vat=True)
door(o1, "ghi", "nhà trong hẻm")
o2 = store.create_order(kh, "cua_keo", "Cửa kéo")
store.add_order_item(o2, product="cua_keo", description="cửa kéo có lá", ngang_mm=2400,
                     cao_mm=2500, mau_sac="u: xanh · nhíp: trắng", thanh_tien=5_000_000)
store.add_order_item(o2, description="moto + rmoc 300kg", thanh_tien=1_000_000)
store.set_order_address(o2, "45 Mậu Thân")
store.add_order_payment(o2, amount_vnd=2_000_000)
one = store.create_customer("Anh Một", "0905222333", "KH", "khac")
store.create_order(one, "cua_cuon", "Cửa cuốn", value_vnd=1_000_000)

assert f'href="/khach/{kh}/hoa-don">In phiếu tính tiền nhiều đơn' in client.get(f"/khach/{kh}").text
assert "In phiếu tính tiền nhiều đơn" not in client.get(f"/khach/{one}").text, "one đơn → its own hóa đơn"

html = client.get(f"/khach/{kh}/hoa-don").text
total = 10_000_000 + 1_000_000 + 6_000_000  # đơn 1 with 10% VAT, đơn 2 không VAT
assert html.index(f"Đơn hàng #{o1}") < html.index(f"Đơn hàng #{o2}"), "oldest đơn first"
for needle in ("PHIẾU TÍNH TIỀN", "CHỊ LAN", "12 Trần Phú", f"#{o1}, #{o2}", "Thuế VAT (10%)",
               f"Tổng đơn #{o1}:</th><td class=\"num\">11.000.000",
               f"Tổng đơn #{o2}:</th><td class=\"num\">6.000.000",
               "Đ/c lắp đặt: 45 Mậu Thân",
               f"TỔNG CỘNG (2 đơn):</th><td class=\"num\">{app.views.fmt_vnd(total)}",
               "Đã thanh toán:</th><td class=\"num\">2.000.000",
               f"CÒN LẠI:</th><td class=\"num\">{app.views.fmt_vnd(total - 2_000_000)}",
               f"(Bằng chữ: {baogia.doc_so_tien(total)})", "← Về khách"):
    assert needle in html, f"combined hóa đơn missing {needle!r}"
assert 'class="nav' not in html, "printed page has no app nav"
print("2. khách lẻ: button with 2+ đơn, one hóa đơn with every đơn and the totals OK")

# ---- 3. màu sắc / nội dung start uppercase; stored text untouched -----------------
for page in (html, client.get(f"/don-hang/{o2}/hoa-don").text, client.get(f"/don-hang/{o2}").text):
    assert "U: Xanh · Nhíp: Trắng" in page and "Cửa kéo có lá" in page, "màu / nội dung capitalised"
assert "Ghi</td>" in html and "Nhà trong hẻm" in html and "Moto + rmoc 300kg" in html
with store._connect() as db:
    raw = db.execute("SELECT mau_sac FROM order_items WHERE order_id = ? AND mau_sac IS NOT NULL",
                     (o2,)).fetchone()[0]
assert raw == "u: xanh · nhíp: trắng", "display rule only — the stored text is as typed"
qid = store.create_quote_header(kh)
store.add_quote_item(qid, "cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200, 9_000_000,
                     True, mau_sac="xám", ghi_chu="kính cường lực 8mm")
ws = load_workbook(io.BytesIO(client.get(f"/bao-gia/{qid}/xuat").content)).active
values = [str(c.value) for row in ws.iter_rows() for c in row if c.value is not None]
assert "Xám" in values and any("Kính cường lực 8mm" in v for v in values), "báo giá xlsx"
assert "Kính cường lực 8mm" in client.get(f"/bao-gia/{qid}").text, "báo giá page (it shows no màu)"
assert pricing.clean_phu_kien([{"ten": "khóa kv", "sl": 1, "gia": 0}])[0]["ten"] == "Khóa kv"
print("3. màu sắc / nội dung start uppercase on báo giá, đơn hàng, hóa đơn OK")

# ---- 4. đại lý: each đơn's money from sổ nợ, a paid đơn not mixed in (05/12/2026) --
dl = store.create_customer("Đại lý Phát", "0905222444", "DL", "khac")
d1 = store.create_order(dl, "cua_cuon", "Cửa cuốn")
door(d1, "kem", tt=8_000_000)
d2 = store.create_order(dl, "cua_cuon", "Cửa cuốn")
door(d2, "kem", tt=4_000_000)
store.add_debt_entry(dl, "payment", 5_000_000)  # names no đơn: clears the oldest, d1
html = client.get(f"/khach/{dl}/hoa-don").text
for needle in ("TỔNG CỘNG (2 đơn):</th><td class=\"num\">12.000.000",
               "Đã thanh toán:</th><td class=\"num\">5.000.000",
               "CÒN LẠI:</th><td class=\"num\">7.000.000", "Còn nợ 3.000.000đ", "Còn nợ 4.000.000đ"):
    assert needle in html, f"đại lý hóa đơn missing {needle!r}"
client.post(f"/don-hang/{d2}/thu-du", data={"method": "Tiền mặt"})
html = client.get(f"/khach/{dl}/hoa-don").text
assert f'value="{d1}" checked' in html and f'value="{d2}">' in html, "the paid đơn is offered, not ticked"
assert "TỔNG CỘNG (1 đơn):</th><td class=\"num\">8.000.000" in html and f"Đơn hàng #{d2}" not in html
assert "CÒN LẠI:</th><td class=\"num\">3.000.000" in html and "CÒN NỢ" not in html
print("4. đại lý: Đã thanh toán / CÒN LẠI per đơn from sổ nợ, the paid đơn not ticked OK")

# ---- 5. no đơn / unknown khách → 404 --------------------------------------------
none = store.create_customer("Chưa mua", "0905222555", "KH", "khac")
assert client.get(f"/khach/{none}/hoa-don").status_code == 404
assert client.get("/khach/99999/hoa-don").status_code == 404
print("5. no đơn / unknown khách → 404 OK")

# ---- 6. chọn đơn: 3 đơn, 1 already paid (Hughie, 23/11/2026) -----------------------
k3 = store.create_customer("Anh Ba Đơn", "0905222666", "KH", "khac")
a = store.create_order(k3, "cua_cuon", "Cửa cuốn")
door(a, "ghi", tt=3_000_000)
b = store.create_order(k3, "cua_cuon", "Cửa cuốn")
door(b, "ghi", tt=4_000_000)
store.add_order_payment(b, amount_vnd=4_000_000)  # đã thu đủ
cc = store.create_order(k3, "cua_cuon", "Cửa cuốn")
door(cc, "ghi", tt=5_000_000)
html = client.get(f"/khach/{k3}/hoa-don").text
assert "Chọn đơn để in" in html and 'class="card no-print"' in html
assert f'value="{a}" checked' in html and f'value="{cc}" checked' in html
assert f'value="{b}">' in html and "Đã thu đủ" in html, "the paid đơn is offered, not ticked"
assert f"#{a}, #{cc}" in html and f"Đơn hàng #{b}" not in html
assert "TỔNG CỘNG (2 đơn):</th><td class=\"num\">8.000.000" in html
assert "CÒN LẠI:</th><td class=\"num\">8.000.000" in html
html = client.get(f"/khach/{k3}/hoa-don?chon=1&don={a}&don={b}&don={cc}").text
assert "TỔNG CỘNG (3 đơn):</th><td class=\"num\">12.000.000" in html
assert "Đã thanh toán:</th><td class=\"num\">4.000.000" in html and f"Đơn hàng #{b}" in html
html = client.get(f"/khach/{k3}/hoa-don?chon=1&don={cc}&don={o1}&don=abc").text
assert "TỔNG CỘNG (1 đơn):" in html and f"Đơn hàng #{o1}" not in html, "another khách's đơn is ignored"
html = client.get(f"/khach/{k3}/hoa-don?chon=1").text
assert "Chưa chọn đơn nào" in html and "TỔNG CỘNG" not in html and "Chọn đơn để in" in html
assert f'value="{d1}" checked' in client.get(f"/khach/{dl}/hoa-don").text, "đại lý: the đơn owed is ticked"
print("6. chọn đơn: paid đơn unticked by default, any mix prints, none → hint OK")

# ---- 7. ?qr=1: the QR asks for CÒN LẠI; links and the picker keep it -----------------
html = client.get(f"/khach/{k3}/hoa-don?chon=1&don={a}&don={b}&don={cc}&qr=1").text
picked = f"chon=1&amp;don={a}&amp;don={b}&amp;don={cc}"
for needle in ('alt="Mã QR chuyển khoản"', "<b>Còn lại:</b> 8.000.000đ",
               f"<b>Nội dung CK:</b> HD{store.today_vn()[:4]}K{k3:04d} 0905222666",
               f'href="?{picked}&amp;qr=1&amp;pdf=1" download', f'href="?{picked}&amp;qr=0">Bỏ mã QR',
               '<input type="hidden" name="qr" value="1">'):
    assert needle in html, f"hóa đơn khách ?qr=1 missing {needle!r}"
html = client.get(f"/khach/{dl}/hoa-don?qr=1").text
assert "<b>Còn lại:</b> 3.000.000đ" in html, "đại lý: the QR asks for what the đơn printed still owe"
assert 'alt="Mã QR chuyển khoản"' not in client.get(f"/khach/{k3}/hoa-don").text
print("7. ?qr=1: QR for CÒN LẠI (khách and đại lý), PDF + picker keep it OK")

print("\nAll hóa đơn khách smoke tests passed.")

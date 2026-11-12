"""Smoke test for /khach-cu — nhập khách cũ từ sổ giấy (information only).

The whole point of this page is what it must NOT do: a finished job typed in
from a 2015 notebook has no money attached, must not appear on the Tiến độ
production board as work waiting to be made, and must not move any số liệu on
/bao-cao. This test pins all three, plus the repeat-customer dedupe.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_khach_cu.py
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

client = TestClient(app.app)

r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"

# ---- the page requires a session ------------------------------------------------
fresh = TestClient(app.app)
r = fresh.get("/khach-cu", follow_redirects=False)
assert r.status_code in (302, 303), f"/khach-cu must be session-gated, got {r.status_code}"

# ---- GET the form ----------------------------------------------------------------
r = client.get("/khach-cu")
assert r.status_code == 200, f"GET /khach-cu -> {r.status_code}"
assert "Nhập khách cũ" in r.text, "page title missing"
for money_word in ("Tổng tiền", "Còn nợ", "Đặt cọc", "value_vnd"):
    assert money_word not in r.text, f"money field {money_word!r} leaked onto /khach-cu"

# ---- baseline: nothing in the report ---------------------------------------------
report_before = store.daily_report()
assert store.count_past_orders() == 0, "counter should start at 0"

# ---- POST one old job ------------------------------------------------------------
r = client.post("/khach-cu", data={
    "name": "Chú Sáu — Ninh Kiều", "phone": "0909111222", "type": "KH",
    "address": "12 Trần Phú, Ninh Kiều", "product": "cua_cuon",
    "install_date": "2015-06-20", "description": "2 bộ cửa cuốn khe thoáng",
    "note": "nhà đầu hẻm",
}, follow_redirects=False)
assert r.status_code == 303, f"POST /khach-cu -> {r.status_code} {r.text}"
assert "luu=" in r.headers["location"], "redirect should carry the saved-name banner"
assert "ngay=2015-06-20" in r.headers["location"], "redirect should keep the date sticky"

cust = store.find_customer_by_phone("0909111222")
assert cust, "customer was not created"
orders = store.orders_for_customer(cust["id"])
assert len(orders) == 1, f"expected 1 order, got {len(orders)}"
o = orders[0]

# ---- the three guarantees --------------------------------------------------------
assert o["value_vnd"] is None, f"old job must carry no money, got {o['value_vnd']!r}"
assert o["stage"] == "dang_lap", f"old job must not sit on the board, stage={o['stage']!r}"
assert store.order_items_for(o["id"]) == [], "old job must not create an invoice line"
assert o["install_date"] == "2015-06-20", f"install_date lost: {o['install_date']!r}"
assert o["product"] == "cua_cuon"

report_after = store.daily_report()
for k in ("thu_total", "gia_tri_chot", "chot", "gui"):
    assert report_after[k] == report_before[k], \
        f"typing in an old job moved {k} on /bao-cao ({report_before[k]} -> {report_after[k]})"

# a long-expired warranty must not raise a chăm sóc nudge
assert not any(x["id"] == o["id"] for x in store.orders_checkin_due()), \
    "2015 job appeared in the Hôm nay check-in list"

# ---- repeat customer: same phone attaches, does not duplicate --------------------
r = client.post("/khach-cu", data={
    "name": "Chú Sáu", "phone": "0909111222", "type": "KH",
    "product": "nhom_kinh", "install_date": "2019-02-10",
}, follow_redirects=False)
assert r.status_code == 303
assert len(store.list_customers(q="0909111222")) == 1, "same phone created a duplicate customer"
assert len(store.orders_for_customer(cust["id"])) == 2, "second job did not attach to the customer"

# ---- no phone in the sổ: still saves ----------------------------------------------
r = client.post("/khach-cu", data={
    "name": "Bà Tư (sổ cũ không ghi SĐT)", "phone": "", "type": "KH",
    "product": "cua_keo", "install_date": "",
}, follow_redirects=False)
assert r.status_code == 303, "a row with no phone/date must still save"

assert store.count_past_orders() == 3, \
    f"counter wrong: {store.count_past_orders()} (expected 3)"

# ---- the banner comes back on the next GET ---------------------------------------
# Round-tripped through the real redirect, not a hand-written URL: a Vietnamese
# name has to survive quote_plus -> query string -> esc() intact, and the date
# has to come back sticky or every row costs an extra date-picker tap.
viet_name = "Chú Bảy — Cái Răng"
r = client.post("/khach-cu", data={
    "name": viet_name, "phone": "0913574077", "type": "DL",
    "product": "cua_cuon", "install_date": "2018-04-12",
}, follow_redirects=False)
assert r.status_code == 303
r = client.get(r.headers["location"])
assert r.status_code == 200
assert "Đã lưu" in r.text, "saved banner missing"
assert viet_name in r.text, "Vietnamese name mangled on the way back to the banner"
assert 'value="2018-04-12"' in r.text, "date did not stay sticky for the next row"

# ---- a normal order still behaves exactly as before -------------------------------
ncid = store.create_customer("Khách thường", "0908000111", "KH")
noid = store.create_order(ncid, "cua_cuon", "Cửa cuốn mới", 10_000_000, "2026-07-31")
no = store.get_order(noid)
assert no["stage"] == "cho_san_xuat", \
    f"regression: normal order stage changed to {no['stage']!r}"
assert no["value_vnd"], "regression: normal order lost its value"
assert store.order_items_for(noid), "regression: normal order lost its invoice line"

print("ALL SMOKE TESTS PASSED")

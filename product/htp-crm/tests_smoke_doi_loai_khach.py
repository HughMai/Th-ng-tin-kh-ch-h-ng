"""Smoke test: đổi loại khách KH ↔ ĐL re-prices the báo giá not yet chốt.

Hughie (30/11/2026): switching a khách between khách lẻ and đại lý left every
saved báo giá on the old bảng giá. Now Sửa thông tin re-prices them: a
table-priced cửa and an untouched quick-add phụ kiện follow the new bảng giá;
giá tay, a chốt đơn and a lump quick quote stay as they were, and an edit that
keeps the type re-prices nothing.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_doi_loai_khach.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_doiloai_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient

import app
import pricing
import store

app._bot_send = lambda text, group="main": None
client = TestClient(app.app)
assert client.post("/login", data={"password": "test-pass-123"},
                   follow_redirects=False).status_code == 303

CN, MAU, NGANG, CAO = "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200  # 6.6 m² → motor 300kg


def door(ct):
    """One 3000×2200 Đức KV 380 on bảng giá ``ct``, surcharge included."""
    per_sqm, flat = pricing.get_surcharges("cua_cuon", CN, pricing.area_m2(NGANG, CAO))
    return pricing.line_total(pricing.get_price("cua_cuon", CN, MAU, ct), NGANG, CAO, per_sqm, flat)


assert door("KH") != door("DL")
assert pricing.gia_nhanh("KH")["Motor + remote 300kg"] == 3_300_000
assert pricing.gia_nhanh("DL")["Motor + remote 300kg"] == 3_100_000
assert pricing.gia_nhanh("DL")["Bình tích điện"] == 2_000_000

cid = store.create_customer("Anh Đổi Loại", "0907 555 666", "KH", "gioi_thieu")
qid = store.create_quote_header(cid, accessories="Khóa ngang (tole) x1")


def add(**fields):
    r = client.post(f"/bao-gia/{qid}/hang-muc/moi", data={
        "loai_cua": "cua_cuon", "cong_nghe": CN, "mau": MAU,
        "ngang": str(NGANG), "cao": str(CAO), **fields}, follow_redirects=False)
    assert r.status_code == 303, r.text


# ×2 table-priced, with a quick-add motor (KH price), a motor typed at its own
# price and a line typed by hand; then a giá đặc biệt and a thành tiền tay cửa.
add(so_luong="2", pk_ten=["Motor + remote 300kg", "Motor + remote 300kg", "Chống xô"],
    pk_sl=["2", "1", "1"], pk_gia=["3.300.000", "2.900.000", "150.000"])
add(manual="1", gia_thu_cong="1.300.000")
store.add_quote_item(qid, "cua_cuon", CN, MAU, NGANG, CAO, 2_100_000, 2)  # 2 = thành tiền tay
table, dacbiet, tay = store.quote_items_for(qid)
assert table["thanh_tien"] == door("KH") * 2 and not table["is_manual_price"]
assert dacbiet["is_manual_price"] and tay["is_manual_price"]

# A chốt báo giá and a lump quick quote for the same khách.
qid_chot = store.create_quote_header(cid)
store.add_quote_item(qid_chot, "cua_cuon", CN, MAU, NGANG, CAO, door("KH"), False)
store.set_quote_status(qid_chot, "won")
oid = store.create_order_from_quote(qid_chot)
order_value = store.get_order(oid)["value_vnd"]
qid_lump = store.create_quote(cid, "cua_keo", "Cửa kéo kho", 6_000_000)


def edit(type_, phone="0907 555 666"):
    r = client.post(f"/khach/{cid}/sua", data={
        "name": "Anh Đổi Loại", "phone": phone, "type": type_, "source": "gioi_thieu"},
        follow_redirects=False)
    assert r.status_code == 303, r.text


def items():
    return {i["id"]: i for i in store.quote_items_for(qid)}


def pk_gia(item):
    return [x["gia"] for x in pricing.phu_kien_of(item)]


def check_value():
    """value_vnd = cửa + their phụ kiện + báo giá-level khóa on the current bảng giá."""
    q = store.get_quote(qid)
    want = sum(i["thanh_tien"] + pricing.phu_kien_total(i) for i in items().values()) \
        + pricing.accessory_cost("Khóa ngang (tole)", q["customer_type"])
    assert q["value_vnd"] == want, (q["value_vnd"], want)


# ---- 1. an edit that keeps the type re-prices nothing -------------------------
with store._connect() as db:  # as if the bảng giá had moved since the báo giá
    db.execute("UPDATE quote_items SET thanh_tien = 123 WHERE id = ?", (table["id"],))
edit("KH", phone="0907 555 667")
assert items()[table["id"]]["thanh_tien"] == 123
print("1. same type: nothing re-priced OK")

# ---- 2. KH → ĐL --------------------------------------------------------------
edit("DL")
now = items()
assert now[table["id"]]["thanh_tien"] == door("DL") * 2, now[table["id"]]["thanh_tien"]
assert pk_gia(now[table["id"]]) == [3_100_000, 2_900_000, 150_000], pk_gia(now[table["id"]])
assert now[dacbiet["id"]]["thanh_tien"] == dacbiet["thanh_tien"]  # giá tay stays
assert now[tay["id"]]["thanh_tien"] == 2_100_000
check_value()
assert store.quote_items_for(qid_chot)[0]["thanh_tien"] == door("KH")  # chốt: untouched
assert store.get_order(oid)["value_vnd"] == order_value
assert store.get_quote(qid_lump)["value_vnd"] == 6_000_000  # lump quote: untouched
print(f"2. KH → ĐL: cửa {door('KH') * 2:,} → {door('DL') * 2:,}đ, motor 3.3 → 3.1tr OK")

# ---- 3. and back to KH -------------------------------------------------------
edit("KH")
now = items()
assert now[table["id"]]["thanh_tien"] == door("KH") * 2
assert pk_gia(now[table["id"]]) == [3_300_000, 2_900_000, 150_000]
check_value()
assert store.get_quote(qid_lump)["value_vnd"] == 6_000_000
print("3. ĐL → KH: back on bảng giá khách lẻ OK")

print("\nALL ĐỔI LOẠI KHÁCH CHECKS PASSED")

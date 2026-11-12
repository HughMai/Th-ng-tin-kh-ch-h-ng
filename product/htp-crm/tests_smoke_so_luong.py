"""Smoke test: một hạng mục = N cửa giống hệt nhau (số lượng).

A đại lý ordering 5 identical doors used to mean re-typing the whole spec five
times. One line now carries so_luong, and the ×N must survive every hop:
báo giá → chốt → đơn hàng → hóa đơn → Excel, with phụ kiện motors counted per
DOOR (5 cửa cuốn need 5 motors, not 1).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_so_luong.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

import json

from fastapi.testclient import TestClient

import app
import baogia
import pricing
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"

DOOR = {"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
        "ngang": "3000", "cao": "2200"}

# ---- báo giá: one line ×5 costs exactly 5× the same line ×1 --------------------
dl = store.create_customer("Đại lý Năm Cửa", "0901000021", "DL", "gioi_thieu")
q_one = store.create_quote_header(dl)
r = client.post(f"/bao-gia/{q_one}/hang-muc/moi", data=DOOR, follow_redirects=False)
assert r.status_code == 303, r.text
unit_price = store.quote_items_for(q_one)[0]["thanh_tien"]
assert unit_price > 0

q_five = store.create_quote_header(dl, apply_vat=True)
r = client.post(f"/bao-gia/{q_five}/hang-muc/moi", data={**DOOR, "so_luong": "5"},
                follow_redirects=False)
assert r.status_code == 303, r.text
item = store.quote_items_for(q_five)[0]
assert item["so_luong"] == 5, f"so_luong not stored: {item['so_luong']}"
assert item["thanh_tien"] == unit_price * 5, \
    f"line total should be 5×: {item['thanh_tien']} vs {unit_price * 5}"
assert store.get_quote(q_five)["value_vnd"] == unit_price * 5

# ---- blank/absent so_luong still means one door (every pre-existing form) ------
assert store.quote_items_for(q_one)[0]["so_luong"] == 1
q_blank = store.create_quote_header(dl)
client.post(f"/bao-gia/{q_blank}/hang-muc/moi", data={**DOOR, "so_luong": ""},
            follow_redirects=False)
assert store.quote_items_for(q_blank)[0]["so_luong"] == 1

# ---- junk / out-of-range số lượng is a clean 400, never a 500 ------------------
for bad in ("0", "-3", "abc", "100"):
    r = client.post(f"/bao-gia/{q_one}/hang-muc/moi", data={**DOOR, "so_luong": bad},
                    follow_redirects=False)
    assert r.status_code == 400, f"so_luong={bad!r} should be rejected, got {r.status_code}"
assert len(store.quote_items_for(q_one)) == 1, "a rejected qty must not add a line"

# ---- editing the ×5 line down to ×2 reprices, and doesn't compound the multiply -
item_id = store.quote_items_for(q_five)[0]["id"]
r = client.post(f"/bao-gia/{q_five}/hang-muc/{item_id}/sua", data={**DOOR, "so_luong": "2"},
                follow_redirects=False)
assert r.status_code == 303, r.text
edited = store.quote_items_for(q_five)[0]
assert edited["so_luong"] == 2 and edited["thanh_tien"] == unit_price * 2, edited["thanh_tien"]
# ...and back to 5 for the rest of the test.
client.post(f"/bao-gia/{q_five}/hang-muc/{item_id}/sua", data={**DOOR, "so_luong": "5"},
            follow_redirects=False)

# ---- a manual (giá đặc biệt) ×N line multiplies too ----------------------------
q_man = store.create_quote_header(dl)
client.post(f"/bao-gia/{q_man}/hang-muc/moi",
            data={**DOOR, "manual": "1", "gia_thu_cong": "1.000.000", "so_luong": "3"},
            follow_redirects=False)
man = store.quote_items_for(q_man)[0]
assert man["is_manual_price"] and man["so_luong"] == 3
assert man["thanh_tien"] == pricing.manual_line_total(1_000_000, 3000, 2200) * 3, man["thanh_tien"]

# ---- the edit form round-trips a ×N manual line at the PER-DOOR đơn giá ---------
# (dividing by so_luong is what stops a re-save from multiplying a second time)
r = client.get(f"/bao-gia/{q_man}/hang-muc/{man['id']}/sua")
assert r.status_code == 200
assert "so_luong: 3" in r.text, "edit form should prefill số lượng"
assert "dongia: 1000000" in r.text, f"đơn giá should be per-door, not ×3: {r.text[-1200:]}"

# ---- phụ kiện: 5 cửa cuốn on one line need 5 motors ----------------------------
q_mt = store.create_quote_header(dl, accessories="Moto + rmoc x1")
client.post(f"/bao-gia/{q_mt}/hang-muc/moi", data={**DOOR, "so_luong": "5"},
            follow_redirects=False)
items_mt = store.quote_items_for(q_mt)
pk = pricing.phukien_line_items("Moto + rmoc x1", items_mt, "DL")
assert len(pk) == 1 and pk[0]["qty"] == 5, f"motor qty should follow the doors: {pk}"
assert pk[0]["total"] == pk[0]["unit_cost"] * 5
assert pricing.calc_phukien("Moto + rmoc x1", items_mt, "DL") == pk[0]["unit_cost"] * 5

# ---- chốt: so_luong rides onto the đơn hàng, don_gia stays per-door ------------
oid = store.create_order_from_quote(q_five)
oi = store.order_items_for(oid)[0]
assert oi["so_luong"] == 5, f"chốt dropped the số lượng: {oi['so_luong']}"
assert oi["thanh_tien"] == unit_price * 5
assert oi["don_gia"] == unit_price, f"hóa đơn đơn giá should be per-door: {oi['don_gia']}"
# orders.value_vnd is the VAT-inclusive total (recompute_order_value), unlike the
# quote's pre-VAT Tổng cộng asserted above.
_sub = unit_price * 5
assert store.get_order(oid)["value_vnd"] == _sub + pricing.vat_amount(_sub, True)

# ---- the ×5 is visible where the family reads it -------------------------------
r = client.get(f"/don-hang/{oid}")
assert r.status_code == 200 and "×5" in r.text, "đơn hàng page should show the ×5"
r = client.get(f"/don-hang/{oid}/hoa-don")
assert r.status_code == 200
assert f"<td class=\"num\">5</td>" in r.text, "hóa đơn SL column should read 5"

# ---- the Zalo work order tells the xưởng it's five doors, still no VND ---------
msg = __import__("views").production_message_no_price(store.get_order(oid),
                                                      store.order_items_for(oid))
assert "×5" in msg, f"production message must say how many doors:\n{msg}"
assert "đ" not in msg.replace("Đức", ""), f"no money in the group message:\n{msg}"

# ---- adding a ×N door straight onto an đơn hàng -------------------------------
r = client.post(f"/don-hang/{oid}/hang-muc/cua-moi", data={**DOOR, "so_luong": "4"},
                follow_redirects=False)
assert r.status_code == 303, r.text
added = store.order_items_for(oid)[-1]
assert added["so_luong"] == 4 and added["thanh_tien"] == unit_price * 4
assert added["don_gia"] == unit_price
# ...and re-speccing it keeps the per-door đơn giá right.
r = client.post(f"/don-hang/{oid}/hang-muc/{added['id']}/sua-cua",
                data={**DOOR, "so_luong": "2"}, follow_redirects=False)
assert r.status_code == 303, r.text
respec = store.get_order_item(added["id"])
assert respec["so_luong"] == 2 and respec["thanh_tien"] == unit_price * 2
assert respec["don_gia"] == unit_price, respec["don_gia"]

# ---- the intake wizard carries số lượng through one POST ----------------------
units = [{"product": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
          "mau_sac": "Trắng sứ", "ghi_chu": "", "ngang": 3000, "cao": 2200,
          "so_luong": 6, "manual": "", "gia_manual": ""}]
r = client.post("/khach/tiep-nhan",
                data={"name": "Đại lý Wizard", "phone": "0901000022", "type": "DL",
                      "source": "gioi_thieu", "units": json.dumps(units)},
                follow_redirects=False)
assert r.status_code == 303, r.text
q_wiz = int(r.headers["location"].rsplit("/", 1)[1])
wiz = store.quote_items_for(q_wiz)[0]
assert wiz["so_luong"] == 6, f"wizard dropped số lượng: {wiz['so_luong']}"
assert wiz["thanh_tien"] == unit_price * 6, wiz["thanh_tien"]

# ---- a junk wizard qty clamps instead of 400-ing the whole intake --------------
for bad, want in ((0, 1), (-2, 1), ("nope", 1), (5000, 99)):
    r = client.post("/khach/tiep-nhan",
                    data={"name": f"ĐL Junk {bad}", "phone": "0901000023", "type": "DL",
                          "source": "gioi_thieu",
                          "units": json.dumps([{**units[0], "so_luong": bad}])},
                    follow_redirects=False)
    assert r.status_code == 303, f"wizard should survive so_luong={bad!r}: {r.status_code}"
    got = store.quote_items_for(int(r.headers["location"].rsplit("/", 1)[1]))[0]["so_luong"]
    assert got == want, f"so_luong={bad!r} should clamp to {want}, got {got}"

# ---- Excel export: real SL, per-door đơn giá, ×N thành tiền --------------------
d = baogia._door_line(store.quote_items_for(q_five)[0], "DL")
assert d["so_luong"] == 5
assert d["thanh_tien"] == unit_price * 5
assert round(d["don_gia"] * d["area"]) == unit_price, \
    f"đơn giá × diện tích should rebuild ONE door: {d['don_gia']} × {d['area']}"
xlsx = client.get(f"/bao-gia/{q_five}/xuat")
assert xlsx.status_code == 200 and len(xlsx.content) > 0

# ---- an item dict with no so_luong key at all still reads as one door ----------
# (the DB column is NOT NULL DEFAULT 1, but pricing/baogia also take plain dicts)
legacy = {k: v for k, v in store.quote_items_for(q_five)[0].items() if k != "so_luong"}
assert baogia._door_line(legacy, "DL")["so_luong"] == 1
assert baogia._door_line(legacy, "DL")["thanh_tien"] == unit_price
one_motor = pricing.phukien_line_items("Moto + rmoc x1", [legacy], "DL")
assert one_motor[0]["qty"] == 1, one_motor

print("OK — tests_smoke_so_luong")

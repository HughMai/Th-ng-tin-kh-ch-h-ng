"""Smoke test: cửa kéo trong khóa → số cánh → sổ xưởng (Hughie, 24/11/2026).

A cửa kéo with trong khóa phải/trái is 1 cánh, none is 2 cánh. One A4 per đơn
splits each bộ into the four xưởng books: sổ cửa, sổ lá, sổ ray máng, sổ U.
Expected numbers are the xưởng's own handwritten entries.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_so_xuong.py
"""
import json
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
import pricing
import store

# 1. the formulas, against the books ------------------------------------------
con_dao = pricing.so_xuong_keo(1500, 2290, "phải")  # Hiệu Côn Đảo
assert (con_dao["canh"], con_dao["la"], con_dao["la_cao"]) == (1, 26, 2190), con_dao
assert (con_dao["u"], con_dao["u_cao"]) == (28, 2240), con_dao
assert (con_dao["ray_1"], con_dao["ray_2"]) == (4350, 1115), con_dao
vu = pricing.so_xuong_keo(1600, 2150, "phải")  # Vũ Cái Răng
assert (vu["u"], vu["u_cao"], vu["ray_1"], vu["ray_2"]) == (30, 2100, 4600, 1190), vu
phao = pricing.so_xuong_keo(1100, 1910, "trái")  # Pháo
assert (phao["u"], phao["u_cao"], phao["ray_1"], phao["ray_2"]) == (20, 1860, 3350, 815), phao
khanh = pricing.so_xuong_keo(6000, 2400, "")  # A. Khánh #145 — no khóa = 2 cánh
assert (khanh["canh"], khanh["la"], khanh["la_cao"], khanh["u"]) == (2, 112, 2300, 116), khanh
phuc = pricing.so_xuong_keo(4400, 2700, None)  # Anh Phúc — 2 cánh adds 1400
assert (phuc["ray_1"], phuc["ray_2"]) == (6200, 1630), phuc
assert pricing.so_xuong_keo(3920, 2810)["la"] == 71, "half a lá rounds up"
print("1. sổ xưởng formulas match the books OK")

# 2. backfill lifts the khóa the family typed into ghi chú ----------------------
cid = store.create_customer("Hiệu Côn Đảo", "0901000145", "KH")
oid = store.create_order(cid, "cua_keo", "Cửa kéo", 0)
notes = {"Lá kín. Trong khóa phải": "phải", "tk;phải": "phải", "trong khoá Trái": "trái",
         "Lá cao 1 mét": None}
ids = {n: store.add_order_item(oid, product="cua_keo", cong_nghe="Có lá", mau="6zem",
                               ngang_mm=1500, cao_mm=2290, thanh_tien=1, ghi_chu=n)
       for n in notes}
with store._connect() as db:
    store._backfill_khoa(db, "order_items")
for n, want in notes.items():
    got = store.get_order_item(ids[n])["khoa"]
    assert got == want, f"{n!r}: khoa {got!r}, want {want!r}"
print("2. ghi chú 'Trong khóa phải' / 'tk;phải' backfilled OK")

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

# 3. wizard → báo giá → đơn carries khoa; junk / non-cửa-kéo khoa is dropped --------
units = [{"product": "cua_keo", "cong_nghe": "Có lá", "mau": "6zem", "khoa": "phải",
          "mau_sac": "U: Xanh · Nhíp: Ghi · Lá: Xanh", "ngang": 1500, "cao": 2290},
         {"product": "cua_keo", "cong_nghe": "Có lá", "mau": "6zem", "khoa": "giữa",
          "mau_sac": "U: Xanh · Nhíp: Trắng · Lá: Xanh", "ngang": 6000, "cao": 2400},
         {"product": "cua_keo", "cong_nghe": "Không lá", "mau": "1.4ly", "khoa": "trái",
          "mau_sac": "U: kem · Nhíp: trắng", "ngang": 1600, "cao": 2150, "so_luong": 2},
         {"product": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
          "khoa": "phải", "ngang": 3000, "cao": 2200}]
r = client.post("/khach/tiep-nhan", data={"name": "Khách Sổ Xưởng", "phone": "0901000146",
                                          "units": json.dumps(units, ensure_ascii=False)},
                follow_redirects=False)
assert r.status_code == 303, f"intake returned {r.status_code}"
qid = int(r.headers["location"].rsplit("/", 1)[1])
assert [i["khoa"] for i in store.quote_items_for(qid)] == ["phải", None, "trái", None], \
    "only phải/trái on a cửa kéo may be stored"
q = store.get_quote(qid)
oid2 = store.create_order(q["customer_id"], "cua_keo", "Cửa kéo", 0)
store.snapshot_order_items_from_quote(oid2, qid)
doors = [i for i in store.order_items_for(oid2) if i["product"] != "khac"]
assert [i["khoa"] for i in doors] == ["phải", None, "trái", None], "chốt must copy khoa"
print("3. wizard khoa → báo giá → đơn hàng OK")

# 4. Sửa cửa prefills and saves khoa; clearing it makes the door 2 cánh again --------
khanh_id = doors[1]["id"]
form = client.get(f"/don-hang/{oid2}/hang-muc/{khanh_id}/sua-cua").text
assert 'name="khoa"' in form and "Trong khóa (trống = 2 cánh)" in form, "khoa select missing"
spec = {"loai_cua": "cua_keo", "cong_nghe": "Có lá", "mau": "6zem", "ngang": "6000", "cao": "2400",
        "mau_sac": "U: Xanh · Nhíp: Trắng · Lá: Xanh"}
client.post(f"/don-hang/{oid2}/hang-muc/{khanh_id}/sua-cua", data={**spec, "khoa": "trái"})
assert store.get_order_item(khanh_id)["khoa"] == "trái"
assert 'khoa: "trái"' in client.get(f"/don-hang/{oid2}/hang-muc/{khanh_id}/sua-cua").text, \
    "edit form must prefill the saved khoa"
client.post(f"/don-hang/{oid2}/hang-muc/{khanh_id}/sua-cua", data=spec)
assert store.get_order_item(khanh_id)["khoa"] is None
print("4. Sửa cửa saves / clears khoa OK")

# 5. the đơn shows the khóa and the sổ xưởng button --------------------------------
page = client.get(f"/don-hang/{oid2}").text
assert "trong khóa phải" in page and f"/don-hang/{oid2}/so-xuong" in page
print("5. đơn hàng shows khóa + In sổ xưởng OK")

# 6. the A4 sheet ------------------------------------------------------------------
sheet = client.get(f"/don-hang/{oid2}/so-xuong").text
for want in ("Khách Sổ Xưởng",
             # Côn Đảo-size 1 cánh
             "<b>TK phải</b> 1500 x 2290", "Lá xanh: 2190 = <b>26 lá</b>",
             "U xanh · 6zem: 2240 = <b>28 cây</b>", "<b>4350 + 1115</b> · ngang 1500",
             # A. Khánh 2 cánh
             "Lá xanh: 2300 = <b>112 lá</b>", "U xanh · 6zem: 2350 = <b>116 cây</b>",
             "<b>8200 + 2230</b> · ngang 6000", "2 cánh · cao 2400",
             # Vũ Cái Răng ×2: không lá + 1.4 ly sơn tĩnh điện
             "U: Kem · Nhíp: Trắng · 0 lá", "Sơn U kem · 1.4ly: 2100 = <b>30 cây</b> × 2 = 60 cây",
             "<b>4600 + 1190</b> · ngang 1600 × 2 bộ", "TK trái · cao 2150"):
    assert want in sheet, f"sổ xưởng missing {want!r}"
assert sheet.count(" lá</b>") == 2, "không lá door must stay off sổ lá"
assert "KV 380" not in sheet, "cửa cuốn must not reach the sổ xưởng"
print("6. sổ xưởng A4 sheet OK")

# 7. a đơn without cửa kéo says so ----------------------------------------------------
oid3 = store.create_order(cid, "cua_cuon", "Phí vận chuyển", 500_000)
assert "không có cửa kéo" in client.get(f"/don-hang/{oid3}/so-xuong").text
print("7. no cửa kéo → message OK")
print("\nALL SỔ XƯỞNG SMOKE TESTS PASSED")

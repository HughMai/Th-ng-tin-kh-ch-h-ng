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
xuan = pricing.so_xuong_keo(2920, 2650, mang_treo=True, ngang_lam=2800)
assert (xuan["ngang_lam"], xuan["la"], xuan["u"]) == (2800, 48, 52), xuan
assert (xuan["la_cao"], xuan["u_cao"]) == (2550, 2580), xuan
assert (xuan["ray_1"], xuan["ray_2"]) == (4150, 1095), xuan
xuan_ba_met = pricing.so_xuong_keo(2920, 2650, mang_treo=True, ngang_lam=3000)
assert (xuan_ba_met["ngang_lam"], xuan_ba_met["la"], xuan_ba_met["u"]) == (3000, 52, 56), xuan_ba_met
assert (xuan_ba_met["ray_1"], xuan_ba_met["ray_2"]) == (4400, 1070), xuan_ba_met
xuan_ray_thuong = pricing.so_xuong_keo(2920, 2650, ngang_lam=2800)
assert (xuan_ray_thuong["ray_1"], xuan_ray_thuong["ray_2"]) == (4350, 1075), xuan_ray_thuong
ba_met = pricing.so_xuong_keo(3000, 2650)
assert (ba_met["ngang_lam"], ba_met["la"], ba_met["u"]) == (3000, 52, 56), ba_met
assert pricing.so_xuong_keo(1520, 2810, "phải")["la"] == 27, "1 cánh rounds up a fractional lá"
assert pricing.so_xuong_ngang_options(2920) == (2800, 3000)
try:
    pricing.so_xuong_keo(2920, 2650)
except ValueError:
    pass
else:
    raise AssertionError("2 cánh between steps needs an explicit width")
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
          "ray_mang": "Ray thường",
          "mau_sac": "U: Xanh · Nhíp: Ghi · Lá: Xanh", "ngang": 1500, "cao": 2290},
         {"product": "cua_keo", "cong_nghe": "Có lá", "mau": "6zem", "khoa": "giữa",
          "ray_mang": "khác",
          "mau_sac": "U: Xanh · Nhíp: Trắng · Lá: Xanh", "ngang": 6000, "cao": 2400},
         {"product": "cua_keo", "cong_nghe": "Không lá", "mau": "1.4ly", "khoa": "trái",
          "mau_sac": "U: kem · Nhíp: trắng", "ngang": 1600, "cao": 2150, "so_luong": 2},
         {"product": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
          "khoa": "phải", "ray_mang": "Máng treo", "ngang": 3000, "cao": 2200}]
r = client.post("/khach/tiep-nhan", data={"name": "Khách Sổ Xưởng", "phone": "0901000146",
                                          "units": json.dumps(units, ensure_ascii=False)},
                follow_redirects=False)
assert r.status_code == 303, f"intake returned {r.status_code}"
qid = int(r.headers["location"].rsplit("/", 1)[1])
assert [i["khoa"] for i in store.quote_items_for(qid)] == ["phải", None, "trái", None], \
    "only phải/trái on a cửa kéo may be stored"
assert [i["ray_mang"] for i in store.quote_items_for(qid)] == ["Ray thường", None, None, None]
q = store.get_quote(qid)
oid2 = store.create_order(q["customer_id"], "cua_keo", "Cửa kéo", 0)
store.snapshot_order_items_from_quote(oid2, qid)
doors = [i for i in store.order_items_for(oid2) if i["product"] != "khac"]
assert [i["khoa"] for i in doors] == ["phải", None, "trái", None], "chốt must copy khoa"
assert [i["ray_mang"] for i in doors] == ["Ray thường", None, None, None], "chốt must copy ray_mang"
print("3. wizard khoa and ray_mang → báo giá → đơn hàng OK")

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
             "U: Kem · Nhíp: Trắng · 0 lá", "U kem · 1.4ly: 2100 = <b>30 cây</b> × 2 = 60 cây",
             "<b>4600 + 1190</b> · ngang 1600 × 2 bộ", "TK trái · cao 2150"):
    assert want in sheet, f"sổ xưởng missing {want!r}"
assert sheet.count(" lá</b>") == 2, "không lá door must stay off sổ lá"
assert sheet.count("<p>Sơn tĩnh điện</p>") == 3, "1.4ly finish on each applicable slip"
assert "KV 380" not in sheet, "cửa cuốn must not reach the sổ xưởng"
assert "Chọn ngang làm" not in sheet and 'href="?pdf=1"' in sheet, "exact widths print directly"
print("6. sổ xưởng A4 sheet OK")

# 7. a đơn without cửa kéo says so ----------------------------------------------------
oid3 = store.create_order(cid, "cua_cuon", "Phí vận chuyển", 500_000)
assert "không có cửa kéo" in client.get(f"/don-hang/{oid3}/so-xuong").text
print("7. no cửa kéo → message OK")

# 8. Choose each two-cánh width before printing the slips -----------------------
xuan_cid = store.create_customer("Xuân Ô Môn", "0901000147", "KH")
xuan_oid = store.create_order(xuan_cid, "cua_keo", "Cửa kéo", 0)
xuan_id = store.add_order_item(xuan_oid, product="cua_keo", cong_nghe="Có lá", mau="1.4ly",
                               ngang_mm=2920, cao_mm=2650, ghi_chu="Lá kín, MÁNG TREO",
                               mau_sac="U: Xám · Nhíp: Xám · Lá: Xám")
xuan_path = f"/don-hang/{xuan_oid}/so-xuong"
xuan_field = f"ngang_lam_{xuan_id}"
picker = client.get(xuan_path).text
assert f'name="{xuan_field}"' in picker and 'value="" disabled selected' in picker
assert '<option value="2800">2.800 mm</option>' in picker
assert '<option value="3000">3.000 mm</option>' in picker
assert 'class="sx-grid"' not in picker and "Tải PDF sổ xưởng" not in picker
for invalid in ({}, {xuan_field: 2900}, {xuan_field: [2800, 3000]}):
    r = client.get(xuan_path, params={"pdf": 1, **invalid}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == f"{xuan_path}?chon=1"

for width, la, u, ray in ((2800, 48, 52, "4150 + 1095"), (3000, 52, 56, "4400 + 1070")):
    sheet = client.get(xuan_path, params={xuan_field: width}).text
    assert "Xuân Ô Môn" in sheet and "2920 x 2650 · Máng treo" in sheet
    assert f"Ngang làm {width} mm · 2 cánh × {width // 2} mm" in sheet
    assert f"Lá xám: 2550 = <b>{la} lá</b>" in sheet and f"U xám · 1.4ly: 2580 = <b>{u} cây</b>" in sheet
    assert f"<b>{ray}</b> · ngang 2920" in sheet
    assert sheet.count("<p>Sơn tĩnh điện</p>") == 4
    assert f'href="?pdf=1&amp;{xuan_field}={width}"' in sheet
    assert f'href="?chon=1&amp;{xuan_field}={width}"' in sheet
    edit = client.get(xuan_path, params={"chon": 1, xuan_field: width}).text
    assert f'<option value="{width}" selected>' in edit and 'class="sx-grid"' not in edit
assert store.get_order_item(xuan_id)["ngang_mm"] == 2920, "only the print uses the chosen width"

many_path = f"/don-hang/{oid2}/so-xuong"
pair = [store.add_order_item(oid2, product="cua_keo", cong_nghe="Có lá", mau="6zem",
                             ngang_mm=w, cao_mm=2400) for w in (2920, 3950)]
fields = [f"ngang_lam_{item_id}" for item_id in pair]
r = client.get(many_path, params={"pdf": 1, fields[0]: 3000, fields[1]: 3000}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"{many_path}?chon=1&{fields[0]}=3000"
sheet = client.get(many_path, params={fields[0]: 3000, fields[1]: 3800}).text
assert "Ngang làm 3000 mm · 2 cánh × 1500 mm" in sheet
assert "Ngang làm 3800 mm · 2 cánh × 1900 mm" in sheet
print("8. Operator chooses ngang làm per door and the print keeps each choice OK")

# 9. Máng treo comes from the door's note or its own phụ kiện -------------------
door_id = store.add_order_item(oid2, product="cua_keo", cong_nghe="Không lá", mau="6zem",
                               ngang_mm=1500, cao_mm=2300, khoa="phải", mau_sac="U: Trắng")
store.add_order_item(oid2, product="cua_keo", cong_nghe="Không lá", mau="8zem",
                     ngang_mm=1500, cao_mm=2300, khoa="trái", ghi_chu="Không dùng máng treo",
                     mau_sac="U: Kem")
store.set_order_item_phu_kien(door_id, [{"ten": "Máng treo", "sl": 1, "gia": 0}])
sheet = client.get(many_path, params={fields[0]: 3000, fields[1]: 3800}).text
assert "U trắng · 6zem: 2230" in sheet and "U kem · 8zem: 2250" in sheet
print("9. Máng treo height and sơn tĩnh điện on the workshop sheet OK")

# 10. Ray type is editable per door and overrides its legacy ghi chú -------------
ray_spec = {"loai_cua": "cua_keo", "cong_nghe": "Có lá", "mau": "1.4ly",
            "ngang": "2920", "cao": "2650", "mau_sac": "U: Xám · Nhíp: Xám · Lá: Xám"}
quote_path = f"/bao-gia/{qid}/hang-muc"
r = client.post(f"{quote_path}/moi", data={**ray_spec, "ray_mang": "Máng treo"}, follow_redirects=False)
assert r.status_code == 303
quote_door = store.quote_items_for(qid)[-1]
assert quote_door["ray_mang"] == "Máng treo"
quote_edit = f'{quote_path}/{quote_door["id"]}/sua'
form = client.get(quote_edit).text
assert 'name="ray_mang"' in form and 'ray_mang: "Máng treo"' in form
assert client.post(quote_edit, data={**ray_spec, "ray_mang": "Ray thường"}, follow_redirects=False).status_code == 303
assert store.get_quote_item(quote_door["id"])["ray_mang"] == "Ray thường"

order_path = f"/don-hang/{xuan_oid}/hang-muc"
edit_path = f"{order_path}/{xuan_id}/sua-cua"
form = client.get(edit_path).text
assert 'name="ray_mang"' in form and 'ray_mang: "Theo ghi chú/phụ kiện"' in form
for mode, note, cut_u, ray in (("Ray thường", "Máng treo", 2600, "4350 + 1075"),
                               ("Máng treo", "Không dùng máng treo", 2580, "4150 + 1095")):
    r = client.post(edit_path, data={**ray_spec, "ray_mang": mode, "ghi_chu": note}, follow_redirects=False)
    assert r.status_code == 303 and store.get_order_item(xuan_id)["ray_mang"] == mode
    assert f'ray_mang: "{mode}"' in client.get(edit_path).text
    sheet = client.get(xuan_path, params={xuan_field: 2800}).text
    assert f"2920 x 2650 · {mode}" in sheet and f"<b>{ray}</b>" in sheet
    assert f"U xám · 1.4ly: {cut_u} = <b>52 cây</b>" in sheet
r = client.post(edit_path, data=ray_spec, follow_redirects=False)
assert r.status_code == 303 and store.get_order_item(xuan_id)["ray_mang"] == "Máng treo"
r = client.post(edit_path, data={**ray_spec, "ray_mang": pricing.RAY_MANG_AUTO}, follow_redirects=False)
assert r.status_code == 303 and store.get_order_item(xuan_id)["ray_mang"] is None
r = client.post(f"{order_path}/cua-moi", data={**ray_spec, "ray_mang": "Máng treo"}, follow_redirects=False)
assert r.status_code == 303 and store.order_items_for(xuan_oid)[-1]["ray_mang"] == "Máng treo"
print("10. Quote and order forms save ray type, which controls the workshop print OK")
print("\nALL SỔ XƯỞNG SMOKE TESTS PASSED")

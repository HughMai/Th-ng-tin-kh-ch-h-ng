"""Smoke test: màu sắc is editable on the đơn hàng's "Sửa hạng mục / thêm dòng".

Khách đổi màu after chốt used to mean a màu nobody could change: the wizard
captured it, but Sửa cửa / + Thêm cửa / the free-line forms had no field. All
four now carry a free-text Màu (with palette suggestions), and a cửa kéo's
"U: xanh · Nhíp: trắng" round-trips untouched.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_mau_sac_don.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

import html

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"

DOOR = {"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
        "ngang": "3000", "cao": "2200"}

cid = store.create_customer("Khách Đổi Màu", "0901000077", "KH")
oid = store.create_order(cid, "cua_cuon", "Phí vận chuyển", 500_000)
door_id = store.add_order_item(oid, product="cua_cuon", cong_nghe=DOOR["cong_nghe"],
                               mau=DOOR["mau"], ngang_mm=3000, cao_mm=2200,
                               thanh_tien=8_000_000, mau_sac="kem", is_manual_price=False)
free_id = [i for i in store.order_items_for(oid) if i["product"] == "khac"][0]["id"]

# 1. Sửa cửa page shows the current màu, with palette suggestions ----------------
form = client.get(f"/don-hang/{oid}/hang-muc/{door_id}/sua-cua").text
assert 'name="mau_sac"' in form and 'value="kem"' in form, "Sửa cửa must prefill the màu"
assert 'id="mau-sac-list"' in form and 'value="ghi sần"' in form, "màu suggestions missing"
print("1. Sửa cửa shows the current màu + suggestions OK")

# 2. re-spec with a new màu → saved, price path untouched -------------------------
r = client.post(f"/don-hang/{oid}/hang-muc/{door_id}/sua-cua",
                data={**DOOR, "mau_sac": "  ghi sần "}, follow_redirects=False)
assert r.status_code == 303, f"sua-cua POST returned {r.status_code}"
it = store.get_order_item(door_id)
assert it["mau_sac"] == "Ghi sần", f"màu not saved: {it['mau_sac']!r}"
assert it["cao_mm"] == 2200 and it["thanh_tien"] > 0, "re-spec broke the door line"
assert "Ghi sần" in client.get(f"/don-hang/{oid}").text, "new màu must show on the đơn"
print("2. Sửa cửa saves a changed màu OK")

# 3. cửa kéo multi-part màu round-trips through the edit page ---------------------
keo = "U: xanh · Nhíp: trắng"
r = client.post(f"/don-hang/{oid}/hang-muc/{door_id}/sua-cua",
                data={**DOOR, "mau_sac": keo}, follow_redirects=False)
keo_shown = "U: Xanh · Nhíp: Trắng"  # read back starting uppercase (23/11/2026)
assert store.get_order_item(door_id)["mau_sac"] == keo_shown
form = client.get(f"/don-hang/{oid}/hang-muc/{door_id}/sua-cua").text
assert f'value="{html.escape(keo_shown)}"' in form or f'value="{keo_shown}"' in form, \
    "multi-part màu must prefill verbatim"
print("3. cửa kéo 'U: … · Nhíp: …' round-trips OK")

# 4. + Thêm cửa carries màu --------------------------------------------------------
before = {i["id"] for i in store.order_items_for(oid)}
r = client.post(f"/don-hang/{oid}/hang-muc/cua-moi",
                data={**DOOR, "mau_sac": "trắng"}, follow_redirects=False)
assert r.status_code == 303, f"cua-moi POST returned {r.status_code}"
new = [i for i in store.order_items_for(oid) if i["id"] not in before]
assert len(new) == 1 and new[0]["mau_sac"] == "Trắng", "+ Thêm cửa must save màu"
print("4. + Thêm cửa saves màu OK")

# 5. free line: inline edit sets and clears màu -----------------------------------
det = client.get(f"/don-hang/{oid}").text
assert f'/hang-muc/{free_id}/sua"' in det and det.count('name="mau_sac"') >= 2, \
    "free-line edit + thêm dòng form must both offer màu"
r = client.post(f"/don-hang/{oid}/hang-muc/{free_id}/sua",
                data={"description": "Tay nắm", "so_luong": "2", "thanh_tien": "300.000",
                      "mau_sac": "đen"}, follow_redirects=False)
assert r.status_code == 303
it = store.get_order_item(free_id)
assert it["mau_sac"] == "Đen" and it["so_luong"] == 2 and it["thanh_tien"] == 300_000
client.post(f"/don-hang/{oid}/hang-muc/{free_id}/sua",
            data={"description": "Tay nắm", "so_luong": "2", "thanh_tien": "300.000",
                  "mau_sac": ""}, follow_redirects=False)
assert store.get_order_item(free_id)["mau_sac"] is None, "blank màu must clear it"
print("5. free-line edit sets + clears màu OK")

# 6. + Thêm dòng (free) carries màu; omitting it still works ----------------------
before = {i["id"] for i in store.order_items_for(oid)}
client.post(f"/don-hang/{oid}/hang-muc/moi",
            data={"description": "Ổ khóa", "so_luong": "1", "thanh_tien": "250.000",
                  "mau_sac": "vàng đồng"}, follow_redirects=False)
client.post(f"/don-hang/{oid}/hang-muc/moi",
            data={"description": "Phí lắp", "so_luong": "1", "thanh_tien": "200.000"},
            follow_redirects=False)
new = sorted((i for i in store.order_items_for(oid) if i["id"] not in before),
             key=lambda i: i["id"])
assert [i["mau_sac"] for i in new] == ["Vàng đồng", None], [i["mau_sac"] for i in new]
print("6. + Thêm dòng saves màu (optional) OK")

# 7. báo giá calculator carries màu too (24/11/2026: a cửa added there printed none) --
qid = store.create_quote_header(cid)
assert 'name="mau_sac"' in client.get(f"/bao-gia/{qid}/hang-muc/moi").text, "Thêm hạng mục: no màu"
assert 'name="mau_sac"' in client.get(f"/bao-gia/{qid}").text, "báo giá's + Thêm cửa box: no màu"
r = client.post(f"/bao-gia/{qid}/hang-muc/moi", data={**DOOR, "mau_sac": " xám xingfa "},
                follow_redirects=False)
assert r.status_code == 303, f"báo giá hang-muc/moi POST returned {r.status_code}"
qi = store.quote_items_for(qid)[0]
assert qi["mau_sac"] == "Xám xingfa", f"báo giá + Thêm cửa must save màu: {qi['mau_sac']!r}"
assert 'value="Xám xingfa"' in client.get(f"/bao-gia/{qid}/hang-muc/{qi['id']}/sua").text
client.post(f"/bao-gia/{qid}/hang-muc/{qi['id']}/sua", data={**DOOR, "mau_sac": "trắng"},
            follow_redirects=False)
assert store.get_quote_item(qi["id"])["mau_sac"] == "Trắng", "báo giá Sửa must save màu"
print("7. báo giá + Thêm cửa / Sửa save màu OK")

print("\nAll đơn hàng màu sắc smoke tests passed.")

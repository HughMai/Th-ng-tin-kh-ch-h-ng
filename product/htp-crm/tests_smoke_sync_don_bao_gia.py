"""Smoke test: a đơn hàng edited after chốt carries its báo giá with it (đơn #138).

1. Sửa cửa on the đơn (re-measured, new price) -> the báo giá's cửa, phụ kiện
   and Tổng match the đơn.
2. A line without kích thước added on the đơn -> chi phí khác on the báo giá.
3. VAT / làm tròn on the đơn -> the báo giá prints the same Tổng.
4. The báo giá's chốt date (updated_at) never moves.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.
Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_sync_don_bao_gia.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["BOT_URL"] = ""

from fastapi.testclient import TestClient

import app
import pricing
import store

client = TestClient(app.app)
assert client.post("/login", data={"password": "test-pass-123"},
                   follow_redirects=False).status_code == 303


def tong(q: dict) -> int:
    return pricing.tong_tien(q["value_vnd"], bool(q["apply_vat"]), q.get("lam_tron"))[2]


def in_sync(oid: int, qid: int) -> dict:
    q, o = store.get_quote(qid), store.get_order(oid)
    assert tong(q) == o["value_vnd"], (tong(q), o["value_vnd"])
    return q


cid = store.create_customer("Anh Sáu", "1234567802", "KH")
qid = store.create_quote_header(cid, accessories="Công tháo lắp x1 =300000", apply_vat=False)
store.add_quote_item(qid, "cua_keo", "Không lá", "6zem", 3850, 2600, 5_005_000, True,
                     mau_sac="U: Xanh · Nhíp: Ghi", ray_mang="Máng treo",
                     phu_kien=[{"ten": "Khóa", "sl": 1, "gia": 200_000}])
assert client.post(f"/bao-gia/{qid}/trang-thai", data={"trang_thai": "won"},
                   follow_redirects=False).status_code == 303
oid = store.get_quote(qid)["order_id"]
chot_at = store.get_quote(qid)["updated_at"]
in_sync(oid, qid)

# ---- 1. re-measured cửa on the đơn -----------------------------------------------
door = next(i for i in store.order_items_for(oid) if i["product"] == "cua_keo")
assert door["ray_mang"] == "Máng treo"
store.update_order_item_door(door["id"], "cua_keo", "Không lá", "6zem", 3150, 2600,
                             3_500_000, True, mau_sac="U: Xanh · Nhíp: Ghi", ray_mang="Ray thường")
store.set_order_item_phu_kien(door["id"], [{"ten": "Khóa", "sl": 2, "gia": 150_000}])
q = in_sync(oid, qid)
[it] = store.quote_items_for(qid)
assert (it["ngang_mm"], it["thanh_tien"], it["mau_sac"]) == (3150, 3_500_000, "U: Xanh · Nhíp: Ghi"), it
assert it["ray_mang"] == "Ray thường"
assert pricing.phu_kien_of(it) == [{"ten": "Khóa", "sl": 2, "gia": 150_000, "thanh_tien": 300_000}]
assert q["value_vnd"] == 3_500_000 + 300_000 + 300_000, q["value_vnd"]
print("1. sửa cửa on the đơn -> báo giá follows OK")

# ---- 2. a line without kích thước -> chi phí khác --------------------------------
store.add_order_item(oid, description="Vận chuyển, lắp đặt", thanh_tien=450_000, so_luong=3,
                     don_gia=150_000)
q = in_sync(oid, qid)
assert "Vận chuyển  lắp đặt x3 =150000" in q["accessories"], q["accessories"]
print("2. chi phí khác added on the đơn -> báo giá OK")

# ---- 3. VAT + làm tròn -----------------------------------------------------------
store.set_order_vat(oid, True)
store.set_order_lam_tron(oid, "len:100000")
q = in_sync(oid, qid)
assert q["apply_vat"] == 1, q
print("3. VAT / làm tròn on the đơn -> same Tổng on báo giá OK")

# ---- 4. chốt date untouched; deleting a line still syncs --------------------------
extra = next(i for i in store.order_items_for(oid) if i.get("description") == "Vận chuyển, lắp đặt")
store.delete_order_item(extra["id"])
q = in_sync(oid, qid)
assert "Vận chuyển" not in (q["accessories"] or "")
assert q["updated_at"] == chot_at, (q["updated_at"], chot_at)
print("4. chốt date kept, xóa hạng mục syncs OK")

print("ALL SYNC ĐƠN ↔ BÁO GIÁ SMOKE TESTS PASSED")

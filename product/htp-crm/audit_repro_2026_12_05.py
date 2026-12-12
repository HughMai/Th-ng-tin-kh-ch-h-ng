"""Money-path audit repros (2026-12-05). NOT part of the green suite on purpose.

Each check asserts the CORRECT behaviour, so it prints FAIL while the bug exists.
Throwaway temp SQLite DB only — never touches data/htp.db.
Run: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe audit_repro_2026_12_05.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_audit_")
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


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")


def chot(cid, cong, apply_vat=False, phu_kien=None):
    qid = store.create_quote_header(cid, apply_vat=apply_vat)
    store.add_quote_item(qid, "cua_keo", "Không lá", "6zem", 3000, 2500, cong, True,
                         phu_kien=phu_kien or [])
    assert client.post(f"/bao-gia/{qid}/trang-thai", data={"trang_thai": "won"},
                       follow_redirects=False).status_code == 303
    return qid, store.get_quote(qid)["order_id"]


# ---- R1: phụ kiện edited inline on the đơn -> báo giá Tổng drifts from đơn ----------
cid = store.create_customer("Audit R1", "0900000001", "KH")
qid, oid = chot(cid, 5_000_000, phu_kien=[{"ten": "Khóa", "sl": 1, "gia": 350_000}])
kid = next(i for i in store.order_items_for(oid) if i.get("parent_id"))
# The đơn page's inline form posts description / so_luong / thanh_tien (line total), no don_gia.
r = client.post(f"/don-hang/{oid}/hang-muc/{kid['id']}/sua",
                data={"description": "Khóa", "so_luong": "3", "thanh_tien": "1.000.000"},
                follow_redirects=False)
assert r.status_code == 303
q, o = store.get_quote(qid), store.get_order(oid)
tq = pricing.tong_tien(q["value_vnd"], bool(q["apply_vat"]), q.get("lam_tron"))[2]
check("R1 sync phụ kiện SL3 x 1.000.000", tq == o["value_vnd"],
      f"báo giá Tổng {tq:,} vs đơn {o['value_vnd']:,}")

# ---- R2: phiếu tính tiền with VAT + làm tròn prints rows that don't add up ---------
cid = store.create_customer("Audit R2", "0900000002", "KH")
qid, oid = chot(cid, 10_123_000, apply_vat=True)
assert client.post(f"/don-hang/{oid}/lam-tron", data={"lam_tron": "xuong:100000"},
                   follow_redirects=False).status_code == 303
o = store.get_order(oid)
html = client.get(f"/don-hang/{oid}/hoa-don").text
printed = all(s in html for s in ("10.123.000", "1.012.300", f"{o['value_vnd']:,}".replace(",", ".")))
check("R2 phiếu VAT+làm tròn adds up", "Làm tròn" in html or not printed,
      f"prints Cộng 10.123.000 + VAT 1.012.300 (=11.135.300) but TỔNG {o['value_vnd']:,}, "
      f"no Làm tròn row")

html = client.get(f"/don-hang/{oid}/bien-nhan").text
printed = all(s in html for s in ("1.012.300", f"{o['value_vnd']:,}".replace(",", ".")))
check("R2b biên nhận VAT+làm tròn adds up", "Làm tròn" in html or not printed,
      "VAT row printed next to a rounded TỔNG with no Làm tròn row")

# ---- R3: typed tổng's difference survives a hạng mục delete --------------------------
cid = store.create_customer("Audit R3", "0900000003", "KH")
qid, oid = chot(cid, 8_800_000)
store.add_order_item(oid, description="Lắp đặt", thanh_tien=1_200_000)
assert client.post(f"/don-hang/{oid}/lam-tron", data={"lam_tron": "", "lam_tron_tay": "9.500.000"},
                   follow_redirects=False).status_code == 303
assert store.get_order(oid)["value_vnd"] == 9_500_000
door = next(i for i in store.order_items_for(oid) if i["product"] == "cua_keo")
client.post(f"/don-hang/{oid}/hang-muc/{door['id']}/xoa", follow_redirects=False)
v = store.get_order(oid)["value_vnd"]
check("R3 typed tổng after deleting the cửa", v == 1_200_000,
      f"đơn now 1.200.000 of lines but value {v:,} (the -500.000 typed for a 10tr đơn still applies)")

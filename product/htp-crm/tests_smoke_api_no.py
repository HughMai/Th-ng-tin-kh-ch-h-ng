"""Smoke test for GET /api/no + POST /api/no/tra — Sổ Thu Chi's "trừ nợ".

Sổ Thu Chi lists everyone still owing, a person picks the right đơn / đại lý,
and the payment is written here. What would quietly cost the family money if it
regressed: the same payment taken off twice (double tap / retry), a payment
landing on a ĐL's order (invisible to /api/thu, so it vanishes from the sổ),
and the endpoints being reachable from the internet through Caddy.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_api_no.py
"""
import os
import sqlite3
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_no_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["THUCHI_TOKEN"] = "test-thuchi-token"

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
HDR = {"X-Thuchi-Token": "test-thuchi-token"}
DAY = "2026-11-21"

# ---- seed: two "anh Tuấn" owing, one paid-off đơn, one đại lý owing ----------
tuan_cr = store.create_customer("Anh Tuấn", "0909000639", "KH", address="Cái Răng")
o_cr = store.create_order(tuan_cr, "cua_cuon", "Cửa cuốn 2 bộ", 30_000_000)
store.add_order_payment(o_cr, "coc", 10_000_000, "2026-11-01", "tiền mặt")
tuan_nk = store.create_customer("Anh Tuấn", "0909000777", "KH", address="Ninh Kiều")
o_nk = store.create_order(tuan_nk, "cua_keo", "Cửa kéo", 15_000_000)
done = store.create_customer("Chị Mai", "0909000111", "KH")
o_done = store.create_order(done, "cua_cuon", "Đã trả đủ", 5_000_000)
store.add_order_payment(o_done, "thanh_toan", 5_000_000, "2026-11-02", "tiền mặt")
dl = store.create_customer("Đại lý Phát", "0909000222", "DL", address="Bình Thủy")
store.add_debt_entry(dl, "charge", 40_000_000, "2026-11-01", "Lấy hàng")
store.add_debt_entry(dl, "payment", 10_000_000, "2026-11-05", "Trả", method="tiền mặt")
dl_order = store.create_order(dl, "cua_keo", "Cửa kéo đại lý", 8_000_000)

# ---- the gate: token, and never through Caddy ---------------------------------
assert client.get("/api/no").status_code == 403, "no token must be refused"
assert client.get("/api/no", headers={"X-Thuchi-Token": "sai"}).status_code == 403
r = client.get("/api/no", headers={**HDR, "X-Forwarded-For": "1.2.3.4"})
assert r.status_code == 403, "a call that came through Caddy (X-Forwarded-For) must be refused"

# ---- who owes -----------------------------------------------------------------
r = client.get("/api/no", headers=HDR)
assert r.status_code == 200, f"GET /api/no -> {r.status_code} {r.text}"
rows = r.json()["no"]
by_target = {x["target"]: x for x in rows}
assert set(by_target) == {f"o{o_cr}", f"o{o_nk}", f"d{dl}"}, \
    f"expected the two open đơn + the đại lý, got {sorted(by_target)}"
assert by_target[f"o{o_cr}"]["balance_vnd"] == 20_000_000
assert by_target[f"o{o_cr}"]["address"] == "Cái Răng"
assert by_target[f"d{dl}"]["balance_vnd"] == 30_000_000 and by_target[f"d{dl}"]["type"] == "DL"
assert by_target[f"o{o_cr}"]["phone_tail"] == "639", "only the last 3 phone digits go out"
assert "0909000639" not in r.text, "a full phone number must never leave the CRM here"
assert [x["balance_vnd"] for x in rows] == sorted((x["balance_vnd"] for x in rows), reverse=True)


def tra(**form):
    data = {"kind": "thanh_toan", "method": "Chuyển khoản", "pay_date": DAY,
            "note": "Sổ Thu Chi · Ba Mẹ", **form}
    return client.post("/api/no/tra", data=data, headers=HDR)


# ---- bad input -----------------------------------------------------------------
assert tra(target=f"o{o_cr}", amount_vnd="", ref="ref-00000001").status_code == 400
assert tra(target=f"o{o_cr}", amount_vnd="5000000", ref="x").status_code == 400
assert tra(target=f"o{o_cr}", amount_vnd="5000000", ref="ref-00000001",
           pay_date="21/11/2026").status_code == 400
r = client.post("/api/no/tra", data={"target": f"o{o_cr}", "amount_vnd": "1", "pay_date": DAY,
                                     "ref": "ref-00000001"},
                headers={**HDR, "X-Forwarded-For": "1.2.3.4"})
assert r.status_code == 403, "taking money off from outside must be refused"
assert tra(target="o999999", amount_vnd="1000000", ref="ref-00000002").status_code == 404
assert tra(target="zzz", amount_vnd="1000000", ref="ref-00000003").status_code == 404
assert tra(target=f"o{o_done}", amount_vnd="1000000", ref="ref-00000004").status_code == 404, \
    "a đơn that owes nothing must not take a payment"
assert tra(target=f"o{dl_order}", amount_vnd="1000000", ref="ref-00000005").status_code == 404, \
    "a ĐL's order must be refused: its money belongs in debt_entries, or /api/thu never shows it"
assert store.order_paid(o_cr) == 10_000_000, "a refused call must not have written anything"

# ---- a KH payment, then the same tap again ---------------------------------------
r = tra(target=f"o{o_cr}", amount_vnd="5000000", ref="ref-tuan-0001")
assert r.status_code == 200, f"POST /api/no/tra -> {r.status_code} {r.text}"
assert r.json() == {"name": "Anh Tuấn", "balance_vnd": 15_000_000}, r.json()
r = tra(target=f"o{o_cr}", amount_vnd="5000000", ref="ref-tuan-0001")
assert r.status_code == 200 and r.json() == {"duplicate": True}, "a repeat must be a no-op"
r = tra(target=f"d{dl}", amount_vnd="5000000", ref="ref-tuan-0001")
assert r.json() == {"duplicate": True}, "the same key must not land on a second customer either"
assert store.get_order(o_cr)["balance_vnd"] == 15_000_000, "the money was taken off twice"

r = tra(target=f"o{o_nk}", kind="coc", amount_vnd="3000000", method="Tiền mặt", ref="ref-tuan-0002")
assert r.status_code == 200 and r.json()["balance_vnd"] == 12_000_000
pays = store.order_payments_for(o_nk)
assert [(p["kind"], p["amount_vnd"], p["method"], p["ref"]) for p in pays] == \
    [("coc", 3_000_000, "Tiền mặt", "ref-tuan-0002")], pays

# ---- a ĐL payment goes to the công nợ ledger -----------------------------------------
r = tra(target=f"d{dl}", amount_vnd="30000000", ref="ref-dl-000001")
assert r.status_code == 200 and r.json() == {"name": "Đại lý Phát", "balance_vnd": 0}, r.json()
assert tra(target=f"d{dl}", amount_vnd="1000000", ref="ref-dl-000002").status_code == 404, \
    "a đại lý who owes nothing must not take a payment"

# ---- everything written reads back through /api/thu, once --------------------------
thu = client.get(f"/api/thu?tu={DAY}&den={DAY}", headers=HDR).json()["thu"]
assert sorted((x["name"], x["kind"], x["amount_vnd"]) for x in thu) == [
    ("Anh Tuấn", "coc", 3_000_000), ("Anh Tuấn", "thanh_toan", 5_000_000),
    ("Đại lý Phát", "thanh_toan", 30_000_000)], thu
assert f"d{dl}" not in {x["target"] for x in store.open_debts()}, "a cleared đại lý leaves the list"

# ---- bớt lẻ: 1.530.000đ for a 1.532.500đ đơn is trả đủ ------------------------------------
le = store.create_customer("Chị Lẻ", "0909000333", "KH")
o_le = store.create_order(le, "cua_cuon", "Cửa cuốn")
store.add_order_item(o_le, "Cửa cuốn", 1_532_500)
row = {x["target"]: x for x in client.get("/api/no", headers=HDR).json()["no"]}[f"o{o_le}"]
assert row["du_vnd"] == [1_530_000, 1_532_000], row
r = tra(target=f"o{o_le}", amount_vnd="1530000", ref="ref-le-000001")
assert r.json() == {"name": "Chị Lẻ", "balance_vnd": 0}, r.json()
o = store.get_order(o_le)
assert (o["lam_tron"], o["value_vnd"], o["balance_vnd"]) == ("xuong:10000", 1_530_000, 0), o
assert f"o{o_le}" not in {x["target"] for x in store.open_debts()}, "a bớt lẻ đơn leaves the list"
thu = client.get(f"/api/thu?tu={DAY}&den={DAY}", headers=HDR).json()["thu"]
assert ("Chị Lẻ", 1_530_000) in {(x["name"], x["amount_vnd"]) for x in thu}, \
    "the sổ gets the money that came in, not the bill"
for paid, left in ((1_531_000, 1_500), (1_500_000, 32_500)):  # not a rounded tổng / too short
    oid = store.create_order(le, "cua_cuon", "Cửa cuốn")
    store.add_order_item(oid, "Cửa cuốn", 1_532_500)
    r = tra(target=f"o{oid}", amount_vnd=str(paid), ref=f"ref-le-{paid}")
    assert r.json()["balance_vnd"] == left and store.get_order(oid)["lam_tron"] is None, (paid, r.json())
lump = store.create_order(le, "cua_cuon", "Đơn cũ")  # an old đơn: a typed value, no hạng mục
with store._connect() as db:
    db.execute("UPDATE orders SET value_vnd = 1532500 WHERE id = ?", (lump,))
assert store.lam_tron_du(store.get_order(lump)) == {}, "no hạng mục = no tổng to round"
# the báo giá follows the rounding but keeps its chốt date (báo cáo reads updated_at)
q_le = store.create_quote_header(le, "", None, "", "", apply_vat=False)
o_q = store.create_order(le, "cua_cuon", "Cửa cuốn", quote_id=q_le)
store.add_order_item(o_q, "Cửa cuốn", 2_347_500)
with store._connect() as db:
    db.execute("UPDATE quotes SET status = 'won', updated_at = '2026-10-15 03:00:00' WHERE id = ?",
               (q_le,))
assert tra(target=f"o{o_q}", amount_vnd="2340000", ref="ref-le-000002").json()["balance_vnd"] == 0
q = store.get_quote(q_le)
assert (q["lam_tron"], q["updated_at"]) == ("xuong:10000", "2026-10-15 03:00:00"), q

# ---- the unique index itself (the race the pre-check can't see) ----------------------
try:
    store.add_order_payment(o_nk, "thanh_toan", 1_000, DAY, "", "", ref="ref-tuan-0002")
    raise AssertionError("a second payment with the same ref must be refused by the db")
except sqlite3.IntegrityError:
    pass
store.add_order_payment(o_nk, "thanh_toan", 1_000, DAY)  # NULL refs never collide
store.add_order_payment(o_nk, "thanh_toan", 1_000, DAY)

print("ALL /api/no SMOKE TESTS PASSED")

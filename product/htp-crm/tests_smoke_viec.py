"""Smoke test: "+ Thêm việc" on Hôm nay — a khách calls about a cửa kẹt, remote,
motor; the family books tên / SĐT / địa chỉ / việc / ngày + giờ and it lands in
the "Việc đã hẹn" column, by ngày then giờ, with Gọi / Zalo / Chỉ đường / Xong.

A việc is a reminders row with a giờ hẹn (due_time) and its own địa chỉ
(dia_chi), so plain nhắc keep their own column untouched. A booked việc is
edited on /viec/{id}; Tính tiền links it to its own đã-giao đơn hàng (order_id),
where the remote / motor / phụ kiện / công lines and thanh toán live.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_viec.py
"""
import datetime
import os
import sqlite3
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

today = store.today_vn()


def _in(n: int) -> str:
    return (datetime.date.fromisoformat(today) + datetime.timedelta(days=n)).isoformat()


def _add(**kw):
    data = {"name": "Anh Tư", "phone": "0907000111", "address": "", "viec": "Sửa motor",
            "due_date": today, "due_time": "09:00", **kw}
    return client.post("/viec", data=data, follow_redirects=False)


def _task_count(body: str) -> str:
    return body.split('<div class="stat-card"><div class="n">')[1].split("<")[0]


def _viec_col(body: str) -> str:
    start = body.index("Việc đã hẹn")
    end = body.find('<div class="board-col accent-', start)  # the next column
    return body[start:end if end != -1 else None]


# ---- 1. the form is on Hôm nay, even when there is nothing to do -------------
body = client.get("/").text
assert "Hôm nay không có việc cần làm" in body
assert 'action="/viec"' in body and "+ Thêm việc" in body, "no Thêm việc form on the empty page"
assert all(f'<option value="{v}">' in body for v in ("Sửa cửa", "Kiểm tra remote", "Sửa motor"))
print("1. Thêm việc form on empty Hôm nay OK")

# ---- 2. a new khách: card + customer created, counted as today's work ----------
r = _add(address="12 Trần Phú, Ninh Kiều")
assert r.status_code == 303 and r.headers["location"] == "/", f"{r.status_code} {r.text}"
tu = store.find_customer_by_phone("0907000111")
assert tu and tu["name"] == "Anh Tư" and tu["address"] == "12 Trần Phú, Ninh Kiều", tu
body = client.get("/").text
col = _viec_col(body)
assert '<span class="chip">Hôm nay · 09:00</span>' in col, col
assert "Sửa motor — Đ/c: 12 Trần Phú, Ninh Kiều" in col
assert app.views.maps_url("12 Trần Phú, Ninh Kiều").replace("&", "&amp;") in col, "no Chỉ đường"
assert 'href="tel:0907000111"' in col, "no Gọi"
assert _task_count(body) == "1", "today's việc is not counted"
assert "Nhắc hôm nay" not in body, "a việc leaked into the Nhắc column"
print("2. new khách việc lands in Việc đã hẹn, counted OK")

# ---- 3. same khách again at another address: one card, address not rewritten --
r = _add(address="Kho 5 Võ Văn Kiệt", viec="Kiểm tra remote", due_time="07:30")
assert r.status_code == 303
assert len(store.list_customers(q="0907000111")) == 1, "a second card was minted"
assert store.get_customer(tu["id"])["address"] == "12 Trần Phú, Ninh Kiều", "address overwritten"
col = _viec_col(client.get("/").text)
assert "Kiểm tra remote — Đ/c: Kho 5 Võ Văn Kiệt" in col, "việc lost its own address"
assert col.index("07:30") < col.index("09:00"), "not sorted by giờ"
print("3. repeat khách reuses the card, việc keeps its own address OK")

# ---- 4. no address typed → the khách's address on file ------------------------
_add(viec="Sửa cửa", due_time="15:00")
assert "Sửa cửa — Đ/c: 12 Trần Phú, Ninh Kiều" in _viec_col(client.get("/").text)
print("4. blank address falls back to the khách's OK")

# ---- 5. tomorrow / later: shown with the day, not counted for today -----------
_add(name="Chị Năm", phone="0907000222", address="Cái Răng", due_date=_in(1), due_time="08:30")
_add(name="Chú Bảy", phone="0907000333", due_date=_in(3), due_time="10:00")
body = client.get("/").text
col = _viec_col(body)
assert '<span class="chip dl">Ngày mai · 08:30</span>' in col
d3 = datetime.date.fromisoformat(_in(3))
thu = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")[d3.weekday()]
assert f'<span class="chip kh">{thu} {d3:%d/%m} · 10:00</span>' in col
assert "chưa có địa chỉ" in col, "Chú Bảy has no address anywhere"
assert col.index("15:00") < col.index("Ngày mai"), "not sorted by ngày first"
assert _task_count(body) == "3", "only today's 3 việc count"
print("5. later việc shown with the day, not counted OK")

# ---- 6. overdue: flagged, still counted ---------------------------------------
store.create_reminder(tu["id"], _in(-1), "Thay lá", due_time="16:00")
body = client.get("/").text
assert f'Quá hẹn {datetime.date.fromisoformat(_in(-1)):%d/%m} · 16:00' in _viec_col(body)
assert _task_count(body) == "4"
print("6. overdue việc flagged and counted OK")

# ---- 7. plain nhắc stay in Nhắc hôm nay, not in Việc --------------------------
store.create_reminder(tu["id"], today, "gọi lại báo giá")
body = client.get("/").text
assert "Nhắc hôm nay" in body and "gọi lại báo giá" not in _viec_col(body)
assert [x["note"] for x in store.reminders_due(today)] == ["gọi lại báo giá"]
print("7. untimed nhắc keep their own column OK")

# ---- 8. junk is refused, nothing saved -----------------------------------------
before = len(store.viec_open())
for bad in ({"due_time": "25:00"}, {"due_time": ""}, {"due_date": "2026-13-45"},
            {"due_date": "20261124"}, {"phone": ""}, {"name": "  "}, {"viec": ""}):
    r = _add(**bad)
    assert r.status_code == 400, f"{bad} accepted: {r.status_code}"
assert len(store.viec_open()) == before
assert _add(due_time="08:15:00").status_code == 303, "HH:MM:SS from a browser refused"
print("8. bad ngày/giờ/tên/SĐT/việc refused OK")

# ---- 9. Xong closes it and logs a touch ----------------------------------------
vid = next(v["id"] for v in store.viec_open() if v["note"] == "Sửa motor" and v["due_time"] == "09:00")
r = client.post(f"/nhac/{vid}/xong", data={"next": "/"}, follow_redirects=False)
assert r.status_code == 303 and vid not in [v["id"] for v in store.viec_open()]
assert any(t["kind"] == "nhac_xong" and t["detail"] == "Sửa motor"
           for t in store.list_touches(tu["id"])), "no care-log entry"
print("9. Xong closes the việc OK")

# ---- 10. the khách page shows the giờ ------------------------------------------
assert "Kiểm tra remote — " + app.views.fmt_date(today) + " 07:30" in client.get(f"/khach/{tu['id']}").text
print("10. khách page shows việc with giờ OK")

# ---- 11. the việc page: who / where / when, sửa, tính tiền ----------------------
vid = next(v["id"] for v in store.viec_open() if v["note"] == "Kiểm tra remote")
assert f'href="/viec/{vid}"' in _viec_col(client.get("/").text), "no Sửa · Tính tiền on the card"
page = client.get(f"/viec/{vid}").text
assert f'href="/khach/{tu["id"]}/sua?next=/viec/{vid}"' in page, "no Sửa thông tin khách"
assert all(s in page for s in ('value="Kiểm tra remote"', 'value="07:30"', 'value="Kho 5 Võ Văn Kiệt"'))
assert ' min="' not in page, "an overdue việc must stay editable"
assert f'action="/viec/{vid}/tinh-tien"' in page and "Chưa tính tiền" in page
assert client.get(f"/viec/{store.reminders_due(today)[0]['id']}").status_code == 404, "a nhắc is not a việc"
assert client.get("/viec/99999").status_code == 404
print("11. việc page renders, linked from the card OK")

# ---- 11b. Chép cho thợ: the việc as text to paste to the thợ, on card + page ----
import html as _html
want = "\n".join(["Việc: Kiểm tra remote", "Khách: Anh Tư", "SĐT: 0907000111",
                  "Đ/c: Kho 5 Võ Văn Kiệt", "Bản đồ: " + app.views.maps_url("Kho 5 Võ Văn Kiệt"),
                  f"Hẹn: {datetime.date.fromisoformat(today):%d/%m} lúc 07:30"])
for where in (page, _viec_col(client.get("/").text)):
    copies = [_html.unescape(c.split('"')[0]) for c in where.split('data-copy="')[1:]]
    assert want in copies, copies
print("11b. Chép cho thợ text on card + việc page OK")

# ---- 12. sửa: ngày giờ / địa chỉ / nội dung; the khách form comes back here ------
r = client.post(f"/viec/{vid}", data={"viec": "Thay remote 2 nút", "address": "Kho 7 Võ Văn Kiệt",
                                       "due_date": _in(2), "due_time": "13:45"}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/"
v = store.get_viec(vid)
assert (v["note"], v["due_date"], v["due_time"], v["address"]) == \
    ("Thay remote 2 nút", _in(2), "13:45", "Kho 7 Võ Văn Kiệt"), v
for bad in ({"viec": "x", "due_date": _in(2), "due_time": "99:00"},
            {"viec": " ", "due_date": _in(2), "due_time": "10:00"},
            {"viec": "x", "due_date": "2026-02-30", "due_time": "10:00"}):
    assert client.post(f"/viec/{vid}", data=bad).status_code == 400, bad
assert client.post("/viec/99999", data={"viec": "x", "due_date": today, "due_time": "10:00"}).status_code == 404
assert store.get_viec(vid)["due_time"] == "13:45", "a refused edit changed the việc"
r = client.post(f"/khach/{tu['id']}/sua", data={
    "name": "Anh Tư Bình Thủy", "phone": "0907000111", "type": "KH", "source": "khac",
    "address": "12 Trần Phú, Ninh Kiều", "next": f"/viec/{vid}"}, follow_redirects=False)
assert r.headers["location"] == f"/viec/{vid}" and store.get_viec(vid)["customer_name"] == "Anh Tư Bình Thủy"
print("12. sửa việc + sửa khách from the việc OK")

# ---- 13. Tính tiền: one đơn per việc, đã giao, off the xưởng lists -----------------
r = client.post(f"/viec/{vid}/tinh-tien", follow_redirects=False)
oid = int(r.headers["location"].rsplit("/", 1)[1])
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}"
o = store.get_order(oid)
assert (o["customer_id"], o["product"], o["stage"], o["install_date"], o["dia_chi"], o["description"]) == \
    (tu["id"], "khac", "dang_lap", _in(2), "Kho 7 Võ Văn Kiệt", "Thay remote 2 nút"), o
assert client.post(f"/viec/{vid}/tinh-tien", follow_redirects=False).headers["location"] == \
    f"/don-hang/{oid}", "a second tap made a second đơn"
off = store.orders_active() + store.orders_install_due(_in(30)) + store.orders_for_digest()
assert oid not in [x["id"] for x in off], "the việc's đơn landed on a xưởng list"
assert '<details class="card" open><summary>Sửa hạng mục / thêm dòng' in client.get(f"/don-hang/{oid}").text
assert client.post("/viec/99999/tinh-tien", follow_redirects=False).status_code == 404
print("13. Tính tiền makes one đã-giao đơn, off Tiến độ / Lắp hôm nay / Zalo OK")

# ---- 14. lines + thanh toán: card total, việc page, Sổ Thu Chi feed ---------------
client.post(f"/don-hang/{oid}/hang-muc/moi", data={"description": "Remote bán lẻ", "so_luong": 2,
                                                   "thanh_tien": "700.000"})
client.post(f"/don-hang/{oid}/hang-muc/moi", data={"description": "Công sửa", "thanh_tien": "200.000"})
assert f"Đơn #{oid} · 900.000đ" in _viec_col(client.get("/").text), "card shows no total"
client.post(f"/don-hang/{oid}/thanh-toan", data={"amount_vnd": "500.000", "pay_date": today})
page = client.get(f"/viec/{vid}").text
assert "tổng 900.000đ · đã thu 500.000đ · còn 400.000đ" in page and "Remote bán lẻ" in page
assert f'href="/don-hang/{oid}"' in page and "Chưa tính tiền" not in page
assert {"name": "Anh Tư Bình Thủy", "amount_vnd": 500_000}.items() <= next(
    t for t in store.thu_between(today, today) if t["amount_vnd"] == 500_000).items(), \
    "the payment is not in the Sổ Thu Chi feed"
print("14. lines + thanh toán: card total, việc page, Sổ Thu Chi feed OK")

# ---- 15. sửa after Tính tiền: the đơn follows the ngày and địa chỉ ----------------
client.post(f"/viec/{vid}", data={"viec": "Thay remote 2 nút", "address": "", "due_date": _in(3),
                                  "due_time": "08:00"})
o = store.get_order(oid)
assert (o["install_date"], o["dia_chi"], o["address"]) == (_in(3), None, "12 Trần Phú, Ninh Kiều"), o
print("15. sửa việc moves its đơn's ngày and địa chỉ OK")

# ---- 16. Xóa đơn unlinks the việc; a double tap keeps one đơn ---------------------
client.post(f"/don-hang/{oid}/xoa")
assert store.get_viec(vid)["order_id"] is None and "Chưa tính tiền" in client.get(f"/viec/{vid}").text
oid2 = store.viec_order(vid)
n_don = len(store.orders_for_customer(tu["id"]))
stale = dict(store.get_viec(vid), order_id=None)  # read before the other tap linked its đơn
real_get_viec, store.get_viec = store.get_viec, lambda _id: stale
try:
    assert store.viec_order(vid) == oid2, "the late tap's đơn replaced the first"
finally:
    store.get_viec = real_get_viec
assert len(store.orders_for_customer(tu["id"])) == n_don, "the late tap's đơn was left behind"
print("16. Xóa đơn unlinks; a double tap keeps one đơn OK")

# ---- 17. a live DB from before this change upgrades in place --------------------
old = Path(_tmp_dir) / "old.db"
with sqlite3.connect(old) as db:
    db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, "
               "name_search TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '', zalo_phone TEXT, "
               "type TEXT NOT NULL DEFAULT 'KH', source TEXT NOT NULL DEFAULT 'khac', address TEXT, "
               "note TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')), "
               "updated_at TEXT NOT NULL DEFAULT (datetime('now')))")
    db.execute("CREATE TABLE reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER "
               "NOT NULL REFERENCES customers(id), due_date TEXT NOT NULL, note TEXT NOT NULL, "
               "done_at TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')))")
    db.execute("INSERT INTO customers (name, name_search, phone) VALUES ('Cô Ba', 'co ba', '0907000999')")
    db.execute("INSERT INTO reminders (customer_id, due_date, note) VALUES (1, ?, 'nhắc cũ')", (today,))
store.configure(str(old))
with store._connect() as db:
    cols = {row["name"] for row in db.execute("PRAGMA table_info(reminders)")}
assert {"due_time", "dia_chi", "order_id"} <= cols, cols
assert [x["note"] for x in store.reminders_due(today)] == ["nhắc cũ"] and store.viec_open() == []
print("17. old reminders table upgrades in place, old nhắc intact OK")

print("ALL VIỆC SMOKE TESTS PASSED")

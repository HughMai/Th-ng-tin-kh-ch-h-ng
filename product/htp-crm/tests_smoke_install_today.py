"""Smoke test: đơn hàng scheduled to install today/overdue must show up as work
on the Hôm nay page.

The Hôm nay board was assembled purely from care + debt follow-ups (nhắc báo
giá, bảo trì, bảo hành, công nợ, xin đánh giá). A đơn hàng with ngày lắp = hôm
nay sat on /don-hang under its "HÔM NAY" day header while Hôm nay itself said
"không có việc cần làm" and counted 0 việc — the one job the family actually had
to do that day was the one the dashboard hid.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: .venv/Scripts/python.exe tests_smoke_install_today.py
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

today = store.today_vn()


def _yesterday() -> str:
    import datetime
    return (datetime.date.fromisoformat(today) - datetime.timedelta(days=1)).isoformat()


# ---- 1. baseline: empty CRM -> Hôm nay is genuinely empty ---------------------
body = client.get("/").text
assert "Hôm nay không có việc cần làm" in body, "fresh CRM should show the empty state"
print("1. empty Hôm nay OK")

# ---- 2. đơn hàng lắp hôm nay, still chờ sản xuất -> lands on Hôm nay ----------
kh = store.create_customer("Mai Hugh", "0905111222", "KH", "gioi_thieu")
oid = store.create_order(kh, "cua_keo", "Cửa kéo 6zem", value_vnd=6_132_081)
store.set_order_install(oid, today)
assert store.get_order(oid)["stage"] == "cho_san_xuat"

due = [o["id"] for o in store.orders_install_due(today)]
assert oid in due, f"install due today missing from the query: {due}"

body = client.get("/").text
assert "Hôm nay không có việc cần làm" not in body, "Hôm nay still claims there's nothing to do"
assert "Lắp/giao hôm nay" in body, "no 'Lắp/giao hôm nay' column on the board"
assert "Mai Hugh" in body, "the đơn hàng itself is not on the page"
print("2. install-due order shows on Hôm nay OK")

# ---- 3. it counts in the "Việc cần làm hôm nay" stat --------------------------
# The stat is derived from the same lists the board renders, so a card on the
# page that doesn't move the number would be the original bug wearing a hat.
assert '<div class="n">1</div>' in body, "task count did not include the install"
print("3. task count includes the install OK")

# ---- 4. overdue install is flagged, not silently dropped ---------------------
kh2 = store.create_customer("Anh Đạt", "0905111333", "KH", "facebook")
oid2 = store.create_order(kh2, "cua_cuon", "Cửa cuốn nhà chính", value_vnd=12_000_000)
store.set_order_install(oid2, _yesterday())
body = client.get("/").text
assert "Quá hẹn" in body, "overdue install not flagged on the card"
assert "Anh Đạt" in body, "overdue install missing from the board"
print("4. overdue install flagged OK")

# ---- 5. "Đã lắp xong" closes it from Hôm nay and it leaves the column ---------
r = client.post(f"/don-hang/{oid}/giai-doan", data={"stage": "dang_lap", "next": "/"},
                follow_redirects=False)
assert r.status_code == 303, f"stage POST failed: {r.status_code}"
assert r.headers["location"] == "/", f"next= ignored, went to {r.headers['location']}"
assert store.get_order(oid)["stage"] == "dang_lap"
assert oid not in [o["id"] for o in store.orders_install_due(today)], "đã lắp đặt still queued"
print("5. 'Đã lắp xong' closes the card OK")

# ---- 6. an undated đơn hàng never enters this column -------------------------
# It's still chờ sản xuất work (the Zalo "viec" list owns it), but with no ngày
# lắp there is nothing to do about it *today*.
kh3 = store.create_customer("Chị Mai", "0905111444", "KH", "google")
oid3 = store.create_order(kh3, "cua_keo", "Cửa kéo kho", value_vnd=6_000_000)
assert oid3 not in [o["id"] for o in store.orders_install_due(today)], "undated order queued"
assert oid3 in [o["id"] for o in store.orders_for_digest(today)], "undated order missing from viec"
print("6. undated order stays out of Hôm nay, stays in viec OK")

# ---- 7. Sắp lắp đặt: the next 7 days, with when + whether the xưởng is done -----
import datetime


def _in(n: int) -> str:
    return (datetime.date.fromisoformat(today) + datetime.timedelta(days=n)).isoformat()


def _thu(n: int) -> str:
    d = datetime.date.fromisoformat(_in(n))
    return ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")[d.weekday()] + f" {d:%d/%m}"


before = client.get("/").text
count_before = before.split('<div class="stat-card"><div class="n">')[1].split("<")[0]
kh4 = store.create_customer("Cô Ba Ninh Kiều", "0905111555", "KH", "khac", address="88 Mậu Thân")
tmr = store.create_order(kh4, "cua_cuon", "Cửa cuốn", value_vnd=9_000_000)
store.set_order_install(tmr, _in(1))
store.add_order_item(tmr, product="cua_cuon", description="Cửa A", ngang_mm=3000, cao_mm=2800,
                     mau_sac="ghi", thanh_tien=9_000_000)
kh5 = store.create_customer("Đại lý Tư", "0905111666", "DL", "khac")
wk = store.create_order(kh5, "cua_keo", "Cửa kéo", value_vnd=5_000_000)
store.set_order_install(wk, _in(3))
store.set_order_stage(wk, "dang_san_xuat")
far = store.create_order(kh5, "cua_keo", "Cửa kéo xa", value_vnd=5_000_000)
store.set_order_install(far, _in(8))

up = [o["id"] for o in store.orders_install_upcoming(today)]
assert up == [tmr, wk], f"next 7 days, soonest first, not today/overdue/8 days: {up}"
body = client.get("/").text
assert "Sắp lắp/giao · 7 ngày tới" in body, "no Sắp lắp/giao column"
assert body.index("Lắp/giao hôm nay") < body.index("Sắp lắp/giao"), "Sắp lắp/giao sits after Lắp/giao hôm nay"
col_html = body[body.index("Sắp lắp/giao"):]
assert f'<span class="chip dl">Ngày mai · {_thu(1)}</span>' in col_html
assert f'<span class="chip kh">{_thu(3)} · còn 3 ngày</span>' in col_html
# tomorrow and not made yet → red; made → green
made, total = store.item_make_counts(tmr)
assert f'<span class="chip warn">Chưa sản xuất xong · đã làm {made}/{total}</span>' in col_html, \
    "tomorrow and not made → red chip with the count"
assert '<span class="chip won">Sản xuất xong</span>' in col_html
assert "Đ/c: 88 Mậu Thân" in col_html and "chưa có địa chỉ" in col_html
assert app.views.maps_url("88 Mậu Thân").replace("&", "&amp;") in col_html, "no Chỉ đường"
assert "Cửa kéo xa" not in col_html and "Đại lý Tư" in col_html
after_count = body.split('<div class="stat-card"><div class="n">')[1].split("<")[0]
assert after_count == count_before, "a heads-up is not a task for today"
print("7. Sắp lắp đặt column: 7 days, ngày mai/còn N ngày, sản xuất xong or not OK")

# ---- 8. nothing due today, only upcoming → the board still shows them ----------
body = app.views.today_page(chase=[], checkins=[], expiring=[], debts=[], reminders=[],
                            reviews=[], summary={"total": 0}, today=today,
                            upcoming=store.orders_install_upcoming(today))
assert "Hôm nay không có việc cần làm" not in body and "Cô Ba Ninh Kiều" in body, \
    "upcoming hidden behind the empty state"
assert '<div class="n">0</div>' in body, "still 0 việc hôm nay"
print("8. upcoming installs show even with nothing to do today OK")

# ---- 9. đã lắp with no ngày lắp is not "Chưa lắp" -------------------------------
# 69 live đơn were marked đã lắp before set_order_stage stamped a date; the khách
# page read the blank date as "Chưa lắp" (Hughie, 23/11/2026).
kh6 = store.create_customer("Chú Sáu", "0905111888", "KH", "khac")
old = store.create_order(kh6, "cua_keo", "Cửa kéo cũ", value_vnd=6_175_000)
new = store.create_order(kh6, "cua_keo", "Cửa kéo mới", value_vnd=7_455_500)
with store._connect() as db:  # the legacy state: đã lắp, install_date NULL
    db.execute("UPDATE orders SET stage = 'dang_lap', install_date = NULL WHERE id = ?", (old,))
khach = client.get(f"/khach/{kh6}").text
assert khach.count("Đã lắp/giao (chưa ghi ngày)") == 1 and khach.count("Chưa lắp/giao") == 1, \
    "đã lắp đơn shows as đã lắp/giao, the other stays Chưa lắp/giao"
assert "Đã lắp/giao (chưa ghi ngày)" in client.get(f"/don-hang/{old}").text
print("9. đã lắp without a ngày lắp reads 'Đã lắp/giao (chưa ghi ngày)' OK")

# ---- 10. Sửa ngày lắp/giao: khách hẹn lại ------------------------------------------
# The đơn page only offered "Ghi ngày lắp đặt" while the ngày was blank, so a giao
# booked for hôm nay and moved to thứ 4 (Anh Cường, 30/11/2026) could not be changed.
kh7 = store.create_customer("Anh Cường", "0905111999", "DL", "khac")
moved = store.create_order(kh7, "cua_keo", "Cửa kéo đại lý", value_vnd=8_000_000)
store.set_order_install(moved, today)
page = client.get(f"/don-hang/{moved}").text
assert "Sửa ngày lắp/giao" in page and f'action="/don-hang/{moved}/ngay-lap"' in page
assert f'name="install_date" required value="{today}"' in page, "not prefilled with the đơn's ngày"
assert "Lắp/giao " + app.views.fmt_date(today) in page, "header doesn't say lắp/giao"
r = client.post(f"/don-hang/{moved}/ngay-lap", data={"install_date": _in(2)}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{moved}"
assert store.get_order(moved)["install_date"] == _in(2)
assert moved not in [o["id"] for o in store.orders_install_due(today)], "still in Lắp/giao hôm nay"
assert moved in [o["id"] for o in store.orders_install_upcoming(today)], "not in Sắp lắp/giao"
assert f'value="{_in(2)}"' in client.get(f"/don-hang/{moved}").text, "form shows the old ngày"
for bad in ("02/12/2026", "2026-13-01", "20261202", "x"):
    assert client.post(f"/don-hang/{moved}/ngay-lap", data={"install_date": bad}).status_code == 400, bad
assert client.post(f"/don-hang/{moved}/ngay-lap", data={"install_date": ""}).status_code in (400, 422)
assert store.get_order(moved)["install_date"] == _in(2), "a bad ngày overwrote the good one"
assert client.post("/don-hang/99999/ngay-lap", data={"install_date": today}).status_code == 404
# an undated đơn gets the same form, prefilled with hôm nay
assert f'name="install_date" required value="{today}"' in client.get(f"/don-hang/{oid3}").text
print("10. Sửa ngày lắp/giao moves a đơn off Lắp/giao hôm nay, bad ngày refused OK")

print("ALL INSTALL-TODAY SMOKE TESTS PASSED")

"""Smoke test: each đơn hàng can carry its own địa chỉ lắp đặt, shown as a
Google Maps chỉ đường link wherever the thợ look on lắp đặt day.

A đại lý (or a khách lẻ with several nhà / cửa hàng) has one address on file
but jobs at different places. The đơn's own address overrides the khách's on
the đơn page, the Hôm nay lắp đặt card and the Zalo messages; blank falls back
to the khách's. The hóa đơn keeps the buyer's own address.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: .venv/Scripts/python.exe tests_smoke_dia_chi_don.py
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
import views

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"
today = store.today_vn()

# ---- 1. maps_url ---------------------------------------------------------------
assert views.maps_url("12 Trần Phú, Cần Thơ") == (
    "https://www.google.com/maps/dir/?api=1&destination=12+Tr%E1%BA%A7n+Ph%C3%BA%2C+C%E1%BA%A7n+Th%C6%A1")
assert views.maps_url(" https://maps.app.goo.gl/abc ") == "https://maps.app.goo.gl/abc", "pasted link kept"
assert views.maps_url("javascript:alert(1)").startswith("https://www.google.com/maps/dir/"), \
    "anything not http(s) is a search term, never an href of its own"
print("1. maps_url OK")

# ---- 2. no đơn address → the khách's ---------------------------------------------
dl = store.create_customer("Đại lý Phát", "0905000111", "DL", "khac", address="230 Võ Văn Kiệt")
oid = store.create_order(dl, "cua_cuon", "Cửa cuốn", value_vnd=10_000_000)
store.set_order_install(oid, today)
o = store.get_order(oid)
assert o["address"] == "230 Võ Văn Kiệt" and o["dia_chi"] is None, o
body = client.get(f"/don-hang/{oid}").text
assert views.maps_url("230 Võ Văn Kiệt").replace("&", "&amp;") in body, "Chỉ đường to the khách's address"
print("2. blank đơn address falls back to the khách's OK")

# ---- 3. set the đơn's own address ---------------------------------------------
r = client.post(f"/don-hang/{oid}/dia-chi", data={"dia_chi": "  45 Mậu Thân, Ninh Kiều  "},
                follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}", r.headers
o = store.get_order(oid)
assert o["address"] == "45 Mậu Thân, Ninh Kiều" and o["customer_address"] == "230 Võ Văn Kiệt", o
assert store.get_customer(dl)["address"] == "230 Võ Văn Kiệt", "the khách's own address is untouched"
link = views.maps_url("45 Mậu Thân, Ninh Kiều")
for page in (f"/don-hang/{oid}", "/"):  # đơn page + Hôm nay lắp hôm nay card
    html = client.get(page).text
    assert link.replace("&", "&amp;") in html and "Chỉ đường</a>" in html, f"{page}: no Chỉ đường"
assert 'value="45 Mậu Thân, Ninh Kiều"' in client.get(f"/don-hang/{oid}").text, "edit box prefilled"
# Zalo: digest + new-order ping carry the link; still no VND
digest = "\n".join(app._digest_messages(today))
assert "📍 45 Mậu Thân, Ninh Kiều" in digest and f"🧭 Chỉ đường: {link}" in digest, digest
ping = views.production_message_no_price(o, [])
assert f"Chỉ đường: {link}" in ping and "10.000.000" not in ping, ping
# Hóa đơn is addressed to the buyer, not the công trình
hoa_don = client.get(f"/don-hang/{oid}/hoa-don").text
assert "230 Võ Văn Kiệt" in hoa_don and "45 Mậu Thân" not in hoa_don
print("3. đơn address overrides on đơn page, Hôm nay, Zalo; hóa đơn keeps the buyer's OK")

# ---- 4. a pasted Maps link is the destination, printed once ---------------------
client.post(f"/don-hang/{oid}/dia-chi", data={"dia_chi": "https://maps.app.goo.gl/xyz"})
digest = "\n".join(app._digest_messages(today))
assert "📍 https://maps.app.goo.gl/xyz" in digest and "🧭" not in digest, digest
assert 'href="https://maps.app.goo.gl/xyz"' in client.get(f"/don-hang/{oid}").text
print("4. pasted Maps link used as is OK")

# ---- 5. blank → back to the khách's ---------------------------------------------
client.post(f"/don-hang/{oid}/dia-chi", data={"dia_chi": ""})
assert store.get_order(oid)["address"] == "230 Võ Văn Kiệt"
assert client.post("/don-hang/99999/dia-chi", data={"dia_chi": "x"}).status_code == 404
print("5. blank clears back to the khách's address; unknown đơn 404 OK")

# ---- 6. lắp đặt day: the bot prints the đ/c even once production is xong ------------
# The chờ-sản-xuất list drops a đơn after "xong", so a made job due today was
# missing from the morning message entirely.
client.post(f"/don-hang/{oid}/dia-chi", data={"dia_chi": "45 Mậu Thân, Ninh Kiều"})
store.set_order_stage(oid, "dang_san_xuat")  # sản xuất xong, waiting to go on the wall
assert oid not in [o["id"] for o in store.orders_for_digest(today)], "premise: off the make list"
later = store.create_order(dl, "cua_keo", "Cửa kéo", value_vnd=5_000_000)
store.set_order_install(later, "2999-01-01")  # not today → not in LẮP HÔM NAY
no_addr = store.create_customer("Anh Tư", "0905000222", "KH", "khac")
bare = store.create_order(no_addr, "cua_keo", "Cửa kéo kho", value_vnd=4_000_000)
store.set_order_install(bare, today)
texts = app._morning_texts(today)
lap = [t for t in texts if t.startswith("🚚") or "\n🚚 " in t]
assert texts[0].startswith(f"🚚 LẮP/GIAO HÔM NAY · {views.fmt_date(today)}\n2 đơn đi lắp/giao"), texts[0]
assert sum(t.count(views.INSTALL_SHOTS) for t in texts) == 1
phat = next(t for t in lap if "Đại lý Phát" in t)
assert "⏰ LẮP/GIAO HÔM NAY" in phat and "📍 45 Mậu Thân, Ninh Kiều" in phat and f"🧭 Chỉ đường: {link}" in phat, phat
assert "📞 0905000111" in phat and "10.000.000" not in phat, phat
tu = next(t for t in lap if "Anh Tư" in t)
assert "📍 Chưa có địa chỉ lắp đặt" in tu and "Cửa kéo kho" in tu, tu
assert len(lap) == 2, "a đơn lắp on another day is not in LẮP HÔM NAY"
# production list (with its "xong N" footer) still comes last
assert texts[-1].rsplit("\n", 1)[-1].startswith("👉 Xong 1 hạng mục nhắn: xong "), texts[-1]
print("6. LẮP HÔM NAY on the morning bot message: đ/c + chỉ đường, made or not OK")

print("\nAll địa chỉ đơn hàng smoke tests passed.")

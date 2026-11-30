"""Smoke test: a customer you add is a customer you can find.

Regression guard for the bug where adding a khách appeared to do nothing. The
row saved fine — but create_customer() defaulted to stage='lead' while /khach
lists stage='customer' and had no control to switch, so every manual add landed
on a list with no link pointing at it. From the family's side the form just ate
the entry.

Two halves, and both matter:
  - manual adds (Thêm khách + the tiếp-nhận wizard) land on the DEFAULT list
  - web-form leads still record as 'lead' and wait in Hàng đợi Leads (/leads),
    not on /khach, until they buy (Hughie, 25/11/2026); Xóa there removes one

Runs against a throwaway temp SQLite DB — never touches data/htp.db. Env vars
must be set BEFORE `import app`.

Run with: .venv/Scripts/python.exe tests_smoke_customer_visibility.py
"""
import os
import tempfile
from datetime import datetime
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_vis_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

# ---- 1. "Thêm khách" form -> visible on the default list --------------------
r = client.post("/khach/moi", data={"name": "Chú Bảy Thêm Tay", "phone": "0901234567",
                                    "type": "KH", "source": "gioi_thieu"},
                follow_redirects=False)
assert r.status_code == 303, f"POST /khach/moi -> {r.status_code}"
cid = int(r.headers["location"].rsplit("/", 1)[1])
assert store.get_customer(cid)["stage"] == "customer", "manual add must not be filed as a lead"

r = client.get("/khach")
assert "Chú Bảy Thêm Tay" in r.text, "manually added khách missing from the default /khach list"

# ---- 2. tiếp-nhận wizard (no doors) -> same ---------------------------------
r = client.post("/khach/tiep-nhan", data={"name": "Cô Tám Wizard", "phone": "0907654321",
                                          "type": "KH", "source": "khac", "units": "[]"},
                follow_redirects=False)
assert r.status_code == 303, f"POST /khach/tiep-nhan -> {r.status_code}"
wid = int(r.headers["location"].rsplit("/", 1)[1])
assert store.get_customer(wid)["stage"] == "customer", "wizard add must not be filed as a lead"

r = client.get("/khach")
assert "Cô Tám Wizard" in r.text, "wizard-added khách missing from the default /khach list"

# ---- 3. web leads record as leads and wait in Hàng đợi Leads, not on /khach --
# Hughie 25/11/2026: a web number isn't a khách until it buys (won báo giá / đơn
# → promote_customer) — many are fake or someone else's, and each became a card.
store.add_web_lead("Anh Web Lead", "0912000333", "Bình Thủy", "Cửa cuốn mới")
wl = store.find_customer_by_phone("0912000333")
assert wl and wl["stage"] == "lead", f"web lead should stay a lead: {wl}"

r = client.get("/khach")
assert "Anh Web Lead" not in r.text, "a web lead must not be a card on /khach"
assert "Anh Web Lead" in client.get("/leads").text, "web lead missing from Hàng đợi Leads"

# ---- 4. every khách chính in the DB is on the page ---------------------------
missing = [c["name"] for c in store.list_customers(stage_filter="customer") if c["name"] not in r.text]
assert not missing, f"customers missing from /khach: {missing}"

# ---- 5. search still works, and narrows ------------------------------------
r = client.get("/khach?q=Wizard")
assert "Cô Tám Wizard" in r.text and "Chú Bảy Thêm Tay" not in r.text, "search filter broken"

# ---- 6. Xóa in Hàng đợi Leads: the prank lead and its events go, back to the queue
store.add_lead_event(wl["id"], "fb_in", "customer", summary="chọc phá")
r = client.post(f"/khach/{wl['id']}/xoa", data={"next": "/leads"}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/leads", r.headers.get("location")
assert store.get_customer(wl["id"]) is None and "Anh Web Lead" not in client.get("/leads").text
assert store.lead_event_count(wl["id"], "fb_in", datetime.min) == 0, "lead_events left behind"
r = client.post(f"/khach/{cid}/xoa", data={"next": "//evil.example"}, follow_redirects=False)
assert r.headers["location"] == "/khach", "next must stay inside the app"

print("OK — tests_smoke_customer_visibility: manual adds land on the list, "
      "web leads wait in Hàng đợi Leads (not /khach), Xóa there removes a lead")

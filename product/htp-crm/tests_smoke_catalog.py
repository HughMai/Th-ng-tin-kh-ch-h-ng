"""Smoke test: website "Ghi số Zalo để nhận báo giá ngay" → /api/yeu-cau with
catalog=true → the bot DMs the catalog in a background task (_deliver_catalog).

Covers: success renames the placeholder lead to the Zalo name and logs it; a
failure retries once then tells the family to CALL; a number with no Zalo gets
no card (unless it's a khách on file); a repeat within 24h and the
daily cap never message the stranger again; a lead without the flag is
untouched; no group ping ever carries a VND amount.

The bot is stubbed — nothing here talks to Zalo. Runs against a throwaway temp
SQLite DB. Env vars must be set BEFORE `import app`.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_catalog.py
"""
import os
import re
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["WEB_LEAD_TOKEN"] = "test-web-token"
os.environ["BOT_URL"] = "http://bot.test"
os.environ["BOT_TOKEN"] = "test-bot-token"
os.environ["CATALOG_RETRY_S"] = "0"     # no real 90s wait in a test
os.environ["CATALOG_DAILY_MAX"] = "4"   # tests 1, 2, 2b, 2c message; 4 hits the cap

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
HEADERS = {"X-Web-Token": "test-web-token"}

sends: list = []      # phones the bot was asked to message
lines: list = []      # which product-line catalog each send asked for
pings: list = []      # family-group texts
bot_results: list = []  # queued (ok, err, name) answers for the stub

def fake_send_catalog(phone, line=""):
    sends.append(phone)
    lines.append(line)
    return bot_results.pop(0) if bot_results else (True, "", "")

real_send_catalog = app._bot_send_catalog  # test 9 checks how it reads the bot's answers
app._bot_send_catalog = fake_send_catalog
ping_groups: list = []

def fake_bot_send(text, group="main"):
    pings.append(text)
    ping_groups.append(group)

app._bot_send = fake_bot_send

VND = re.compile(r"\d[\d.,]*\s*(?:đ|₫|vnd|vnđ|triệu)", re.I)

def post(phone, catalog=True, name=app.CATALOG_LEAD_NAME):
    r = client.post("/api/yeu-cau", headers=HEADERS, json={
        "name": name, "phone": phone, "need": "Nhận catalog & báo giá qua Zalo",
        "sourcePage": "lp_cua-cuon-can-tho", "catalog": catalog,
        "utm_source": "google", "utm_medium": "cpc", "utm_campaign": "cua-cuon",
    })
    assert r.status_code == 200, f"{r.status_code} {r.text}"
    return store.find_customer_by_phone(phone)

def last_touch(cid):
    return store.list_touches(cid, limit=1)[0]["detail"]

# ---- 1. success: catalog sent, lead renamed to the Zalo name, family pinged -----
bot_results.append((True, "", "Nguyễn Văn Zalo"))
c = post("0901111111")
assert sends == ["0901111111"], sends
assert lines == ["cua-cuon"], f"lp_cua-cuon-can-tho should get the cửa cuốn catalog, got {lines}"
assert "catalog cửa cuốn" in last_touch(c["id"]), last_touch(c["id"])
assert store.get_customer(c["id"])["name"] == "Nguyễn Văn Zalo", "placeholder not replaced by Zalo name"
assert "đã gửi catalog" in last_touch(c["id"]).lower(), last_touch(c["id"])
assert "0901111111" in pings[-1] and "✅" in pings[-1] and "5 phút" in pings[-1], pings[-1]
# Website-lead pings go to "Khách hàng qua web", never the production group.
assert ping_groups and set(ping_groups) == {"web"}, ping_groups
print("1. success → sent, renamed to Zalo name, touch logged, web group pinged OK")

# ---- 2. blocked twice: one retry, then the family is told to call --------------
sends.clear()
bot_results.extend([(False, "Zalo không nhận tin (khách chặn tin nhắn người lạ?)", ""),
                    (False, "Zalo không nhận tin (khách chặn tin nhắn người lạ?)", "")])
c2 = post("0902222222")
assert sends == ["0902222222", "0902222222"], f"expected one retry, got {sends}"
assert store.get_customer(c2["id"])["name"] == app.CATALOG_LEAD_NAME
assert "chưa gửi được" in last_touch(c2["id"]).lower()
assert "GỌI NGAY" in pings[-1] and "0902222222" in pings[-1], pings[-1]
print("2. blocked → retried once, touch logged, family told to CALL NOW OK")

# ---- 2b. no Zalo for the number: no card, the family still gets it to call -----
sends.clear()
bot_results.extend([(False, app.CATALOG_NO_ZALO, "")] * 2)
assert post("0905555555") is None, "a number with no Zalo must not get a card"
assert sends == ["0905555555"] * 2, f"expected one retry, got {sends}"
assert "GỌI NGAY" in pings[-1] and "0905555555" in pings[-1] and "chưa lưu" in pings[-1], pings[-1]
print("2b. no Zalo → no card, family told to call OK")

# ---- 2c. ...unless it's a khách on file: their card gets the reminder as before --
tu = store.create_customer("Chú Tư", "0906666666")
bot_results.extend([(False, app.CATALOG_NO_ZALO, "")] * 2)
assert post("0906666666")["id"] == tu
assert store.get_customer(tu)["name"] == "Chú Tư"
assert any(r["customer_id"] == tu for r in store.reminders_due()), "known khách lost the reminder"
print("2c. no Zalo but a khách on file → reminder on their card OK")

# ---- 3. same number again within 24h: no second message to the customer -------
sends.clear()
post("0901111111")
assert sends == [], f"re-sent within 24h: {sends}"
assert "24 giờ" in pings[-1], pings[-1]
print("3. repeat within 24h → no second DM, family still pinged OK")

# ---- 4. daily cap: the burner never messages more strangers than allowed -------
sends.clear()
post("0903333333")
assert sends == [], f"daily cap ignored: {sends}"
assert "tạm dừng" in pings[-1], pings[-1]
print("4. daily cap reached → no DM, family pinged to call OK")

# ---- 5. a lead without the flag: no bot call, no group ping --------------------
sends.clear(); n_pings = len(pings)
post("0904444444", catalog=False, name="Chị Lan")
assert sends == [] and len(pings) == n_pings, "non-catalog lead triggered the bot"
print("5. ordinary website lead untouched OK")

# ---- 6. a typed name is never overwritten by a Zalo name -----------------------
lan = store.find_customer_by_phone("0904444444")
assert store.rename_if_placeholder(lan["id"], app.CATALOG_LEAD_NAME, "Zalo Name") is False
assert store.get_customer(lan["id"])["name"] == "Chị Lan"
print("6. rename only replaces the placeholder OK")

# ---- 7. no VND in any group ping (ZALO-BOT-PLAN locked decision) ---------------
offenders = [p for p in pings if VND.search(p)]
assert not offenders, offenders
print(f"7. {len(pings)} group pings, none with a VND amount OK")

# ---- 8. sourcePage → product-line catalog ---------------------------------------
# Every Google Ads LP / sitelink slug (Website-HTP lib/lp-data.ts LpSlug), the
# sticky-bar variant, and organic page labels. None / several lines → full ("").
ROUTES = {
    "lp_cua-cuon-can-tho": "cua-cuon", "lp_sua-cua-cuon-can-tho": "cua-cuon",
    "lp_bang-gia-cua-cuon-can-tho": "cua-cuon", "lp_cua-cuon-nhom-khe-thoang-can-tho": "cua-cuon",
    "lp_cua-cuon-nha-xuong-can-tho": "cua-cuon", "lp_remote-binh-luu-dien-cua-cuon-can-tho": "cua-cuon",
    "lp_sua-motor-cua-cuon-can-tho": "cua-cuon",
    "lp_cua-keo-can-tho": "cua-keo", "lp_bang-gia-cua-keo-can-tho": "cua-keo",
    "lp_cua-keo-thep-can-tho": "cua-keo", "lp_sua-cua-keo-can-tho": "cua-keo",
    "lp_cua-nhom-kinh-can-tho": "nhom-kinh", "lp_bang-gia-nhom-kinh-can-tho": "nhom-kinh",
    "lp_lan-can-cau-thang-kinh-can-tho": "nhom-kinh",
    "lp_bang-gia-cua-keo-can-tho · thanh dưới": "cua-keo",
    "Báo giá cửa cuốn · đầu trang": "cua-cuon", "Cửa cuốn nhôm Đức · đầu trang": "cua-cuon",
    "Bảng giá motor & phụ kiện": "cua-cuon", "Bảng giá cửa kéo": "cua-keo",
    "Bảng giá cửa nhôm kính · thanh dưới": "nhom-kinh",
    "": "", "Trang chủ": "", "Công trình: Cửa cuốn và cửa kéo nhà phố": "",
}
wrong = {src: (app.catalog_line(src), want) for src, want in ROUTES.items() if app.catalog_line(src) != want}
assert not wrong, f"(got, want): {wrong}"
print(f"8. {len(ROUTES)} source pages → right catalog (cửa cuốn / cửa kéo / nhôm kính / full) OK")

# ---- 9. bot.js's 404 "không tìm thấy Zalo" is the no-card signal; a bare 404 isn't
class FakeResp:
    def __init__(self, status_code, body):
        self.status_code, self.body = status_code, body
    def json(self):
        return self.body

app.requests.post = lambda *a, **k: FakeResp(404, {"error": "không tìm thấy Zalo của số này"})
assert real_send_catalog("0907777777") == (False, app.CATALOG_NO_ZALO, "")
app.requests.post = lambda *a, **k: FakeResp(404, {})  # a bot image without /send-catalog
assert real_send_catalog("0907777777")[1] != app.CATALOG_NO_ZALO
print("9. bot 404 → no Zalo; a bare 404 stays a bot error OK")

print("\nALL CATALOG SMOKE TESTS PASSED")

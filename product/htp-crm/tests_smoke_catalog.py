"""Smoke test: website "Ghi số Zalo để nhận báo giá ngay" → /api/yeu-cau with
catalog=true → the bot DMs the catalog in a background task (_deliver_catalog).

Covers: success renames the placeholder lead to the Zalo name and logs it; a
failure retries once then tells the family to CALL; a repeat within 24h and the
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
os.environ["CATALOG_DAILY_MAX"] = "2"

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
HEADERS = {"X-Web-Token": "test-web-token"}

sends: list = []      # phones the bot was asked to message
pings: list = []      # family-group texts
bot_results: list = []  # queued (ok, err, name) answers for the stub

def fake_send_catalog(phone):
    sends.append(phone)
    return bot_results.pop(0) if bot_results else (True, "", "")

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

print("\nALL CATALOG SMOKE TESTS PASSED")

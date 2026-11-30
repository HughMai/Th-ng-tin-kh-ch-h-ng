"""Smoke test: two Zalo bots (Hughie, 30/11/2026). The group bot (BOT_URL) runs on
Hughie's own Zalo and only posts to the groups; the stranger bot (BOT_DM_URL) runs on
the burner SIM and alone sends the website catalog and the one-tap Gửi Zalo DMs.

Covers: each send goes to the right container; /zalo shows a card per bot, with the
right scan hint and QR link; /zalo/bot/qr?acc=dm proxies the stranger bot's QR; with
BOT_DM_URL unset, one bot does both and the page is unchanged.

Nothing here talks to Zalo — requests is stubbed. Env vars must be set BEFORE `import app`.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_bot_split.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["BOT_URL"] = "http://bot.test"
os.environ["BOT_DM_URL"] = "http://bot-dm.test"
os.environ["BOT_TOKEN"] = "test-bot-token"

from fastapi.testclient import TestClient

import app
import views


class FakeResp:
    def __init__(self, status=200, body=None, content=b""):
        self.status_code, self.body, self.content = status, body or {}, content

    def json(self):
        return self.body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


posted, got = [], []
app.requests.post = lambda url, **k: posted.append(url) or FakeResp(200, {"status": "ok"})
health = {"http://bot.test": {"loggedIn": False, "awaitingQR": True},
          "http://bot-dm.test": {"loggedIn": True, "awaitingQR": False}}


def fake_get(url, **k):
    got.append(url)
    base, _, route = url.rpartition("/")
    return FakeResp(200, health[base]) if route == "health" else FakeResp(200, content=b"png:" + base.encode())


app.requests.get = fake_get

# ---- 1. group posts → group bot; stranger DMs → burner bot ----------------------
app._bot_send("📥 test", group="web")
assert app._bot_send_dm("0901234567", "Dạ em chào anh") == (True, "")
assert app._bot_send_catalog("0901234567", "cua-cuon")[0]
assert posted == ["http://bot.test/send", "http://bot-dm.test/send-dm", "http://bot-dm.test/send-catalog"], posted
print("1. group post → BOT_URL, DM + catalog → BOT_DM_URL OK")

# ---- 2. /zalo: one card per bot, Hiếu scans the group one ----------------------
client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"
page = client.get("/zalo").text
assert "Đang chờ quét mã QR — dùng Zalo cá nhân của Hiếu để quét" in page
assert '<img src="/zalo/bot/qr"' in page
assert "<h2>Bot nhắn khách</h2>" in page and "</span> Bot nhắn khách" in page  # logged in
assert "/zalo/bot/qr?acc=dm" not in page  # logged in → no QR shown for it
print("2. /zalo shows the group bot's QR for Hiếu + the stranger bot connected OK")

# ---- 3. the QR route picks the bot ------------------------------------------------
assert client.get("/zalo/bot/qr?acc=dm").content == b"png:http://bot-dm.test"
assert client.get("/zalo/bot/qr").content == b"png:http://bot.test"
print("3. /zalo/bot/qr?acc=dm → stranger bot, plain → group bot OK")

# ---- 4. unsplit (BOT_DM_URL unset → BOT_URL): one card, the old wording --------
one = views.zalo_admin_page(False, False, [], bot_configured=True,
                            bot_health={"awaitingQR": True}, split=False)
assert "dùng tài khoản Zalo phụ để quét" in one and "Bot nhắn khách" not in one
two = views.zalo_admin_page(False, False, [], bot_configured=True, bot_health={"loggedIn": True},
                            split=True, dm_health={"awaitingQR": True})
assert '<img src="/zalo/bot/qr?acc=dm"' in two and "Gửi bảng công việc vào nhóm" in two
print("4. unsplit page unchanged; split shows the stranger bot's QR OK")

print("\nALL BOT SPLIT SMOKE TESTS PASSED")

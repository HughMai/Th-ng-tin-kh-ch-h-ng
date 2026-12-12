"""Smoke test: Facebook Messenger sales bot (/fb/webhook) + the lead callback loop.

Meta's handshake and signature check, a lead card per Messenger sender, the
bot's three possible replies (greeting + catalog page, one nudge for a phone
number, a thank-you), silence once a person answers from the Page inbox, group
pings without VND, and the SLA tick the bot sidecar pulls from /bot/sla.

Runs against a throwaway temp SQLite DB; Graph API, Zalo and Telegram calls are
stubbed. Env vars must be set BEFORE `import app`.

Run with: .venv/Scripts/python.exe tests_smoke_messenger.py
"""
import hashlib
import hmac
import itertools
import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

_tmp = Path(tempfile.mkdtemp(prefix="htp_fb_test_"))
os.environ["DB_PATH"] = str(_tmp / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["FB_APP_SECRET"] = "test-app-secret"
os.environ["FB_PAGE_TOKEN"] = "test-page-token"
os.environ["FB_VERIFY_TOKEN"] = "test-verify"
os.environ["FB_BOT_REPLY"] = "1"  # replies on for 1–10; 10b checks them off
os.environ["OPENROUTER_API_KEY"] = ""  # the fixed replies; a key in .env must not switch on the AI
os.environ["BOT_TOKEN"] = "test-bot-token"
os.environ["LEAD_OWNER_NAME"] = "Lan"
(_tmp / "catalog").mkdir()
(_tmp / "catalog" / "catalog-htp-nhom-kinh-trang-1.jpg").write_bytes(b"\xff\xd8\xff\xd9")

from fastapi.testclient import TestClient

import app
import guardrails
import messenger
import store

client = TestClient(app.app)
sent, pings, telegrams = [], [], []
messenger.send_text = lambda token, psid, text: sent.append(("text", psid, text)) or True
messenger.send_image = lambda token, psid, path: sent.append(("image", psid, Path(path).name)) or True
messenger.profile_name = lambda token, psid: "Nguyễn Văn Ba"
app._bot_send = lambda text, group="main": pings.append((group, text))
app._telegram = lambda text: telegrams.append(text)
_mids = itertools.count(1)
INBOX_APP = "263902037430900"  # Meta's Page inbox app: a person replying by hand


def post(payload: dict, secret: str = "test-app-secret"):
    body = json.dumps(payload).encode()
    sig = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return client.post("/fb/webhook", content=body,
                       headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})


def event(ev: dict) -> dict:
    return {"object": "page", "entry": [{"id": "PAGE", "time": 1, "messaging": [ev]}]}


def say(psid: str, text: str = "", ad_title: str = "", mid: str = "", photos=()) -> dict:
    m = {"mid": mid or f"m{next(_mids)}", "text": text}
    if ad_title:
        m["referral"] = {"source": "ADS", "type": "OPEN_THREAD", "ad_id": "9",
                         "ads_context_data": {"ad_title": ad_title}}
    if photos:
        m["attachments"] = [{"type": "image", "payload": {"url": u}} for u in photos]
    return event({"sender": {"id": psid}, "recipient": {"id": "PAGE"}, "timestamp": 1, "message": m})


def echo(psid: str, app_id: str) -> dict:
    return event({"sender": {"id": "PAGE"}, "recipient": {"id": psid}, "timestamp": 1,
                  "message": {"is_echo": True, "app_id": int(app_id), "mid": f"e{next(_mids)}", "text": "Dạ"}})


def texts_to(psid: str) -> list:
    return [t for kind, p, t in sent if kind == "text" and p == psid]


# 1. Meta's GET handshake: only the right verify token gets the challenge back.
r = client.get("/fb/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "nope", "hub.challenge": "42"})
assert r.status_code == 403
r = client.get("/fb/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "test-verify", "hub.challenge": "42"})
assert r.status_code == 200 and r.text == "42"

# 2. POSTs: wrong signature 403, garbage 400, unconfigured 503 — all before any work.
assert post(say("1001", "hi"), secret="wrong").status_code == 403
assert client.post("/fb/webhook", content=b"{}").status_code == 403, "unsigned must be refused"
bad = b"not json"
r = client.post("/fb/webhook", content=bad, headers={
    "X-Hub-Signature-256": "sha256=" + hmac.new(b"test-app-secret", bad, hashlib.sha256).hexdigest()})
assert r.status_code == 400
app.FB_PAGE_TOKEN = ""
assert post(say("1001", "hi")).status_code == 503
app.FB_PAGE_TOKEN = "test-page-token"
assert store.fb_lead("1001") is None and not sent, "refused requests must not reach the bot"

# 3. First message from a nhôm kính ad → lead card, greeting + catalog page, group ping (amount masked).
assert post(say("1001", "Cửa đi 2 cánh 1m6 x 2m2 giá 16tr được không", ad_title="Cửa nhôm kính Xingfa Cần Thơ",
                mid="mid-1")).status_code == 200
lead = store.fb_lead("1001")
assert lead and lead["stage"] == "lead" and lead["source"] == "facebook", lead
assert lead["source_detail"].startswith("facebook_ads:") and lead["name"] == "Nguyễn Văn Ba", lead
assert lead["lead_received_at"] and lead["phone"] == "", lead
greet = texts_to("1001")
assert len(greet) == 1 and "bảng giá cửa nhôm kính" in greet[0] and "xin số điện thoại hoặc Zalo" in greet[0], greet
assert "\n" not in greet[0] and "Trong 15 phút" not in greet[0], "one plain message, no promise before a number"
assert ("image", "1001", "catalog-htp-nhom-kinh-trang-1.jpg") in sent, sent
assert len(pings) == 1 and pings[0][0] == "web" and "KHÁCH MỚI TỪ FACEBOOK · cửa nhôm kính" in pings[0][1], pings
assert "16tr" not in pings[0][1] and "[số tiền]" in pings[0][1], "no VND in the group"

# 4. Meta delivering the same message twice changes nothing.
n_sent, n_pings = len(sent), len(pings)
post(say("1001", "Cửa đi 2 cánh 1m6 x 2m2 giá 16tr được không", mid="mid-1"))
assert (len(sent), len(pings)) == (n_sent, n_pings)

# 5. More messages without a phone (Meta's suggested questions land 2 or 3 at once) → silence:
#    the first reply already asked. No new group pings.
post(say("1001", "giá bao nhiêu vậy em"))
post(say("1001", "ok"))
assert len(texts_to("1001")) == 1 and len(pings) == n_pings, "one reply, no second ask"

# 6. The phone number arrives → saved, thanked, group told to call.
post(say("1001", "sđt em 0909 123 456 nha"))
assert store.fb_lead("1001")["phone"] == "0909123456"
assert "0909123456" in texts_to("1001")[-1] and "Lan bên em sẽ gọi" in texts_to("1001")[-1], "the promise names the lead owner"
assert "để lại số 0909123456" in pings[-1][1] and "Gọi ngay" in pings[-1][1]

# 7. A person answers from the Page inbox → contacted, and the bot never speaks again.
post(echo("1001", INBOX_APP))
lead = store.fb_lead("1001")
assert lead["called_at"] and lead["lead_status"] == "called", lead
n = len(sent)
post(say("1001", "còn mẫu màu đen không"))
assert len(sent) == n, "bot must stay quiet once a person has replied"

# 8. Hunonic lock ad: lock greeting, no catalog image. Echoes from any app but the
#    Page inbox (this bot, Meta's automated ad flows) don't count as a person.
post(say("2002", "Khóa vân tay giảm 20% còn không?", ad_title="Khóa thông minh Hunonic"))
assert "khóa thông minh Hunonic" in texts_to("2002")[0] and "xin số điện thoại" in texts_to("2002")[0]
assert not any(k == "image" and p == "2002" for k, p, _ in sent)
post(echo("2002", "111"))
assert not store.fb_lead("2002")["called_at"], "a non-inbox echo is not a person"
post(say("2002", "giá sao em"))
assert len(texts_to("2002")) == 1, "it asked once already"
post(say("2002", "số em 0977 000 111"))
assert "0977000111" in texts_to("2002")[-1], "a non-inbox echo does not silence the bot"

# 8b. A tap on a Hunonic ad's question button: Meta answers it, so the bot keeps quiet, but the card
#     and the group ping still happen. The next question gets the switch reply (the card kept the ad title).
post(say("5005", "Giá lắp bao nhiêu?", ad_title="Công tắc cửa cuốn Wi-Fi Hunonic"))
assert store.fb_lead("5005") and not texts_to("5005"), texts_to("5005")
assert "KHÁCH MỚI TỪ FACEBOOK · công tắc" in pings[-1][1], pings[-1]
post(say("5005", "Bảo hành bao lâu em?"))
assert len(texts_to("5005")) == 1 and "800k" in texts_to("5005")[0], texts_to("5005")

# 9. Phone in the very first message (no ad): one reply that thanks instead of asking;
#    a number already on another card is flagged for the family.
store.create_customer("Chị Hai", "0912345678")
post(say("3003", "Tư vấn giúp em cửa cuốn, số em 0912.345.678"))
first = texts_to("3003")
assert len(first) == 1 and "Em đã nhận số 0912345678" in first[0] and "xin số điện thoại" not in first[0], first
assert "Lan bên em sẽ gọi" in first[0], first
assert "trùng SĐT khách #" in pings[-1][1] and "0912345678" in pings[-1][1], pings[-1]

# 10. Photos are noted for the group (seen in Messenger, never re-hosted).
post(say("4004", "", photos=["https://scontent.example/a.jpg"]))
assert "📷 Khách gửi 1 ảnh" in pings[-1][1]

# 10b. Replies off (no FB_BOT_REPLY=1): an ad tap or a question makes no card and no ping; the
#      phone number makes the card and tells the group to call. Nothing is sent to the customer.
app.FB_BOT_REPLY = False
n_pings = len(pings)
post(say("6006", "Giá lắp bao nhiêu?", ad_title="Công tắc cửa cuốn Wi-Fi Hunonic"))
post(say("6006", "Cửa nhà mình lắp được không?"))
assert store.fb_lead("6006") is None and len(pings) == n_pings, pings[n_pings:]
post(say("6006", "số em 0933 222 111"))
lead = store.fb_lead("6006")
assert lead and lead["phone"] == "0933222111" and lead["stage"] == "lead" and lead["lead_received_at"], lead
assert len(pings) == n_pings + 1 and "KHÁCH MỚI TỪ FACEBOOK" in pings[-1][1] and "0933222111" in pings[-1][1], pings[-1]
assert not texts_to("6006"), texts_to("6006")
app.FB_BOT_REPLY = True

# 11. Nothing the bot said breaks a locked rule.
for _, _, t in [s for s in sent if s[0] == "text"]:
    assert not any(p.search(t) for p in guardrails.BANNED_DRAFT_PATTERNS.values()), t

# 12. Pure helpers: the 15-minute promise only inside working hours, phone parsing, masking.
vn = lambda h, m=0: datetime(2026, 11, 24, h, m, tzinfo=messenger.VN)
assert messenger.handoff("Lan", vn(22), "gọi").startswith("7h30 sáng mai")
assert messenger.handoff("Lan", vn(6), "gọi").startswith("7h30 sáng nay")
assert messenger.handoff("Lan", vn(10), "gọi").startswith("Trong 15 phút")
for raw, want in [("0909123456", "0909123456"), ("+84 909.123.456", "0909123456"), ("84909123456", "0909123456"),
                  ("0292 374 0453", "02923740453"), ("1600 x 2200", ""), ("giá 2.100.000", ""), ("09091234", "")]:
    assert messenger.find_phone(raw) == want, (raw, messenger.find_phone(raw))
assert guardrails.mask_vnd("16tr5 hay 2.100.000đ, 500k") == "[số tiền]5 hay [số tiền], [số tiền]"
assert guardrails.mask_vnd("3 trục, 7 khung, 2 cánh") == "3 trục, 7 khung, 2 cánh"
assert messenger.detect_line("", "cửa kéo nhôm") == "cua-keo" and messenger.detect_line("hello") == ""
# Hunonic switch ads say "cửa cuốn" too: the switch greeting wins, lock ads stay locks.
assert messenger.detect_line("Công tắc cửa cuốn Wi-Fi Hunonic", "giá sao em") == "cong-tac"
assert messenger.detect_line("", "Cúp Wi-Fi thì mở cửa sao?") == "cong-tac"
assert messenger.detect_line("Khóa thông minh Hunonic") == "khoa"
assert "800k" in messenger.first_reply("cong-tac", "Lan", vn(10))
assert messenger.first_reply("cua-cuon", "Lan", vn(22), phone="0909123456").endswith("7h30 sáng mai Lan bên em sẽ gọi anh/chị ạ.")
# "bảng giá … ở dưới" only when the catalog images are actually going out below it.
assert "ở dưới" in messenger.first_reply("nhom-kinh", "Lan", vn(10), catalog=True)
assert "ở dưới" not in messenger.first_reply("nhom-kinh", "Lan", vn(10))
assert "ở dưới" not in texts_to("3003")[0], "no cửa cuốn images in this test's catalog folder"

# 13. SLA tick (store, fixed clock): alerts at 5/10/15 then stop; Telegram once at 15;
#     an overnight lead starts counting at 07:30.
def received(cid: int, at: datetime) -> None:
    with store._connect() as db:
        db.execute("UPDATE customers SET lead_received_at = ? WHERE id = ?", (at.isoformat(), cid))


def tick(at: datetime, cid: int) -> list:
    return [a["type"] for a in store.evaluate_sla_tick(now_utc=at) if a["customer_id"] == cid]


day = store.add_web_lead("Anh Tư", "0988000111", "", "Cửa cuốn")
assert store.get_customer(day)["lead_received_at"], "a web lead starts the callback clock"
t0 = datetime(2026, 11, 21, 3, 0, tzinfo=timezone.utc)  # 10:00 VN
received(day, t0)
assert tick(t0 + timedelta(minutes=4), day) == []
assert tick(t0 + timedelta(minutes=5), day) == ["owner_alert"]
assert tick(t0 + timedelta(minutes=10), day) == ["owner_alert"]
assert tick(t0 + timedelta(minutes=15), day) == ["owner_alert", "hughie_telegram_escalation"]
assert tick(t0 + timedelta(minutes=20), day) == [], "3 alerts and one escalation, then quiet"
night = store.add_web_lead("Chị Năm", "0988000222", "", "Cửa kéo")
received(night, datetime(2026, 11, 21, 16, 0, tzinfo=timezone.utc))  # 23:00 VN
morning = datetime(2026, 11, 22, 0, 31, tzinfo=timezone.utc)  # 07:31 VN
assert tick(morning, night) == [], "overnight lead isn't 8 hours late at 07:31"
assert tick(morning + timedelta(minutes=5), night) == ["owner_alert"]
assert tick(datetime(2026, 11, 22, 15, 0, tzinfo=timezone.utc), night) == [], "quiet after 21:00"

# 14. /bot/sla: bot token only; owner alerts → group texts, escalations → Telegram.
assert client.get("/bot/sla").status_code == 403
real_tick = store.evaluate_sla_tick
store.evaluate_sla_tick = lambda: [
    {"type": "owner_alert", "customer_id": 1, "name": "Nguyễn Văn Ba", "phone": "", "facebook": True, "wait_minutes": 5},
    {"type": "hughie_telegram_escalation", "customer_id": 2, "name": "Anh Tư", "phone": "0988000111",
     "facebook": False, "wait_minutes": 15, "acked": False},
]
r = client.get("/bot/sla", headers={"X-Bot-Token": "test-bot-token"})
store.evaluate_sla_tick = real_tick
assert r.status_code == 200, r.text
web = r.json()["web_texts"]
assert len(web) == 1 and "5 PHÚT CHƯA AI NHẬN KHÁCH" in web[0] and "Meta Business Suite" in web[0], web
assert len(telegrams) == 1 and "0988000111" in telegrams[0] and "/leads" in telegrams[0], telegrams

# 15. The leads page and its buttons need the family session.
r = client.post(f"/api/leads/{day}/ack", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/login", "ack must be guarded"
r = client.post(f"/api/leads/{day}/called", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/login", "called must be guarded"
assert client.post("/api/internal/sla/tick").status_code in (404, 405), "the open tick endpoint is gone"
assert client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False).status_code == 303
r = client.get("/leads")
assert r.status_code == 200 and "Nguyễn Văn Ba" in r.text, "Messenger leads show in the queue"
assert "Người phụ trách: <strong>Lan</strong>" in r.text and "shop_owner" not in r.text, "owner = LEAD_OWNER_NAME"

print("tests_smoke_messenger: all passed")

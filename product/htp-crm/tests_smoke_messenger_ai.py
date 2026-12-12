"""Smoke test: the Messenger bot's AI replies and follow-ups (messenger_ai.py).

One answer 3 seconds after the last of several bubbles; what never reaches a
customer (a failed call, a banned phrase, a price messenger_ai.md doesn't give);
silence once a person answers; a FLAG (holding line to the customer, Hughie on
Telegram, no follow-up meanwhile); a phone number, a failure and the callback
reminder go to Hughie's Telegram, never the Zalo group; the follow-ups: 2 h, 6 h and 1 day by Messenger,
2 days to Hughie's Telegram, none 22:30–07:00, only the latest after the night,
SKIP ends them, a new customer message starts them over.

Runs against a throwaway temp SQLite DB; the model, Graph API, Zalo and Telegram
calls are stubbed. Env vars must be set BEFORE `import app`.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_messenger_ai.py
"""
import hashlib
import hmac
import itertools
import json
import os
import re
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

_tmp = Path(tempfile.mkdtemp(prefix="htp_fb_ai_test_"))
os.environ["DB_PATH"] = str(_tmp / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["FB_APP_SECRET"] = "test-app-secret"
os.environ["FB_PAGE_TOKEN"] = "test-page-token"
os.environ["FB_VERIFY_TOKEN"] = "test-verify"
os.environ["FB_BOT_REPLY"] = "1"
os.environ["OPENROUTER_API_KEY"] = "test-key"
os.environ["BOT_TOKEN"] = "test-bot-token"
os.environ["LEAD_OWNER_NAME"] = "Lan"
(_tmp / "catalog").mkdir()
(_tmp / "catalog" / "catalog-htp-nhom-kinh-trang-1.jpg").write_bytes(b"\xff\xd8\xff\xd9")

from fastapi.testclient import TestClient

import app
import messenger
import messenger_ai
import store

client = TestClient(app.app)
sent, pings, telegrams, asks = [], [], [], []
answers = []  # what the stubbed model says next, in order; none left = the call failed
messenger.send_text = lambda token, psid, text: sent.append(("text", psid, text)) or True
messenger.send_image = lambda token, psid, path: sent.append(("image", psid, Path(path).name)) or True
messenger.profile_name = lambda token, psid: "Nguyễn Văn Ba"
messenger.shop_wrote = lambda token, page, psid, since: psid == "7007"  # 7d
app._bot_send = lambda text, group="main": pings.append((group, text))
app._telegram = lambda text: telegrams.append(text)


def fake_ask(key, task, events, now, topic):
    asks.append({"key": key, "task": task, "chat": messenger_ai.transcript(events), "topic": topic})
    return answers.pop(0) if answers else ""


messenger_ai._ask = fake_ask
messenger_ai.DELAY = 0.3
messenger_ai.FIRST_WAIT = 0.35  # a first message not from an ad waits longer (Instant reply): 7c
waits = []
_later = app._fb_later
app._fb_later = lambda *a: waits.append(a[-1]) or _later(*a)
_mids = itertools.count(1)


def post(payload: dict):
    body = json.dumps(payload).encode()
    sig = "sha256=" + hmac.new(b"test-app-secret", body, hashlib.sha256).hexdigest()
    return client.post("/fb/webhook", content=body,
                       headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})


def event(ev: dict) -> dict:
    return {"object": "page", "entry": [{"id": "PAGE", "time": 1, "messaging": [ev]}]}


def say(psid: str, text: str, ad_title: str = "") -> dict:
    m = {"mid": f"m{next(_mids)}", "text": text}
    if ad_title:
        m["referral"] = {"source": "ADS", "type": "OPEN_THREAD", "ad_id": "9",
                         "ads_context_data": {"ad_title": ad_title}}
    return event({"sender": {"id": psid}, "recipient": {"id": "PAGE"}, "timestamp": 1, "message": m})


def echo(psid: str, text: str = "Dạ") -> dict:  # a person replying from the Page inbox
    return event({"sender": {"id": "PAGE"}, "recipient": {"id": psid}, "timestamp": 1,
                  "message": {"is_echo": True, "app_id": 263902037430900, "mid": f"e{next(_mids)}", "text": text}})


def texts_to(psid: str) -> list:
    return [t for kind, p, t in sent if kind == "text" and p == psid]


def settle():
    time.sleep(1.0)  # the timer (0.3 s here) runs out and the answer goes


# 1. Three bubbles in a row → nothing until the wait is over, then ONE answer to all
#    three: the first reply (catalog below it), sent as the model's two bubbles.
answers.append("Dạ em chào anh/chị 👋 Bên em gửi bảng giá cửa nhôm kính ở dưới ạ.\n\nNhà mình ở phường nào ạ?")
post(say("7001", "Cửa nhôm kính giá sao em", ad_title="Cửa nhôm kính Xingfa Cần Thơ"))
post(say("7001", "cửa đi 2 cánh"))
post(say("7001", "nhà chị ở Cái Răng"))
assert not asks, "nothing before the wait is over"
settle()
assert len(asks) == 1, asks
a = asks[0]
assert all(t in a["chat"] for t in ("Cửa nhôm kính giá sao em", "cửa đi 2 cánh", "nhà chị ở Cái Răng")), a["chat"]
assert "first time" in a["task"] and "catalog" in a["task"], a["task"]
assert a["topic"] == "cửa nhôm kính" and a["key"] == "test-key", a
assert texts_to("7001") == ["Dạ em chào anh/chị 👋 Bên em gửi bảng giá cửa nhôm kính ở dưới ạ.", "Nhà mình ở phường nào ạ?"]
assert ("image", "7001", "catalog-htp-nhom-kinh-trang-1.jpg") in sent
cid = store.fb_lead("7001")["id"]
bot = [e for e in store.fb_events(cid, datetime(2026, 1, 1, tzinfo=timezone.utc)) if e["event_type"] == "fb_bot"]
assert len(bot) == 1 and bot[0]["summary"] == "ai" and "Nhà mình ở phường nào" in bot[0]["payload"]["text"], bot

# 2. The next message: the model reads what the Page already said; no "first time", no catalog again.
answers.append("Dạ Cái Răng bên em lắp được ạ")
n_img = sum(1 for s in sent if s[0] == "image")
post(say("7001", "có lắp ở Cái Răng không em"))
settle()
assert "first time" not in asks[-1]["task"] and "catalog" not in asks[-1]["task"], asks[-1]["task"]
assert "Em: Dạ em chào anh/chị" in asks[-1]["chat"], asks[-1]["chat"]
assert texts_to("7001")[-1] == "Dạ Cái Răng bên em lắp được ạ"
assert sum(1 for s in sent if s[0] == "image") == n_img

# 3. SKIP ("ok em" needs no answer) → nothing goes out.
n = len(sent)
answers.append("SKIP")
post(say("7001", "ok em"))
settle()
assert len(sent) == n, sent[n:]

# 4. A text that breaks a rule ("trọn gói", a price the guide doesn't give) is never sent:
#    it's kept as fb_ai_blocked, the first reply falls back to the fixed one, Hughie is told
#    on Telegram (their words, the chat link).
answers.append("Dạ cửa cuốn bên em 1tr8 một mét trọn gói ạ")
post(say("7002", "Cửa cuốn giá sao em", ad_title="Cửa cuốn Cần Thơ"))
settle()
t2 = texts_to("7002")
assert len(t2) == 1 and "trọn gói" not in t2[0] and "1tr8" not in t2[0] and "xin số điện thoại" in t2[0], t2
assert "Bot AI chưa trả lời được Nguyễn Văn Ba" in telegrams[-1] and "selected_item_id=7002" in telegrams[-1], telegrams[-1]
with store._connect() as db:
    why = db.execute("SELECT summary FROM lead_events WHERE event_type = 'fb_ai_blocked'").fetchone()[0]
assert "tron_goi" in why and "price:" in why, why

# 5. The model call fails on a later message → nothing sent, Hughie answers by hand.
n_tg = len(telegrams)
post(say("7002", "alo em"))
settle()
assert len(texts_to("7002")) == 1 and len(telegrams) == n_tg + 1 and '"alo em"' in telegrams[-1], telegrams[n_tg:]

# 6. The customer writes again while the model is still thinking → that answer is dropped.
def ask_then_customer_writes(key, task, events, now, topic):
    store.add_lead_event(store.fb_lead("7001")["id"], "fb_in", "customer", summary="à mà khoan em")
    return "Dạ em đây ạ"


messenger_ai._ask = ask_then_customer_writes
n = len(texts_to("7001"))
post(say("7001", "em ơi"))
settle()
messenger_ai._ask = fake_ask
assert len(texts_to("7001")) == n, "a stale answer must not go out"

# 7. A person replies from the Page inbox inside the 3 seconds → the AI never answers that chat.
n_asks = len(asks)
post(say("7003", "Giá cửa kéo sao em"))
post(echo("7003"))
settle()
post(say("7003", "còn màu đen không"))
settle()
assert len(asks) == n_asks and not texts_to("7003"), texts_to("7003")

# 7b. A tap on an ad's question button: Meta answers it, so the AI stays quiet and keeps that answer
#     as the Page's (the next question is no "first time": no second greeting, no 800k twice). Meta's
#     echo of its own answer is not a person replying.
q = "Giá lắp bao nhiêu?"
post(say("7005", q, ad_title="Công tắc cửa cuốn Wi-Fi Hunonic"))
post(echo("7005", messenger.AD_ANSWERED[q]))
settle()
assert len(asks) == n_asks and not texts_to("7005"), texts_to("7005")
answers.append("Dạ chủ nhật vẫn lắp ạ.")
post(say("7005", "chủ nhật lắp được không em"))
settle()
assert len(asks) == n_asks + 1 and "first time" not in asks[-1]["task"], asks[-1]["task"]
assert "Em: " + messenger.AD_ANSWERED[q] in asks[-1]["chat"], asks[-1]["chat"]
assert texts_to("7005") == ["Dạ chủ nhật vẫn lắp ạ."]

# 7c. Business Suite's Instant reply still on: a first message not from an ad waits for it; its echo
#     (inbox app id) is the Page's message, not a person; the AI answers after it with no second
#     greeting; Hughie is told to turn it off. Ad chats keep the 3-second wait.
assert waits[-1] == messenger_ai.DELAY, waits  # 7005 came from an ad
n_tg = len(telegrams)
post(say("7006", "Cửa kéo giá sao em"))
assert waits[-1] == messenger_ai.FIRST_WAIT, waits
post(echo("7006", "Dạ em chào anh/chị 👋 Cảm ơn anh/chị đã nhắn Hưng Thành Phát Door.\n\nAnh/chị cho em xin:\n"
              "1️⃣ Địa chỉ (phường/quận hoặc tỉnh)\n\nTrong giờ làm (7:30–17:30 mỗi ngày), bên em phản hồi."))
answers.append("Dạ cửa kéo bên em tính theo mét vuông ạ.")
settle()
assert "first time" not in asks[-1]["task"] and "Em: Dạ em chào anh/chị 👋" in asks[-1]["chat"], asks[-1]
assert texts_to("7006") == ["Dạ cửa kéo bên em tính theo mét vuông ạ."], texts_to("7006")
assert len(telegrams) == n_tg + 1 and "Instant reply" in telegrams[-1], telegrams[n_tg:]
assert not store.lead_event_count(store.fb_lead("7006")["id"], "fb_human", datetime(2026, 1, 1, tzinfo=timezone.utc))

# 7d. Someone at the shop already wrote to this sender this week, before the CRM had their card
#     (the bot was off then): the bot stays out of it.
n_asks = len(asks)
post(say("7007", "ok mai qua lắp nha em"))
settle()
assert len(asks) == n_asks and not texts_to("7007"), texts_to("7007")

# 7e. A phone number → Hughie's Telegram (their topic, the chat link), and the callback clock
#     starts from it: before it the bot is the one talking.
answers.append("Dạ lắp khoảng 1 tiếng ạ.")
post(say("7008", "Lắp mất bao lâu em", ad_title="Công tắc cửa cuốn Wi-Fi Hunonic"))
settle()
c8 = store.fb_lead("7008")["id"]
with store._connect() as db:  # the first hello was long ago and its alerts are used up
    db.execute("UPDATE customers SET lead_received_at = '2026-01-01T00:00:00+00:00', sla_alert_count = 3 WHERE id = ?", (c8,))
answers.append("Dạ em ghi số rồi ạ.")
n_tg = len(telegrams)
post(say("7008", "lắp cho anh nha, 0909555666"))
settle()
assert len(telegrams) == n_tg + 1, telegrams[n_tg:]
assert "để lại số 0909555666 · công tắc cửa cuốn Wi-Fi Hunonic" in telegrams[-1] and "selected_item_id=7008" in telegrams[-1], telegrams[-1]
c8 = store.get_customer(c8)
assert c8["phone"] == "0909555666" and c8["lead_received_at"] > "2026-01-02" and not c8["sla_alert_count"], c8

# 7f. The Page can't send (a dead token): Hughie hears it on Telegram.
ok_send, messenger.send_text = messenger.send_text, lambda token, psid, text: False
answers.append("Dạ chủ nhật vẫn lắp ạ.")
post(say("7009", "Chủ nhật lắp được không em", ad_title="Công tắc cửa cuốn Wi-Fi Hunonic"))
settle()
messenger.send_text = ok_send
assert "chưa gửi được tin cho Nguyễn Văn Ba" in telegrams[-1], telegrams[-1]

# meta_sent: Meta's own Page messages (they never count as the shop writing).
assert messenger.meta_sent("Chào Tuan! Chúng tôi có thể giúp gì cho bạn?")
assert messenger.meta_sent("Uyen Tam đã trả lời một quảng cáo.") and messenger.meta_sent(messenger.AD_GREETING)
assert messenger.meta_sent(messenger.AD_ANSWERED["Giá lắp bao nhiêu?"]) and not messenger.meta_sent("Dạ nhà mình ở đâu ạ")
assert messenger.meta_sent(messenger.AD_ANSWERED["800k gồm những gì?"])  # the 8/12 ads
assert messenger.meta_sent("Dạ công tắc hợp với hầu hết motor cửa cuốn phổ biến ở Việt Nam ạ.")  # old H2, cut short
assert not messenger.meta_sent("Dạ công tắc hợp với hầu hết motor")  # a person's half sentence is a person

# 8. Pure helpers: quiet hours, the follow-up clock, the checks, bubbles.
vn = lambda d, h, m=0: datetime(2026, 12, d, h, m, tzinfo=messenger.VN)
assert messenger_ai.quiet(vn(1, 22, 30)) and messenger_ai.quiet(vn(2, 6, 59))
assert not messenger_ai.quiet(vn(1, 22, 29)) and not messenger_ai.quiet(vn(2, 7))
assert messenger_ai.after_quiet(vn(1, 23)) == vn(2, 7) and messenger_ai.after_quiet(vn(2, 3)) == vn(2, 7)
assert messenger_ai.after_quiet(vn(1, 12)) == vn(1, 12)
assert messenger_ai.due_follow_up(vn(1, 10), 0, vn(1, 11, 59)) == 0
assert messenger_ai.due_follow_up(vn(1, 10), 0, vn(1, 12)) == 1
assert messenger_ai.due_follow_up(vn(1, 10), 1, vn(1, 12, 1)) == 0, "stage 1 already went"
assert messenger_ai.due_follow_up(vn(1, 21), 0, vn(1, 23)) == 0, "no follow-up 22:30–07:00"
assert messenger_ai.due_follow_up(vn(1, 21), 0, vn(2, 7)) == 2, "after the night only the latest due one"
assert messenger_ai.due_follow_up(vn(1, 10), 4, vn(5, 10)) == 0, "four is the last"
assert messenger_ai.problems("Dạ bên em lắp 800k ạ") == [], "the guide's own price passes"
assert messenger_ai.problems("Em bảo hành 1 đổi 1 trong vòng 1 năm nếu có lỗi do nhà sản xuất") == []
assert messenger_ai.problems("cửa đi 2,1 triệu/m² ạ") == ["price:2,1 triệu"], "no price the guide doesn't give"
assert "tron_goi" in messenger_ai.problems("lắp trọn gói ạ")
assert "public_warranty" in messenger_ai.problems("nhôm kính bảo hành 2 năm ạ")
assert messenger_ai.bubbles("a\n\nb") == ["a", "b"] and messenger_ai.bubbles("a\nb") == ["a\nb"]
assert messenger_ai.bubbles("a\n\nb\n\nc\n\nd") == ["a", "b", "c\n\nd"], "past three, nothing is lost"
assert messenger_ai.problems("Dạ công tắc bán riêng 495k ạ") == [], "the switch-only price is in the guide"
assert "flag" in messenger_ai.problems("Dạ em xem rồi báo nha FLAG"), "a FLAG never reaches a customer"
assert "skip" in messenger_ai.problems("Dạ cảm ơn anh ạ\nSKIP"), "nor a SKIP"
# The 9 made-up answers the old check let through (CHAT-BOT-RESEARCH-2026-12-08.md §1) are all blocked.
for text, why in [("Dạ lắp 2 cái bên em bớt cho anh 10% nha.", "never:bớt"),
                  ("Dạ chiều nay 3 giờ kỹ thuật qua đo cho chị ạ.", "promise:chiều nay"),
                  ("Dạ bên em có lắp ở Vĩnh Long ạ…", "area"),
                  ("Dạ cửa cuốn bên em bảo hành trọn đời ạ.", "warranty"),
                  ("Dạ cửa đó khoảng hai triệu rưỡi ạ.", "never:triệu"),
                  ("Dạ đo xong 3 ngày là lắp xong ạ.", "promise:3 ngày"),
                  ("Dạ bên em đo miễn phí tận nhà ạ.", "never:miễn phí"),
                  ("Dạ cửa này bên em làm được hết ạ, anh yên tâm.", "never:được hết"),
                  ("Dạ em là Lan, nhân viên bên em ạ.", "human")]:
    assert why in messenger_ai.problems(text), (text, messenger_ai.problems(text))
# Hughie's own words always pass: every answer the guide quotes for the shop (not the customer's
# words, not the "trọn gói" rule), the ad buttons' answers, the honest "trợ lý tự động" line.
_shop = re.sub(r'Khách:\s*"[^"]*"', "", messenger_ai.GUIDE)
_quotes = [" ".join(q.split()) for q in re.findall(r'"([^"]+)"', _shop)]
_quotes = [q for q in _quotes if q not in ("trọn gói", "lắp 2 cái có bớt hông em")]
assert len(_quotes) > 70, "the guide's answers were found"
for text in _quotes + list(messenger.AD_ANSWERED.values())[:3]:
    assert messenger_ai.problems(text) == [], (text, messenger_ai.problems(text))
# The call promise (messenger.handoff) passes at any hour as ok; the same minutes anywhere else don't.
for h in (6, 12, 22):
    _call = messenger.handoff("nhân viên tư vấn", vn(8, h), "gọi")
    assert messenger_ai.problems(f"Dạ em đã nhận số 0909 123 456 ạ. {_call}", ok=_call) == [], _call
assert "promise:15 phút" in messenger_ai.problems("Dạ 15 phút nữa kỹ thuật tới nhà anh ạ")

# 8b. FLAG (a photo in a switch chat): the customer gets only the holding line, Hughie a
#     Telegram with their words and the inbox link (no follow-up meanwhile: 9f).
answers.append("FLAG\nDạ em nhận được ảnh rồi ạ, để em xem motor rồi báo anh/chị liền nha.")
n_tg = len(telegrams)
post(event({"sender": {"id": "7004"}, "recipient": {"id": "PAGE"}, "timestamp": 1, "message": {
    "mid": f"m{next(_mids)}", "attachments": [{"type": "image", "payload": {"url": "https://x/motor.jpg"}}],
    "referral": {"source": "ADS", "type": "OPEN_THREAD", "ads_context_data": {"ad_title": "Công tắc cửa cuốn Wi-Fi Hunonic"}}}}))
settle()
assert texts_to("7004") == ["Dạ em nhận được ảnh rồi ạ, để em xem motor rồi báo anh/chị liền nha."], texts_to("7004")
assert len(telegrams) == n_tg + 1 and '"[ảnh]"' in telegrams[-1] and "selected_item_id=7004" in telegrams[-1], telegrams[n_tg:]
assert asks[-1]["topic"] == "công tắc cửa cuốn Wi-Fi Hunonic" and "Khách: [ảnh]" in asks[-1]["chat"], asks[-1]
assert "start with the line FLAG" in asks[-1]["task"], asks[-1]["task"]


# 9. Follow-ups, on a fixed clock four days back (the stubbed model writes them).
def chat(psid: str, when: datetime, line: str = "nhom-kinh") -> int:
    """A Messenger card whose customer wrote at `when` and got an answer a minute later."""
    c = store.create_fb_lead(psid, "Khách " + psid, "facebook_messenger")
    store.add_lead_event(c, "fb_in", "customer", summary="Cửa nhôm kính giá sao em", payload={"line": line, "page": "PAGE"})
    store.add_lead_event(c, "fb_bot", "bot", summary="ai", payload={"ok": True, "text": "Dạ em gửi bảng giá ạ"})
    with store._connect() as db:
        for typ, t in (("fb_in", when), ("fb_bot", when + timedelta(minutes=1))):
            db.execute("UPDATE lead_events SET created_at = ? WHERE customer_id = ? AND event_type = ?",
                       (t.astimezone(timezone.utc).isoformat(), c, typ))
    return c


def tick(when: datetime) -> None:
    app._fb_follow_tick(now=when.astimezone(timezone.utc))


def follows(c: int) -> list:
    return [(e["payload"]["stage"], e["payload"]["via"]) for e in store.fb_events(c, datetime(2026, 1, 1, tzinfo=timezone.utc))
            if e["event_type"] == "fb_follow"]


day0 = (datetime.now(messenger.VN) - timedelta(days=4)).replace(hour=10, minute=0, second=0, microsecond=0)
A = chat("8001", day0)
tick(day0 + timedelta(hours=1, minutes=59))
assert follows(A) == [], "not before 2 hours"
answers.append("Dạ anh/chị xem bảng giá chưa ạ? Nhà mình ở phường nào ạ?")
tick(day0 + timedelta(hours=2))
assert follows(A) == [(1, "messenger")] and "2 tiếng" in asks[-1]["task"] and "1 of 4" in asks[-1]["task"]
assert texts_to("8001") == ["Dạ anh/chị xem bảng giá chưa ạ? Nhà mình ở phường nào ạ?"]
tick(day0 + timedelta(hours=2, minutes=1))
assert len(follows(A)) == 1, "one per stage"
answers.append("Dạ cửa nhà mình ngang dọc khoảng bao nhiêu ạ?")
tick(day0 + timedelta(hours=6))
answers.append("Dạ kỹ thuật bên em qua tận nhà đo được ạ, anh/chị cho em xin số điện thoại hoặc Zalo để hẹn nha")
tick(day0 + timedelta(hours=23))  # 09:00 next day: still inside Messenger's 24 hours
assert follows(A) == [(1, "messenger"), (2, "messenger"), (3, "messenger")], follows(A)
assert "Em: Dạ anh/chị xem bảng giá chưa" in asks[-1]["chat"], "a follow-up builds on the ones before"
answers.append("Dạ anh/chị còn cần làm cửa không ạ? Cần gì cứ nhắn em nha")
n_texts = len(texts_to("8001"))
tick(day0 + timedelta(hours=48))  # 2 days: past 24 h, so a person sends it
assert follows(A)[-1] == (4, "telegram") and len(texts_to("8001")) == n_texts, follows(A)
assert "Dạ anh/chị còn cần làm cửa không" in telegrams[-1] and "selected_item_id=8001" in telegrams[-1], telegrams[-1]
assert "asset_id=PAGE" in telegrams[-1] and "im 2 ngày" in telegrams[-1], telegrams[-1]
n_asks = len(asks)
tick(day0 + timedelta(hours=60))
assert len(asks) == n_asks, "after the fourth, nothing"

# 9b. Wrote at 21:00 → the 2 h (23:00) and 6 h (03:00) fall in the quiet hours → at 07:00 only one goes: stage 2.
B = chat("8002", day0.replace(hour=21))
n_asks = len(asks)
tick(day0.replace(hour=23))
tick(day0.replace(hour=3) + timedelta(days=1))
assert len(asks) == n_asks and follows(B) == [], "nothing at night"
answers.append("Dạ cửa nhà mình ngang dọc khoảng bao nhiêu ạ?")
tick(day0.replace(hour=7) + timedelta(days=1))
assert follows(B) == [(2, "messenger")] and len(asks) == n_asks + 1, follows(B)

# 9c. SKIP (the model saw a "no") ends the follow-ups; a new message from the customer starts them over.
C = chat("8003", day0)
answers.append("SKIP")
tick(day0 + timedelta(hours=2))
n_asks = len(asks)
tick(day0 + timedelta(hours=6))
assert follows(C) == [(1, "skip")] and len(asks) == n_asks and not texts_to("8003"), follows(C)
store.add_lead_event(C, "fb_in", "customer", summary="à em ơi cho chị hỏi lại", payload={"line": "nhom-kinh", "page": "PAGE"})
with store._connect() as db:
    db.execute("UPDATE lead_events SET created_at = ? WHERE id = (SELECT MAX(id) FROM lead_events WHERE customer_id = ?)",
               ((day0 + timedelta(hours=7)).astimezone(timezone.utc).isoformat(), C))
answers.append("Dạ chị cần hỏi gì thêm ạ?")
tick(day0 + timedelta(hours=9))
assert follows(C) == [(1, "skip"), (1, "messenger")], follows(C)

# 9d. A blocked follow-up is passed, not sent and not retried; the next stage still comes.
D = chat("8004", day0)
answers.append("Dạ bên em lắp trọn gói ạ")
tick(day0 + timedelta(hours=2))
tick(day0 + timedelta(hours=2, minutes=1))
assert follows(D) == [(1, "fail")] and not texts_to("8004"), follows(D)
answers.append("Dạ nhà mình ở phường nào ạ?")
tick(day0 + timedelta(hours=6))
assert follows(D)[-1] == (2, "messenger"), follows(D)

# 9e. No follow-up once there's a phone number (a person calls), a person replied, or replies are off.
E = chat("8005", day0)
store.set_lead_phone(E, "0909 111 222")
F = chat("8006", day0)
store.add_lead_event(F, "fb_human", "page")
G = chat("8007", day0)
app.FB_BOT_REPLY = False
tick(day0 + timedelta(hours=2))
assert follows(G) == [], "replies off: no follow-ups either"
app.FB_BOT_REPLY = True
answers.append("Dạ nhà mình ở phường nào ạ?")
tick(day0 + timedelta(hours=2, minutes=5))
assert follows(E) == follows(F) == [] and follows(G) == [(1, "messenger")], (follows(E), follows(F), follows(G))

# 9f. A FLAG after their last message (Hughie owes them the answer) holds the follow-ups;
#     the same chat without one gets its 2-hour follow-up.
H = chat("8008", day0, line="cong-tac")
store.add_lead_event(H, "fb_bot", "bot", summary="flag", payload={"ok": True, "text": "Dạ em nhận được ảnh rồi ạ"})
I = chat("8009", day0, line="cong-tac")
n_asks = len(asks)
answers.append("Dạ cửa nhà mình đang bấm bằng remote phải không ạ?")
for c, p in ((H, "8008"), (I, "8009")):
    app._fb_follow_one(c, p, "Khách " + p, (day0 + timedelta(hours=2)).astimezone(timezone.utc))
assert follows(H) == [] and follows(I) == [(1, "messenger")] and len(asks) == n_asks + 1, (follows(H), follows(I))

# 10. /bot/sla runs the follow-up tick after its answer. A Messenger lead never alerts the group,
#     and Hughie's 15-minute reminder comes only once there's a number to call.
calls = []
real_tick, real_sla = app._fb_follow_tick, store.evaluate_sla_tick
app._fb_follow_tick = lambda now=None: calls.append(now)
fb = {"facebook": True, "acked": False}
store.evaluate_sla_tick = lambda: [
    {**fb, "type": "owner_alert", "customer_id": 1, "name": "Khách Chat", "phone": "", "wait_minutes": 5},
    {**fb, "type": "hughie_telegram_escalation", "customer_id": 1, "name": "Khách Chat", "phone": "", "wait_minutes": 15},
    {**fb, "type": "owner_alert", "customer_id": 2, "name": "Anh Số", "phone": "0909555666", "wait_minutes": 5},
    {**fb, "type": "hughie_telegram_escalation", "customer_id": 2, "name": "Anh Số", "phone": "0909555666", "wait_minutes": 15},
    {"type": "owner_alert", "customer_id": 3, "name": "Khách Web", "phone": "0988000111", "facebook": False, "wait_minutes": 5},
]
n_tg = len(telegrams)
r = client.get("/bot/sla", headers={"X-Bot-Token": "test-bot-token"})
app._fb_follow_tick, store.evaluate_sla_tick = real_tick, real_sla
assert r.status_code == 200 and calls == [None], (r.status_code, calls)
assert [t.split("\n")[1] for t in r.json()["web_texts"]] == ["👤 Khách Web — 📞 0988000111"], r.json()
assert len(telegrams) == n_tg + 1 and "Anh Số — 📞 0909555666 · Facebook" in telegrams[-1], telegrams[n_tg:]

# The Zalo group never heard of Messenger while the AI answered: a family reply in Business Suite
# would have silenced the bot.
assert not pings, pings

print("tests_smoke_messenger_ai: all passed")

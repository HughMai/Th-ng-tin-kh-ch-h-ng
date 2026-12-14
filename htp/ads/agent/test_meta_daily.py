"""meta_daily.py on fake Meta data and a throwaway CRM db.

    python -I -X utf8 htp/ads/agent/test_meta_daily.py [--show]   # --show prints the sample report and pings
"""
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta_daily as md  # noqa: E402

PAGE = "104890471381054"
NOW = datetime(2026, 12, 6, 0, 5, tzinfo=timezone.utc)  # 07:05 VN, when cron runs it


def msg(at, frm, text=""):
    return {"id": f"m_{frm}_{at}", "created_time": at, "from": {"id": frm}, "message": text}


def thread(psid, name, *msgs):
    return {"participants": {"data": [{"id": psid, "name": name}, {"id": PAGE, "name": "HTP"}]},
            "messages": {"data": list(reversed(msgs))}}  # Graph lists newest first


CHAT1 = [{"action_type": md.CHAT, "value": "1"}]
FAKE = {
    "act_1/campaigns": [
        {"id": "c1", "name": "Hunonic", "effective_status": "ACTIVE", "start_time": "2026-12-01T17:00:00+0700",
         "stop_time": "2026-12-07T23:00:00+0700"},
        {"id": "c2", "name": "Tin nhan Can Tho", "effective_status": "ACTIVE", "start_time": "2026-12-05T10:00:00+0700"},
        {"id": "c3", "name": "Old and off", "effective_status": "PAUSED", "start_time": "2026-10-01T10:00:00+0700"}],
    "act_1/adsets": [{"campaign_id": "c1", "effective_status": "ACTIVE", "daily_budget": "100000"},
                     {"campaign_id": "c2", "effective_status": "ACTIVE", "daily_budget": "60000"}],
    "act_1/ads": [{"name": "H1", "campaign_id": "c1", "effective_status": "ACTIVE"},
                  {"name": "H2", "campaign_id": "c1", "effective_status": "ACTIVE"},
                  {"name": "H3", "campaign_id": "c1", "effective_status": "DISAPPROVED"}],
    ("act_1/insights", "yesterday"): [{"campaign_id": "c1", "ad_name": "H2", "spend": "41702", "actions": CHAT1},
                                      {"campaign_id": "c1", "ad_name": "H1", "spend": "640"}],
    ("act_1/insights", "last_7d"): [{"campaign_id": "c1", "ad_name": "H2", "spend": "141702", "actions": CHAT1 * 1},
                                    {"campaign_id": "c1", "ad_name": "H1", "spend": "640"},
                                    {"campaign_id": "c1", "ad_name": "deleted ad", "spend": "20000", "actions": CHAT1}],
    # a boost from a personal ad account, shown to the whole country (5/12); Meta lists it before HTP's own
    "me/adaccounts": [{"id": "act_2", "name": "Phan Hồng"}, {"id": "act_1", "name": "HTP Door - Ads"}],
    "act_2/campaigns": [{"id": "b1", "name": "Bài viết: cúp Wi-Fi", "effective_status": "ACTIVE",
                         "start_time": "2026-12-05T10:00:00+0700"}],
    "act_2/adsets": [{"campaign_id": "b1", "effective_status": "ACTIVE", "targeting": {"geo_locations": {"countries": ["VN"]}}}],
    "act_2/ads": [{"name": "boost", "campaign_id": "b1", "effective_status": "ACTIVE"}],
    ("act_2/insights", "yesterday"): [{"campaign_id": "b1", "ad_name": "boost", "spend": "30000", "actions": CHAT1}],
    ("act_2/insights", "last_7d"): [{"campaign_id": "b1", "ad_name": "boost", "spend": "60000", "actions": CHAT1}],
    PAGE: {"access_token": "PAGE-TOKEN"},
    f"{PAGE}/conversations": [
        # answered 3h16m late; the ad's greeting comes before the customer's message and isn't a reply
        thread("100", "Uyên Khâu", msg("2026-12-05T03:33:48+0000", PAGE, "Chào Uyên"),
               msg("2026-12-05T03:33:49+0000", "100", "Giá lắp bao nhiêu?"),
               msg("2026-12-05T06:50:28+0000", PAGE, "800 anh ạ")),
        # an auto-reply 10 s later is not a person: still waiting; the number is a CRM customer with a báo giá
        thread("200", "Trần B", msg("2026-12-05T23:00:00+0000", "200", "Cửa nhôm kính, số em +84 909.123.456"),
               msg("2026-12-05T23:00:10+0000", PAGE, "Cảm ơn bạn đã nhắn tin")),
        # matched by Messenger id; chốt after writing in
        thread("300", "Lê C", msg("2026-12-04T02:00:00+0000", "300", "Cửa cuốn"),
               msg("2026-12-04T02:05:00+0000", PAGE, "Dạ anh để lại số nha")),
        # a number the CRM doesn't have
        thread("400", "Phạm D", msg("2026-12-03T05:00:00+0000", "400", "0911 222 333"),
               msg("2026-12-03T05:20:00+0000", PAGE, "Dạ em gọi liền")),
        # older than 7 days: left out
        thread("500", "Old Thread", msg("2026-11-20T05:00:00+0000", "500", "hello")),
    ],
}


def fake_graph(path, tok, **params):
    return FAKE.get((path, params.get("date_preset"))) or FAKE[path]


def crm():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, phone TEXT, zalo_phone TEXT, fb_psid TEXT);
        CREATE TABLE quotes (customer_id INTEGER, value_vnd INTEGER, created_at TEXT);
        CREATE TABLE orders (customer_id INTEGER, value_vnd INTEGER, created_at TEXT);
        INSERT INTO customers VALUES (7, 'Trần B', '0909 123 456', NULL, NULL), (9, 'Lê C', '', NULL, '300');
        INSERT INTO quotes VALUES (7, 5000000, '2026-12-05 23:30:00'), (9, 3500000, '2026-12-04 03:00:00');
        INSERT INTO orders VALUES (7, 9000000, '2026-11-01 08:00:00'), (9, 3500000, '2026-12-04 09:00:00');
    """)
    return db


ENV = {"FB_USER_TOKEN": "T", "FB_AD_ACCOUNT": "act_1", "FB_PAGE_ID": PAGE}

md.graph = fake_graph
text = md.report(ENV, crm(), NOW)
if "--show" in sys.argv:
    print(text)
lines = {ln.split(" · ")[0]: ln for ln in text.splitlines()}

assert md.vnd(1_260_000) == "₫1,26tr" and md.vnd(1_000_000) == "₫1tr" and md.vnd(64087) == "₫64k"
assert md.vnd(640) == "₫1k" and md.vnd(0) == "₫0"
assert md.find_phone("số em +84 909.123.456 nha") == "0909123456" and md.find_phone("cửa 3m x 2m") == ""
assert "Hunonic · ₫100k/day · ends 07/12" in text, text
assert "7 days: ₫162k · 2 chats · ₫81k/chat" in text, "deleted ad's spend still counts"
assert "🚩 H3: disapproved" in text and "⏰ Ends 07/12 23:00" in text
assert "Tin nhan Can Tho · ₫60k/day" in text and "🚩 On, but no ad in it is live" in text
assert "Old and off" not in text and "Old Thread" not in text
assert "first reply 3h16m 🐢" in lines["• Uyên Khâu"] and "no phone yet" in lines["• Uyên Khâu"]
assert "⏳ no reply since 06/12 06:00 (1h05m)" in lines["• Trần B"], lines["• Trần B"]
assert "first reply" not in lines["• Trần B"], "an auto-reply is not a person"
assert "CRM #7 · báo giá ₫5tr" in lines["• Trần B"], "the old 01/11 order is not this chat's"
assert "CRM #9 · chốt ₫3,5tr ✅" in lines["• Lê C"] and "first reply 5m" in lines["• Lê C"]
assert "📞 0911222333, not in the CRM yet" in lines["• Phạm D"] and "🐢" in lines["• Phạm D"]
assert "7 days: ₫222k → 3 chats (Meta) → 4 in the inbox → 3 phones → 2 báo giá → 1 chốt (₫3,5tr, ₫222k ads per chốt)" in text, text
flag = "🚩 Ad account “Phan Hồng” (not HTP Door - Ads): boost only from HTP Door - Ads, 20 km around the workshop."
assert text.index("Hunonic ·") < text.index(flag + "\nBài viết: cúp Wi-Fi\n"), "HTP's own account first, the other flagged"
assert text.count("🚩 Shown to the whole country") == 1 and text.index("🚩 Shown") > text.index("Bài viết"), text
assert "Replies: 3/4 answered · median first reply 20m · 3 waited over 15 min · ⏳ 1 still waiting" in text, text


def broken(path, tok, **params):  # Meta's half fails; the inbox half must still come through
    if path.endswith("insights"):
        raise RuntimeError("Meta insights: Error validating access token (code 190)")
    return fake_graph(path, tok, **params)


md.graph = broken
text = md.report(ENV, crm(), NOW)
assert "⚠️ Meta numbers failed: Meta insights: Error validating access token (code 190)" in text
assert "• Uyên Khâu" in text and "7 days:" not in text


def other_broken(path, tok, **params):  # only the other account fails: HTP's numbers still come through
    if path.startswith("act_2/"):
        raise RuntimeError("Meta campaigns: no permission (code 200)")
    return fake_graph(path, tok, **params)


md.graph = other_broken
text = md.report(ENV, crm(), NOW)
assert "⚠️ Ad account “Phan Hồng” failed: Meta campaigns: no permission (code 200)" in text and "Hunonic ·" in text, text

# ---- pings to Hughie's bot ----
sent = []
md.tg = lambda token, chat, text, thread="": sent.append((token, chat, text))
md.graph = fake_graph
PENV = {**ENV, "PING_BOT_TOKEN": "BOT", "PING_CHAT_ID": "42"}
state = {}
md.ping(PENV, state, NOW)
assert not sent and state["seen"], "the first run only learns what's there"

convs = FAKE[f"{PAGE}/conversations"]
convs[1]["messages"]["data"].insert(0, msg("2026-12-06T00:04:00+0000", "200", "Em ở Bình Thủy"))
convs.insert(0, thread("600", "Ngô E", msg("2026-12-06T00:03:00+0000", "600", "Cửa cuốn giá sao, sđt 0987 654 321"),
                       msg("2026-12-06T00:03:20+0000", PAGE, "auto reply")))
convs.append(thread("700", "Late F", msg("2026-12-05T10:00:00+0000", "700", "came in 14h ago, never seen")))
md.ping(PENV, state, NOW)
if "--show" in sys.argv:
    print("\n---- pings ----\n" + "\n\n".join(s[2] for s in sent))
assert len(sent) == 2 and all(s[:2] == ("BOT", "42") for s in sent), sent
new_one, again = sent[0][2], sent[1][2]
assert new_one.startswith("💬 Ngô E 🆕 · Messenger 07:03") and "📞 0987654321" in new_one, new_one
assert "selected_item_id=600" in new_one and "auto reply" not in new_one, "Page messages never ping"
assert again.startswith("💬 Trần B · Messenger 07:04\nEm ở Bình Thủy\n↪"), "a returning customer, no 🆕"
md.ping(PENV, state, NOW)
assert len(sent) == 2, "each message pings once"

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "meta_ping.json"
    path.write_text("{broken", encoding="utf-8")
    md.graph = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Meta conversations: boom (code 190)"))
    md.run_ping(PENV, path, NOW)
    md.run_ping(PENV, path, NOW)
    assert [s[2].split(":")[0] for s in sent[2:]] == ["⚠️ Messenger pings stopped"], "one alert while down, not one a minute"
    md.graph = fake_graph
    md.run_ping(PENV, path, NOW)
    assert sent[-1][2] == "✅ Messenger pings work again." and len(sent) == 4, sent[2:]
print("ok: meta_daily 29 checks")

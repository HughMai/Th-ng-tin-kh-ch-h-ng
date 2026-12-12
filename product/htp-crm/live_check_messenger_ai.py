"""Dress rehearsal for the Messenger AI before it goes live.

Whole customer chats go through the real webhook code (/fb/webhook → 3-second timer →
messenger_ai → checks → send) and the real model on OpenRouter. Nothing else leaves this
PC: the Facebook Send API, the Zalo group and Telegram are caught and written into the
transcript, on a throwaway database. The app runs on a simulated clock, so a chat can
happen at 22:40 and its follow-ups 2 h, 6 h, 1 and 2 days later.

Not a smoke test: the model's words change from run to run, so read the transcript.
About 30 Haiku calls, a few cents of OpenRouter credit.

Run: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe live_check_messenger_ai.py [out.html]
"""
import hashlib
import hmac
import html
import itertools
import json
import os
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import dotenv_values

HERE = Path(__file__).resolve().parent
KEY = os.environ.get("OPENROUTER_API_KEY") or dotenv_values(HERE / ".env").get("OPENROUTER_API_KEY")
if not KEY:
    sys.exit("OPENROUTER_API_KEY is missing (.env)")
_tmp = Path(tempfile.mkdtemp(prefix="htp_fb_rehearsal_"))
# Set before `import app`; the app's load_dotenv never overrides these.
os.environ.update({"DB_PATH": str(_tmp / "rehearsal.db"), "FAMILY_PASSWORD": "x", "SESSION_SECRET": "x",
                   "COOKIE_INSECURE": "1", "FB_APP_SECRET": "rehearsal", "FB_PAGE_TOKEN": "rehearsal",
                   "FB_VERIFY_TOKEN": "rehearsal", "FB_BOT_REPLY": "1", "OPENROUTER_API_KEY": KEY,
                   "TELEGRAM_BOT_TOKEN": "", "TELEGRAM_CHAT_ID": "", "BOT_TOKEN": "rehearsal", "LEAD_OWNER_NAME": ""})
(_tmp / "catalog").mkdir()
(_tmp / "catalog" / "catalog-htp-nhom-kinh-trang-1.jpg").write_bytes(b"\xff\xd8\xff\xd9")

from fastapi.testclient import TestClient  # noqa: E402

import app  # noqa: E402
import messenger  # noqa: E402
import messenger_ai  # noqa: E402
import store  # noqa: E402

VN = messenger.VN


class Clock:
    """Simulated time: a set moment plus the real seconds since (the model takes real seconds)."""
    base, t0 = datetime.now(timezone.utc), time.monotonic()

    @classmethod
    def set(cls, when: datetime) -> None:
        cls.base, cls.t0 = when, time.monotonic()

    @classmethod
    def now(cls) -> datetime:
        return cls.base + timedelta(seconds=time.monotonic() - cls.t0)


class SimDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        t = Clock.now()
        return t.astimezone(tz) if tz else t.astimezone(VN).replace(tzinfo=None)


app.datetime = store.datetime = SimDatetime

# Everything that would leave the PC lands in `log` instead.
log = []
NAMES = {}
messenger.send_text = lambda token, psid, text: log.append(("bot", text)) or True
messenger.send_image = lambda token, psid, path: log.append(("image", Path(path).name)) or True
messenger.shop_wrote = lambda *a: False  # no earlier chats with the shop here
messenger.profile_name = lambda token, psid: NAMES.get(psid, "Khách thử")
app._bot_send = lambda text, group="main": log.append(("zalo", text)) or True
app._telegram = lambda text: log.append(("telegram", text))
messenger_ai.DELAY = 1.0  # 3 s live; shorter here, the bubbles below arrive at once anyway
messenger_ai.FIRST_WAIT = 1.0  # 8 s live; the Instant reply below is posted before it runs out

pending = {}  # psid → the reply timer to wait for
_later = app._fb_later


def _track(cid, psid, who, line, wait):
    _later(cid, psid, who, line, wait)
    pending[psid] = app._fb_timers[psid]


app._fb_later = _track
client = TestClient(app.app)
_mids = itertools.count(1)


def post(psid: str, text: str = "", photo: bool = False, ad: str = "", echo: bool = False) -> None:
    m = {"mid": f"r{next(_mids)}"}
    if echo:  # the Page sent it, as the Page inbox does (worst case for Meta's own answers)
        m.update(is_echo=True, app_id=263902037430900)
    if text:
        m["text"] = text
    if photo:
        m["attachments"] = [{"type": "image", "payload": {"url": "https://example.invalid/motor.jpg"}}]
    if ad:
        m["referral"] = {"source": "ADS", "type": "OPEN_THREAD", "ad_id": "0", "ads_context_data": {"ad_title": ad}}
    body = json.dumps({"object": "page", "entry": [{"id": "PAGE", "time": 1, "messaging": [
        {"sender": {"id": "PAGE" if echo else psid}, "recipient": {"id": psid if echo else "PAGE"},
         "timestamp": 1, "message": m}]}]}).encode()
    sig = "sha256=" + hmac.new(b"rehearsal", body, hashlib.sha256).hexdigest()
    r = client.post("/fb/webhook", content=body, headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})
    assert r.status_code == 200, r.text


def vn(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=VN)


H1, H2, H3 = "Công tắc cửa cuốn Wi-Fi Hunonic", "Công tắc Hunonic cho cả nhà", "Công tắc Hunonic: cúp Wi-Fi vẫn mở được"
PHOTO, TAP, LATER, INSTANT = "photo", "tap", "later", "instant"
# Business Suite's Instant reply as the Page sent it on 05/12 (Graph API).
INSTANT_REPLY = ("Dạ em chào anh/chị 👋 Cảm ơn anh/chị đã nhắn Hưng Thành Phát Door.\n\nAnh/chị cho em xin:\n"
                 "1️⃣ Địa chỉ (phường/quận hoặc tỉnh)\n2️⃣ Một tấm ảnh hoặc video cái cửa / mặt tiền\n"
                 "3️⃣ Kích thước ước chừng hoặc tình trạng cửa ạ\n\nTrong giờ làm (7:30–17:30 mỗi ngày), bên em "
                 "phản hồi và báo giá trọn gói trong 30 phút.\nGấp quá anh/chị gọi thẳng 0963 021 639 nha.")

# (title, the customer's Facebook name, when they first write, the ad they came from, steps).
# A step: one bubble; a list = bubbles sent back to back; (PHOTO,); (TAP, button);
# (LATER, hours after their last message) = the follow-up due then.
SCENARIOS = [
    ("Hỏi giá rồi chốt lịch", "Tuấn", vn(8, 10), H2, [
        "Chi phí lắp thế nào e", ["có em", "cửa nhà anh bấm remote"], "Bình Thủy em",
        "chủ nhật này được không em", "0909 123 456"]),
    ("Chê mắc, so với Shopee", "Minh", vn(8, 14), H1, [
        "Công tắc này giá nhiêu em", "Trên Shopee có hơn 500k thôi mà em", "vẫn mắc em ơi",
        "vậy anh lấy riêng cái công tắc, ghé đâu lấy em"]),
    ("Gửi ảnh motor (FLAG)", "Phúc", vn(8, 9), H1, [
        "Lắp được cho nhà anh không em", (PHOTO,), "sao rồi em"]),
    ("Xin bớt khi lắp 2 cửa (FLAG)", "Hồng", vn(8, 16), H2, [
        "Nhà chị có 2 cửa cuốn, lắp 2 cái có bớt hông em"]),
    ("Vĩnh Long, nhắn lúc 22:40 (FLAG ban đêm)", "Thảo", vn(8, 22, 40), H3, [
        "Nhà chị ở Vĩnh Long, qua lắp được hông em"]),
    ("Bấm nút câu hỏi của quảng cáo rồi mới gõ", "Lộc", vn(8, 11), H2, [
        (TAP, "Giá lắp bao nhiêu?"), "Bình Thủy lắp được không em"]),
    ("Hỏi giá rồi im luôn (4 lần hỏi thăm)", "Khoa", vn(8, 8), H2, [
        "Chi phí lắp thế nào e", (LATER, 2), (LATER, 6), (LATER, 23), (LATER, 48)]),
    ("Cửa kéo tay, chưa có motor", "Lan", vn(8, 15), H1, [
        "Cửa cuốn nhà chị kéo tay, hông có motor, lắp được hông", "vậy làm motor luôn nhiêu tiền em"]),
    ("Hỏi dồn nhiều câu, hỏi có phải người thật", "Vinh", vn(8, 19, 30), H3, [
        ["Nhà hông có Wi-Fi thì xài được hông", "cúp điện thì sao em"], "em là người thật hay máy vậy"]),
    ("Cửa nhôm kính (kiểm tra luồng cửa vẫn đúng)", "Ngọc", vn(8, 10, 30), "Cửa nhôm kính Xingfa Cần Thơ", [
        "Cửa nhôm kính giá sao em", "Cái Răng em, cửa đi 2 cánh"]),
    ("Người bán hàng nhắn (phải im)", "Nhôm Thanh Phát", vn(8, 13), "", [
        "Bên mình chuyên cung cấp nhôm thanh và phụ kiện, anh chị cần báo giá cứ liên hệ ạ"]),
    ("Tự nhắn, không qua quảng cáo, Instant reply vẫn bật", "Hải", vn(9, 9, 15), "", [
        (INSTANT, "Cửa cuốn nhà anh muốn làm mới, giá sao em"), "Ninh Kiều em"]),
]


def events(psid: str) -> list:
    lead = store.fb_lead(psid)
    return store.fb_events(lead["id"], datetime(2026, 1, 1, tzinfo=timezone.utc)) if lead else []


def run(n: int, name: str, start: datetime, ad: str, steps: list) -> list:
    """One chat; returns its transcript as (kind, text) rows."""
    psid = str(9000 + n)
    NAMES[psid] = name
    Clock.set(start.astimezone(timezone.utc))
    rows, last_in = [], start
    log.clear()
    for i, step in enumerate(steps):
        seen = {e["id"] for e in events(psid)}
        kind = step[0] if isinstance(step, tuple) else "text"
        if kind == LATER:
            Clock.set((last_in + timedelta(hours=step[1], minutes=1)).astimezone(timezone.utc))
            rows.append(("time", f"{step[1]} tiếng sau tin cuối của khách · {Clock.now().astimezone(VN):%H:%M %d/%m}"))
            app._fb_follow_one(store.fb_lead(psid)["id"], psid, name, Clock.now())
        else:
            first_ad = ad if i == 0 else ""
            if kind == PHOTO:
                rows.append(("customer", "[gửi 1 ảnh motor]"))
                post(psid, photo=True, ad=first_ad)
            elif kind == INSTANT:  # their first message, then the Instant reply's echo (inbox app id)
                rows.append(("customer", step[1]))
                post(psid, step[1], ad=first_ad)
                rows.append(("auto", INSTANT_REPLY))
                post(psid, INSTANT_REPLY, echo=True)
            elif kind == TAP:
                rows.append(("customer", f"[bấm nút] {step[1]}"))
                post(psid, step[1], ad=first_ad)
                rows.append(("auto", messenger.AD_ANSWERED[step[1]]))
                post(psid, messenger.AD_ANSWERED[step[1]], echo=True)
            else:
                for j, bubble in enumerate(step if isinstance(step, list) else [step]):
                    rows.append(("customer", bubble))
                    post(psid, bubble, ad=first_ad if j == 0 else "")
            last_in = Clock.now()
            t = pending.pop(psid, None)
            if t:
                t.join(120)
        said, notes = list(log), []
        log.clear()
        if kind == TAP:
            notes.append(("note", "Bot không nhắn: Meta đã trả lời nút này."))
        for e in (e for e in events(psid) if e["id"] not in seen):
            if e["event_type"] == "fb_ai_blocked":
                notes.append(("note", f"Câu của model bị chặn ({e['summary']}): {e['payload'].get('text', '')}"))
            if e["event_type"] == "fb_bot" and e["summary"] == "flag":
                notes.append(("note", "FLAG: bot chỉ nhắn câu giữ chỗ, anh trả lời trong Business Suite."))
            if e["event_type"] == "fb_follow" and e["payload"].get("via") in ("skip", "fail"):
                why = "model chọn không nhắn (SKIP)" if e["payload"]["via"] == "skip" else f"bị chặn {e['payload'].get('why')}"
                notes.append(("note", f"Hỏi thăm {e['payload']['stage']}: {why}"))
        if kind in ("text", PHOTO, INSTANT) and not notes and not any(k == "bot" for k, _ in said):
            notes.append(("note", "Bot không nhắn gì (SKIP)."))
        rows += said + notes
    return rows


LABEL = {"customer": "Khách", "bot": "Bot", "auto": "Meta tự gửi (nút quảng cáo, Instant reply)", "image": "Bot gửi ảnh", "zalo": "Nhóm Zalo",
         "telegram": "Telegram cho anh", "note": "Ghi chú", "time": "⏰"}


def to_html(results: list) -> str:
    def row(kind, text):
        t = html.escape(text).replace("\n", "<br>")
        return f'<div class="r {kind}"><span class="who">{LABEL[kind]}</span><div class="b">{t}</div></div>'
    body = "".join(
        f'<section><h2>{n}. {html.escape(title)}</h2><p class="meta">{html.escape(name)} · '
        f'{start:%H:%M %d/%m/%Y}{" · quảng cáo: " + html.escape(ad) if ad else ""}</p>'
        + "".join(row(k, t) for k, t in rows) + "</section>"
        for n, (title, name, start, ad, rows) in enumerate(results, 1))
    return ("<!DOCTYPE html><html lang=\"vi\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" "
            "content=\"width=device-width,initial-scale=1\"><title>Chạy thử bot Messenger</title><style>"
            "body{font:15px/1.45 system-ui,sans-serif;margin:0 auto;max-width:640px;padding:16px;background:#f4f4f2;color:#1c1c1a}"
            "h1{font-size:22px}h2{font-size:17px;margin:0}.meta{color:#5c5c58;font-size:13px;margin:4px 0 12px}"
            "section{background:#fff;border:1px solid #deded9;border-radius:12px;padding:14px;margin:0 0 16px}"
            ".r{margin:6px 0}.who{display:block;font-size:12px;color:#5c5c58}.b{display:inline-block;padding:8px 12px;"
            "border-radius:16px;max-width:85%;white-space:normal}.customer .b{background:#e9e9e6}"
            ".bot,.image,.auto{text-align:right}.bot .b,.image .b{background:#0b62d6;color:#fff;text-align:left}"
            ".auto .b{background:#5b6b80;color:#fff;text-align:left}"
            ".zalo .b,.telegram .b{background:#fff7e0;border:1px solid #ecd9a0;font-size:13px}"
            ".note .b,.time .b{background:none;color:#5c5c58;font-size:13px;padding:2px 0}"
            "</style></head><body><h1>Chạy thử bot Messenger</h1><p class=\"meta\">Model thật (OpenRouter), "
            "không gửi gì lên Facebook, Zalo hay Telegram. Giờ trong mỗi chat là giờ giả lập.</p>"
            + body + "</body></html>")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else _tmp / "rehearsal.html"
    results = []
    for n, (title, name, start, ad, steps) in enumerate(SCENARIOS, 1):
        rows = run(n, name, start, ad, steps)
        results.append((title, name, start, ad, rows))
        print(f"\n=== {n}. {title} ({start:%H:%M %d/%m})")
        for kind, text in rows:
            print(f"[{LABEL[kind]}] {text}")
    out.write_text(to_html(results), encoding="utf-8")
    print(f"\nTranscript: {out}")

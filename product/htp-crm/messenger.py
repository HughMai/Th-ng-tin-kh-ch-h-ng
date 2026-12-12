"""Facebook Messenger sales bot for the HTP Page: Meta's webhook signature, the
Send API, and the fixed replies.

With OPENROUTER_API_KEY set, messenger_ai.py writes the answers and follow-ups
instead (Hughie, 06/12), and these fixed replies are its fallback. Without it the
bot is deterministic, as decided 24/11. It answers a first message at once with one reply
(that line's catalog page, or the switch's price) that asks once for a phone
number, thanks them when one arrives, and says nothing else. A tap on an ad's
question button already got Meta's answer, so the bot stays quiet on it. A
person replying from the Page inbox ends it. Door prices reach the customer only
as the catalog image; quotes are a person's job.
"""
import hashlib
import hmac
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

import store

GRAPH = "https://graph.facebook.com/v21.0"  # same version as htp/content-machine/publish.py
VN = timezone(timedelta(hours=7))
SHOP = "Hưng Thành Phát Door"

# Product line by keyword (folded, no diacritics); first hit wins. The ad's title
# is checked before the customer's words: the ad they tapped is the best signal.
LINES = (
    ("khoa", ("khoa thong minh", "khoa van tay", "van tay", "smart lock", "khoa dien tu")),
    # Hunonic Datic Wi-Fi switch: before "cua cuon", which its ad titles also contain.
    ("cong-tac", ("cong tac", "hunonic", "datic", "smart door", "wifi", "wi fi")),
    ("nhom-kinh", ("nhom kinh", "cua kinh", "vach kinh", "lan can", "xingfa", "kinh cuong luc", "cua nhom")),
    ("cua-cuon", ("cua cuon", "motor")),
    ("cua-keo", ("cua keo",)),
)
LINE_LABEL = {"khoa": "khóa thông minh Hunonic", "cong-tac": "công tắc cửa cuốn Wi-Fi Hunonic",
              "nhom-kinh": "cửa nhôm kính", "cua-cuon": "cửa cuốn", "cua-keo": "cửa kéo"}

_PRICE_NOTE = "(giá tham khảo, chốt sau khi kỹ thuật đo thực tế)"
# The reply answers first: most first messages ask the price. "Dạ " goes in front.
# Said only when that line's catalog images are on the server and go out below it.
INTRO_CATALOG = {line: f"em gửi anh/chị bảng giá {LINE_LABEL[line]} bên em ở dưới ạ {_PRICE_NOTE}."
                 for line in ("nhom-kinh", "cua-cuon", "cua-keo")}
INTRO = {
    "khoa": "bên em nhận tư vấn và lắp khóa thông minh Hunonic tại Cần Thơ ạ.",
    # The ad's "Giá lắp bao nhiêu?" answer (htp/ads/meta_launch_hunonic.py), without the guarded "trọn gói".
    "cong-tac": "bên em lắp 800k ạ, gồm công tắc và công lắp, tới tận nhà ở Cần Thơ. "
                "Em bảo hành 1 đổi 1 trong vòng 1 năm nếu có lỗi do nhà sản xuất.",
    "": "bên em làm cửa cuốn, cửa kéo và cửa nhôm kính, xưởng ở 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ ạ.",
}
# One ask, the number. Size, area and a photo come on the call.
ASK = {
    "cong-tac": "Anh/chị cho em xin số điện thoại hoặc Zalo, kỹ thuật bên em gọi hẹn ngày lắp ạ.",
    "": "Anh/chị cho em xin số điện thoại hoặc Zalo, kỹ thuật bên em gọi tư vấn và báo giá đúng nhà mình ạ.",
}
# The ads' question buttons and the answer Meta sends itself (copied from
# htp/ads/meta_launch_hunonic.py ANSWERS; change both together). A tap gets no second answer.
AD_ANSWERED = {
    # The 8/12 ads: the offer, then one easy question (the guide's first step).
    "Cửa cuốn nhà mình lắp được không?":
        "Dạ cửa có motor, đang bấm remote là đa số lắp được ạ. Lắp xong anh/chị bấm thử, cửa chạy được rồi mới trả tiền. "
        "Cửa nhà mình đang bấm bằng remote phải không ạ?",
    "800k gồm những gì?":
        "Dạ 800k là gồm công tắc với công lắp, không phát sinh gì thêm ạ. Kỹ thuật tới nhà lắp khoảng 1 tiếng, anh/chị "
        "bấm thử thấy cửa chạy rồi mới trả tiền. Remote cũ vẫn xài bình thường. Trong 1 năm có lỗi do nhà sản xuất thì "
        "bên em qua tận nhà đổi cái mới. Cửa nhà mình đang bấm bằng remote phải không ạ?",
    "Khi nào qua lắp được?":
        "Dạ Chủ nhật bên em vẫn đi lắp ạ. Lắp khoảng 1 tiếng, cửa chạy được rồi anh/chị mới trả tiền. "
        "Nhà mình ở khu nào để em hẹn kỹ thuật qua ạ?",
    # The 5–8/12 ads (paused): kept so their chats still read as Meta's, not a person's.
    "Cửa nhà mình lắp được không?":
        "Dạ công tắc hợp với hầu hết motor cửa cuốn phổ biến ở Việt Nam ạ. Anh/chị chụp motor hoặc công tắc trên tường "
        "đang xài gửi vào đây, kèm số điện thoại hoặc Zalo, bên em xem lắp được không rồi gọi lại ạ.",
    "Giá lắp bao nhiêu?":
        "Dạ bên em lắp trọn gói 800k ạ, gồm công tắc và công lắp, tới tận nhà ở Cần Thơ. Em bảo hành 1 đổi 1 trong vòng "
        "1 năm nếu có lỗi do nhà sản xuất. Anh/chị cho em xin số điện thoại hoặc Zalo, kỹ thuật bên em gọi hẹn ngày lắp ạ.",
    "Cúp Wi-Fi thì mở cửa sao?":
        "Dạ cúp Wi-Fi thì anh/chị đứng gần cửa vẫn mở bằng Bluetooth trên điện thoại ạ. Có Wi-Fi thì ở xa cũng mở được, "
        "trên app còn thấy cửa đang mở bao nhiêu phần trăm và ai vừa mở. Anh/chị cần tư vấn thêm thì cho em xin số điện "
        "thoại hoặc Zalo nha.",
}
# The same ads' greeting (meta_launch_hunonic.py GREETING), shown when their chat opens.
AD_GREETING = "Dạ Hưng Thành Phát ở Bình Thủy đây ạ. Anh/chị bấm câu hỏi bên dưới hoặc nhắn thẳng cho bên em nha."
# What the old H2 ad really sent from 7/12 to 8/12: the answers above, cut before the number ask.
# Meta's too, so a sender from those chats still gets the AI (shop_wrote).
_AD_SENT_BEFORE = (
    "Dạ công tắc hợp với hầu hết motor cửa cuốn phổ biến ở Việt Nam ạ.",
    "Dạ bên em lắp trọn gói 800k ạ, gồm công tắc và công lắp, tới tận nhà ở Cần Thơ. Em bảo hành 1 đổi 1 trong vòng "
    "1 năm nếu có lỗi do nhà sản xuất.",
    "Dạ cúp Wi-Fi thì anh/chị đứng gần cửa vẫn mở bằng Bluetooth trên điện thoại ạ. Có Wi-Fi thì ở xa cũng mở được, "
    "trên app còn thấy cửa đang mở bao nhiêu phần trăm và ai vừa mở.",
)


def instant_reply(text: str) -> bool:
    """Business Suite's Instant reply as it read on 05/12 (Inbox → Automations). Meta sends it
    ~5 s after a first message that didn't come from an ad; the AI's first answer replaces it."""
    return text.startswith("Dạ em chào anh/chị 👋 Cảm ơn anh/chị đã nhắn") and "Trong giờ làm" in text


def meta_sent(text: str) -> bool:
    """One of Meta's own Page messages: a button's answer, an ad's greeting ("Chào Tuan! …",
    with the person's name), the "… đã trả lời một quảng cáo" notice, the Instant reply."""
    t = " ".join(text.split())
    return (t in AD_ANSWERED.values() or t in _AD_SENT_BEFORE or t == AD_GREETING or instant_reply(t)
            or t.startswith("Chào ") or "đã trả lời một quảng cáo" in t)


def shop_wrote(token: str, page: str, psid: str, since: datetime) -> bool:
    """Did someone at the shop write to this sender in Messenger since a UTC time (before the
    CRM had their card)? Meta's own messages don't count. False when it can't tell."""
    try:
        r = requests.get(f"{GRAPH}/{page}/conversations", timeout=5, params={
            "access_token": token, "platform": "messenger", "user_id": psid,
            "fields": "messages.limit(25){from,created_time,message}"})
        msgs = [m for c in r.json().get("data", []) for m in c.get("messages", {}).get("data", [])]
        return any((m.get("from") or {}).get("id") == page and not meta_sent(m.get("message") or "")
                   and datetime.strptime(m["created_time"], "%Y-%m-%dT%H:%M:%S%z") >= since for m in msgs)
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
        return False

# A Vietnamese number typed any way: 0909123456, 0909 123 456, +84 909.123.456,
# or a Cần Thơ landline 0292 374 0453. Normalized to the leading-0 form.
_PHONE_RE = re.compile(r"(?<!\d)(\+?84|0)((?:[ .\-]?\d){9,10})(?!\d)")


def signature_ok(app_secret: str, body: bytes, header: str) -> bool:
    """X-Hub-Signature-256 = 'sha256=' + HMAC-SHA256(app secret, raw body)."""
    if not app_secret:
        return False
    expect = "sha256=" + hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expect.encode(), (header or "").encode())


def detect_line(*texts: str) -> str:
    """'nhom-kinh' / 'khoa' / 'cong-tac' / 'cua-cuon' / 'cua-keo', or '' when nothing says."""
    for t in texts:
        s = " " + re.sub(r"[^a-z0-9]+", " ", store.strip_diacritics(t or "")) + " "
        for line, words in LINES:
            if any(f" {w} " in s for w in words):
                return line
    return ""


def find_phone(text: str) -> str:
    m = _PHONE_RE.search(text or "")
    if not m:
        return ""
    phone = "0" + re.sub(r"\D", "", m.group(2))
    return phone if len(phone) in (10, 11) else ""


def handoff(owner: str, now: datetime, verb: str) -> str:
    """Who gets back to them and when. Inside the 07:30–21:00 window the lead
    alerts (store.evaluate_sla_tick) back the 15-minute promise; outside it,
    the bot never promises minutes nobody is awake for."""
    t = now.astimezone(VN)
    if (t.hour, t.minute) < (7, 30):
        return f"7h30 sáng nay {owner} bên em sẽ {verb} anh/chị ạ."
    if t.hour >= 21:
        return f"7h30 sáng mai {owner} bên em sẽ {verb} anh/chị ạ."
    return f"Trong 15 phút {owner} bên em sẽ {verb} anh/chị ạ."


def first_reply(line: str, owner: str, now: datetime, phone: str = "", catalog: bool = False) -> str:
    intro = INTRO_CATALOG[line] if catalog and line in INTRO_CATALOG else INTRO.get(line, INTRO[""])
    # The time promise only once there's a number to call (the lead alerts back it).
    tail = f"Em đã nhận số {phone} ạ. {handoff(owner, now, 'gọi')}" if phone else ASK.get(line, ASK[""])
    return f"Dạ {intro} {tail}"


def phone_reply(phone: str, owner: str, now: datetime) -> str:
    return f"Dạ em đã nhận số {phone} ạ. {handoff(owner, now, 'gọi')} Cảm ơn anh/chị đã quan tâm {SHOP}!"


def inbox_link(page: str, psid: str) -> str:
    """The chat in Meta Business Suite (same link as htp/ads/agent/meta_daily.py)."""
    return (f"https://business.facebook.com/latest/inbox/all?asset_id={page}&mailbox_id={page}"
            f"&selected_item_id={psid}&thread_type=FB_MESSAGE")


def catalog_pages(folder: Path, line: str) -> list:
    """That line's catalog page images (htp/catalog/trang/catalog-htp-<line>-trang-N.jpg,
    copied to the data volume). None for 'khoa', 'cong-tac' or an unknown line."""
    return sorted(Path(folder).glob(f"catalog-htp-{line}-trang-*.jpg")) if line else []


def profile_name(token: str, psid: str) -> str:
    """The sender's Facebook name, best-effort ('' on any failure)."""
    if not psid.isdigit():
        return ""
    try:
        r = requests.get(f"{GRAPH}/{psid}", params={"fields": "name", "access_token": token}, timeout=5)
        return str(r.json().get("name") or "")[:80] if r.status_code == 200 else ""
    except (requests.RequestException, ValueError):
        return ""


def send_text(token: str, psid: str, text: str) -> bool:
    return _send(token, psid, {"text": text})


def send_image(token: str, psid: str, path: Path) -> bool:
    with open(path, "rb") as f:
        return _send(token, psid, {"attachment": {"type": "image", "payload": {"is_reusable": True}}},
                     files={"filedata": (Path(path).name, f, "image/jpeg")})


def _send(token: str, psid: str, message: dict, files=None) -> bool:
    # Token in the form body, not the URL: a requests error message quotes the URL.
    data = {"recipient": json.dumps({"id": psid}), "message": json.dumps(message, ensure_ascii=False),
            "messaging_type": "RESPONSE", "access_token": token}
    try:
        return requests.post(f"{GRAPH}/me/messages", data=data, files=files, timeout=30).status_code == 200
    except requests.RequestException:
        return False

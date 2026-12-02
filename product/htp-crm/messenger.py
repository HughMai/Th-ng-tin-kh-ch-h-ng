"""Facebook Messenger sales bot for the HTP Page: Meta's webhook signature, the
Send API, and every word the bot can say.

Deterministic on purpose (roast verdict, decisions/log.md 2026-11-24): no LLM
writes to a customer. The bot answers a first message at once (greeting + that
line's catalog page), asks once more for a phone number, thanks them when one
arrives, and says nothing else. A person replying from the Page inbox ends it.
Prices reach the customer only as the catalog image; quotes are a person's job.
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
# Said only when that line's catalog images are on the server and go out below it.
INTRO_CATALOG = {line: f"Em gửi anh/chị bảng giá {LINE_LABEL[line]} bên em ở dưới ạ {_PRICE_NOTE}."
                 for line in ("nhom-kinh", "cua-cuon", "cua-keo")}
INTRO = {
    "khoa": "Bên em nhận tư vấn và lắp khóa thông minh Hunonic tại Cần Thơ ạ.",
    "cong-tac": "Bên em lắp công tắc cửa cuốn Wi-Fi Hunonic Datic ở Cần Thơ, để cả nhà mở cửa bằng điện thoại ạ.",
    "": "Bên em làm cửa cuốn, cửa kéo, cửa nhôm kính, xưởng ở 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ ạ.",
}
ASK = {
    "nhom-kinh": "1. Loại cửa (cửa đi, cửa sổ, vách kính, lan can…) và kích thước ngang × cao",
    "khoa": "1. Khóa lắp cho cửa gì (cửa nhôm kính, cửa gỗ, cửa sắt…)",
    "cong-tac": "1. Ảnh motor hoặc công tắc cửa cuốn nhà mình đang dùng (để bên em xem lắp được không)",
    "cua-cuon": "1. Kích thước ô cửa (ngang × cao)",
    "cua-keo": "1. Kích thước ô cửa (ngang × cao)",
    "": "1. Anh/chị cần làm loại cửa nào, kích thước khoảng bao nhiêu",
}
NUDGE = ("Dạ anh/chị cho em xin số điện thoại hoặc Zalo, kỹ thuật bên em gọi tư vấn "
         "và báo giá đúng nhà mình ạ.")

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
    ask = ASK.get(line, ASK[""]) + "\n2. Nhà mình ở quận/huyện nào"
    if phone:
        tail = f"Dạ em đã nhận số {phone} ạ. {handoff(owner, now, 'gọi')}"
    else:
        ask += "\n3. Số điện thoại hoặc Zalo của anh/chị"
        tail = handoff(owner, now, "liên hệ")
    return f"Dạ {SHOP} chào anh/chị ạ. {intro}\nAnh/chị cho em xin giúp:\n{ask}\n{tail}"


def phone_reply(phone: str, owner: str, now: datetime) -> str:
    return f"Dạ em đã nhận số {phone} ạ. {handoff(owner, now, 'gọi')} Cảm ơn anh/chị đã quan tâm {SHOP}!"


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

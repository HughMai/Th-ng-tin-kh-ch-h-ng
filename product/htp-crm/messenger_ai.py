"""AI replies for the Messenger bot: Claude Haiku through OpenRouter (Hughie, 06/12).

Two jobs, both written from messenger_ai.md (facts, rules, Hughie's own words) and
the chat so far: the answer, sent 3 seconds after a customer's last bubble, and
the follow-ups when they go quiet (2 h, 6 h, 1 day, 2 days; none 22:30–07:00).
Every text is checked before a customer can see it (problems); app.py sends
nothing that fails and falls back to messenger.py's fixed reply or a person.
"""
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

import requests

import guardrails
from messenger import VN

MODEL = "anthropic/claude-haiku-5.5"
URL = "https://openrouter.ai/api/v1/chat/completions"
GUIDE = Path(__file__).with_name("messenger_ai.md").read_text(encoding="utf-8")
SKIP = "SKIP"  # the model's answer when nothing should be sent
# First word of an answer the owner gives himself (a discount, a photo, a place outside
# Cần Thơ…): he gets a Telegram, the customer gets only the holding line after it.
FLAG = "FLAG"
DELAY = 3.0
FIRST_WAIT = 8.0  # a first message not from an ad: Business Suite's Instant reply (~5 s) lands first  # seconds after the customer's last bubble; one answer covers them all

# Counted from the customer's last message. "1 ngày" is 23 h and anything past
# WINDOW goes to Hughie to send by hand: Messenger lets a Page write to someone
# only within 24 h of their last message.
FOLLOW_UPS = (timedelta(hours=2), timedelta(hours=6), timedelta(hours=23), timedelta(hours=48))
LABELS = ("2 tiếng", "6 tiếng", "1 ngày", "2 ngày")
WINDOW = timedelta(hours=23, minutes=30)
_DAYS = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")


def quiet(t: datetime) -> bool:
    """22:30–07:00 VN: no follow-up goes out. A customer who writes then still gets an answer."""
    t = t.astimezone(VN)
    return (t.hour, t.minute) >= (22, 30) or t.hour < 7


def after_quiet(t: datetime) -> datetime:
    """t itself, or 07:00 VN when t falls in the quiet hours."""
    if not quiet(t):
        return t
    v = t.astimezone(VN)
    day = v.date() if v.hour < 7 else v.date() + timedelta(days=1)
    return datetime(day.year, day.month, day.day, 7, tzinfo=VN)


def due_follow_up(last_in: datetime, done: int, now: datetime) -> int:
    """The follow-up to send now (1–4), or 0. When several are due at once (after
    the night, or a restart) only the latest goes out."""
    if quiet(now):
        return 0
    due = [k + 1 for k in range(done, len(FOLLOW_UPS)) if after_quiet(last_in + FOLLOW_UPS[k]) <= now]
    return due[-1] if due else 0


def bubbles(text: str) -> list:
    """A blank line in the model's text starts a new Messenger bubble (Hughie sends two short
    ones); at most 3, anything past the second joins the third so no words are lost."""
    parts = [b.strip() for b in text.split("\n\n") if b.strip()] or [text]
    return parts[:2] + ["\n\n".join(parts[2:])] if len(parts) > 3 else parts


def transcript(events: list) -> str:
    """The chat as the model reads it, oldest first: the customer's bubbles and what the Page sent."""
    lines = []
    flat = lambda s: " / ".join(x.strip() for x in s.splitlines() if x.strip())  # one line per message
    for e in events:
        at = datetime.fromisoformat(e["created_at"]).astimezone(VN).strftime("%d/%m %H:%M")
        p = e["payload"]
        if e["event_type"] == "fb_in":
            lines.append(f"[{at}] Khách: {flat(e['summary'] or '') or '[ảnh]'}")
        elif p.get("text") and p.get("ok", True) and p.get("via", "messenger") == "messenger":
            lines.append(f"[{at}] Em: {flat(p['text'])}")
    return "\n".join(lines)


def problems(text: str, ok: str = "") -> list:
    """Why a text can't go to a customer, empty = fine: a banned phrase (guardrails), a money
    amount messenger_ai.md doesn't give, a FLAG or SKIP left in it, a word no answer may use
    (a discount, "miễn phí", "trọn đời", money in words…), a time or count the guide's own
    answers never say (ok: the handoff sentence, whose times may go), a warranty without
    "1 đổi 1", an install near but outside Cần Thơ, or a bot passing for a person."""
    t = unicodedata.normalize("NFC", text)
    bad = [name for name, p in guardrails.BANNED_DRAFT_PATTERNS.items() if p.search(t)]
    bad += [w.lower() for w in (FLAG, SKIP) if w in t]
    bad += [f"price:{a}" for a in guardrails.vnd_amounts(t) if _norm(a) not in _GUIDE_AMOUNTS]
    bad += [f"never:{w.lower()}" for w in _NEVER.findall(guardrails.mask_vnd(t))]
    bad += [f"promise:{w}" for w in _times(t) if _norm(w) not in _SAID | _said(ok)]
    for s in re.split(r"[.!?\n]+", t):
        bad += ["warranty"] if "bảo hành" in s.lower() and "1 đổi 1" not in s else []
        bad += ["area"] if _NEAR.search(s) and _GO.search(s) else []
    who = _HUMAN.findall(t)  # the word after "em là": "nhân viên", "người", a name ("Lan")
    return bad + (["human"] if any(w.lower() in _PERSON or w[0].isupper() and w.lower() not in _BOT for w in who) else [])


_norm = lambda amount: amount.replace(" ", "").lower()
_GUIDE_AMOUNTS = {_norm(a) for a in guardrails.vnd_amounts(GUIDE)}  # e.g. {"800k"}
_NEVER = re.compile(
    r"(?<!\w)(?:bớt|giảm|chiết khấu|khuyến m[ãạ]i|ưu đãi|tặng|miễn phí|free\w*|trọn đời|suốt đời|vĩnh viễn|"
    r"chắc chắn|đảm bảo|cam kết|được hết|được tất cả|triệu|nghìn|ngàn|(?<!phần )trăm|củ|xị)(?!\w)", re.I)
_NUM = r"(?:\d+(?:[.,]\d+)?|một|hai|ba|bốn|năm|lăm|sáu|bảy|tám|chín|mười|vài)"
_QTY = re.compile(rf"(?<!\w){_NUM}\s*(?:%|phần trăm|tiếng|giờ|phút|hôm|ngày|tuần|tháng|năm|lần)(?!\w)", re.I)
_WHEN = re.compile(
    r"(?<!\w)(?:hôm nay|(?:sáng|trưa|chiều|tối) (?:nay|mai|mốt)|ngày (?:mai|mốt|\d{1,2}(?:/\d{1,2})?)|trong ngày|"
    r"(?:đầu|cuối|trong) (?:tuần|tháng)|(?:tuần|tháng) (?:này|sau|tới)|thứ (?:[2-7]|hai|ba|tư|năm|sáu|bảy)|"
    r"chủ nhật|mai|mốt|\d{1,2}/\d{1,2}|\d{1,2}[h:]\d{0,2})(?!\w)", re.I)
_times = lambda s: _QTY.findall(s) + _WHEN.findall(s)
_said = lambda s: {_norm(w) for w in _times(s)}
# The times and counts the shop's own answers in the guide use ("1 tiếng", "chủ nhật"), not
# the customer's words quoted there ("Mai chủ nhật…") nor the follow-up clock ("2 ngày").
_SHOP = unicodedata.normalize("NFC", re.sub(r'Khách:\s*"[^"]*"', "", GUIDE))
for _label in LABELS:
    _SHOP = _SHOP.replace(_label, "")
_SAID = _said(_SHOP)
# shortcut: Delta towns near Cần Thơ only (far ones get an honest "không"); the checker model (research §4) catches the rest.
_NEAR = re.compile(r"(?:Vĩnh Long|Hậu Giang|Sóc Trăng|An Giang|Đồng Tháp|Kiên Giang|Bạc Liêu|Cà Mau|Trà Vinh|Bến Tre|"
                   r"Tiền Giang|Long An|Bình Minh|Vị Thanh|Ngã Bảy|Long Mỹ|Long Xuyên|Châu Đốc|Sa Đéc|Cao Lãnh|"
                   r"Rạch Giá|Trà Ôn|Mỹ Tho)(?!\w)")
_GO = re.compile(r"(?<!\w)(?:lắp|làm|qua|tới|đến|nhận|đi|giao|phục vụ)(?!\w)", re.I)
_HUMAN = re.compile(r"(?<!\w)(?<!ý )(?<!bên )(?:em|tôi|tui)\s+(?:tên(?:\s+là)?|là)\s+(\w+)", re.I)
_PERSON = ("nhân", "người", "bạn", "chủ", "anh", "chị", "cô", "chú", "bé", "thợ", "kỹ")
_BOT = ("trợ", "bot", "ai", "hưng", "htp", "hunonic")  # "em là trợ lý tự động" is the honest answer


def _ask(key: str, task: str, events: list, now: datetime, topic: str) -> str:
    t = now.astimezone(VN)
    user = (f"Bây giờ: {t:%H:%M}, {_DAYS[t.weekday()]} {t:%d/%m/%Y}.\n"
            f"Khách quan tâm: {topic or 'chưa rõ'}.\n\nCuộc trò chuyện:\n{transcript(events)}\n\n"
            f"{task} Return only the message text. If nothing should be sent, return exactly {SKIP}.")
    try:
        r = requests.post(URL, headers={"Authorization": f"Bearer {key}"}, timeout=40, json={
            "model": MODEL, "max_tokens": 1000, "reasoning": {"effort": "low"},
            "messages": [{"role": "system", "content": GUIDE}, {"role": "user", "content": user}]})
        r.raise_for_status()
        return (r.json()["choices"][0]["message"]["content"] or "").strip()
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        return ""


def _checked(text: str, ok: str = "") -> tuple:
    return text, ([] if text in ("", SKIP) else problems(text, ok))


def reply(key: str, events: list, now: datetime, topic: str, catalog: bool, handoff: str) -> tuple:
    """(text, problems, flag) for the Page's next message: SKIP when none is needed, "" when the
    call failed. flag: the owner answers this one himself; text is then only the holding line."""
    first = not any(e["event_type"] in ("fb_bot", "fb_follow") for e in events)
    task = ("Write the Page's next message to this customer. Their last bubbles may be one thought: "
            "answer them all at once. "
            + ("This is the first time the Page answers them: use the first-reply shape. " if first else "")
            + ("The price list (catalog images) goes out right below your message. " if catalog else "")
            + f'If they just gave a phone number, promise the call with exactly this sentence: "{handoff}" '
            + f"If the guide says the owner answers this one, start with the line {FLAG}.")
    text = _ask(key, task, events, now, topic)
    flag = text.startswith(FLAG)
    return (*_checked(text[len(FLAG):].lstrip(" :\n") if flag else text, handoff), flag)


def follow_up(key: str, events: list, stage: int, now: datetime, topic: str) -> tuple:
    """(text, problems) for follow-up 1–4: SKIP when one would be wrong, "" when the call failed."""
    task = (f"The customer hasn't written for {LABELS[stage - 1]} (follow-up {stage} of 4). "
            "Write that follow-up as the guide's follow-up section says.")
    return _checked(_ask(key, task, events, now, topic))

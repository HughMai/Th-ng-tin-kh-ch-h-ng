"""Sổ Thu Chi — FastAPI app (Hưng Thành Phát family door business).

Sổ thu chi hằng ngày: manual Thu/Chi entries by day and month, plus every đồng
customers paid into the CRM (cọc, thanh toán, công nợ đại lý) pulled live over
/api/thu and shown as read-only "CRM" rows.

Auth: ONE PASSWORD PER PERSON -> signed HMAC-SHA256 session cookie. This is
deliberately different from htp-crm's single shared family password: the kế toán
is an outsider, and every entry is stamped with who wrote it. See CLAUDE.md.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
import unicodedata
from collections import deque
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.middleware.gzip import GZipMiddleware

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")  # load the app-dir .env regardless of CWD (local + Docker)

import store
import views

# ---- config (from environment) ----------------------------------------------
_db_path_env = os.environ.get("DB_PATH", "data/thuchi.db")
DB_PATH = _db_path_env if os.path.isabs(_db_path_env) else str(HERE / _db_path_env)
SESSION_SECRET = os.environ.get("SESSION_SECRET", "")
SESSION_TTL = 60 * 60 * 24 * 30  # 30 days — a family phone app, not a bank
COOKIE_SECURE = os.environ.get("COOKIE_INSECURE", "").strip().lower() not in ("1", "true", "yes")
# Ngày bắt đầu dùng sổ. CRM money-in before this is hidden: those months have Thu
# but no Chi (nobody was recording expenses yet), so showing them reads as profit
# that never existed. The CRM keeps that history either way.
START_DATE = os.environ.get("START_DATE", "").strip()
# CRM money-in feed. Either blank -> the app runs fine, just with no "từ CRM" rows.
CRM_URL = os.environ.get("CRM_URL", "").strip().rstrip("/")
THUCHI_TOKEN = os.environ.get("THUCHI_TOKEN", "")
# Speech-to-text for the mic. Blank -> the phone's own recognizer (Apple's on an
# iPhone, which garbled the short "Chi"); set -> the page records, Deepgram listens.
DEEPGRAM_API_KEY = os.environ.get("DEEPGRAM_API_KEY", "").strip()


def _parse_users(raw: str) -> dict:
    """USERS="Ba Mẹ:pw1;Kế toán:pw2" -> {"pw1": "Ba Mẹ", ...}. Keyed by password
    because login is a single password field: the password IS the identity."""
    out = {}
    for chunk in (raw or "").split(";"):
        name, sep, pw = chunk.partition(":")
        if sep and name.strip() and pw.strip():
            out[pw.strip()] = name.strip()
    return out


USERS = _parse_users(os.environ.get("USERS", ""))

store.configure(DB_PATH)

app = FastAPI(title="Sổ Thu Chi")
app.add_middleware(GZipMiddleware, minimum_size=500)
app.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")


@app.middleware("http")
async def _static_cache_headers(request: Request, call_next):
    """Cache /static/* by whether the URL is fingerprinted (same rule as the CRM):
    ?v=<hash> URLs are immutable, bare URLs get a short TTL so a stale copy can't
    survive a deploy for long on the family's phones."""
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        if request.query_params.get("v"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        else:
            response.headers["Cache-Control"] = "public, max-age=300"
    return response


# ---- PWA: manifest + service worker -------------------------------------------
@app.get("/manifest.webmanifest", include_in_schema=False)
async def pwa_manifest():
    return FileResponse(
        HERE / "static" / "manifest.webmanifest",
        media_type="application/manifest+json",
    )


@app.get("/sw.js", include_in_schema=False)
async def pwa_service_worker():
    body = (HERE / "static" / "sw.js").read_text(encoding="utf-8").replace(
        "__ASSET_V__", views.ASSET_V
    )
    return Response(
        body,
        media_type="text/javascript",
        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"},
    )


# ---- signed session cookie (pattern copied from htp-crm/app.py) ----------------
def _sign(payload: dict) -> str:
    raw = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    sig = hmac.new(SESSION_SECRET.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"


def _unsign(token: str) -> dict | None:
    if not SESSION_SECRET:
        return None
    try:
        raw, sig = token.split(".", 1)
    except ValueError:
        return None
    expect = hmac.new(SESSION_SECRET.encode(), raw.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expect):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(raw.encode()))
    except Exception:
        return None
    if payload.get("exp", 0) < int(time.time()):
        return None
    return payload


def _user(request: Request) -> str:
    """Logged-in person's name, or '' when not authed. This is what gets stamped
    onto every entry, so it must come from the signed cookie, never a form field."""
    payload = _unsign(request.cookies.get("session", "")) or {}
    return payload.get("user", "")


def _guard(request: Request) -> RedirectResponse | None:
    """HTML-route guard: redirect to /login when not authed."""
    return None if _user(request) else RedirectResponse("/login", status_code=303)


# ---- in-process login throttle (copied from htp-crm/app.py) -------------------
_buckets: dict = {}


def _rate_check(key: str, limit: int, window: int) -> bool:
    dq = _buckets.get(key)
    if not dq:
        return False
    cutoff = time.time() - window
    while dq and dq[0] < cutoff:
        dq.popleft()
    return len(dq) >= limit


def _rate_mark(key: str) -> None:
    _buckets.setdefault(key, deque()).append(time.time())


# ---- helpers ------------------------------------------------------------------
VND_MAX = 10_000_000_000  # 10 tỷ: no HTP amount comes near it; a stray "000" or a pasted id does


def _parse_vnd(s: str) -> int | None:
    """Số tiền as people type it -> đồng. '12.000.000', '12,000,000', '12000000',
    '12.000.000đ', '500k', '1tr5' / '1,5tr' (1.500.000). Blank AND anything unclear
    (a minus, decimals like '1.500.000,50', other letters, over VND_MAX) -> None,
    which the routes refuse with loi=so-tien: reading only the digits saved '500k'
    as 500đ and '1.500.000,50' as 150.000.050đ (audit 05/12). Same rules as vnd()
    in static/app.js and the CRM's _parse_vnd."""
    t = re.sub(r"(vn)?[đd]$", "", re.sub(r"\s+", "", str(s or "").lower()))
    v = None
    if m := re.fullmatch(r"(\d+)(?:[.,](\d+))?(k|tr)(\d*)", t):
        whole, frac, unit, tail = m.groups()
        n = 3 if unit == "k" else 6  # '1tr5' = 1,5 triệu: the digits after the unit are the decimals
        if not (frac and tail) and len(frac or tail) <= n:
            v = int(whole) * 10 ** n + int((frac or tail).ljust(n, "0"))
    elif re.fullmatch(r"\d+(?:[.,]\d+)*", t) and not re.search(r"[.,]\d{1,2}$", t):
        v = int(re.sub(r"\D", "", t))
    return v if v is not None and v <= VND_MAX else None


def _valid_month(s: str) -> bool:
    """'2026-07' shaped month string, as produced by <input type=month>."""
    return len(s) == 7 and s[4] == "-" and s[:4].isdigit() and s[5:].isdigit()


def _valid_day(s: str) -> bool:
    """'2026-07-23' shaped date string, as produced by <input type=date>."""
    return len(s) == 10 and s[4] == "-" and s[7] == "-" and _valid_month(s[:7]) and s[8:].isdigit()


def _clean_kind(s: str) -> str:
    return "thu" if (s or "").strip() == "thu" else "chi"


def _clean_method(s: str) -> str:
    s = (s or "").strip()
    return s if s in store.METHODS else "tien_mat"


# ---- ảnh biên nhận ------------------------------------------------------------
# The page shrinks a photo to a ~300 KB JPEG before sending it (static/app.js);
# this cap is for a phone that sent the camera's own file instead.
ANH_MAX_BYTES = 15_000_000
_ANH_TYPES = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}


def _anh_ext(data: bytes) -> str:
    """The image type from the file's first bytes, never from its name or the
    browser's say-so: whatever is kept here is served back to the family's phones."""
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return ""


def _save_photos(entry_id: int, files: list | None, who: str) -> bool:
    """Keep every JPG/PNG/WebP under the cap. False when any file was refused.
    A file box left empty arrives as "" (FastAPI 422s that on list[UploadFile],
    hence the ``| str`` on the routes), so strings and empty files are skipped."""
    ok = True
    for f in files or []:
        data = b"" if isinstance(f, str) else f.file.read(ANH_MAX_BYTES + 1)
        if not data:
            continue
        ext = _anh_ext(data)
        if ext and len(data) <= ANH_MAX_BYTES:
            store.add_photo(entry_id, data, ext, who)
        else:
            ok = False
    return ok


# ---- nói để nhập --------------------------------------------------------------
# The phone's own speech recognition turns speech into text in the browser
# (static/app.js); this turns that text into the quick form's fields. The form is
# sent back filled in and is never saved from here: "13 triệu" misheard as
# "30 triệu" must get a human glance and a tap on Lưu.
_KINDS = {"thu": "thu", "chi": "chi", "chí": "chi"}
# What a phone's engine makes of the short word "chi" or "thu" (seen live: "Chị chỉ
# 100.000 …", "Thi 900.000 …"): chị, chỉ, thủ, thư. Judged by the letters without
# dấu, and only with a number right after, so "thù lao 500k" and "chị Lan" aren't
# read as a direction. thi/tri sit between the two: the person picks, nothing is guessed.
_KIND_SOUNDS = {"thu": "thu", "chi": "chi", "thi": None, "tri": None}
_SCALES = {"tỷ": 10**9, "tỉ": 10**9, "triệu": 10**6, "tr": 10**6,
           "nghìn": 1000, "ngàn": 1000, "k": 1000}
_CURRENCY = {"đồng", "đ", "vnd", "vnđ"}
_WORDS = re.compile(r"[0-9]+(?:[.,][0-9]+)*|[^\W\d_]+")
_METHOD_SAID = re.compile(r"\b(?:(tiền mặt|tm)|(chuyển khoản|ck))\b", re.I)
# Deepgram writes amounts as words ("hai mươi lăm triệu", "chín trăm nghìn").
_NUM_WORDS = {"không": 0, "một": 1, "mốt": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5,
              "lăm": 5, "nhăm": 5, "sáu": 6, "bảy": 7, "bẩy": 7, "tám": 8, "chín": 9, "mười": 10,
              "mươi": None, "trăm": None, "linh": None, "lẻ": None}


def _words_value(run: list) -> int:
    """['hai', 'mươi', 'lăm'] -> 25, ['một', 'trăm', 'linh', 'năm'] -> 105."""
    total = cur = 0
    for w in run:
        if w == "trăm":
            total, cur = total + (cur or 1) * 100, 0
        elif w == "mươi":
            total, cur = total + cur * 10, 0
        elif w == "mười":
            total, cur = total + 10, 0
        elif _NUM_WORDS[w] is not None:
            cur = _NUM_WORDS[w]
    return total + cur


def _say_digits(text: str) -> str:
    """'thu hai mươi lăm triệu' -> 'thu 25 triệu', so the amount reader sees digits.
    Only a run that is clearly a number becomes one: it has mười/mươi/trăm, or sits
    next to nghìn/triệu/tỷ ("một triệu hai" -> "1 triệu 2"). "năm nay", "một cái"
    and "bán lẻ" stay words."""
    words = [(m.group().lower(), m.start(), m.end()) for m in _WORDS.finditer(text)]
    out, last, i = [], 0, 0
    while i < len(words):
        j = i
        while j < len(words) and words[j][0] in _NUM_WORDS:
            j += 1
        run = [w[0] for w in words[i:j]]
        near_unit = (j < len(words) and words[j][0] in _SCALES) or (i and words[i - 1][0] in _SCALES)
        if run and any(_NUM_WORDS[w] is not None or w in ("mươi", "trăm") for w in run) \
                and (near_unit or {"mười", "mươi", "trăm"} & set(run)):
            out += [text[last:words[i][1]], str(_words_value(run))]
            last = words[j - 1][2]
        i = max(j, i + 1)
    return "".join(out) + text[last:]


def _num(s: str) -> Decimal:
    """'25.000.000' -> 25000000, '1,5' -> 1.5: a single separator not followed by
    exactly three digits is a decimal point, not thousands grouping."""
    parts = re.split(r"[.,]", s)
    if len(parts) == 2 and len(parts[1]) != 3:
        return Decimal(".".join(parts))
    return Decimal("".join(parts))


def _amount_at(words: list, text: str, i: int) -> tuple:
    """Money said from words[i] on -> (đồng, index past it, whether a unit was said).
    Reads '25 triệu', '500k', '25.000.000đ', '1 triệu 250 nghìn', '1 triệu rưỡi'
    and the spoken '1 triệu 2' (= 1.200.000)."""
    def next_to(k):  # words[k] follows words[k-1] with only spaces between
        return 0 < k < len(words) and not text[words[k - 1][2]:words[k][1]].strip()

    total, scale, j = Decimal(0), 0, i
    while j < len(words) and words[j][0][0].isdecimal() and (j == i or next_to(j)):
        w = words[j][0]
        if next_to(j + 1) and words[j + 1][0] in _SCALES:
            scale = _SCALES[words[j + 1][0]]
            total += _num(w) * scale
            j += 2
            if next_to(j) and words[j][0] == "rưỡi":
                total += scale // 2
                j += 1
            continue
        if not scale:  # a bare number: '500', '25.000.000'
            total, j = _num(w), j + 1
        # Only after triệu/tỷ: '500 nghìn 3 cái bản lề' is a count, not 500.300đ.
        elif scale >= 10**6 and w.isdecimal() and len(w) <= 3:
            total, j = total + int(w) * scale // 10 ** len(w), j + 1
        break
    if next_to(j) and words[j][0] in _CURRENCY:
        j += 1
    return total, j, bool(scale)


def _lead_kind(words: list) -> tuple:
    """The thu/chi word a sentence starts with -> (kind, sure, words it took).
    kind None = a word between the two was heard; sure False = no such word, so
    the form's default (chi) stands."""
    if not words:
        return "chi", False, 0
    if words[0][0] in _KINDS:
        return _KINDS[words[0][0]], True, 1
    sound = _fold(words[0][0])
    n = 1
    while n < len(words) and _fold(words[n][0]) == sound:  # "chị chỉ" = one word said once
        n += 1
    if sound in _KIND_SOUNDS and n < len(words) and words[n][0][0].isdecimal():
        kind = _KIND_SOUNDS[sound]
        return kind, kind is not None, n
    return "chi", False, 0


def _best_noi(heard: list) -> dict | None:
    """The phone offers several readings of one sentence, best first. Take the
    first with a thu/chi word it is sure of and an amount, else the first with an
    amount, else the first: "Thi 900.000 …" often has "Chi 900.000 …" behind it."""
    tries = [_parse_noi(h) for h in heard[:5] if h.strip()]
    for want in (lambda t: t["sure"] and t["amount"], lambda t: t["amount"], lambda t: True):
        for t in tries:
            if want(t):
                return t
    return None


def _parse_noi(noi: str) -> dict:
    """'Thu 25 triệu chuyển khoản Tuấn Cái Răng' -> kind 'thu', amount 25000000,
    method 'chuyen_khoan', description 'Tuấn Cái Răng'. A leading thu/chi sets
    the kind (else chi, the form's default; None when the engine's reading sits
    between thu and chi, see _lead_kind); "tiền mặt"/"chuyển khoản" (or tm/ck)
    anywhere sets hình thức (else tiền mặt). The amount is the first number said
    with a unit, else the first number, and a bare one under 1000 means nghìn
    ('đổ xăng 200'). The rest is the nội dung. amount is None when no number
    was heard."""
    heard = unicodedata.normalize("NFC", " ".join((noi or "").split()))
    text = _say_digits(heard)
    words = [(m.group().lower(), m.start(), m.end()) for m in _WORDS.finditer(text)]
    kind, sure, used = _lead_kind(words)
    method, cuts = "tien_mat", ([(words[0][1], words[used - 1][2])] if used else [])
    if m := _METHOD_SAID.search(text):
        method = "tien_mat" if m.group(1) else "chuyen_khoan"
        cuts.append(m.span())
    best = None
    for i, w in enumerate(words):
        if w[0][0].isdecimal():
            total, end, said_unit = _amount_at(words, text, i)
            if best is None or said_unit:
                best = (total, w[1], words[end - 1][2])
            if said_unit:
                break
    amount = None
    if best:
        amount = int(best[0] * 1000 if best[0] < 1000 else best[0]) or None
        cuts.append(best[1:])
    desc = text
    for start, end in sorted(cuts, reverse=True):
        desc = desc[:start] + " " + desc[end:]
    desc = " ".join(desc.split()).strip(" ,.;:-")
    return {"kind": kind, "sure": sure, "amount": amount, "method": method,
            "description": desc[:1].upper() + desc[1:], "heard": heard}


def crm_thu(start: str, end: str) -> tuple:
    """Tiền khách trả from the CRM for a VN date range -> (rows, error).

    Read live on every render so a công nợ correction made in the CRM shows up
    here at once — nothing is copied into our db, which is why these rows are
    read-only in this app. A CRM that's down must never take the sổ down with it:
    on any failure we return no rows plus a message the page shows inline, and
    manual Thu/Chi keeps working.
    """
    if not (CRM_URL and THUCHI_TOKEN):
        return [], ""
    # Never ask for anything before the sổ started (see START_DATE).
    if START_DATE and end < START_DATE:
        return [], ""
    if START_DATE and start < START_DATE:
        start = START_DATE
    try:
        resp = requests.get(
            f"{CRM_URL}/api/thu",
            params={"tu": start, "den": end},
            headers={"X-Thuchi-Token": THUCHI_TOKEN},
            timeout=4,
        )
        resp.raise_for_status()
        return resp.json().get("thu", []), ""
    except Exception:
        return [], "Chưa lấy được tiền đã thu bên CRM — phần nhập tay vẫn ghi bình thường."


# ---- thu tiền khách -> công nợ CRM -------------------------------------------
# A khách's money is written to the CRM (their đơn, or a đại lý's sổ nợ), never
# to entries: it comes back through /api/thu like every other CRM payment, so
# the two books can't disagree and nothing counts twice.
def crm_no() -> tuple:
    """Everyone still owing, from the CRM -> (rows, error). Same contract as
    crm_thu: never raises; the picker says what failed and "ghi vào sổ thường"
    keeps working."""
    try:
        resp = requests.get(f"{CRM_URL}/api/no", headers={"X-Thuchi-Token": THUCHI_TOKEN},
                            timeout=4)
        resp.raise_for_status()
        return resp.json().get("no", []), ""
    except Exception:
        return [], "Chưa lấy được danh sách còn nợ bên CRM."


def crm_tra(form: dict) -> tuple:
    """Take one payment off a đơn / đại lý in the CRM -> (result, error code).
    Re-sending the same ``ref`` is safe — the CRM answers {"duplicate": True}
    instead of writing it again — which is what makes "bấm lại" OK after a
    timeout that may or may not have gone through."""
    try:
        resp = requests.post(f"{CRM_URL}/api/no/tra", data=form,
                             headers={"X-Thuchi-Token": THUCHI_TOKEN}, timeout=8)
    except Exception:
        return None, "mang"
    if resp.status_code == 404:
        return None, "het-no"
    if resp.status_code != 200:
        return None, "crm"
    return resp.json(), ""


# Said around a name but never part of one: xưng hô and money words. Exact,
# with dấu, so "tiền" goes but the name "Tiến" stays.
_NOT_NAMES = {"anh", "chị", "chú", "cô", "em", "bác", "ông", "bà", "dì", "cậu", "a", "c",
              "tiền", "cọc", "trả", "nợ", "của", "cho", "khách", "đơn"}


def _fold(s: str) -> str:
    """'Tuấn' -> 'tuan', like the CRM's strip_diacritics."""
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _rank_no(rows: list, q: str) -> list:
    """The open debts whose name or address has words of ``q``, best first. Same
    dấu scores 2, same letters without dấu 1, so for "Tuấn" a "Tuân" still shows,
    below every real Tuấn. "thanh toán"/"đặt cọc" go as phrases: Thanh is a name."""
    q = re.sub(r"thanh toán|đặt cọc", " ", unicodedata.normalize("NFC", q.lower()))
    said = [w for w in _WORDS.findall(q) if w not in _NOT_NAMES and not w[0].isdecimal()]
    out = []
    for row in rows:
        hay = set(_WORDS.findall(unicodedata.normalize(
            "NFC", f"{row.get('name') or ''} {row.get('address') or ''}".lower())))
        folded = {_fold(w) for w in hay}
        score = sum(2 if w in hay else 1 if _fold(w) in folded else 0 for w in said)
        if score:
            out.append({**row, "match": score})
    return sorted(out, key=lambda r: -r["match"])


# ---- login / logout -----------------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
def login_form(error: str = ""):
    return views.login_page(error)


@app.post("/login")
def login_submit(request: Request, password: str = Form(...)):
    ip = request.client.host if request.client else "?"
    if _rate_check(f"login:{ip}", 5, 60):  # max 5 failed attempts / minute / IP
        # Back to the login page with a Vietnamese message, not a raw JSON 429 —
        # a parent who mistyped five times needs a way forward, not an error dump.
        return RedirectResponse("/login?error=cho", status_code=303)
    # Constant-time compare against every configured password so a wrong guess
    # can't be timed to learn which person's password it nearly matched. Compared
    # as bytes because compare_digest rejects non-ASCII str, and a family password
    # with Vietnamese dấu would otherwise 500 instead of logging anyone in.
    name = ""
    given = password.encode("utf-8")
    for pw, who in USERS.items():
        if secrets.compare_digest(given, pw.encode("utf-8")):
            name = who
    if not name:
        _rate_mark(f"login:{ip}")
        return RedirectResponse("/login?error=1", status_code=303)
    _buckets.pop(f"login:{ip}", None)
    payload = {"user": name, "exp": int(time.time()) + SESSION_TTL}
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie("session", _sign(payload), httponly=True, samesite="lax",
                    max_age=SESSION_TTL, secure=COOKIE_SECURE)
    return resp


@app.post("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("session")
    return resp


@app.get("/health")
def health():
    return {"status": "ok"}


# ---- xem sổ -------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if r := _guard(request):
        return r
    return RedirectResponse("/ngay", status_code=303)


@app.get("/ngay", response_class=HTMLResponse)
def day_view(request: Request, ngay: str = "", loi: str = "", noi: list[str] = Query([])):
    """Màn hình chính — nhập nhanh ở trên, sổ của ngày ở dưới. ``noi`` is what the
    mic heard (one reading, or the phone's several, best first): it fills the form
    in, it never saves anything."""
    if r := _guard(request):
        return r
    day = ngay if _valid_day(ngay) else store.today_vn()
    entries = store.entries_between(day, day)
    crm_rows, crm_error = crm_thu(day, day)
    luong = store.payroll_chi(day, day)
    return views.day_page(
        day=day,
        entries=entries,
        crm_rows=crm_rows,
        crm_error=crm_error,
        luong=luong,
        totals=store.totals(entries, crm_rows, luong),
        methods=store.by_method(entries, crm_rows),
        user=_user(request),
        error=loi,
        voice=_best_noi(noi),
        stt=bool(DEEPGRAM_API_KEY),
    )


def deepgram_listen(audio: bytes, content_type: str) -> list:
    """Recorded audio -> what was said, by Deepgram nova-3 in Vietnamese. One
    reading (nova-3 offers no alternatives); raises on any failure."""
    resp = requests.post(
        "https://api.deepgram.com/v1/listen",
        params={"model": "nova-3", "language": "vi"},
        headers={"Authorization": f"Token {DEEPGRAM_API_KEY}", "Content-Type": content_type},
        data=audio, timeout=20,
    )
    resp.raise_for_status()
    return [a["transcript"] for a in resp.json()["results"]["channels"][0]["alternatives"]]


@app.post("/nghe")
async def listen(request: Request):
    """The page's recording -> {"noi": [...]}, which it sends on to /ngay?noi=
    exactly like the phone's own recognizer did. JSON errors, not redirects: the
    caller is fetch()."""
    if not _user(request):
        raise HTTPException(status_code=401)
    if not DEEPGRAM_API_KEY:
        raise HTTPException(status_code=404)
    audio = await request.body()
    if not audio or len(audio) > 5_000_000:  # 20 s of phone audio is a few hundred KB
        raise HTTPException(status_code=400)
    ctype = request.headers.get("content-type", "").split(";")[0].strip()
    try:
        said = await run_in_threadpool(deepgram_listen, audio,
                                       ctype if ctype.startswith("audio/") else "audio/mp4")
    except Exception:
        raise HTTPException(status_code=502)
    return {"noi": said}


@app.get("/thang", response_class=HTMLResponse)
def month_view(request: Request, thang: str = ""):
    if r := _guard(request):
        return r
    month = thang if _valid_month(thang) else store.today_vn()[:7]
    days = store.days_in_month(month)
    start, end = days[0], days[-1]
    entries = store.entries_between(start, end)
    crm_rows, crm_error = crm_thu(start, end)
    luong = store.payroll_chi(start, end)
    return views.month_page(
        month=month,
        rows=store.month_rows(month, entries, crm_rows, luong),
        totals=store.totals(entries, crm_rows, luong),
        methods=store.by_method(entries, crm_rows),
        crm_error=crm_error,
        user=_user(request),
        missing=[e for e in entries if store.thieu_anh(e)],
    )


# ---- ghi sổ -------------------------------------------------------------------
@app.post("/them")
def entry_add(request: Request, kind: str = Form("chi"), so_tien: str = Form(""),
              ngay: str = Form(""), mo_ta: str = Form(""), hinh_thuc: str = Form("tien_mat"),
              khong_tru: str = Form(""), anh: list[UploadFile | str] | None = File(None)):
    if r := _guard(request):
        return r
    day = ngay if _valid_day(ngay) else store.today_vn()
    amount = _parse_vnd(so_tien)
    if not amount:
        # Back to the same day with the message inline — a family phone should
        # never see a raw 400 page for a mistyped number.
        return RedirectResponse(f"/ngay?ngay={day}&loi=so-tien", status_code=303)
    if _clean_kind(kind) == "thu" and CRM_URL and THUCHI_TOKEN and not khong_tru:
        # Thu is usually a khách paying: pick whose nợ it comes off first. The
        # ref rides in the URL so a reload or Back keeps it, and a repeat tap
        # can't take the money off twice. (The camera is hidden for Thu: that
        # money lands in the CRM, with no row here for a photo to sit on.)
        return RedirectResponse("/tru-no?" + urlencode({
            "ngay": day, "so_tien": amount, "hinh_thuc": _clean_method(hinh_thuc),
            "mo_ta": mo_ta, "ref": secrets.token_urlsafe(12)}), status_code=303)
    entry_id = store.add_entry(_clean_kind(kind), amount, day, mo_ta,
                               _clean_method(hinh_thuc), _user(request))
    if not _save_photos(entry_id, anh, _user(request)):
        # The row is saved either way; it says "thiếu biên nhận" until a photo takes.
        return RedirectResponse(f"/ngay?ngay={day}&loi=anh", status_code=303)
    return RedirectResponse(f"/ngay?ngay={day}", status_code=303)


@app.get("/tru-no", response_class=HTMLResponse)
def tru_no_form(request: Request, ngay: str = "", so_tien: str = "", hinh_thuc: str = "",
                mo_ta: str = "", ref: str = "", q: str | None = None, loi: str = ""):
    """Thu tiền khách: the person picks the exact đơn / đại lý before anything
    is written, with name, khu vực, số cuối SĐT and còn nợ to tell two "anh
    Tuấn" apart."""
    if r := _guard(request):
        return r
    day = ngay if _valid_day(ngay) else store.today_vn()
    amount = _parse_vnd(so_tien)
    if not amount:
        return RedirectResponse(f"/ngay?ngay={day}&loi=so-tien", status_code=303)
    rows, crm_error = crm_no()
    # Nội dung may be the whole spoken line ("Thu 25 triệu … Tuấn"): search on what
    # is left after thu/chi, số tiền and hình thức, or "Thu" would match chị Thu.
    q = _parse_noi(mo_ta)["description"] if q is None else q
    return views.tru_no_page(
        day=day, amount=amount, method=_clean_method(hinh_thuc), mo_ta=mo_ta, q=q,
        matches=_rank_no(rows, q) if q.strip() else [], everyone=rows, crm_error=crm_error,
        coc="cọc" in mo_ta.lower(), ref=ref or secrets.token_urlsafe(12),
        user=_user(request), error=loi,
    )


@app.post("/tru-no")
def tru_no(request: Request, target: str = Form(""), loai: str = Form("thanh_toan"),
           so_tien: str = Form(""), ngay: str = Form(""), hinh_thuc: str = Form("tien_mat"),
           mo_ta: str = Form(""), ref: str = Form("")):
    if r := _guard(request):
        return r
    day = ngay if _valid_day(ngay) else store.today_vn()
    amount = _parse_vnd(so_tien)
    if not amount:
        return RedirectResponse(f"/ngay?ngay={day}&loi=so-tien", status_code=303)
    method = _clean_method(hinh_thuc)
    note = f"Sổ Thu Chi · {_user(request)}" + (f" · {mo_ta.strip()}" if mo_ta.strip() else "")
    _, err = crm_tra({"target": target, "kind": "coc" if loai == "coc" else "thanh_toan",
                      "amount_vnd": amount, "method": store.METHOD_LABELS[method],
                      "pay_date": day, "note": note, "ref": ref})
    if err:
        # Same picker, same ref: tapping again after a timeout is a no-op if
        # the first one did go through.
        return RedirectResponse("/tru-no?" + urlencode({
            "ngay": day, "so_tien": amount, "hinh_thuc": method, "mo_ta": mo_ta,
            "ref": ref, "loi": err}), status_code=303)
    # The payment shows on the day as a CRM row, read back through /api/thu.
    return RedirectResponse(f"/ngay?ngay={day}", status_code=303)


@app.get("/sua/{entry_id}", response_class=HTMLResponse)
def entry_edit_form(request: Request, entry_id: int, loi: str = ""):
    if r := _guard(request):
        return r
    entry = store.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Không thấy dòng này")
    return views.edit_page(entry=entry, user=_user(request),
                           photos=store.photos(entry_id), error=loi)


@app.post("/sua/{entry_id}")
def entry_edit(request: Request, entry_id: int, kind: str = Form("chi"),
               so_tien: str = Form(""), ngay: str = Form(""), mo_ta: str = Form(""),
               hinh_thuc: str = Form("tien_mat")):
    if r := _guard(request):
        return r
    if not store.get_entry(entry_id):
        raise HTTPException(status_code=404, detail="Không thấy dòng này")
    day = ngay if _valid_day(ngay) else store.today_vn()
    amount = _parse_vnd(so_tien)
    if not amount:
        return RedirectResponse(f"/sua/{entry_id}", status_code=303)
    store.update_entry(entry_id, _clean_kind(kind), amount, day, mo_ta,
                       _clean_method(hinh_thuc), _user(request))
    return RedirectResponse(f"/ngay?ngay={day}", status_code=303)


@app.post("/xoa/{entry_id}")
def entry_delete(request: Request, entry_id: int):
    if r := _guard(request):
        return r
    entry = store.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Không thấy dòng này")
    store.delete_entry(entry_id)
    return RedirectResponse(f"/ngay?ngay={entry['entry_date']}", status_code=303)


@app.get("/anh/{photo_id}")
def photo_file(request: Request, photo_id: int):
    """One ảnh biên nhận, to logged-in people only: biên nhận carry prices."""
    if r := _guard(request):
        return r
    p = store.get_photo(photo_id)
    path = store.anh_dir() / p["file"] if p else None
    if not path or not path.is_file():
        raise HTTPException(status_code=404, detail="Không thấy ảnh này")
    return FileResponse(path, media_type=_ANH_TYPES.get(path.suffix[1:], "application/octet-stream"),
                        headers={"Cache-Control": "private, max-age=31536000, immutable"})


@app.post("/anh/them/{entry_id}")
def photo_add(request: Request, entry_id: int, anh: list[UploadFile | str] | None = File(None)):
    if r := _guard(request):
        return r
    if not store.get_entry(entry_id):
        raise HTTPException(status_code=404, detail="Không thấy dòng này")
    ok = _save_photos(entry_id, anh, _user(request))
    return RedirectResponse(f"/sua/{entry_id}" + ("" if ok else "?loi=anh"), status_code=303)


@app.post("/anh/xoa/{photo_id}")
def photo_delete(request: Request, photo_id: int):
    if r := _guard(request):
        return r
    p = store.get_photo(photo_id)
    if not p:
        raise HTTPException(status_code=404, detail="Không thấy ảnh này")
    store.delete_photo(photo_id)
    return RedirectResponse(f"/sua/{p['entry_id']}", status_code=303)


# ---- chấm công + bảng lương ---------------------------------------------------
# The only công a day can take. ½ for a half day; above 1 is tăng ca (the paper
# shows 31 công in a month of 26 working days).
_CONG = {"0": 0, "0.5": 0.5, "1": 1, "1.5": 1.5, "2": 2}


@app.get("/cong", response_class=HTMLResponse)
def cong_view(request: Request, ngay: str = ""):
    if r := _guard(request):
        return r
    day = ngay if _valid_day(ngay) else store.today_vn()
    saved = store.day_cong(day)
    # A thợ who has left still shows on the days they were chấm, so those stay editable.
    ws = [w for w in store.workers() if not w["left_work"] or w["id"] in saved]
    return views.cong_page(day=day, workers=ws, saved=saved, user=_user(request))


@app.post("/cong")
async def cong_save(request: Request):
    if r := _guard(request):
        return r
    form = await request.form()
    day = form.get("ngay", "")
    if not _valid_day(day):
        return RedirectResponse("/cong", status_code=303)
    # Only known thợ, only the five allowed values: anything else is dropped, not saved.
    picks = {w["id"]: _CONG[form.get(f"c{w['id']}")] for w in store.workers()
             if form.get(f"c{w['id']}") in _CONG}
    store.save_day_cong(day, picks, _user(request))
    return RedirectResponse(f"/cong?ngay={day}", status_code=303)


@app.get("/luong", response_class=HTMLResponse)
def luong_view(request: Request, thang: str = ""):
    if r := _guard(request):
        return r
    month = thang if _valid_month(thang) else store.today_vn()[:7]
    return views.luong_page(month=month, rows=store.payroll(month), user=_user(request))


@app.post("/luong")
async def luong_save(request: Request):
    if r := _guard(request):
        return r
    form = await request.form()
    month = form.get("thang", "")
    if not _valid_month(month):
        return RedirectResponse("/luong", status_code=303)
    rows = {}
    for p in store.payroll(month):
        i = p["worker_id"]
        if f"l{i}" not in form:  # thợ added after this page was opened: leave them be
            continue
        # Tiền ăn cả tháng: blank (or 0) = tính theo ngày ăn.
        rows[i] = (_parse_vnd(form.get(f"l{i}")) or 0, _parse_vnd(form.get(f"a{i}")) or 0,
                   _parse_vnd(form.get(f"u{i}")) or 0, form.get(f"g{i}", ""),
                   _parse_vnd(form.get(f"m{i}")) or None)
    store.save_payroll(month, rows, _user(request))
    return RedirectResponse(f"/luong?thang={month}", status_code=303)


@app.get("/luong/in", response_class=HTMLResponse)
def luong_print(request: Request, thang: str = ""):
    if r := _guard(request):
        return r
    month = thang if _valid_month(thang) else store.today_vn()[:7]
    return views.luong_print_page(month=month, rows=store.payroll(month))


@app.get("/luong/excel")
def luong_excel(request: Request, thang: str = ""):
    """Bảng lương as .xlsx: the same sheet as /luong/in, with formulas, so a last
    change before printing can be made in Excel."""
    if r := _guard(request):
        return r
    month = thang if _valid_month(thang) else store.today_vn()[:7]
    return Response(
        views.luong_xlsx(month, store.payroll(month)),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="bang-luong-{month}.xlsx"'},
    )


@app.get("/tho", response_class=HTMLResponse)
def tho_view(request: Request, loi: str = ""):
    if r := _guard(request):
        return r
    return views.tho_page(workers=store.workers(), user=_user(request), error=loi)


@app.post("/tho/them")
def tho_add(request: Request, ten: str = Form(""), luong: str = Form(""), an: str = Form("")):
    if r := _guard(request):
        return r
    if not ten.strip():
        return RedirectResponse("/tho?loi=ten", status_code=303)
    store.add_worker(ten, _parse_vnd(luong) or 0, _parse_vnd(an) or 0, _user(request))
    return RedirectResponse("/tho", status_code=303)


@app.post("/tho/{worker_id}")
def tho_edit(request: Request, worker_id: int, ten: str = Form(""), nghi: str = Form("")):
    if r := _guard(request):
        return r
    if not ten.strip():
        return RedirectResponse("/tho?loi=ten", status_code=303)
    store.update_worker(worker_id, ten, bool(nghi))
    return RedirectResponse("/tho", status_code=303)

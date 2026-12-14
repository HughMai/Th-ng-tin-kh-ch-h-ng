"""HTP CRM — FastAPI app (Hưng Thành Phát family door business).

Sổ khách hàng: customers, quote follow-up, warranty check-ins, dealer công nợ.
Server-rendered Vietnamese HTML (views.py), SQLite (store.py), no JS framework.

Auth: ONE shared family password -> signed HMAC-SHA256 session cookie (pattern
copied from product/qr-menu/app.py, simplified to a single role). Per-IP login
throttle. 30-day sessions so the parents don't retype the password.
"""
import base64
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import threading
import time
from collections import deque
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote_plus

import requests
from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")  # load the app-dir .env regardless of CWD (local + Docker)

import baogia
import guardrails
import hopdong
import messenger
import messenger_ai
import pricing
import store
import views
import zalo_client

# ---- config (from environment) ----------------------------------------------
_db_path_env = os.environ.get("DB_PATH", "data/htp.db")
DB_PATH = _db_path_env if os.path.isabs(_db_path_env) else str(HERE / _db_path_env)
SESSION_SECRET = os.environ.get("SESSION_SECRET", "")
FAMILY_PASSWORD = os.environ.get("FAMILY_PASSWORD", "")
SESSION_TTL = 60 * 60 * 24 * 30  # 30 days — a family phone app, not a bank
# Secure session cookies by default. Set COOKIE_INSECURE=1 ONLY for http local dev.
COOKIE_SECURE = os.environ.get("COOKIE_INSECURE", "").strip().lower() not in ("1", "true", "yes")
ZALO_APP_ID = os.environ.get("ZALO_APP_ID", "")
ZALO_APP_SECRET = os.environ.get("ZALO_APP_SECRET", "")
PUBLIC_HOSTNAME = os.environ.get("PUBLIC_HOSTNAME", "")
ZALO_REDIRECT_URI = f"https://{PUBLIC_HOSTNAME}/zalo/oauth/callback"
# Zalo group bot sidecar (zca-js) — optional. Every bot feature below no-ops
# when either is blank, so the app runs unchanged without the bot container.
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
BOT_URL = os.environ.get("BOT_URL", "")
# The bot that messages strangers (website catalog, one-tap Gửi Zalo): the burner SIM's
# own container since Hughie's Zalo took over the groups (30/11/2026). Blank = BOT_URL.
BOT_DM_URL = os.environ.get("BOT_DM_URL", "") or BOT_URL
# Shared secret for the hungthanhphat.vn website's form → /api/yeu-cau forward.
# Blank = the JSON endpoint is disabled (503); the HTML /yeu-cau form is unaffected.
WEB_LEAD_TOKEN = os.environ.get("WEB_LEAD_TOKEN", "")
# Website "Ghi số Zalo để nhận báo giá ngay" form → the bot DMs the catalog
# (_deliver_catalog). The name matches the website's CATALOG_LEAD_NAME; the Zalo
# display name replaces it once the bot finds the number. One retry after
# CATALOG_RETRY_S: the website tells the customer to allow messages from
# strangers, and this is the window to switch it on. CATALOG_DAILY_MAX caps how
# many strangers the burner account messages per day — a flood of fake leads
# would otherwise get it banned by Zalo.
CATALOG_LEAD_NAME = "Khách Zalo (web)"
CATALOG_RETRY_S = int(os.environ.get("CATALOG_RETRY_S", "90"))
CATALOG_DAILY_MAX = int(os.environ.get("CATALOG_DAILY_MAX", "30"))
CATALOG_HOTLINE = os.environ.get("CATALOG_HOTLINE", "0974 387 181")  # Hughie answers online leads (7/12/2026)
# One catalog per product line (htp/catalog/generate.py → catalog-htp-<line>.pdf),
# picked by the page the customer asked from: the website sends sourcePage =
# "lp_<slug>" on ad / sitelink pages and the page label elsewhere. Exactly one
# line matching → that line's catalog; none or several → the full catalog.
CATALOG_LINES = {
    "cua-cuon": ("cua cuon", "motor"),  # motor pages sell cửa cuốn motors
    "cua-keo": ("cua keo",),
    "nhom-kinh": ("nhom kinh", "lan can"),
}
CATALOG_LABEL = {"cua-cuon": "cửa cuốn", "cua-keo": "cửa kéo", "nhom-kinh": "nhôm kính"}
# Shared secret for Sổ Thu Chi's read-only money-in pull (/api/thu).
# Blank = the endpoint is disabled (403), like every other token API here.
THUCHI_TOKEN = os.environ.get("THUCHI_TOKEN", "")
# Facebook Messenger sales bot (/fb/webhook, messenger.py) on the HTP Page, app
# "HTP Automation". Off (503) until the app secret and a Page token with
# pages_messaging are both set; Meta's GET handshake also needs FB_VERIFY_TOKEN.
FB_APP_SECRET = os.environ.get("FB_APP_SECRET", "")
FB_PAGE_TOKEN = os.environ.get("FB_PAGE_TOKEN", "")
FB_VERIFY_TOKEN = os.environ.get("FB_VERIFY_TOKEN", "")
# Replies to customers: off unless FB_BOT_REPLY=1 (Hughie, 05/12: people answer by hand
# off the Telegram ping). Off, a chat becomes a lead card (and pings the group) only once
# the customer types a phone number (06/12: ad taps were filling /leads); on, every chat
# gets a card, which holds the conversation the bot answers from.
FB_BOT_REPLY = os.environ.get("FB_BOT_REPLY") == "1"
# With replies on, this key makes the AI (messenger_ai.py: Claude Haiku via OpenRouter)
# answer and follow up; blank = messenger.py's fixed replies, as before.
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
# The one person who answers leads, named in the bot's promise ("Trong 15 phút
# <tên> bên em sẽ gọi anh/chị"). Roast verdict: a name and a time, not "ít phút".
LEAD_OWNER_NAME = os.environ.get("LEAD_OWNER_NAME", "") or "nhân viên tư vấn"
# Catalog page images the bot sends in Messenger (catalog-htp-<line>-trang-N.jpg).
CATALOG_DIR = Path(DB_PATH).parent / "catalog"
# A lead nobody contacted within 15 minutes → Hughie's Telegram (@BaoBei09bot).
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
LEADS_URL = "https://crm.hungthanhphat.vn/leads"
# Company header printed on the exported Báo Giá. Defaults are HTP's real brand
# details (from the quote template); any field can be overridden via env, and a
# field left blank is simply omitted from the sheet.
COMPANY = {
    "name": os.environ.get("COMPANY_NAME", "HƯNG THÀNH PHÁT DOOR"),
    "tagline": os.environ.get("COMPANY_TAGLINE", "Cửa Cuốn · Cửa Kéo · Cửa Nhôm Kính"),
    "phone": os.environ.get("COMPANY_PHONE", "0963 021 639 | 0913 574 077"),
    "address": os.environ.get("COMPANY_ADDRESS", "235 - 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ"),
    "email": os.environ.get("COMPANY_EMAIL", "hungthanhphat6688@gmail.com"),
    "website": os.environ.get("COMPANY_WEBSITE", "hungthanhphat.vn"),
    "signer": os.environ.get("COMPANY_SIGNER", "Mai Trung Hiếu"),  # "Người báo giá" — printed name
    # Signature image printed above the signer's name. Lives in data/ (gitignored,
    # volume-mounted on the VPS) — never commit it: one repo remote is public.
    # Missing file = blank space to sign by hand.
    "signature": os.environ.get("COMPANY_SIGNATURE", str(HERE / "data" / "chu-ky.png")),
    # VietQR scan-to-pay on the báo giá. bank_bin is the NAPAS code (Vietcombank
    # = 970436) and bank_account must be the real account number — bank
    # nicknames/aliases aren't part of the VietQR standard and won't resolve.
    "bank_name": os.environ.get("COMPANY_BANK_NAME", "Vietcombank"),
    "bank_bin": os.environ.get("COMPANY_BANK_BIN", "970436"),
    "bank_account": os.environ.get("COMPANY_BANK_ACCOUNT", "1026903004"),
    "bank_holder": os.environ.get("COMPANY_BANK_HOLDER", "Mai Trung Hiếu"),
}
# Bên A on the hợp đồng kinh tế. Deliberately separate from COMPANY: the
# contract names the legal entity (CÔNG TY TNHH-SX-TM-DV HƯNG THÀNH PHÁT at
# the Nguyễn Văn Linh office) while COMPANY is the retail brand header printed
# on the báo giá (HƯNG THÀNH PHÁT DOOR, Võ Văn Kiệt). Defaults are transcribed
# from the family's signed contracts; override any field via env.
CONTRACT_PARTY_A = {
    "name": os.environ.get("CONTRACT_A_NAME",
                           "CÔNG TY TNHH-SX-TM-DV HƯNG THÀNH PHÁT"),
    "address": os.environ.get("CONTRACT_A_ADDRESS",
                              "300D Nguyễn Văn Linh, P.An Khánh, Q. Ninh Kiều, TP Cần Thơ"),
    "phone": os.environ.get("CONTRACT_A_PHONE", "0292.374.0453"),
    "fax": os.environ.get("CONTRACT_A_FAX", "0292.378.1007"),
    "stk": os.environ.get("CONTRACT_A_STK",
                          "1890201001209 tại NHNN&PTNT Cần Thơ II, Q. Ninh Kiều, TPCT"),
    "mst": os.environ.get("CONTRACT_A_MST", "1800711124"),
    "dai_dien": os.environ.get("CONTRACT_A_DAI_DIEN", "Ông Mai Văn Trung"),
    "chuc_vu": os.environ.get("CONTRACT_A_CHUC_VU", "Giám đốc"),
}

store.configure(DB_PATH)
zalo_client.configure(str(Path(DB_PATH).parent / "zalo_tokens.json"))

app = FastAPI(title="HTP CRM")
app.add_middleware(GZipMiddleware, minimum_size=500)
# The biên nhận logo is .webp, which Python 3.12's built-in type map lacks (and
# python:3.12-slim ships no /etc/mime.types) — unregistered, StaticFiles would
# serve it as application/octet-stream.
mimetypes.add_type("image/webp", ".webp")
app.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")


@app.middleware("http")
async def _static_cache_headers(request: Request, call_next):
    """Cache /static/* by whether the URL is fingerprinted.

    A ?v=<hash> URL is safe to cache forever: new bytes ship under a new URL, so
    a stale copy can never be served. Un-fingerprinted URLs (fonts, icons, and
    any old link still pointing at bare /static/app.css) get a short TTL instead
    — that's what let pre-board CSS survive a deploy for a day on the family's
    phones, and a 5-minute window keeps the blast radius small if it recurs."""
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        if request.query_params.get("v"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        else:
            response.headers["Cache-Control"] = "public, max-age=300"
    return response


# ---- PWA: manifest + service worker (installable "app" on iOS/Android/desktop) --
# sw.js is served from the origin root so its scope is the whole site. no-cache so
# a redeploy pushes the new worker instead of a day-stale one. The manifest gets
# the correct content-type browsers expect.
@app.get("/manifest.webmanifest", include_in_schema=False)
async def pwa_manifest():
    return FileResponse(
        HERE / "static" / "manifest.webmanifest",
        media_type="application/manifest+json",
    )


@app.get("/sw.js", include_in_schema=False)
async def pwa_service_worker():
    # Substitute the asset fingerprint so the worker's cache name and precache
    # URLs track app.css/app.js content. The body changes whenever they do, which
    # is also what makes the browser treat this as a new worker and re-install.
    body = (HERE / "static" / "sw.js").read_text(encoding="utf-8").replace(
        "__ASSET_V__", views.ASSET_V
    )
    return Response(
        body,
        media_type="text/javascript",
        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"},
    )


# ---- signed session cookie (copied from qr-menu/app.py) ----------------------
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


def _authed(request: Request) -> bool:
    token = request.cookies.get("session", "")
    return _unsign(token) is not None


def _guard(request: Request) -> RedirectResponse | None:
    """HTML-route guard: redirect to /login when not authed."""
    return None if _authed(request) else RedirectResponse("/login", status_code=303)


# ---- in-process login throttle (copied from qr-menu/app.py) -------------------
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
    """Số tiền as people type it -> đồng; blank -> None. '12.000.000', '12,000,000',
    '12000000', '12.000.000đ', '500k', '1tr5' / '1,5tr' (1.500.000). Anything unclear
    (a minus, decimals like '1.500.000,50', other letters, over VND_MAX) is refused
    with a 400: reading only the digits saved '500k' as 500đ and '1.500.000,50' as
    150.000.050đ (audit 05/12). Same rules as vnd() in views._JS and Sổ Thu Chi."""
    t = re.sub(r"(vn)?[đd]$", "", re.sub(r"\s+", "", str(s or "").lower()))
    if not t:
        return None
    v = None
    if m := re.fullmatch(r"(\d+)(?:[.,](\d+))?(k|tr)(\d*)", t):
        whole, frac, unit, tail = m.groups()
        n = 3 if unit == "k" else 6  # '1tr5' = 1,5 triệu: the digits after the unit are the decimals
        if not (frac and tail) and len(frac or tail) <= n:
            v = int(whole) * 10 ** n + int((frac or tail).ljust(n, "0"))
    elif re.fullmatch(r"\d+(?:[.,]\d+)*", t) and not re.search(r"[.,]\d{1,2}$", t):
        v = int(re.sub(r"\D", "", t))
    if v is None or v > VND_MAX:
        raise HTTPException(status_code=400,
                            detail=f"Số tiền không rõ: {s!r}. Gõ như 1.500.000, 500k hoặc 1tr5.")
    return v


def _lam_tron_tay(tay: str, cong: int, apply_vat: bool, lam_tron: str) -> str:
    """The tổng typed in "Hoặc tự điền" wins over the select, kept with the total it
    was typed for as 'tay:<tổng>@<gốc>' (pricing.tong_tien). Refused when unclear or
    half the tổng away or more (a zero dropped); typing the tổng itself clears it."""
    if not (tay or "").strip():
        return lam_tron
    target, goc = _parse_vnd(tay), pricing.tong_tien(cong, apply_vat)[2]
    if target == goc:
        return ""
    if abs(target - goc) * 2 >= goc:
        raise HTTPException(status_code=400,
                            detail="Tổng tự điền phải gần tổng hiện tại (lệch dưới một nửa)")
    return f"tay:{target}@{goc}"


def _parse_dim(*vals: str) -> tuple:
    """Parse door dimensions (mm) from the hạng-mục form. The client input is
    inputmode=numeric but that's cosmetic — a non-numeric/blank value must yield
    a clean 400, not an int() ValueError -> 500. Requires a positive integer so
    a 0×0 (or negative) '0đ' junk line can't be created."""
    out = []
    for v in vals:
        v = (v or "").strip()
        if not v.isdigit() or int(v) <= 0:
            raise HTTPException(status_code=400, detail="Kích thước phải là số mm lớn hơn 0")
        out.append(int(v))
    return tuple(out)


_MAX_SO_LUONG = pricing.MAX_SO_LUONG


def _parse_qty(v: str) -> int:
    """Số lượng cửa giống hệt nhau on a door line. Blank = 1 (the overwhelming
    case, and every form that predates the field). Capped so a slipped keypress
    can't turn a 12tr door into a 12 tỷ đơn hàng."""
    v = (v or "").strip()
    if not v:
        return 1
    if not v.isdigit() or not 1 <= int(v) <= _MAX_SO_LUONG:
        raise HTTPException(status_code=400,
                            detail=f"Số lượng phải từ 1 đến {_MAX_SO_LUONG}")
    return int(v)


def _reject_if_ordered(q: dict) -> None:
    """A báo giá that's been chốt (linked to an đơn hàng) is READ-ONLY. Its line
    items/deposit/value are snapshotted onto the order at chốt, and the đơn hàng
    is the editable surface from then on. Without this guard, editing the quote
    afterward silently desyncs the order (order keeps the stale snapshot + a
    now-wrong công nợ). Keyed on order_id, so a won card dragged back to 'sent'
    stays locked while its order lives, and unlocks once the order is deleted
    (delete_order clears quotes.order_id)."""
    if q and q.get("order_id"):
        raise HTTPException(status_code=400,
                            detail=f"Báo giá đã chốt — sửa trên đơn hàng #{q['order_id']}")


def _safe_next(nxt: str, fallback: str) -> str:
    """Only allow same-app relative redirects."""
    return nxt if nxt.startswith("/") and not nxt.startswith("//") else fallback


def _valid_month(s: str) -> bool:
    """'2026-07' shaped month string, as produced by <input type=month>."""
    return len(s) == 7 and s[4] == "-" and s[:4].isdigit() and s[5:].isdigit()


def _valid_day(s: str) -> bool:
    """'2026-07-17' shaped date string, as produced by <input type=date>."""
    return len(s) == 10 and s[4] == "-" and s[7] == "-" and _valid_month(s[:7]) and s[8:].isdigit()


# ---- login / logout -----------------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
def login_form(error: str = ""):
    return views.login_page(error)


@app.post("/login")
def login_submit(request: Request, password: str = Form(...)):
    ip = request.client.host if request.client else "?"
    if _rate_check(f"login:{ip}", 5, 60):  # max 5 failed attempts / minute / IP
        raise HTTPException(status_code=429, detail="Thử lại sau một phút nhé.")
    if not (FAMILY_PASSWORD and secrets.compare_digest(password, FAMILY_PASSWORD)):
        _rate_mark(f"login:{ip}")
        return RedirectResponse("/login?error=1", status_code=303)
    _buckets.pop(f"login:{ip}", None)
    payload = {"role": "family", "exp": int(time.time()) + SESSION_TTL}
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


# ---- Zalo domain-ownership verification (Xác thực quyền sở hữu, developers.zalo.me) --
# Zalo requires this exact static file served at this exact path before the
# redirect_uri domain (crm.187-77-133-39.sslip.io) can be registered on the app.
# Hardcoded (not read from disk) — no path traversal surface, and this is a
# public unauthenticated route since Zalo's crawler doesn't have our cookie.
_ZALO_DOMAIN_VERIFY_FILE = "zalo_verifierPeRY2UM9Ip0UXk4EoOvL23M_-mdPoI5LDJWs.html"
_ZALO_DOMAIN_VERIFY_HTML = """<!DOCTYPE html>
<html lang="en">

<head>
    <meta property="zalo-platform-site-verification" content="PeRY2UM9Ip0UXk4EoOvL23M_-mdPoI5LDJWs" />
</head>

<body>
There Is No Limit To What You Can Accomplish Using Zalo!
</body>

</html>"""


@app.get("/zalo/oauth/callback/{filename}", response_class=HTMLResponse)
def zalo_domain_verify(filename: str):
    if filename != _ZALO_DOMAIN_VERIFY_FILE:
        raise HTTPException(status_code=404)
    return _ZALO_DOMAIN_VERIFY_HTML


# Zalo's separate "Xác thực domain" flow wants the same file at the domain
# root instead. A literal exact path (not a `/{filename}` catch-all) so it
# can't shadow the many other single-segment routes (/khach, /zalo, etc.).
@app.get(f"/{_ZALO_DOMAIN_VERIFY_FILE}", response_class=HTMLResponse)
def zalo_domain_verify_root():
    return _ZALO_DOMAIN_VERIFY_HTML


# ---- public lead form (/yeu-cau) ------------------------------------------------
# Unauthenticated on purpose (like /login and the Zalo verify files): this is
# the link the family hands out on Zalo/Facebook/Chợ Tốt so a customer can
# leave a quote request after hours. Spam guards: honeypot field + per-IP
# hourly throttle + hard length caps. A submission lands as a stage='lead'
# customer plus a due-today reminder, so it surfaces in Hôm nay's Nhắc việc
# with zero new UI. (/bao-gia was taken by the internal quotes tab.)
_NEED_LABELS = dict(views.NEED_OPTIONS)


@app.get("/yeu-cau", response_class=HTMLResponse)
def lead_form_public(utm_source: str = "", utm_medium: str = "", utm_campaign: str = ""):
    return views.baogia_public_page(COMPANY, utm={
        "utm_source": utm_source, "utm_medium": utm_medium, "utm_campaign": utm_campaign})


@app.post("/yeu-cau")
def lead_form_submit(request: Request, ten: str = Form(""), sdt: str = Form(""),
                     khu_vuc: str = Form(""), nhu_cau: str = Form("khac"),
                     kich_thuoc: str = Form(""), ghi_chu: str = Form(""),
                     website: str = Form(""), utm_source: str = Form(""),
                     utm_medium: str = Form(""), utm_campaign: str = Form("")):
    if website.strip():  # honeypot — bots fill it, humans never see it
        return RedirectResponse("/yeu-cau/cam-on", status_code=303)
    ip = request.client.host if request.client else "?"
    if _rate_check(f"lead:{ip}", 5, 3600):  # max 5 accepted submissions / hour / IP
        raise HTTPException(status_code=429, detail="Gửi nhiều quá, anh/chị thử lại sau nhé.")
    ten, khu_vuc = ten.strip()[:80], khu_vuc.strip()[:120]
    kich_thuoc, ghi_chu = kich_thuoc.strip()[:60], ghi_chu.strip()[:500]
    digits = re.sub(r"\D", "", sdt)
    if len(ten) < 2 or not (9 <= len(digits) <= 12):
        return HTMLResponse(views.baogia_public_page(
            COMPANY,
            vals={"ten": ten, "sdt": sdt, "khu_vuc": khu_vuc, "nhu_cau": nhu_cau,
                  "kich_thuoc": kich_thuoc, "ghi_chu": ghi_chu},
            error="Anh/chị kiểm tra lại họ tên và số điện thoại giúp em nhé.",
            utm={"utm_source": utm_source, "utm_medium": utm_medium,
                 "utm_campaign": utm_campaign}))
    _rate_mark(f"lead:{ip}")
    src, src_detail = store.attribution_from_utm(utm_source, utm_medium, utm_campaign)
    store.add_web_lead(ten, digits, khu_vuc, _NEED_LABELS.get(nhu_cau, "Khác"),
                       kich_thuoc, ghi_chu, source=src, source_detail=src_detail)
    _ping_group_new_lead(ten, digits, _NEED_LABELS.get(nhu_cau, "Khác"), kich_thuoc)
    return RedirectResponse("/yeu-cau/cam-on", status_code=303)


@app.get("/yeu-cau/cam-on", response_class=HTMLResponse)
def lead_form_thanks():
    return views.baogia_thanks_page(COMPANY)


def _ping_group_new_lead(name: str, phone: str, need: str, size: str) -> None:
    """Instant Zalo-group heads-up for a web lead. Name/phone/need/size ONLY —
    the no-VND-in-group rule means the website's price estimate never rides
    along (it still lands in the CRM reminder note, which is family-only)."""
    parts = [f"📥 KHÁCH MỚI TỪ WEBSITE", f"👤 {name} — 📞 {phone}"]
    detail = " · ".join(x for x in (need, size) if x)
    if detail:
        parts.append(detail)
    parts.append("→ Gọi lại trong 15 phút nha!")
    _bot_send("\n".join(parts), group="web")


@app.post("/api/yeu-cau")
def lead_api_submit(request: Request, payload: dict, background_tasks: BackgroundTasks):
    """JSON forward from hungthanhphat.vn's contact form (route.ts notifyViaCRM).
    Token-gated so random internet POSTs can't write leads; the public HTML
    form above stays the unauthenticated path with its own honeypot/throttle."""
    if not WEB_LEAD_TOKEN:
        raise HTTPException(status_code=503, detail="web lead forward not configured")
    if not secrets.compare_digest(request.headers.get("X-Web-Token", ""), WEB_LEAD_TOKEN):
        raise HTTPException(status_code=401, detail="bad token")
    name = str(payload.get("name", "")).strip()[:80]
    digits = re.sub(r"\D", "", str(payload.get("phone", "")))
    need = str(payload.get("need", "")).strip()[:120]
    size = str(payload.get("size", "")).strip()[:60]
    note = str(payload.get("note", "")).strip()[:500]
    if len(name) < 2 or not (9 <= len(digits) <= 12):
        raise HTTPException(status_code=422, detail="ten/sdt")
    src, src_detail = store.attribution_from_utm(
        str(payload.get("utm_source", "")), str(payload.get("utm_medium", "")),
        str(payload.get("utm_campaign", "")))

    def save_lead() -> int:
        return store.add_web_lead(name, digits, "", need or "Từ website", size, note,
                                  source=src, source_detail=src_detail)

    # "Ghi số Zalo để nhận báo giá ngay" (the website's one-field form): the bot
    # sends the catalog after this response goes out, saves the card unless the
    # number has no Zalo, then pings the family group so someone calls. Any
    # other website lead is saved now and gets no group ping — hungthanhphat.vn
    # notifies Hughie's Telegram itself, and the lead still raises its Nhắc việc
    # in Hôm nay.
    if payload.get("catalog") is True:
        background_tasks.add_task(_deliver_catalog, save_lead, digits,
                                  catalog_line(str(payload.get("sourcePage", ""))))
    else:
        save_lead()
    return {"ok": True}


# ---- Facebook Messenger sales bot (/fb/webhook) --------------------------------
# Meta calls this for every message to the HTP Page (Click-to-Messenger ads land
# here). Public but server-to-server, like /api/yeu-cau: Meta's GET handshake must
# carry FB_VERIFY_TOKEN, and every POST must carry X-Hub-Signature-256 (HMAC of the
# raw body with FB_APP_SECRET) or it's refused before parsing. What the bot says
# lives in messenger.py; this side keeps the CRM card, the group pings and the
# callback clock.
_fb_lock = threading.Lock()
_fb_seen: deque = deque(maxlen=500)  # message ids handled: Meta may deliver one twice
# A person typing in the Page inbox (Business Suite, web or phone) echoes with this
# app id. Meta's docs print it as 26390203743090; the id seen in the wild is
# 263902037430900, so both. Echoes from anything else (this bot, Meta's automated
# ad flows) are ignored: taking an automation for a person would silence the bot
# and stop the lead's alerts, the costly mistake.
FB_PAGE_INBOX_APP_IDS = {"263902037430900", "26390203743090"}


@app.get("/fb/webhook")
def fb_webhook_verify(request: Request):
    q = request.query_params
    if (FB_VERIFY_TOKEN and q.get("hub.mode") == "subscribe"
            and secrets.compare_digest(q.get("hub.verify_token", "").encode(), FB_VERIFY_TOKEN.encode())):
        return Response(q.get("hub.challenge", ""), media_type="text/plain")
    raise HTTPException(status_code=403)


@app.post("/fb/webhook")
async def fb_webhook(request: Request, background_tasks: BackgroundTasks):
    if not (FB_APP_SECRET and FB_PAGE_TOKEN):
        raise HTTPException(status_code=503, detail="messenger bot not configured")
    body = await request.body()
    if not messenger.signature_ok(FB_APP_SECRET, body, request.headers.get("x-hub-signature-256", "")):
        raise HTTPException(status_code=403)
    try:
        payload = json.loads(body)
    except ValueError:
        raise HTTPException(status_code=400)
    # Answer Meta at once; the replies (Graph API calls) go out after the response.
    # standby = a message while another app holds the thread; handled the same way.
    for entry in (payload.get("entry") if isinstance(payload, dict) else None) or []:
        for ev in (entry.get("messaging") or []) + (entry.get("standby") or []):
            background_tasks.add_task(_fb_event, ev)
    return {"ok": True}


def _fb_event(ev: dict) -> None:
    """One Messenger event. Serialized: a customer's three quick bubbles must
    make one CRM card, and one failing event must not stop the next."""
    with _fb_lock:
        try:
            _fb_handle(ev)
        except Exception as e:
            print("fb event failed:", type(e).__name__, e)


def _fb_handle(ev: dict) -> None:
    msg = ev.get("message") or {}
    if msg.get("is_echo"):
        # The Page sent this. A person in the Page inbox owns the chat now, so the bot
        # goes quiet and the lead counts as contacted (its alerts stop). Meta's own
        # messages (an ad's greeting and button answers, Business Suite's Instant reply)
        # are no person, whatever app id they echo with.
        lead = store.fb_lead(str((ev.get("recipient") or {}).get("id", "")))
        echoed = " ".join((msg.get("text") or "").split())
        instant = messenger.instant_reply(echoed)
        if not lead or echoed in messenger.AD_ANSWERED.values():
            return  # a button's answer went on the chat at the tap
        if instant or echoed == messenger.AD_GREETING:
            if OPENROUTER_API_KEY:  # the AI reads it as the Page's: no second greeting over it
                store.add_lead_event(lead["id"], "fb_bot", "meta", summary="meta",
                                     payload={"ok": True, "text": echoed})
            if instant and FB_BOT_REPLY:
                _telegram(f"⚠️ Instant reply của Business Suite vẫn bật: {lead['name']} nhận nó trước câu "
                          "trả lời của bot. Tắt ở Business Suite → Inbox → Automations → Instant reply.")
        elif str(msg.get("app_id", "")) in FB_PAGE_INBOX_APP_IDS:
            store.add_lead_event(lead["id"], "fb_human", "page")
            if not lead.get("called_at"):
                store.mark_lead_called(customer_id=lead["id"], actor="messenger", outcome="fb_reply")
        return
    postback = ev.get("postback") or {}
    psid = str((ev.get("sender") or {}).get("id", ""))
    if not psid.isdigit() or not (msg or postback):
        return  # deliveries, reads, an ad opened but nothing typed yet
    mid = msg.get("mid") or postback.get("mid")
    if mid in _fb_seen:
        return
    if mid:
        _fb_seen.append(mid)

    now = datetime.now(timezone.utc)
    week = now - timedelta(days=7)
    text = (msg.get("text") or postback.get("title") or "").strip()[:1000]
    photos = [a["payload"]["url"] for a in msg.get("attachments") or []
              if a.get("type") == "image" and (a.get("payload") or {}).get("url")]
    ref = msg.get("referral") or postback.get("referral") or {}
    ad = " ".join(filter(None, (ref.get("ref"), (ref.get("ads_context_data") or {}).get("ad_title"))))
    line = messenger.detect_line(ad, text)
    phone = messenger.find_phone(text)
    page = str((ev.get("recipient") or {}).get("id", ""))

    lead = store.fb_lead(psid)
    if lead is None:
        if not (FB_BOT_REPLY or phone):
            return  # bot off: an ad tap or a question isn't a lead; the card waits for a phone number (Hughie, 06/12)
        name = messenger.profile_name(FB_PAGE_TOKEN, psid) or "Khách Facebook"
        detail = f"facebook_ads:{ad[:60]}" if ref.get("source") == "ADS" else "facebook_messenger"
        lead = store.get_customer(store.create_fb_lead(psid, name, detail))
        is_new = True
        if FB_BOT_REPLY and OPENROUTER_API_KEY and messenger.shop_wrote(FB_PAGE_TOKEN, page, psid, week):
            # Someone at the shop is already talking to them (from before this card): the bot stays out.
            store.add_lead_event(lead["id"], "fb_human", "page", summary="earlier")
    else:
        # Quiet for a week → a new request: restart the clock, tell the group again.
        is_new = not store.lead_event_count(lead["id"], "fb_in", week)
        if is_new:
            store.start_lead_clock(lead["id"])
    cid, who = lead["id"], lead["name"]
    if not ad:  # only the first message carries the ad title; the card kept it ("facebook_ads:<title>")
        line = messenger.detect_line(lead.get("source_detail") or "", text)
    store.add_lead_event(cid, "fb_in", "customer", summary=text or ("[ảnh]" if photos else ""),
                         payload={"mid": mid, "photos": photos, "line": line, "page": page})

    new_phone = bool(phone) and not lead.get("phone")
    dup = ""
    if new_phone:
        other = store.find_customer_by_phone(phone)
        dup = f" (trùng SĐT khách #{other['id']} {other['name']})" if other else ""
        store.set_lead_phone(cid, phone)

    label = messenger.LINE_LABEL.get(line, "")
    if FB_BOT_REPLY and OPENROUTER_API_KEY:
        # The AI is answering, so nothing goes to the Zalo group (a family reply in Business Suite
        # would silence it): Hughie hears of a chat once there's a number to call, or a FLAG (Hughie, 07/12).
        if new_phone:
            store.start_lead_clock(cid)  # the callback clock runs from the number, not the first hello
            _telegram(f"📞 Khách Facebook {who} để lại số {phone}{dup}{' · ' + label if label else ''}\n"
                      f"→ Gọi ngay nha!\n\n{messenger.inbox_link(page, psid)}")
    elif is_new:
        # Zalo "Khách hàng qua web" group: names, numbers and words only; amounts in
        # the customer's text are masked (no VND in groups, locked decision).
        ping = [f"📥 KHÁCH MỚI TỪ FACEBOOK{' · ' + label if label else ''}",
                f"👤 {who}" + (f" — 📞 {phone}{dup}" if new_phone else "")]
        if text:
            ping.append(f'💬 "{guardrails.mask_vnd(text)[:200]}"')
        if photos:
            ping.append(f"📷 Khách gửi {len(photos)} ảnh (xem trong Messenger)")
        ping.append("→ Trả lời khách trong Meta Business Suite trong 5 phút nha!")
        _bot_send("\n".join(ping), group="web")
    elif new_phone:
        _bot_send(f"📞 Khách Facebook {who} để lại số {phone}{dup}\n→ Gọi ngay nha!", group="web")

    # The bot talks only until a person does: per week one reply that asks once for
    # the number and a thank-you when it arrives, nothing else. Meta already answered
    # a tap on an ad's question button, so that gets no second answer.
    if not FB_BOT_REPLY or store.lead_event_count(cid, "fb_human", week):
        return
    if text in messenger.AD_ANSWERED:
        if OPENROUTER_API_KEY:  # the AI reads Meta's answer as the Page's: no second greeting, no 800k twice
            store.add_lead_event(cid, "fb_bot", "meta", summary="meta",
                                 payload={"ok": True, "text": messenger.AD_ANSWERED[text]})
        return
    if OPENROUTER_API_KEY:  # the AI answers everything, 3 s after their last bubble
        wait = messenger_ai.DELAY
        if not (lead.get("source_detail") or "").startswith("facebook_ads") and not store.lead_event_count(cid, "fb_bot", week):
            wait = messenger_ai.FIRST_WAIT  # Business Suite's Instant reply may still come: answer after it
        _fb_later(cid, psid, who, line, wait)
        return
    said = store.lead_event_count(cid, "fb_bot", week)
    if said == 0:
        pages = messenger.catalog_pages(CATALOG_DIR, line)
        _fb_say(cid, psid, who, messenger.first_reply(line, LEAD_OWNER_NAME, now, phone if new_phone else "",
                                                      catalog=bool(pages)), "greeting", pages)
    elif new_phone:
        _fb_say(cid, psid, who, messenger.phone_reply(phone, LEAD_OWNER_NAME, now), "phone")


def _fb_say(cid: int, psid: str, who: str, text: str, kind: str, images=()) -> None:
    ok = all([messenger.send_text(FB_PAGE_TOKEN, psid, b) for b in messenger_ai.bubbles(text)])
    for path in images:
        ok = messenger.send_image(FB_PAGE_TOKEN, psid, path) and ok
    # The text stays on the event: it's the bot's side of the chat the AI reads next time.
    store.add_lead_event(cid, "fb_bot", "bot", summary=kind, payload={"ok": ok, "text": text})
    if not ok:
        note = (f"⚠️ Bot Facebook chưa gửi được tin cho {who}. Trả lời khách trong "
                "Meta Business Suite nha! (Hughie: kiểm tra FB_PAGE_TOKEN)")
        if FB_BOT_REPLY and OPENROUTER_API_KEY:
            _telegram(note)  # the AI is on: Messenger news goes to Hughie, never the group
        else:
            _bot_send(note, group="web")


# AI replies (messenger_ai.py). Each customer bubble restarts their 3-second timer;
# when it runs out, one answer covers everything they sent (Meta's suggested
# questions land 2 or 3 at once). Timers live in memory: a restart in those 3
# seconds loses the answer, and the 2-hour follow-up picks the chat up.
_fb_timers: dict = {}


def _fb_later(cid: int, psid: str, who: str, line: str, wait: float) -> None:
    """Called under _fb_lock, which also guards _fb_timers."""
    old = _fb_timers.pop(psid, None)
    if old:
        old.cancel()
    t = _fb_timers[psid] = threading.Timer(wait, _fb_ai_reply, (cid, psid, who, line))
    t.daemon = True
    t.start()


def _fb_newest(events: list) -> tuple:
    """(id of the customer's last bubble, did a person reply) — what a pending answer must not miss."""
    return (max((e["id"] for e in events if e["event_type"] == "fb_in"), default=0),
            any(e["event_type"] == "fb_human" for e in events))


def _fb_ai_reply(cid: int, psid: str, who: str, line: str) -> None:
    """The timer ran out. The model is called outside the lock; its answer is dropped
    if the customer wrote again meanwhile (that bubble has its own timer) or a person
    stepped in. A failed call or a text that breaks a rule is never sent: the first
    reply falls back to the fixed one, and Hughie is told on Telegram to answer by hand."""
    try:
        now = datetime.now(timezone.utc)
        week = now - timedelta(days=7)
        with _fb_lock:
            if _fb_timers.get(psid) is threading.current_thread():
                del _fb_timers[psid]
            events = store.fb_events(cid, week)
        newest = _fb_newest(events)
        if newest[1]:
            return
        # The bot's first answer (Meta's own messages before it don't count): the catalog goes with it.
        first = not any(e["event_type"] in ("fb_bot", "fb_follow") and e["summary"] != "meta" for e in events)
        pages = messenger.catalog_pages(CATALOG_DIR, line) if first else []
        text, bad, flag = messenger_ai.reply(OPENROUTER_API_KEY, events, now, messenger.LINE_LABEL.get(line, ""),
                                             catalog=bool(pages), handoff=messenger.handoff(LEAD_OWNER_NAME, now, "gọi"))
        with _fb_lock:
            if _fb_newest(store.fb_events(cid, week)) != newest or text == messenger_ai.SKIP:
                return
            last = next(e for e in events if e["id"] == newest[0])
            link = messenger.inbox_link(last["payload"].get("page", ""), psid)
            if flag:  # Hughie answers this one himself (a discount, a photo, outside Cần Thơ…)
                _telegram(f"🙋 {who} cần anh trả lời: \"{last['summary']}\"\n\n{link}")
            if text and not bad:
                _fb_say(cid, psid, who, text, "flag" if flag else "ai", pages)
                return
            if bad:
                store.add_lead_event(cid, "fb_ai_blocked", "bot", summary=", ".join(bad), payload={"text": text})
            if first:
                phone = (store.get_customer(cid) or {}).get("phone") or ""
                _fb_say(cid, psid, who, messenger.first_reply(line, LEAD_OWNER_NAME, now, phone, catalog=bool(pages)),
                        "greeting", pages)
            _telegram(f"⚠️ Bot AI chưa trả lời được {who}: \"{last['summary']}\"\n"
                      f"Anh trả lời khách trong Business Suite nha:\n\n{link}")
    except Exception as e:
        print("fb ai reply failed:", type(e).__name__, e)


_fb_follow_busy = threading.Lock()


def _fb_follow_tick(now: datetime | None = None) -> None:
    """Rides /bot/sla every minute: customers who went quiet get their next follow-up
    (messenger_ai.due_follow_up). Inside Messenger's 24-hour window the bot sends it;
    past it, Hughie gets the draft on Telegram to send by hand from Business Suite."""
    if not (FB_BOT_REPLY and OPENROUTER_API_KEY and FB_PAGE_TOKEN) or not _fb_follow_busy.acquire(blocking=False):
        return
    try:
        now = now or datetime.now(timezone.utc)
        for lead in store.fb_quiet_leads(now - timedelta(days=3)):
            try:
                _fb_follow_one(lead["id"], lead["fb_psid"], lead["name"], now)
            except Exception as e:
                print("fb follow-up failed:", type(e).__name__, e)
    finally:
        _fb_follow_busy.release()


def _fb_follow_one(cid: int, psid: str, who: str, now: datetime) -> None:
    with _fb_lock:
        events = store.fb_events(cid, now - timedelta(days=7))
    newest = _fb_newest(events)
    if not newest[0] or newest[1]:
        return
    last = next(e for e in events if e["id"] == newest[0])
    last_in = datetime.fromisoformat(last["created_at"])
    sent = [e["payload"] for e in events if e["event_type"] == "fb_follow" and e["id"] > newest[0]]
    if any(p.get("via") == "skip" for p in sent):
        return
    if any(e["event_type"] == "fb_bot" and e["summary"] == "flag" and e["id"] > newest[0] for e in events):
        return  # the shop owes them Hughie's answer (a FLAG): no nudging meanwhile
    stage = messenger_ai.due_follow_up(last_in, max((p.get("stage", 0) for p in sent), default=0), now)
    if not stage:
        return
    topic = messenger.LINE_LABEL.get(last["payload"].get("line", ""), "")
    text, bad = messenger_ai.follow_up(OPENROUTER_API_KEY, events, stage, now, topic)
    with _fb_lock:
        if _fb_newest(store.fb_events(cid, now - timedelta(days=7))) != newest:
            return
        note = {"stage": stage, "text": text}
        if text == messenger_ai.SKIP or not text or bad:
            # SKIP (the model saw a "no", a booking, a seller) ends the follow-ups; a
            # failed or blocked one is just passed, so a broken call can't retry every minute.
            via = "skip" if text == messenger_ai.SKIP else "fail"
            store.add_lead_event(cid, "fb_follow", "bot", summary=f"hỏi thăm {stage}: {via}", payload={**note, "via": via, "why": bad})
        elif now - last_in < messenger_ai.WINDOW:
            ok = all([messenger.send_text(FB_PAGE_TOKEN, psid, b) for b in messenger_ai.bubbles(text)])
            store.add_lead_event(cid, "fb_follow", "bot", summary=f"hỏi thăm {stage}", payload={**note, "via": "messenger", "ok": ok})
        else:
            link = messenger.inbox_link(last["payload"].get("page", ""), psid)
            _telegram(f"⏰ {who} im {messenger_ai.LABELS[stage - 1]} rồi. Quá 24 giờ Meta không cho bot nhắn, "
                      f"nhắn tay trong Business Suite nha:\n\n{text}\n\n{link}")
            store.add_lead_event(cid, "fb_follow", "bot", summary=f"hỏi thăm {stage}: Telegram", payload={**note, "via": "telegram"})


# ---- Lead SLA & Copilot Routes -----------------------------------------------

@app.get("/leads", response_class=HTMLResponse)
def leads_dashboard(request: Request):
    if r := _guard(request):
        return r
    leads = store.list_open_leads()
    body = views.leads_page(leads, owner=LEAD_OWNER_NAME)
    return views.page("Hàng đợi Leads", body, active="/leads")


@app.post("/api/leads/{customer_id}/ack")
def api_lead_ack(customer_id: int, request: Request):
    if r := _guard(request):
        return r
    store.acknowledge_lead(customer_id=customer_id, actor="shop_owner")
    if "text/html" in request.headers.get("accept", ""):
        referer = request.headers.get("referer") or "/leads"
        return RedirectResponse(referer, status_code=303)
    return {"ok": True, "customer_id": customer_id}


@app.post("/api/leads/{customer_id}/called")
async def api_lead_called(customer_id: int, request: Request):
    if r := _guard(request):
        return r
    outcome = "answered"
    survey_booked = False
    note = ""
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            p = await request.json()
            outcome = str(p.get("outcome", "answered"))
            survey_booked = bool(p.get("survey_booked", False))
            note = str(p.get("note", ""))
        except Exception:
            pass
    elif "form" in content_type:
        form = await request.form()
        outcome = str(form.get("call_outcome") or form.get("outcome") or "answered")
        survey_booked = outcome == "survey_booked" or bool(form.get("survey_booked"))
        note = str(form.get("note") or "")
    else:
        try:
            p = await request.json()
            outcome = str(p.get("outcome", "answered"))
            survey_booked = bool(p.get("survey_booked", False))
            note = str(p.get("note", ""))
        except Exception:
            try:
                form = await request.form()
                outcome = str(form.get("call_outcome") or form.get("outcome") or "answered")
                survey_booked = outcome == "survey_booked" or bool(form.get("survey_booked"))
                note = str(form.get("note") or "")
            except Exception:
                pass

    store.mark_lead_called(
        customer_id=customer_id, actor="shop_owner",
        outcome=outcome, survey_booked=survey_booked,
    )
    if note:
        store.add_touch(customer_id, "goi", detail=f"Cuộc gọi ({outcome}): {note}")

    if "text/html" in request.headers.get("accept", ""):
        referer = request.headers.get("referer") or "/leads"
        return RedirectResponse(referer, status_code=303)
    return {"ok": True, "customer_id": customer_id}


@app.get("/api/leads/media/{event_id}")
def api_lead_media(event_id: int, request: Request):
    if r := _guard(request):
        return r
    ev = store.get_lead_event(event_id)
    if not ev or not ev.get("media_local_path"):
        raise HTTPException(status_code=404, detail="Media not found")
    path = Path(ev["media_local_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Media file missing on disk")
    mime = ev.get("media_mime") or "image/jpeg"
    return FileResponse(str(path), media_type=mime)


@app.post("/api/leads/{customer_id}/quote-drafts/{draft_id}/log-actual")
async def api_log_actual_quote(customer_id: int, draft_id: int, request: Request):
    if r := _guard(request):
        return r
    form = await request.form()
    actual_quoted_raw = form.get("actual_quoted_vnd", "")
    actual_quoted_vnd = int(re.sub(r"\D", "", str(actual_quoted_raw))) if actual_quoted_raw else 0
    edited_before_send = bool(form.get("edited_before_send"))
    discount_reason = str(form.get("discount_reason") or "unspecified")
    ba_notes = str(form.get("ba_notes") or "")

    store.log_actual_quote(
        draft_id=draft_id,
        actual_quoted_vnd=actual_quoted_vnd,
        edited_before_send=edited_before_send,
        discount_reason=discount_reason,
        ba_notes=ba_notes,
    )
    referer = request.headers.get("referer") or f"/khach/{customer_id}"
    return RedirectResponse(referer, status_code=303)


@app.get("/admin/calibration", response_class=HTMLResponse)
def calibration_dashboard(request: Request):
    if r := _guard(request):
        return r
    stats = store.get_calibration_stats()
    recent = store.list_calibrated_quotes(limit=50)
    body = views.calibration_dashboard_page(stats, recent)
    return views.page("Hiệu chuẩn bảng giá", body, active="/admin/calibration")


# ---- Hôm nay -------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def today_page(request: Request):
    if r := _guard(request):
        return r
    today = store.today_vn()
    body = views.today_page(
        chase=store.quotes_to_chase(today),
        installs=store.orders_install_due(today),
        upcoming=store.orders_install_upcoming(today),
        checkins=store.orders_checkin_due(today),
        expiring=store.orders_expiring(today),
        debts=store.debts_overdue(today),
        reminders=store.reminders_due(today),
        viec=store.viec_open(),
        reviews=store.orders_review_due(today),
        kh_debts=store.orders_debt_due(today),
        summary=store.open_quotes_summary(),
        debt_total=store.debt_outstanding_total(),
        bot_ready=bool(BOT_DM_URL and BOT_TOKEN),
        today=today,
    )
    return views.page("Hôm nay", body, active="/")


# ---- khách hàng ----------------------------------------------------------------
@app.get("/khach", response_class=HTMLResponse)
def customers(request: Request, q: str = "", loai: str = ""):
    if r := _guard(request):
        return r
    # Khách chính only: a web lead waits in Hàng đợi Leads until it buys (won
    # báo giá / đơn → promote_customer). Hughie, 25/11/2026: many web numbers
    # have no Zalo or are someone else's (pranks), and each became a card here.
    # Manual adds are stage='customer' (create_customer's default), so they
    # still land here.
    rows = store.with_money(store.list_customers(q=q, stage_filter="customer"))
    if loai in ("KH", "DL"):
        rows = [c for c in rows if c["type"] == loai]
    elif loai == "no":
        rows = [c for c in rows if c["con_no"] > 0]
    else:
        loai = ""
    open_uncalled = len([l for l in store.list_open_leads() if not l.get("called_at")])
    return views.page("Khách hàng", views.customers_page(rows, q, loai, open_uncalled_count=open_uncalled), active="/khach")


@app.get("/api/khach/tim")
def api_customer_search(request: Request, q: str = ""):
    """Type-ahead behind the intake wizard's step 1. The family types 3+ chars of
    a name or a phone and taps the existing card instead of retyping a đại lý
    they've already served forty times. Read-only, session-gated, capped at 8."""
    if not _authed(request):
        raise HTTPException(status_code=401)
    q = q.strip()
    if len(q) < 3:
        return {"hits": []}
    return {"hits": [
        {"id": c["id"], "name": c["name"], "phone": c["phone"] or "", "type": c["type"],
         "source": c["source"] or "khac", "address": c["address"] or "",
         "email": c["email"] or "", "zalo_phone": c["zalo_phone"] or ""}
        for c in store.list_customers(q=q)[:8]
    ]}


def _customer_for_intake(name: str, phone: str, type_: str, source: str, address: str,
                         note: str, zalo_phone: str, email: str,
                         customer_id: str = "") -> tuple[int, str]:
    """Resolve the customer a manual intake belongs to, reusing the existing card
    whenever it's the same person — either explicitly picked in the wizard
    (customer_id) or re-typed identically (same folded name + same phone).

    Returns (id, type) — the type is the STORED one on a reuse, because it picks
    the KH/ĐL price table server-side and a card on file outranks a radio button
    someone forgot to flip. New contact details are backfilled, never overwritten.
    """
    if source not in views.SOURCE_LABELS:  # blank "— Chọn —" or a tampered value
        source = "khac"
    existing = None
    if customer_id.strip().isdigit():
        existing = store.get_customer(int(customer_id))
    if not existing:
        existing = store.find_customer_by_name_phone(name, phone)
    if existing:
        store.backfill_customer_contact(existing["id"], address, email, zalo_phone, note)
        return existing["id"], existing["type"]
    cid = store.create_customer(name, phone, type_, source, address, note, zalo_phone, email=email)
    return cid, type_


@app.get("/khach/moi", response_class=HTMLResponse)
def customer_new_form(request: Request, next: str = ""):
    if r := _guard(request):
        return r
    return views.page("Thêm khách", views.customer_form_page(next_to=next), active="/khach", back="/khach")


@app.post("/khach/moi")
def customer_new(request: Request, name: str = Form(...), phone: str = Form(...),
                 type: str = Form("KH"), source: str = Form("khac"),
                 address: str = Form(""), note: str = Form(""),
                 zalo_phone: str = Form(""), email: str = Form(""), next: str = Form("")):
    if r := _guard(request):
        return r
    cid = _customer_for_intake(name, phone, type, source, address, note, zalo_phone, email)[0]
    if next == "bao-gia-moi":
        return RedirectResponse(f"/bao-gia/moi?khach={cid}", status_code=303)
    return RedirectResponse(f"/khach/{cid}", status_code=303)


# ---- tiếp nhận khách (3-step intake wizard: customer + doors + deposit) --------
# Declared BEFORE /khach/{customer_id} so "tiep-nhan" isn't parsed as an int id.
@app.get("/khach/tiep-nhan", response_class=HTMLResponse)
def intake_form(request: Request):
    if r := _guard(request):
        return r
    return views.page("Khách hàng mới", views.intake_wizard_page(store.today_vn()),
                      active="/khach", wrap_class="form")


@app.post("/khach/tiep-nhan")
def intake_submit(request: Request, name: str = Form(...), phone: str = Form(...),
                  type: str = Form("KH"), source: str = Form("khac"),
                  address: str = Form(""), note: str = Form(""), zalo_phone: str = Form(""),
                  email: str = Form(""), units: str = Form("[]"), accessories: str = Form(""),
                  deposit: str = Form(""), install_date: str = Form(""),
                  quote_note: str = Form(""), apply_vat: str = Form(""),
                  customer_id: str = Form("")):
    if r := _guard(request):
        return r
    cid, type = _customer_for_intake(name, phone, type, source, address, note,
                                     zalo_phone, email, customer_id)
    try:
        raw_units = json.loads(units) if units else []
    except (ValueError, TypeError):
        raw_units = []
    priced = []
    for u in raw_units if isinstance(raw_units, list) else []:
        if not isinstance(u, dict) or u.get("product") not in (*pricing.DOOR_CONFIG, "khac"):
            continue
        try:
            ngang, cao = int(u.get("ngang") or 0), int(u.get("cao") or 0)
        except (ValueError, TypeError):
            continue
        if not ngang or not cao:
            continue
        product = u["product"]
        cong_nghe = (u.get("cong_nghe") or "").strip()
        if product == "khac":  # free-form item: its name rides in cong_nghe (no catalog fields)
            cong_nghe = (u.get("ten") or "").strip()[:120]
        mau = (u.get("mau") or "").strip()
        manual_on = bool(u.get("manual"))
        # Số lượng cửa giống hệt nhau on this block. Clamped, not rejected: the
        # wizard is one big JSON blob, and a junk qty shouldn't 400 the whole
        # intake and lose everything the family just typed.
        try:
            so_luong = min(_MAX_SO_LUONG, max(1, int(u.get("so_luong") or 1)))
        except (ValueError, TypeError):
            so_luong = 1
        table_price = pricing.get_price(product, cong_nghe, mau, type)
        tay = _parse_vnd(str(u.get("thanh_tien_tay") or "")) or 0
        if tay and (manual_on or table_price is None):  # thành tiền 1 bộ typed by hand
            thanh_tien, is_manual = tay, pricing.MANUAL_TOTAL
        elif table_price is not None and not manual_on:
            per_sqm, flat = pricing.get_surcharges(product, cong_nghe, pricing.area_m2(ngang, cao))
            thanh_tien, is_manual = pricing.line_total(table_price, ngang, cao, per_sqm, flat), False
        else:
            dongia = _parse_vnd(u.get("gia_manual", "")) or 0
            thanh_tien, is_manual = pricing.manual_line_total(dongia, ngang, cao), True
        if not thanh_tien:
            continue  # no table match and no manual price — skip junk
        # This cửa's phụ kiện rows ({ten, sl, gia} — same rules as the item form).
        pk = u.get("phu_kien") if isinstance(u.get("phu_kien"), list) else []
        pk = [x for x in pk if isinstance(x, dict)]
        phu_kien = _phu_kien_from_lists([x.get("ten") or "" for x in pk],
                                        [x.get("sl") or 1 for x in pk],
                                        ["" if x.get("gia") is None else str(x["gia"])
                                         for x in pk])
        priced.append((product, cong_nghe, mau, (u.get("mau_sac") or "").strip(),
                       (u.get("ghi_chu") or "").strip(), ngang, cao,
                       thanh_tien * so_luong, is_manual, so_luong, phu_kien,
                       str(u.get("khoa") or ""), str(u.get("ray_mang") or "")))
    # Anything the family typed on step 3 is a real báo giá, even with no cửa —
    # a job with only chi phí khác (công tháo lắp, thay lá, vận chuyển) is
    # ordinary work. Gating solely on `priced` silently dropped those lines,
    # đặt cọc, ngày lắp and ghi chú, leaving a bare customer and no order.
    deposit_vnd = _parse_vnd(deposit)
    has_header_data = bool(accessories.strip() or deposit_vnd or install_date.strip()
                           or quote_note.strip())
    if priced or has_header_data:
        qid = store.create_quote_header(cid, accessories, deposit_vnd, install_date, quote_note,
                                        apply_vat=apply_vat == "1")
        for (product, cong_nghe, mau, mau_sac, ghi_chu, ngang, cao,
             thanh_tien, is_manual, so_luong, phu_kien, khoa, ray_mang) in priced:
            store.add_quote_item(qid, product, cong_nghe, mau, ngang, cao,
                                 thanh_tien, is_manual, mau_sac, ghi_chu, so_luong,
                                 phu_kien=phu_kien, khoa=khoa, ray_mang=ray_mang)
        return RedirectResponse(f"/bao-gia/{qid}", status_code=303)
    return RedirectResponse(f"/khach/{cid}", status_code=303)


@app.get("/khach/{customer_id}", response_class=HTMLResponse)
def customer_detail(request: Request, customer_id: int):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c:
        raise HTTPException(status_code=404)
    quotes = store.quotes_for_customer(customer_id)
    for q in quotes:  # attach bộ cửa line items so the detail page can show them
        q["items"] = store.quote_items_for(q["id"])
    body = views.customer_detail_page(
        c,
        quotes=quotes,
        orders=store.with_dl_share(store.orders_for_customer(customer_id)),
        reminders=store.reminders_for_customer(customer_id),
        balance=store.dealer_balance(customer_id) if c["type"] == "DL" else 0,
        today=store.today_vn(),
        touches=store.list_touches(customer_id),
        phone_dups=store.customers_sharing_phone(customer_id),
        copilot_draft=store.get_latest_quote_draft(customer_id),
    )
    return views.page(c["name"], body, active="/khach", back="/khach")


@app.get("/khach/{customer_id}/sua", response_class=HTMLResponse)
def customer_edit_form(request: Request, customer_id: int, next: str = ""):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c:
        raise HTTPException(status_code=404)
    return views.page("Sửa thông tin", views.customer_form_page(c, next_to=next), active="/khach",
                      back=f"/khach/{customer_id}")


@app.post("/khach/{customer_id}/sua")
def customer_edit(request: Request, customer_id: int, name: str = Form(...),
                  phone: str = Form(...), type: str = Form("KH"), source: str = Form("khac"),
                  address: str = Form(""), note: str = Form(""), zalo_phone: str = Form(""),
                  email: str = Form(""), next: str = Form("")):
    if r := _guard(request):
        return r
    store.update_customer(customer_id, name, phone, type, source, address, note, zalo_phone, email)
    return RedirectResponse(_safe_next(next, f"/khach/{customer_id}"), status_code=303)


@app.post("/khach/{customer_id}/xoa")
def customer_delete(request: Request, customer_id: int, next: str = Form("")):
    if r := _guard(request):
        return r
    if not store.get_customer(customer_id):
        raise HTTPException(status_code=404)
    store.delete_customer(customer_id)
    return RedirectResponse(_safe_next(next, "/khach"), status_code=303)


@app.post("/khach/{customer_id}/cham-soc")
def customer_add_touch(request: Request, customer_id: int, note: str = Form(...)):
    if r := _guard(request):
        return r
    if not store.get_customer(customer_id):
        raise HTTPException(status_code=404)
    if note.strip():
        store.add_touch(customer_id, "ghi_chu", note)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


@app.post("/khach/{customer_id}/goi")
def customer_log_call(request: Request, customer_id: int):
    """Beacon target: tapping Gọi dials (tel:) and fires this to log a 'goi'
    touch. JS-off falls back to just dialing — the call simply isn't logged."""
    if r := _guard(request):
        return r
    if not store.get_customer(customer_id):
        raise HTTPException(status_code=404)
    store.add_touch(customer_id, "goi")
    return Response(status_code=204)


@app.post("/khach/{customer_id}/nhac")
def reminder_add(request: Request, customer_id: int,
                 due_date: str = Form(...), note: str = Form(...)):
    if r := _guard(request):
        return r
    store.create_reminder(customer_id, due_date, note)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


@app.post("/nhac/{reminder_id}/xong")
def reminder_done(request: Request, reminder_id: int, next: str = Form("/")):
    if r := _guard(request):
        return r
    store.mark_reminder_done(reminder_id)
    return RedirectResponse(_safe_next(next, "/"), status_code=303)


def _iso_date(d: str) -> bool:
    """Canonical YYYY-MM-DD only: Hôm nay parses ngày and compares it as text."""
    try:
        return date.fromisoformat(d).isoformat() == d
    except ValueError:
        return False


def _viec_when(due_date: str, due_time: str) -> str:
    """A việc's giờ as 'HH:MM', or 400 (the ngày must pass _iso_date)."""
    due_time = due_time.strip()[:5]  # a browser may send HH:MM:SS
    if not (_iso_date(due_date) and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", due_time)):
        raise HTTPException(status_code=400, detail="Ngày hoặc giờ hẹn không hợp lệ")
    return due_time


@app.post("/viec")
def viec_add(request: Request, name: str = Form(""), phone: str = Form(""),
             address: str = Form(""), viec: str = Form(""),
             due_date: str = Form(""), due_time: str = Form("")):
    """Hôm nay's "+ Thêm việc": a khách calls about a cửa kẹt / remote / motor —
    who, where, what and what time in one form. Same khách matching as Thêm
    khách (name + phone; missing contact backfilled, never overwritten), so the
    typed address rides on the việc itself (reminders.dia_chi)."""
    if r := _guard(request):
        return r
    due_time = _viec_when(due_date, due_time)
    if not (name.strip() and store.normalize_phone(phone) and viec.strip()):
        raise HTTPException(status_code=400, detail="Thiếu tên, SĐT hoặc việc")
    cid = _customer_for_intake(name, phone, "KH", "khac", address, "", "", "")[0]
    store.create_reminder(cid, due_date, viec, due_time=due_time, dia_chi=address)
    return RedirectResponse("/", status_code=303)


@app.get("/viec/{viec_id}", response_class=HTMLResponse)
def viec_detail(request: Request, viec_id: int):
    if r := _guard(request):
        return r
    v = store.get_viec(viec_id)
    if not v:
        raise HTTPException(status_code=404)
    o = store.get_order(v["order_id"]) if v["order_id"] else None
    items = store.order_items_for(o["id"]) if o else []
    return views.page("Sửa việc", views.viec_detail_page(v, o, items), active="/", wrap_class="form",
                      back="/")


@app.post("/viec/{viec_id}")
def viec_edit(request: Request, viec_id: int, viec: str = Form(""), address: str = Form(""),
              due_date: str = Form(""), due_time: str = Form("")):
    """Sửa a booked việc: đổi ngày giờ (thợ hẹn lại), địa chỉ, nội dung. The khách's
    own tên / SĐT are edited on the khách form, which comes back here (next=)."""
    if r := _guard(request):
        return r
    due_time = _viec_when(due_date, due_time)
    if not viec.strip():
        raise HTTPException(status_code=400, detail="Thiếu việc")
    if not store.update_viec(viec_id, viec, due_date, due_time, address):
        raise HTTPException(status_code=404)
    return RedirectResponse("/", status_code=303)


@app.post("/viec/{viec_id}/tinh-tien")
def viec_charge(request: Request, viec_id: int):
    """Tính tiền: open the việc's đơn hàng (made on the first tap) to add what the
    visit sold or charged — remote, motor, phụ kiện, công — and take payment."""
    if r := _guard(request):
        return r
    oid = store.viec_order(viec_id)
    if not oid:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/don-hang/{oid}", status_code=303)


# ---- nhập danh bạ (bulk import) --------------------------------------------------
def _parse_import(raw: str) -> list:
    """Each line: 'Tên, SĐT, KH|ĐL, địa chỉ?' -> preview dicts (ok/dup/bad)."""
    seen_phones = set()
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        row = {"line": line, "name": "", "phone": "", "type": "KH", "address": "",
               "status": "bad", "why": ""}
        if len(parts) < 2 or not parts[0]:
            row["why"] = "Thiếu tên hoặc SĐT"
            out.append(row)
            continue
        row["name"] = parts[0]
        row["phone"] = store.normalize_phone(parts[1])
        if not row["phone"]:
            row["why"] = "SĐT không hợp lệ"
            out.append(row)
            continue
        if len(parts) >= 3:
            t = store.strip_diacritics(parts[2]).upper()
            row["type"] = "DL" if t in ("DL", "ĐL", "DAI LY", "DAILY") else "KH"
        if len(parts) >= 4:
            row["address"] = ", ".join(parts[3:])
        if row["phone"] in seen_phones or store.find_customer_by_phone(row["phone"]):
            row["status"], row["why"] = "dup", "Trùng SĐT — bỏ qua"
        else:
            row["status"], row["why"] = "ok", "Sẽ thêm"
            seen_phones.add(row["phone"])
        out.append(row)
    return out


@app.get("/nhap", response_class=HTMLResponse)
def import_form(request: Request):
    if r := _guard(request):
        return r
    return views.page("Nhập danh bạ", views.import_page(), active="/khach", back="/khach")


@app.post("/nhap", response_class=HTMLResponse)
def import_submit(request: Request, action: str = Form("preview"), raw: str = Form("")):
    if r := _guard(request):
        return r
    preview = _parse_import(raw)
    if action != "confirm":
        return views.page("Nhập danh bạ", views.import_page(preview, raw), active="/khach", back="/khach")
    n = 0
    for p in preview:
        if p["status"] == "ok":
            store.create_customer(p["name"], p["phone"], p["type"], "khac", p["address"])
            n += 1
    return RedirectResponse(f"/khach?q=&loai=", status_code=303)


# ---- khách cũ (nhập từ sổ giấy) --------------------------------------------------
# Information only, no money. A finished job from the sổ goes in as a customer +
# one order with value_vnd=None, which keeps it out of every money surface:
# create_order() skips the generic invoice line when there's no value, and
# daily_report/monthly_report key off order_payments, debt_entries and quotes —
# none of which this path writes. stage='dang_lap' (đã lắp/đã giao) so a 2015 job
# never appears on the Tiến độ board as work waiting to be produced.
@app.get("/khach-cu", response_class=HTMLResponse)
def past_customer_form(request: Request, ngay: str = "", luu: str = "", id: int = 0):
    if r := _guard(request):
        return r
    body = views.past_customer_page(store.today_vn(), ngay=ngay, saved=luu,
                                    saved_id=id, total=store.count_past_orders())
    return views.page("Nhập khách cũ", body, active="/khach", wrap_class="form", back="/khach")


@app.post("/khach-cu")
def past_customer_add(request: Request, name: str = Form(...), phone: str = Form(""),
                      type: str = Form("KH"), address: str = Form(""),
                      product: str = Form("khac"), install_date: str = Form(""),
                      description: str = Form(""), note: str = Form("")):
    if r := _guard(request):
        return r
    name = name.strip()
    if not name:
        return RedirectResponse("/khach-cu", status_code=303)
    if product not in ("nhom_kinh", "cua_cuon", "cua_keo", "khac"):
        product = "khac"
    type = "DL" if type == "DL" else "KH"
    # Same-phone rows are the same person buying again — that repeat signal is
    # half the reason for typing the books in, so attach the job instead of
    # creating a second customer. No phone means no reliable key (two "Anh Hùng"
    # are two people), so those always create a new row.
    existing = store.find_customer_by_phone(phone)  # normalizes + returns None on blank
    cid = existing["id"] if existing else 0
    if not cid:
        cid = store.create_customer(name, phone, type, "khac", address, note)
    store.create_order(cid, product, description, value_vnd=None,
                       install_date=install_date, note=note, apply_vat=False,
                       stage="dang_lap")
    return RedirectResponse(
        f"/khach-cu?ngay={quote_plus(install_date)}&luu={quote_plus(name)}&id={cid}",
        status_code=303)


# ---- báo giá ---------------------------------------------------------------------
@app.get("/bao-gia", response_class=HTMLResponse)
def quotes(request: Request):
    if r := _guard(request):
        return r
    body = views.quotes_page(store.list_quotes("all"), store.quotes_archived(), store.open_quotes_summary())
    return views.page("Báo giá", body, active="/bao-gia")


@app.get("/bao-gia/moi", response_class=HTMLResponse)
def quote_new_form(request: Request, khach: int = 0, q: str = ""):
    if r := _guard(request):
        return r
    if not khach:
        rows = store.list_customers(q=q)
        return views.page("Thêm báo giá",
                          views.pick_customer_page(rows, q, "/bao-gia/moi", "Báo giá cho khách nào?"),
                          active="/bao-gia", back="/bao-gia")
    c = store.get_customer(khach)
    if not c:
        raise HTTPException(status_code=404)
    return views.page("Thêm báo giá", views.quote_form_page(c, store.today_vn()), active="/bao-gia",
                      back="/bao-gia")


@app.post("/bao-gia/moi")
def quote_new(request: Request, customer_id: int = Form(...), product: str = Form(...),
              value_vnd: str = Form(""), description: str = Form(""), sent_date: str = Form("")):
    if r := _guard(request):
        return r
    store.create_quote(customer_id, product, description, _parse_vnd(value_vnd), sent_date)
    return RedirectResponse("/bao-gia", status_code=303)


@app.post("/bao-gia/{quote_id}/da-nhan")
def quote_contacted(request: Request, quote_id: int, next: str = Form("/bao-gia")):
    if r := _guard(request):
        return r
    store.mark_quote_contacted(quote_id)
    return RedirectResponse(_safe_next(next, "/bao-gia"), status_code=303)


@app.post("/bao-gia/{quote_id}/trang-thai")
def quote_status(request: Request, quote_id: int,
                 trang_thai: str = Form(...), ly_do: str = Form("")):
    if r := _guard(request):
        return r
    if trang_thai == "won":
        # An empty báo giá (no hạng mục and no legacy lump value) would chốt into
        # a 0đ zombie order sitting in Tiến độ — block it. quote_finish guards the
        # "Xong" button the same way; this covers the kanban/Chốt path too.
        q = store.get_quote(quote_id)
        if not q:
            raise HTTPException(status_code=404)
        if q.get("order_id"):
            # Already chốt — a double-tap on a slow connection re-hit this
            # endpoint. create_order_from_quote would just hand back the same
            # order id, but pinging the group again on that id would double-notify
            # the xưởng for one chốt. Redirect without reprocessing.
            return RedirectResponse("/bao-gia", status_code=303)
        if not store.quote_items_for(quote_id) and not q.get("value_vnd"):
            raise HTTPException(status_code=400,
                                detail="Báo giá chưa có hạng mục — thêm hạng mục trước khi chốt")
        store.set_quote_status(quote_id, "won")
        # Chốt → tự tạo đơn sản xuất (vào tab Đơn hàng) và báo nhóm Zalo tự động
        # qua bot. Ở lại danh sách báo giá — thẻ tự chuyển Đã gửi → Chốt, không
        # nhảy vào chi tiết đơn.
        oid = store.create_order_from_quote(quote_id)
        if oid:
            _new_order_ping(oid)
        return RedirectResponse("/bao-gia", status_code=303)
    if trang_thai in ("lost", "sent", "chasing"):
        # A báo giá with a đơn hàng is chốt for good. Dragging it back to Đã gửi
        # re-armed the chase nudges on a deal already in production (BG-0041
        # got 5 false nudges, then was marked Mất with its đơn still live).
        # Re-opening means deleting the đơn first (delete_order drops it to Mất).
        q = store.get_quote(quote_id)
        if q and q.get("order_id"):
            raise HTTPException(status_code=400, detail="Xóa đơn hàng trước nếu muốn mở lại")
    if trang_thai == "lost":
        store.set_quote_status(quote_id, "lost", ly_do)
        return RedirectResponse("/bao-gia", status_code=303)
    if trang_thai in ("sent", "chasing"):
        # Kanban drag between open columns, or pulling a card back out of Mất
        # (re-opening clears lost_reason).
        store.set_quote_status(quote_id, trang_thai)
        return RedirectResponse("/bao-gia", status_code=303)
    raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")


@app.post("/bao-gia/{quote_id}/xoa")
def quote_delete(request: Request, quote_id: int):
    """Xóa báo giá — only from Mất, and only when no đơn hàng hangs off it."""
    if r := _guard(request):
        return r
    if not store.delete_quote(quote_id):
        raise HTTPException(status_code=400, detail="Chỉ xóa được báo giá đã Mất và chưa có đơn hàng")
    return RedirectResponse("/bao-gia", status_code=303)


# ---- báo giá nhiều hạng mục (calculator-backed multi-item quotes) -----------------
# Phụ kiện belong to each cửa (the item forms' pk_* rows, quote_items.phu_kien);
# quotes.accessories keeps only the báo giá's chi phí khác — lines that belong
# to no cửa (vận chuyển, công tháo lắp, a repair with no new cửa).

def _phu_kien_from_lists(names: list, qtys: list, prices: list) -> list[dict]:
    """A cửa's phụ kiện from the parallel pk_ten / pk_sl / pk_gia fields (one
    set per row). A row with no tên is skipped, and so is one with no giá: the
    form requires a price (0 = đã bao gồm), so a forgotten price must never
    print as "Đã bao gồm" on the khách's báo giá."""
    out = []
    for n, ten in enumerate(names or []):
        gia = prices[n] if n < len(prices) else ""
        if not str(ten).strip() or _parse_vnd(str(gia)) is None:
            continue
        out.append({"ten": ten, "sl": qtys[n] if n < len(qtys) else 1, "gia": _parse_vnd(str(gia))})
    return pricing.clean_phu_kien(out)


def _encode_extras(raw: str) -> list[str]:
    """Free-form 'chi phí khác' textarea → accessories segments. Each non-empty
    line is 'Tên - <số tiền>' or 'Tên x<qty> - <số tiền>' (dots/spaces in the
    amount are ignored) and is encoded as '<tên> x<qty> =<amount>' so pricing
    prices it and it survives a re-save. The name is stripped of the ', ' /
    ' x<digit>' / ' =' delimiters the accessories string relies on."""
    out = []
    for line in (raw or "").splitlines():
        m = re.match(r"^\s*(.+?)(?:\s+x(\d+))?[\s:–-]+([\d.,]+)\s*$", line)
        if not m:
            continue
        name = re.sub(r",|\sx(?=\d)|\s=", " ", m.group(1)).strip()
        qty = int(m.group(2)) if m.group(2) else 1
        amount = int(re.sub(r"\D", "", m.group(3)) or 0)
        if name and amount:
            out.append(f"{name} x{qty} ={amount}")
    return out


def _accessories_from_form(form) -> str:
    """quotes.accessories from the chi phí khác textarea ('<name> x<qty> =<amount>'
    per line). The card prefills every line the báo giá already prices — an old
    quote's catalog motors included, at their price — so a save never drops one."""
    return ", ".join(_encode_extras(form.get("extras", "")))


@app.get("/bao-gia/nhieu-hang-muc", response_class=HTMLResponse)
def quote_multi_new_form(request: Request, khach: int = 0, q: str = ""):
    if r := _guard(request):
        return r
    if not khach:
        rows = store.list_customers(q=q)
        return views.page("Báo giá nhiều hạng mục",
                          views.pick_customer_page(rows, q, "/bao-gia/nhieu-hang-muc",
                                                   "Báo giá cho khách nào?", mode="multi"),
                          active="/bao-gia", back="/bao-gia")
    c = store.get_customer(khach)
    if not c:
        raise HTTPException(status_code=404)
    return views.page("Thông tin chung", views.quote_header_form_page(c, store.today_vn()), active="/bao-gia",
                      back="/bao-gia")


@app.post("/bao-gia/nhieu-hang-muc")
async def quote_multi_new(request: Request, customer_id: int = Form(...),
                          deposit: str = Form(""), install_date: str = Form(""), note: str = Form("")):
    if r := _guard(request):
        return r
    form = await request.form()
    accessories = _accessories_from_form(form)
    quote_id = store.create_quote_header(customer_id, accessories, _parse_vnd(deposit),
                                         install_date, note,
                                         apply_vat=form.get("apply_vat") == "1")
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.get("/bao-gia/{quote_id}/hang-muc/moi", response_class=HTMLResponse)
def quote_item_new_form(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    if q.get("order_id"):  # locked (đã chốt) — bounce back to the read-only build page
        return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)
    return views.page("Thêm hạng mục", views.quote_item_form_page(q), active="/bao-gia",
                      back=f"/bao-gia/{quote_id}")


def _price_quote_item(loai_cua: str, cong_nghe: str, mau: str, ngang_mm: int, cao_mm: int,
                      customer_type: str, gia_thu_cong: str, manual_override: bool = False,
                      so_luong: int = 1, thanh_tien_tay: str = "") -> tuple:
    """Table price if one matches, else the submitted manual đơn giá (đ/m² × area).
    Server always owns the price when the table has an authoritative answer — same
    principle as product/qr-menu/app.py's api_order re-pricing. ``manual_override``
    forces the manual đơn giá even when the catalog has a price (giá đặc biệt for
    old customers). Shared by add and edit so both paths price identically.

    Returns the LINE total: one door's price × so_luong. The ×N multiply lives
    here so every caller (báo giá, đơn hàng, add and edit) gets it identically,
    and the "no price at all" 400 still fires on the per-door figure.

    ``thanh_tien_tay`` = what one bộ costs, typed by hand (a nhôm kính too
    small to be worth its m² price is charged as 1 m²). It counts only where
    the đơn giá tay box shows — Giá đặc biệt ticked, or no bảng giá — and then
    beats the đ/m² maths (is_manual_price = pricing.MANUAL_TOTAL)."""
    price = pricing.get_price(loai_cua, cong_nghe, mau, customer_type)
    tay = _parse_vnd(thanh_tien_tay) or 0
    if tay and (manual_override or price is None):
        return tay * so_luong, pricing.MANUAL_TOTAL
    if price is not None and not manual_override:
        per_sqm, flat = pricing.get_surcharges(loai_cua, cong_nghe, pricing.area_m2(ngang_mm, cao_mm))
        return pricing.line_total(price, ngang_mm, cao_mm, per_sqm, flat) * so_luong, False
    thanh_tien = pricing.manual_line_total(_parse_vnd(gia_thu_cong) or 0, ngang_mm, cao_mm)
    if not thanh_tien:
        raise HTTPException(status_code=400, detail="Không có bảng giá cho lựa chọn này — cần nhập giá tay")
    return thanh_tien * so_luong, True


@app.post("/bao-gia/{quote_id}/hang-muc/moi")
def quote_item_new(request: Request, quote_id: int, loai_cua: str = Form(...),
                   cong_nghe: str = Form(""), mau: str = Form(""),
                   ngang: str = Form(...), cao: str = Form(...),
                   gia_thu_cong: str = Form(""), ghi_chu: str = Form(""),
                   manual: str = Form(""), so_luong: str = Form("1"),
                   pk_ten: list[str] = Form([]), pk_sl: list[str] = Form([]),
                   pk_gia: list[str] = Form([]), khoa: str = Form(""), thanh_tien_tay: str = Form(""),
                   mau_sac: str = Form(""), ray_mang: str | None = Form(None)):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    ngang_mm, cao_mm = _parse_dim(ngang, cao)
    sl = _parse_qty(so_luong)
    thanh_tien, is_manual = _price_quote_item(loai_cua, cong_nghe, mau, ngang_mm, cao_mm,
                                              q["customer_type"], gia_thu_cong, bool(manual), sl,
                                              thanh_tien_tay)
    store.add_quote_item(quote_id, loai_cua, cong_nghe, mau, ngang_mm, cao_mm, thanh_tien, is_manual,
                         mau_sac=mau_sac.strip(), ghi_chu=ghi_chu, so_luong=sl,
                         phu_kien=_phu_kien_from_lists(pk_ten, pk_sl, pk_gia), khoa=khoa, ray_mang=ray_mang)
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.get("/bao-gia/{quote_id}/hang-muc/{item_id}/sua", response_class=HTMLResponse)
def quote_item_edit_form(request: Request, quote_id: int, item_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    item = store.get_quote_item(item_id)
    if not q or not item or item["quote_id"] != quote_id:
        raise HTTPException(status_code=404)
    if q.get("order_id"):  # locked (đã chốt) — bounce back to the read-only build page
        return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)
    return views.page("Sửa hạng mục", views.quote_item_form_page(q, item), active="/bao-gia",
                      back=f"/bao-gia/{quote_id}")


@app.post("/bao-gia/{quote_id}/hang-muc/{item_id}/sua")
def quote_item_edit(request: Request, quote_id: int, item_id: int, loai_cua: str = Form(...),
                    cong_nghe: str = Form(""), mau: str = Form(""),
                    ngang: str = Form(...), cao: str = Form(...),
                    gia_thu_cong: str = Form(""), ghi_chu: str = Form(""),
                    manual: str = Form(""), so_luong: str = Form("1"),
                    pk_ten: list[str] = Form([]), pk_sl: list[str] = Form([]),
                    pk_gia: list[str] = Form([]), khoa: str = Form(""), thanh_tien_tay: str = Form(""),
                    mau_sac: str = Form(""), ray_mang: str | None = Form(None)):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    item = store.get_quote_item(item_id)
    if not q or not item or item["quote_id"] != quote_id:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    ngang_mm, cao_mm = _parse_dim(ngang, cao)
    sl = _parse_qty(so_luong)
    thanh_tien, is_manual = _price_quote_item(loai_cua, cong_nghe, mau, ngang_mm, cao_mm,
                                              q["customer_type"], gia_thu_cong, bool(manual), sl,
                                              thanh_tien_tay)
    store.update_quote_item(item_id, loai_cua, cong_nghe, mau, ngang_mm, cao_mm, thanh_tien, is_manual,
                            mau_sac=mau_sac.strip(), ghi_chu=ghi_chu, so_luong=sl,
                            phu_kien=_phu_kien_from_lists(pk_ten, pk_sl, pk_gia), khoa=khoa, ray_mang=ray_mang)
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/hang-muc/{item_id}/xoa")
def quote_item_delete(request: Request, quote_id: int, item_id: int):
    if r := _guard(request):
        return r
    _reject_if_ordered(store.get_quote(quote_id))
    store.delete_quote_item(item_id)
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/hoan-tat")
def quote_finish(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    # Phụ kiện / chi phí khác alone is a báo giá, as on Xuất (quote_export).
    if not store.quote_items_for(quote_id) and not q.get("accessories"):
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào")
    return RedirectResponse("/bao-gia", status_code=303)


@app.post("/bao-gia/{quote_id}/dat-coc")
def quote_set_deposit(request: Request, quote_id: int, deposit: str = Form("")):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    store.set_quote_deposit(quote_id, _parse_vnd(deposit))
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/vat")
def quote_set_vat(request: Request, quote_id: int, apply_vat: str = Form("")):
    """Có/không xuất VAT. Unticked checkboxes aren't submitted, so an empty
    apply_vat means "không VAT" — same convention as the phụ kiện checkboxes."""
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)  # đã chốt -> đổi trên đơn hàng (/don-hang/{id}/vat)
    store.set_quote_vat(quote_id, apply_vat == "1")
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/lam-tron")
def quote_set_lam_tron(request: Request, quote_id: int, lam_tron: str = Form(""),
                       lam_tron_tay: str = Form("")):
    """Làm tròn tổng tiền lên/xuống ('' = không) or to a tổng typed by hand.
    Đã chốt → on the đơn hàng."""
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    store.set_quote_lam_tron(quote_id, _lam_tron_tay(
        lam_tron_tay, q.get("value_vnd") or 0, bool(q.get("apply_vat", 1)), lam_tron))
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/ghi-chu")
def quote_set_notes(request: Request, quote_id: int, install_date: str = Form(""), note: str = Form("")):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    store.update_quote_notes(quote_id, install_date, note)
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.post("/bao-gia/{quote_id}/phu-kien")
async def quote_set_accessories(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    _reject_if_ordered(q)
    form = await request.form()
    store.update_quote_accessories(quote_id, _accessories_from_form(form))
    return RedirectResponse(f"/bao-gia/{quote_id}", status_code=303)


@app.get("/bao-gia/{quote_id}/xuat")
def quote_export(request: Request, quote_id: int):
    """Download the báo giá as an .xlsx laid out like the family's Google-Sheet
    quote (door lines → phụ kiện → Tổng cộng / VAT 10% / Tổng tiền)."""
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    items = store.quote_items_for(quote_id)
    # Phụ kiện count as hạng mục — a job that's only khóa/bình tích điện/chi phí
    # khác still needs a báo giá to send the customer. Block only a truly empty one.
    if not items and not q.get("accessories"):
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào để xuất")
    customer = store.get_customer(q["customer_id"])
    qr = request.query_params.get("qr") == "1"
    paid, payments = _quote_paid(q)
    data, filename = baogia.build_baogia_xlsx(q, customer, items, COMPANY, qr=qr,
                                              paid=paid, payments=payments)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/bao-gia/{quote_id}/pdf", response_class=HTMLResponse)
def quote_pdf(request: Request, quote_id: int):
    """Xuất Báo Giá (PDF): the báo giá on screen with Tải PDF under it, or with
    ?pdf=1 the PDF itself — the biên nhận's way, so a phone shares the PDF
    (app.js data-share-pdf) instead of a straight download it can't handle."""
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    lines = _quote_lines(q, store.quote_items_for(quote_id))
    if not lines:
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào để xuất")
    so = store.bao_gia_so(quote_id, q.get("sent_date"))
    customer = store.get_customer(q["customer_id"]) or {}
    paid, payments = _quote_paid(q)
    body = views.bao_gia_page(q, customer, lines, COMPANY, so, store.today_vn(),
                              qr=request.query_params.get("qr") == "1",
                              paid=paid, payments=payments)
    # "BAO GIA": this báo giá's biên nhận PDF is already '<KHÁCH> - <số>.pdf'.
    return _doc_response(request, f"Báo giá {so}", body,
                         q.get("customer_name") or customer.get("name") or "", f"BAO GIA {so}")


@app.get("/bao-gia/{quote_id}", response_class=HTMLResponse)
def quote_build(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    body = views.quote_build_page(q, store.quote_items_for(quote_id))
    # Just the số: "← Báo giá" already sits beside it, and the full title cut the số off on a phone.
    return views.page(store.bao_gia_so(quote_id, q.get('sent_date')), body, active="/bao-gia",
                      back="/bao-gia")


# ---- đơn hàng ---------------------------------------------------------------------
# Orders are only ever created by chốt-ing a báo giá (store.create_order_from_quote,
# triggered from /bao-gia/{id}/trang-thai) — there is no manual "+ Đơn hàng" path.
@app.get("/don-hang", response_class=HTMLResponse)
def orders(request: Request, loai: str = "", ngay: str = "", q: str = ""):
    if r := _guard(request):
        return r
    if loai not in ("cua_cuon", "cua_keo", "nhom_kinh", "khac"):
        loai = ""
    day = ngay if _valid_day(ngay) else ""
    body = views.orders_page(_tim(store.with_dl_share(store.orders_active()), q),
                             _tim(store.with_dl_share(store.orders_completed()), q),
                             store.today_vn(), loai=loai, ngay=day, q=q)
    return views.page("Đơn hàng", body, active="/don-hang")


@app.post("/don-hang/{order_id}/xoa")
def order_delete(request: Request, order_id: int):
    """Xóa đơn hàng: purges hạng mục/thanh toán/sửa chữa and marks the
    originating báo giá 'Mất' (out of the active pipeline; drag back to re-open).
    Customer lịch sử chăm sóc (touches) is kept — see store.delete_order."""
    if r := _guard(request):
        return r
    if not store.delete_order(order_id):
        raise HTTPException(status_code=404)
    return RedirectResponse("/don-hang", status_code=303)


@app.get("/don-hang/{order_id}", response_class=HTMLResponse)
def order_detail(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    # Hạng mục live on the order itself (snapshotted from the báo giá on chốt);
    # quote items are only a fallback for orders that predate the backfill.
    items = store.order_items_for(order_id)
    if not items and o.get("quote_id"):
        items = store.quote_items_for(o["quote_id"])
    # A đại lý's money lives in its sổ nợ: the lines that name this đơn, what the
    # whole sổ still owes, and this đơn's share of it (doc_paid, as on the biên nhận).
    so_no = None
    if o["customer_type"] == "DL":
        so_no = {"lines": [e for e in store.ledger_for_dealer(o["customer_id"])
                           if e["order_id"] == order_id],
                 "balance": store.dealer_balance(o["customer_id"]), "paid": store.doc_paid(o)}
    bot_le = sorted(store.lam_tron_du(o)) if o["customer_type"] == "KH" else []
    body = views.order_detail_page(o, store.service_calls_for_order(order_id), store.today_vn(),
                                   items=items, payments=store.order_payments_for(order_id),
                                   so_no=so_no, bot_le=bot_le)
    return views.page(f"Đơn hàng #{order_id}", body, active="/don-hang", back="/don-hang")


@app.post("/don-hang/{order_id}/gap")
def order_toggle_urgent(request: Request, order_id: int, urgent: str = Form("1")):
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    store.set_order_urgent(order_id, urgent == "1")
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/giai-doan")
def order_set_stage(request: Request, order_id: int, stage: str = Form(...),
                    next: str = Form("")):
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    try:
        store.set_order_stage(order_id, stage)
    except ValueError:
        raise HTTPException(status_code=400, detail="Giai đoạn không hợp lệ")
    return RedirectResponse(_safe_next(next, f"/don-hang/{order_id}"), status_code=303)


@app.post("/don-hang/{order_id}/ngay-lap")
def order_set_install(request: Request, order_id: int, install_date: str = Form(...)):
    """Sửa ngày lắp/giao: khách hẹn lại, so the đơn moves to that day on Hôm nay."""
    if r := _guard(request):
        return r
    if not _iso_date(install_date):
        raise HTTPException(status_code=400, detail="Ngày lắp/giao không hợp lệ")
    if not store.set_order_install(order_id, install_date):
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/ghi-chu")
def order_set_note(request: Request, order_id: int, note: str = Form("")):
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    store.set_order_note(order_id, note)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/dia-chi")
def order_set_address(request: Request, order_id: int, dia_chi: str = Form("")):
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    store.set_order_address(order_id, dia_chi)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/vat")
def order_set_vat(request: Request, order_id: int, apply_vat: str = Form("")):
    """Đổi thuế sau khi chốt — recomputes value_vnd from the invoice lines and,
    for ĐL, posts the offsetting sổ nợ entry (see store.set_order_vat)."""
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    store.set_order_vat(order_id, apply_vat == "1")
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/lam-tron")
def order_set_lam_tron(request: Request, order_id: int, lam_tron: str = Form(""),
                       lam_tron_tay: str = Form("")):
    """Làm tròn tổng tiền after chốt — re-derives value_vnd and, for ĐL, posts
    the offsetting sổ nợ entry (store.set_order_lam_tron)."""
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    cong = sum(i["thanh_tien"] for i in store.order_items_for(order_id))
    store.set_order_lam_tron(order_id, _lam_tron_tay(
        lam_tron_tay, cong, bool(o.get("apply_vat", 1)), lam_tron))
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/sua-chua")
def order_service(request: Request, order_id: int,
                  issue: str = Form(...), resolution: str = Form("")):
    if r := _guard(request):
        return r
    store.add_service_call(order_id, issue, resolution)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/thanh-toan")
def order_add_payment(request: Request, order_id: int, amount_vnd: str = Form(...),
                      kind: str = Form("thanh_toan"), method: str = Form(""),
                      pay_date: str = Form(""), note: str = Form(""), next: str = Form("")):
    """Ghi cọc/thanh toán cho đơn. 'Đã thu đủ' on Hôm nay posts the full balance
    here; the order page posts partial amounts."""
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    amount = _parse_vnd(amount_vnd)
    if not amount:
        raise HTTPException(status_code=400, detail="Số tiền không hợp lệ")
    # Bớt lẻ, as Thu Chi does it (store.pay_from_thuchi): 1.530.000đ on a 1.532.500đ
    # đơn khách lẻ settles it — the đơn's tổng rounds down to what was paid.
    rule = store.lam_tron_du(o).get(amount) if o["customer_type"] == "KH" else None
    store.add_order_payment(order_id, kind if kind in ("coc", "thanh_toan") else "thanh_toan",
                            amount, pay_date if _iso_date(pay_date) else "", method, note)
    if rule:
        store.set_order_lam_tron(order_id, rule)
    return RedirectResponse(_safe_next(next, f"/don-hang/{order_id}"), status_code=303)


@app.post("/don-hang/{order_id}/thu-du")
def order_settle_full(request: Request, order_id: int, next: str = Form(""),
                      method: str = Form(""), note: str = Form(""), pay_date: str = Form(""),
                      entry_date: str = Form("")):
    """Mark an order Đã thanh toán — record a payment for the full remaining
    balance (computed server-side to avoid stale amounts). Powers the 'Đã thu
    đủ' button of every Thu tiền form, carrying hình thức, ngày + ghi chú. A đại
    lý đơn's goes into its sổ nợ naming this đơn only (store.settle_dl_order);
    that form names its ngày entry_date, for the sổ nợ route its Lưu posts to."""
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    day = pay_date if _iso_date(pay_date) else (entry_date if _iso_date(entry_date) else "")
    if o["customer_type"] == "DL":
        store.settle_dl_order(order_id, method, note, day)
    elif o.get("balance_vnd", 0) > 0:
        store.add_order_payment(order_id, "thanh_toan", o["balance_vnd"], day,
                                method=method, note=note)
    return RedirectResponse(_safe_next(next, "/cong-no"), status_code=303)


@app.post("/don-hang/{order_id}/thanh-toan/{pay_id}/sua")
def order_payment_edit(request: Request, order_id: int, pay_id: int,
                       amount_vnd: str = Form(...), kind: str = Form("thanh_toan"),
                       method: str = Form(""), pay_date: str = Form(""), note: str = Form("")):
    """Sửa một khoản đã thu that was typed wrong — số tiền, ngày, loại, hình thức."""
    if r := _guard(request):
        return r
    amount = _parse_vnd(amount_vnd)
    if not amount or not _iso_date(pay_date):
        raise HTTPException(status_code=400, detail="Số tiền hoặc ngày không hợp lệ")
    if not store.update_order_payment(pay_id, order_id, kind if kind in ("coc", "thanh_toan")
                                      else "thanh_toan", amount, pay_date, method, note):
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/thanh-toan/{pay_id}/xoa")
def order_payment_delete(request: Request, order_id: int, pay_id: int, next: str = Form("")):
    """Reopen an order marked paid by mistake — remove one cọc/thanh toán entry."""
    if r := _guard(request):
        return r
    store.delete_order_payment(pay_id, order_id)
    return RedirectResponse(_safe_next(next, f"/don-hang/{order_id}"), status_code=303)


# ---- hạng mục hóa đơn (invoice line items) ------------------------------------
@app.post("/don-hang/{order_id}/hang-muc/moi")
def order_item_new(request: Request, order_id: int, description: str = Form(...),
                   so_luong: int = Form(1), thanh_tien: str = Form(...),
                   don_gia: str = Form(""), mau_sac: str = Form("")):
    if r := _guard(request):
        return r
    if not store.get_order(order_id):
        raise HTTPException(status_code=404)
    total = _parse_vnd(thanh_tien)
    if total is None:
        raise HTTPException(status_code=400, detail="Thành tiền không hợp lệ")
    store.add_order_item(order_id, description=description, thanh_tien=total,
                         so_luong=max(so_luong, 1), don_gia=_parse_vnd(don_gia),
                         mau_sac=mau_sac.strip())
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/hang-muc/{item_id}/sua")
def order_item_edit(request: Request, order_id: int, item_id: int,
                    description: str = Form(""), so_luong: int = Form(1),
                    thanh_tien: str = Form(...), don_gia: str = Form(""),
                    mau_sac: str = Form("")):
    if r := _guard(request):
        return r
    total = _parse_vnd(thanh_tien)
    if total is None:
        raise HTTPException(status_code=400, detail="Thành tiền không hợp lệ")
    if not store.update_order_item(item_id, description, max(so_luong, 1), total,
                                   _parse_vnd(don_gia), mau_sac=mau_sac):
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/hang-muc/{item_id}/da-lam")
def order_item_made(request: Request, order_id: int, item_id: int, made: str = Form("1")):
    """Tick/untick one hạng mục as produced — same state the group's
    "xong <số>.<hạng mục>" writes, so the two can't disagree. Ticking the last
    one closes the sản xuất step; un-ticking leaves the stage alone (the stepper
    on the same page is how you walk a đơn backwards)."""
    if r := _guard(request):
        return r
    store.set_item_made(item_id, made == "1")
    o = store.get_order(order_id)
    if made == "1" and o and o["stage"] == "cho_san_xuat" and not store.items_to_make(order_id):
        store.set_order_stage(order_id, "dang_san_xuat")
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.post("/don-hang/{order_id}/hang-muc/{item_id}/xoa")
def order_item_delete(request: Request, order_id: int, item_id: int):
    if r := _guard(request):
        return r
    store.delete_order_item(item_id)
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


# ---- hạng mục cửa (full calculator on the đơn hàng, parity with báo giá) --------
# "cua-moi" / "sua-cua" are distinct literals from the flat "moi" / "sua" routes
# above, so they never collide (and the door paths reprice via the calculator).
@app.get("/don-hang/{order_id}/hang-muc/cua-moi", response_class=HTMLResponse)
def order_item_door_new_form(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    return views.page("Thêm cửa", views.order_item_form_page(o), active="/don-hang",
                      back=f"/don-hang/{order_id}")


@app.post("/don-hang/{order_id}/hang-muc/cua-moi")
def order_item_door_new(request: Request, order_id: int, loai_cua: str = Form(...),
                        cong_nghe: str = Form(""), mau: str = Form(""),
                        ngang: str = Form(...), cao: str = Form(...),
                        gia_thu_cong: str = Form(""), ghi_chu: str = Form(""),
                        manual: str = Form(""), so_luong: str = Form("1"),
                        mau_sac: str = Form(""), pk_ten: list[str] = Form([]),
                        pk_sl: list[str] = Form([]), pk_gia: list[str] = Form([]),
                        khoa: str = Form(""), thanh_tien_tay: str = Form(""),
                        ray_mang: str | None = Form(None)):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    ngang_mm, cao_mm = _parse_dim(ngang, cao)
    sl = _parse_qty(so_luong)
    thanh_tien, is_manual = _price_quote_item(loai_cua, cong_nghe, mau, ngang_mm, cao_mm,
                                              o["customer_type"], gia_thu_cong, bool(manual), sl,
                                              thanh_tien_tay)
    item_id = store.add_order_item(order_id, product=loai_cua, cong_nghe=cong_nghe, mau=mau,
                                   ngang_mm=ngang_mm, cao_mm=cao_mm, thanh_tien=thanh_tien,
                                   so_luong=sl, don_gia=thanh_tien // sl,
                                   is_manual_price=is_manual, ghi_chu=ghi_chu,
                                   mau_sac=mau_sac.strip(), khoa=khoa, ray_mang=ray_mang)
    store.set_order_item_phu_kien(item_id, _phu_kien_from_lists(pk_ten, pk_sl, pk_gia))
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


@app.get("/don-hang/{order_id}/hang-muc/{item_id}/sua-cua", response_class=HTMLResponse)
def order_item_door_edit_form(request: Request, order_id: int, item_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    item = store.get_order_item(item_id)
    if not o or not item or item["order_id"] != order_id:
        raise HTTPException(status_code=404)
    return views.page("Sửa cửa", views.order_item_form_page(
        o, item, pk_lines=store.order_item_phu_kien(item_id)), active="/don-hang",
        back=f"/don-hang/{order_id}")


@app.post("/don-hang/{order_id}/hang-muc/{item_id}/sua-cua")
def order_item_door_edit(request: Request, order_id: int, item_id: int, loai_cua: str = Form(...),
                         cong_nghe: str = Form(""), mau: str = Form(""),
                         ngang: str = Form(...), cao: str = Form(...),
                         gia_thu_cong: str = Form(""), ghi_chu: str = Form(""),
                         manual: str = Form(""), so_luong: str = Form("1"),
                         mau_sac: str = Form(""), pk_ten: list[str] = Form([]),
                         pk_sl: list[str] = Form([]), pk_gia: list[str] = Form([]),
                         khoa: str = Form(""), thanh_tien_tay: str = Form(""),
                         ray_mang: str | None = Form(None)):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    item = store.get_order_item(item_id)
    if not o or not item or item["order_id"] != order_id:
        raise HTTPException(status_code=404)
    ngang_mm, cao_mm = _parse_dim(ngang, cao)
    sl = _parse_qty(so_luong)
    thanh_tien, is_manual = _price_quote_item(loai_cua, cong_nghe, mau, ngang_mm, cao_mm,
                                              o["customer_type"], gia_thu_cong, bool(manual), sl,
                                              thanh_tien_tay)
    store.update_order_item_door(item_id, loai_cua, cong_nghe, mau, ngang_mm, cao_mm,
                                 thanh_tien, is_manual, ghi_chu=ghi_chu, so_luong=sl,
                                 mau_sac=mau_sac, khoa=khoa, ray_mang=ray_mang)
    store.set_order_item_phu_kien(item_id, _phu_kien_from_lists(pk_ten, pk_sl, pk_gia))
    return RedirectResponse(f"/don-hang/{order_id}", status_code=303)


# "/static/app.css?v=…" → "static/app.css", read off disk against base_url HERE.
_STATIC_REF = re.compile(r'(["(])/static/([^"?)]+)(?:\?[^")]*)?')


def _doc_response(request: Request, title: str, body: str, customer: str, code: str):
    """A hóa đơn / biên nhận page — or, with ?pdf=1, the same page (its @media
    print layout) as a PDF download named '<TÊN KHÁCH> - <mã>.pdf'. Phones have
    no printer; iOS Safari saves an attachment straight to Files (Hughie 23/11)."""
    html = views.page(title, body, show_nav=False, wrap_class="doc")
    if not request.query_params.get("pdf"):
        return HTMLResponse(html)
    # Lazy: weasyprint needs pango, which the Docker image has and the Windows dev box doesn't.
    from weasyprint import HTML
    pdf = HTML(string=_STATIC_REF.sub(r"\1static/\2", html),
               base_url=HERE.as_uri() + "/").write_pdf()
    filename = f"{baogia._ascii_upper(customer) or 'KHACH'} - {code}.pdf"
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@app.get("/don-hang/{order_id}/hoa-don", response_class=HTMLResponse)
def order_invoice(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    items = store.order_items_for(order_id)
    o["paid_vnd"] = store.doc_paid(o)  # a đại lý's from sổ nợ
    o["payments"] = store.doc_payments(o)
    body = views.invoice_page(o, items, COMPANY, store.today_vn(),
                              qr=request.query_params.get("qr") == "1")
    return _doc_response(request, f"Phiếu tính tiền #{order_id}", body, o["customer_name"], f"DH{order_id}")


@app.get("/don-hang/{order_id}/so-xuong", response_class=HTMLResponse)
def order_so_xuong(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    items = store.order_items_for(order_id)
    choices = {}
    for i in items:
        ngang = i["ngang_mm"]
        if i["product"] != "cua_keo" or not ngang or not i["cao_mm"]:
            continue
        options = pricing.so_xuong_ngang_options(ngang, i.get("khoa"))
        if options == (ngang,):
            continue
        values = request.query_params.getlist(f"ngang_lam_{i['id']}")
        chosen = next((width for width in options if values == [str(width)]), None)
        choices[i["id"]] = (options, chosen)
    query = "".join(f"&ngang_lam_{item_id}={chosen}"
                    for item_id, (_, chosen) in choices.items() if chosen is not None)
    show_picker = bool(choices) and (request.query_params.get("chon") == "1"
                                     or any(chosen is None for _, chosen in choices.values()))
    if show_picker and request.query_params.get("pdf"):
        return RedirectResponse(f"/don-hang/{order_id}/so-xuong?chon=1{query}", status_code=303)
    body = views.so_xuong_page(o, items, store.today_vn(), choices=choices,
                               show_picker=show_picker, query=query)
    return _doc_response(request, f"Sổ xưởng #{order_id}", body, o["customer_name"],
                         f"SO XUONG DH{order_id}")


@app.get("/khach/{customer_id}/hoa-don", response_class=HTMLResponse)
def customer_invoice(request: Request, customer_id: int):
    """One hóa đơn for the chosen đơn hàng of this khách / đại lý, oldest first.
    ?chon=1&don=… is the "Chọn đơn để in" box. Without it: the đơn still owed
    (all of them when none is). A đại lý's đơn owe what sổ nợ still holds for
    each (store.with_dl_share), so a paid one isn't mixed into the bill (Hughie,
    05/12/2026)."""
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    orders = store.with_dl_share(list(reversed(store.orders_for_customer(customer_id)))) if c else []
    if not orders:
        raise HTTPException(status_code=404)
    ids = {o["id"] for o in orders}
    if request.query_params.get("chon"):
        picked = {int(x) for x in request.query_params.getlist("don") if x.isdigit()} & ids
    else:
        picked = {o["id"] for o in orders if o["balance_vnd"] > 0} or ids
    blocks = [(o, store.order_items_for(o["id"])) for o in orders if o["id"] in picked]
    for o, _ in blocks:
        o["payments"] = store.doc_payments(o)
    body = views.customer_invoice_page(
        c, blocks, COMPANY, store.today_vn(),
        choices=[(o, o["id"] in picked) for o in orders],
        qr=request.query_params.get("qr") == "1")
    return _doc_response(request, f"Phiếu tính tiền — {c['name']}", body, c["name"],
                         "-".join(f"DH{o['id']}" for o, _ in blocks) or "HD")


# ---- biên nhận ---------------------------------------------------------------
# The paper biên nhận book, printed: handed over at the counter when a khách
# orders, or sent out with the thợ on lắp đặt day. Số is the báo giá number and
# Ngày nhận its date, so a biên nhận reads the same either side of chốt. After
# chốt the đơn hàng is the live record (hạng mục edited later, every cọc /
# thanh toán), so the báo giá route hands over to it instead of printing stale
# numbers.

def _quote_lines(q: dict, items: list) -> list:
    """A báo giá as document rows: each cửa with its phụ kiện right under it,
    then the báo giá's own phụ kiện / chi phí khác — the same rows chốt
    snapshots onto the đơn hàng (store.snapshot_order_items_from_quote)."""
    return pricing.with_phu_kien(items) + [
        {"product": "khac", "description": p["name"], "so_luong": p["qty"],
         "don_gia": p["unit_cost"], "thanh_tien": p["total"]}
        for p in pricing.phukien_line_items(q.get("accessories") or "", items,
                                            q["customer_type"])]


def _quote_paid(q: dict) -> tuple:
    """(đã thanh toán, dated khoản) a báo giá prints: after chốt its đơn's, the same as
    the đơn's biên nhận (store.doc_paid / doc_payments); before, the cọc typed on it,
    which has no ngày."""
    o = store.get_order(q["order_id"]) if q.get("order_id") else None
    return (store.doc_paid(o), store.doc_payments(o)) if o else (q.get("deposit_vnd") or 0, [])


@app.get("/bao-gia/{quote_id}/bien-nhan", response_class=HTMLResponse)
def quote_bien_nhan(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    if q.get("order_id"):
        qs = f"?{request.url.query}" if request.url.query else ""  # keeps ?pdf=1
        return RedirectResponse(f"/don-hang/{q['order_id']}/bien-nhan{qs}", status_code=303)
    lines = _quote_lines(q, store.quote_items_for(quote_id))
    if not lines:
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào để in biên nhận")
    so = store.bao_gia_so(quote_id, q.get("sent_date"))
    customer = store.get_customer(q["customer_id"]) or {}
    body = views.bien_nhan_page(
        so=so, customer=customer, items=lines,
        apply_vat=bool(q.get("apply_vat", 1)), paid=q.get("deposit_vnd") or 0,
        lam_tron=q.get("lam_tron") or "",
        ngay_nhan=q["sent_date"], today=store.today_vn(), company=COMPANY,
        back_url=f"/bao-gia/{quote_id}", back_label="Về báo giá",
        qr=request.query_params.get("qr") == "1")
    # No đơn hàng before chốt — the báo giá number is the mã.
    return _doc_response(request, f"Biên nhận {so}", body, customer.get("name") or "", so)


@app.get("/don-hang/{order_id}/bien-nhan", response_class=HTMLResponse)
def order_bien_nhan(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    q = store.get_quote(o["quote_id"]) if o.get("quote_id") else None
    # An imported khách-cũ đơn has no báo giá: its own number and chốt day stand in.
    so = (store.bao_gia_so(q["id"], q.get("sent_date")) if q
          else f"ĐH-{o['chot_date'][:4]}-{order_id:04d}")
    body = views.bien_nhan_page(
        so=so, customer={"name": o["customer_name"], "phone": o.get("phone"),
                         "address": o.get("address")},
        items=store.order_items_for(order_id), apply_vat=bool(o.get("apply_vat", 1)),
        lam_tron=o.get("lam_tron") or "",
        paid=store.doc_paid(o), payments=store.doc_payments(o),
        ngay_nhan=q["sent_date"] if q else o["chot_date"],
        today=store.today_vn(), company=COMPANY,
        back_url=f"/don-hang/{order_id}", back_label="Về đơn hàng",
        qr=request.query_params.get("qr") == "1")
    return _doc_response(request, f"Biên nhận {so}", body, o["customer_name"], f"DH{order_id}")


# ---- hợp đồng kinh tế -------------------------------------------------------
# A .docx contract for công ty customers — a few a year, previously retyped from
# the last one. Exportable from either side of chốt: from the báo giá (customer
# signs to accept) or from the đơn hàng (already won). Both go through the same
# form → builder; the only difference is where the hạng mục come from.

def _hop_dong_totals(items: list, accessories: str, customer_type: str,
                     apply_vat: bool, lam_tron: str = "") -> tuple:
    """(rows, tổng, VAT, tổng cộng) for the contract table; tổng cộng is
    làm tròn like every other document (pricing.tong_tien)."""
    rows = hopdong.contract_rows(items, accessories, customer_type)
    tong = sum(r["thanh_tien"] for r in rows)
    vat, _, tong_cong = pricing.tong_tien(tong, apply_vat, lam_tron)
    return rows, tong, vat, tong_cong


def _hop_dong_form(*, action: str, back: str, customer: dict,
                   items: list, accessories: str, apply_vat: bool, so_do: str,
                   coc_vnd: int, title: str, lam_tron: str = ""):
    rows, _tong, _vat, tong_cong = _hop_dong_totals(
        items, accessories, customer.get("type") or "KH", apply_vat, lam_tron)
    if not rows:
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào để xuất hợp đồng")
    today = store.today_vn()
    body = views.hop_dong_form_page(
        action, back, customer, so=str(store.next_hop_dong_so(today[:4])),
        ngay=today, so_do=so_do, tong_cong=tong_cong, coc_vnd=coc_vnd,
        rows=len(rows))
    return views.page(title, body, show_nav=False)


def _hop_dong_docx(form, *, customer: dict, items: list, accessories: str,
                   apply_vat: bool, lam_tron: str = ""):
    """Build the .docx from the posted form + the CRM's own hạng mục."""
    ngay = form.get("ngay") or store.today_vn()
    if not _valid_day(ngay):
        raise HTTPException(status_code=400, detail="Ngày ký không hợp lệ")
    rows, tong, vat, tong_cong = _hop_dong_totals(
        items, accessories, customer.get("type") or "KH", apply_vat, lam_tron)
    if not rows:
        raise HTTPException(status_code=400, detail="Chưa có hạng mục nào để xuất hợp đồng")
    # Cọc is a percentage of the contract value, rounded to whole đồng — the
    # remainder is always the exact difference so the two never fail to add up.
    try:
        coc_pct = max(0, min(100, int(form.get("coc_pct") or 30)))
    except ValueError:
        coc_pct = 30
    coc_vnd = round(tong_cong * coc_pct / 100)
    ctx = {
        "so": (form.get("so") or "").strip() or "1",
        "nam": ngay[:4],
        "ngay": ngay,
        "ben_a": CONTRACT_PARTY_A,
        "ben_b": {
            "name": (form.get("b_name") or customer["name"]).strip(),
            "address": (form.get("b_address") or "").strip(),
            "phone": (form.get("b_phone") or "").strip(),
            "stk": (form.get("b_stk") or "").strip(),
            "mst": (form.get("b_mst") or "").strip(),
            "dai_dien": (form.get("b_dai_dien") or "").strip(),
            "chuc_vu": (form.get("b_chuc_vu") or "").strip(),
        },
        "rows": rows, "tong": tong, "vat": vat, "tong_cong": tong_cong,
        "apply_vat": apply_vat,
        "noi_dung": hopdong.noi_dung_cong_viec(items),
        "so_do": (form.get("so_do") or "").strip(),
        "dia_chi_lap": (form.get("dia_chi_lap") or "").strip(),
        "nguoi_nhan": (form.get("nguoi_nhan") or "").strip(),
        "coc_vnd": coc_vnd, "con_lai": tong_cong - coc_vnd, "coc_pct": coc_pct,
        "so_ngay": (form.get("so_ngay") or "").strip() or "07",
    }
    data, filename = hopdong.build_hop_dong_docx(ctx)
    store.bump_hop_dong_so(ctx["nam"], ctx["so"])
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _order_hop_dong_source(order_id: int) -> tuple:
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    # order_items already carry the snapshotted phụ kiện as 'khac' rows
    # (snapshot_order_items_from_quote), so accessories must stay empty here or
    # they would be billed twice.
    items = store.order_items_for(order_id)
    customer = store.get_customer(o["customer_id"])
    return o, items, customer


@app.get("/don-hang/{order_id}/hop-dong", response_class=HTMLResponse)
def order_hop_dong_form(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o, items, customer = _order_hop_dong_source(order_id)
    paid = sum(p["amount_vnd"] for p in store.order_payments_for(order_id)
               if p["kind"] == "coc")
    return _hop_dong_form(
        action=f"/don-hang/{order_id}/hop-dong",
        back=f"/don-hang/{order_id}", customer=customer, items=items,
        accessories="", apply_vat=bool(o.get("apply_vat", 1)),
        so_do=(o.get("description") or "").strip(), coc_vnd=paid,
        title=f"Hợp đồng — Đơn #{order_id}", lam_tron=o.get("lam_tron") or "")


@app.post("/don-hang/{order_id}/hop-dong")
async def order_hop_dong(request: Request, order_id: int):
    if r := _guard(request):
        return r
    o, items, customer = _order_hop_dong_source(order_id)
    return _hop_dong_docx(await request.form(), customer=customer, items=items,
                          accessories="", apply_vat=bool(o.get("apply_vat", 1)),
                          lam_tron=o.get("lam_tron") or "")


def _quote_hop_dong_source(quote_id: int) -> tuple:
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    customer = store.get_customer(q["customer_id"])
    # Each cửa's phụ kiện ride along as the per-bộ rows a đơn hàng carries, so
    # the contract bills them under their cửa (hopdong.contract_rows).
    return q, pricing.with_phu_kien(store.quote_items_for(quote_id)), customer


@app.get("/bao-gia/{quote_id}/hop-dong", response_class=HTMLResponse)
def quote_hop_dong_form(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q, items, customer = _quote_hop_dong_source(quote_id)
    return _hop_dong_form(
        action=f"/bao-gia/{quote_id}/hop-dong",
        back=f"/bao-gia/{quote_id}", customer=customer, items=items,
        accessories=q.get("accessories") or "", apply_vat=bool(q.get("apply_vat", 1)),
        so_do=(q.get("note") or q.get("description") or "").strip(),
        coc_vnd=q.get("deposit_vnd") or 0,
        title=f"Hợp đồng — {store.bao_gia_so(quote_id, q.get('sent_date'))}",
        lam_tron=q.get("lam_tron") or "")


@app.post("/bao-gia/{quote_id}/hop-dong")
async def quote_hop_dong(request: Request, quote_id: int):
    if r := _guard(request):
        return r
    q, items, customer = _quote_hop_dong_source(quote_id)
    return _hop_dong_docx(await request.form(), customer=customer, items=items,
                          accessories=q.get("accessories") or "",
                          apply_vat=bool(q.get("apply_vat", 1)),
                          lam_tron=q.get("lam_tron") or "")


def _order_flag_route(order_id: int, flag: str, next: str, request: Request):
    if r := _guard(request):
        return r
    store.set_order_flag(order_id, flag)
    return RedirectResponse(_safe_next(next, f"/don-hang/{order_id}"), status_code=303)


@app.post("/don-hang/{order_id}/da-bao-tri")
def order_checkin_done(request: Request, order_id: int, next: str = Form("")):
    return _order_flag_route(order_id, "checkin_done_at", next, request)


@app.post("/don-hang/{order_id}/da-nhan-bh")
def order_expiry_notified(request: Request, order_id: int, next: str = Form("")):
    return _order_flag_route(order_id, "expiry_notified_at", next, request)


@app.post("/don-hang/{order_id}/da-xin-danh-gia")
def order_review_requested(request: Request, order_id: int, next: str = Form("")):
    return _order_flag_route(order_id, "review_requested_at", next, request)


# ---- one-tap Zalo DM from a Hôm nay care card (bot must be friends w/ number) --
@app.post("/bao-gia/{quote_id}/gui-zalo-bot")
def quote_send_zalo_bot(request: Request, quote_id: int, text: str = Form(...), next: str = Form("")):
    """DM the follow-up draft to the customer via the bot, then close the loop
    (Đã nhắn) exactly as the manual button would. Loud 502 on failure so the
    card stays and the family forwards the draft from the group instead."""
    if r := _guard(request):
        return r
    q = store.get_quote(quote_id)
    if not q:
        raise HTTPException(status_code=404)
    ok, err = _bot_send_dm(q.get("zalo_phone") or q.get("phone"), text)
    if not ok:
        raise HTTPException(status_code=502, detail=f"Gửi Zalo thất bại: {err}. Chuyển tiếp tay trong nhóm nhé.")
    store.mark_quote_contacted(quote_id)
    return RedirectResponse(_safe_next(next, "/"), status_code=303)


@app.post("/don-hang/{order_id}/gui-zalo-bot")
def order_review_send_zalo_bot(request: Request, order_id: int, text: str = Form(...), next: str = Form("")):
    """DM the review-ask draft to the customer via the bot, then mark review
    requested. Loud 502 on failure (same fall-back contract as above)."""
    if r := _guard(request):
        return r
    o = store.get_order(order_id)
    if not o:
        raise HTTPException(status_code=404)
    ok, err = _bot_send_dm(o.get("zalo_phone") or o.get("phone"), text)
    if not ok:
        raise HTTPException(status_code=502, detail=f"Gửi Zalo thất bại: {err}. Chuyển tiếp tay trong nhóm nhé.")
    store.set_order_flag(order_id, "review_requested_at")
    return RedirectResponse(_safe_next(next, f"/don-hang/{order_id}"), status_code=303)


# ---- công nợ ------------------------------------------------------------------------
def _tim(rows: list, q: str) -> list:
    """Tìm on Công nợ / Sổ đơn hàng with JS off (and ?q= links): the rows whose tên
    or SĐT holds q — a đơn's also its #số — the same match the live filter makes."""
    q = q.strip()
    if not q:
        return rows
    f, d = store.strip_diacritics(q), store.normalize_phone(q)

    def ten(r: dict) -> str:  # a đơn row (customer_name) is found by its #số too
        don = f" #{r['id']}" if "customer_name" in r else ""
        return store.strip_diacritics(r.get("name") or r.get("customer_name")) + don
    if q.startswith("#"):  # "#46" is đơn 46 itself, not every SĐT holding 46
        return [r for r in rows if ten(r).endswith(" " + f)]
    return [r for r in rows if f in ten(r) or (d and d in (r.get("phone") or ""))]


@app.get("/cong-no", response_class=HTMLResponse)
def debts(request: Request, loc: str = "tat-ca", ngay: str = "", q: str = ""):
    if r := _guard(request):
        return r
    if loc not in ("tat-ca", "kh", "dl", "da-thu"):
        loc = "tat-ca"
    today = store.today_vn()
    if loc == "da-thu":
        day = ngay if _valid_day(ngay) else ""
        body = views.debts_page([], [], loc, today, settlements=_tim(store.settlements(day), q),
                                day=day, q=q)
    else:
        body = views.debts_page(_tim(store.dealer_balances(), q), _tim(store.customer_debts(), q),
                                loc, today, q=q)
    return views.page("Công nợ", body, active="/cong-no")


@app.get("/cong-no/{customer_id}", response_class=HTMLResponse)
def ledger(request: Request, customer_id: int):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c or c["type"] != "DL":
        raise HTTPException(status_code=404)
    body = views.ledger_page(c, store.ledger_for_dealer(customer_id),
                             store.dealer_balance(customer_id), store.today_vn(),
                             orders=store.with_dl_share(store.orders_for_customer(customer_id)))
    return views.page(f"Sổ nợ — {c['name']}", body, active="/cong-no", back="/cong-no")


@app.get("/cong-no/{customer_id}/them", response_class=HTMLResponse)
def debt_entry_form(request: Request, customer_id: int, loai: str = "charge",
                    don: str = "", tien: str = ""):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c or c["type"] != "DL":
        raise HTTPException(status_code=404)
    body = views.debt_entry_form_page(c, loai, store.today_vn(), don, tien)
    return views.page("Ghi sổ nợ", body, active="/cong-no",
                      back=f"/cong-no/{customer_id}")


@app.post("/cong-no/{customer_id}/them")
def debt_entry_add(request: Request, customer_id: int, entry_type: str = Form(...),
                   amount_vnd: str = Form(...), entry_date: str = Form(""),
                   note: str = Form(""), order_id: int = Form(0),
                   method: str = Form(""), next: str = Form("")):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c or c["type"] != "DL":
        raise HTTPException(status_code=400, detail="Chỉ ghi nợ cho đại lý")
    amount = _parse_vnd(amount_vnd)
    if not amount or entry_type not in ("charge", "payment"):
        raise HTTPException(status_code=400, detail="Số tiền hoặc loại không hợp lệ")
    store.add_debt_entry(customer_id, entry_type, amount, entry_date if _iso_date(entry_date) else "",
                         note, order_id or None, method=method if entry_type == "payment" else "")
    return RedirectResponse(_safe_next(next, f"/cong-no/{customer_id}"), status_code=303)


@app.post("/cong-no/{customer_id}/thanh-toan-du")
def debt_settle_full(request: Request, customer_id: int, next: str = Form(""),
                     method: str = Form(""), note: str = Form(""), entry_date: str = Form("")):
    """One-click 'Đã thanh toán' for a đại lý — records a payment for the full
    outstanding balance (server-computed), mirroring the KH order_settle_full.
    Captures hình thức (tiền mặt / chuyển khoản), ngày + ghi chú from the form."""
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c or c["type"] != "DL":
        raise HTTPException(status_code=404)
    store.settle_dealer(customer_id, method, note, entry_date if _iso_date(entry_date) else "")
    return RedirectResponse(_safe_next(next, f"/cong-no/{customer_id}"), status_code=303)


@app.post("/cong-no/{customer_id}/sua/{entry_id}")
def debt_entry_edit(request: Request, customer_id: int, entry_id: int,
                    amount_vnd: str = Form(...), entry_date: str = Form(""),
                    note: str = Form(""), method: str = Form(""), next: str = Form("")):
    """Sửa một dòng sổ nợ typed wrong, scoped to this dealer like Xóa."""
    if r := _guard(request):
        return r
    amount = _parse_vnd(amount_vnd)
    if not amount or not _iso_date(entry_date):
        raise HTTPException(status_code=400, detail="Số tiền hoặc ngày không hợp lệ")
    if not store.update_debt_entry(entry_id, customer_id, amount, entry_date, note, method):
        raise HTTPException(status_code=404)
    return RedirectResponse(_safe_next(next, f"/cong-no/{customer_id}"), status_code=303)


@app.post("/cong-no/{customer_id}/xoa/{entry_id}")
def debt_entry_delete(request: Request, customer_id: int, entry_id: int, next: str = Form("")):
    """Xóa một dòng sổ nợ — remove a mis-entered charge/payment. Scoped to the
    dealer so an entry_id can't be deleted from another account's ledger."""
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c or c["type"] != "DL":
        raise HTTPException(status_code=404)
    store.delete_debt_entry(entry_id, customer_id)
    return RedirectResponse(_safe_next(next, f"/cong-no/{customer_id}"), status_code=303)


# ---- báo cáo ------------------------------------------------------------------------
@app.get("/bao-cao", response_class=HTMLResponse)
def reports(request: Request, che_do: str = "ngay", ngay: str = "", thang: str = ""):
    """Daily by default (end-of-day reconciliation — quan sát mỗi ngày); the
    Theo tháng toggle keeps the monthly rollup."""
    if r := _guard(request):
        return r
    if che_do == "thang":
        month = thang if _valid_month(thang) else store.today_vn()[:7]
        report = store.monthly_report(month)
    else:
        day = ngay if _valid_day(ngay) else store.today_vn()
        report = store.daily_report(day)
    return views.page("Báo cáo", views.reports_page(report), active="/bao-cao")


# ---- Zalo OA -----------------------------------------------------------------
@app.get("/zalo", response_class=HTMLResponse)
def zalo_admin(request: Request):
    if r := _guard(request):
        return r
    body = views.zalo_admin_page(
        connected=zalo_client.is_connected(),
        configured=bool(ZALO_APP_ID and ZALO_APP_SECRET),
        unlinked=store.recent_unlinked_zalo_events(),
        bot_configured=bool(BOT_URL and BOT_TOKEN),
        bot_health=_bot_health(BOT_URL),
        split=BOT_DM_URL != BOT_URL,
        dm_health=_bot_health(BOT_DM_URL) if BOT_DM_URL != BOT_URL else None,
    )
    return views.page("Zalo OA", body, active="/khach", back="/khach")


@app.get("/zalo/oauth/start")
def zalo_oauth_start(request: Request):
    if r := _guard(request):
        return r
    if not (ZALO_APP_ID and ZALO_APP_SECRET):
        raise HTTPException(status_code=400, detail="Chưa cấu hình ZALO_APP_ID/ZALO_APP_SECRET")
    state = secrets.token_urlsafe(16)
    resp = RedirectResponse(zalo_client.auth_url(ZALO_APP_ID, ZALO_REDIRECT_URI, state))
    resp.set_cookie("zalo_oauth_state", state, httponly=True, samesite="lax",
                    max_age=600, secure=COOKIE_SECURE)
    return resp


@app.get("/zalo/oauth/callback")
def zalo_oauth_callback(request: Request, code: str = "", state: str = ""):
    if r := _guard(request):
        return r
    expected_state = request.cookies.get("zalo_oauth_state", "")
    if not code or not state or not secrets.compare_digest(state, expected_state):
        raise HTTPException(status_code=400, detail="Liên kết Zalo thất bại (state không khớp) — thử lại từ /zalo")
    zalo_client.exchange_code(ZALO_APP_ID, ZALO_APP_SECRET, code, ZALO_REDIRECT_URI)
    resp = RedirectResponse("/zalo", status_code=303)
    resp.delete_cookie("zalo_oauth_state")
    return resp


@app.post("/zalo/webhook")
async def zalo_webhook(request: Request):
    """No cookie auth here — Zalo posts server-to-server. See ZALO_WEBHOOK_TOKEN
    check below; this is a shared-secret query param, not Zalo's own payload
    signature (verify the current signing scheme in Zalo's docs if that matters
    more than the query-param check for this use case)."""
    expected = os.environ.get("ZALO_WEBHOOK_TOKEN", "")
    if not expected or request.query_params.get("token") != expected:
        raise HTTPException(status_code=403)
    payload = await request.json()
    event_name = payload.get("event_name", "")
    zalo_user_id = (payload.get("sender") or payload.get("follower") or {}).get("id", "")
    text = (payload.get("message") or {}).get("text", "")
    if zalo_user_id:
        store.log_zalo_event(zalo_user_id, event_name, text)
    return {"status": "ok"}


@app.post("/khach/{customer_id}/lien-ket-zalo")
def customer_link_zalo(request: Request, customer_id: int, zalo_user_id: str = Form(...)):
    if r := _guard(request):
        return r
    if not store.get_customer(customer_id):
        raise HTTPException(status_code=404)
    store.set_customer_zalo_user_id(customer_id, zalo_user_id)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


@app.post("/khach/{customer_id}/huy-lien-ket-zalo")
def customer_unlink_zalo(request: Request, customer_id: int):
    if r := _guard(request):
        return r
    store.unlink_customer_zalo(customer_id)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


@app.post("/khach/{customer_id}/gop")
def customer_merge(request: Request, customer_id: int, dup_id: int = Form(...)):
    """Fold a same-phone duplicate (``dup_id``) into this customer, then land
    back on this customer's page. Powers the "⚠️ Trùng SĐT" merge button."""
    if r := _guard(request):
        return r
    if not store.get_customer(customer_id) or not store.get_customer(dup_id):
        raise HTTPException(status_code=404)
    store.merge_customers(customer_id, dup_id)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


@app.post("/khach/{customer_id}/gui-zalo")
def customer_send_zalo(request: Request, customer_id: int, text: str = Form(...)):
    if r := _guard(request):
        return r
    c = store.get_customer(customer_id)
    if not c:
        raise HTTPException(status_code=404)
    if not c.get("zalo_user_id"):
        raise HTTPException(status_code=400, detail="Khách chưa gắn Zalo — vào /zalo để gắn trước")
    token = zalo_client.get_valid_access_token(ZALO_APP_ID, ZALO_APP_SECRET)
    if not token:
        raise HTTPException(status_code=400, detail="Chưa kết nối Zalo OA — vào /zalo để kết nối")
    try:
        zalo_client.send_text(token, c["zalo_user_id"], text)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gửi Zalo thất bại: {e}")
    store.add_touch(customer_id, "zalo_api", text)
    return RedirectResponse(f"/khach/{customer_id}", status_code=303)


# ---- Zalo group bot (zca-js sidecar) ------------------------------------------
# The bot lives in its own container and talks to the CRM over a tiny internal
# HTTP API, authenticated with a shared secret (X-Bot-Token). A dead/unconfigured
# bot must never break a CRM request, so every outbound call is best-effort.
# "xong 138" = cả đơn #138, "xong 138.2" = its hạng mục 2: the đơn's own id and the
# hạng mục's place in it, so a number never moves (Hughie, 05/12: a "viec" sent
# between reading and replying renumbered the board, and "xong 3" closed another
# đơn). The separator is loose on purpose — thợ type on phone keyboards, and
# "138 2" / "138-2" mean the same thing to them as "138.2".
_XONG_RE = re.compile(r"(?i)^\s*xong\s+(\d+)(?:\s*[.,\-/ ]\s*(\d+))?\s*$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _bot_send(text: str, group: str = "main") -> bool:
    """Post to a Zalo group. Two groups (Hughie, 12/11/2026):
    "main" = Hưng Thành Phát, production only (đơn hàng sản xuất, chờ sản xuất, xong);
    "web"  = Khách hàng qua web, everything customer-facing (website leads, catalog
    status, customer replies to the bot, chăm sóc khách). The bot falls back to the
    main group if WEB_GROUP_THREAD_ID isn't set, so nothing is ever dropped.
    When the bot is down or logged out (it answers 503) the message goes to Hughie's
    Telegram instead of nowhere (audit 05/12). False = it didn't reach the group."""
    if not (BOT_URL and BOT_TOKEN and text):
        return True  # no bot configured (local dev, tests): nothing to fall back from
    try:
        ok = requests.post(f"{BOT_URL}/send", json={"text": text, "group": group},
                           headers={"X-Bot-Token": BOT_TOKEN}, timeout=3).ok
    except Exception:
        ok = False
    if not ok:  # the group text never carries VND, so it may go to Telegram as is
        nhom = "Khách hàng qua web" if group == "web" else "Hưng Thành Phát"
        _telegram(f"⚠️ Zalo bot không gửi được vào nhóm {nhom}. Tin nhắn:\n\n{text}")
    return ok


def _bot_send_many(texts: list) -> None:
    for t in texts:
        if not _bot_send(t):
            break  # one Telegram for a dead bot, not one per message


def _bot_send_dm(phone: str, text: str) -> tuple[bool, str]:
    """One-tap customer DM via the personal-account bot (zca-js findUser +
    sendMessage). Requires the bot configured, logged in, and already FRIENDS
    with the number (Hughie sends the friend request first). Returns
    (ok, error_vi) — fails loudly so the family falls back to forwarding the
    draft from the group instead of a silent no-op."""
    if not (BOT_DM_URL and BOT_TOKEN):
        return False, "Bot chưa cấu hình"
    if not phone:
        return False, "Khách chưa có số Zalo"
    try:
        r = requests.post(f"{BOT_DM_URL}/send-dm", json={"phone": phone, "text": text},
                          headers={"X-Bot-Token": BOT_TOKEN}, timeout=10)
    except Exception as e:
        return False, f"Không gọi được bot ({e})"
    if r.status_code == 200:
        return True, ""
    try:
        detail = r.json().get("error", "")
    except Exception:
        detail = ""
    return False, detail or f"Bot lỗi {r.status_code}"


CATALOG_TEXT = (
    "Dạ em chào anh/chị, em là Hưng Thành Phát Door — xưởng cửa cuốn, cửa kéo, nhôm kính "
    "ở 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ.\n"
    "Em gửi anh/chị catalog và bảng giá như anh/chị vừa yêu cầu trên website hungthanhphat.vn.\n"
    # One question the customer can answer in a reply: what the page's "gửi ảnh và kích thước, 30 phút có giá" needs.
    "Để báo giá đúng cửa nhà mình, anh/chị nhắn giúp em 2 thứ:\n"
    "1. Ô cửa ngang bao nhiêu, cao bao nhiêu (đo sơ cũng được)\n"
    "2. Một tấm ảnh mặt tiền\n"
    f"Trong giờ làm việc em gửi giá trong 30 phút ạ. Cần gấp, anh/chị gọi {CATALOG_HOTLINE}."
)

_catalog_lock = threading.Lock()
_catalog_sent_at: dict = {}  # phone -> epoch of the last successful send
_catalog_today: dict = {}    # {VN date: sends attempted} — today's key only


def catalog_line(source_page: str) -> str:
    """sourcePage → "cua-cuon" / "cua-keo" / "nhom-kinh", or "" for the full catalog."""
    s = " " + re.sub(r"[^a-z0-9]+", " ", store.strip_diacritics(source_page)) + " "
    hits = [k for k, words in CATALOG_LINES.items() if any(f" {w} " in s for w in words)]
    return hits[0] if len(hits) == 1 else ""


# The bot's 404 on /send-catalog: no Zalo account for the number, or its owner
# turned off "tìm kiếm qua số điện thoại". Such a lead gets no card (_deliver_catalog).
CATALOG_NO_ZALO = "không tìm thấy Zalo của số này (khách tắt tìm kiếm qua số điện thoại?)"


def _bot_send_catalog(phone: str, line: str = "") -> tuple[bool, str, str]:
    """Bot DMs CATALOG_TEXT + the catalog PDF (that product line's, or the full one) to a stranger's number.
    Returns (ok, error_vi, zalo_display_name). The upload can take a while on
    the VPS link, hence the long timeout — this only ever runs in a background
    task, never inside a request the website is waiting on."""
    if not (BOT_DM_URL and BOT_TOKEN):
        return False, "Bot chưa cấu hình", ""
    try:
        r = requests.post(f"{BOT_DM_URL}/send-catalog", json={"phone": phone, "text": CATALOG_TEXT, "line": line},
                          headers={"X-Bot-Token": BOT_TOKEN}, timeout=90)
    except Exception as e:
        return False, f"Không gọi được bot ({e})", ""
    try:
        data = r.json()
    except Exception:
        data = {}
    if r.status_code == 200:
        return True, "", str(data.get("name") or "")
    if r.status_code == 404 and data.get("error"):  # a bare 404 = a bot without this route
        return False, CATALOG_NO_ZALO, ""
    return False, str(data.get("error") or f"Bot lỗi {r.status_code}"), ""


def _deliver_catalog(save_lead, phone: str, line: str = "") -> None:
    """Background job behind the website's "Ghi số Zalo" form: the bot sends the
    catalog, retries once after CATALOG_RETRY_S, saves the lead (save_lead() →
    customer id), logs the outcome on it, and pings the family group either way
    — the catalog is the instant answer, a person calling back is still the sale
    (Hormozi, Lead Nurture: speed to contact).

    The card waits for the Zalo lookup: most numbers from this form have no
    Zalo, and each left an unnamed "Khách Zalo (web)" card that led nowhere
    (Hughie, 25/11/2026). Those now get the group ping only, unless the number
    is already a khách on file."""
    today = store.today_vn()
    with _catalog_lock:
        last = _catalog_sent_at.get(phone)
        if last and time.time() - last < 24 * 3600:
            skip = "đã gửi cho số này trong 24 giờ qua"
        elif _catalog_today.get(today, 0) >= CATALOG_DAILY_MAX:
            skip = f"đã gửi {CATALOG_DAILY_MAX} lần hôm nay, bot tạm dừng để tránh bị Zalo khóa"
        else:
            skip = ""
            count = _catalog_today.get(today, 0) + 1
            _catalog_today.clear()
            _catalog_today[today] = count

    if skip:
        ok, err, zalo_name = False, skip, ""
    else:
        ok, err, zalo_name = _bot_send_catalog(phone, line)
        if not ok:
            time.sleep(max(CATALOG_RETRY_S, 0))
            ok, err, zalo_name = _bot_send_catalog(phone, line)

    no_card = err == CATALOG_NO_ZALO and not store.find_customer_by_phone(phone)
    customer_id = None if no_card else save_lead()
    # which catalog went out tells whoever calls back what the customer wants
    cat = f"catalog {CATALOG_LABEL[line]}" if line else "catalog"
    if ok:
        with _catalog_lock:
            _catalog_sent_at[phone] = time.time()
        if zalo_name:
            store.rename_if_placeholder(customer_id, CATALOG_LEAD_NAME, zalo_name)
        store.add_touch(customer_id, "zalo_api", f"Bot đã gửi {cat} qua Zalo (form web)")
    elif customer_id:
        store.add_touch(customer_id, "zalo_api", f"Chưa gửi được {cat} qua Zalo: {err}")

    customer = store.get_customer(customer_id) or {}
    who = customer.get("name") or CATALOG_LEAD_NAME
    status = f"✅ Bot đã gửi {cat} qua Zalo" if ok else f"⚠️ Chưa gửi được {cat} qua Zalo ({err})"
    action = "→ Gọi lại trong 5 phút nha!" if ok else "→ GỌI NGAY cho khách!"
    msg = ["📥 KHÁCH MỚI TỪ WEBSITE (xin báo giá qua Zalo)", f"👤 {who} — 📞 {phone}", status, action]
    if no_card:
        msg.append("📌 Số này chưa lưu vào CRM — gọi được khách thì thêm khách như bình thường.")
    # No VND in group messages (ZALO-BOT-PLAN locked decision): name, phone, status only.
    _bot_send("\n".join(msg), group="web")


def _bot_health(url: str) -> dict | None:
    if not url:
        return None
    try:
        r = requests.get(f"{url}/health", timeout=1.5)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def _job_desc(o: dict) -> str:
    return o.get("description") or views.PRODUCT_LABELS.get(o["product"], "")


# Zalo group messages are plain text — no bold, no colour. Emoji prefixes and a
# rule between jobs are the only tools for making a field scannable, so each
# field the xưởng needs gets its own glyph and its own line.
_DIGEST_RULE = "━━━━━━━━━━━━━━━━"


def _digest_when(o: dict, today: str) -> str:
    """Urgency line — the first thing the xưởng should read about a job."""
    inst = o.get("install_date")
    bits = ["⚡ GẤP"] if o.get("urgent") else []
    if inst and inst < today:
        bits.append(f"🔴 QUÁ HẸN {views.fmt_date(inst)}")
    elif inst == today:
        bits.append("⏰ LẮP/GIAO HÔM NAY")
    elif inst:
        bits.append(f"📅 Lắp/giao {views.fmt_date(inst)}")
    else:
        bits.append("📅 Chưa hẹn ngày lắp/giao")
    return "  ".join(bits)


def _digest_items(o: dict) -> list:
    """Hạng mục lines — what's left to make, one addressable number each
    ("138.2": đơn 138, its hạng mục 2), so a đơn with eight cửa can be reported one
    cửa at a time instead of all-or-nothing. Already-made hạng mục drop off the
    list but keep their number, so the rest never shift (the counter on the job
    header carries the progress). Doors carry kích thước + màu sắc on
    their own lines; phụ kiện/generic lines still get a line each, so a
    phụ-kiện-only đơn hàng never renders as a job with nothing in it. Orders
    with no snapshot rows at all fall back to the order's own description.
    Never prints a price — the group stays VND-free."""
    lines = []
    for sub_no, i in enumerate(store.order_items_for(o["id"]), 1):
        if i.get("made_at"):
            continue
        sl = i.get("so_luong") or 1
        qty = f" ×{sl}" if sl > 1 else ""
        no = f"{o['id']}.{sub_no}"
        if i.get("ngang_mm") and i.get("cao_mm"):
            lines.append(f"{no} 🚪 {views._door_desc(i)}{qty}")
            lines.append(f"       ↔ {i['ngang_mm']} × {i['cao_mm']}mm")
            if i.get("mau_sac"):
                lines.append(f"       🎨 Màu: {i['mau_sac']}")
        else:
            lines.append(f"{no} 🔧 {views._door_desc(i)}{qty}")
        if i.get("ghi_chu"):
            lines.append(f"       ✏️ {i['ghi_chu']}")
    return lines or [f"🚪 {_job_desc(o)}"]


def _digest_block(o: dict, today: str) -> str:
    """One job under its đơn id, everything the xưởng needs to cut metal —
    kích thước, màu sắc, ghi chú — so nobody has to open the CRM to start work."""
    done, total = store.item_make_counts(o["id"])
    head = f"【{o['id']}】 {o['customer_name']}"
    if done and total:
        head += f" · đã xong {done}/{total}"
    lines = [head, _digest_when(o, today)]
    lines.extend(_digest_items(o))
    lines.extend(_place_lines(o))
    return "\n".join(lines)


def _place_lines(o: dict, need_address: bool = False) -> list:
    """Đ/c lắp đặt (+ a Google Maps chỉ đường link the thợ tap), SĐT, ghi chú."""
    lines = []
    if o.get("address"):
        lines.append(f"📍 {o['address']}")
        if (url := views.maps_url(o["address"])) != o["address"]:
            lines.append(f"🧭 Chỉ đường: {url}")
    elif need_address:
        lines.append("📍 Chưa có địa chỉ lắp đặt — gọi khách hỏi")
    if o.get("phone"):
        lines.append(f"📞 {o['phone']}")
    if o.get("note"):
        lines.append(f"📝 {o['note']}")
    return lines


def _install_messages(today: str) -> list:
    """LẮP HÔM NAY — one message per đơn due on the wall today (or overdue and
    not yet lắp), whatever its production stage. The chờ-sản-xuất list drops a
    job the moment the xưởng says xong, so on lắp đặt day the group heard
    nothing about where to go. Same list as the Hôm nay "Lắp/giao hôm nay" card.
    Every hạng mục, so the thợ know what to load; never a price."""
    rows = store.orders_install_due(today)
    blocks = []
    for o in rows:
        lines = [f"🚚 {o['customer_name']}", _digest_when(o, today)]
        for i in store.order_items_for(o["id"]):
            sl = i.get("so_luong") or 1
            qty = f" ×{sl}" if sl > 1 else ""
            if i.get("ngang_mm") and i.get("cao_mm"):
                lines.append(f"🚪 {views._door_desc(i)}{qty} — {i['ngang_mm']}×{i['cao_mm']}mm")
            else:
                lines.append(f"🔧 {views._door_desc(i)}{qty}")
        if len(lines) == 2:
            lines.append(f"🚪 {_job_desc(o)}")
        lines.extend(_place_lines(o, need_address=True))
        blocks.append("\n".join(lines))
    if blocks:
        blocks[0] = (f"🚚 LẮP/GIAO HÔM NAY · {views.fmt_date(today)}\n"
                     f"{len(rows)} đơn đi lắp/giao\n📷 {views.INSTALL_SHOTS}\n{_DIGEST_RULE}\n" + blocks[0])
    return blocks


def _morning_texts(today: str) -> list:
    """What the group gets each morning (and from the /zalo send button): today's lắp đặt first
    (the thợ leave early), then the numbered chờ-sản-xuất list, whose "xong N"
    footer has to stay last."""
    return _install_messages(today) + _digest_messages(today)


def _digest_messages(today: str) -> list:
    """Chờ-sản-xuất list for the Zalo group — one message per job, so each one
    can be pinned, forwarded and replied to on its own instead of scrolling a
    single wall of text. Each job carries its đơn id, so "xong <id>" and
    "xong <id>.<M>" mean the same thing in every message ever sent."""
    rows = store.orders_for_digest(today)
    if not rows:
        return []
    blocks = [_digest_block(o, today) for o in rows]
    blocks[0] = (f"🔨 CHỜ SẢN XUẤT · {views.fmt_date(today)}\n"
                 f"{len(rows)} đơn cần làm\n{_DIGEST_RULE}\n" + blocks[0])
    first = rows[0]["id"]  # the footer's examples are real numbers from this list
    sub = next((n for n, i in enumerate(store.order_items_for(first), 1) if not i.get("made_at")), 1)
    blocks[-1] += (f"\n{_DIGEST_RULE}\n"
                   f"👉 Xong cả đơn nhắn: xong {first}\n"
                   f"👉 Xong 1 hạng mục nhắn: xong {first}.{sub}")
    return blocks


def _care_lists(today: str) -> tuple[list, list]:
    """Sales-side follow-ups: báo giá past the chase window + KH installs
    awaiting a review ask. Same store queries as the Hôm nay page, so chat
    and web can never disagree."""
    return store.quotes_to_chase(today), store.orders_review_due(today)


def _care_summary_text(chase: list, reviews: list, hint: bool) -> str:
    """💬 CHĂM SÓC KHÁCH section — names/product/days only, never VND."""
    if not (chase or reviews):
        return ""
    lines = ["💬 CHĂM SÓC KHÁCH"]
    if chase:
        lines.append(f"Nhắc báo giá ({len(chase)}):")
        for q in chase:
            lan = " — nhắc lần 2" if q["nudge_level"] == 2 else ""
            phone = q["zalo_phone"] or q["phone"] or ""
            lines.append(f"• {q['customer_name']} — {_job_desc(q)} — gửi {q['days_sent']} ngày{lan}"
                         + (f" — {phone}" if phone else ""))
    if reviews:
        lines.append(f"Xin đánh giá ({len(reviews)}):")
        for o in reviews:
            phone = o["zalo_phone"] or o["phone"] or ""
            lines.append(f"• {o['customer_name']} — {_job_desc(o)} — lắp/giao {views.fmt_date(o['install_date'])}"
                         + (f" — {phone}" if phone else ""))
    if hint:
        lines.append("Lấy tin nhắn mẫu, gõ: nhac")
    return "\n".join(lines)


def _care_replies(today: str) -> list:
    """'nhac' command: summary first, then one pure-draft message per khách —
    no headers, so the family can long-press → chuyển tiếp a draft straight
    into the customer chat without editing."""
    chase, reviews = _care_lists(today)
    if not (chase or reviews):
        return ["Không có khách nào cần nhắc hôm nay 🎉"]
    summary = _care_summary_text(chase, reviews, hint=False)
    replies = [summary + "\nGiữ từng tin bên dưới để chuyển tiếp cho khách:"]
    for q in chase:
        tpl = "quote_followup_2" if q["nudge_level"] == 2 else "quote_followup_1"
        replies.append(views.render(tpl, ten=q["customer_name"],
                                    san_pham=views.PRODUCT_LABELS.get(q["product"], "sản phẩm")))
    for o in reviews:
        replies.append(views.render("review_request", ten=o["customer_name"],
                                    san_pham=views.PRODUCT_LABELS.get(o["product"], "sản phẩm")))
    return replies


def _new_order_ping(order_id: int) -> None:
    """Instant group heads-up the moment a báo giá is chốt, so the xưởng sees the
    new job without waiting for the morning digest. Every hạng mục goes in, not
    just cửa — a phụ-kiện-only job (khóa, bình tích điện) and a legacy lump quote
    are ordinary work, and filtering on kích thước made both chốt in silence."""
    o = store.get_order(order_id)
    if not o:
        return
    items = store.order_items_for(order_id)
    if not items:
        return
    _bot_send(views.production_message_no_price(o, items))


def _check_bot_token(request: Request) -> None:
    token = request.headers.get("x-bot-token", "")
    if not BOT_TOKEN or not secrets.compare_digest(token, BOT_TOKEN):
        raise HTTPException(status_code=403)


@app.post("/bot/inbound")
async def bot_inbound(request: Request):
    """Zalo group message, forwarded by the bot sidecar. No cookie auth —
    server-to-server, same shared-secret pattern as /zalo/webhook."""
    _check_bot_token(request)
    payload = await request.json()
    text = (payload.get("text") or "").strip()
    name = payload.get("name") or ""
    # Which group the message came from: "main" (Hưng Thành Phát, production) or
    # "web" (Khách hàng qua web, customer care). Older bots don't send it → main.
    group = payload.get("group") or "main"
    today = store.today_vn()
    low = text.lower()

    production_cmd = bool(_XONG_RE.match(text)) or low in ("viec", "việc") or low.startswith("xong")
    if group == "web" and production_cmd:
        return {"reply": "Việc sản xuất (viec, xong) gõ trong nhóm Hưng Thành Phát nha."}
    if group == "main" and low in ("nhac", "nhắc"):
        return {"reply": "Chăm sóc khách (nhac) đã chuyển sang nhóm Khách hàng qua web."}

    m = _XONG_RE.match(text)
    if m:
        order_id = int(m.group(1))
        sub_no = int(m.group(2)) if m.group(2) else None
        o = store.get_order(order_id)
        if not o:
            return {"reply": f"Không thấy đơn {order_id}. Gõ: viec để xem bảng chờ sản xuất."}
        # "xong <N>" closes the sản xuất step only — đã lắp đặt/đã giao stays a
        # web-CRM action, so a stale digest number can never skip a stage.
        if o["stage"] != "cho_san_xuat":
            label = views.STAGE_LABELS.get(o["stage"], o["stage"])
            return {"reply": f"{o['customer_name']} — đã xong rồi ({label})."}
        who = f" ({name} báo)" if name else ""
        if sub_no is None:
            # Bare number = cả đơn, exactly as before. Nothing is left on the
            # tick list, so the đơn hàng page agrees with the group.
            store.set_all_items_made(order_id)
            store.set_order_stage(order_id, "dang_san_xuat")
            return {"reply": f"✅ {o['customer_name']} — {_job_desc(o)}: SẢN XUẤT XONG{who}"}
        items = store.order_items_for(order_id)
        item = items[sub_no - 1] if 0 < sub_no <= len(items) else None
        if not item:
            return {"reply": f"Không thấy hạng mục {order_id}.{sub_no}. Gõ: viec để xem bảng mới."}
        if item.get("made_at"):
            return {"reply": f"{o['customer_name']} — {views._door_desc(item)}: đã xong rồi."}
        store.set_item_made(item["id"])
        done = f"✅ {o['customer_name']} — {views._door_desc(item)}: XONG{who}"
        left = len(store.items_to_make(order_id))
        if left:
            return {"reply": f"{done}\nCòn {left} hạng mục — gõ: viec để xem bảng mới."}
        # Last hạng mục of the đơn: the job itself is now produced.
        store.set_order_stage(order_id, "dang_san_xuat")
        return {"reply": f"{done}\n🎉 Xong cả đơn {o['customer_name']} — SẢN XUẤT XONG."}

    if text.lower() in ("viec", "việc"):
        msgs = _digest_messages(today)  # the make board only; lắp đặt goes out each morning
        return {"replies": msgs} if msgs else {"reply": "Không có cửa nào chờ sản xuất 🎉"}

    if text.lower() in ("nhac", "nhắc"):
        replies = _care_replies(today)
        if len(replies) == 1:
            return {"reply": replies[0]}
        return {"replies": replies}

    if text.lower().startswith("xong"):
        return {"reply": "Gõ: xong <số đơn> cho cả đơn, hoặc xong <số đơn>.<hạng mục> cho 1 cửa "
                         "(VD: xong 138.2). Số đơn là số trong 【 】 ở bảng chờ sản xuất."}

    return {}


@app.get("/bot/digest")
def bot_digest_pull(request: Request):
    """Pulled once a day by the bot sidecar's morning schedule (DIGEST_HOUR/
    DIGEST_MINUTE) — lắp hôm nay (with đ/c lắp đặt + chỉ đường) and the
    chờ-sản-xuất work list + chăm sóc khách summary (quote
    nudges / review asks due). The work list carries kích thước/màu/ghi chú per
    hạng mục, so the xưởng needs nothing else in the morning message.

    `texts` (one message per job) goes to the main Hưng Thành Phát group, which is
    production only; `web_texts` (the chăm sóc khách summary) goes to the Khách
    hàng qua web group (Hughie, 12/11/2026). `text` is the production list joined,
    kept for an older bot container."""
    _check_bot_token(request)
    today = store.today_vn()
    chase, reviews = _care_lists(today)
    parts = _morning_texts(today)
    care = _care_summary_text(chase, reviews, hint=True)
    return {"texts": parts, "web_texts": [care] if care else [], "text": "\n\n".join(parts)}


@app.get("/bot/sla")
def bot_sla(request: Request, background_tasks: BackgroundTasks):
    """Pulled every minute by the bot sidecar: the lead callback check
    (store.evaluate_sla_tick). Owner alerts come back as web_texts for the
    Khách hàng qua web group (names and phones only, no VND). The 15-minute
    escalation goes from here straight to Hughie's Telegram, so it still fires
    when the Zalo session is down. While the AI answers Messenger, its leads never alert
    the group, and Hughie's reminder comes only once there's a number to call (07/12).
    The Messenger follow-ups ride the same minute, after the response (they wait on the model)."""
    _check_bot_token(request)
    background_tasks.add_task(_fb_follow_tick)
    texts = []
    for a in store.evaluate_sla_tick():
        if a["facebook"] and FB_BOT_REPLY and OPENROUTER_API_KEY and (a["type"] == "owner_alert" or not a["phone"]):
            continue
        who = a["name"] + (f" — 📞 {a['phone']}" if a["phone"] else "") + (" · Facebook" if a["facebook"] else "")
        if a["type"] == "owner_alert":
            todo = ("Trả lời khách trong Meta Business Suite (bot tự ghi nhận)" if a["facebook"] and not a["phone"]
                    else f"Gọi khách rồi bấm Nhận lead / Báo đã gọi: {LEADS_URL}")
            texts.append(f"⏰ {a['wait_minutes']} PHÚT CHƯA AI NHẬN KHÁCH\n👤 {who}\n→ {todo}")
        else:
            _telegram(f"🚨 Lead {a['wait_minutes']} phút chưa ai liên hệ\n{who}\n{LEADS_URL}")
    return {"web_texts": texts}


def _telegram(text: str) -> None:
    """Best-effort message to Hughie (@BaoBei09bot). Errors are swallowed whole:
    the bot token is part of the URL a requests error would quote."""
    if not (TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID):
        return
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                      json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=5)
    except Exception:
        pass


@app.get("/api/thu")
def api_thu(request: Request, tu: str = "", den: str = ""):
    """Money-in feed for Sổ Thu Chi (server-to-server, X-Thuchi-Token). Read-only:
    the Thu app shows these rows badged 'CRM' and never edits them — công nợ
    corrections stay a CRM action, and this is fetched live so they show up at once."""
    token = request.headers.get("x-thuchi-token", "")
    if not THUCHI_TOKEN or not secrets.compare_digest(token, THUCHI_TOKEN):
        raise HTTPException(status_code=403)
    if not (_DATE_RE.match(tu) and _DATE_RE.match(den)):
        raise HTTPException(status_code=400, detail="tu/den phải là YYYY-MM-DD")
    return {"thu": store.thu_between(tu, den)}


def _thuchi_gate(request: Request) -> None:
    """Gate for the routes that let Sổ Thu Chi see who owes and take a payment off
    them: the token AND a direct call over the Docker network. Caddy adds
    X-Forwarded-For to everything from the internet, so a leaked token alone
    still can't read the debt list or move money from outside."""
    token = request.headers.get("x-thuchi-token", "")
    if (not THUCHI_TOKEN or not secrets.compare_digest(token, THUCHI_TOKEN)
            or request.headers.get("x-forwarded-for")):
        raise HTTPException(status_code=403)


@app.get("/api/no")
def api_no(request: Request):
    """Everyone still owing (KH đơn + ĐL) for Sổ Thu Chi's "trừ nợ" picker."""
    _thuchi_gate(request)
    return {"no": store.open_debts()}


_REF_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


@app.post("/api/no/tra")
def api_no_tra(request: Request, target: str = Form(""), kind: str = Form("thanh_toan"),
               amount_vnd: str = Form(""), method: str = Form(""), pay_date: str = Form(""),
               note: str = Form(""), ref: str = Form("")):
    """Sổ Thu Chi records a khách's payment here after a person picked the right
    đơn / đại lý on its "trừ nợ" screen. Same rows as the CRM's own forms."""
    _thuchi_gate(request)
    amount = _parse_vnd(amount_vnd)
    if not (amount and _DATE_RE.match(pay_date) and _REF_RE.match(ref)):
        raise HTTPException(status_code=400, detail="Thiếu số tiền, ngày hoặc ref")
    done = store.pay_from_thuchi(target, kind if kind in ("coc", "thanh_toan") else "thanh_toan",
                                 amount, pay_date, method[:40], note[:300], ref)
    if done is None:
        raise HTTPException(status_code=404, detail="Không còn khoản nợ này")
    return done


@app.get("/zalo/bot/qr")
def zalo_bot_qr(request: Request, acc: str = ""):
    if r := _guard(request):
        return r
    url = BOT_DM_URL if acc == "dm" else BOT_URL
    if not url:
        raise HTTPException(status_code=404)
    try:
        resp = requests.get(f"{url}/qr", timeout=3)
        resp.raise_for_status()
    except Exception:
        raise HTTPException(status_code=404)
    return Response(content=resp.content, media_type="image/png")


@app.post("/zalo/bot/gui")
def zalo_bot_send_digest(request: Request):
    if r := _guard(request):
        return r
    _bot_send_many(_morning_texts(store.today_vn()))
    return RedirectResponse("/zalo", status_code=303)

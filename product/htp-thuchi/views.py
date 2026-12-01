"""Server-rendered HTML for Sổ Thu Chi (same pattern as htp-crm/views.py: inline
HTML strings, no template engine). 100% Vietnamese, phone-first: single column,
>=48px touch targets, fixed bottom nav.

North star is "nhập 10 giây" — the quick-entry form sits at the top of the day
view, opens focused on the amount, and needs one tap to save. Everything else on
the page is reading, not writing.
"""
import hashlib
import html
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins

from store import ANH_TU_VND, METHOD_LABELS, METHODS, thieu_anh


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


# ---- asset fingerprint (same trick as the CRM) --------------------------------
# New bytes => new URL => guaranteed miss in both the HTTP cache and the service
# worker cache, so a deploy can never leave a phone on stale CSS.
def _asset_fingerprint() -> str:
    h = hashlib.sha256()
    static = Path(__file__).parent / "static"
    for name in ("app.css", "app.js"):
        try:
            h.update((static / name).read_bytes())
        except OSError:  # missing file shouldn't take the app down
            h.update(name.encode())
    return h.hexdigest()[:10]


ASSET_V = _asset_fingerprint()
CSS_URL = f"/static/app.css?v={ASSET_V}"
JS_URL = f"/static/app.js?v={ASSET_V}"

# Inline SVG favicon — teal "TC" tile, matching the PWA icons. Data URI so
# /favicon.ico never 404s and no extra request is made.
FAVICON = (
    "<link rel=\"icon\" href=\"data:image/svg+xml,"
    "%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2032%2032'%3E"
    "%3Crect%20width='32'%20height='32'%20rx='6'%20fill='%230e6866'/%3E"
    "%3Ctext%20x='16'%20y='23'%20font-family='Arial,sans-serif'%20font-size='15'"
    "%20font-weight='bold'%20fill='%23fff'%20text-anchor='middle'%3ETC%3C/text%3E"
    "%3C/svg%3E\">"
)

PWA_HEAD = (
    '<link rel="manifest" href="/manifest.webmanifest">'
    '<meta name="theme-color" content="#0e6866">'
    '<meta name="mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-status-bar-style" content="default">'
    '<meta name="apple-mobile-web-app-title" content="Thu Chi">'
    '<link rel="apple-touch-icon" href="/static/icons/apple-touch-icon.png">'
    "<script>if('serviceWorker' in navigator){"
    "addEventListener('load',function(){navigator.serviceWorker.register('/sw.js')})}</script>"
)

_FONT_PRELOAD = (
    '<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-regular.woff2"'
    ' as="font" type="font/woff2" crossorigin>'
    '<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-600.woff2"'
    ' as="font" type="font/woff2" crossorigin>'
)

_MONTHS_VI = ["", "tháng 1", "tháng 2", "tháng 3", "tháng 4", "tháng 5", "tháng 6",
              "tháng 7", "tháng 8", "tháng 9", "tháng 10", "tháng 11", "tháng 12"]
_WEEKDAYS_VI = ["Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật"]

# CRM payment kinds -> what the family calls them.
_CRM_KIND_LABELS = {"coc": "đặt cọc", "thanh_toan": "thanh toán"}


def fmt_vnd(n) -> str:
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ".") + "đ"


def fmt_date(d) -> str:
    """'2026-07-23' -> '23/07/2026'."""
    if not d:
        return "—"
    p = str(d)[:10].split("-")
    return f"{p[2]}/{p[1]}/{p[0]}" if len(p) == 3 else esc(d)


def _shift_day(day: str, delta: int) -> str:
    return (datetime.strptime(day, "%Y-%m-%d") + timedelta(days=delta)).strftime("%Y-%m-%d")


def _shift_month(month: str, delta: int) -> str:
    y, m = int(month[:4]), int(month[5:7])
    total = y * 12 + (m - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def _day_title(day: str) -> str:
    d = datetime.strptime(day, "%Y-%m-%d")
    return f"{_WEEKDAYS_VI[d.weekday()]}, {d.day} {_MONTHS_VI[d.month]} {d.year}"


def page(title: str, body: str, active: str = "", user: str = "", doc_title: str = "") -> str:
    """``title`` is the top-bar label; ``doc_title`` is the browser/tab title when
    the two should differ (the day view brands the bar "Sổ Thu Chi" but the tab
    should say which screen it is)."""
    tabs = [("/ngay", "Hôm nay"), ("/thang", "Tháng"), ("/cong", "Chấm công"), ("/luong", "Lương")]
    links = "".join(
        f'<a href="{href}" class="{"on" if href == active else ""}">{label}</a>'
        for href, label in tabs
    )
    who = f'<span class="who">{esc(user)}</span>' if user else ""
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(doc_title or title)} — Sổ Thu Chi</title>
{_FONT_PRELOAD}
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}{PWA_HEAD}</head>
<body>
<div class="top">{esc(title)}<span>{who} <a href="/logout" onclick="event.preventDefault();document.getElementById('lo').submit()">Thoát</a></span></div>
<form id="lo" method="post" action="/logout" hidden></form>
<div class="wrap">{body}</div>
<nav class="nav">{links}</nav>
<script src="{JS_URL}"></script>
</body></html>"""


def login_page(error: str = "") -> str:
    """Đăng nhập. The password field turns off every keyboard "helper" on purpose:
    the family types on phones with a Vietnamese IME, and autocapitalize/autocorrect
    silently mangling the first character is indistinguishable from a wrong password.
    autocomplete=current-password lets the phone remember it so they stop retyping."""
    messages = {
        "1": "Sai mật khẩu, thử lại nhé.",
        "cho": "Sai nhiều lần quá — đợi một phút rồi thử lại nhé.",
    }
    msg = messages.get(error, "")
    err = f'<div class="callout callout-danger">{msg}</div>' if msg else ""
    body = f"""
<div class="card login-card">
  <div class="login-brand">Hưng Thành Phát</div>
  <div class="login-sub">Sổ Thu Chi</div>
  {err}
  <form method="post" action="/login">
    <label>Mật khẩu của bạn</label>
    <input name="password" type="password" autofocus
           autocapitalize="none" autocorrect="off" spellcheck="false"
           autocomplete="current-password">
    <button class="btn big mt-4">Đăng nhập</button>
  </form>
</div>"""
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Đăng nhập — Sổ Thu Chi</title>
{_FONT_PRELOAD}
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}{PWA_HEAD}</head>
<body><div class="wrap">{body}</div></body></html>"""


def _seg_kind(name: str, current: str, small: bool = False) -> str:
    """Thu/Chi toggle. Defaults to Chi: tiền khách trả already arrives from the
    CRM, so what the family actually types in all day is money going out."""
    cls = "seg money small" if small else "seg money"
    out = [f'<div class="{cls}">']
    for value, label in (("chi", "Chi ↑"), ("thu", "Thu ↓")):
        checked = " checked" if current == value else ""
        out.append(
            f'<label><input type="radio" name="{name}" value="{value}"{checked}>'
            f"<span>{label}</span></label>"
        )
    out.append("</div>")
    return "".join(out)


def _seg_method(name: str, current: str) -> str:
    out = ['<div class="seg small">']
    for value in METHODS:
        checked = " checked" if current == value else ""
        out.append(
            f'<label><input type="radio" name="{name}" value="{value}"{checked}>'
            f"<span>{esc(METHOD_LABELS[value])}</span></label>"
        )
    out.append("</div>")
    return "".join(out)


# Microphone glyph for "nói để nhập", inline so it costs no request.
_MIC = ('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor"'
        ' stroke-width="2" stroke-linecap="round" aria-hidden="true">'
        '<rect x="9" y="3" width="6" height="11" rx="3"/>'
        '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg>')

_CAM = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor"'
        ' stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.5"/></svg>')


def _cam(text: str, auto: bool = False) -> str:
    """Ảnh biên nhận: a file input dressed as a button. No ``capture``, so the
    phone offers the camera or the thư viện (the kế toán gets photos over Zalo).
    ``auto`` sends as soon as a photo is picked (app.js); otherwise Lưu does."""
    return (f'<label class="cam">{_CAM}<span>{text}</span><input type="file" name="anh"'
            f' accept="image/*" multiple{" data-auto" if auto else ""}></label>')


_DAY_ERRORS = {
    "so-tien": "Chưa nhập số tiền — gõ số rồi lưu nhé.",
    "anh": "Đã lưu vào sổ, nhưng ảnh không đọc được — bấm Sửa ở dòng đó để chụp lại.",
}


def _quick_form(day: str, error: str = "", voice: dict | None = None, stt: bool = False) -> str:
    """The hero. Amount first and autofocused, one tap to save. ``voice`` is a
    spoken line already parsed (app._parse_noi): the form comes back filled in
    and waits for a glance and a tap on Lưu — it never saves itself. The mic
    stays hidden until app.js finds speech recognition on the phone."""
    err = (f'<div class="callout callout-danger">{_DAY_ERRORS[error]}</div>'
           if error in _DAY_ERRORS else "")
    v = voice or {}
    amount = f"{v['amount']:,}".replace(",", ".") if v.get("amount") else ""
    # What was heard goes in Nội dung as said, for the person to trim or fix there.
    said = v.get("heard", "")
    said = said[:1].upper() + said[1:]
    heard = "Chưa rõ Thu hay Chi: bấm chọn rồi Lưu." if v and not v.get("kind") else ""
    warn = " callout-warn" if heard else ""
    return f"""
<form class="quick" method="post" action="/them" enctype="multipart/form-data">
  <input type="hidden" name="ngay" value="{esc(day)}">
  {err}
  <div class="amount-row">
    <input class="amount money" name="so_tien" inputmode="numeric" autocomplete="off"
           placeholder="0" value="{esc(amount)}"{'' if amount else ' autofocus'} aria-label="Số tiền">
    <button type="button" id="mic" class="mic" hidden aria-label="Nói để nhập"{' data-stt' if stt else ''}>{_MIC}</button>
  </div>
  <div id="mic-msg" class="callout{warn}" aria-live="polite"{'' if heard else ' hidden'}>{heard}</div>
  {_seg_kind("kind", v.get("kind", "chi"))}
  <label for="mo_ta">Nội dung</label>
  <input id="mo_ta" name="mo_ta" autocomplete="off" value="{esc(said)}"
         placeholder="Mua tôn, đổ xăng, tiền điện…">
  <label>Hình thức</label>
  {_seg_method("hinh_thuc", v.get("method", "tien_mat"))}
  {_cam("Chụp ảnh biên nhận")}
  <button class="btn big mt-4">Lưu vào sổ</button>
  <div class="hint">Thu tiền khách: bấm Lưu rồi chọn đúng người còn nợ — tiền trừ thẳng
  vào công nợ bên CRM. Tiền ghi bên CRM cũng tự hiện ở đây, không cần nhập lại.</div>
</form>"""


def _totals_html(totals: dict) -> str:
    return f"""
<div class="totals">
  <div class="t thu"><div class="n">{fmt_vnd(totals['thu'])}</div><div class="lbl">Thu</div></div>
  <div class="t chi"><div class="n">{fmt_vnd(totals['chi'])}</div><div class="lbl">Chi</div></div>
  <div class="t net"><div class="n">{fmt_vnd(totals['con_lai'])}</div><div class="lbl">Còn lại</div></div>
</div>"""


def _methods_html(methods: list) -> str:
    if not methods:
        return ""
    chips = "".join(
        f'<span class="m">{esc(m["label"])}: {fmt_vnd(m["total"])}</span>' for m in methods
    )
    return f'<div class="methods">{chips}</div>'


def _entry_line(e: dict) -> str:
    """A manual row: description, who wrote it, amount, and a sửa link. A Chi big
    enough to need a biên nhận says so until it has a photo (store.thieu_anh)."""
    who = e.get("updated_by") or e.get("created_by") or ""
    stamp = f" · {esc(who)}" if who else ""
    edited = " · đã sửa" if e.get("updated_by") else ""
    if e.get("anh"):
        edited += f' · <a class="anh-n" href="/sua/{e["id"]}">{e["anh"]} ảnh</a>'
    elif thieu_anh(e):
        edited += f' <a class="tag warn" href="/sua/{e["id"]}">Thiếu biên nhận</a>'
    desc = esc(e["description"]) or '<span class="dim">(không ghi nội dung)</span>'
    sign = "+" if e["kind"] == "thu" else "−"
    return f"""
<div class="line {e['kind']}">
  <div class="body">
    <div class="desc">{desc}</div>
    <div class="meta">{esc(METHOD_LABELS.get(e['method'], ''))}{stamp}{edited}</div>
  </div>
  <div class="amt">{sign}{fmt_vnd(e['amount_vnd'])}</div>
  <a class="edit" href="/sua/{e['id']}">Sửa</a>
</div>"""


def _crm_line(p: dict) -> str:
    """A CRM row: read-only here. Corrections happen in the CRM (đơn hàng / công
    nợ), and this app re-reads live, so there is deliberately no Sửa link."""
    kind = _CRM_KIND_LABELS.get(p.get("kind"), "thanh toán")
    name = esc(p.get("name") or "Khách")
    return f"""
<div class="line thu">
  <div class="body">
    <div class="desc"><span class="tag">CRM</span>{name}</div>
    <div class="meta">{esc(kind)}</div>
  </div>
  <div class="amt">+{fmt_vnd(p['amount_vnd'])}</div>
</div>"""


def _luong_line(p: dict) -> str:
    """Lương thợ for the month, read live from the bảng lương: no Sửa link here,
    a wrong number is fixed on the bảng lương and shows on the next refresh."""
    m, y = int(p["month"][5:7]), p["month"][:4]
    ung = f" · gồm {fmt_vnd(p['advance_vnd'])} đã ứng trong tháng" if p["advance_vnd"] else ""
    return f"""
<div class="line chi">
  <div class="body">
    <div class="desc"><span class="tag">LƯƠNG</span>Trả lương thợ tháng {m}/{y}</div>
    <div class="meta">{p["people"]} người{ung}</div>
  </div>
  <div class="amt">−{fmt_vnd(p['amount_vnd'])}</div>
  <a class="edit" href="/luong?thang={p['month']}">Xem</a>
</div>"""


def day_page(day: str, entries: list, crm_rows: list, crm_error: str, totals: dict,
             methods: list, user: str, error: str = "", voice: dict | None = None,
             stt: bool = False, luong: list = ()) -> str:
    prev_d, next_d = _shift_day(day, -1), _shift_day(day, 1)
    nav = f"""
<div class="daynav">
  <a href="/ngay?ngay={prev_d}" aria-label="Ngày trước">‹</a>
  <form method="get" action="/ngay">
    <input type="date" name="ngay" value="{esc(day)}" onchange="this.form.submit()">
  </form>
  <a href="/ngay?ngay={next_d}" aria-label="Ngày sau">›</a>
</div>"""
    warn = f'<div class="callout callout-warn">{esc(crm_error)}</div>' if crm_error else ""
    # CRM rows first: they're the money that already came in, and the family reads
    # the day top-down. Manual entries follow, newest first.
    lines = ("".join(_crm_line(p) for p in crm_rows) + "".join(_luong_line(p) for p in luong)
             + "".join(_entry_line(e) for e in entries))
    if not lines:
        lines = '<div class="empty">Chưa ghi gì cho ngày này.</div>'
    body = f"""
{_quick_form(day, error, voice, stt)}
{nav}
<h2>{esc(_day_title(day))}</h2>
{_totals_html(totals)}
{_methods_html(methods)}
{warn}
{lines}"""
    return page("Sổ Thu Chi", body, active="/ngay", user=user, doc_title="Hôm nay")


_TRU_NO_ERRORS = {
    "mang": "Chưa chắc đã ghi được (mạng chập chờn). Bấm lại đúng người đó — nếu lần "
            "trước đã vào CRM thì không bị trừ hai lần.",
    "het-no": "Khoản nợ đó không còn bên CRM (đã trả đủ hoặc vừa bị xoá). Chọn lại nhé.",
    "crm": "CRM chưa nhận khoản này. Thử lại sau, hoặc ghi vào sổ thường.",
}


def _hidden(**fields) -> str:
    return "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in fields.items())


def _debtor(row: dict, amount: int) -> str:
    """One đơn / đại lý to pick. Everything that tells two "anh Tuấn" apart is on
    the card, and the button names the person again in its confirm."""
    place = " · ".join(x for x in (esc(row.get("address") or ""),
                                   f"SĐT …{esc(row['phone_tail'])}" if row.get("phone_tail") else "")
                       if x)
    if row.get("type") == "DL":
        what = "Công nợ đại lý"
    else:
        what = f"Đơn {fmt_date(row.get('chot_date'))}"
        what += f": {esc(row['description'])}" if row.get("description") else ""
        what += f" · tổng {fmt_vnd(row.get('value_vnd'))}, đã trả {fmt_vnd(row.get('paid_vnd'))}"
    after = row["balance_vnd"] - amount
    # du_vnd: amounts the CRM takes as trả đủ, rounding the đơn down (bớt lẻ)
    rest = (f"trả đủ (bớt lẻ {fmt_vnd(after)})" if amount in row.get("du_vnd", ())
            else f"còn {fmt_vnd(after)}" if after >= 0 else f"trả dư {fmt_vnd(-after)}")
    ask = f"Trừ {fmt_vnd(amount)} vào nợ của {row.get('name')}"
    ask += f" — {row['address']}?" if row.get("address") else "?"
    tag = '<span class="tag">ĐL</span>' if row.get("type") == "DL" else ""
    return f"""
<div class="line">
  <div class="body">
    <div class="desc">{tag}{esc(row.get("name") or "Khách")}</div>
    <div class="meta">{place}</div>
    <div class="meta">{what}</div>
    <div class="meta">Còn nợ <b>{fmt_vnd(row["balance_vnd"])}</b> → {rest}</div>
  </div>
  <button class="btn pick" name="target" value="{esc(row["target"])}"
          data-confirm="{esc(ask)}">Trừ nợ</button>
</div>"""


def tru_no_page(day: str, amount: int, method: str, mo_ta: str, q: str, matches: list,
                everyone: list, crm_error: str, coc: bool, ref: str, user: str,
                error: str = "") -> str:
    """Thu tiền khách: pick whose nợ this comes off. Nothing is written yet —
    "Trừ nợ" writes it to the CRM, "ghi vào sổ thường" keeps it in this sổ."""
    keep = {"ngay": day, "so_tien": amount, "hinh_thuc": method, "mo_ta": mo_ta, "ref": ref}
    err = (f'<div class="callout callout-danger">{_TRU_NO_ERRORS[error]}</div>'
           if error in _TRU_NO_ERRORS else "")
    warn = f'<div class="callout callout-warn">{esc(crm_error)}</div>' if crm_error else ""
    if matches:
        head = f"Khớp với “{esc(q)}”"
    elif q.strip() and everyone:
        head = f"Không thấy ai tên “{esc(q)}” — tất cả người còn nợ"
    else:
        head = "Tất cả người còn nợ"
    cards = ("".join(_debtor(r, amount) for r in (matches or everyone))
             or '<div class="empty">Không ai còn nợ bên CRM.</div>')
    see_all = (f'<a class="more" href="/tru-no?{esc(urlencode({**keep, "q": ""}))}">'
               f"Xem tất cả người còn nợ ({len(everyone)})</a>"
               if matches and len(everyone) > len(matches) else "")
    loai = "".join(
        f'<label><input type="radio" name="loai" value="{v}"{" checked" if (v == "coc") == coc else ""}>'
        f"<span>{label}</span></label>"
        for v, label in (("thanh_toan", "Thanh toán"), ("coc", "Đặt cọc")))
    said = f" · “{esc(mo_ta)}”" if mo_ta else ""
    body = f"""
<div class="quick">
  <div class="pay-amt">+{fmt_vnd(amount)}</div>
  <div class="hint center">{esc(METHOD_LABELS.get(method, ""))} · {fmt_date(day)}{said}</div>
</div>
{err}{warn}
<form method="post" action="/tru-no">
  {_hidden(**keep)}
  <label>Khoản này là</label>
  <div class="seg small">{loai}</div>
  <h2>{head}</h2>
  {cards}
</form>
{see_all}
<form class="row" method="get" action="/tru-no">
  {_hidden(**keep)}
  <input name="q" value="{esc(q)}" placeholder="Tìm tên, khu vực…" aria-label="Tìm người còn nợ">
  <button class="btn done" style="flex:0 0 auto">Tìm</button>
</form>
<form method="post" action="/them" class="mt-4">
  {_hidden(kind="thu", so_tien=amount, ngay=day, hinh_thuc=method, mo_ta=mo_ta, khong_tru=1)}
  <button class="btn done wide">Không phải khách nợ — ghi vào sổ thường</button>
</form>
<a class="btn done wide mt-2" href="/ngay?ngay={esc(day)}">Huỷ, không ghi gì</a>"""
    return page("Thu tiền khách", body, active="/ngay", user=user)


def month_page(month: str, rows: list, totals: dict, methods: list, crm_error: str,
               user: str, missing: list = ()) -> str:
    from store import today_vn

    today = today_vn()
    prev_m, next_m = _shift_month(month, -1), _shift_month(month, 1)
    nav = f"""
<div class="daynav">
  <a href="/thang?thang={prev_m}" aria-label="Tháng trước">‹</a>
  <form method="get" action="/thang">
    <input type="month" name="thang" value="{esc(month)}" onchange="this.form.submit()">
  </form>
  <a href="/thang?thang={next_m}" aria-label="Tháng sau">›</a>
</div>"""
    warn = f'<div class="callout callout-warn">{esc(crm_error)}</div>' if crm_error else ""
    trs = []
    for r in rows:
        d = datetime.strptime(r["day"], "%Y-%m-%d")
        thu = f'<td class="thu">{fmt_vnd(r["thu"])}</td>' if r["thu"] else '<td class="zero">—</td>'
        chi = f'<td class="chi">{fmt_vnd(r["chi"])}</td>' if r["chi"] else '<td class="zero">—</td>'
        net = fmt_vnd(r["con_lai"]) if (r["thu"] or r["chi"]) else "—"
        net_cls = "" if (r["thu"] or r["chi"]) else ' class="zero"'
        today_cls = ' class="today"' if r["day"] == today else ""
        trs.append(
            f'<tr{today_cls}><td><a href="/ngay?ngay={r["day"]}">{d.day}/{d.month}</a></td>'
            f'{thu}{chi}<td{net_cls}>{net}</td></tr>'
        )
    table = f"""
<table class="ledger">
  <tr><th>Ngày</th><th>Thu</th><th>Chi</th><th>Còn lại</th></tr>
  {''.join(trs)}
</table>"""
    # The kế toán's to-do: each Chi still waiting for its biên nhận, oldest first.
    thieu = ""
    if missing:
        items = "".join(
            f'<a href="/sua/{e["id"]}">{fmt_date(e["entry_date"])[:5]} · '
            f'{esc(e["description"]) or "(không ghi nội dung)"} · {fmt_vnd(e["amount_vnd"])}</a>'
            for e in reversed(missing))
        thieu = (f'<div class="callout callout-warn thieu"><b>{len(missing)} khoản chi từ '
                 f'{fmt_vnd(ANH_TU_VND)} chưa có ảnh biên nhận</b>{items}</div>')
    body = f"""
{nav}
<h2>Tháng {int(month[5:7])}/{month[:4]}</h2>
{_totals_html(totals)}
{_methods_html(methods)}
{warn}
{thieu}
{table}"""
    return page("Theo tháng", body, active="/thang", user=user)


def edit_page(entry: dict, user: str, photos: list = (), error: str = "") -> str:
    amount = f"{int(entry['amount_vnd']):,}".replace(",", ".")
    who = entry.get("created_by") or "—"
    stamp = f"Ghi bởi {esc(who)} · {fmt_date(entry.get('created_at'))}"
    if entry.get("updated_by"):
        stamp += f" · sửa lần cuối bởi {esc(entry['updated_by'])}"
    body = f"""
<form class="quick" method="post" action="/sua/{entry['id']}">
  <input class="amount money" name="so_tien" inputmode="numeric" autocomplete="off"
         value="{esc(amount)}" autofocus aria-label="Số tiền">
  {_seg_kind("kind", entry["kind"])}
  <label for="mo_ta">Nội dung</label>
  <input id="mo_ta" name="mo_ta" autocomplete="off" value="{esc(entry['description'])}">
  <label for="ngay">Ngày</label>
  <input id="ngay" type="date" name="ngay" value="{esc(entry['entry_date'])}">
  <label>Hình thức</label>
  {_seg_method("hinh_thuc", entry["method"])}
  <button class="btn big mt-4">Lưu thay đổi</button>
  <div class="hint">{stamp}</div>
</form>
<h2>Ảnh biên nhận</h2>
{_photos_html(entry, photos, error)}
<div class="row">
  <a class="btn done" href="/ngay?ngay={esc(entry['entry_date'])}">Quay lại</a>
  <form method="post" action="/xoa/{entry['id']}" style="flex:1;display:flex"
        data-confirm="Xoá dòng này khỏi sổ?">
    <button class="btn danger">Xoá</button>
  </form>
</div>"""
    return page("Sửa dòng", body, active="/ngay", user=user)


def _photos_html(entry: dict, photos: list, error: str) -> str:
    """The row's ảnh biên nhận: tap one to open it full size (a new tab, so an
    iPhone home-screen app keeps its way back), Xoá ảnh under each, then a button
    that sends a new photo the moment it is picked."""
    err = ('<div class="callout callout-danger">Ảnh không đọc được — chụp lại, hoặc chọn '
           'ảnh JPG / PNG.</div>' if error == "anh" else "")
    figs = "".join(
        f'<figure><a href="/anh/{p["id"]}" target="_blank" rel="noopener">'
        f'<img src="/anh/{p["id"]}" alt="Ảnh biên nhận {i}" loading="lazy"></a>'
        f'<figcaption><span>{esc(p["created_by"]) or "—"} · {fmt_date(p["created_at"])}</span>'
        f'<form method="post" action="/anh/xoa/{p["id"]}" data-confirm="Xoá ảnh này?">'
        f'<button class="linkbtn">Xoá ảnh</button></form></figcaption></figure>'
        for i, p in enumerate(photos, 1))
    grid = f'<div class="anh">{figs}</div>' if figs else ""
    text = "Thêm ảnh" if photos else "Chụp ảnh biên nhận"
    return f"""{err}{grid}
<form method="post" action="/anh/them/{entry['id']}" enctype="multipart/form-data">
  {_cam(text, auto=True)}
</form>"""


# ---- chấm công + bảng lương ---------------------------------------------------
_CONG_CHOICES = (("0", "Nghỉ"), ("0.5", "½"), ("1", "1"), ("1.5", "1½"), ("2", "2"))


def fmt_cong(c) -> str:
    """31.0 -> '31', 28.5 -> '28,5' (dấu phẩy, as written on paper)."""
    return f"{float(c):g}".replace(".", ",")


def _num(n) -> str:
    """Paper style: '9.920.000', no đ, blank for 0 so the eye finds the real numbers."""
    return f"{int(n):,}".replace(",", ".") if n else ""


def _money_input(name: str, value: int, label: str, placeholder: str = "") -> str:
    return (f'<label>{label}<input class="money" name="{name}" inputmode="numeric" '
            f'autocomplete="off" value="{_num(value)}" placeholder="{placeholder}"></label>')


def _month_nav(path: str, month: str) -> str:
    return f"""
<div class="daynav">
  <a href="{path}?thang={_shift_month(month, -1)}" aria-label="Tháng trước">‹</a>
  <form method="get" action="{path}">
    <input type="month" name="thang" value="{esc(month)}" onchange="this.form.submit()">
  </form>
  <a href="{path}?thang={_shift_month(month, 1)}" aria-label="Tháng sau">›</a>
</div>"""


_NO_WORKERS = '<div class="empty">Chưa có thợ nào.<br><a class="more" href="/tho">+ Thêm thợ</a></div>'


def cong_page(day: str, workers: list, saved: dict, user: str) -> str:
    nav = f"""
<div class="daynav">
  <a href="/cong?ngay={_shift_day(day, -1)}" aria-label="Ngày trước">‹</a>
  <form method="get" action="/cong">
    <input type="date" name="ngay" value="{esc(day)}" onchange="this.form.submit()">
  </form>
  <a href="/cong?ngay={_shift_day(day, 1)}" aria-label="Ngày sau">›</a>
</div>"""
    if not workers:
        return page("Chấm công", nav + _NO_WORKERS, active="/cong", user=user)
    if saved:
        last = max(saved.values(), key=lambda r: r["updated_at"])
        status = (f'<div class="hint mt-2">Đã chấm · {esc(last["updated_by"])} lúc '
                  f'{esc(last["updated_at"][11:16])}</div>')
    else:
        status = ('<div class="callout">Ngày này chưa chấm. Mọi người đang để 1 công: '
                  'chỉ sửa người nghỉ hoặc tăng ca rồi bấm Lưu.</div>')
    # Unchấm day: everyone 1 công, the common case. A day already chấm: a thợ
    # with no row wasn't there yet (added later), so 0.
    default = "0" if saved else "1"
    cards = []
    for w in workers:
        cur = f"{saved[w['id']]['cong']:g}" if w["id"] in saved else default
        segs = "".join(
            f'<label><input type="radio" name="c{w["id"]}" value="{v}"'
            f'{" checked" if v == cur else ""}><span>{lbl}</span></label>'
            for v, lbl in _CONG_CHOICES)
        cards.append(f'<div class="cong"><div class="ten">{esc(w["name"])}</div>'
                     f'<div class="seg small">{segs}</div></div>')
    body = f"""
{nav}
<h2>{_day_title(day)}</h2>
{'' if saved else status}
<form method="post" action="/cong">
  <input type="hidden" name="ngay" value="{esc(day)}">
  {''.join(cards)}
  <button class="btn big mt-3">Lưu chấm công</button>
  {status if saved else ''}
</form>
<a class="more mt-3" href="/tho">Thêm / sửa danh sách thợ</a>"""
    return page("Chấm công", body, active="/cong", user=user)


def luong_page(month: str, rows: list, user: str) -> str:
    nav = _month_nav("/luong", month)
    if not rows:
        return page("Bảng lương", nav + _NO_WORKERS, active="/luong", user=user)
    advance = sum(r["advance_vnd"] for r in rows)
    ung = f'<div class="methods"><span class="m">Đã ứng {fmt_vnd(advance)}</span></div>' if advance else ""
    cards = []
    for n, r in enumerate(rows, 1):
        i = r["worker_id"]
        cards.append(f"""
<div class="card pay">
  <div class="pay-head"><span>{n}. {esc(r["name"])}</span><b>{fmt_vnd(r["con"])}</b></div>
  <div class="meta">{fmt_cong(r["cong"])} công · {r["ngay"]} ngày ăn · công {fmt_vnd(r["earned"])} · ăn {fmt_vnd(r["meals"])}</div>
  <div class="grid2">
    {_money_input(f"l{i}", r["day_wage_vnd"], "Lương/ngày")}
    {_money_input(f"a{i}", r["meal_vnd"], "Tiền ăn/ngày")}
    {_money_input(f"u{i}", r["advance_vnd"], "Đã ứng")}
    {_money_input(f"m{i}", r["meals_override"], "Tiền ăn cả tháng", f"tự tính {_num(r['meals_auto']) or 0}")}
  </div>
  <label>Giữ<input name="g{i}" autocomplete="off" value="{esc(r["note"])}"></label>
</div>""")
    body = f"""
{nav}
<h2>Bảng lương tháng {int(month[5:7])}/{month[:4]}</h2>
<div class="totals">
  <div class="t"><div class="n">{fmt_vnd(sum(r["earned"] for r in rows))}</div><div class="lbl">Tiền công</div></div>
  <div class="t"><div class="n">{fmt_vnd(sum(r["meals"] for r in rows))}</div><div class="lbl">Tiền ăn</div></div>
  <div class="t net"><div class="n">{fmt_vnd(sum(r["con"] for r in rows))}</div><div class="lbl">Còn phải trả</div></div>
</div>
{ung}
<a class="btn done wide" href="/luong/excel?thang={month}">In bảng lương (tải Excel)</a>
<a class="more center" href="/luong/in?thang={month}">hoặc in thẳng từ trình duyệt</a>
<form method="post" action="/luong" class="mt-3">
  <input type="hidden" name="thang" value="{esc(month)}">
  {''.join(cards)}
  <button class="btn big mt-3">Lưu bảng lương</button>
  <div class="hint mt-2">Còn lại = công × lương/ngày − ứng + tiền ăn. Chủ nhật chấm 1 công nhưng
  không tính ăn; đi đủ mọi ngày làm thì ăn 26 ngày. Gõ "Tiền ăn cả tháng" để thay số tự tính.
  Số tính lại sau khi Lưu. Đổi lương tháng này thì các tháng sau chưa lưu cũng theo mức mới.</div>
</form>
<a class="more mt-3" href="/tho">Thêm / sửa danh sách thợ</a>"""
    return page("Bảng lương", body, active="/luong", user=user)


def luong_print_page(month: str, rows: list) -> str:
    """Tờ bảng lương to print and have each thợ ký: A4 ngang, the same columns as
    the hand-written sheet. A thợ with nothing this month is left off the paper."""
    m, y = int(month[5:7]), month[:4]
    rows = [r for r in rows if r["cong"] or r["advance_vnd"] or r["note"]]
    trs = "".join(
        f'<tr><td>{n}</td><td class="ten">{esc(r["name"])}</td><td>{fmt_cong(r["cong"])}</td>'
        f'<td>{_num(r["day_wage_vnd"])}</td><td>{_num(r["earned"])}</td>'
        f'<td>{_num(r["advance_vnd"])}</td><td>{_num(r["meals"])}</td>'
        f'<td class="con">{_num(r["con"])}</td><td class="ghi">{esc(r["note"])}</td><td></td></tr>'
        for n, r in enumerate(rows, 1))

    def tot(key):
        return _num(sum(r[key] for r in rows))

    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bảng lương tháng {m}/{y}</title>
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}</head>
<body class="in">
<div class="in-bar">
  <a class="btn done" href="/luong?thang={month}">‹ Quay lại</a>
  <button class="btn big" onclick="print()">In</button>
</div>
<h1>BẢNG LƯƠNG THÁNG {m}/{y}</h1>
<div class="in-scroll">
<table class="bang">
  <thead><tr><th class="tt">TT</th><th>Họ và tên</th><th>Ngày công</th><th>Lương/ngày</th>
  <th>Thành tiền</th><th>Ứng</th><th>Tiền ăn</th><th>Tổng Cộng</th><th class="ghi">Giữ</th>
  <th class="ky">Ký nhận</th></tr></thead>
  <tbody>{trs}</tbody>
  <tfoot><tr><td colspan="4">Tổng cộng</td><td>{tot("earned")}</td><td>{tot("advance_vnd")}</td>
  <td>{tot("meals")}</td><td class="con">{tot("con")}</td><td colspan="2"></td></tr></tfoot>
</table>
</div>
</body></html>"""


# Bảng lương colours are the app's teal (static/app.css :root) so paper and screen
# read as one thing. Sizes fill one A4 ngang at 100% for about 10 thợ; more rows
# shrink to fit the page rather than spill onto a second one.
_XL_BRAND, _XL_DEEP, _XL_TINT = "0E6866", "0B5250", "E8F2F1"
_XL_ZEBRA, _XL_LINE, _XL_MUTED, _XL_WHITE = "F7F6F4", "C9C5BF", "6F6A64", "FFFFFF"
# Hughie's own headers (30/11): "Tổng Cộng" for what each thợ takes home, "Giữ".
_XL_HEADS = ("TT", "Họ và tên", "Ngày công", "Lương/ngày", "Thành tiền", "Ứng", "Tiền ăn",
             "Tổng Cộng", "Giữ", "Ký nhận")
_XL_WIDTHS = (5, 21, 8, 14, 15, 14, 14, 16, 10, 18)
# 10.810.000 with dots whatever language Excel runs in (#,##0 follows the PC's
# locale, which printed commas on Hughie's English Excel).
_XL_VND = '[>=1000000]#"."###"."###_);[>=1000]#"."###_);0_)'  # _) = a hair of right padding


def luong_xlsx(month: str, rows: list) -> bytes:
    """The bảng lương as an Excel file to print and ký: A4 ngang, one page. Thành
    tiền, Tổng Cộng and the bottom row are formulas, so a công or ứng changed in
    Excel adds up again. Tiền ăn stays a number: it comes from the 26-ngày rule
    or was typed."""
    m, y = int(month[5:7]), month[:4]
    rows = [r for r in rows if r["cong"] or r["advance_vnd"] or r["note"]]
    wb = Workbook()
    ws = wb.active
    ws.title = f"Lương {m}-{y}"
    ws.sheet_view.showGridLines = False

    def font(size=14, bold=False, color=None):
        return Font(name="Calibri", size=size, bold=bold, color=color)

    def fill(rgb):
        return PatternFill("solid", fgColor=rgb)

    line, white = Side(style="thin", color=_XL_LINE), Side(style="thin", color=_XL_WHITE)
    grid = Border(left=line, right=line, top=line, bottom=line)
    on_brand = Border(left=white, right=white, top=Side(style="medium", color=_XL_BRAND),
                      bottom=Side(style="medium", color=_XL_BRAND))
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", indent=1)
    right = Alignment(horizontal="right", vertical="center")

    ws.merge_cells("A1:E1")
    ws["A1"], ws["A1"].font = "HƯNG THÀNH PHÁT", font(12, True, _XL_BRAND)
    ws.merge_cells("F1:J1")
    ws["F1"], ws["F1"].font = "230 Võ Văn Kiệt, Bình Thủy, Cần Thơ", font(11, color=_XL_MUTED)
    ws["F1"].alignment = Alignment(horizontal="right")
    ws.merge_cells("A2:J2")
    ws["A2"], ws["A2"].font = f"BẢNG LƯƠNG THÁNG {m}/{y}", font(26, True, _XL_DEEP)
    ws["A2"].alignment = center
    for row, height in ((1, 20), (2, 50), (3, 8)):
        ws.row_dimensions[row].height = height

    head = 4
    for col, (text, width) in enumerate(zip(_XL_HEADS, _XL_WIDTHS), 1):
        c = ws.cell(row=head, column=col, value=text)
        c.font, c.fill, c.alignment, c.border = font(13, True, _XL_WHITE), fill(_XL_BRAND), center, on_brand
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.row_dimensions[head].height = 38

    first = head + 1
    for n, r in enumerate(rows):
        i = first + n
        values = (n + 1, r["name"], r["cong"], r["day_wage_vnd"], f"=C{i}*D{i}",
                  r["advance_vnd"] or None, r["meals"] or None, f"=E{i}-F{i}+G{i}",
                  r["note"] or None, None)
        for col, v in enumerate(values, 1):
            c = ws.cell(row=i, column=col, value=v)
            c.border = grid
            c.font = font(15, bold=col in (2, 8),
                          color=_XL_MUTED if col == 1 else _XL_DEEP if col == 8 else None)
            c.alignment = center if col in (1, 3) else left if col in (2, 9, 10) else right
            if col == 8:
                c.fill = fill(_XL_TINT)  # what each thợ takes home: the column the eye looks for
            elif n % 2:
                c.fill = fill(_XL_ZEBRA)
            if 4 <= col <= 8:
                c.number_format = _XL_VND
        ws.row_dimensions[i].height = 42  # room to ký

    t = first + len(rows)
    ws.merge_cells(f"A{t}:D{t}")
    ws.cell(row=t, column=1, value="Tổng cộng")
    for col in "EFGH":
        ws[f"{col}{t}"] = f"=SUM({col}{first}:{col}{t - 1})" if rows else 0
    for col in range(1, 11):
        c = ws.cell(row=t, column=col)
        c.font, c.fill, c.border = font(16 if col == 8 else 15, True, _XL_WHITE), fill(_XL_BRAND), on_brand
        c.alignment, c.number_format = right, _XL_VND
    ws.cell(row=t, column=1).alignment = center
    ws.row_dimensions[t].height = 38

    ws.print_area = f"A1:J{t}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = ws.print_options.verticalCentered = True
    ws.page_margins = PageMargins(left=0.35, right=0.35, top=0.4, bottom=0.4, header=0.2, footer=0.2)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def tho_page(workers: list, user: str, error: str = "") -> str:
    err = '<div class="callout callout-danger">Chưa nhập tên thợ.</div>' if error == "ten" else ""
    lines = "".join(f"""
<form class="card" method="post" action="/tho/{w["id"]}">
  <div class="tho-row">
    <input name="ten" value="{esc(w["name"])}" autocomplete="off" required aria-label="Tên thợ">
    <button class="btn done">Lưu</button>
  </div>
  <label class="chk"><input type="checkbox" name="nghi" value="1"{" checked" if w["left_work"] else ""}>
  Đã nghỉ làm (ẩn khỏi chấm công)</label>
</form>""" for w in workers)
    body = f"""
<form class="quick" method="post" action="/tho/them">
  {err}
  <label for="ten">Họ và tên</label>
  <input id="ten" name="ten" autocomplete="off" required>
  <div class="grid2">
    {_money_input("luong", 0, "Lương/ngày")}
    {_money_input("an", 35000, "Tiền ăn/ngày")}
  </div>
  <button class="btn big mt-3">Thêm thợ</button>
  <div class="hint">Sau này đổi lương hay tiền ăn ở trang Lương: đổi tháng nào thì từ tháng đó trở đi.</div>
</form>
<h2>Danh sách thợ</h2>
{lines or '<div class="empty">Chưa có thợ nào.</div>'}"""
    return page("Thợ", body, active="/cong", user=user)

"""Server-rendered HTML for the HTP CRM (STL dashboard pattern: inline HTML
strings, no template engine). 100% Vietnamese, phone-first: single column,
17px base, >=48px touch targets, fixed bottom nav, one-tap Zalo/gọi actions.
"""
import base64
import hashlib
import html
import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path
from urllib.parse import quote_plus

from templates_vi import (
    LOST_REASON_LABELS,
    PRODUCT_LABELS,
    RETIRED_STAGE_LABELS,
    SOURCE_LABELS,
    STAGE_LABELS,
    render,
    zalo_link,
)
import baogia
import doc_draw
import pricing
from pricing import DOOR_CONFIG, _PRICES_DL, _PRICES_KH
from store import DIEU_CHINH_NOTES, bao_gia_so, strip_diacritics


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


# ---- asset fingerprint ---------------------------------------------------------
# app.css/app.js live at stable filenames, so a browser that cached them (HTTP
# max-age) or a service worker that precached them keeps serving the old bytes
# after a deploy — the family's phones rendered new board markup against stale
# pre-board CSS. Bumping the SW's CACHE name alone can't fix that: the new worker
# re-fetches /static/app.css and the browser answers from its own still-fresh HTTP
# cache, so the new cache gets repopulated with the old file.
#
# Fingerprinting the URL is what actually breaks the tie: new bytes => new URL =>
# guaranteed miss in both caches. Computed once at import from the file contents,
# so a deploy is the only thing that can change it and nobody has to remember to
# bump a version by hand.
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


# Inline SVG favicon (navy "H" monogram, brand #0f4c81) served as a data URI so
# browsers stop requesting /favicon.ico — which has no route/file and 404s on
# every page load — and the tab shows a brand icon. No extra file or HTTP request.
FAVICON = (
    "<link rel=\"icon\" href=\"data:image/svg+xml,"
    "%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2032%2032'%3E"
    "%3Crect%20width='32'%20height='32'%20rx='6'%20fill='%230f4c81'/%3E"
    "%3Ctext%20x='16'%20y='23'%20font-family='Arial,sans-serif'%20font-size='18'"
    "%20font-weight='bold'%20fill='%23fff'%20text-anchor='middle'%3EH%3C/text%3E"
    "%3C/svg%3E\">"
)


# PWA plumbing shared by every page: links the manifest, sets the theme/status-bar
# colour, points iOS at the home-screen icon, and registers the service worker so
# the CRM installs as a standalone app on iOS/Android/desktop. Injected right after
# FAVICON in each <head>.
PWA_HEAD = (
    '<link rel="manifest" href="/manifest.webmanifest">'
    '<meta name="theme-color" content="#0f4c81">'
    '<meta name="mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-status-bar-style" content="default">'
    '<meta name="apple-mobile-web-app-title" content="HTP CRM">'
    '<link rel="apple-touch-icon" href="/static/icons/apple-touch-icon.png">'
    "<script>if('serviceWorker' in navigator){"
    "addEventListener('load',function(){navigator.serviceWorker.register('/sw.js')})}</script>"
)


def fmt_vnd(n) -> str:
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ".") + "đ"


def fmt_vnd_short(n) -> str:
    """340_000_000 -> '340tr'; 1_200_000_000 -> '1,2 tỷ' (pipeline header)."""
    if not n:
        return "0đ"
    n = int(n)
    if n >= 1_000_000_000:
        v = n / 1_000_000_000
        s = f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")
        return f"{s} tỷ"
    if n >= 1_000_000:
        return f"{round(n / 1_000_000)}tr"
    return fmt_vnd(n)


def fmt_date(d) -> str:
    """'2026-07-12' -> '12/07/2026'."""
    if not d:
        return "—"
    p = str(d)[:10].split("-")
    return f"{p[2]}/{p[1]}/{p[0]}" if len(p) == 3 else esc(d)


_JS = """
function vnd(s){
  // '1.500.000', '1,500,000', '500k', '1tr5' / '1,5tr', '500.000đ' -> đồng; '' -> '';
  // anything unclear (a minus, '1.500.000,50', other letters, over 10 tỷ) -> null.
  // Same rules as app._parse_vnd, which refuses whatever gets past this.
  var t = s.toLowerCase().replace(/\\s+/g, '').replace(/(vn)?[đd]$/, ''), m, v;
  if (!t) return '';
  if ((m = /^([0-9]+)(?:[.,]([0-9]+))?(k|tr)([0-9]*)$/.exec(t))) {
    var n = m[3] === 'k' ? 3 : 6, f = m[2] || m[4];
    if ((m[2] && m[4]) || f.length > n) return null;
    v = Number(m[1]) * Math.pow(10, n) + Number((f + '000000').slice(0, n));
  } else if (/^[0-9]+([.,][0-9]+)*$/.test(t) && !/[.,][0-9]{1,2}$/.test(t)) {
    v = Number(t.replace(/[^0-9]/g, ''));
  } else return null;
  return v <= 1e10 ? v : null;
}
function fmtMoney(inp){
  // Nothing is rewritten WHILE typing: rewriting .value mid-keystroke makes phone
  // keyboards (GBoard) re-commit the digit just typed, which multiplied "3000000"
  // into "3333000000" on both the đặt-cọc and phụ-kiện price fields. On blur (the
  // keyboard dismissing, nothing left to re-commit) the amount is read the way
  // people mean it ('500k', '1tr5', '1.500.000') and grouped 3.000.000; anything
  // unclear blocks the form with a message instead of becoming another number.
  inp.setCustomValidity('');
  if (!inp._grp){
    inp._grp = true;
    inp.addEventListener('blur', function(){
      var v = vnd(inp.value);
      inp.setCustomValidity(v === null ? 'Số tiền không rõ: gõ như 1.500.000, 500k hoặc 1tr5' : '');
      if (v !== null) inp.value = v === '' ? '' : String(v).replace(/\\B(?=([0-9]{3})+(?![0-9]))/g, '.');
    });
  }
}
function logGoi(id){ if(navigator.sendBeacon) navigator.sendBeacon('/khach/'+id+'/goi'); }
// ---- Phụ kiện của từng cửa: the rows under each cửa in the wizard and the
// item forms. A page with a .pk-box defines PK_NHANH (quick-add defaults per
// bảng giá) and pkCtx(box) -> {area, cn, sl, ct} for the cửa it belongs to.
// data-form="1" boxes post pk_ten / pk_sl / pk_gia and the browser enforces
// tên + giá; the wizard serializes its rows into the units JSON instead.
function pkRow(box, ten, sl, gia){
  var row = document.createElement('div'); row.className = 'pk-row';
  row.innerHTML = '<input class="pk-ten" maxlength="120" placeholder="Tên phụ kiện" aria-label="Tên phụ kiện">'
    + '<input class="pk-sl" inputmode="numeric" aria-label="Số lượng">'
    + '<input class="pk-gia" inputmode="numeric" placeholder="Giá — 0 nếu đã bao gồm" aria-label="Giá (đồng)">'
    + '<button type="button" class="pk-x" aria-label="Bỏ phụ kiện này">&times;</button>';
  var f = row.querySelectorAll('input');
  f[0].value = ten || ''; f[1].value = sl || 1;
  f[2].value = (gia === '' || gia == null) ? '' : Number(gia).toLocaleString('vi-VN');
  if (box.dataset.form === '1'){
    f[0].name = 'pk_ten'; f[1].name = 'pk_sl'; f[2].name = 'pk_gia';
    f[0].required = f[2].required = true;
  }
  box.querySelector('.pk-list').appendChild(row);
  return row;
}
function pkPick(kind, c){
  // [tên, giá] of a quick-add for this cửa: the motor tier by its area (a cửa
  // cuốn công nghệ Úc takes the Úc motor), or a named accessory.
  var t = PK_NHANH[c.ct] || PK_NHANH.KH;
  if (kind === 'motor') return (c.cn === 'Cửa cuốn công nghệ Úc') ? t.motor_uc
    : t.motor.filter(function(x){ return x[0] === null || c.area < x[0]; })[0].slice(1);
  if (kind === 'binh') return t.binh;
  if (Object.prototype.hasOwnProperty.call(t.catalog, kind)) return [kind, t.catalog[kind]];
  if (Object.prototype.hasOwnProperty.call(t.nk, kind)){  // nhôm kính: [giá, × m² of the cửa?]
    var nk = t.nk[kind];
    return [kind, nk[1] ? Math.round(nk[0] * c.area) : nk[0]];
  }
  return ['', ''];
}
function pkAdd(box, kind){
  var c = pkCtx(box), pick = pkPick(kind, c);
  var row = pkRow(box, pick[0], c.sl, pick[1]);
  // A quick-add keeps following its cửa (size, số lượng, KH/ĐL) until someone
  // types in it — see pkRefresh; the input listener below clears the flag.
  if (kind !== 'khac') row.dataset.auto = kind;
  pkSum(box);
  if (kind === 'khac') row.querySelector('.pk-ten').focus();
  else if (pick[1] == null) row.querySelector('.pk-gia').focus();
}
function pkRefresh(box){
  // Called when the cửa changes: an untouched quick-add re-picks its tier,
  // price and SL, so adding the motor before typing the size can't leave the
  // 300kg price on a 14 m² cửa.
  if (!box) return;
  var c = null;
  box.querySelectorAll('.pk-row[data-auto]').forEach(function(r){
    c = c || pkCtx(box);
    var p = pkPick(r.dataset.auto, c), f = r.querySelectorAll('input');
    f[0].value = p[0]; f[1].value = c.sl;
    f[2].value = p[1] == null ? '' : Number(p[1]).toLocaleString('vi-VN');
  });
  if (c) pkSum(box);
}
function pkLines(box){
  var out = [];
  box.querySelectorAll('.pk-row').forEach(function(r){
    var f = r.querySelectorAll('input');
    out.push({ten: f[0].value.trim(), sl: parseInt(f[1].value) || 1,
              gia: f[2].value.replace(/[^0-9]/g, '')});
  });
  return out;
}
function pkTotal(box){
  var s = 0;
  pkLines(box).forEach(function(x){ if (x.ten && x.gia !== '') s += x.sl * parseInt(x.gia); });
  return s;
}
function pkSum(box){
  var el = box.querySelector('.pk-sum'), n = box.querySelectorAll('.pk-row').length;
  el.hidden = !n;
  el.textContent = n ? 'Cộng phụ kiện: ' + pkTotal(box).toLocaleString('vi-VN') + 'đ' : '';
  if (window.pkChanged) pkChanged(box);
}
document.addEventListener('click', function(e){
  var t = e.target.closest ? e.target : e.target.parentElement;
  var add = t.closest('.pk-add'), x = t.closest('.pk-x');
  if (add){ pkAdd(add.closest('.pk-box'), add.dataset.pk); }
  else if (x){ var box = x.closest('.pk-box'); x.closest('.pk-row').remove(); pkSum(box); }
});
document.addEventListener('change', function(e){
  var select = e.target;
  if (!select.classList.contains('pk-catalog') || !select.value) return;
  var kind = select.value;
  select.value = '';
  pkAdd(select.closest('.pk-box'), kind);
});
document.addEventListener('input', function(e){
  var t = e.target, box = t.closest ? t.closest('.pk-box') : null;
  if (!box) return;
  var row = t.closest('.pk-row');
  if (row) delete row.dataset.auto;  // typed in -> the family's own line now
  if (t.classList.contains('pk-gia')) fmtMoney(t);
  else if (t.classList.contains('pk-sl')) t.value = t.value.replace(/[^0-9]/g, '');
  pkSum(box);
});
"""

# The phụ kiện box under every cửa — rows (server-rendered for an edit, added
# by the quick-add controls otherwise). The rows' JS lives
# in _JS above; the page supplies PK_NHANH and pkCtx().
_PK_NHANH = {t: pricing.phu_kien_nhanh(t) for t in ("KH", "DL")}
_PK_HINT = "Mỗi dòng: tên · số lượng · đơn giá (ghi 0 nếu đã bao gồm)"
_PK_QUICK = (
    '<div class="pk-quick">'
    '<button type="button" class="btn done pk-add" data-pk="motor">+ Motor + remote</button>'
    '<button type="button" class="btn done pk-add" data-pk="binh">+ Bình tích điện</button>'
    '<button type="button" class="btn done pk-add" data-pk="khac">+ Phụ kiện khác</button></div>')
_PK_CATALOG = (
    '<select class="pk-catalog" data-for="cua_cuon" aria-label="Thêm phụ kiện cửa cuốn">'
    '<option value="">+ Phụ kiện cửa cuốn</option>'
    + ''.join(f'<option value="{esc(name)}">{esc(name)}</option>' for name in _PK_NHANH["KH"]["catalog"])
    + '</select>')
_PK_NK = (
    '<select class="pk-catalog" data-for="nhom_kinh" aria-label="Thêm phụ kiện nhôm kính">'
    '<option value="">+ Phụ kiện nhôm kính</option>'
    + ''.join(f'<option value="{esc(name)}">{esc(name)}</option>' for name in pricing.NK_PHU_KIEN)
    + '</select>')


def _pk_box(lines: list = None) -> str:
    """Phụ kiện section of one cửa on the item form: its current lines as
    posted rows (tên + giá required by the browser) + the quick-add buttons.
    The wizard builds the same markup in JS (pkBox) for each unit block."""
    lines = lines or []
    rows = []
    for x in lines:
        gia = f'{x["gia"]:,}'.replace(",", ".")
        rows.append(
            '<div class="pk-row">'
            f'<input class="pk-ten" name="pk_ten" required maxlength="{pricing.PK_TEN_MAX}" '
            f'value="{esc(x["ten"])}" placeholder="Tên phụ kiện" aria-label="Tên phụ kiện">'
            f'<input class="pk-sl" name="pk_sl" inputmode="numeric" value="{x["sl"]}" '
            'aria-label="Số lượng">'
            f'<input class="pk-gia" name="pk_gia" required inputmode="numeric" value="{gia}" '
            'placeholder="Giá — 0 nếu đã bao gồm" aria-label="Giá (đồng)">'
            '<button type="button" class="pk-x" aria-label="Bỏ phụ kiện này">&times;</button></div>')
    total = sum(x["thanh_tien"] for x in lines)
    summary = f"Cộng phụ kiện: {fmt_vnd(total)}" if lines else ""
    return ('<div class="pk-box" data-form="1"><div class="pk-head">Phụ kiện của cửa này</div>'
            f'<div class="pk-hint">{_PK_HINT}</div>'
            f'<div class="pk-list">{"".join(rows)}</div>{_PK_QUICK}{_PK_CATALOG}{_PK_NK}'
            f'<div class="pk-sum"{"" if lines else " hidden"}>{summary}</div></div>')

# The phone's bottom bar: five, so each label gets room at 14px. Báo cáo is a
# computer job and lives in the sidebar only (_SIDEBAR_TABS).
_TABS = [
    ("/", "Hôm nay"),
    ("/bao-gia", "Báo giá"),
    ("/khach", "Khách"),
    ("/don-hang", "Đơn hàng"),
    ("/cong-no", "Công nợ"),
]


_SIDEBAR_TABS = [
    ("/", "Hôm nay"),
    ("/leads", "Leads"),
    ("/bao-gia", "Báo giá"),
    ("/khach", "Khách"),
    ("/don-hang", "Đơn hàng"),
    ("/cong-no", "Công nợ"),
    ("/bao-cao", "Báo cáo"),
    ("/admin/calibration", "Hiệu chuẩn"),
]


def _sidebar_html(active: str) -> str:
    """Desktop-only GHL-style nav rail (hidden <900px via CSS)."""
    links = "".join(
        f'<a href="{href}" class="{"on" if href == active else ""}">{label}</a>'
        for href, label in _SIDEBAR_TABS
    )
    return f'<nav class="sidebar"><div class="brand">HTP</div>{links}</nav>'


def page(title: str, body: str, active: str = "", show_nav: bool = True,
         wrap_class: str = "", back: str = "") -> str:
    nav = ""
    sidebar = ""
    # Installed on the phone there is no browser Back, and Android's Back replays
    # every save on a page: inner pages always offer the way up, at the top.
    back_link = (f'<a class="top-back" href="{esc(back)}">← {dict(_SIDEBAR_TABS).get(back, "Quay lại")}</a>'
                 if back else "")
    if show_nav:
        links = "".join(
            f'<a href="{href}" class="{"on" if href == active else ""}">{label}</a>'
            for href, label in _TABS
        )
        nav = f'<nav class="nav">{links}</nav>'
        sidebar = _sidebar_html(active)
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — HTP</title>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}{PWA_HEAD}</head>
<body>
{sidebar}
<div class="top">{back_link}<span class="top-t">{esc(title)}</span><a href="/logout" onclick="event.preventDefault();document.getElementById('lo').submit()">Thoát</a></div>
<form id="lo" method="post" action="/logout" hidden></form>
<div class="wrap{(' ' + wrap_class) if wrap_class else ''}">{body}</div>
{nav}
<script>{_JS}</script>
<script src="{JS_URL}"></script>
</body></html>"""


def login_page(error: str = "") -> str:
    err = '<div class="callout callout-danger">Sai mật khẩu, thử lại nhé.</div>' if error else ""
    body = f"""
<div class="card login-card">
  <div class="login-brand">Hưng Thành Phát</div>
  <div class="login-sub">Sổ khách hàng</div>
  {err}
  <form method="post" action="/login">
    <label>Mật khẩu gia đình</label>
    <input name="password" type="password" autofocus>
    <button class="btn big mt-4">Đăng nhập</button>
  </form>
</div>"""
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Đăng nhập — HTP</title>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}{PWA_HEAD}</head>
<body><div class="wrap">{body}</div></body></html>"""


NEED_OPTIONS = [
    ("cua_cuon", "Cửa cuốn mới"),
    ("cua_keo", "Cửa kéo mới"),
    ("nhom_kinh", "Cửa nhôm kính"),
    ("sua_chua", "Sửa chữa / bảo trì"),
    ("khac", "Khác"),
]


def _public_page(title: str, body: str) -> str:
    """Bare public page (no nav, no logout) — same skeleton as login_page."""
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — Hưng Thành Phát Door</title>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/static/fonts/be-vietnam-pro-v12-latin_vietnamese-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS_URL}">{FAVICON}{PWA_HEAD}</head>
<body><div class="wrap">{body}</div></body></html>"""


def baogia_public_page(company: dict, vals: dict | None = None, error: str = "",
                       utm: dict | None = None) -> str:
    """Public quote-request form (/yeu-cau) — the link handed out on
    Zalo/Facebook/Chợ Tốt. Unauthenticated; keep it phone-first and short.

    utm carries the ad tags off the landing URL through the POST as hidden
    fields, so a paid click stays attributable after the redirect. They survive
    a validation re-render too — otherwise every corrected phone number would
    lose its attribution."""
    v = vals or {}
    utm_fields = "".join(
        f'<input type="hidden" name="{k}" value="{esc((utm or {}).get(k, ""))}">'
        for k in ("utm_source", "utm_medium", "utm_campaign")
    )
    err = f'<div class="callout callout-danger">{esc(error)}</div>' if error else ""
    opts = "".join(
        f'<option value="{val}"{" selected" if v.get("nhu_cau") == val else ""}>{label}</option>'
        for val, label in NEED_OPTIONS
    )
    body = f"""
<div class="card login-card">
  <div class="login-brand">{esc(company["name"].title())}</div>
  <div class="login-sub">{esc(company["tagline"])} — Cần Thơ, từ 2005</div>
  <p class="mt-4">Anh/chị để lại thông tin, bên em <b>gọi lại báo giá trong 30 phút</b>
  (giờ làm việc 8:00–17:30, T2–T7). Khảo sát tận nơi miễn phí ·
  Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại · Bồi thường 100% nếu sai vật tư.</p>
  {err}
  <form method="post" action="/yeu-cau">
    <label>Họ tên anh/chị</label>
    <input name="ten" value="{esc(v.get("ten", ""))}" autofocus>
    <label>Số điện thoại (có Zalo càng tốt)</label>
    <input name="sdt" type="tel" value="{esc(v.get("sdt", ""))}">
    <label>Khu vực / địa chỉ công trình</label>
    <input name="khu_vuc" value="{esc(v.get("khu_vuc", ""))}" placeholder="VD: Bình Thủy, Cần Thơ">
    <label>Anh/chị cần gì?</label>
    <select name="nhu_cau">{opts}</select>
    <label>Kích thước ngang × cao (mét — nếu biết)</label>
    <input name="kich_thuoc" value="{esc(v.get("kich_thuoc", ""))}" placeholder="VD: 3m x 2.5m">
    <label>Ghi chú thêm</label>
    <textarea name="ghi_chu" rows="2">{esc(v.get("ghi_chu", ""))}</textarea>
    <input name="website" value="" tabindex="-1" autocomplete="off" aria-hidden="true"
           style="position:absolute;left:-9999px;height:0;width:0;border:0;padding:0">
    {utm_fields}
    <button class="btn big mt-4">Gửi yêu cầu báo giá</button>
  </form>
  <p class="mt-4">Cần gấp? Gọi/Zalo <a href="tel:0945042345"><b>0945 042 345</b></a></p>
</div>"""
    return _public_page("Yêu cầu báo giá", body)


def baogia_thanks_page(company: dict) -> str:
    body = f"""
<div class="card login-card">
  <div class="login-brand">Đã nhận yêu cầu của anh/chị! ✅</div>
  <p class="mt-4">Bên em sẽ <b>gọi lại trong 30 phút</b> trong giờ làm việc
  (8:00–17:30, T2–T7). Ngoài giờ, bên em gọi sớm sáng hôm sau.</p>
  <p class="mt-4">Cần gấp anh/chị gọi <a href="tel:0945042345"><b>0945 042 345</b></a>
  hoặc nhắn Zalo số này nha!</p>
  <p class="mt-4">{esc(company["address"])} · {esc(company["website"])}</p>
</div>"""
    return _public_page("Cảm ơn anh/chị", body)


# ---------------------------------------------------------------- shared bits

def contact_buttons(phone: str, zalo_phone: str = "", msg: str = "",
                    customer_id: int = 0, zalo_user_id: str = "", extra: str = "",
                    sdt: bool = True) -> str:
    """Zalo / Gọi button row. ``msg`` is no longer copied to the clipboard —
    the family sends through the bot or the API instead, so a "Chép tin nhắn"
    button was one tap of dead weight on every card. It survives only as the
    body of the API direct-send below.
    When the customer is linked to a Zalo OA user id, add a direct-send button
    that posts through the API instead of opening the Zalo app — still a person
    tapping "send", just via the API rather than a deep link.
    ``sdt``: a PC can't dial Gọi, so there the number sits above the buttons
    (Hughie, 05/12/2026: the CRM is used largely on a PC); off where the page's
    header already prints it."""
    z = zalo_phone or phone
    zalo = f'<a class="btn zalo" href="{esc(zalo_link(z))}">Zalo</a>' if z else ""
    call = (f'<a class="btn call" href="tel:{esc(phone)}"'
            + (f' onclick="logGoi({customer_id})"' if customer_id else "")
            + '>Gọi</a>') if phone else ""
    api_send = ""
    if msg and customer_id and zalo_user_id:
        api_send = (
            f'<form method="post" action="/khach/{customer_id}/gui-zalo" class="flex grow">'
            f'<input type="hidden" name="text" value="{esc(msg)}">'
            f'<button class="btn zalo w-full">Gửi qua API</button></form>'
        )
    so = f'<div class="sub pc-only">SĐT {esc(phone)}</div>' if sdt and phone else ""
    return f'{so}<div class="row">{zalo}{call}{api_send}{extra}</div>'


def maps_url(address: str) -> str:
    """Google Maps chỉ đường to an address — opens the Maps app on a phone
    with the route from where the thợ stands. A pasted Maps / Zalo location
    link is already the destination, so it is used as is."""
    a = (address or "").strip()
    if a.startswith(("https://", "http://")):
        return a
    return "https://www.google.com/maps/dir/?api=1&destination=" + quote_plus(a)


def maps_button(address: str) -> str:
    return (f'<a class="btn done" href="{esc(maps_url(address))}" target="_blank" '
            'rel="noopener">Chỉ đường</a>') if address else ""


def _post_btn(action: str, label: str, cls: str = "done", next_url: str = "", data_ajax: str = "") -> str:
    nxt = f'<input type="hidden" name="next" value="{esc(next_url)}">' if next_url else ""
    ajax = f' data-ajax="{esc(data_ajax)}"' if data_ajax else ""
    return (
        f'<form method="post" action="{esc(action)}" class="flex grow"{ajax}>{nxt}'
        f'<button class="btn {cls} w-full">{esc(label)}</button></form>'
    )


def type_chip(t: str) -> str:
    return '<span class="chip dl">Đại lý</span>' if t == "DL" else '<span class="chip kh">Khách lẻ</span>'


_STATUS_LABEL = {"sent": "Đã gửi", "chasing": "Đang theo dõi", "won": "Đã chốt", "lost": "Mất"}


def status_chip(s: str) -> str:
    return f'<span class="chip {esc(s)}">{_STATUS_LABEL.get(s, s)}</span>'


# ---------------------------------------------------------------- bộ cửa / tiến độ

def _door_desc(item: dict) -> str:
    """'Cửa Cuốn Đức KV 380' — door label + short technology + model. Order
    items carry an explicit description for phụ kiện/generic lines — it wins."""
    if item.get("description"):
        return pricing.cap_text(item["description"])
    if item["product"] == "khac":  # free-form item — its name rides in cong_nghe
        return pricing.cap_text(item.get("cong_nghe") or "Sản phẩm khác")
    if item.get("cong_nghe") in pricing.NK_KIEU:  # nhôm kính by its kiểu cửa
        return " · ".join(p for p in (item["cong_nghe"], item.get("mau")) if p)
    label = DOOR_CONFIG.get(item["product"], {}).get("label", item["product"])
    parts = [label]
    cong_nghe = item.get("cong_nghe") or ""
    if cong_nghe:
        parts.append(cong_nghe.replace("Cửa cuốn công nghệ ", ""))
    if item.get("mau"):
        parts.append(item["mau"])
    if item.get("khoa"):
        parts.append(f"trong khóa {item['khoa']}")
    return " ".join(p for p in parts if p)


def _pk_amt(v: int) -> str:
    """A phụ kiện line's money: giá 0 is 'Đã bao gồm', as on the nhôm kính template."""
    return fmt_vnd(v) if v else "Đã bao gồm"


def _pk_sub_rows(lines: list) -> str:
    """A cửa's phụ kiện lines, indented under it: '+ tên ×SL ……… thành tiền'."""
    out = []
    for x in lines:
        qty = f' ×{x["sl"]}' if x["sl"] > 1 else ""
        out.append(f'<div class="sub between pk-sub"><span>+ {esc(x["ten"])}{qty}</span>'
                   f'<b class="amt">{_pk_amt(x["thanh_tien"])}</b></div>')
    return "".join(out)


def bo_cua_html(items: list) -> str:
    """Compact bộ-cửa list (each door: mô tả — kích thước · màu — thành tiền).
    Order items without kích thước (phụ kiện/generic invoice lines) render as
    mô tả ×SL — thành tiền. A cửa's phụ kiện sit indented under it: a báo giá
    cửa carries them inline (quote_items.phu_kien), a đơn hàng has them as
    rows pointing at it (parent_id), which follow it in sort order."""
    rows = []
    for i in items:
        mau_sac = f' · {esc(i["mau_sac"])}' if i.get("mau_sac") else ""
        ray_mang = f' · {esc(i["ray_mang"])}' if i.get("ray_mang") else ""
        kich = (f' — {i["ngang_mm"]}×{i["cao_mm"]}mm'
                if i.get("ngang_mm") and i.get("cao_mm") else "")
        qty = f' ×{i["so_luong"]}' if i.get("so_luong", 1) > 1 else ""
        note = (f'<div class="sub" style="opacity:.7">Ghi chú: {esc(i["ghi_chu"])}</div>'
                if i.get("ghi_chu") else "")
        child = i.get("parent_id") is not None
        rows.append(
            f'<div class="sub between{" pk-sub" if child else ""}">'
            f'<span>{"+ " if child else ""}{esc(_door_desc(i))}{kich}{mau_sac}{ray_mang}{qty}</span>'
            f'<b class="amt">{_pk_amt(i["thanh_tien"]) if child else fmt_vnd(i["thanh_tien"])}</b></div>'
            f'{note}'
        )
        rows.append(_pk_sub_rows(pricing.phu_kien_of(i)))
    return "".join(rows)


def production_message_no_price(order: dict, items: list) -> str:
    """Plain-text work-order stripped of every VND figure — used for the Zalo
    group auto-ping on chốt (money never goes to the group, see
    ZALO-BOT-PLAN.md). Every hạng mục rides along: lines without kích thước
    (phụ kiện, generic invoice lines) print mô tả ×SL, same as bo_cua_html."""
    L = []
    if order.get("urgent"):
        L.append("🔥 GẤP — ưu tiên làm trước")
    L.append("🔨 ĐƠN SẢN XUẤT — Hưng Thành Phát")
    L.append(f"Khách: {order.get('customer_name', '')}")
    if order.get("phone"):
        L.append(f"SĐT: {order['phone']}")
    if order.get("address"):
        L.append(f"Địa chỉ: {order['address']}")
        if (url := maps_url(order["address"])) != order["address"]:
            L.append(f"Chỉ đường: {url}")
    if order.get("install_date"):
        L.append(f"Ngày lắp/giao: {fmt_date(order['install_date'])}")
    L.append("— Bộ cửa —" if any(i.get("ngang_mm") and i.get("cao_mm") for i in items)
             else "— Hạng mục —")
    for idx, i in enumerate(items, 1):
        kich = (f" — {i['ngang_mm']}×{i['cao_mm']}mm"
                if i.get("ngang_mm") and i.get("cao_mm") else "")
        mau_sac = f" · {i['mau_sac']}" if i.get("mau_sac") else ""
        qty = f" ×{i['so_luong']}" if (i.get("so_luong") or 1) > 1 else ""
        L.append(f"{idx}. {_door_desc(i)}{kich}{mau_sac}{qty}")
        if i.get("ghi_chu"):
            L.append(f"   Ghi chú: {i['ghi_chu']}")
    if order.get("note"):
        L.append(f"Ghi chú: {order['note']}")
    return "\n".join(L)


def stage_badge(stage: str) -> str:
    return f'<span class="chip stage-{esc(stage)}">{esc(STAGE_LABELS.get(stage, stage))}</span>'


def _don_dates(o: dict) -> str:
    """'Chốt 04/08/2026 · lắp/giao 10/08/2026' + the stage while not yet giao: the day the
    đơn went on the sổ to be made, then the day it was giao / lắp (Hughie, 05/12/2026)."""
    stage = "" if o.get("stage") == "dang_lap" else " " + stage_badge(o.get("stage") or "cho_san_xuat")
    chot = f"Chốt {fmt_date(o['chot_date'])} · " if o.get("chot_date") else ""
    return f"{chot}{_install_text(o)}{stage}"


INSTALL_SHOTS = ("Khi đi lắp, chụp trước và sau cùng góc, thêm một ảnh cận máng hoặc khóa. "
                 "Dọn đồ, đứng ngoài khung rồi quay dọc, giữ máy yên, lấy trọn lượt mở cửa và tiếng thật. "
                 "Tránh mặt khách và số nhà.")
INSTALL_REMINDER = f'<details class="sub mt-2"><summary>Ảnh và video trước khi về</summary>{INSTALL_SHOTS}</details>'


def _install_text(o: dict) -> str:
    """'lắp/giao 14/11/2026' / 'Chưa lắp/giao': always lắp/giao, since a đơn may be
    ráp tại nhà khách or only giao hàng. A đơn đã lắp with no ngày (marked before
    set_order_stage stamped one) is still đã lắp/giao, not 'Chưa lắp/giao'."""
    if o.get("install_date"):
        return f"lắp/giao {fmt_date(o['install_date'])}"
    return "Đã lắp/giao (chưa ghi ngày)" if o.get("stage") == "dang_lap" else "Chưa lắp/giao"


# ---------------------------------------------------------------- touches (chăm sóc)

_TOUCH_KIND_LABELS = {
    "goi": "Gọi điện",
    "zalo": "Nhắn Zalo",
    "zalo_api": "Gửi qua API",
    "trang_thai": "Đổi trạng thái",
    "ghi_chu": "Ghi chú",
    "nhac_xong": "Nhắc xong",
    "bao_tri": "Bảo trì",
    "danh_gia": "Xin đánh giá",
}


def _state_labels_vi(detail: str) -> str:
    """Old trang_thai touches stored raw codes ('sent → won',
    'cho_san_xuat → hoan_thanh'); translate known tokens at render so the
    family never sees enum names. Unknown words (e.g. a lost_reason) pass
    through untouched."""
    words = {**_STATUS_LABEL, **STAGE_LABELS, **RETIRED_STAGE_LABELS, **LOST_REASON_LABELS}
    return re.sub(r"[a-z_]+", lambda m: words.get(m.group(0), m.group(0)), detail)


def _touch_timeline_html(touches: list) -> str:
    """Newest-first care log, label per kind, relative day count. Rendered as a
    connected vertical rail (a dot per entry) rather than separate cards."""
    if not touches:
        return '<div class="empty">Chưa có lượt chăm sóc nào.</div>'
    rows = []
    for t in touches:
        label = _TOUCH_KIND_LABELS.get(t["kind"], t["kind"])
        days = t.get("days_ago")
        when = "Hôm nay" if days == 0 else (f"{days} ngày trước" if days and days > 0 else fmt_date(t["created_at"]))
        detail_text = t.get("detail") or ""
        if detail_text and t["kind"] == "trang_thai":
            detail_text = _state_labels_vi(detail_text)
        detail = f" — {esc(detail_text)}" if detail_text else ""
        rows.append(f'<div class="tl-item"><span class="tl-dot"></span><div class="sub">{label}{detail} — {when}</div></div>')
    # The latest 5 show; the rest (mostly automatic "Đổi trạng thái") fold away.
    more = (f'<details class="mt-2"><summary class="btn done w-full">Xem thêm {len(rows) - 5} lượt</summary>'
            f'<div class="timeline mt-2">{"".join(rows[5:])}</div></details>' if len(rows) > 5 else "")
    return f'<div class="timeline">{"".join(rows[:5])}</div>{more}'


# ---------------------------------------------------------------- Hôm nay

def _zalo_bot_btn(action: str, msg: str) -> str:
    """One-tap: DM this draft to the customer via the personal-account bot.
    On 200 the AJAX layer removes the card (loop already closed server-side);
    on failure it falls back to a normal POST that shows a loud error and
    keeps the card, so the family can forward the draft from the group."""
    return (
        f'<form method="post" action="{esc(action)}" class="flex grow" data-ajax="remove">'
        f'<input type="hidden" name="text" value="{esc(msg)}">'
        f'<input type="hidden" name="next" value="/">'
        f'<button class="btn zalo w-full">Gửi Zalo</button></form>'
    )


def _board_html(columns: list, extra_class: str = "") -> str:
    """Trello-style board. ``columns`` is a list of dicts:
      label  — column heading
      cards  — list of already-rendered card-body HTML strings
      accent — token name for the 4px stripe on the column head (colour-codes
               the list the way Trello's label strip does)
      meta   — optional small right-aligned figure in the head (a money total)
      attrs  — optional extra attributes on the column (drag-drop wiring)

    Renders at every viewport, unlike the old desktop-only .kanban: on a phone
    the lists stack down the page (the whole day in one scroll), side by side
    from 900px. Callers drop empty columns before calling — an all-empty board
    is the caller's empty state, not a row of blank lists."""
    cols = []
    for c in columns:
        cards = "".join(f'<div class="board-card">{b}</div>' for b in c["cards"])
        meta = f'<span class="board-col-meta">{c["meta"]}</span>' if c.get("meta") else ""
        cols.append(f"""
<div class="board-col accent-{esc(c.get("accent", "brand"))}"{c.get("attrs", "")}>
  <div class="board-col-h"><span class="board-col-t">{esc(c["label"])}</span>
    <span class="board-col-n">{len(c["cards"])}</span>{meta}</div>
  <div class="board-col-body">{cards}</div>
</div>""")
    return f'<div class="board {extra_class}">{"".join(cols)}</div>'


# Tap-suggestions for "+ Thêm việc". Free text, not a select, so "sửa motor cửa
# cuốn, kêu to" fits in the one field.
_VIEC_GOI_Y = ("Sửa cửa", "Kiểm tra remote", "Sửa motor")


def _viec_form(today: str) -> str:
    goi_y = "".join(f'<option value="{esc(v)}">' for v in _VIEC_GOI_Y)
    return f"""
<details class="card"><summary>+ Thêm việc (sửa cửa, remote, motor…)</summary>
<form method="post" action="/viec" class="mt-2">
  <label class="mt-0">Tên khách</label>
  <input name="name" required autocomplete="off" placeholder="VD: Anh Hùng — Trần Phú">
  <label>Số điện thoại</label><input name="phone" required inputmode="tel" autocomplete="off">
  <label>Địa chỉ</label>
  <input name="address" autocomplete="off" placeholder="Trống = địa chỉ đã lưu của khách">
  <label>Việc</label>
  <input name="viec" required list="viec-goi-y" autocomplete="off" placeholder="VD: sửa motor cửa cuốn">
  <datalist id="viec-goi-y">{goi_y}</datalist>
  <div class="row">
    <div class="grow"><label class="mt-0">Ngày lắp/giao</label>
      <input type="date" name="due_date" required min="{esc(today)}" value="{esc(today)}"></div>
    <div class="grow"><label class="mt-0">Giờ</label>
      <input type="time" name="due_time" required></div>
  </div>
  <button class="btn big mt-3">Lưu việc</button>
</form></details>"""


def viec_copy_button(v: dict, cls: str = "done") -> str:
    """Chép cho thợ: the việc as plain text to paste into Zalo for whoever goes
    to check it. No money: the thợ needs what, who, where and when."""
    d = v["due_date"]
    lines = [f'Việc: {v["note"]}', f'Khách: {v["customer_name"]}', f'SĐT: {v["phone"] or "—"}']
    if v.get("address"):
        lines += [f'Đ/c: {v["address"]}', f'Bản đồ: {maps_url(v["address"])}']
    lines.append(f'Hẹn: {d[8:10]}/{d[5:7]} lúc {v["due_time"]}')
    text = esc("\n".join(lines))
    return f'<button type="button" class="btn {cls}" data-copy="{text}">Chép cho thợ</button>'


def viec_detail_page(v: dict, o: dict | None, items: list) -> str:
    """One việc: who / where / when, sửa việc, and its money. The money is the
    việc's đơn hàng (Tính tiền), so lines, thanh toán and hóa đơn stay on the đơn
    page — nothing about prices is duplicated here."""
    goi_y = "".join(f'<option value="{esc(x)}">' for x in _VIEC_GOI_Y)
    if o:
        tien = (f'<div class="sub">Đơn #{o["id"]} · tổng {fmt_vnd(o["value_vnd"] or 0)} · '
                f'đã thu {fmt_vnd(o["paid_vnd"])} · còn {fmt_vnd(o["balance_vnd"])}</div>'
                f'{bo_cua_html(items)}'
                f'<a class="btn big mt-3" href="/don-hang/{o["id"]}">Mở đơn: thêm phụ kiện, thu tiền, phiếu tính tiền</a>')
    else:
        tien = ('<div class="sub">Chưa tính tiền. Bán remote, motor, phụ kiện hay tính công '
                'sửa: bấm Tính tiền, rồi thêm dòng trên đơn.</div>'
                f'<form method="post" action="/viec/{v["id"]}/tinh-tien">'
                '<button class="btn big mt-3">Tính tiền</button></form>')
    xong = ('<div class="empty">Việc này đã xong.</div>' if v["done_at"] else
            '<div class="row">' + _post_btn(f'/nhac/{v["id"]}/xong', "Xong việc", next_url="/") + '</div>')
    return f"""
<div class="card">
  <div class="name">{esc(v["customer_name"])}</div>
  <div class="sub">{esc(v["phone"] or "—")}{f' · Đ/c: {esc(v["address"])}' if v.get("address") else ""}</div>
  {contact_buttons(v["phone"], v["zalo_phone"] or "", customer_id=v["customer_id"])}
  <div class="row"><a class="btn done" href="/khach/{v["customer_id"]}/sua?next=/viec/{v["id"]}">Sửa thông tin khách</a>{maps_button(v.get("address"))}</div>
  <div class="row">{viec_copy_button(v, "done grow")}</div>
</div>
<div class="card"><div class="sub strong">Tiền</div>{tien}</div>
<form method="post" action="/viec/{v["id"]}" class="card">
  <label class="mt-0">Việc</label>
  <input name="viec" required list="viec-goi-y" autocomplete="off" value="{esc(v["note"])}">
  <datalist id="viec-goi-y">{goi_y}</datalist>
  <label>Địa chỉ làm việc</label>
  <input name="address" autocomplete="off" value="{esc(v["dia_chi"] or "")}"
         placeholder="{esc(v["customer_address"] or "Trống = địa chỉ đã lưu của khách")}">
  <div class="row">
    <div class="grow"><label class="mt-0">Ngày lắp/giao</label>
      <input type="date" name="due_date" required value="{esc(v["due_date"])}"></div>
    <div class="grow"><label class="mt-0">Giờ</label>
      <input type="time" name="due_time" required value="{esc(v["due_time"])}"></div>
  </div>
  <button class="btn big mt-3">Lưu thay đổi</button>
</form>
{xong}"""


def today_page(chase: list, checkins: list, expiring: list, debts: list,
               reminders: list, reviews: list, summary: dict, kh_debts: list = None,
               debt_total: int = 0, bot_ready: bool = False,
               installs: list = None, today: str = "", upcoming: list = None,
               viec: list = None) -> str:
    kh_debts = kh_debts or []
    installs = installs or []
    upcoming = upcoming or []
    viec = viec or []
    # Stat-card row (GHL-style dashboard convention) — visible on all
    # viewports. The pipeline total reuses the already-existing
    # open_quotes_summary(); the task count is derived from the SAME lists
    # rendered below, so it can never disagree with what's listed on the
    # page. debt_total is the one exception: it comes from
    # store.debt_outstanding_total() (the /cong-no grand total, dealer +
    # every unpaid KH order) rather than from `debts`/`kh_debts` alone,
    # because those two lists are gated to "actionable today" — an order
    # that's unpaid but not yet past its nag grace period must still count
    # here, or the headline number quietly disagrees with /cong-no.
    task_count = (len(chase) + len(installs) + len(checkins) + len(expiring) + len(debts)
                  + len(reminders) + len(reviews) + len(kh_debts)
                  + sum(1 for r in viec if r["due_date"] <= today))
    stat_row = f"""
<div class="stat-row">
  <div class="stat-card"><div class="n">{task_count}</div><div class="lbl">Việc cần làm hôm nay</div></div>
  <div class="stat-card"><div class="n">{fmt_vnd_short(summary["total"])}</div><div class="lbl">Báo giá đang theo dõi</div></div>
  <div class="stat-card"><div class="n">{fmt_vnd_short(debt_total)}</div><div class="lbl">Công nợ quá hạn</div></div>
</div>"""
    viec_form = _viec_form(today)
    # Sắp lắp/giao (and a việc booked for a later day) is a heads-up, not a task
    # for today: it stays out of task_count but still keeps the board up.
    if task_count == 0 and not upcoming and not viec:
        return (stat_row + viec_form + '<div class="empty" style="padding-top:70px;font-size:18px">'
                "Hôm nay không có việc cần làm.</div>")

    # One board column per kind of work. Columns are lists of things to DO, not
    # stages a card moves between — nothing is dragged here; each card carries
    # the button that closes its own loop and then removes itself (data-ajax).
    cols = []

    def col(label: str, accent: str, cards: list) -> None:
        if cards:
            cols.append({"label": label, "accent": accent, "cards": cards})

    # Leads the board: a cửa due on the wall today outranks every follow-up.
    # "Đã lắp/giao xong" is the only button here that moves a production stage from
    # this page — it walks the đơn hàng straight to đã lắp đặt/đã giao, which is
    # what then feeds Xin đánh giá and Khách lẻ còn nợ.
    install_cards = []
    for o in installs:
        label = PRODUCT_LABELS.get(o["product"], "sản phẩm")
        overdue = bool(today and o["install_date"] < today)
        when = (f'<span class="chip warn">Quá hẹn {fmt_date(o["install_date"])}</span>'
                if overdue else '<span class="chip">Hôm nay</span>')
        gap = '<span class="chip warn">Gấp</span>' if o.get("urgent") else ""
        install_cards.append(f"""
  <div class="name">{esc(o["customer_name"])} {when} {gap}</div>
  <div class="sub">{esc(label.capitalize())} — {esc(STAGE_LABELS.get(o["stage"], o["stage"]))}{
      f' — {esc(o["address"])}' if o.get("address") else ""}</div>
  {contact_buttons(o["phone"], o["zalo_phone"], customer_id=o["customer_id"])}
  <div class="row"><a class="btn done" href="/don-hang/{o["id"]}">Xem đơn</a>{maps_button(o.get("address"))}</div>
  {INSTALL_REMINDER}
  <div class="row">
    <form method="post" action="/don-hang/{o["id"]}/giai-doan" class="flex grow" data-ajax="remove">
      <input type="hidden" name="stage" value="dang_lap">
      <input type="hidden" name="next" value="/">
      <button class="btn done w-full">Đã lắp/giao xong</button></form>
  </div>""")
    col("Lắp/giao hôm nay", "danger", install_cards)

    # Việc đã hẹn (sửa cửa / remote / motor from "+ Thêm việc"): the other kind
    # of trip to a khách's house, so it sits beside Lắp/giao hôm nay, by ngày + giờ.
    from datetime import date
    thu = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
    viec_cards = []
    for r in viec:
        d, gio = date.fromisoformat(r["due_date"]), esc(r["due_time"])
        n = (d - date.fromisoformat(today)).days
        when = (f'<span class="chip warn">Quá hẹn {d:%d/%m} · {gio}</span>' if n < 0
                else f'<span class="chip">Hôm nay · {gio}</span>' if n == 0
                else f'<span class="chip dl">Ngày mai · {gio}</span>' if n == 1
                else f'<span class="chip kh">{thu[d.weekday()]} {d:%d/%m} · {gio}</span>')
        don = (f'<div class="sub">Đơn #{r["order_id"]} · {fmt_vnd(r["don_vnd"] or 0)}</div>'
               if r["order_id"] else "")
        viec_cards.append(f"""
  <div class="name">{esc(r["customer_name"])} {when}</div>
  <div class="sub">{esc(r["note"])}{f' — Đ/c: {esc(r["address"])}' if r.get("address") else ' — <b>chưa có địa chỉ</b>'}</div>{don}
  {contact_buttons(r["phone"], r["zalo_phone"], customer_id=r["customer_id"])}
  <div class="row"><a class="btn done" href="/viec/{r["id"]}">Sửa · Tính tiền</a>{maps_button(r.get("address"))}</div>
  <div class="row">{viec_copy_button(r, "done grow")}{_post_btn(f'/nhac/{r["id"]}/xong', "Xong", next_url="/", data_ajax="remove")}</div>""")
    col("Việc đã hẹn", "brand", viec_cards)

    # Next to it, the week ahead: when (Ngày mai / thứ + ngày · còn N ngày) and
    # whether the xưởng is done, so a job that won't be ready shows red the day
    # before instead of on the day.
    upcoming_cards = []
    for o in upcoming:
        d = date.fromisoformat(o["install_date"])
        n = (d - date.fromisoformat(today)).days
        day = f"{thu[d.weekday()]} {d:%d/%m}"
        when = (f'<span class="chip dl">Ngày mai · {day}</span>' if n == 1
                else f'<span class="chip kh">{day} · còn {n} ngày</span>')
        if o["stage"] == "dang_san_xuat":
            ready = '<span class="chip won">Sản xuất xong</span>'
        else:
            made = f' · đã làm {o["made_n"]}/{o["items_n"]}' if o.get("items_n") else ""
            ready = f'<span class="chip {"warn" if n == 1 else "chasing"}">Chưa sản xuất xong{made}</span>'
        gap = '<span class="chip warn">Gấp</span>' if o.get("urgent") else ""
        label = PRODUCT_LABELS.get(o["product"], "sản phẩm")
        upcoming_cards.append(f"""
  <div class="name">{esc(o["customer_name"])} {gap}</div>
  <div class="sub">{when} {ready}</div>
  <div class="sub">{esc(label.capitalize())}{f' — Đ/c: {esc(o["address"])}' if o.get("address") else ' — <b>chưa có địa chỉ</b>'}</div>
  {contact_buttons(o["phone"], o["zalo_phone"], customer_id=o["customer_id"])}
  <div class="row"><a class="btn done" href="/don-hang/{o["id"]}">Xem đơn</a>{maps_button(o.get("address"))}</div>""")
    col("Sắp lắp/giao · 7 ngày tới", "info", upcoming_cards)

    chase_cards = []
    for q in chase:
        label = PRODUCT_LABELS.get(q["product"], "sản phẩm")
        msg = render("quote_followup_2" if q["nudge_level"] == 2 else "quote_followup_1",
                     ten=q["customer_name"], san_pham=label)
        badge = '<span class="badge">Lần 2</span>' if q["nudge_level"] == 2 else ""
        bot_row = (f'<div class="row">{_zalo_bot_btn("/bao-gia/" + str(q["id"]) + "/gui-zalo-bot", msg)}</div>'
                   if bot_ready and (q["zalo_phone"] or q["phone"]) else "")
        chase_cards.append(f"""
  <div class="name">{esc(q["customer_name"])} {badge}</div>
  <div class="sub">{esc(label.capitalize())} — {fmt_vnd(q["value_vnd"])} — gửi {q["days_sent"]} ngày trước</div>
  {contact_buttons(q["phone"], q["zalo_phone"], msg, customer_id=q["customer_id"])}
  {bot_row}
  <div class="row">{_post_btn(f'/bao-gia/{q["id"]}/da-nhan', "Đã nhắn", next_url="/", data_ajax="remove")}
  <a class="btn done" href="/bao-gia">Xem</a></div>""")
    col("Cần nhắc báo giá", "warn", chase_cards)

    col("Nhắc hôm nay", "brand", [f"""
  <div class="name">{esc(r["customer_name"])}</div>
  <div class="sub">{esc(r["note"])} — hẹn {fmt_date(r["due_date"])}</div>
  {contact_buttons(r["phone"], r["zalo_phone"], customer_id=r["customer_id"])}
  <div class="row">{_post_btn(f'/nhac/{r["id"]}/xong', "Xong", next_url="/", data_ajax="remove")}</div>""" for r in reminders])

    # Only reaches this queue once the đơn hàng is đã lắp đặt/đã giao —
    # store.orders_review_due() gates on stage, not just an install date.
    review_cards = []
    for o in reviews:
        label = PRODUCT_LABELS.get(o["product"], "sản phẩm")
        msg = render("review_request", ten=o["customer_name"], san_pham=label)
        bot_row = (f'<div class="row">{_zalo_bot_btn("/don-hang/" + str(o["id"]) + "/gui-zalo-bot", msg)}</div>'
                   if bot_ready and (o["zalo_phone"] or o["phone"]) else "")
        review_cards.append(f"""
  <div class="name">{esc(o["customer_name"])}</div>
  <div class="sub">{esc(label.capitalize())} — lắp/giao {fmt_date(o["install_date"])}</div>
  {contact_buttons(o["phone"], o["zalo_phone"], msg, customer_id=o["customer_id"])}
  {bot_row}
  <div class="row">{_post_btn(f'/don-hang/{o["id"]}/da-xin-danh-gia', "Đã xin", next_url="/", data_ajax="remove")}</div>""")
    col("Xin đánh giá", "ok", review_cards)

    col("Bảo trì 6 tháng", "info", [f"""
  <div class="name">{esc(o["customer_name"])}</div>
  <div class="sub">{esc(PRODUCT_LABELS.get(o["product"], "sản phẩm").capitalize())} — lắp/giao {fmt_date(o["install_date"])}</div>
  {contact_buttons(o["phone"], o["zalo_phone"],
                   render("checkin_6m", ten=o["customer_name"],
                          san_pham=PRODUCT_LABELS.get(o["product"], "sản phẩm")),
                   customer_id=o["customer_id"])}
  <div class="row">{_post_btn(f'/don-hang/{o["id"]}/da-bao-tri', "Đã bảo trì", next_url="/", data_ajax="remove")}</div>""" for o in checkins])

    col("Bảo hành sắp hết", "warn", [f"""
  <div class="name">{esc(o["customer_name"])}</div>
  <div class="sub">{esc(PRODUCT_LABELS.get(o["product"], "sản phẩm").capitalize())} — hết BH {fmt_date(o["expiry_date"])}</div>
  {contact_buttons(o["phone"], o["zalo_phone"],
                   render("warranty_expiring", ten=o["customer_name"],
                          san_pham=PRODUCT_LABELS.get(o["product"], "sản phẩm"),
                          ngay=fmt_date(o["expiry_date"])),
                   customer_id=o["customer_id"])}
  <div class="row">{_post_btn(f'/don-hang/{o["id"]}/da-nhan-bh', "Đã nhắn", next_url="/", data_ajax="remove")}</div>""" for o in expiring])

    col("Công nợ đại lý", "danger", [f"""
  <div class="name">{esc(d["name"])} <span class="chip warn">{fmt_vnd(d["balance"])}</span></div>
  <div class="sub">{f"trả lần cuối {fmt_date(d['last_payment'])}" if d["last_payment"] else "chưa trả lần nào"}</div>
  {contact_buttons(d["phone"], d["zalo_phone"],
                   render("debt_reminder", ten=d["name"], so_tien=fmt_vnd(d["balance"])),
                   customer_id=d["id"])}
  <div class="row"><a class="btn done" href="/cong-no/{d["id"]}">Xem sổ nợ</a></div>""" for d in debts])

    col("Khách lẻ còn nợ", "danger", [f"""
  <div class="name">{esc(o["customer_name"])} <span class="chip warn">{fmt_vnd(o["balance_vnd"])}</span></div>
  <div class="sub">{esc(PRODUCT_LABELS.get(o["product"], "sản phẩm").capitalize())} — lắp/giao {fmt_date(o["install_date"])} · còn nợ</div>
  {contact_buttons(o["phone"], o["zalo_phone"],
                   render("debt_reminder", ten=o["customer_name"], so_tien=fmt_vnd(o["balance_vnd"])),
                   customer_id=o["customer_id"])}
  <div class="row">
    <form method="post" action="/don-hang/{o["id"]}/thanh-toan" class="flex grow" data-ajax="remove">
      <input type="hidden" name="amount_vnd" value="{o["balance_vnd"]}">
      <input type="hidden" name="kind" value="thanh_toan">
      <input type="hidden" name="next" value="/">
      <button class="btn done w-full">Đã thu đủ</button></form>
    <a class="btn done" href="/don-hang/{o["id"]}">Xem đơn</a>
  </div>""" for o in kh_debts])

    return stat_row + viec_form + _board_html(cols)


# ---------------------------------------------------------------- customers

_KHACH_FILTERS = (("", "Tất cả"), ("KH", "Khách lẻ"), ("DL", "Đại lý"), ("no", "Còn nợ"))


def _khach_card_money(c: dict) -> str:
    if c.get("con_no", 0) > 0:
        return f'<div class="card-money"><b>{fmt_vnd(c["con_no"])}</b><small>còn nợ</small></div>'
    return ""


def customers_page(rows: list, q: str = "", loai: str = "", open_uncalled_count: int = 0) -> str:
    """Khách chính only (the route filters). Web leads live in Hàng đợi Leads
    until they buy — the banner below links there. Newest activity first
    (store.with_money); each card says what the khách bought and still owes.
    Only a đại lý carries a chip: nine in ten khách are khách lẻ."""
    qs = f"&q={quote_plus(q)}" if q else ""
    pills = '<nav class="filters">' + "".join(
        f'<a class="{"on" if loai == k else ""}" href="/khach?loai={k}{qs}">{lbl}</a>'
        for k, lbl in _KHACH_FILTERS) + "</nav>"
    # data-n/-p/-a carry the same folded name / phone / folded address the
    # server's list_customers() matches on, so typing filters the cards in place
    # with exactly the results "Tìm" would give — no round trip per keystroke.
    items = "".join(f"""
<div class="card" data-n="{esc(c.get("name_search") or "")}" data-p="{esc(c["phone"] or "")}" data-a="{esc(c.get("address_search") or "")}">
  <div class="card-top">
    <a href="/khach/{c["id"]}" class="card-main">
      <div class="name">{esc(c["name"])} {type_chip("DL") if c["type"] == "DL" else ""}</div>
      <div class="sub clip">{esc(c["phone"] or "—")}{f" · {esc(c['address'])}" if c.get("address") else ""}</div>
      <div class="sub">{f'{c["n_don"]} đơn · {fmt_vnd(c["tong_mua"])}' if c.get("n_don") else "Chưa có đơn"}</div>
    </a>
    {_khach_card_money(c)}
    <button type="button" class="kebab-btn" onclick="toggleCardMenu(event, this)" aria-label="Thêm thao tác">⋮</button>
  </div>
  <div class="card-menu" hidden>
    <a href="/khach/{c["id"]}/sua">Sửa thông tin</a>
    {f'<a href="tel:{esc(c["phone"])}">Gọi điện</a>' if c["phone"] else ""}
    <form method="post" action="/khach/{c["id"]}/xoa"
      onsubmit="return confirm('Xóa khách {esc(c["name"])}? Toàn bộ báo giá, đơn hàng, công nợ và nhắc hẹn của khách này sẽ bị xóa theo — không thể hoàn tác.') && confirm('Chắc chắn chứ? Bấm OK để xóa vĩnh viễn khách {esc(c["name"])} và toàn bộ dữ liệu liên quan.')">
      <button type="submit" class="danger">Xóa khách hàng</button>
    </form>
  </div>
</div>""" for c in rows) or (
        '<div class="empty">Chưa tìm thấy khách nào.</div>' if q or loai
        else '<div class="empty">Chưa có khách nào — bấm "+ Khách mới" để thêm.</div>'
    )
    banner = ""
    if open_uncalled_count > 0:
        banner = f"""
<a class="callout callout-danger" href="/leads">
  <b>Đang có {open_uncalled_count} khách mới chờ gọi ngay — vào xử lý →</b>
  Cam kết gọi lại trong 5 phút. Sau 15 phút chưa gọi hệ thống sẽ báo động Telegram.
</a>"""

    return f"""
{banner}
<form class="search" method="get" action="/khach">
  <input id="khach-q" name="q" value="{esc(q)}" placeholder="Tìm tên, SĐT hoặc địa chỉ…" autocomplete="off">
  <input type="hidden" name="loai" value="{esc(loai)}"><button>Tìm</button>
</form>
{pills}
<div class="list-head"><h2><span id="khach-n">{len(rows)}</span> khách · mới nhất</h2>
  <a class="btn done" href="/khach/moi">+ Khách mới</a></div>
<div class="cards-grid">{items}</div>
<div class="empty" id="khach-none" hidden>Chưa tìm thấy khách nào.</div>
<script>
// Live search: mirrors store.strip_diacritics / normalize_phone over the cards
// already on the page (the unfiltered list is every khách). With JS on, Enter/
// "Tìm" just closes the keyboard; with JS off the form still GETs ?q= as before.
(function () {{
  var input = document.getElementById('khach-q');
  var cards = document.querySelectorAll('.cards-grid > .card[data-n]');
  var none = document.getElementById('khach-none');
  var count = document.getElementById('khach-n');
  if (!input) return;
  input.form.addEventListener('submit', function (e) {{ e.preventDefault(); input.blur(); }});
  function fold(s) {{
    return s.toLowerCase().replace(/đ/g, 'd').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
  }}
  function filter() {{
    var raw = input.value.trim(), q = fold(raw), d = raw.replace(/\\D/g, '') || raw;
    var shown = 0;
    cards.forEach(function (c) {{
      var hit = !raw || c.dataset.n.indexOf(q) >= 0 || c.dataset.a.indexOf(q) >= 0
        || c.dataset.p.indexOf(d) >= 0;
      c.hidden = !hit;
      if (hit) shown++;
    }});
    count.textContent = shown;
    none.hidden = shown > 0 || !cards.length;
  }}
  input.addEventListener('input', filter);
  window.addEventListener('pageshow', filter);  // back from a khách keeps the typed text
}})();
function toggleCardMenu(ev, btn) {{
  ev.stopPropagation();
  var menu = btn.closest('.card').querySelector('.card-menu');
  var wasOpen = !menu.hidden;
  document.querySelectorAll('.card-menu').forEach(function(m) {{ m.hidden = true; }});
  menu.hidden = wasOpen;
}}
document.addEventListener('click', function() {{
  document.querySelectorAll('.card-menu').forEach(function(m) {{ m.hidden = true; }});
}});
</script>"""


def customer_form_page(c: dict = None, next_to: str = "") -> str:
    c = c or {}
    is_edit = bool(c.get("id"))
    action = f"/khach/{c['id']}/sua" if is_edit else "/khach/moi"
    nxt = f'<input type="hidden" name="next" value="{esc(next_to)}">' if next_to else ""
    cur_type = c.get("type") or "KH"
    cur_src = c.get("source") or ("khac" if is_edit else "")
    src_opts = ("" if is_edit else '<option value="" selected>— Chọn —</option>') + "".join(
        f'<option value="{v}" {"selected" if cur_src == v else ""}>{label}</option>'
        for v, label in SOURCE_LABELS.items()
    )
    return f"""
<form method="post" action="{action}">{nxt}
  <label>Tên khách *</label>
  <input name="name" required value="{esc(c.get("name", ""))}" placeholder="VD: Anh Hùng — Trần Phú">
  <label>Số điện thoại *</label>
  <input name="phone" required inputmode="tel" value="{esc(c.get("phone", ""))}">
  <label>Email</label>
  <input name="email" type="email" inputmode="email" value="{esc(c.get("email") or "")}" placeholder="VD: khach@gmail.com">
  <label>Loại khách</label>
  <div class="seg">
    <label><input type="radio" name="type" value="KH" {"checked" if cur_type == "KH" else ""}><span>Khách lẻ</span></label>
    <label><input type="radio" name="type" value="DL" {"checked" if cur_type == "DL" else ""}><span>Đại lý</span></label>
  </div>
  <label>Khách biết mình qua đâu?</label>
  <select name="source" required>{src_opts}</select>
  <label>Địa chỉ</label>
  <input name="address" value="{esc(c.get("address", ""))}">
  <label>Ghi chú</label>
  <textarea name="note">{esc(c.get("note", ""))}</textarea>
  <label>Số Zalo (nếu khác SĐT)</label>
  <input name="zalo_phone" inputmode="tel" value="{esc(c.get("zalo_phone", ""))}">
  <button class="btn big mt-4">{"Lưu thay đổi" if is_edit else "Thêm khách"}</button>
</form>"""


# ---------------------------------------------------------------- intake wizard
# Colour options per door type. Not priced — captured into quote_items.mau_sac,
# kept here (presentation data), not in pricing.py. Three shapes:
#   {"options": [...]}                  -> one fixed palette (nhôm kính)
#   {"depends_on": <field>, "map": {}}  -> palette varies by another selector (cửa cuốn)
#   {"components": [...]}               -> several colour PARTS, all shown at once
#                                           (cửa kéo) — not alternatives to pick between
# Cửa cuốn màu follows Công nghệ (Đức/Úc each have their own; Đài Loan/Inox keep
# the generic list). Cửa kéo carries two colour parts on every unit — khung U and
# nhíp, always shown — plus a third (lá) that only exists when Loại ("cong_nghe")
# is "Có lá"; each part has its own palette. Lá is gated by the existing Có
# lá/Không lá field, not a separate selector.
_CUON_GENERIC = ["ghi sần", "kem", "xanh"]
_WIZARD_COLORS = {
    "cua_cuon": {"depends_on": "cong_nghe", "map": {
        "Cửa cuốn công nghệ Đức": ["trắng", "ghi", "kem"],
        "Cửa cuốn công nghệ Úc": ["xanh", "trắng", "ghi", "kem"],
        "Cửa cuốn công nghệ Đài Loan": _CUON_GENERIC,
        "Inox": _CUON_GENERIC,
    }},
    "cua_keo": {"components": [
        {"key": "u", "tag": "U", "label": "Màu khung U",
         "options": ["xanh", "kem", "ghi", "trắng", "xám xingfa", "xám bình thường"]},
        {"key": "nhip", "tag": "Nhíp", "label": "Màu nhíp",
         "options": ["trắng", "ghi", "kem", "xám xingfa"]},
        {"key": "la", "tag": "Lá", "label": "Màu lá",
         "options": ["xanh", "xanh xám", "kem", "xám xingfa", "ghi", "xám thường"],
         "show_if": {"field": "cong_nghe", "equals": "Có lá"}},
    ]},
    "nhom_kinh": {"options": ["xám xingfa", "trắng", "giả gỗ"]},
}
# Every palette colour above, deduped — tap-suggestions for the free-text Màu
# field on the đơn hàng editors. Free text (not a select) so a cửa kéo line's
# "U: xanh · Nhíp: trắng" round-trips untouched.
_MAU_SAC_DATALIST = '<datalist id="mau-sac-list">' + "".join(
    f'<option value="{esc(c)}">' for c in dict.fromkeys(
        c for spec in _WIZARD_COLORS.values()
        for opts in (spec["map"].values() if "map" in spec
                     else [p["options"] for p in spec["components"]] if "components" in spec
                     else [spec["options"]])
        for c in opts)) + '</datalist>'
# Built once (no f-string → no brace doubling). Uses event delegation on
# #units-container so dynamically-built blocks carry no inline handlers.
_WIZARD_JS = r"""
var STEP_LABELS = {1:'Bước 1/3 — Thông tin khách', 2:'Bước 2/3 — Chọn cửa & phụ kiện', 3:'Bước 3/3 — Chi phí khác & cọc'};
function curStep(){ return parseInt(document.querySelector('.wiz-step.active').dataset.step); }
function showStep(n){
  document.querySelectorAll('.wiz-step').forEach(function(s){ s.classList.toggle('active', parseInt(s.dataset.step)===n); });
  document.getElementById('wizbar').style.width = Math.round(n*100/3)+'%';
  document.getElementById('wizlabel').textContent = STEP_LABELS[n];
  var ab=document.getElementById('addbar'); if(ab) ab.hidden = (n!==2);  // sticky add-bar only while choosing cửa
  window.scrollTo(0,0);
}
function firstIncompleteUnit(){
  var bad=null;
  document.querySelectorAll('.unit-block').forEach(function(b){
    if(bad) return;
    var ngang=parseInt(b.querySelector('.u-ngang').value)||0;
    var cao=parseInt(b.querySelector('.u-cao').value)||0;
    var tenEl=unitField(b,'ten');
    if(!ngang || !cao || !unitTotal(b) || (tenEl && !tenEl.value.trim())) bad=b;
  });
  return bad;
}
// A phụ kiện row needs both tên and giá (0 = đã bao gồm) — a forgotten price
// must not print as "Đã bao gồm" on the báo giá. Remove a row with ×.
function firstIncompletePk(){
  var bad=null;
  document.querySelectorAll('.unit-block .pk-row').forEach(function(r){
    if(bad) return;
    var f=r.querySelectorAll('input');
    if(!f[0].value.trim() || f[2].value.replace(/[^0-9]/g,'')==='') bad=r;
  });
  return bad;
}
var PK_ALERT='Mỗi phụ kiện cần có tên và giá (ghi 0 nếu đã bao gồm) — hoặc bấm × để bỏ dòng đó';
// The phụ kiện box's context: this block's cửa (area, công nghệ, số lượng)
// and the KH/ĐL price table — see pkAdd in the page script.
function pkCtx(box){
  var b=box.closest('.unit-block');
  var ngang=parseInt(b.querySelector('.u-ngang').value)||0;
  var cao=parseInt(b.querySelector('.u-cao').value)||0;
  var cnEl=unitField(b,'cong_nghe');
  return {area:ngang*cao/1000000, cn:cnEl?cnEl.value:'', sl:unitQty(b), ct:customerType()};
}
function pkChanged(){ updateTotal(); }
function pkBox(type){
  return '<div class="pk-box"><div class="pk-head">Phụ kiện của cửa này</div>'
    + '<div class="pk-hint">' + PK_HINT + '</div>'
    + '<div class="pk-list"></div>'
    + PK_QUICK + (type==='cua_cuon' ? PK_CATALOG : type==='nhom_kinh' ? PK_NK : '')
    + '<div class="pk-sum" hidden></div></div>';
}
function phoneOk(){ return /^[0-9]{10}$/.test(document.getElementById('c_phone').value.trim()); }

// ---- khách cũ: type-ahead + pick. A đại lý ordering every week gets typed in
// once, then picked; the pick rides along as customer_id so the server attaches
// the báo giá to that card instead of minting a duplicate.
var CUST_HITS=[], custTimer=null, custSeq=0;
function repriceAll(){ document.querySelectorAll('.unit-block').forEach(function(b){ priceUnit(b); }); }
function hideCustHits(){
  var box=document.getElementById('cust-hits');
  box.hidden=true; box.innerHTML=''; CUST_HITS=[];
}
function renderCustHits(hits){
  var box=document.getElementById('cust-hits');
  box.innerHTML=''; CUST_HITS=hits;
  if(!hits.length){ box.hidden=true; return; }
  hits.forEach(function(h,i){
    // built with textContent, never innerHTML — these strings are customer-typed
    var row=document.createElement('button');
    row.type='button'; row.className='cust-hit'; row.dataset.i=i;
    var top=document.createElement('span'); top.className='ch-top';
    var nm=document.createElement('span'); nm.className='ch-name'; nm.textContent=h.name;
    var chip=document.createElement('span'); chip.className='chip '+(h.type==='DL'?'dl':'kh');
    chip.textContent=(h.type==='DL')?'Đại lý':'Khách lẻ';
    top.appendChild(nm); top.appendChild(chip);
    var sub=document.createElement('span'); sub.className='ch-sub';
    sub.textContent=h.phone+(h.address?' · '+h.address:'');
    row.appendChild(top); row.appendChild(sub);
    box.appendChild(row);
  });
  box.hidden=false;
}
function custSearch(v){
  v=(v||'').trim();
  if(v.length<3){ hideCustHits(); return; }
  var seq=++custSeq;  // a slow earlier response must not overwrite a newer one
  fetch('/api/khach/tim?q='+encodeURIComponent(v), {credentials:'same-origin'})
    .then(function(r){ return r.ok?r.json():{hits:[]}; })
    .then(function(d){ if(seq===custSeq) renderCustHits(d.hits||[]); })
    .catch(function(){ if(seq===custSeq) hideCustHits(); });
}
function pickCustomer(h){
  if(!h) return;
  document.getElementById('customer_id').value=h.id;
  document.getElementById('c_name').value=h.name;
  document.getElementById('c_phone').value=h.phone;
  // only fill what's on the card — never blank out something already typed here
  [['c_email',h.email],['c_address',h.address],['c_zalo',h.zalo_phone],['c_source',h.source]]
    .forEach(function(p){ if(p[1]) document.getElementById(p[0]).value=p[1]; });
  var radio=document.querySelector('input[name=type][value="'+h.type+'"]');
  if(radio && !radio.checked){ radio.checked=true; repriceAll(); }  // KH/ĐL = which price table
  document.getElementById('cust-picked-name').textContent =
    'Khách cũ: '+h.name+' — báo giá này gắn vào khách đó';
  document.getElementById('cust-picked').hidden=false;
  hideCustHits();
}
function clearCustPick(){
  document.getElementById('customer_id').value='';
  document.getElementById('cust-picked').hidden=true;
  ['c_name','c_phone','c_email','c_address','c_zalo','c_source'].forEach(function(id){
    document.getElementById(id).value='';
  });
  hideCustHits();
  document.getElementById('c_name').focus();
}
(function(){
  ['c_name','c_phone'].forEach(function(id){
    document.getElementById(id).addEventListener('input', function(){
      var pick=document.getElementById('customer_id');
      if(pick.value){  // typing over a picked card means "not that person"
        pick.value=''; document.getElementById('cust-picked').hidden=true;
      }
      var v=this.value;
      clearTimeout(custTimer);
      custTimer=setTimeout(function(){ custSearch(v); }, 250);
    });
  });
  document.getElementById('cust-hits').addEventListener('click', function(e){
    var row=e.target.closest('.cust-hit');
    if(row) pickCustomer(CUST_HITS[parseInt(row.dataset.i)]);
  });
  // switching KH/ĐL swaps the price table — the preview has to follow
  document.querySelectorAll('input[name=type]').forEach(function(r){
    r.addEventListener('change', repriceAll);
  });
})();
function wizNext(){
  var s=curStep();
  if(s===1){
    if(!document.getElementById('c_name').value.trim()){
      showStep(1); alert('Cần nhập Tên khách'); return;
    }
    if(!phoneOk()){ showStep(1); alert('Số điện thoại phải gồm đúng 10 chữ số'); return; }
    if(!document.getElementById('c_source').value){ showStep(1); alert('Chọn "Khách biết mình qua đâu?"'); return; }
    showStep(2);
  } else if(s===2){
    var bad=firstIncompleteUnit();
    if(bad){ bad.scrollIntoView({behavior:'smooth',block:'center'}); alert('Mỗi cửa cần đủ kích thước và giá (theo bảng giá hoặc nhập tay); mục "Khác" cần thêm tên sản phẩm'); return; }
    var badPk=firstIncompletePk();
    if(badPk){ badPk.scrollIntoView({behavior:'smooth',block:'center'}); alert(PK_ALERT); return; }
    showStep(3);
  }
}
function wizBack(){ var s=curStep(); if(s>1) showStep(s-1); }
function customerType(){ return document.querySelector('input[name=type]:checked').value; }
function optionHtml(list, blank){
  return list.map(function(o){ return '<option value="'+o+'">'+(o||blank||'— Chọn —')+'</option>'; }).join('');
}
// Nhôm kính's empty mẫu is a choice ("— Nhập giá tay —"), not a missing one.
function blankMau(type){
  var c=DOOR_CONFIG[type];
  return !!(c && c.fields.some(function(f){ return f.key==='mau' && f.blank; }));
}
function quickAdd(type){
  var cont=document.getElementById('units-container');
  var block=buildUnit(type);
  cont.appendChild(block);
  renumber(); updateTotal();
  // bring the new block into view above the sticky bar and start filling it in
  block.scrollIntoView({behavior:'smooth', block:'center'});
  var first=block.querySelector('input, select');
  if(first) first.focus({preventScroll:true});
}
function renumber(){
  var counts={};
  document.querySelectorAll('.unit-block').forEach(function(b){
    var t=b.dataset.type; counts[t]=(counts[t]||0)+1;
    b.querySelector('.uhead .lbl').textContent = (DOOR_CONFIG[t]?DOOR_CONFIG[t].label:'Khác') + ' #' + counts[t];
  });
}
function colorSpec(type){ return COLORS[type]||{}; }
function colorOptionsFor(type, driverVal){
  var spec=colorSpec(type);
  if(spec.options) return spec.options;          // fixed palette (nhôm kính)
  if(spec.map) return spec.map[driverVal]||[];   // varies by cong_nghe (cửa cuốn)
  return [];
}
function buildColorFields(type){
  var spec=colorSpec(type);
  if(spec.components){  // cửa kéo: several always-on colour PARTS (one may be gated)
    return spec.components.map(function(c){
      var hidden = c.show_if ? ' style="display:none"' : '';
      return '<div class="fld color-comp" data-comp="'+c.key+'"'+hidden+'>'
           + '<label>'+c.label+'</label>'
           + '<select data-key="mau_'+c.key+'"><option value="">— Chọn màu —</option>'+optionHtml(c.options)+'</select></div>';
    }).join('');
  }
  var initColors=spec.options||[];  // fixed palette shows now; dynamic (cửa cuốn) waits for its driver
  return '<div class="fld"><label>Màu</label><select data-key="mau_sac"><option value="">— Chọn màu —</option>'+optionHtml(initColors)+'</select></div>';
}
function buildUnit(type){
  var div=document.createElement('div');
  div.className='unit-block'; div.dataset.type=type;
  if(type==='khac'){  // free-form item: name + kích thước + đơn giá tay (no catalog)
    div.innerHTML =
      '<div class="uhead"><span class="lbl">Khác</span>'
      + '<button type="button" class="ux">&times;</button></div>'
      + '<div class="fld"><label>Tên sản phẩm</label><input data-key="ten" placeholder="VD: Mái tôn, lưới an toàn..."></div>'
      + '<div class="field-grid">'
      +   '<div class="fld"><label>Ngang (mm)</label><input class="u-ngang" inputmode="numeric" placeholder="VD: 3000"></div>'
      +   '<div class="fld"><label>Cao (mm)</label><input class="u-cao" inputmode="numeric" placeholder="VD: 2200"></div>'
      +   '<div class="fld"><label>Số lượng</label>'+qtyStepper()+'</div>'
      + '</div>'
      + '<div class="unit-price manual">Nhập đơn giá tay (đ/m²)</div>'
      + '<label class="u-manual-toggle" style="display:none"><input type="checkbox" class="u-manual-on" checked> Giá đặc biệt (nhập tay)</label>'
      + '<div class="u-manual-wrap"><label>Đơn giá tay (đ/m²)</label><input class="u-manual" inputmode="numeric" placeholder="VD: 1.300.000">'
      +   '<label>Hoặc thành tiền 1 bộ (sửa tay)</label><input class="u-tay" inputmode="numeric" placeholder="VD: 2.100.000"></div>'
      + '<div class="fld"><label>Ghi chú</label><textarea data-key="ghi_chu" rows="2" placeholder="VD: khách yêu cầu ray nhôm, lắp mặt trong..."></textarea></div>'
      + pkBox(type);
    return div;
  }
  var cfg=DOOR_CONFIG[type];
  var fields='';
  cfg.fields.forEach(function(f){
    var opts = (f.type==='select-dynamic') ? '<option value="">— Chọn —</option>' : optionHtml(f.options);
    fields += '<div class="fld"><label>'+f.label+'</label><select data-key="'+f.key+'">'+opts+'</select></div>';
  });
  fields += buildColorFields(type);
  div.innerHTML =
    '<div class="uhead"><span class="lbl">'+cfg.label+'</span><button type="button" class="ux">&times;</button></div>'
    + '<div class="field-grid">'+fields+'</div>'
    + '<div class="field-grid">'
    +   '<div class="fld"><label>Ngang (mm)</label><input class="u-ngang" inputmode="numeric" placeholder="VD: 3000"></div>'
    +   '<div class="fld"><label>Cao (mm)</label><input class="u-cao" inputmode="numeric" placeholder="VD: 2200"></div>'
    +   '<div class="fld"><label>Số lượng</label>'+qtyStepper()+'</div>'
    + '</div>'
    + '<div class="unit-price">Chọn đầy đủ để xem giá</div>'
    + '<label class="u-manual-toggle"><input type="checkbox" class="u-manual-on"> Giá đặc biệt (nhập tay)</label>'
    + '<div class="u-manual-wrap" style="display:none"><label>Đơn giá tay (đ/m²)</label><input class="u-manual" inputmode="numeric" placeholder="VD: 1.300.000">'
    +   '<label>Hoặc thành tiền 1 bộ (sửa tay)</label><input class="u-tay" inputmode="numeric" placeholder="VD: 2.100.000"></div>'
    + '<div class="fld"><label>Ghi chú</label><textarea data-key="ghi_chu" rows="2" placeholder="'
    +   (type==='nhom_kinh' ? 'VD: Phòng ngủ 1 · cửa số 2' : 'VD: khách yêu cầu ray nhôm, lắp mặt trong...')
    + '"></textarea></div>'
    + pkBox(type);
  return div;
}
function unitField(b,key){ return b.querySelector('[data-key="'+key+'"]'); }
function onUnitField(b,key){
  var type=b.dataset.type;
  if(type==='khac'){ priceUnit(b); return; }  // no catalog fields to cascade
  var cfg=DOOR_CONFIG[type];
  cfg.fields.forEach(function(f){
    if(f.type==='select-dynamic' && f.depends_on===key){
      var val=unitField(b,key).value;
      var opts=(f.option_map && f.option_map[val]) || [''];
      unitField(b,f.key).innerHTML=optionHtml(opts, f.blank);
    }
  });
  var spec=colorSpec(type);
  if(spec.depends_on===key){  // cong_nghe (cửa cuốn) changed -> refresh Màu
    var scEl=unitField(b,'mau_sac');
    if(scEl) scEl.innerHTML='<option value="">— Chọn màu —</option>'+optionHtml(colorOptionsFor(type, unitField(b,key).value));
  }
  if(spec.components){  // cửa kéo: Loại changed -> show/hide the gated Lá colour part
    spec.components.forEach(function(c){
      if(c.show_if && c.show_if.field===key){
        var wrap=b.querySelector('.color-comp[data-comp="'+c.key+'"]');
        if(wrap) wrap.style.display = (unitField(b,key).value===c.show_if.equals) ? '' : 'none';
      }
    });
  }
  priceUnit(b);
}
function unitQty(b){ var el=b.querySelector('.u-sl'); return Math.max(1, parseInt(el?el.value:1)||1); }
function qtyText(unit, sl, label){
  // ×N line: show the per-door price alongside the line total, so the big
  // number is never read as the price of one cửa.
  if(sl>1) return 'Thành tiền: '+(unit*sl).toLocaleString('vi-VN')+'đ ('
    +sl+' cửa × '+unit.toLocaleString('vi-VN')+'đ, '+label+')';
  return 'Thành tiền: '+unit.toLocaleString('vi-VN')+'đ ('+label+')';
}
// Bảng giá values are stored ÷1000 (1450 = 1.450.000đ/m²) — see pricing.line_total.
function perM2(price){ return (price*1000).toLocaleString('vi-VN')+'đ/m²'; }
function tierLabel(t){ return t==='DL' ? 'bảng giá đại lý' : 'bảng giá khách lẻ'; }
function priceUnit(b){
  var type=b.dataset.type;
  var cnEl=unitField(b,'cong_nghe'); var mEl=unitField(b,'mau');
  var cn=cnEl?cnEl.value:''; var m=mEl?mEl.value:'';
  var ngang=parseInt(b.querySelector('.u-ngang').value)||0;
  var cao=parseInt(b.querySelector('.u-cao').value)||0;
  var sl=unitQty(b);
  var table=(customerType()==='DL')?PRICES_DL:PRICES_KH;
  var key=(type==='cua_keo')?('Cửa Kéo|'+cn+' - '+m):(cn+'|'+m);
  var price=table[key];
  var priceEl=b.querySelector('.unit-price');
  var manualWrap=b.querySelector('.u-manual-wrap');
  var manualOn=b.querySelector('.u-manual-on').checked;
  var needMau=!price && mEl && !m && mEl.options.length>1 && !blankMau(type);  // công nghệ picked, mẫu not yet
  var manualActive=manualOn || (!price && (cn||m) && !needMau);
  if(manualActive){
    manualWrap.style.display='block'; priceEl.classList.add('manual');
    var tay=parseInt(b.querySelector('.u-tay').value.replace(/[^0-9]/g,''))||0;  // thành tiền 1 bộ beats đ/m²
    var dg=parseInt(b.querySelector('.u-manual').value.replace(/[^0-9]/g,''))||0;
    var mtotal=tay || ((dg && ngang && cao)?Math.floor(dg*ngang*cao/1000000):0);
    b.dataset.match='0'; b.dataset.manual='1'; b.dataset.total=mtotal*sl;
    if(mtotal) priceEl.textContent=qtyText(mtotal, sl, tay?'thành tiền sửa tay':'giá đặc biệt');
    else if(manualOn) priceEl.textContent='Nhập đơn giá tay (đ/m²)';
    else priceEl.textContent='Không có bảng giá — nhập đơn giá tay (đ/m²)';
  } else if(price && ngang && cao){
    var total=Math.floor(price*ngang*cao/1000);
    priceEl.textContent=qtyText(total, sl, 'bảng giá '+perM2(price));
    priceEl.classList.remove('manual'); manualWrap.style.display='none';
    b.dataset.match='1'; b.dataset.manual='0'; b.dataset.total=total*sl;
  } else if(price){
    // Công nghệ + mẫu picked, sizes not yet — show the đơn giá straight away.
    b.dataset.match='0'; b.dataset.manual='0'; b.dataset.total=0;
    priceEl.textContent='Đơn giá: '+perM2(price)+' ('+tierLabel(customerType())+') — nhập ngang × cao để tính thành tiền';
    priceEl.classList.remove('manual'); manualWrap.style.display='none';
  } else {
    b.dataset.match='0'; b.dataset.manual='0'; b.dataset.total=0;
    priceEl.textContent=needMau ? 'Chọn mẫu để xem đơn giá' : 'Chọn đầy đủ để xem giá';
    priceEl.classList.remove('manual'); manualWrap.style.display='none';
  }
  pkRefresh(b.querySelector('.pk-box'));  // untouched quick-adds follow the cửa
  updateTotal();
}
function unitTotal(b){ return parseInt(b.dataset.total)||0; }
function updateTotal(){
  var sum=0, doors=0; var blocks=document.querySelectorAll('.unit-block');
  // Count actual doors, not blocks — one ×5 block is five cửa. Each cửa's
  // phụ kiện count toward the total too.
  blocks.forEach(function(b){ sum+=unitTotal(b)+pkTotal(b.querySelector('.pk-box')); doors+=unitQty(b); });
  var gt=document.getElementById('grandtotal');
  if(gt){ gt.textContent = blocks.length
    ? 'Tổng tạm tính: '+sum.toLocaleString('vi-VN')+'đ ('+doors+' cửa)'
    : 'Chưa có cửa nào — bấm nút để thêm'; }
  var hint=document.getElementById('units-empty');
  if(hint) hint.style.display = blocks.length ? 'none' : 'block';
}
function removeUnit(b){ b.remove(); renumber(); updateTotal(); }
function qtyStepper(){
  // −/+ around the number: the parents set số lượng with a thumb on a phone,
  // and the box still takes a typed value for the odd "12 cửa" order.
  return '<div class="qty-step">'
    + '<button type="button" class="u-sl-minus" aria-label="Bớt một cửa">−</button>'
    + '<input class="u-sl" inputmode="numeric" value="1" aria-label="Số lượng cửa">'
    + '<button type="button" class="u-sl-plus" aria-label="Thêm một cửa">+</button>'
    + '</div>';
}
function stepQty(b, d){
  var el=b.querySelector('.u-sl');
  el.value=Math.min(MAX_SL, Math.max(1, (parseInt(el.value)||1)+d));
  priceUnit(b);
}
(function(){
  var cont=document.getElementById('units-container');
  cont.addEventListener('change', function(e){
    var b=e.target.closest('.unit-block'); if(!b) return;
    if(e.target.dataset.key){ onUnitField(b, e.target.dataset.key); }
    else if(e.target.classList.contains('u-manual-on')){ priceUnit(b); }
  });
  cont.addEventListener('input', function(e){
    var b=e.target.closest('.unit-block'); if(!b) return;
    if(e.target.classList.contains('u-ngang') || e.target.classList.contains('u-cao')
       || e.target.classList.contains('u-sl')){
      e.target.value=e.target.value.replace(/[^0-9]/g,''); priceUnit(b);
    } else if(e.target.classList.contains('u-manual') || e.target.classList.contains('u-tay')){ fmtMoney(e.target); priceUnit(b); }
  });
  cont.addEventListener('click', function(e){
    if(e.target.classList.contains('ux')){ removeUnit(e.target.closest('.unit-block')); }
    else if(e.target.classList.contains('u-sl-minus')){ stepQty(e.target.closest('.unit-block'), -1); }
    else if(e.target.classList.contains('u-sl-plus')){ stepQty(e.target.closest('.unit-block'), 1); }
  });
})();
function addExtraAccRow(){
  var cont=document.getElementById('extra-acc-container');
  var div=document.createElement('div');
  div.className='acc-row-custom';
  div.innerHTML =
    '<input type="text" class="ax-name" placeholder="VD: Phí vận chuyển">'
    + '<input type="number" class="ax-qty" min="1" value="1" inputmode="numeric">'
    + '<input type="text" class="ax-price" inputmode="numeric" placeholder="Giá (VND)" oninput="fmtMoney(this)">'
    + '<button type="button" class="ux">&times;</button>';
  cont.appendChild(div);
}
(function(){
  var cont=document.getElementById('extra-acc-container');
  cont.addEventListener('click', function(e){
    if(e.target.classList.contains('ux')){ e.target.closest('.acc-row-custom').remove(); }
  });
})();
function unitColorText(b){
  var type=b.dataset.type;
  var spec=colorSpec(type);
  if(spec.components){  // cửa kéo: join the visible parts, e.g. "U: xanh · Nhíp: trắng"
    var parts=[];
    spec.components.forEach(function(c){
      var wrap=b.querySelector('.color-comp[data-comp="'+c.key+'"]');
      if(wrap && wrap.style.display==='none') return;  // gated part not active (Không lá) -> skip
      var el=unitField(b,'mau_'+c.key);
      if(el && el.value) parts.push(c.tag+': '+el.value);
    });
    return parts.join(' · ');
  }
  var scEl=unitField(b,'mau_sac');
  return scEl?scEl.value:'';
}
function serializeWizard(){
  var units=[];
  document.querySelectorAll('.unit-block').forEach(function(b){
    var cnEl=unitField(b,'cong_nghe'); var mEl=unitField(b,'mau');
    var tenEl=unitField(b,'ten');
    units.push({
      product:b.dataset.type,
      ten:tenEl?tenEl.value.trim():'',
      cong_nghe:cnEl?cnEl.value:'',
      mau:mEl?mEl.value:'',
      khoa:(unitField(b,'khoa')||{}).value||'',
      ray_mang:(unitField(b,'ray_mang')||{}).value||'',
      mau_sac:unitColorText(b),
      ghi_chu:unitField(b,'ghi_chu').value.trim(),
      ngang:parseInt(b.querySelector('.u-ngang').value)||0,
      cao:parseInt(b.querySelector('.u-cao').value)||0,
      so_luong:unitQty(b),
      manual:b.querySelector('.u-manual-on').checked?'1':'',
      gia_manual:b.querySelector('.u-manual').value.replace(/[^0-9]/g,''),
      thanh_tien_tay:b.querySelector('.u-tay').value.replace(/[^0-9]/g,''),
      phu_kien:pkLines(b.querySelector('.pk-box'))
    });
  });
  document.getElementById('units').value=JSON.stringify(units);
  // Step 3: chi phí khác that belong to no cửa -> the báo giá's accessories.
  var accs=[];
  document.querySelectorAll('#extra-acc-container .acc-row-custom').forEach(function(row){
    var name=row.querySelector('.ax-name').value.trim().replace(/,/g,' ').replace(/\sx(?=\d)/g,' ').replace(/\s=/g,' ').trim();
    var qty=parseInt(row.querySelector('.ax-qty').value)||1;
    var price=parseInt(row.querySelector('.ax-price').value.replace(/[^0-9]/g,''))||0;
    if(name && price) accs.push(name+' x'+qty+' ='+price);
  });
  document.getElementById('accessories').value=accs.join(', ');
}
document.getElementById('wizform').addEventListener('submit', function(e){
  if(!document.getElementById('c_name').value.trim() || !phoneOk()){
    e.preventDefault(); showStep(1); alert('Cần nhập Tên và Số điện thoại (đúng 10 chữ số)'); return;
  }
  if(!document.getElementById('c_source').value){
    e.preventDefault(); showStep(1); alert('Chọn "Khách biết mình qua đâu?"'); return;
  }
  var bad=firstIncompleteUnit();
  if(bad){ e.preventDefault(); showStep(2); bad.scrollIntoView({behavior:'smooth',block:'center'}); alert('Mỗi cửa cần đủ kích thước và giá (theo bảng giá hoặc nhập tay); mục "Khác" cần thêm tên sản phẩm'); return; }
  var badPk=firstIncompletePk();
  if(badPk){ e.preventDefault(); showStep(2); badPk.scrollIntoView({behavior:'smooth',block:'center'}); alert(PK_ALERT); return; }
  serializeWizard();
});
"""


def intake_wizard_page(today: str) -> str:
    """3-step new-customer intake (customer → doors → accessories/deposit),
    reconstructed from the reference prototype. One POST to /khach/tiep-nhan
    creates the customer and, if any door units were added, a multi-item quote
    (server re-prices authoritatively via pricing.get_price)."""
    # Blank first option: a silent default ("Giới thiệu") would file every paid
    # lead as a referral, so staff must pick. wizNext/submit enforce it.
    src_opts = '<option value="">— Chọn —</option>' + "".join(
        f'<option value="{v}">{label}</option>' for v, label in SOURCE_LABELS.items())
    # Sticky add-bar buttons: one per door type (short label, "Cửa " stripped) + Khác.
    add_btns = "".join(
        f'<button type="button" class="addbtn" onclick="quickAdd(\'{key}\')">+ {esc(cfg["label"].replace("Cửa ", ""))}</button>'
        for key, cfg in DOOR_CONFIG.items()
    ) + '<button type="button" class="addbtn khac" onclick="quickAdd(\'khac\')">+ Khác</button>'
    consts = (
        "const DOOR_CONFIG = " + json.dumps(DOOR_CONFIG, ensure_ascii=False) + ";\n"
        "const PRICES_KH = " + json.dumps(_PRICES_KH, ensure_ascii=False) + ";\n"
        "const PRICES_DL = " + json.dumps(_PRICES_DL, ensure_ascii=False) + ";\n"
        "const COLORS = " + json.dumps(_WIZARD_COLORS, ensure_ascii=False) + ";\n"
        "const PK_NHANH = " + json.dumps(_PK_NHANH, ensure_ascii=False) + ";\n"
        "const PK_HINT = " + json.dumps(_PK_HINT, ensure_ascii=False) + ";\n"
        "const PK_QUICK = " + json.dumps(_PK_QUICK, ensure_ascii=False) + ";\n"
        "const PK_CATALOG = " + json.dumps(_PK_CATALOG, ensure_ascii=False) + ";\n"
        "const PK_NK = " + json.dumps(_PK_NK, ensure_ascii=False) + ";\n"
        f"const MAX_SL = {pricing.MAX_SO_LUONG};\n"
    )
    script = "<script>\n" + consts + _WIZARD_JS + "</script>"
    return f'''
<div class="wiz-steplabel" id="wizlabel">Bước 1/3 — Thông tin khách</div>
<div class="wiz-progress"><div class="bar" id="wizbar" style="width:33%"></div></div>
<form method="post" action="/khach/tiep-nhan" id="wizform">
  <input type="hidden" name="units" id="units">
  <input type="hidden" name="accessories" id="accessories">
  <input type="hidden" name="customer_id" id="customer_id">

  <div class="wiz-step active" data-step="1">
    <div class="card">
      <div class="card-title">Thông tin khách hàng</div>
      <div class="cust-picked" id="cust-picked" hidden>
        <span class="grow" id="cust-picked-name"></span>
        <button type="button" class="btn done" onclick="clearCustPick()">Khách mới</button>
      </div>
      <label>Loại khách</label>
      <div class="seg">
        <label><input type="radio" name="type" value="KH" checked><span>Khách lẻ</span></label>
        <label><input type="radio" name="type" value="DL"><span>Đại lý</span></label>
      </div>
      <div class="field-grid">
        <div class="fld"><label>Tên khách *</label>
          <input name="name" id="c_name" autocomplete="off" placeholder="VD: Anh Hùng — Trần Phú"></div>
        <div class="fld"><label>Số điện thoại *</label>
          <input name="phone" id="c_phone" inputmode="numeric" maxlength="10" autocomplete="off"
            oninput="this.value=this.value.replace(/[^0-9]/g,'').slice(0,10)"></div>
      </div>
      <div class="cust-hits" id="cust-hits" hidden></div>
      <div class="cust-tip">Gõ 3 ký tự tên hoặc số điện thoại — nếu là khách/đại lý cũ, bấm chọn để khỏi nhập lại.</div>
      <div class="field-grid">
        <div class="fld"><label>Email</label><input name="email" id="c_email" type="email" inputmode="email"></div>
        <div class="fld"><label>Địa chỉ</label><input name="address" id="c_address"></div>
        <div class="fld"><label>Khách biết mình qua đâu?</label><select name="source" id="c_source">{src_opts}</select></div>
        <div class="fld"><label>Số Zalo (nếu khác SĐT)</label><input name="zalo_phone" id="c_zalo" inputmode="numeric" maxlength="10"
          oninput="this.value=this.value.replace(/[^0-9]/g,'').slice(0,10)"></div>
      </div>
      <label>Ghi chú</label>
      <textarea name="note"></textarea>
    </div>
    <div class="wiz-nav">
      <button type="button" class="btn copy" onclick="wizNext()">Tiếp theo →</button>
    </div>
  </div>

  <div class="wiz-step" data-step="2">
    <div class="card-title">Chọn cửa</div>
    <div id="units-empty" class="wiz-hint">Chưa có cửa nào. Dùng thanh bên dưới để thêm cửa — thêm bao nhiêu tùy ý, không cần cuộn lên.</div>
    <div id="units-container"></div>
    <div class="wiz-nav">
      <button type="button" class="btn done" onclick="wizBack()">← Quay lại</button>
      <button type="button" class="btn copy" onclick="wizNext()">Tiếp theo →</button>
    </div>
  </div>

  <div class="wiz-step" data-step="3">
    <div class="card">
      <div class="card-title">Chi phí khác & đặt cọc</div>
      <label>Chi phí khác — không thuộc cửa nào</label>
      <div class="sub">VD: phí vận chuyển, công tháo lắp. Phụ kiện của cửa nào thì thêm ngay dưới cửa đó (Bước 2).</div>
      <div id="extra-acc-container" class="mt-2"></div>
      <button type="button" class="btn done" onclick="addExtraAccRow()">+ Thêm chi phí khác</button>
      <label class="mt-3">Thuế</label>
      {_vat_toggle()}
      <div class="field-grid mt-3">
        <div class="fld"><label>Đã đặt cọc (VND)</label>
          <input id="deposit" name="deposit" inputmode="numeric" oninput="fmtMoney(this)" placeholder="VD: 2.000.000"></div>
        <div class="fld"><label>Ngày lắp/giao dự kiến</label>
          <input type="date" name="install_date" min="{today}"></div>
      </div>
      <label>Ghi chú báo giá</label>
      <textarea name="quote_note"></textarea>
    </div>
    <div class="wiz-nav">
      <button type="button" class="btn done" onclick="wizBack()">← Quay lại</button>
      <button type="submit" class="btn call">Lưu khách &amp; báo giá</button>
    </div>
  </div>
</form>
<div class="addbar" id="addbar" hidden>
  <div class="addbar-inner">
    <div class="addbar-total" id="grandtotal">Chưa có cửa nào — bấm nút để thêm</div>
    <div class="addbar-btns">{add_btns}</div>
  </div>
</div>
{script}'''


def _customer_quote_card(c: dict, q: dict) -> str:
    """One báo giá on the customer page: bộ cửa + status actions + edit link."""
    items = q.get("items") or []
    bo_cua = bo_cua_html(items)
    edit = f'<a class="btn done" href="/bao-gia/{q["id"]}">Sửa báo giá</a>'
    if q["status"] in ("sent", "chasing"):
        lost_opts = "".join(f'<option value="{v}">{label}</option>'
                            for v, label in LOST_REASON_LABELS.items())
        actions = f"""
  <div class="row">
    {_post_btn(f'/bao-gia/{q["id"]}/da-nhan', "Đã gửi", next_url=f'/khach/{c["id"]}')}
    <form method="post" action="/bao-gia/{q["id"]}/trang-thai" class="flex grow">
      <input type="hidden" name="trang_thai" value="won">
      <button class="btn call w-full">Chốt</button></form>
  </div>
  <details class="mt-2"><summary class="btn danger w-full">Mất</summary>
    <form method="post" action="/bao-gia/{q["id"]}/trang-thai" class="mt-2">
      <input type="hidden" name="trang_thai" value="lost">
      <select name="ly_do">{lost_opts}</select>
      <button class="btn danger w-full mt-2">Xác nhận mất</button>
    </form></details>
  <div class="row mt-2">{edit}</div>"""
    elif q["status"] == "won":
        # Đã chốt: the đơn hàng is the editable surface; the báo giá is read-only
        # (see quote_build_page `locked`), so link it as "Xem", not "Sửa".
        prog = (f'<a class="btn copy" href="/don-hang/{q["order_id"]}">Xem tiến độ</a>'
                if q.get("order_id") else "")
        view = f'<a class="btn done" href="/bao-gia/{q["id"]}">Xem báo giá</a>'
        actions = f'<div class="row mt-2">{prog}{view}</div>'
    else:  # lost
        reason = LOST_REASON_LABELS.get(q.get("lost_reason"), "") if q.get("lost_reason") else ""
        actions = (f'<div class="sub">Lý do: {esc(reason)}</div>' if reason else "") + \
                  f'<div class="row mt-2">{edit}</div>'
    return f"""
<div class="card">
  <div class="sub">{status_chip(q["status"])} {bao_gia_so(q["id"], q.get("sent_date"))}</div>
  <div class="sub">{esc(PRODUCT_LABELS.get(q["product"], "").capitalize())}
   — <b class="amt">{fmt_vnd(q["value_vnd"])}</b> — gửi {fmt_date(q["sent_date"])}</div>
  {bo_cua}
  {actions}
</div>"""


def customer_detail_page(c: dict, quotes: list, orders: list, reminders: list,
                         balance: int, today: str, touches: list = None,
                         phone_dups: list = None,
                         copilot_draft: dict | None = None) -> str:
    qs = "".join(_customer_quote_card(c, q) for q in quotes)

    def _don_chip(o: dict) -> str:
        # A đại lý's đơn reads its share of the sổ nợ (store.with_dl_share), as on
        # its sổ nợ page; one no sổ nợ line names yet is "Chưa ghi sổ".
        if not o.get("value_vnd"):
            return ""
        if o["customer_type"] == "DL" and not o.get("in_so_no") and o.get("balance_vnd", 0) > 0:
            return '<span class="chip chasing">Chưa ghi sổ</span>'
        if o.get("balance_vnd", 0) > 0:
            return f'<span class="chip warn">còn {fmt_vnd(o["balance_vnd"])}</span>'
        return '<span class="chip won">Đã thu đủ</span>'

    os_ = "".join(f"""
<a href="/don-hang/{o["id"]}"><div class="card">
  <div class="card-top">
    <div class="card-main"><div class="name">Đơn #{o["id"]} · {esc(_order_products_label(o) or "Sản phẩm")}</div>
      <div class="sub">{_don_dates(o)}</div></div>
    <div class="card-money ink"><b>{fmt_vnd(o["value_vnd"])}</b>{_don_chip(o)}</div>
  </div>
</div></a>""" for o in orders)
    # What this khách bought and still owes, in the head card: a đại lý from its sổ
    # nợ, a khách lẻ from its đơn — the same two sources as Công nợ.
    money = ""
    if c["type"] == "DL" or orders:
        tong = sum(o["value_vnd"] or 0 for o in orders)
        if c["type"] == "DL":
            owe, owe_lbl = balance, "Sổ nợ còn"
        else:
            owe, owe_lbl = sum(max(0, o.get("balance_vnd") or 0) for o in orders), "Còn nợ"
        money = (f'<div class="kv-box"><div class="kv"><span>Đã mua</span><b>{len(orders)} đơn · {fmt_vnd(tong)}</b></div>'
                 f'<div class="kv"><span>{owe_lbl}</span>'
                 f'<b class="{"text-danger" if owe > 0 else "text-ok"}">{fmt_vnd(owe) if owe > 0 else "Không còn nợ"}</b></div></div>')
    so_no_btn = (f'<a class="btn done" href="/cong-no/{c["id"]}">Sổ nợ · thu tiền</a>'
                 if c["type"] == "DL" else "")
    rs = "".join(f"""
<div class="card"><div class="sub">{esc(r["note"])} — {fmt_date(r["due_date"])}{
    f' {esc(r["due_time"])}' if r.get("due_time") else ""}</div>
<div class="row">{_post_btn(f'/nhac/{r["id"]}/xong', "Xong", next_url=f'/khach/{c["id"]}')}</div></div>"""
        for r in reminders)

    copilot_block = ""
    if copilot_draft:
        table_subtotal = fmt_vnd(copilot_draft.get("table_subtotal_vnd"))
        table_vat = fmt_vnd(copilot_draft.get("table_vat_vnd"))
        table_total = fmt_vnd(copilot_draft.get("table_total_vnd"))
        ups_addon = fmt_vnd(copilot_draft.get("ups_addon_vnd")) if copilot_draft.get("ups_addon_vnd") else None
        range_low = fmt_vnd(copilot_draft.get("range_low_vnd"))
        range_high = fmt_vnd(copilot_draft.get("range_high_vnd"))
        draft_text = esc(copilot_draft.get("draft_text") or "")
        draft_id = copilot_draft.get("id")
        actual_quoted = copilot_draft.get("actual_quoted_vnd")
        is_calibrated = actual_quoted is not None

        delta_info = ""
        if is_calibrated:
            delta_vnd = copilot_draft.get("price_delta_vnd") or 0
            delta_pct = copilot_draft.get("price_delta_pct") or 0.0
            sign = "+" if delta_vnd > 0 else ""
            delta_info = f"""
<div class="mt-2" style="background:#e6f4ea; padding:8px 12px; border-radius:6px; font-weight:600; color:#137333;">
  ✓ Đã hiệu chuẩn: Ba chốt {fmt_vnd(actual_quoted)} (Lệch: {sign}{fmt_vnd(delta_vnd)} / {sign}{delta_pct:.1f}%)
</div>"""

        copilot_block = f"""
<div class="card" style="border: 2px solid #0f4c81; background: #fafcff; margin-bottom: 16px;">
  <div class="row between" style="align-items:center;">
    <div style="font-weight:700; color:#0f4c81; font-size:16px;">🤖 Trợ lý Copilot Báo giá (Bảng giá chuẩn)</div>
    <span class="badge" style="background:#e8f0fe; color:#0f4c81; font-weight:600; padding:2px 8px; border-radius:12px;">10% VAT BẬT</span>
  </div>

  <div class="sub mt-2" style="background:#fff; padding:10px; border-radius:6px; border:1px solid #e0e0e0;">
    <div><strong>Bảng giá chuẩn (pricing.py):</strong></div>
    <div>• Cửa: {table_subtotal}</div>
    <div>• Thuế VAT 10%: {table_vat}</div>
    <div>• Tổng bảng giá: <strong>{table_total}</strong></div>
    {f"<div>• Bình lưu điện (UPS): {ups_addon}</div>" if ups_addon else ""}
    <div class="mt-1" style="color:#0f4c81; font-size:15px;">• Khoảng giá đề xuất: <strong>{range_low} — {range_high}</strong></div>
  </div>

  <div class="mt-3">
    <div class="sub strong">Tin nhắn đề xuất (gửi khách):</div>
    <textarea id="copilot-draft-box" rows="5" readonly style="width:100%; font-family:monospace; font-size:14px; background:#f8f9fa; padding:8px; border-radius:6px; border:1px solid #ccc; margin-top:4px;">{draft_text}</textarea>
    <button type="button" class="btn w-full mt-2" style="background:#0f4c81; color:#fff; font-weight:600;" data-copy="{draft_text}">📋 Sao chép tin nhắn</button>
  </div>

  <div class="sub mt-2" style="color:#b06000; font-size:13px; background:#fef7e0; padding:8px; border-radius:6px; border-left:3px solid #b06000;">
    ⚠️ <strong>LƯU Ý KÊNH GỬI:</strong> Mẹ hoặc Ba gửi trực tiếp từ Zalo cá nhân/OA của cửa hàng. Tuyệt đối <strong>KHÔNG</strong> gửi báo giá số tiền vào nhóm Zalo chung.
  </div>
  {delta_info}

  <details class="mt-3" {'open' if not is_calibrated else ''}>
    <summary style="font-weight:600; cursor:pointer; color:#1a73e8;">📝 Ghi nhận giá thực tế Ba báo khách (Hiệu chuẩn bảng giá)</summary>
    <form method="post" action="/api/leads/{c['id']}/quote-drafts/{draft_id}/log-actual" class="mt-2" style="background:#fff; padding:12px; border-radius:6px; border:1px solid #e0e0e0;">
      <label>Số tiền thực tế Ba báo khách (VND):</label>
      <input type="number" name="actual_quoted_vnd" required placeholder="VD: 17300000" value="{actual_quoted or ''}">
      
      <label class="mt-2" style="display:flex; align-items:center; gap:8px;">
        <input type="checkbox" name="edited_before_send" value="1" {'checked' if copilot_draft.get('edited_before_send') else ''}>
        <span>Có sửa nội dung tin nhắn trước khi gửi</span>
      </label>

      <label class="mt-2">Lý do chênh lệch giá:</label>
      <select name="discount_reason">
        <option value="none">-- Chọn lý do chênh lệch --</option>
        <option value="homeowner_haggle">Khách bớt / trả giá (Homeowner haggling)</option>
        <option value="builder_tier">Giá thợ / Nhà thầu quen (Builder discount)</option>
        <option value="rounding">Làm tròn số chẵn</option>
        <option value="other">Lý do khác</option>
      </select>

      <label class="mt-2">Ghi chú của Ba:</label>
      <input name="ba_notes" placeholder="VD: Khách quen chú Bảy giới thiệu" value="{esc(copilot_draft.get('ba_notes') or '')}">

      <button type="submit" class="btn done w-full mt-3">Lưu giá thực tế & Hiệu chuẩn</button>
    </form>
  </details>
</div>"""

    dup_banner = ""
    if phone_dups:
        dup_rows = "".join(
            f'<div class="row mt-2" style="align-items:center">'
            f'<a href="/khach/{d["id"]}" class="grow">{esc(d["name"])} (#{d["id"]})</a>'
            f'<form method="post" action="/khach/{c["id"]}/gop" '
            f'onsubmit="return confirm(\'Gộp khách trùng này vào «{esc(c["name"])}»? '
            f'Mọi báo giá, đơn hàng, chăm sóc của bản trùng sẽ dồn về đây và bản trùng bị xoá — '
            f'không thể hoàn tác.\')">'
            f'<input type="hidden" name="dup_id" value="{d["id"]}">'
            f'<button type="submit" class="btn done">Gộp vào đây</button></form></div>'
            for d in phone_dups)
        dup_banner = (f'<div class="card" style="border-left:3px solid var(--danger-text)">'
                      f'<div class="sub strong text-danger">Trùng số điện thoại</div>'
                      f'<div class="sub">Cùng SĐT với các khách sau — gộp lại nếu là cùng một người:</div>'
                      f'{dup_rows}</div>')

    if c.get("zalo_user_id"):
        zalo_block = f"""
<div class="card">
  <div class="sub">Đã gắn Zalo (lần nhắn gần nhất: {fmt_date(c.get("zalo_last_inbound_at"))})</div>
  <form method="post" action="/khach/{c["id"]}/gui-zalo" class="mt-2">
    <textarea name="text" placeholder="Nhắn qua Zalo API…" required></textarea>
    <button class="btn zalo w-full mt-2">Gửi qua API</button>
  </form>
  <form method="post" action="/khach/{c["id"]}/huy-lien-ket-zalo" class="mt-2">
    <button class="btn done w-full">Hủy gắn Zalo</button>
  </form>
</div>"""
    else:
        zalo_block = f"""
<details class="card"><summary>Gắn Zalo (dán từ /zalo)</summary>
  <form method="post" action="/khach/{c["id"]}/lien-ket-zalo">
    <label>Zalo user id</label><input name="zalo_user_id" required placeholder="Dán id từ /zalo">
    <button class="btn big mt-3">Gắn</button>
  </form>
</details>"""

    return f"""
<div class="detail-cols">
<div class="detail-main">
{dup_banner}
<div class="card">
  <div class="name">{esc(c["name"])} {type_chip(c["type"])}</div>
  <div class="sub">{esc(c["phone"] or "—")} · {SOURCE_LABELS.get(c["source"], "")}{
      f' · {esc(c["source_detail"])}' if c.get("source_detail") else ""}</div>
  {f'<div class="sub">Email: {esc(c["email"])}</div>' if c.get("email") else ""}
  {f'<div class="sub">Đ/c: {esc(c["address"])}</div>' if c.get("address") else ""}
  {f'<div class="sub">Ghi chú: {esc(c["note"])}</div>' if c.get("note") else ""}
  {money}
  {contact_buttons(c["phone"], c.get("zalo_phone") or "", customer_id=c["id"], sdt=False)}
  <div class="row"><a class="btn done" href="/khach/{c["id"]}/sua">Sửa</a>{so_no_btn}</div>
</div>
{copilot_block}
<details class="card"><summary>+ Nhắc lại (hẹn gọi sau)</summary>
  <form method="post" action="/khach/{c["id"]}/nhac">
    <label>Ngày nhắc</label><input type="date" name="due_date" required min="{today}" value="{today}">
    <label>Nội dung</label><input name="note" required placeholder="VD: gọi lại sau Tết">
    <button class="btn big mt-3">Lưu nhắc</button>
  </form>
</details>
{rs}
{f"<h2>Đơn hàng ({len(orders)})</h2>{os_}" if orders else ""}
{f'<div class="row"><a class="btn done w-full" href="/khach/{c["id"]}/hoa-don">In phiếu tính tiền nhiều đơn (chọn đơn)</a></div>' if len(orders) > 1 else ""}
{f"<h2>Báo giá ({len(quotes)})</h2>{qs}" if quotes else ""}
{zalo_block}
</div>
<aside class="detail-side">
<h2>Lịch sử chăm sóc</h2>
<div class="card">
  <form method="post" action="/khach/{c["id"]}/cham-soc">
    <label class="mt-0">Ghi chú nhanh</label>
    <div class="row">
      <input name="note" required placeholder="VD: gọi rồi, hẹn tuần sau" class="grow-2">
      <button class="btn done">Lưu</button>
    </div>
  </form>
</div>
{_touch_timeline_html(touches or [])}
</aside>
</div>"""


# ---------------------------------------------------------------- import

def import_page(preview: list = None, raw: str = "") -> str:
    """preview rows: dicts {line, name, phone, type, address, status(ok|dup|bad), why}."""
    intro = """
<div class="card"><div class="sub">Mỗi dòng một khách, theo mẫu:<br>
<b>Tên, SĐT, KH hoặc ĐL, địa chỉ</b> (địa chỉ không bắt buộc)<br><br>
VD:<br>Anh Hùng Trần Phú, 0901234567, KH, 12 Trần Phú<br>Đại lý Minh Phát, 0912345678, ĐL<br><br>
Nhập <b>khách cũ từ sổ giấy</b> (kèm sản phẩm + ngày lắp/giao): <a href="/khach-cu">Nhập khách cũ</a></div></div>"""
    if preview is None:
        return f"""{intro}
<form method="post" action="/nhap">
  <input type="hidden" name="action" value="preview">
  <textarea name="raw" style="min-height:180px" placeholder="Dán danh sách khách vào đây…"></textarea>
  <button class="btn big mt-3">Xem trước</button>
</form>"""

    cls = {"ok": "preview-ok", "dup": "preview-dup", "bad": "preview-bad"}
    rows = "".join(
        f'<tr class="{cls[p["status"]]}"><td>{esc(p["name"] or p["line"])}</td>'
        f'<td>{esc(p["phone"])}</td><td>{esc(p["type"])}</td><td>{esc(p["why"])}</td></tr>'
        for p in preview
    )
    n_ok = sum(1 for p in preview if p["status"] == "ok")
    confirm = f"""
<form method="post" action="/nhap">
  <input type="hidden" name="action" value="confirm">
  <input type="hidden" name="raw" value="{esc(raw)}">
  <button class="btn big mt-3">Thêm {n_ok} khách</button>
</form>""" if n_ok else '<div class="empty">Không có dòng nào hợp lệ để thêm.</div>'
    return f"""{intro}
<div class="card scroll-x">
<table class="ledger"><tr><th>Tên</th><th>SĐT</th><th>Loại</th><th></th></tr>{rows}</table>
</div>
{confirm}
<a class="btn done w-full mt-2" href="/nhap">Sửa lại danh sách</a>"""


# ---------------------------------------------------------------- khách cũ (sổ cũ)
# One finished job per save, typed straight from the paper books. Deliberately
# has NO money field: the point of this list is the chăm sóc clock (ai đã mua
# gì, lắp ngày nào, ở đâu) — giá cũ from 2015 is worthless and asking for it
# doubles the typing on thousands of rows. See count_past_orders() in store.py.
PAST_PRODUCTS = [
    ("cua_cuon", "Cửa cuốn"),
    ("cua_keo", "Cửa kéo"),
    ("nhom_kinh", "Nhôm kính"),
    ("khac", "Khác"),
]


def past_customer_page(today: str, ngay: str = "", saved: str = "",
                       saved_id: int = 0, total: int = 0) -> str:
    """Form for typing khách cũ out of the sổ. Saves one job, then comes back
    blank with the date kept — a book is worked through in date order, so
    re-picking it every row is the slowest part of the job."""
    banner = ""
    if saved:
        seen = f'<a href="/khach/{saved_id}">Xem khách</a>' if saved_id else ""
        banner = (f'<div class="card">✅ Đã lưu <b>{esc(saved)}</b> {seen}'
                  f'<div class="sub">Tổng khách cũ đã nhập: <b>{total}</b></div></div>')
    prod_opts = "".join(f'<option value="{v}">{label}</option>' for v, label in PAST_PRODUCTS)
    return f"""{banner}
<div class="card"><div class="sub">Nhập <b>khách cũ từ sổ</b> — mỗi lần lưu là một
công trình đã làm xong. <b>Không nhập tiền</b>: chỗ này chỉ để biết ai đã mua gì,
lắp ngày nào, ở đâu — để sau này gọi bảo trì, thay bình lưu điện, xin đánh giá.<br><br>
Chỉ <b>Tên</b> là bắt buộc. Thiếu SĐT hay ngày thì cứ để trống, đừng đoán.</div></div>
<form method="post" action="/khach-cu">
  <label>Tên khách *</label>
  <input name="name" required autofocus autocomplete="off" placeholder="VD: Anh Hùng — Trần Phú">
  <label>Số điện thoại</label>
  <input name="phone" inputmode="tel" autocomplete="off" placeholder="Để trống nếu sổ không ghi">
  <label>Loại khách</label>
  <div class="seg">
    <label><input type="radio" name="type" value="KH" checked><span>Khách lẻ</span></label>
    <label><input type="radio" name="type" value="DL"><span>Đại lý</span></label>
  </div>
  <label>Địa chỉ</label>
  <input name="address" autocomplete="off" placeholder="VD: 12 Trần Phú, Ninh Kiều">
  <label>Sản phẩm đã lắp</label>
  <select name="product">{prod_opts}</select>
  <label>Ngày lắp/giao</label>
  <input name="install_date" type="date" max="{esc(today)}" value="{esc(ngay)}">
  <label>Mô tả công trình</label>
  <input name="description" autocomplete="off" placeholder="VD: 2 bộ cửa cuốn khe thoáng 3m2">
  <label>Ghi chú</label>
  <textarea name="note" placeholder="VD: nhà anh Ba đầu hẻm, có bình lưu điện"></textarea>
  <button class="btn big mt-4">Lưu &amp; nhập tiếp</button>
</form>
<a class="btn done w-full mt-2" href="/khach">Xong — về danh sách khách</a>"""


# ---------------------------------------------------------------- quotes

def _quote_pipeline_controls(q: dict, next_url: str = "/bao-gia") -> str:
    """Đã gửi / Chốt / Mất controls shared by the báo giá board card and the
    quote detail page, so the two never drift. Chốt posts won → the server
    creates the đơn hàng, promotes the customer, and (303) returns to /bao-gia —
    the card moves Đã gửi → Chốt without leaving the pipeline. next_url only
    steers the 'Đã gửi' redirect; chốt/mất redirects are server-owned.

    Deliberately a plain POST + redirect, not data-ajax="remove": on a board
    the card has to LAND in the Chốt column (and the column counts/totals have
    to follow it). Removing it in place would just make it vanish."""
    if q["status"] in ("sent", "chasing"):
        lost_opts = "".join(f'<option value="{v}">{label}</option>'
                            for v, label in LOST_REASON_LABELS.items())
        return f"""
  <div class="row">
    {_post_btn(f'/bao-gia/{q["id"]}/da-nhan', "Đã gửi", next_url=next_url)}
    <form method="post" action="/bao-gia/{q["id"]}/trang-thai" class="flex grow">
      <input type="hidden" name="trang_thai" value="won">
      <button class="btn call w-full">Chốt</button></form>
  </div>
  <details class="mt-2"><summary class="btn danger w-full">Mất</summary>
    <form method="post" action="/bao-gia/{q["id"]}/trang-thai" class="mt-2">
      <input type="hidden" name="trang_thai" value="lost">
      <select name="ly_do">{lost_opts}</select>
      <button class="btn danger w-full mt-2">Xác nhận mất</button>
    </form></details>"""
    if q["status"] == "won" and q["order_id"]:
        return (f'<div class="row"><a class="btn copy" '
                f'href="/don-hang/{q["order_id"]}">Xem tiến độ</a></div>')
    if q["status"] == "lost" and not q.get("order_id"):
        return f"""
  <form method="post" action="/bao-gia/{q["id"]}/xoa" class="row"
    onsubmit="return confirm('Xóa báo giá {bao_gia_so(q["id"], q.get("sent_date"))}? Không thể hoàn tác.')">
    <button class="btn danger w-full">Xóa báo giá</button></form>"""
    return ""


def quotes_page(rows: list, archived: list, summary: dict) -> str:
    header = (f'<div class="total">Đang theo dõi: {summary["n"]} báo giá — '
              f'{fmt_vnd_short(summary["total"])}</div>')
    board = _kanban_html(rows) if rows else '<div class="empty">Chưa có báo giá nào.</div>'
    archive = ""
    if archived:
        arch_cards = "".join(f"""
<a href="/don-hang/{q["order_id"]}"><div class="card dim">
  <div class="name">{esc(q["customer_name"])} {status_chip(q["status"])}</div>
  <div class="sub">{bao_gia_so(q["id"], q.get("sent_date"))} · {esc(PRODUCT_LABELS.get(q["product"], "").capitalize())} — {fmt_vnd(q["value_vnd"])}</div>
</div></a>""" for q in archived)
        archive = f"""
<details class="card mt-3">
  <summary>Đã hoàn thành ({len(archived)})</summary>
  <div class="cards-grid mt-2">{arch_cards}</div>
</details>"""
    return f"""
{header}
<a class="btn add" href="/khach/tiep-nhan">+ Khách hàng mới (tạo báo giá)</a>
{board}
{archive}"""


# (statuses in this column, status posted on drop, label). "sent" and
# "chasing" share one visual column — customer's ask: 3 columns matching the
# actual shop workflow (báo giá gửi ra & đang theo dõi → chốt → mất), not the
# internal contacted/not-contacted distinction.
_KANBAN_COLS = ((("sent", "chasing"), "sent", "Đã gửi"),
                (("won",), "won", "Chốt"),
                (("lost",), "lost", "Mất"))


def _kanban_html(rows: list) -> str:
    """Báo giá pipeline board — now the ONLY rendering of the list (the parallel
    mobile card list is gone, so the two can no longer drift). Drag-drop is a
    desktop nicety; on touch the same moves are made with the Đã gửi / Chốt /
    Mất buttons on each card, which is why those controls live on the card
    rather than only in a hover menu.

    Switching the segment-filter chip to "Tất cả" populates every column; the
    default "Đang theo dõi" segment only has sent/chasing cards, which is the
    existing filter behavior, not a board-specific limitation."""
    _accent = {"sent": "brand", "won": "ok", "lost": "danger"}
    cols = []
    for statuses, drop_status, label in _KANBAN_COLS:
        col_rows = [q for q in rows if q["status"] in statuses]
        total = sum(q["value_vnd"] or 0 for q in col_rows)
        cards = []
        for q in col_rows:
            lost = (f' — {LOST_REASON_LABELS.get(q["lost_reason"], "")}'
                    if q["status"] == "lost" and q["lost_reason"] else "")
            cards.append(f"""
  <div class="name"><a href="/bao-gia/{q['id']}" draggable="false">{esc(q["customer_name"])}</a></div>
  <div class="sub">{bao_gia_so(q["id"], q.get("sent_date"))} · {esc(PRODUCT_LABELS.get(q["product"], "").capitalize())} — {fmt_vnd(q["value_vnd"])}
   — gửi {fmt_date(q["sent_date"])} ({q["days_sent"]} ngày){lost}</div>
  {f'<div class="sub">Ghi chú: {esc(q["description"])}</div>' if q.get("description") else ""}
  <div class="acts">
    <a href="/bao-gia/{q['id']}" draggable="false">{"Xem báo giá" if q.get("order_id") else "Sửa thông tin"}</a>
    {'' if q.get("order_id") else f'<a href="/bao-gia/{q["id"]}/hang-muc/moi" draggable="false">+ Hạng mục</a>'}
    {f'<a href="/bao-gia/{q["id"]}/xuat" draggable="false">Xuất</a>' if (q.get("item_count") or q.get("accessories")) else ''}
  </div>
  <div draggable="false">{_quote_pipeline_controls(q, next_url="/bao-gia")}</div>""")
        cols.append({
            "label": label, "accent": _accent[drop_status], "cards": cards,
            "meta": fmt_vnd_short(total),
            "attrs": (f' data-status="{drop_status}" ondragover="kbAllowDrop(event)"'
                      f" ondrop=\"kbDrop(event,'{drop_status}')\""),
        })
    return f"""
{_board_html(cols, extra_class="board-drag")}
<script>
function kbAllowDrop(ev) {{ ev.preventDefault(); }}
// The card wrapper is emitted by the shared board helper, so drag is wired up
// here instead of via inline attributes. The quote id is read back off the
// card's own /bao-gia/<id> link rather than duplicated into a data- attribute.
// No JS -> no drag, and the Đã gửi / Chốt / Mất buttons still do every move.
document.querySelectorAll('.board-drag .board-card').forEach(function (card) {{
  var a = card.querySelector('a[href^="/bao-gia/"]');
  if (!a) return;
  var id = a.getAttribute('href').split('/')[2];
  card.setAttribute('draggable', 'true');
  card.addEventListener('dragstart', function (ev) {{
    ev.dataTransfer.setData('text/plain', id);
  }});
}});
function kbDrop(ev, newStatus) {{
  ev.preventDefault();
  var id = ev.dataTransfer.getData('text/plain');
  if (newStatus === 'won') {{
    var f = document.createElement('form');
    f.method = 'post'; f.action = '/bao-gia/' + id + '/trang-thai';
    f.innerHTML = '<input name="trang_thai" value="won">';
    document.body.appendChild(f); f.submit();
    return;
  }}
  var body = new URLSearchParams();
  body.set('trang_thai', newStatus);
  if (newStatus === 'lost') {{
    var reason = prompt('Lý do mất khách hàng?');
    if (!reason) return;
    body.set('ly_do', reason);
  }}
  fetch('/bao-gia/' + id + '/trang-thai', {{
    method: 'POST', credentials: 'same-origin',
    headers: {{'Content-Type': 'application/x-www-form-urlencoded'}},
    body: body.toString()
  }}).then(function (r) {{
    if (!r.ok) return r.json().then(function (d) {{ alert(d.detail); }});
  }}).catch(function () {{}}).finally(function () {{ location.reload(); }});
}}
</script>"""


def pick_customer_page(rows: list, q: str, target: str, title: str, mode: str = "single") -> str:
    """Step 1 of quote/order creation: pick the customer first. mode='multi'
    is used by the multi-item báo giá flow (still the same picker UI)."""
    items = "".join(f"""
<a href="{target}?khach={c["id"]}&mode={mode}"><div class="card">
  <div class="name">{esc(c["name"])} {type_chip(c["type"])}</div>
  <div class="sub">{esc(c["phone"] or "—")}</div>
</div></a>""" for c in rows) or '<div class="empty">Không tìm thấy — thêm khách mới nhé.</div>'
    return f"""
<div class="card"><div class="sub">{esc(title)}</div></div>
<form class="search" method="get" action="{target}">
  <input name="q" value="{esc(q)}" placeholder="Tìm tên hoặc SĐT…">
  <input type="hidden" name="mode" value="{esc(mode)}"><button>Tìm</button>
</form>
{items}
<a class="btn done w-full mt-2" href="/khach/moi?next={target.strip("/").replace("/", "-")}">+ Thêm khách mới</a>"""


def quote_form_page(customer: dict, today: str) -> str:
    prods = "".join(
        f'<label><input type="radio" name="product" value="{v}" {"checked" if v == "cua_cuon" else ""}>'
        f'<span>{label.capitalize()}</span></label>'
        for v, label in PRODUCT_LABELS.items() if v != "khac"
    )
    return f"""
<div class="card"><div class="name">{esc(customer["name"])} {type_chip(customer["type"])}</div>
<div class="sub">{esc(customer["phone"] or "")}</div></div>
<form method="post" action="/bao-gia/moi">
  <input type="hidden" name="customer_id" value="{customer["id"]}">
  <label>Sản phẩm</label>
  <div class="seg" style="flex-wrap:wrap">{prods}
    <label><input type="radio" name="product" value="khac"><span>Khác</span></label></div>
  <label>Giá báo (VND)</label>
  <input name="value_vnd" inputmode="numeric" oninput="fmtMoney(this)" placeholder="VD: 12.000.000">
  <label>Mô tả (kích thước, màu, nơi lắp…)</label>
  <textarea name="description"></textarea>
  <label>Ngày gửi báo giá</label>
  <input type="date" name="sent_date" value="{today}" required>
  <button class="btn big mt-4">Lưu báo giá</button>
</form>"""


# ---------------------------------------------------------------- multi-item quotes (calculator)

def _vat_toggle(checked: bool = False) -> str:
    """Có/không xuất VAT — same checkbox idiom as 'Giá đặc biệt (nhập tay)'.
    Shared by the báo giá header form, the báo giá detail card and the đơn hàng
    card; all three post apply_vat=1 when ticked and omit the field when not.
    Unticked by default: most jobs are billed without VAT — only the occasional
    công ty asks for it, and they get it by ticking the box."""
    return (f'<label class="u-manual-toggle"><input type="checkbox" name="apply_vat" '
            f'value="1"{" checked" if checked else ""}> Xuất hóa đơn VAT (10%)</label>')


def _lam_tron_form(action: str, cong: int, apply_vat: bool, current, hint: str = "") -> str:
    """Làm tròn tổng tiền card: one select whose every xuống / lên option shows the
    tổng it gives, so nobody does the arithmetic, or a tổng typed by hand
    (app._lam_tron_tay; it wins over the select). Shared by báo giá and đơn hàng.
    Opens by itself to say so when a tổng tự điền no longer applies."""
    current = pricing.lam_tron_hop_le(current)
    raw = pricing.tong_tien(cong, apply_vat)[2]
    # One option per distinct tổng. The rule re-applies when cửa change, so for
    # equal numbers keep the coarser bước (7.300.000 is "tròn trăm nghìn"), and
    # always the saved rule.
    cands = {}
    for buoc in pricing.LAM_TRON_BUOC:  # ascending: a coarser bước replaces a finer one
        for huong in ("xuong", "len"):
            mode = f"{huong}:{buoc}"
            key = (huong, pricing.tong_tien(cong, apply_vat, mode)[2])
            if (key[1] != raw or mode == current) and cands.get(key) != current:
                cands[key] = mode
    opts = [f'<option value="">Không làm tròn — {fmt_vnd(raw)}</option>']
    for huong, tong in sorted(cands, key=lambda k: (k[0] == "len", abs(k[1] - raw))):
        mode = cands[(huong, tong)]
        ten = pricing.LAM_TRON_BUOC[int(mode.split(":")[1])]
        opts.append(f'<option value="{mode}"{" selected" if mode == current else ""}>'
                    f'{"Xuống" if huong == "xuong" else "Lên"} {fmt_vnd(tong)} ({ten})</option>')
    mo = ""
    if current.startswith("tay:"):
        tong, goc = (int(x) for x in current[4:].split("@"))
        if goc == raw:  # listed, so saving the form again keeps it
            opts.append(f'<option value="{current}" selected>Tự điền {fmt_vnd(tong)}</option>')
        else:  # typed for other hạng mục / VAT: not applied, not listed, so saving clears it
            mo = " open"
            hint = (f'<div class="sub mt-2"><b>Tổng tự điền {fmt_vnd(tong)} không còn áp dụng:</b> '
                    f'đã gõ khi tổng là {fmt_vnd(goc)}, nay hạng mục đã đổi. '
                    'Gõ lại nếu vẫn giữ giá cho khách.</div>' + hint)
    return (f'<details class="card"{mo}><summary>Làm tròn tổng tiền</summary>'
            f'<form method="post" action="{action}" class="mt-2">'
            f'<select name="lam_tron" aria-label="Làm tròn tổng tiền">{"".join(opts)}</select>'
            '<label for="lam_tron_tay">Hoặc tự điền tổng muốn làm tròn tới</label>'
            '<input id="lam_tron_tay" name="lam_tron_tay" inputmode="numeric" '
            'oninput="fmtMoney(this)" placeholder="VD: 11.500.000">'
            f'{hint}<button class="btn done mt-2">Lưu làm tròn</button></form></details>')


def _extras_text(accessories: str, items: list, customer_type: str) -> str:
    """Every line the báo giá prices from quotes.accessories, as 'Tên - 300.000'
    ('Tên x2 - 300.000' when qty>1), to pre-fill the chi phí khác textarea. An
    old quote's catalog parts (Moto + rmoc, Khóa ngang…) come out at their
    priced tier, so saving the card keeps their money as plain lines instead of
    dropping them; round-trips through app._encode_extras."""
    lines = []
    for p in pricing.phukien_line_items(accessories or "", items, customer_type):
        qty_part = f' x{p["qty"]}' if p["qty"] != 1 else ""
        lines.append(f'{esc(p["name"])}{qty_part} - {p["unit_cost"]:,}'.replace(",", "."))
    return "\n".join(lines)


_EXTRAS_HINT = "Chi phí khác — không thuộc cửa nào"
_EXTRAS_SUB = ("Mỗi dòng: tên - số tiền (VD: Phí vận chuyển - 300000, Công tháo lắp x2 - 500000). "
               "Phụ kiện của cửa nào thì thêm ngay dưới cửa đó (Thêm cửa / Sửa).")


def quote_header_form_page(customer: dict, today: str) -> str:
    return f"""
<div class="card"><div class="name">{esc(customer["name"])} {type_chip(customer["type"])}</div>
<div class="sub">{esc(customer["phone"] or "")}</div></div>
<form method="post" action="/bao-gia/nhieu-hang-muc">
  <input type="hidden" name="customer_id" value="{customer["id"]}">
  <label class="mt-0">Thuế</label>
  {_vat_toggle()}
  <label>{_EXTRAS_HINT}</label>
  <div class="sub">{_EXTRAS_SUB}</div>
  <textarea name="extras" placeholder="Phí vận chuyển - 300000"></textarea>
  <label>Đã đặt cọc (VND)</label>
  <input name="deposit" inputmode="numeric" oninput="fmtMoney(this)" placeholder="VD: 2.000.000">
  <label>Ngày lắp/giao dự kiến</label>
  <input type="date" name="install_date" min="{today}">
  <label>Ghi chú</label>
  <textarea name="note"></textarea>
  <button class="btn big mt-4">Tiếp tục — thêm hạng mục</button>
</form>"""


def quote_build_page(quote: dict, items: list) -> str:
    # Đã chốt (linked to an đơn hàng) => read-only. Editing here would desync the
    # order's snapshotted lines/value, so the edit controls are hidden and the
    # server rejects mutations too (app._reject_if_ordered). Unlocks if the
    # order is deleted (that clears quotes.order_id).
    locked = bool(quote.get("order_id"))
    item_actions = "" if locked else """
  <div class="row">
    <a class="btn done" href="/bao-gia/{qid}/hang-muc/{iid}/sua">Sửa</a>
    <form method="post" action="/bao-gia/{qid}/hang-muc/{iid}/xoa" class="flex grow">
      <button class="btn danger w-full">Xóa</button>
    </form>
  </div>"""
    item_cards = "".join(f"""
<div class="card">
  <div class="name">{esc(PRODUCT_LABELS.get(i["product"], "").capitalize())}
   {f'<span class="chip">×{i["so_luong"]}</span>' if (i.get("so_luong") or 1) > 1 else ""}</div>
  <div class="sub">{esc(i["cong_nghe"] or "")} {esc(i["mau"] or "")} — {i["ngang_mm"]}×{i["cao_mm"]}mm
   {f' · {esc(i["ray_mang"])}' if i.get("ray_mang") else ""}
   {"(thành tiền tay)" if i["is_manual_price"] == pricing.MANUAL_TOTAL
    else "(nhập tay)" if i["is_manual_price"] else ""}</div>
  {f'<div class="sub" style="opacity:.7">Ghi chú: {esc(i["ghi_chu"])}</div>' if i.get("ghi_chu") else ""}
  <div class="sub amt">{fmt_vnd(i["thanh_tien"])}</div>
  {_pk_sub_rows(pricing.phu_kien_of(i))}
  {item_actions.format(qid=quote["id"], iid=i["id"])}
</div>""" for i in items)

    locked_banner = (
        f'<div class="card" style="border-left:3px solid var(--brand)">'
        f'<div class="sub strong">Đã chốt — báo giá đã khóa</div>'
        f'<div class="sub">Mọi thay đổi (hạng mục, cọc, ghi chú) làm trên đơn hàng.</div>'
        f'<a class="btn copy w-full mt-2" '
        f'href="/don-hang/{quote["order_id"]}">Mở đơn hàng #{quote["order_id"]}</a></div>'
    ) if locked else ""

    dep = quote.get("deposit_vnd") or 0
    dep_str = f"{dep:,}".replace(",", ".") if dep else ""
    # The Sửa forms fold into one "Sửa báo giá" group like the đơn's; what they set
    # still shows without opening them (cọc / còn lại under the tổng, ngày + ghi chú
    # in the head card, VAT / làm tròn / chi phí khác in the tổng card).
    deposit_card = f"""
<details class="card"><summary>Sửa đặt cọc</summary>
<form method="post" action="/bao-gia/{quote["id"]}/dat-coc" class="mt-2">
  <label class="mt-0">Đã đặt cọc (VND)</label>
  <div class="row mt-2">
    <input name="deposit" inputmode="numeric" oninput="fmtMoney(this)" value="{dep_str}"
      placeholder="VD: 2.000.000" class="grow-2">
    <button class="btn done">Lưu cọc</button>
  </div>
</form></details>""" if items and not locked else ""

    # Sau khi chốt thì đổi VAT trên đơn hàng (báo giá đã khóa) — the đơn hàng
    # card posts to /don-hang/{id}/vat and fixes up the ĐL sổ nợ.
    vat_card = f"""
<details class="card"><summary>Sửa thuế (VAT)</summary>
<form method="post" action="/bao-gia/{quote["id"]}/vat" class="mt-2">
  {_vat_toggle(bool(quote.get("apply_vat", 1)))}
  <button class="btn done mt-2">Lưu thuế</button>
</form></details>""" if not locked else ""

    notes_card = f"""
<details class="card"><summary>Sửa ngày lắp/giao &amp; ghi chú</summary>
<form method="post" action="/bao-gia/{quote["id"]}/ghi-chu" class="mt-2">
  <label class="mt-0">Ngày lắp/giao dự kiến</label>
  <input type="date" name="install_date" value="{quote.get("install_date") or ""}">
  <label>Ghi chú</label>
  <textarea name="note">{esc(quote.get("note") or "")}</textarea>
  <button class="btn done mt-2">Lưu ghi chú</button>
</form></details>""" if not locked else ""

    ctype = quote["customer_type"]
    accessories = quote.get("accessories") or ""
    # Chi phí khác of the whole báo giá (no cửa to hang them on). Pre-filled
    # with every line quotes.accessories prices today, so a save never loses
    # an old quote's catalog motor or khóa.
    phukien_card = f"""
<details class="card"><summary>Sửa chi phí khác</summary>
<form method="post" action="/bao-gia/{quote["id"]}/phu-kien" class="mt-2">
  <label class="mt-0">{_EXTRAS_HINT}</label>
  <div class="sub">{_EXTRAS_SUB}</div>
  <textarea name="extras" placeholder="Phí vận chuyển - 300000">{_extras_text(accessories, items, ctype)}</textarea>
  <button class="btn done mt-2">Lưu chi phí khác</button>
</form></details>""" if not locked else ""

    # Chi phí khác alone is a real báo giá (công tháo lắp, thay lá — no cửa),
    # so it gets the same summary, Xuất Excel and "Xong, lưu báo giá" as any
    # other. Gating this on `items` left those jobs with no way to save the đơn
    # hàng or send the customer a quote.
    apply_vat = bool(quote.get("apply_vat", 1))
    pk_items = pricing.phukien_line_items(accessories, items, ctype)
    if items or pk_items:
        pk_total = pricing.calc_phukien(accessories, items, ctype)
        door_total = sum(i["thanh_tien"] for i in items)
        pk_cua = sum(pricing.phu_kien_total(i) for i in items)
        tong_cong = quote.get("value_vnd") or (door_total + pk_cua + pk_total)
        vat, lam, tong_tien = pricing.tong_tien(tong_cong, apply_vat, quote.get("lam_tron"))
        lam_tron_card = "" if locked else _lam_tron_form(
            f'/bao-gia/{quote["id"]}/lam-tron', tong_cong, apply_vat, quote.get("lam_tron"))
        _line = ('<div class="sub between">'
                 '<span>{name}</span><b class="amt">{val}</b></div>')
        pk_rows = "".join(_line.format(name=f'{esc(p["name"])} ×{p["qty"]}', val=fmt_vnd(p["total"]))
                          for p in pk_items)
        pk_block = (f'<div style="margin-top:6px;padding-top:6px;border-top:1px solid var(--line)">'
                    f'<div class="sub strong">Chi phí khác</div>{pk_rows}</div>'
                    if pk_items else "")
        door_line = (_line.format(name=f"Cửa ({len(items)} hạng mục)", val=fmt_vnd(door_total))
                     if items else "")
        pk_cua_line = (_line.format(name="Phụ kiện theo cửa", val=fmt_vnd(pk_cua))
                       if any(i.get("phu_kien") for i in items) else "")
        summary = f"""
<div class="card">
  {door_line}
  {pk_cua_line}
  {pk_block}
  <div style="margin-top:6px;padding-top:6px;border-top:1px solid var(--line)">
    {_line.format(name="Tổng cộng", val=fmt_vnd(tong_cong))}
    {_line.format(name="VAT (10%)", val=fmt_vnd(vat)) if apply_vat
     else '<div class="sub between"><span>VAT</span><b>Không xuất VAT</b></div>'}
    {_line.format(name="Làm tròn", val=fmt_vnd(lam)) if lam else ""}
  </div>
  <div class="total between mt-2">
    <span>Tổng tiền</span><span>{fmt_vnd(tong_tien)}</span></div>
  {f'<div class="mt-2">{_line.format(name="Đã đặt cọc", val=fmt_vnd(dep))}'
   f'{_line.format(name="Còn lại", val=fmt_vnd(tong_tien - dep))}</div>'
   if dep and items and not locked else ""}
</div>"""
        # One tick for every document the khách gets: no JS, the box rides along as ?qr=1.
        export_btn = (f'<form method="get" class="mt-2">'
                      f'<label class="pick-row"><input type="checkbox" name="qr" value="1">'
                      f'Kèm mã QR chuyển khoản</label><div class="row">'
                      f'<button class="btn copy" '
                      f'formaction="/bao-gia/{quote["id"]}/xuat">Xuất Báo Giá (Excel)</button>'
                      f'<button class="btn copy" '
                      f'formaction="/bao-gia/{quote["id"]}/pdf">Xuất Báo Giá (PDF)</button></div>'
                      f'<button class="btn done w-full mt-2" '
                      f'formaction="/bao-gia/{quote["id"]}/bien-nhan">In Biên Nhận</button></form>'
                      f'<a class="btn done w-full mt-2" '
                      f'href="/bao-gia/{quote["id"]}/hop-dong">Xuất Hợp Đồng (Word)</a>')
        finish = "" if locked else f"""
<form method="post" action="/bao-gia/{quote["id"]}/hoan-tat">
  <button class="btn big mt-3">Xong, lưu báo giá</button>
</form>"""
    else:
        legacy = quote.get("value_vnd") or quote.get("description")
        summary = (f'<div class="card"><div class="sub">{esc(PRODUCT_LABELS.get(quote["product"], "").capitalize())} '
                   f'— {fmt_vnd(quote["value_vnd"])}</div></div>' if legacy
                   else '<div class="empty">Chưa có hạng mục nào.</div>')
        export_btn = ""
        finish = ""
        lam_tron_card = ""

    lost_note = (f' — {esc(LOST_REASON_LABELS.get(quote["lost_reason"], ""))}'
                 if quote["status"] == "lost" and quote.get("lost_reason") else "")
    pipeline_card = f"""
<div class="card">
  <div class="sub strong">Tiến độ: {status_chip(quote["status"])}{lost_note}</div>
  {_quote_pipeline_controls(quote, next_url=f'/bao-gia/{quote["id"]}')}
</div>"""

    add_item_details = "" if locked else f"""
<details class="card">
  <summary class="btn add">+ Thêm cửa</summary>
  <div class="mt-3">{_quote_item_form_body(quote)}</div>
</details>"""

    # Phone order: who + tiến độ, the tổng with its giấy tờ, the cửa, then every Sửa in
    # one group. On a computer .split puts the tổng + giấy tờ in a right-hand column.
    # A chốt báo giá's ngày / ghi chú live on the đơn now, so they aren't repeated here.
    live = not locked
    sua_group = (f"<h2>Sửa báo giá</h2>{deposit_card}{vat_card}{lam_tron_card}{phukien_card}{notes_card}"
                 if live else "")
    return f"""
<div class="split">
<div class="split-head">
<div class="card"><div class="name">{esc(quote["customer_name"])} {type_chip(quote["customer_type"])}</div>
<div class="sub">{bao_gia_so(quote["id"], quote.get("sent_date"))} — gửi {fmt_date(quote["sent_date"])}</div>
{f'<div class="sub">Lắp/giao dự kiến: {fmt_date(quote["install_date"])}</div>' if live and quote.get("install_date") else ""}
{f'<div class="sub">Ghi chú: {esc(quote["note"])}</div>' if live and quote.get("note") else ""}</div>
{pipeline_card}
{locked_banner}
</div>
<aside class="split-side">
{summary}
{export_btn}
</aside>
<div class="split-main">
{f"<h2>Hạng mục ({len(items)})</h2>" if items else ""}
{item_cards}
{add_item_details}
{sua_group}
{finish}
</div>
</div>"""


def _quote_item_form_body(quote: dict, item: dict = None, *,
                          add_action: str = None, edit_action: str = None,
                          pk_lines: list = None) -> str:
    """Loại cửa radios + dynamic fields + kích thước/giá form — the add/edit
    hạng mục form, without the customer-name card header. Shared by the
    standalone add/edit page (quote_item_form_page) and the "+ Thêm cửa"
    collapsible on quote_build_page, so adding an item doesn't require
    navigating away from the build page first.

    add_action/edit_action override the /bao-gia POST targets so the đơn hàng
    can reuse the same calculator (order_item_form_page). ``quote`` only needs
    id + customer_type, so an order dict works there too. The Màu field is
    saved by both the báo giá and the đơn hàng routes (báo giá since 24/11/2026:
    a cửa added there used to print no màu).
    ``pk_lines`` = the cửa's current phụ kiện (edit), posted back as pk_ten /
    pk_sl / pk_gia rows — the whole list each save. Renders one <script>
    with global consts/IDs, so keep it to ONE instance per page (both surfaces
    edit on a dedicated page, never inline-repeated)."""
    customer_type = quote["customer_type"]
    # "khac" = free-form item (custom name in cong_nghe, always manual-priced);
    # the wizard can create these, so this form must round-trip them too.
    products = list(DOOR_CONFIG.items()) + [("khac", {"label": "Khác", "fields": []})]
    radios, blocks = [], []
    for i, (key, cfg) in enumerate(products):
        active = (item["product"] == key) if item else (i == 0)
        radios.append(
            f'<label><input type="radio" name="loai_cua" value="{key}" '
            f'{"checked" if active else ""} onchange="selectProduct(\'{key}\')">'
            f'<span>{esc(cfg["label"])}</span></label>'
        )
        field_html = []
        if key == "khac":
            field_html.append(f"""
    <div class="unit-field">
      <label>Tên sản phẩm</label>
      <input id="f_khac_cong_nghe" name="cong_nghe" {"" if active else "disabled"}
        oninput="updatePreview()" placeholder="VD: Mái tôn, lưới an toàn...">
    </div>""")
        for f in cfg["fields"]:
            is_dynamic = f["type"] == "select-dynamic"
            wrap_style = ' style="display:none"' if is_dynamic else ""
            if is_dynamic:
                opts = '<option value="">— Chọn —</option>'
            else:
                opts = "".join(f'<option value="{esc(o)}">{esc(o) or "— Chọn —"}</option>' for o in f["options"])
            field_html.append(f"""
    <div class="unit-field" id="wrap_{key}_{f['key']}"{wrap_style}>
      <label>{esc(f['label'])}</label>
      <select id="f_{key}_{f['key']}" name="{f['key']}" {"" if active else "disabled"}
        onchange="onFieldChanged('{key}','{f['key']}')">{opts}</select>
    </div>""")
        blocks.append(f'<div class="product-fields" data-product="{key}" '
                      f'style="display:{"block" if active else "none"}">{"".join(field_html)}</div>')

    script = f"""
<script>
const DOOR_CONFIG = {json.dumps(DOOR_CONFIG, ensure_ascii=False)};
const PRICES_KH = {json.dumps(_PRICES_KH, ensure_ascii=False)};
const PRICES_DL = {json.dumps(_PRICES_DL, ensure_ascii=False)};
const CUSTOMER_TYPE = "{customer_type}";
const PK_NHANH = {json.dumps(_PK_NHANH, ensure_ascii=False)};

// Quick-add context for the phụ kiện box: this cửa's area, công nghệ, số lượng.
function pkCtx(box) {{
  var product = document.querySelector('input[name=loai_cua]:checked').value;
  var cnEl = document.getElementById('f_' + product + '_cong_nghe');
  var ngang = parseInt(document.getElementById('ngang').value) || 0;
  var cao = parseInt(document.getElementById('cao').value) || 0;
  return {{area: ngang * cao / 1000000, cn: cnEl ? cnEl.value : '',
          sl: parseInt(document.getElementById('so_luong').value) || 1, ct: CUSTOMER_TYPE}};
}}

function selectProduct(product) {{
  document.querySelectorAll('.pk-catalog').forEach(function(s) {{ s.hidden = s.dataset.for !== product; }});
  document.querySelectorAll('.product-fields').forEach(function(div) {{
    var active = div.dataset.product === product;
    div.style.display = active ? 'block' : 'none';
    div.querySelectorAll('select, input').forEach(function(sel) {{ sel.disabled = !active; }});
  }});
  updatePreview();
}}
function onFieldChanged(product, key) {{
  var cfg = DOOR_CONFIG[product];
  cfg.fields.forEach(function(f) {{
    if (f.type === 'select-dynamic' && f.depends_on === key) {{
      var val = document.getElementById('f_' + product + '_' + key).value;
      var wrap = document.getElementById('wrap_' + product + '_' + f.key);
      var sel = document.getElementById('f_' + product + '_' + f.key);
      var opts = (f.option_map && f.option_map[val]) || [];
      sel.innerHTML = opts.map(function(o) {{
        return '<option value="' + o + '">' + (o || f.blank || '— Chọn —') + '</option>';
      }}).join('');
      if (wrap) wrap.style.display = opts.length > 1 ? 'block' : 'none';
    }}
  }});
  updatePreview();
}}
function updatePreview() {{
  var product = document.querySelector('input[name=loai_cua]:checked').value;
  var cnEl = document.getElementById('f_' + product + '_cong_nghe');
  var mEl = document.getElementById('f_' + product + '_mau');
  var cn = cnEl ? cnEl.value : '';
  var m = mEl ? mEl.value : '';
  var ngang = parseInt(document.getElementById('ngang').value) || 0;
  var cao = parseInt(document.getElementById('cao').value) || 0;
  var sl = parseInt(document.getElementById('so_luong').value) || 1;
  var table = (CUSTOMER_TYPE === 'DL') ? PRICES_DL : PRICES_KH;
  var key = (product === 'cua_keo') ? ('Cửa Kéo|' + cn + ' - ' + m) : (cn + '|' + m);
  var price = table[key];
  var preview = document.getElementById('price_preview');
  var manualWrap = document.getElementById('manual_price_wrap');
  var manualInput = document.getElementById('gia_thu_cong');
  var manualOn = document.getElementById('manual_on').checked;
  // A bảng giá match needs no đơn giá tay, even before ngang × cao are typed;
  // nor does a công nghệ whose mẫu just hasn't been picked yet.
  // …except nhôm kính, whose empty mẫu is "— Nhập giá tay —": a choice, priced by hand.
  var blankMau = (DOOR_CONFIG[product] || {{fields: []}}).fields.some(function(f) {{
    return f.key === 'mau' && f.blank;
  }});
  var needMau = !price && mEl && !m && mEl.options.length > 1 && !blankMau;
  var manualActive = manualOn || (!price && !needMau);
  // Bảng giá values are stored ÷1000 (1450 = 1.450.000đ/m²) — see pricing.line_total.
  var perM2 = price ? (price * 1000).toLocaleString('vi-VN') + 'đ/m²' : '';
  // On a ×N line show the per-door price too, so the big number is never
  // mistaken for the price of one cửa.
  function estimate(unit, label) {{
    if (sl > 1) return 'Ước tính: ' + (unit * sl).toLocaleString('vi-VN') + 'đ ('
      + sl + ' cửa × ' + unit.toLocaleString('vi-VN') + 'đ, ' + label + ')';
    return 'Ước tính: ' + unit.toLocaleString('vi-VN') + 'đ (' + label + ')';
  }}
  if (manualActive) {{
    manualWrap.style.display = 'block';
    var tay = parseInt(document.getElementById('thanh_tien_tay').value.replace(/[^0-9]/g, '')) || 0;
    manualInput.required = !tay;  // a typed thành tiền 1 bộ needs no đ/m²
    var dg = parseInt(manualInput.value.replace(/[^0-9]/g, '')) || 0;
    var mtotal = tay || ((dg && ngang && cao) ? Math.floor(dg * ngang * cao / 1000000) : 0);
    if (mtotal) preview.textContent = estimate(mtotal, tay ? 'thành tiền sửa tay' : 'giá đặc biệt');
    else if (manualOn) preview.textContent = 'Nhập đơn giá tay (đ/m²)';
    else preview.textContent = 'Không có bảng giá cho lựa chọn này — nhập đơn giá tay (đ/m²)';
  }} else if (needMau) {{
    preview.textContent = 'Chọn mẫu để xem đơn giá';
    manualWrap.style.display = 'none';
    manualInput.required = false;
  }} else {{
    preview.textContent = (ngang && cao)
      ? estimate(Math.floor(price * ngang * cao / 1000), 'bảng giá ' + perM2)
      : 'Đơn giá: ' + perM2 + ' (' + (CUSTOMER_TYPE === 'DL' ? 'bảng giá đại lý' : 'bảng giá khách lẻ')
        + ') — nhập ngang × cao để tính thành tiền';
    manualWrap.style.display = 'none';
    manualInput.required = false;
  }}
  pkRefresh(document.querySelector('.pk-box'));  // untouched quick-adds follow the cửa
}}
function stepQty(d) {{
  var el = document.getElementById('so_luong');
  el.value = Math.min({pricing.MAX_SO_LUONG}, Math.max(1, (parseInt(el.value) || 1) + d));
  updatePreview();
}}
// A value saved before its option list changed (a nhôm kính line's "Nhôm Việt"
// / "Cửa đi 2.0ly" from before the kiểu cửa list) stays selected, so a re-save
// keeps its name and its bảng giá row.
function setPicked(el, v) {{
  if (v && !Array.prototype.some.call(el.options, function(o) {{ return o.value === v; }})) {{
    el.add(new Option(v, v));
    var wrap = el.closest('.unit-field');
    if (wrap) wrap.style.display = 'block';
  }}
  el.value = v;
}}
function prefillEdit(product, values) {{
  var radio = document.querySelector('input[name=loai_cua][value="' + product + '"]');
  if (radio) radio.checked = true;
  selectProduct(product);
  var cfg = DOOR_CONFIG[product];
  if (cfg) {{
    cfg.fields.filter(function(f) {{ return f.type !== 'select-dynamic'; }}).forEach(function(f) {{
      var el = document.getElementById('f_' + product + '_' + f.key);
      if (el && values[f.key] !== undefined) setPicked(el, values[f.key]);
    }});
    cfg.fields.filter(function(f) {{ return f.type === 'select-dynamic'; }}).forEach(function(f) {{
      onFieldChanged(product, f.depends_on);
      var el = document.getElementById('f_' + product + '_' + f.key);
      if (el && values[f.key] !== undefined) setPicked(el, values[f.key]);
    }});
  }} else {{
    var tenEl = document.getElementById('f_' + product + '_cong_nghe');
    if (tenEl && values.cong_nghe !== undefined) tenEl.value = values.cong_nghe;
  }}
  document.getElementById('ngang').value = values.ngang || '';
  document.getElementById('cao').value = values.cao || '';
  document.getElementById('so_luong').value = values.so_luong || 1;
  if (values.is_manual) {{
    document.getElementById('manual_on').checked = true;
    if (values.dongia) document.getElementById('gia_thu_cong').value = values.dongia.toLocaleString('vi-VN');
    if (values.tay) document.getElementById('thanh_tien_tay').value = values.tay.toLocaleString('vi-VN');
  }}
  updatePreview();
}}
document.addEventListener('DOMContentLoaded', updatePreview);
</script>"""

    if item:
        # thanh_tien is the LINE total (đơn giá × số lượng), so the đ/m² has to
        # come off one door's share — otherwise editing a ×5 line reloads with a
        # 5× đơn giá and re-multiplies on save.
        _sl = max(1, item.get("so_luong") or 1)
        _area = (item["ngang_mm"] or 0) * (item["cao_mm"] or 0)
        # A thành tiền tay line reloads as that per-bộ amount, never as a đ/m².
        _tay = item["thanh_tien"] // _sl if item["is_manual_price"] == pricing.MANUAL_TOTAL else 0
        _dongia = (round(item["thanh_tien"] / _sl * 1_000_000 / _area)
                   if (item["is_manual_price"] and _area and not _tay) else 0)
        prefill = f"""
<script>document.addEventListener('DOMContentLoaded', function() {{
  prefillEdit({json.dumps(item["product"], ensure_ascii=False)}, {{
    cong_nghe: {json.dumps(item["cong_nghe"] or "", ensure_ascii=False)},
    mau: {json.dumps(item["mau"] or "", ensure_ascii=False)},
    khoa: {json.dumps(item.get("khoa") or "", ensure_ascii=False)},
    ray_mang: {json.dumps(item.get("ray_mang") or pricing.RAY_MANG_AUTO, ensure_ascii=False)},
    ngang: {item["ngang_mm"]}, cao: {item["cao_mm"]}, so_luong: {_sl},
    is_manual: {1 if item["is_manual_price"] else 0}, dongia: {_dongia}, tay: {_tay}
  }});
}});</script>"""
        form_action = edit_action or f'/bao-gia/{quote["id"]}/hang-muc/{item["id"]}/sua'
        submit_label = "Lưu thay đổi"
    else:
        prefill = ""
        form_action = add_action or f'/bao-gia/{quote["id"]}/hang-muc/moi'
        submit_label = "Thêm hạng mục"
    mau_sac_field = (
        '<label>Màu sắc</label>'
        f'<input name="mau_sac" list="mau-sac-list" autocomplete="off" '
        f'value="{esc((item or {}).get("mau_sac") or "")}" placeholder="VD: ghi sần">'
        + _MAU_SAC_DATALIST)

    return f"""
<form method="post" action="{form_action}">
  <label>Loại cửa</label>
  <div class="seg" style="flex-wrap:wrap">{"".join(radios)}</div>
  {"".join(blocks)}
  <div class="row">
    <div class="unit-field">
      <label>Ngang (mm)</label>
      <input id="ngang" name="ngang" inputmode="numeric" required
        oninput="this.value=this.value.replace(/\\D/g,'');updatePreview()" placeholder="VD: 3000">
    </div>
    <div class="unit-field">
      <label>Cao (mm)</label>
      <input id="cao" name="cao" inputmode="numeric" required
        oninput="this.value=this.value.replace(/\\D/g,'');updatePreview()" placeholder="VD: 2200">
    </div>
    <div class="unit-field">
      <label>Số lượng</label>
      <div class="qty-step">
        <button type="button" onclick="stepQty(-1)" aria-label="Bớt một cửa">−</button>
        <input id="so_luong" name="so_luong" inputmode="numeric" value="1" aria-label="Số lượng cửa"
          oninput="this.value=this.value.replace(/\\D/g,'');updatePreview()">
        <button type="button" onclick="stepQty(1)" aria-label="Thêm một cửa">+</button>
      </div>
    </div>
  </div>
  <div class="total" id="price_preview">Chọn đầy đủ để xem giá</div>
  <label class="u-manual-toggle"><input type="checkbox" id="manual_on" name="manual" value="1" onchange="updatePreview()"> Giá đặc biệt (nhập tay)</label>
  <div id="manual_price_wrap" style="display:none">
    <label>Đơn giá tay (đ/m²)</label>
    <input id="gia_thu_cong" name="gia_thu_cong" inputmode="numeric" oninput="fmtMoney(this);updatePreview()" placeholder="VD: 1.300.000">
    <label>Hoặc thành tiền 1 bộ (sửa tay)</label>
    <input id="thanh_tien_tay" name="thanh_tien_tay" inputmode="numeric" oninput="fmtMoney(this);updatePreview()" placeholder="VD: 2.100.000">
  </div>
  {mau_sac_field}
  <label>Ghi chú</label>
  <textarea name="ghi_chu" placeholder="VD: khách yêu cầu ray nhôm, lắp mặt trong...">{esc(item["ghi_chu"] or "") if item else ""}</textarea>
  {_pk_box(pk_lines)}
  <button class="btn big mt-4">{submit_label}</button>
</form>
{script}{prefill}"""


def quote_item_form_page(quote: dict, item: dict = None) -> str:
    return (
        f'<div class="card"><div class="name">{esc(quote["customer_name"])} '
        f'{type_chip(quote["customer_type"])}</div></div>'
        + _quote_item_form_body(quote, item,
                                pk_lines=pricing.phu_kien_of(item) if item else None)
    )


def order_item_form_page(o: dict, item: dict = None, pk_lines: list = None) -> str:
    """The báo giá door calculator, retargeted at an đơn hàng so a chốt order's
    door lines can be re-spec'd (loại/mẫu/kích thước → giá) instead of only
    label/qty/price. Its own page, like quote_item_form_page — one form, no ID
    clashes. ``pk_lines`` = the cửa's phụ kiện rows (store.order_item_phu_kien)."""
    return (
        f'<div class="card"><div class="name">{esc(o["customer_name"])} '
        f'{type_chip(o["customer_type"])}</div>'
        f'<div class="sub">Đơn hàng #{o["id"]}</div></div>'
        + _quote_item_form_body(
            o, item,
            add_action=f'/don-hang/{o["id"]}/hang-muc/cua-moi',
            edit_action=(f'/don-hang/{o["id"]}/hang-muc/{item["id"]}/sua-cua' if item else None),
            pk_lines=pk_lines)
        + f'<a class="btn done w-full mt-2" href="/don-hang/{o["id"]}">← Về đơn hàng</a>'
    )


# ---------------------------------------------------------------- orders

# Sổ đơn hàng category tabs — short labels sized for 390px chips (the
# PRODUCT_LABELS strings are longer, e.g. "cửa nhôm kính").
_ORDER_FILTERS = (("", "Tất cả"), ("cua_cuon", "Cửa cuốn"),
                  ("cua_keo", "Cửa kéo"), ("nhom_kinh", "Nhôm kính"),
                  ("khac", "Khác"))


def _order_products_label(o: dict) -> str:
    """'Cửa cuốn + cửa nhôm kính' for a mixed đơn. The single orders.product
    column just says 'sản phẩm' there, which tells the parents nothing about
    what's actually being made."""
    seen = o.get("products") or [o["product"]]
    labels = [PRODUCT_LABELS.get(p, "") for p in seen]
    return " + ".join(x for x in labels if x).capitalize()


# One-tap "next step" on each Sổ đơn hàng card: (stage posted, label, button class).
# Đã giao stamps ngày lắp = today if blank (store.set_order_stage).
_NEXT_STAGE = {
    "cho_san_xuat": ("dang_san_xuat", "Sản xuất xong", "done"),
    "dang_san_xuat": ("dang_lap", "Đã giao", "call"),
}


def orders_page(active: list, completed: list, today: str, loai: str = "",
                ngay: str = "", q: str = "") -> str:
    """Sổ đơn hàng — mirrors the paper order book: Tìm (tên / SĐT / #đơn, Hughie
    05/12/2026, live as on Công nợ), category chips (?loai=), Gấp pinned on top,
    then đang-làm orders grouped by ngày chốt (newest day first), đã hoàn thành
    archived below (collapsed). ``ngay`` (blank = mọi ngày) narrows to a single
    ngày-chốt, báo-cáo style. Đơn hàng only ever come from a báo giá đã chốt
    (store.create_order_from_quote); there's no manual "+ Đơn hàng" entry point."""
    if ngay:
        active = [o for o in active if (o.get("chot_date") or "") == ngay]
        completed = [o for o in completed if (o.get("chot_date") or "") == ngay]

    def _href(key: str) -> str:
        p = (([f"loai={key}"] if key else []) + ([f"ngay={ngay}"] if ngay else [])
             + ([f"q={quote_plus(q)}"] if q else []))
        return "/don-hang" + ("?" + "&".join(p) if p else "")

    next_url = _href(loai)

    def _card(o: dict, dim: bool = False) -> str:
        badges = ""
        if o.get("urgent"):
            badges += '<span class="chip urgent">Gấp</span> '
        badges += stage_badge(o.get("stage") or "cho_san_xuat")
        if o["expiry_date"]:
            if o["expiry_date"] < today:
                badges += ' <span class="chip sent">Hết BH</span>'
            elif o["expiry_date"] <= _add_days(today, 30):
                badges += ' <span class="chip warn">Sắp hết BH</span>'
        dl = o.get("in_so_no")  # a đại lý đơn in its sổ nợ (store.with_dl_share)
        tracked = o.get("customer_type") == "KH" or dl
        bal = o.get("balance_vnd", 0) if tracked else 0
        if bal > 0:
            badges += f' <span class="chip warn">còn nợ {fmt_vnd(bal)}</span>'
        elif tracked and (o.get("value_vnd") or 0) > 0:
            # Paper book marks paid in red/green — no chip for unpriced orders
            # (nothing to have collected) or a đại lý đơn outside its sổ nợ.
            badges += ' <span class="chip won">Đã thu đủ</span>'
        inst = _install_text(o)
        cls = " dim" if dim else ""
        # Every action on this card re-renders just this card from the server's
        # answer (data-ajax="swap") — tick a đơn đã giao, the next one is right
        # below, no trip into the đơn and back out. JS off → normal POST + redirect.
        swap = f'data-ajax="swap" data-swap="don-{o["id"]}"'
        actions = ""
        step = _NEXT_STAGE.get(o.get("stage") or "cho_san_xuat") if not dim else None
        if step:
            stage, lbl, btn_cls = step
            if stage == "dang_lap":
                actions += INSTALL_REMINDER
            actions += f"""
<div class="row mt-2">
  <form method="post" action="/don-hang/{o["id"]}/giai-doan" class="flex grow" {swap}>
    <input type="hidden" name="stage" value="{stage}">
    <input type="hidden" name="next" value="{next_url}">
    <button class="btn {btn_cls} w-full">{lbl}</button></form>
</div>"""
        if bal > 0:
            # A đại lý's Điều chỉnh goes into its sổ nợ naming this đơn, any excess on its
            # oldest đơn, so the whole list reloads (another card of it may change). Đã
            # thanh toán pays this đơn alone for both (store.settle_dl_order), so only this
            # card is swapped.
            dieu_chinh = f"""
    <form method="post" action="/cong-no/{o["customer_id"]}/them" class="mt-2">
      <input type="hidden" name="next" value="{next_url}">
      <input type="hidden" name="entry_type" value="payment">
      <input type="hidden" name="order_id" value="{o["id"]}">
      <input name="amount_vnd" required inputmode="numeric" oninput="fmtMoney(this)" placeholder="Số tiền đại lý trả">
      <div class="sub mt-1">Ghi vào sổ nợ đại lý, trừ đơn này trước, dư thì trừ đơn cũ.</div>
      <button class="btn big mt-2">Ghi thanh toán</button>
    </form>""" if dl else f"""
    <form method="post" action="/don-hang/{o["id"]}/thanh-toan" class="mt-2" {swap}>
      <input type="hidden" name="next" value="{next_url}">
      <input name="amount_vnd" required inputmode="numeric" oninput="fmtMoney(this)" placeholder="Số tiền đã thu thêm">
      <button class="btn big mt-2">Ghi thanh toán</button>
    </form>"""
            actions += f"""
<div class="row mt-2">
  <details class="grow"><summary class="btn done w-full">Điều chỉnh</summary>{dieu_chinh}
  </details>
  <form method="post" action="/don-hang/{o["id"]}/thu-du" class="grow" {swap}
    onsubmit="return confirm('Đánh dấu đã thu đủ đơn #{o["id"]}?')">
    <input type="hidden" name="next" value="{next_url}">
    <button class="btn call w-full">Đã thanh toán</button>
  </form>
</div>"""
        return f"""
<div class="card{cls}" id="don-{o["id"]}"{_tim_data(f"{o['customer_name']} #{o['id']}", o["phone"])}>
  <a href="/don-hang/{o["id"]}" style="display:block">
    <div class="name">{esc(o["customer_name"])}</div>
    <div class="sub">{badges}</div>
    <div class="sub">{esc(_order_products_label(o))} — {fmt_vnd(o["value_vnd"])} — {inst}</div>
  </a>
  {actions}
</div>"""

    # Chip counts come from the UNFILTERED active list so the numbers always
    # agree with what each tab shows (same principle as the today_page counts).
    # Filtering is per hạng mục (store._with_products), not on the single
    # orders.product column — a cửa kéo + nhôm kính đơn belongs under BOTH chips,
    # and used to appear under neither. A mixed đơn is therefore counted once in
    # each of its chips, so the chip numbers can sum past Tất cả.
    counts = Counter(p for o in active for p in o["products"])
    n_all = len(active)
    has_khac = counts.get("khac", 0) > 0 or any("khac" in o["products"] for o in completed)
    if loai:
        active = [o for o in active if loai in o["products"]]
        completed = [o for o in completed if loai in o["products"]]
    urgent = [o for o in active if o.get("urgent")]
    normal = [o for o in active if not o.get("urgent")]
    # Stable reverse sort: newest chốt day first; within a day the SQL
    # created_at ASC order survives (entries read top-down like the book).
    normal.sort(key=lambda o: o.get("chot_date") or "", reverse=True)

    chips = "".join(
        f'<a class="{"on" if loai == key else ""}" href="{_href(key)}">'
        f'{lbl} ({counts.get(key, 0) if key else n_all})</a>'
        for key, lbl in _ORDER_FILTERS if key != "khac" or has_khac)
    clear = f'<a class="btn done" href="{f"/don-hang?loai={loai}" if loai else "/don-hang"}">Mọi ngày</a>' if ngay else ""
    picker = f"""
{_tim_form("/don-hang", q, "Tìm tên, SĐT hoặc #đơn…", {"loai": loai, "ngay": ngay})}
<div class="filters">{chips}</div>
<form method="get" action="/don-hang" class="row mb-3">
  {f'<input type="hidden" name="loai" value="{esc(loai)}">' if loai else ""}
  <input type="date" name="ngay" value="{esc(ngay)}" class="grow-2">
  <button class="btn done">Xem</button>
  {clear}
</form>"""
    out = [picker]

    if urgent:
        out.append(f'<div class="day-h">Gấp ({len(urgent)})</div>'
                   f'<div class="cards-grid">{"".join(_card(o) for o in urgent)}</div>')
    if normal:
        for day, grp in groupby(normal, key=lambda o: o.get("chot_date") or ""):
            cards = "".join(_card(o) for o in grp)
            out.append(f'<div class="day-h">{_order_day_header(day, today)}</div>'
                       f'<div class="cards-grid">{cards}</div>')
    elif not urgent:
        label = PRODUCT_LABELS.get(loai, "")
        if q:
            out.append('<div class="empty">Không có đơn đang làm nào khớp.</div>')
        elif ngay:
            out.append(f'<div class="empty">Không có đơn nào chốt {fmt_date(ngay)}.</div>')
        else:
            out.append(f'<div class="empty">Chưa có đơn {esc(label)} nào đang làm.</div>' if loai
                       else '<div class="empty">Chưa có đơn hàng nào đang làm.</div>')

    if completed:
        out.append(f"""
<details class="card mt-3"{" open" if q else ""}>
  <summary>Đã hoàn thành ({len(completed)})</summary>
  <div class="cards-grid mt-2">{"".join(_card(o, dim=True) for o in completed)}</div>
</details>""")
    out.append('<div class="empty" id="tim-none" hidden>Không tìm thấy đơn nào.</div>' + _TIM_JS)
    return "".join(out)


def _add_days(d: str, n: int) -> str:
    from datetime import datetime, timedelta
    return (datetime.strptime(d, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")


def _order_day_header(day: str, today: str) -> str:
    """Sổ-style date header: '10/7 · Hôm nay', '9/7 · Hôm qua',
    '6/7 · 4 ngày trước' (≤7 days), then bare '19/6'; other years show
    '19/6/2025' so old orders stay unambiguous."""
    if not day:
        return "Không rõ ngày chốt"
    dm = f"{int(day[8:10])}/{int(day[5:7])}"
    if day[:4] != today[:4]:
        return f"{dm}/{day[:4]}"
    days = _days_since(day, today)
    if days == 0:
        return f"{dm} · Hôm nay"
    if days == 1:
        return f"{dm} · Hôm qua"
    if 1 < days <= 7:
        return f"{dm} · {days} ngày trước"
    return dm


# Tiến độ controls on the đơn page re-render the blocks they change in place —
# ticking cửa 4 of 6 no longer reloads the page and drops you back at the top.
_DETAIL_SWAP = 'data-ajax="swap" data-swap="don-head tien-do lap-dat"'


def _make_checklist(o: dict, items: list) -> str:
    """Tick list of hạng mục produced — the web twin of "xong 3.2" in the Zalo
    group, and the only way to undo one that was reported by mistake. Hidden for
    single-item đơn (the stage buttons above already say it) and for untouched
    đơn past chờ sản xuất. Ticking the last one moves the đơn to đang sản xuất;
    un-ticking never moves a stage back on its own — use the buttons above."""
    if len(items) < 2:
        return ""
    done = [i for i in items if i.get("made_at")]
    if not done and (o.get("stage") or "cho_san_xuat") != "cho_san_xuat":
        return ""
    rows = []
    for i in items:
        kich = (f' — {i["ngang_mm"]}×{i["cao_mm"]}mm'
                if i.get("ngang_mm") and i.get("cao_mm") else "")
        qty = f' ×{i["so_luong"]}' if i.get("so_luong", 1) > 1 else ""
        made = bool(i.get("made_at"))
        rows.append(
            f'<form method="post" action="/don-hang/{o["id"]}/hang-muc/{i["id"]}/da-lam" class="mt-1" '
            f'{_DETAIL_SWAP}>'
            f'<input type="hidden" name="made" value="{"0" if made else "1"}">'
            f'<button class="btn {"call" if made else "done"} w-full" '
            f'style="justify-content:flex-start;text-align:left;font-size:13px;min-height:44px">'
            f'{"✅" if made else "☐"} {esc(_door_desc(i))}{esc(kich)}{qty}</button></form>'
        )
    return (f'<div class="card"><div class="sub strong mb-2">Hạng mục đã sản xuất '
            f'({len(done)}/{len(items)})</div>{"".join(rows)}'
            '<div class="sub mt-2" style="opacity:.7">Thợ nhắn "xong &lt;số&gt;.&lt;hạng mục&gt;" '
            'trong nhóm Zalo cũng tick ở đây. Bấm lại để bỏ tick.</div></div>')


def _order_money(o: dict, payments: list, today: str, so_no: dict | None, bot_le: list) -> str:
    """Thanh toán on a đơn: còn lại first and biggest, a bar of how much is in, the
    Thu tiền form open while money is owed, then every khoản đã thu, each opening
    its own Sửa. A khách lẻ pays into the đơn (order_payments). A đại lý pays into
    its sổ nợ; this đơn's đã trả is its share the way the biên nhận prints it
    (store.doc_paid: money naming this đơn pays it; the rest of what the sổ still owes
    sits on the newest đơn first); its Đã thu đủ pays this đơn alone. A đại lý
    đơn no sổ nợ line names yet (from before store.ghi_so_no put every one in)
    first goes into the sổ, so the money it takes shows in báo cáo and Thu Chi."""
    oid, value = o["id"], o["value_vnd"] or 0
    me = f"/don-hang/{oid}"
    dl = so_no is not None
    in_so = dl and bool(so_no["lines"])
    paid = so_no["paid"] if dl else (o.get("paid_vnd") or 0)
    bal = value - paid
    if value <= 0:
        head = ('<div class="money-head none"><span>Còn lại</span><b>—</b></div>'
                '<div class="sub">Đơn chưa có giá — thêm hạng mục để tính tiền.</div>')
    elif bal < 0:
        head = f'<div class="money-head warn"><span>Thu dư</span><b>{fmt_vnd(-bal)}</b></div>'
    else:
        head = (f'<div class="money-head{"" if bal else " ok"}"><span>Còn lại</span>'
                f'<b>{fmt_vnd(bal)}</b></div>')
    if value > 0:
        pct = max(0, min(100, round(paid * 100 / value)))
        head += f'<div class="paybar" role="img" aria-label="Đã thu {pct}%"><i style="width:{pct}%"></i></div>'
    vat = ("gồm VAT" if o.get("apply_vat", 1) else "không VAT") + (", đã làm tròn" if o.get("lam_tron") else "")
    kv = (f'<div class="kv"><span>Giá trị đơn ({vat})</span><b>{fmt_vnd(value)}</b></div>'
          f'<div class="kv"><span>{"Đã trả cho đơn này" if in_so else "Đã thu"}</span><b>{fmt_vnd(paid)}</b></div>')

    if in_so:
        cid, owed = o["customer_id"], so_no["balance"]
        kv += (f'<div class="kv"><span>Cả sổ nợ đại lý còn</span>'
               f'<b class="{"text-danger" if owed > 0 else "text-ok"}">{fmt_vnd(owed)}</b></div>')
        # Đã thu đủ pays this đơn alone; the whole sổ is settled on Công nợ.
        form = _thu_tien_form(
            f"d{cid}", f"/cong-no/{cid}/them", f"{me}/thu-du", bal, me, today,
            date_name="entry_date",
            hidden=('<input type="hidden" name="entry_type" value="payment">'
                    f'<input type="hidden" name="order_id" value="{oid}">'),
            hint='<div class="sub mt-2">Tiền đại lý trả ghi vào sổ nợ, trừ đơn này trước, dư thì trừ đơn cũ.</div>')
        open_ = bal > 0
        history = ('<div class="pay-cap">Sổ nợ của đơn này</div>'
                   + "".join(_so_no_row(cid, e, me, running=False) for e in so_no["lines"])
                   + f'<div class="row"><a class="btn done w-full" href="/cong-no/{cid}">Xem cả sổ nợ</a></div>')
    elif dl:
        form = ('<div class="callout">Đơn này chưa ghi vào sổ nợ của đại lý. Ghi vào sổ rồi mới thu tiền.</div>'
                + _ghi_so_no_form(o["customer_id"], oid, bal, me) if bal > 0 else "")
        open_ = True
        history = ""
    else:
        hint = ('<div class="sub mt-2">Bớt lẻ: khách trả '
                + " hoặc ".join(fmt_vnd(a) for a in reversed(bot_le))
                + " cũng tính là đã thu đủ.</div>") if bot_le else ""
        form = _thu_tien_form(f"o{oid}", f"{me}/thanh-toan", f"{me}/thu-du", bal, me, today,
                              kinds=True, hint=hint)
        open_ = bal > 0
        history = ""
    if not in_so and payments:
        history = (f'<div class="pay-cap">Đã thu · {len(payments)} lần</div>'
                   + "".join(_payment_row(oid, p) for p in payments))
    if not open_:
        form = f'<details class="pay-more"><summary>+ Ghi thêm tiền</summary>{form}</details>'
    return f"""
<div id="thanh-toan">
<h2>{"Thanh toán · sổ nợ đại lý" if dl else "Thanh toán"}</h2>
<div class="card">{head}{kv}{form}{history}</div>
</div>"""


def order_detail_page(o: dict, calls: list, today: str,
                      items: list = None, payments: list = None,
                      so_no: dict | None = None, bot_le: list = None) -> str:
    label = PRODUCT_LABELS.get(o["product"], "sản phẩm")
    items = items or []
    payments = payments or []
    stage_now = o.get("stage") or "cho_san_xuat"

    # ── Hạng mục hóa đơn: display + inline edit + printable invoice ────────
    # Quote items only show as a read-only fallback (orders predating the
    # order_items backfill); edit/invoice work on real order items.
    is_order_items = bool(items) and "order_id" in items[0]
    edit_rows = ""
    if is_order_items:
        parts = []
        parents = {i.get("parent_id") for i in items} - {None}
        for i in items:
            # A cửa's own phụ kiện sit indented under it, their Xóa too.
            pk = " pk-sub" if i.get("parent_id") is not None else ""
            # A cửa takes its phụ kiện with it (store.delete_order_item) — ask first.
            ask = (' onsubmit="return confirm(\'Xóa cửa này cùng phụ kiện của nó?\')"'
                   if i["id"] in parents else "")
            xoa = (f'<form method="post" action="/don-hang/{o["id"]}/hang-muc/{i["id"]}/xoa" class="row mt-1{pk}"{ask}>'
                   f'<button class="btn danger w-full" style="font-size:12px">Xóa dòng trên</button></form>')
            if i["product"] != "khac":
                # Door line → re-spec with the full calculator on its own page
                # (loại/mẫu/kích thước → giá), not just a flat label/qty/price.
                kich = (f' · {i["ngang_mm"]}×{i["cao_mm"]}mm'
                        if i.get("ngang_mm") and i.get("cao_mm") else "")
                mau_sac = f' · {esc(i["mau_sac"])}' if i.get("mau_sac") else ""
                qty = f' · ×{i["so_luong"]}' if (i.get("so_luong") or 1) > 1 else ""
                parts.append(
                    f'<div class="row mt-2" style="align-items:center;gap:8px">'
                    f'<div class="grow"><b>{esc(_door_desc(i))}</b><span class="sub">{kich}{mau_sac}{qty}</span>'
                    f'<br><span class="amt">{fmt_vnd(i["thanh_tien"])}</span></div>'
                    f'<a class="btn done" style="flex:0 0 auto" '
                    f'href="/don-hang/{o["id"]}/hang-muc/{i["id"]}/sua-cua">Sửa cửa</a></div>'
                    + xoa)
            else:
                # Free / phụ kiện line → simple label·SL·giá inline edit, màu
                # on its own row beside Lưu so the first row keeps its widths.
                parts.append(
                    f'<form method="post" action="/don-hang/{o["id"]}/hang-muc/{i["id"]}/sua" class="mt-2{pk}">'
                    f'<div class="row mt-0">'
                    f'<input name="description" value="{esc(i.get("description") or _door_desc(i))}" class="grow-3">'
                    f'<input name="so_luong" type="number" min="1" value="{i.get("so_luong", 1)}" style="flex:0 0 56px">'
                    f'<input name="thanh_tien" inputmode="numeric" value="{i["thanh_tien"]}" class="grow-2"></div>'
                    f'<div class="row mt-1">'
                    f'<input name="mau_sac" list="mau-sac-list" autocomplete="off" aria-label="Màu sắc" '
                    f'value="{esc(i.get("mau_sac") or "")}" placeholder="Màu (nếu có)" class="grow">'
                    f'<button class="btn done" style="flex:0 0 60px">Lưu</button></div></form>'
                    + xoa)
        edit_rows = "".join(parts)
    # Open when the đơn has no lines yet (a việc's fresh Tính tiền đơn): adding
    # one is the only thing to do there.
    item_editor = f"""
<details class="card"{"" if items else " open"}><summary>Sửa hạng mục / thêm dòng</summary>
{edit_rows}
<div style="margin-top:12px;border-top:1px solid var(--line);padding-top:10px">
  <a class="btn add w-full" href="/don-hang/{o["id"]}/hang-muc/cua-moi">+ Thêm cửa (tính giá chi tiết)</a>
</div>
<form method="post" action="/don-hang/{o["id"]}/hang-muc/moi" style="margin-top:10px">
  <label>Hoặc thêm dòng không thuộc cửa nào (chi phí khác)</label>
  <div class="sub">Phụ kiện của một cửa: bấm "Sửa cửa" trên cửa đó.</div>
  <input name="description" required placeholder="VD: Phí vận chuyển, công tháo lắp">
  <div class="row">
    <div class="grow"><label>SL</label><input name="so_luong" type="number" min="1" value="1"></div>
    <div class="grow-2"><label>Thành tiền (VND)</label><input name="thanh_tien" required inputmode="numeric" placeholder="VD: 500.000"></div>
  </div>
  <label>Màu sắc (nếu có)</label>
  <input name="mau_sac" list="mau-sac-list" autocomplete="off" placeholder="VD: ghi sần">
  <button class="btn big mt-3">+ Thêm dòng</button>
</form>{_MAU_SAC_DATALIST}</details>"""
    hoa_don_btn = (f'<div class="row mt-2">'
                   f'<a class="btn copy" href="/don-hang/{o["id"]}/hoa-don">Xem phiếu tính tiền</a>'
                   f'<a class="btn done" href="/don-hang/{o["id"]}/bien-nhan">Biên nhận</a>'
                   f'<a class="btn done" href="/don-hang/{o["id"]}/hop-dong">Hợp đồng</a></div>'
                   if is_order_items else "")
    if is_order_items and any(i.get("product") == "cua_keo" for i in items):
        hoa_don_btn += (f'<div class="row mt-2"><a class="btn copy w-full" '
                        f'href="/don-hang/{o["id"]}/so-xuong">In sổ xưởng cửa kéo</a></div>')
    hang_muc_card = (f'<div class="card"><div class="sub strong">Hạng mục ({len(items)})</div>'
                     f'{bo_cua_html(items)}{hoa_don_btn}</div>' if items else "")

    # ── Tiến độ: stage stepper + Gấp toggle ───────────────────────────────
    stages_row = "".join(
        f'<form method="post" action="/don-hang/{o["id"]}/giai-doan" class="flex grow" {_DETAIL_SWAP}>'
        f'<input type="hidden" name="stage" value="{k}">'
        f'<button class="btn {"call" if k == stage_now else "done"} w-full" style="font-size:13px"'
        f'{" disabled" if k == stage_now else ""}>{esc(lbl)}</button></form>'
        for k, lbl in STAGE_LABELS.items()
    )
    if o.get("urgent"):
        gap_btn = (f'<form method="post" action="/don-hang/{o["id"]}/gap" class="flex grow" {_DETAIL_SWAP}>'
                   f'<input type="hidden" name="urgent" value="0">'
                   f'<button class="btn done w-full">Bỏ đánh dấu Gấp</button></form>')
    else:
        gap_btn = (f'<form method="post" action="/don-hang/{o["id"]}/gap" class="flex grow" {_DETAIL_SWAP}>'
                   f'<input type="hidden" name="urgent" value="1">'
                   f'<button class="btn danger w-full">Đánh dấu Gấp (làm trước)</button></form>')
    urgent_banner = ('<div class="card" style="background:var(--danger-bg);border-left:3px solid var(--danger-text)">'
                     '<b>ĐƠN GẤP</b> — ưu tiên làm trước</div>' if o.get("urgent") else "")
    tien_do = f"""
<div id="tien-do">
<h2>Tiến độ sản xuất</h2>
<div class="card">
  <div class="sub mb-2">Giai đoạn hiện tại: {stage_badge(stage_now)}</div>
  {INSTALL_REMINDER if stage_now != "dang_lap" else ""}
  <div class="row">{stages_row}</div>
  <div class="row mt-2">{gap_btn}</div>
</div>{_make_checklist(o, items) if is_order_items else ""}
</div>"""

    svc = "".join(
        f'<div class="card"><div class="sub">{fmt_date(s["call_date"])} — {esc(s["issue"])}'
        f'{" → " + esc(s["resolution"]) if s["resolution"] else ""}</div></div>'
        for s in calls
    )
    flags = []
    if o["install_date"]:
        if not o["checkin_done_at"]:
            flags.append(_post_btn(f'/don-hang/{o["id"]}/da-bao-tri', "Đã bảo trì 6T",
                                   next_url=f'/don-hang/{o["id"]}'))
        if not o["expiry_notified_at"]:
            flags.append(_post_btn(f'/don-hang/{o["id"]}/da-nhan-bh', "Đã nhắn BH",
                                   next_url=f'/don-hang/{o["id"]}'))
        if not o["review_requested_at"] and o["customer_type"] == "KH":
            flags.append(_post_btn(f'/don-hang/{o["id"]}/da-xin-danh-gia', "Đã xin đánh giá",
                                   next_url=f'/don-hang/{o["id"]}'))

    payment_block = _order_money(o, payments, today, so_no, bot_le or [])

    lam_tron_block = _lam_tron_form(
        f'/don-hang/{o["id"]}/lam-tron', sum(i["thanh_tien"] for i in items),
        bool(o.get("apply_vat", 1)), o.get("lam_tron"),
        '<div class="sub mt-2">Đổi làm tròn sẽ tính lại giá trị đơn'
        f'{" và ghi một dòng điều chỉnh vào sổ nợ" if o["customer_type"] == "DL" else " và số còn nợ"}.</div>'
    ) if is_order_items else ""
    # Phone order = how often it's needed: who, what's in it + giấy tờ, money, tiến
    # độ, then every Sửa in one group and Xóa last. On a computer .split puts the
    # hạng mục + money in a right-hand column (DOM order stays the phone order).
    return f"""
<div class="split">
<div id="don-head" class="split-head">
{urgent_banner}
<div class="card">
  <div class="name">{esc(o["customer_name"])} {type_chip(o["customer_type"])} {stage_badge(stage_now)}</div>
  <div class="sub">{esc(label.capitalize())} — {fmt_vnd(o["value_vnd"])}</div>
  <div class="sub">{f"Chốt {fmt_date(o['chot_date'])} · " if o.get("chot_date") else ""}{_install_text(o).capitalize()}
   · BH {o["warranty_months"]} tháng{f" · hết BH {fmt_date(o['expiry_date'])}" if o["expiry_date"] else ""}</div>
  {f'<div class="sub">Đ/c lắp đặt: {esc(o["address"])}</div>' if o.get("address") else ""}
  {f'<div class="sub">Ghi chú: {esc(o["note"])}</div>' if o.get("note") else ""}
  {contact_buttons(o["phone"], o["zalo_phone"], sdt=False)}
  {f'<div class="row">{maps_button(o["address"])}</div>' if o.get("address") else ""}
  <div class="row"><a class="btn done" href="/khach/{o["customer_id"]}">Xem khách</a>
    <a class="btn done" href="/khach/{o["customer_id"]}/sua?next=/don-hang/{o["id"]}">Sửa thông tin khách</a></div>
</div>
</div>
<aside class="split-side">
{hang_muc_card or item_editor}
{payment_block}
</aside>
<div class="split-main">
{tien_do}
<div id="lap-dat">{f'<h2>Lắp đặt & bảo hành</h2><div class="row">{"".join(flags)}</div>' if flags else ""}</div>
<h2>Sửa đơn</h2>
<details class="card"><summary>Sửa ngày lắp/giao</summary>
<form method="post" action="/don-hang/{o["id"]}/ngay-lap" class="mt-2">
  <input type="date" name="install_date" required value="{esc(o["install_date"] or today)}">
  <button class="btn big mt-2">Lưu ngày lắp/giao</button>
</form></details>
<details class="card"><summary>Sửa địa chỉ lắp đặt</summary>
<form method="post" action="/don-hang/{o["id"]}/dia-chi" class="mt-2">
  <input name="dia_chi" value="{esc(o.get("dia_chi") or "")}"
         placeholder="{esc(o.get("customer_address") or "VD: 12 Trần Phú, Ninh Kiều, Cần Thơ")}">
  <div class="sub mt-1">Chỉ cho đơn này. Dán link Google Maps / vị trí Zalo cũng được. Để trống = địa chỉ của khách.</div>
  <button class="btn big mt-2">Lưu địa chỉ</button>
</form></details>
<details class="card"><summary>Sửa ghi chú</summary>
<form method="post" action="/don-hang/{o["id"]}/ghi-chu" class="mt-2">
  <textarea name="note" placeholder="VD: nhà trong hẻm, gọi trước khi tới, khách cần lắp buổi sáng">{esc(o.get("note") or "")}</textarea>
  <button class="btn big mt-2">Lưu ghi chú</button>
</form></details>
<details class="card"><summary>Sửa thuế (VAT)</summary>
<form method="post" action="/don-hang/{o["id"]}/vat" class="mt-2">
  {_vat_toggle(bool(o.get("apply_vat", 1)))}
  <div class="sub mt-2">Đổi thuế sẽ tính lại giá trị đơn{" và ghi một dòng điều chỉnh vào sổ nợ" if o["customer_type"] == "DL" else " và số còn nợ"}.</div>
  <button class="btn big mt-2">Lưu thuế</button>
</form></details>
{lam_tron_block}
{item_editor if items else ""}
<h2>Sửa chữa / bảo hành ({len(calls)})</h2>
{svc or '<div class="empty">Chưa có lần sửa nào.</div>'}
<details class="card"><summary>+ Ghi sửa chữa</summary>
<form method="post" action="/don-hang/{o["id"]}/sua-chua">
  <label>Vấn đề</label><input name="issue" required placeholder="VD: thay pin remote, cửa kêu">
  <label>Xử lý</label><input name="resolution" placeholder="VD: đã thay pin, tra dầu">
  <button class="btn big mt-3">Lưu</button>
</form></details>
<details class="card mt-4"><summary class="text-danger">Xóa đơn hàng</summary>
  <div class="sub mt-2">Xóa hạng mục, thanh toán, sửa chữa của đơn này. Báo giá gốc quay lại "Đã gửi" để chốt lại nếu cần. Lịch sử chăm sóc của khách không bị mất.</div>
  <form method="post" action="/don-hang/{o["id"]}/xoa" class="mt-2"
    onsubmit="return confirm('Xóa đơn hàng #{o["id"]}? Không thể hoàn tác.')">
    <button class="btn danger w-full">Xóa đơn hàng #{o["id"]}</button>
  </form>
</details>
</div>
</div>"""


def _inv_company_html(company: dict) -> str:
    """Info lines under the company name (Chuyên / Địa chỉ / Hotline / Email |
    Website) — the báo giá header, shared by the hóa đơn and the biên nhận."""
    co_lines = [f'Chuyên: {company["tagline"]}' if company.get("tagline") else "",
                f'Địa chỉ: {company["address"]}' if company.get("address") else "",
                f'Hotline: {company["phone"]}' if company.get("phone") else "",
                " | ".join(p for p in (
                    f'Email: {company["email"]}' if company.get("email") else "",
                    f'Website: {company["website"]}' if company.get("website") else "") if p)]
    return "".join(f"<div>{esc(x)}</div>" for x in co_lines if x)


def _doc_head(company: dict) -> str:
    """The paper receipt-book header (baogia.PAPER_HEADER) beside the logo, all
    centred, then the contact lines — shared by the biên nhận and hóa đơn; the
    báo giá xlsx draws the same header in cells."""
    lines = "".join(f'<div class="{cls}">{esc(text)}</div>' for cls, text in
                    zip(("bn-co", "bn-name", "bn-tag", "bn-line", "bn-bh"), baogia.PAPER_HEADER))
    return (f'<div class="bn-head"><img class="bn-logo" src="/static/logo-htp-door.webp" '
            f'alt="HTP Door" width="240" height="105"><div class="bn-brand">{lines}</div></div>'
            f'<div class="bn-contact">{_inv_company_html({**company, "tagline": ""})}</div>')


_DOC_COL_CLASSES = ("c-pic", "c-name", "c-mau", "c-dvt", "c-mm", "c-mm", "c-sl", "c-m2",
                    "c-gia", "c-tien")
_CHUA_VAT = f'<div class="inv-words">{baogia.CHUA_VAT}</div>'  # under the bằng chữ, không VAT


def _doc_cols(pic: bool) -> str:
    """The document table's <colgroup>; no c-pic when it has no Hình minh họa."""
    return ("<colgroup>" + "".join(f'<col class="{c}">' for c in _DOC_COL_CLASSES[0 if pic else 1:])
            + "</colgroup>")


def _doc_thead(pic: bool) -> str:
    return (_doc_cols(pic) + "<thead><tr>"
            + ('<th rowspan="2">Hình minh họa</th>' if pic else "")
            + '<th rowspan="2">Nội dung sản phẩm</th>'
            '<th rowspan="2">Màu sắc</th><th rowspan="2">ĐVT</th><th colspan="2">Kích thước (mm)</th>'
            '<th rowspan="2">SL</th><th rowspan="2">Tổng diện tích (m²)</th>'
            '<th rowspan="2">Đơn giá (đ)</th><th rowspan="2">Thành tiền (đ)</th></tr>'
            '<tr><th>Rộng</th><th>Cao</th></tr><tr class="doc-idx">'
            + "".join(f"<td>({n})</td>" for n in range(1, 11 if pic else 10)) + "</tr></thead>")


def _doc_sum(summary: list, pic: bool = True) -> str:
    """Totals rows [(label, amount, css class)] that close a document table."""
    return "".join(f'<tr{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'
                   f'<th colspan="{9 if pic else 8}">{label}</th>'
                   f'<td class="num">{fmt_vnd(value)}</td></tr>' for label, value, cls in summary)


def _dated(label: str, paid: int, payments: list) -> str:
    """A Đã thanh toán / Đặt trước row's label with each khoản dated in it: 'Đặt trước
    (cọc 14.000.000đ ngày 30/11/2026; 40.000.000đ ngày 11/12/2026):' (baogia.pay_note);
    "" when there is no such list."""
    note = baogia.pay_note(paid, payments)
    return f'{label} <span class="doc-pay">({esc(note)})</span>:' if note else ""


def _doc_table(items: list, summary: list, pic: bool | None = None) -> str:
    """The table every customer document shares with the báo giá xlsx — the
    nhôm kính quote layout Hughie picked (18/11/2026): (1) Hình minh họa ·
    (2) Nội dung · (3) Màu sắc · (4) ĐVT · (5)(6) Rộng × Cao mm · (7) SL ·
    (8) Tổng diện tích · (9) Đơn giá · (10) Thành tiền. Each cửa is one block:
    its row (drawing from doc_draw, đơn giá per m²), then its own phụ kiện
    ("Phụ kiện: …" in Nội dung, rows whose parent_id is that cửa's id), the
    drawing spanning them all. Lines that belong to no cửa (an old báo giá's
    phụ kiện, chi phí khác) follow under their own group row. ``summary`` =
    [(label, amount, css class)] closes the table (Cộng tiền hàng / VAT / TỔNG
    CỘNG / Đặt trước / CÒN LẠI). 10 columns scroll sideways on a phone rather
    than crushing. When no line has a hình minh họa (khác lines, phụ kiện
    only) the column is left out (Hughie, 24/11/2026); ``pic`` overrides that
    so several tables on one document line up."""
    doors = [i for i in items if i.get("ngang_mm") and i.get("cao_mm")]
    if pic is None:
        pic = any(doc_draw.spec_for(i) for i in doors)
    ncol, blank = (10, '<td class="doc-pic"></td>') if pic else (9, "")
    door_ids = {i.get("id") for i in doors} - {None}
    kids: dict = {}
    others = []
    for i in items:
        if i.get("ngang_mm") and i.get("cao_mm"):
            continue
        if i.get("parent_id") in door_ids:
            kids.setdefault(i["parent_id"], []).append(i)
        else:
            others.append(i)

    def name_cell(i: dict, bold: bool) -> str:
        name = esc(_door_desc(i))
        note = f'<div class="inv-note">{esc(i["ghi_chu"])}</div>' if i.get("ghi_chu") else ""
        return f"<td>{f'<b>{name}</b>' if bold else name}{note}</td>"

    def line_cells(i: dict, name_html: str) -> str:
        """Nội dung … Thành tiền of a line with no kích thước (cols 2–10)."""
        sl = max(1, i.get("so_luong") or 1)
        don_gia = i["don_gia"] if i.get("don_gia") is not None else i["thanh_tien"] // sl
        return (f'{name_html}<td>{esc(i.get("mau_sac") or "")}</td>'
                f'<td class="c">{baogia.dvt(_door_desc(i))}</td>'
                f'<td></td><td></td><td class="c">{sl}</td><td></td>'
                f'<td class="num">{fmt_vnd(don_gia) if i["thanh_tien"] else ""}</td>'
                f'<td class="num">{_pk_amt(i["thanh_tien"])}</td>')

    # One <tbody> per cửa block so print keeps a cửa and its phụ kiện together.
    bodies = []
    if doors:
        bodies.append(f'<tbody><tr class="doc-grp"><td colspan="{ncol}">I. HẠNG MỤC CỬA</td></tr></tbody>')
    for i in doors:
        sl = max(1, i.get("so_luong") or 1)
        area = i["ngang_mm"] * i["cao_mm"] * sl / 1_000_000  # every cửa on the line
        pk = kids.get(i.get("id"), [])
        span = f' rowspan="{1 + len(pk)}"' if pk else ""
        pic_td = f'<td class="doc-pic"{span}>{doc_draw.svg(i)}</td>' if pic else ""
        # Đơn giá is đ/m², as on the báo giá — derived from the stored line total
        # (the price agreed at chốt), not re-priced from today's price table.
        rows = [
            f'<tr>{pic_td}{name_cell(i, True)}'
            f'<td>{esc(i.get("mau_sac") or "")}</td><td class="c">m²</td>'
            f'<td class="c">{i["ngang_mm"]}</td><td class="c">{i["cao_mm"]}</td>'
            f'<td class="c">{sl}</td><td class="c">{round(area, 2):g}</td>'
            f'<td class="num">{fmt_vnd(round(i["thanh_tien"] / area))}</td>'
            f'<td class="num">{fmt_vnd(i["thanh_tien"])}</td></tr>']
        rows += [f'<tr class="doc-pk">{line_cells(c, f"<td>{esc(baogia.pk_label(_door_desc(c)))}</td>")}</tr>'
                 for c in pk]
        bodies.append(f'<tbody class="doc-blk">{"".join(rows)}</tbody>')
    if others:
        # Numbering follows whether there are cửa rows, as on the báo giá.
        rows = [f'<tr class="doc-grp"><td colspan="{ncol}">{"II" if doors else "I"}. '
                'PHỤ KIỆN &amp; KHÁC</td></tr>']
        rows += [f'<tr>{blank}{line_cells(i, name_cell(i, False))}</tr>' for i in others]
        bodies.append(f'<tbody>{"".join(rows)}</tbody>')
    if not bodies:
        bodies.append(f'<tbody><tr><td colspan="{ncol}" class="empty">Chưa có hạng mục nào.</td></tr></tbody>')
    # Totals in their own tbody, not a tfoot: a printed table repeats its tfoot
    # at the foot of every page, which would print the totals under a partial
    # list on page 1 of a long job. The thead repeating is what we want.
    return (f'<div class="inv-scroll"><table class="inv-tbl doc">{_doc_thead(pic)}'
            f'{"".join(bodies)}<tbody class="doc-sum">{_doc_sum(summary, pic)}</tbody>'
            '</table></div>')


def _inv_signature_html(company: dict) -> str:
    """The signer's signature, inlined — same image as the báo giá xlsx. It
    lives in data/ (not static/), so it is never served at a public URL.
    Missing file = blank space to sign by hand."""
    sig = baogia._signature_png(company.get("signature") or "")
    if not sig:
        return ""
    buf, w, h = sig
    return (f'<img class="inv-sign-img" alt="Chữ ký" width="{w}" height="{h}" '
            f'src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">')


def _inv_pay(company: dict, amount: int, paid: int, memo: str, label: str = "") -> str:
    """VietQR + THÔNG TIN CHUYỂN KHOẢN asking for ``amount`` (what is still
    owed), under the totals of a hóa đơn / biên nhận opened with ?qr=1. The
    typed block is the QR's twin, since some viewers drop images (same as the
    báo giá xlsx). Empty without a bank account; paid in full, the QR goes and
    the block says so. ``label`` names the amount (the báo giá's 'Tạm ứng 30%:')."""
    if not company.get("bank_account"):
        return ""

    def field(label, value):
        return f'<div><b>{label}</b> {esc(value)}</div>' if value else ""
    qr = ""
    if amount > 0:
        png = baogia._qr_png(baogia.vietqr_payload(company.get("bank_bin") or "",
                                                   company["bank_account"], amount, memo))
        # Explicit break: left to wrap in the 112px caption it split as
        # "Quét mã thanh toán / — còn lại", a dash opening the second line.
        cap = "Quét mã thanh toán<br>phần còn lại" if paid else "Quét mã thanh toán"
        qr = (f'<figure class="inv-qr"><img alt="Mã QR chuyển khoản" width="112" height="112" '
              f'src="data:image/png;base64,{base64.b64encode(png.getvalue()).decode()}">'
              f'<figcaption>{cap}</figcaption></figure>')
        amount_lines = (field(label or ("Còn lại:" if paid else "Số tiền:"), fmt_vnd(amount))
                        + field("Nội dung CK:", memo))
    else:
        amount_lines = '<div class="inv-paid">Đã thanh toán đủ</div>'
    return (f'<div class="bn-pay">{qr}<div class="inv-bank">'
            '<div class="inv-bank-h">THÔNG TIN CHUYỂN KHOẢN</div>'
            + field("Ngân hàng:", company.get("bank_name"))
            + field("Số tài khoản:", company["bank_account"])
            + field("Chủ tài khoản:", (company.get("bank_holder") or "").upper())
            + amount_lines + "</div></div>")


def _doc_actions(query: str, qr: bool, pdf_label: str, back_url: str, back_label: str) -> str:
    """The buttons under a hóa đơn / biên nhận (not printed): the mã QR toggle,
    Tải PDF (keeps the QR choice), back. ``query`` is the page's own query
    string without qr / pdf, already &amp;-escaped."""
    q = f"{query}&amp;" if query else ""
    return f"""
<div class="row no-print mt-3">
  <a class="btn done" href="?{q}qr={0 if qr else 1}">{"Bỏ" if qr else "Thêm"} mã QR chuyển khoản</a>
</div>
<div class="row no-print">
  <a class="btn copy" href="?{q}{"qr=1&amp;" if qr else ""}pdf=1" download data-share-pdf>{pdf_label}</a>
  <a class="btn done" href="{esc(back_url)}">← {esc(back_label)}</a>
</div>"""


def invoice_page(o: dict, items: list, company: dict, today: str, qr: bool = False) -> str:
    """Printable hóa đơn on the biên nhận's design: logo + paper-book header
    (centred) → HÓA ĐƠN → customer block → the báo giá table (_doc_table: each
    cửa with its drawing and its phụ kiện, then lines that belong to no cửa,
    then Cộng tiền hàng / Thuế VAT (10%) /
    TỔNG CỘNG / Đã thanh toán / CÒN LẠI) → bằng chữ → Khách hàng + Người lập
    hóa đơn. Internal document — real VAT e-invoices (hoá đơn đỏ) come from the
    government e-invoice provider."""
    apply_vat = bool(o.get("apply_vat", 1))
    tong_cong = sum(i["thanh_tien"] for i in items)
    vat, lam, tong_tien = pricing.tong_tien(tong_cong, apply_vat, o.get("lam_tron"))
    paid = o.get("paid_vnd") or 0
    con_lai = max(0, tong_tien - paid)
    # Đơn không xuất VAT: drop the tax row entirely rather than printing "0đ" —
    # a 0đ VAT line on a customer-facing hóa đơn invites the wrong question.
    # Làm tròn stays off the paper (Hughie, 03/12/2026): TỔNG CỘNG is already
    # rounded, and without VAT a Cộng tiền hàng row would only show the difference.
    summary = [("Cộng tiền hàng:", tong_cong, "")] if apply_vat or not lam else []
    if apply_vat:
        summary.append(("Thuế VAT (10%):", vat, ""))
    summary.append(("TỔNG CỘNG:", tong_tien, "inv-total"))
    if paid:
        summary += [(_dated("Đã thanh toán", paid, o.get("payments") or []) or "Đã thanh toán:", paid, ""),
                    ("CÒN LẠI:", con_lai, "inv-due")]

    # ── Customer block ───────────────────────────────────────────────────
    year = (o.get("chot_date") or today)[:4]
    so = f'HĐ-{year}-{int(o["id"]):04d}'

    def field(label, value):
        return f'<div><b>{label}</b> {esc(value)}</div>' if value else ""
    left = (field("Kính gửi:", (o.get("customer_name") or "—").upper())
            # The buyer's own address, not the đơn's địa chỉ lắp đặt (which may be a Maps link).
            + field("Địa chỉ:", o.get("customer_address") or "—")
            + field("Điện thoại:", o.get("phone") or "—")
            + field("Email:", o.get("email")))
    right = (field("Số phiếu:", so)
             + field("Ngày:", fmt_date(o.get("install_date") or today)))

    return f"""
<div class="inv bn">
<div class="inv-sheet">
  {_doc_head(company)}
  <div class="inv-title">PHIẾU TÍNH TIỀN</div>
  <div class="inv-meta"><div>{left}</div><div>{right}</div></div>
  {_doc_table(items, summary)}
  <div class="inv-words">(Bằng chữ: {esc(baogia.doc_so_tien(tong_tien))})</div>
  {"" if apply_vat else _CHUA_VAT}
  {_inv_pay(company, con_lai, paid, baogia.ck_memo(so, o.get("phone"))) if qr else ""}
  <div class="bn-sign">
    <div><b>KHÁCH HÀNG</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name"></div></div>
    <div><b>NGƯỜI LẬP PHIẾU</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name">{_inv_signature_html(company)}{esc(company.get("signer") or "")}</div></div>
  </div>
</div>
{_doc_actions("", qr, "Tải PDF phiếu tính tiền", f"/don-hang/{o['id']}", "Về đơn hàng")}
</div>"""


def _mau_part(mau_sac: str, tag: str) -> str:
    """'U: Xanh · Nhíp: Ghi · Lá: Xanh' (the wizard's cửa kéo màu) → the colour after ``tag``."""
    for p in (mau_sac or "").split("·"):
        k, _, v = p.partition(":")
        if v.strip() and k.strip().lower() == tag.lower():
            return v.strip().lower()
    return ""


_MANG_TREO_NOTE = re.compile(r"\b(?:(khong(?:\s+(?:lam|dung|lap|co|gan))?|bo)\s+)?mang\s+treo\b")


def _so_xuong_ngang_form(o: dict, doors: list, choices: dict) -> str:
    fields = []
    for number, i in enumerate(doors, 1):
        if i["id"] not in choices:
            continue
        options, chosen = choices[i["id"]]
        field = f'ngang_lam_{i["id"]}'
        widths = []
        if chosen is None:
            widths.append('<option value="" disabled selected>Chọn ngang làm</option>')
        for width in options:
            selected = " selected" if width == chosen else ""
            mm = f"{width:,}".replace(",", ".")
            widths.append(f'<option value="{width}"{selected}>{mm} mm</option>')
        sl = max(1, i.get("so_luong") or 1)
        bo = f" · {sl} bộ" if sl > 1 else ""
        mau = f'<div id="{field}_mau" class="sub">{esc(i["mau_sac"])}</div>' if i.get("mau_sac") else ""
        described_by = f' aria-describedby="{field}_mau"' if mau else ""
        fields.append(f'<label for="{field}">Cửa {number} · {i["ngang_mm"]} × {i["cao_mm"]} mm{bo}</label>'
                      f'{mau}<select id="{field}" name="{field}"{described_by} required>{"".join(widths)}</select>')
    return f"""
<form class="card no-print sx-width-form" method="get" action="/don-hang/{o['id']}/so-xuong">
  <div class="name">Chọn ngang làm</div>
  <div class="sub">{esc(o['customer_name'])} · Đơn #{o['id']}</div>
  {"".join(fields)}
  <button class="btn big mt-3">Xem sổ xưởng</button>
</form>
<div class="row no-print"><a class="btn done" href="/don-hang/{o['id']}">← Về đơn hàng</a></div>"""


def so_xuong_page(o: dict, items: list, today: str, *, choices: dict,
                  show_picker: bool, query: str) -> str:
    """Sổ xưởng cửa kéo (Hughie, 24/11/2026): one A4 cut along the dashes into
    four strips, each pasted into its xưởng book — sổ cửa (lắp ráp), sổ lá (cán
    lá), sổ ray máng (cắt ray), sổ U (cán U). Lines follow the books' own
    handwriting; the numbers come from pricing.so_xuong_keo."""
    doors = [i for i in items if i.get("product") == "cua_keo"
             and i.get("ngang_mm") and i.get("cao_mm")]
    if show_picker:
        return _so_xuong_ngang_form(o, doors, choices)
    mang_treo_phu_kien = {
        i["parent_id"] for i in items if i.get("parent_id")
        and re.search(r"\bmang\s+treo\b", strip_diacritics(i.get("description")))
    }
    cua, la, ray, u = [], [], [], []
    for i in doors:
        ngang, cao, sl = i["ngang_mm"], i["cao_mm"], max(1, i.get("so_luong") or 1)
        ray_mang = i.get("ray_mang")
        if not ray_mang:
            note = _MANG_TREO_NOTE.search(strip_diacritics(i.get("ghi_chu")))
            inferred = not note.group(1) if note else i.get("id") in mang_treo_phu_kien
            if inferred:
                ray_mang = pricing.RAY_MANG_TREO
        width = choices[i["id"]][1] if i["id"] in choices else None
        s = pricing.so_xuong_keo(ngang, cao, i.get("khoa"),
                                  mang_treo=ray_mang == pricing.RAY_MANG_TREO, ngang_lam=width)
        mang = f" · {esc(ray_mang)}" if ray_mang else ""
        son = "<p>Sơn tĩnh điện</p>" if i.get("mau") == "1.4ly" else ""
        bo = f" × {sl} bộ" if sl > 1 else ""
        tk = f"TK {i['khoa']}" if i.get("khoa") else ""
        ngang_lam = s["ngang_lam"]
        chia_canh = (f"<p>Ngang làm {ngang_lam} mm · 2 cánh × {ngang_lam // 2} mm</p>"
                     if s["canh"] == 2 and ngang_lam else "")
        co_la = i.get("cong_nghe") == "Có lá"
        mau_u = _mau_part(i.get("mau_sac"), "U") or "…"
        cua.append(f'<div class="sx-door"><p><b>{tk}</b> {ngang} x {cao}{bo}{mang}</p>'
                   f'{chia_canh}<p>{esc(i.get("mau_sac") or "")}{"" if co_la else " · 0 lá"}</p>{son}</div>')
        if co_la:
            tong = f" × {sl} = {s['la'] * sl} lá" if sl > 1 else ""
            la.append(f'<div class="sx-door"><p>Lá {esc(_mau_part(i.get("mau_sac"), "Lá") or "…")}: '
                      f'{s["la_cao"]} = <b>{s["la"]} lá</b>{tong}</p>{son}</div>')
        tong = f" × {sl} = {s['u'] * sl} cây" if sl > 1 else ""
        u.append(f'<div class="sx-door"><p>U {esc(mau_u)} · {esc(i.get("mau") or "")}: '
                 f'{s["u_cao"]} = <b>{s["u"]} cây</b>{tong}</p>{son}</div>')
        ray.append(f'<div class="sx-door"><p><b>{s["ray_1"]} + {s["ray_2"]}</b> · ngang {ngang}{bo}</p>'
                   f'<p>{tk or "2 cánh"} · cao {cao}{mang}</p>{son}</div>')

    head = (f'<div class="sx-name">{esc(o["customer_name"])}</div>'
            f'<div class="sx-meta">Đơn #{o["id"]} · {fmt_date(today)}</div>')

    def box(title: str, lines: list, empty: str) -> str:
        body = "".join(lines) or f'<p class="sx-none">{empty}</p>'
        return f'<div class="sx-box"><h2>{title}</h2>{head}{body}</div>'

    sheet = ('<div class="sx-grid">'
             + box("Sổ cửa · lắp ráp", cua, "")
             + box("Sổ lá · cán lá", la, "Không có lá")
             + box("Sổ ray máng", ray, "")
             + box("Sổ U · cán U", u, "")
             + '</div>') if doors else '<div class="card">Đơn này không có cửa kéo.</div>'
    edit = (f'<div class="row no-print"><a class="btn done" href="?chon=1{esc(query)}">Đổi ngang làm</a></div>'
            if choices else "")
    return f"""
<div class="sx">{edit}{sheet}
<div class="row no-print mt-3">
  <a class="btn copy" href="?pdf=1{esc(query)}" download data-share-pdf>Tải PDF sổ xưởng</a>
  <a class="btn done" href="/don-hang/{o["id"]}">← Về đơn hàng</a>
</div>
</div>"""


def customer_invoice_page(c: dict, blocks: list, company: dict, today: str,
                          choices: list | None = None, qr: bool = False) -> str:
    """One printable hóa đơn for the chosen đơn hàng of a khách / đại lý (Hughie,
    23/11/2026), on the hóa đơn's design: header, khách block, then each đơn
    under its own heading (#, sản phẩm, ngày lắp, its đ/c lắp đặt when it isn't
    the khách's) with its own table closing on Cộng tiền hàng / VAT / Tổng đơn,
    then the grand total and Đã thanh toán / CÒN LẠI of the đơn printed, as on
    each đơn's own hóa đơn — a đại lý's from its sổ nợ (store.with_dl_share), so
    another đơn's money never shows here (Hughie, 05/12/2026).
    ``blocks`` = [(order, items)] to print, oldest first. ``choices`` =
    [(order, ticked)] for the "Chọn đơn để in" box above the sheet (not printed)."""
    pick = ""
    if choices:
        rows = []
        for o, on in choices:
            tong = o.get("value_vnd") or 0
            bal = o.get("balance_vnd") or 0
            chip = ("" if not tong
                    else f'<span class="chip warn">Còn nợ {fmt_vnd(bal)}</span>' if bal > 0
                    else '<span class="chip won">Đã thu đủ</span>')
            rows.append(
                f'<label class="pick-row"><input type="checkbox" name="don" value="{o["id"]}"'
                f'{" checked" if on else ""}><span class="grow">#{o["id"]} — '
                f'{esc(PRODUCT_LABELS.get(o["product"], "sản phẩm").capitalize())} — '
                f'{_install_text(o)} — {fmt_vnd(tong)}</span>{chip}</label>')
        hint = '<div class="sub">Đơn đã thu đủ không được chọn sẵn — tick vào nếu muốn in cả đơn đó.</div>'
        pick = f"""
<form method="get" class="card no-print"><input type="hidden" name="chon" value="1">
  {'<input type="hidden" name="qr" value="1">' if qr else ""}
  <div class="name">Chọn đơn để in</div>{hint}
  {"".join(rows)}
  <button class="btn big mt-2">Xem phiếu tính tiền</button>
</form>"""
    if not blocks:
        return (f'{pick}<div class="empty">Chưa chọn đơn nào — tick ít nhất 1 đơn rồi bấm Xem phiếu tính tiền.</div>'
                f'<div class="row"><a class="btn done" href="/khach/{c["id"]}">← Về khách</a></div>')
    total = paid = 0
    sections = []
    pic = any(doc_draw.spec_for(i) for _, items in blocks for i in items)  # one column set for every table
    # "Giá chưa bao gồm thuế VAT." once under the bằng chữ when no đơn printed
    # has VAT; mixed, under each không-VAT đơn's own table instead.
    khong_vat = sum(not o.get("apply_vat", 1) for o, _ in blocks)
    for o, items in blocks:
        tong_cong = sum(i["thanh_tien"] for i in items)
        apply_vat = bool(o.get("apply_vat", 1))
        vat, lam, tong_don = pricing.tong_tien(tong_cong, apply_vat, o.get("lam_tron"))
        total += tong_don
        paid += o.get("paid_vnd") or 0
        # làm tròn off the paper, as on the đơn's own phiếu (invoice_page)
        summary = [("Cộng tiền hàng:", tong_cong, "")] if apply_vat or not lam else []
        if apply_vat:
            summary.append(("Thuế VAT (10%):", vat, ""))
        summary.append((f"Tổng đơn #{o['id']}:", tong_don, "inv-due"))
        if lbl := _dated("Đã thanh toán", o.get("paid_vnd") or 0, o.get("payments") or []):
            summary.append((lbl, o["paid_vnd"], ""))  # each đơn's own khoản, dated
        addr = o.get("address") or ""
        where = (f" — Đ/c lắp đặt: {esc(addr)}"  # a pasted Maps link doesn't belong on paper
                 if addr and addr != o.get("customer_address") and maps_url(addr) != addr else "")
        sections.append(
            f'<div class="inv-don">Đơn hàng #{o["id"]} — '
            f'{esc(PRODUCT_LABELS.get(o["product"], "sản phẩm").capitalize())} — '
            f'{_install_text(o)}{where}</div>{_doc_table(items, summary, pic)}'
            + (_CHUA_VAT if not apply_vat and khong_vat < len(blocks) else ""))
    due = max(0, total - paid)
    grand = [(f"TỔNG CỘNG ({len(blocks)} đơn):", total, "inv-total"),
             ("Đã thanh toán:", paid, ""), ("CÒN LẠI:", due, "inv-due")]

    def field(label, value):
        return f'<div><b>{label}</b> {esc(value)}</div>' if value else ""
    left = (field("Kính gửi:", (c.get("name") or "—").upper())
            + field("Địa chỉ:", c.get("address") or "—")
            + field("Điện thoại:", c.get("phone") or "—")
            + field("Email:", c.get("email")))
    so = f'HĐ-{today[:4]}-K{int(c["id"]):04d}'
    right = (field("Số phiếu:", so)
             + field("Ngày:", fmt_date(today))
             + field("Gồm đơn hàng:", ", ".join(f'#{o["id"]}' for o, _ in blocks)))
    picked = "chon=1" + "".join(f"&amp;don={o['id']}" for o, _ in blocks)

    return f"""{pick}
<div class="inv bn">
<div class="inv-sheet">
  {_doc_head(company)}
  <div class="inv-title">PHIẾU TÍNH TIỀN</div>
  <div class="inv-meta"><div>{left}</div><div>{right}</div></div>
  {"".join(sections)}
  <div class="inv-scroll"><table class="inv-tbl doc">{_doc_cols(pic)}<tbody class="doc-sum">{_doc_sum(grand, pic)}</tbody></table></div>
  <div class="inv-words">(Bằng chữ: {esc(baogia.doc_so_tien(total))})</div>
  {_CHUA_VAT if khong_vat == len(blocks) else ""}
  {_inv_pay(company, due, paid, baogia.ck_memo(so, c.get("phone"))) if qr else ""}
  <div class="bn-sign">
    <div><b>KHÁCH HÀNG</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name"></div></div>
    <div><b>NGƯỜI LẬP PHIẾU</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name">{_inv_signature_html(company)}{esc(company.get("signer") or "")}</div></div>
  </div>
</div>
{_doc_actions(picked, qr, "Tải PDF phiếu tính tiền", f"/khach/{c['id']}", "Về khách")}
</div>"""


def bien_nhan_page(*, so: str, customer: dict, items: list, apply_vat: bool, paid: int,
                   ngay_nhan: str, today: str, company: dict, back_url: str,
                   back_label: str, lam_tron: str = "", qr: bool = False,
                   payments: list = ()) -> str:
    """Printable biên nhận — the family's paper receipt book: logo beside the
    CÔNG TY TNHH SX - TM - DV / HƯNG THÀNH PHÁT / BẢO HÀNH 01 NĂM header, all
    centred → Nhận của → the báo giá table (_doc_table, closing on Tổng cộng /
    Đặt trước / Còn lại) → Ngày nhận / Ngày giao → Người đặt + Người viết biên
    nhận (the signer's signature and name). Handed over at the counter when a
    khách orders, or sent out with the thợ on lắp đặt day.

    Ngày nhận is the báo giá's date and Ngày giao prints as a dotted line to
    fill in by hand. Đặt trước is every cọc / thanh toán on record (0đ when
    none yet; a đại lý's from sổ nợ, store.doc_paid), each khoản dated in its label
    (``payments``, _dated), and Còn lại the rest — record the cọc before printing."""
    tong_cong = sum(i["thanh_tien"] for i in items)
    vat, _, tong_tien = pricing.tong_tien(tong_cong, apply_vat, lam_tron)
    con_lai = max(0, tong_tien - paid)
    # làm tròn off the paper, as on the phiếu tính tiền (invoice_page)
    summary = [("Cộng tiền hàng:", tong_cong, "")] if apply_vat else []
    if apply_vat:
        summary.append(("Thuế VAT (10%):", vat, ""))
    summary += [("TỔNG CỘNG:", tong_tien, "inv-total"),
                (_dated("Đặt trước", paid, payments) or "Đặt trước:", paid, ""),
                ("CÒN LẠI:", con_lai, "inv-due")]

    def field(label: str, value_html: str) -> str:
        return f"<div><b>{label}</b> {value_html}</div>"
    left = (field("Nhận của:", esc((customer.get("name") or "—").upper()))
            + field("Địa chỉ:", esc(customer.get("address") or "—"))
            + field("Điện thoại:", esc(customer.get("phone") or "—")))
    right = (field("Số:", esc(so))
             + field("Ngày nhận:", fmt_date(ngay_nhan))
             + field("Ngày giao:", '<span class="bn-fill"></span>'))
    y, m, d = today.split("-")
    return f"""
<div class="inv bn">
<div class="inv-sheet">
  {_doc_head(company)}
  <div class="inv-title">BIÊN NHẬN</div>
  <div class="inv-meta"><div>{left}</div><div>{right}</div></div>
  {_doc_table(items, summary)}
  <div class="inv-words">(Bằng chữ: {esc(baogia.doc_so_tien(tong_tien))})</div>
  {"" if apply_vat else _CHUA_VAT}
  {_inv_pay(company, con_lai, paid, baogia.ck_memo(so, customer.get("phone"))) if qr else ""}
  <div class="bn-sign">
    <div></div><div class="bn-date">Ngày {d} tháng {m} năm {y}</div>
    <div><b>NGƯỜI ĐẶT</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name"></div></div>
    <div><b>NGƯỜI VIẾT BIÊN NHẬN</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name">{_inv_signature_html(company)}{esc(company.get("signer") or "")}</div></div>
  </div>
</div>
{_doc_actions("", qr, "Tải PDF biên nhận", back_url, back_label)}
</div>"""


def bao_gia_page(quote: dict, customer: dict, items: list, company: dict, so: str,
                 today: str, qr: bool = False, paid: int = 0, payments: list = ()) -> str:
    """The báo giá for Xuất Báo Giá (PDF): the xlsx's sections
    (baogia.build_baogia_xlsx) on the biên nhận's sheet — BẢNG BÁO GIÁ, Kính
    gửi + Số báo giá / Ngày lập / Hiệu lực, lời chào, the table closing on Cộng
    tiền hàng / Thuế VAT / Làm tròn / TỔNG CỘNG, then once money is in (``paid``,
    the đơn's after chốt) Đã thanh toán with each khoản dated / CÒN LẠI as on
    the biên nhận, bằng chữ, CAM KẾT & ĐIỀU KHOẢN, with ?qr=1 the VietQR for the
    30% tạm ứng (Còn lại once money is in), then Khách hàng + Người báo giá.
    ``items`` are the báo giá's document rows (app._quote_lines).
    On screen first with Tải PDF under it, as the biên nhận."""
    apply_vat = bool(quote.get("apply_vat", 1))
    tong_cong = sum(i["thanh_tien"] for i in items)
    vat, lam, tong_tien = pricing.tong_tien(tong_cong, apply_vat, quote.get("lam_tron"))
    summary = [("Cộng tiền hàng:", tong_cong, "")]
    if apply_vat:
        summary.append(("Thuế VAT (10%):", vat, ""))
    if lam:  # the báo giá shows its làm tròn, as the xlsx does
        summary.append(("Làm tròn:", lam, ""))
    summary.append(("TỔNG CỘNG:", tong_tien, "inv-total"))
    con_lai = max(0, tong_tien - paid)
    if paid:
        summary += [(_dated("Đã thanh toán", paid, payments) or "Đã thanh toán:", paid, ""),
                    ("CÒN LẠI:", con_lai, "inv-due")]
    phone = quote.get("phone") or customer.get("phone") or "—"

    def field(label, value):
        return f'<div><b>{label}</b> {esc(value)}</div>'
    left = (field("Kính gửi:", (quote.get("customer_name") or customer.get("name") or "—").upper())
            + field("Địa chỉ:", customer.get("address") or "—")
            + field("Điện thoại:", phone))
    right = (field("Số báo giá:", so) + field("Ngày lập:", fmt_date(today))
             + field("Hiệu lực:", baogia._HIEU_LUC))
    terms = "".join(f"<li><b>{esc(label)}</b> {esc(text)}</li>" for label, text in baogia._DIEU_KHOAN)
    memo = baogia.ck_memo(so, phone)
    if paid:  # the 30% tạm ứng is in: the QR asks for Còn lại, as on the biên nhận
        pay = _inv_pay(company, con_lai, paid, memo) if qr else ""
    else:
        tam_ung = round(tong_tien * baogia._DEPOSIT_PCT)
        pay = (_inv_pay(company, tam_ung, 0, memo, f"Tạm ứng {round(baogia._DEPOSIT_PCT * 100)}%:")
               if qr and tam_ung > 0 else "")
    y, m, d = today.split("-")
    return f"""
<div class="inv bn bg">
<div class="inv-sheet">
  {_doc_head(company)}
  <div class="inv-title">BẢNG BÁO GIÁ</div>
  <div class="inv-meta"><div>{left}</div><div>{right}</div></div>
  <p class="bg-chao">{esc(baogia._LOI_CHAO)}</p>
  {_doc_table(items, summary)}
  <div class="inv-words">(Bằng chữ: {esc(baogia.doc_so_tien(tong_tien))})</div>
  {"" if apply_vat else _CHUA_VAT}
  <div class="bg-foot"><div class="bg-terms"><div class="inv-bank-h">CAM KẾT &amp; ĐIỀU KHOẢN</div>
    <ul>{terms}</ul></div>{pay}</div>
  <div class="bg-sign"><div class="bn-sign">
    <div></div><div class="bn-date">Cần Thơ, ngày {d} tháng {m} năm {y}</div>
    <div><b>KHÁCH HÀNG</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name"></div></div>
    <div><b>NGƯỜI BÁO GIÁ</b><div class="inv-sign-hint">(Ký, ghi rõ họ tên)</div>
      <div class="inv-sign-name">{_inv_signature_html(company)}{esc(company.get("signer") or "")}</div></div>
  </div></div>
</div>
{_doc_actions("", qr, "Tải PDF báo giá", f"/bao-gia/{quote['id']}", "Về báo giá")}
</div>"""


def hop_dong_form_page(action: str, back_url: str, customer: dict, *, so: str,
                       ngay: str, so_do: str, tong_cong: int, coc_vnd: int,
                       rows: int) -> str:
    """The short form in front of the hợp đồng .docx export. Only fields that
    actually vary between contracts live here — MST / STK / đại diện bên B
    aren't stored on the customer because a company contract is a few-times-a-
    year event, and a blank field prints as a dotted line to fill in by hand.
    Điều 2/4/6/7/8 are fixed legal terms and are deliberately not editable."""
    coc_pct = round(coc_vnd * 100 / tong_cong) if tong_cong and coc_vnd else 30
    return f"""
<div class="card">
  <div class="name">{esc(customer["name"])} {type_chip(customer.get("type") or "KH")}</div>
  <div class="sub">{rows} hạng mục · tổng cộng {fmt_vnd(tong_cong)}</div>
  <div class="sub">Số tiền, VAT và dòng "bằng chữ" được tính từ hạng mục — không cần gõ tay.</div>
</div>
<form method="post" action="{action}">
  <div class="row">
    <div class="grow"><label class="mt-0">Số hợp đồng *</label>
      <input name="so" required inputmode="numeric" value="{esc(so)}"></div>
    <div class="grow-2"><label class="mt-0">Ngày ký *</label>
      <input type="date" name="ngay" value="{esc(ngay)}" required></div>
  </div>

  <div class="sub strong mt-3">Bên B (bên mua)</div>
  <label class="mt-0">Tên công ty *</label>
  <input name="b_name" required value="{esc(customer["name"])}">
  <label>Địa chỉ</label>
  <input name="b_address" value="{esc(customer.get("address") or "")}">
  <label>Điện thoại</label>
  <input name="b_phone" value="{esc(customer.get("phone") or "")}">
  <label>Mã số thuế</label>
  <input name="b_mst" inputmode="numeric" placeholder="Bỏ trống → in dấu chấm để điền tay">
  <label>Số tài khoản</label>
  <input name="b_stk" placeholder="Bỏ trống → in dấu chấm để điền tay">
  <div class="row">
    <div class="grow"><label>Người đại diện</label>
      <input name="b_dai_dien" placeholder="VD: Vũ Tất Dậu"></div>
    <div class="grow"><label>Chức vụ</label>
      <input name="b_chuc_vu" placeholder="VD: Giám đốc"></div>
  </div>

  <div class="sub strong mt-3">Nội dung &amp; giao hàng</div>
  <label class="mt-0">Số đo cụ thể (Điều 1)</label>
  <input name="so_do" value="{esc(so_do)}" placeholder="VD: Cửa kéo, cửa nhôm Việt 2 ly có lam và lắp lại cửa cuốn">
  <label>Địa chỉ lắp đặt</label>
  <input name="dia_chi_lap" value="{esc(customer.get("address") or "")}">
  <label>Tên người nhận hàng</label>
  <input name="nguoi_nhan" placeholder="Bỏ trống → in dấu chấm để điền tay">
  <div class="row">
    <div class="grow"><label>Đặt cọc (%)</label>
      <input name="coc_pct" inputmode="numeric" value="{coc_pct}"></div>
    <div class="grow"><label>Lắp xong trong (ngày)</label>
      <input name="so_ngay" inputmode="numeric" value="07"></div>
  </div>

  <button class="btn big mt-4">Tải hợp đồng (.docx)</button>
  <a class="btn done w-full mt-2" href="{back_url}">← Quay lại</a>
</form>"""


# ---------------------------------------------------------------- công nợ

_METHODS = ("Tiền mặt", "Chuyển khoản")
_KIND_OPTS = (("thanh_toan", "Thanh toán"), ("coc", "Cọc"))
_KIND_LBL = dict(_KIND_OPTS)


def _seg(name: str, options, checked: str) -> str:
    """A 48px segmented choice. ``options`` = (value, label) pairs."""
    return '<div class="seg">' + "".join(
        f'<label><input type="radio" name="{name}" value="{esc(v)}"{" checked" if v == checked else ""}>'
        f'<span>{esc(lbl)}</span></label>' for v, lbl in options) + "</div>"


def _method_seg(current) -> str:
    # A khoản typed as e.g. "ZaloPay" on the old form keeps its own choice.
    opts = _METHODS + ((current,) if current and current not in _METHODS else ())
    return _seg("method", [(m, m) for m in opts], current or "")


def _money_input(uid: str, value: int = 0) -> str:
    val = fmt_vnd(value)[:-1] if value else ""
    return (f'<input id="tien-{uid}" name="amount_vnd" required inputmode="numeric" autocomplete="off" '
            f'oninput="fmtMoney(this)" value="{val}" placeholder="VD: 2.000.000">')


def _thu_tien_form(uid: str, action: str, full_action: str, balance: int, next_url: str,
                   today: str, *, date_name: str = "pay_date", hidden: str = "",
                   kinds: bool = False, full_label: str = "Đã thu đủ", hint: str = "") -> str:
    """Thu tiền — what a khách hands over, typed or all of it, in one form. "Lưu" is
    the form's first button, so Enter on a phone keyboard records the typed amount;
    the green button posts to the settle route instead (formaction), which counts
    the balance on the server — a page left open while Sổ Thu Chi took the same
    money can't take it twice. A đại lý's form posts into its sổ nợ."""
    full = (f'<button class="btn call w-full mt-2" formaction="{esc(full_action)}" formnovalidate '
            f'onclick="return confirm(\'{full_label} {fmt_vnd(balance)}?\')">'
            f'{full_label} {fmt_vnd(balance)}</button>') if balance > 0 and full_action else ""
    kind = '<label>Loại</label>' + _seg("kind", _KIND_OPTS, "thanh_toan") if kinds else ""
    return f"""
<form method="post" action="{esc(action)}" class="pay-form">
  <input type="hidden" name="next" value="{esc(next_url)}">{hidden}
  {_seg("method", [(m, m) for m in _METHODS], _METHODS[0])}
  <label for="tien-{uid}">Số tiền khách trả</label>
  <div class="pay-amt">{_money_input(uid)}<button class="btn copy">Lưu</button></div>
  {full}{hint}
  <details class="pay-more"><summary>+ Ngày khác, ghi chú</summary>
    <label for="ngay-{uid}" class="mt-0">Ngày trả</label>
    <input id="ngay-{uid}" type="date" name="{date_name}" value="{today}">
    {kind}
    <label for="note-{uid}">Ghi chú</label>
    <input id="note-{uid}" name="note" placeholder="VD: chuyển khoản Vietcombank">
  </details>
</form>"""


def _thu_open(form: str) -> str:
    """A Thu tiền form folded under a card's buttons; it opens at full width (.pay-open[open])."""
    return f'<details class="pay-open"><summary class="btn done w-full">Thu tiền</summary>{form}</details>'


def _ghi_so_no_form(c_id: int, o_id: int, amount: int, next_url: str) -> str:
    """One tap puts a đại lý đơn no sổ nợ line names yet into its sổ (one from
    before store.ghi_so_no put every đơn in): a ghi nợ naming the đơn."""
    return (f'<form method="post" action="/cong-no/{c_id}/them" class="grow" '
            f'onsubmit="return confirm(\'Ghi đơn #{o_id} vào sổ nợ {fmt_vnd(amount)}?\')">'
            f'<input type="hidden" name="next" value="{esc(next_url)}">'
            '<input type="hidden" name="entry_type" value="charge">'
            f'<input type="hidden" name="amount_vnd" value="{amount}">'
            f'<input type="hidden" name="order_id" value="{o_id}">'
            f'<input type="hidden" name="note" value="Đơn hàng #{o_id}">'
            f'<button class="btn copy w-full">Ghi vào sổ nợ {fmt_vnd(amount)}</button></form>')


def _payment_row(o_id: int, p: dict) -> str:
    """One khoản đã thu on a đơn: the row opens its own Sửa, Xóa inside it."""
    uid = f"p{p['id']}"
    what = " · ".join(x for x in (_KIND_LBL.get(p["kind"], p["kind"]), p.get("method"),
                                  p.get("note")) if x)
    return f"""
<details class="pay-row">
  <summary><span class="pay-l"><b>{fmt_date(p["pay_date"])}</b>{esc(what)}</span>
    <span class="pay-r"><b>{fmt_vnd(p["amount_vnd"])}</b></span><span class="pay-edit">Sửa</span></summary>
  <form method="post" action="/don-hang/{o_id}/thanh-toan/{p["id"]}/sua">
    <label for="tien-{uid}" class="mt-0">Số tiền</label>{_money_input(uid, p["amount_vnd"])}
    <label for="ngay-{uid}">Ngày trả</label>
    <input id="ngay-{uid}" type="date" name="pay_date" required value="{esc(p["pay_date"])}">
    <label>Loại</label>{_seg("kind", _KIND_OPTS, p["kind"])}
    <label>Hình thức</label>{_method_seg(p.get("method"))}
    <label for="note-{uid}">Ghi chú</label>
    <input id="note-{uid}" name="note" value="{esc(p.get("note") or "")}">
    <button class="btn big mt-3">Lưu thay đổi</button>
  </form>
  <form method="post" action="/don-hang/{o_id}/thanh-toan/{p["id"]}/xoa"
    onsubmit="return confirm('Xóa khoản {fmt_vnd(p["amount_vnd"])} ngày {fmt_date(p["pay_date"])}? Đơn sẽ trở lại còn nợ.')">
    <input type="hidden" name="next" value="/don-hang/{o_id}">
    <button class="btn danger w-full">Xóa khoản này</button>
  </form>
</details>"""


def _so_no_row(c_id: int, e: dict, next_url: str, running: bool = True, don: str = "") -> str:
    """One sổ nợ line: + ghi nợ in red, − trả in green, what the sổ still owes after
    it; the row opens its own Sửa (số tiền, ngày, nội dung), Xóa inside it. ``don``:
    the đơn's sản phẩm, so "Đơn hàng #46" reads "Đơn hàng #46 · Cửa kéo"."""
    uid = f"e{e['id']}"
    pay = e["entry_type"] == "payment"
    what = e.get("note") or ("Trả tiền" if pay else "Ghi nợ")
    if e.get("order_id") and f"#{e['order_id']}" not in what:
        what += f" · đơn #{e['order_id']}"
    if don:
        what += f" · {don}"
    if pay and e.get("method"):
        what += f" · {e['method']}"
    run = f'<small>còn {fmt_vnd(e["running"])}</small>' if running else ""
    return f"""
<details class="pay-row">
  <summary><span class="pay-l"><b>{fmt_date(e["entry_date"])}</b>{esc(what)}</span>
    <span class="pay-r"><b class="{"neg" if pay else "pos"}">{"−" if pay else "+"}{fmt_vnd(e["amount_vnd"])}</b>{run}</span>
    <span class="pay-edit">Sửa</span></summary>
  <form method="post" action="/cong-no/{c_id}/sua/{e["id"]}">
    <input type="hidden" name="next" value="{esc(next_url)}">
    <label for="tien-{uid}" class="mt-0">{"Số tiền trả" if pay else "Số tiền ghi nợ"}</label>{_money_input(uid, e["amount_vnd"])}
    <label for="ngay-{uid}">Ngày</label>
    <input id="ngay-{uid}" type="date" name="entry_date" required value="{esc(e["entry_date"])}">
    {f'<label>Hình thức</label>{_method_seg(e.get("method"))}' if pay else ""}
    <label for="note-{uid}">Nội dung</label>
    <input id="note-{uid}" name="note" value="{esc(e.get("note") or "")}">
    <button class="btn big mt-3">Lưu thay đổi</button>
  </form>
  <form method="post" action="/cong-no/{c_id}/xoa/{e["id"]}"
    onsubmit="return confirm('Xóa dòng này khỏi sổ nợ? Không thể hoàn tác.')">
    <input type="hidden" name="next" value="{esc(next_url)}">
    <button class="btn danger w-full">Xóa dòng này</button>
  </form>
</details>"""


def _tim_data(name: str, phone: str = "") -> str:
    """A card's tên (folded; a đơn's carries its #số too) and SĐT for the live Tìm (_TIM_JS)."""
    return f' data-n="{esc(strip_diacritics(name))}" data-p="{esc(phone or "")}"'


def _tim_form(action: str, q: str, placeholder: str, keep: dict) -> str:
    """The Tìm box of Công nợ and Sổ đơn hàng (_TIM_JS); ``keep``: the page's other
    filters, carried when the form is sent with JS off."""
    hidden = "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in keep.items() if v)
    return (f'<form class="search" method="get" action="{action}">'
            f'<input id="tim-q" name="q" value="{esc(q)}" placeholder="{placeholder}" autocomplete="off">'
            f'{hidden}<button>Tìm</button></form>')


# Live Tìm over a page's cards (Công nợ, Sổ đơn hàng), as on the Khách list: mirrors
# store.strip_diacritics, hides a group (its h2 / ngày header) once none of its cards
# match, opens a folded group that holds a match, and every total (#tim-tong, each
# group's .tong) adds up only the cards shown (data-v). Enter / Tìm only closes the
# keyboard; with JS off the form GETs ?q= and the route filters (app._tim).
_TIM_JS = """<script>
(function () {
  var input = document.getElementById('tim-q'), none = document.getElementById('tim-none');
  var cards = document.querySelectorAll('.card[data-n]');
  var tong = document.getElementById('tim-tong'), facts = document.getElementById('tim-facts');
  var factsAll = facts ? facts.textContent : '';
  if (!input) return;
  input.form.addEventListener('submit', function (e) { e.preventDefault(); input.blur(); });
  function fold(s) {
    return s.toLowerCase().replace(/đ/g, 'd').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
  }
  function vnd(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.') + 'đ'; }
  function filter() {
    var raw = input.value.trim(), q = fold(raw), d = raw.replace(/\\D/g, ''), shown = 0, all = 0;
    var so = raw.charAt(0) === '#';  // "#46" is đơn 46 itself, not every SĐT holding 46
    cards.forEach(function (c) {
      var n = c.dataset.n;
      var hit = !raw || (so ? n.slice(-q.length) === q && n.charAt(n.length - q.length - 1) === ' '
                            : n.indexOf(q) >= 0 || (d && c.dataset.p.indexOf(d) >= 0));
      c.hidden = !hit;
      if (hit) shown++;
    });
    document.querySelectorAll('.cards-grid').forEach(function (g) {
      var head = g.previousElementSibling, sum = 0, any = false;
      if (!g.querySelector('.card[data-n]')) return;
      g.querySelectorAll('.card[data-n]').forEach(function (c) {
        if (!c.hidden) { any = true; sum += +c.dataset.v || 0; }
      });
      all += sum;
      g.hidden = !any;
      var fold = g.closest('details');
      if (fold && raw && any) fold.open = true;
      if (head && (head.tagName === 'H2' || head.classList.contains('day-h'))) {
        head.hidden = !any;
        var t = head.querySelector('.tong');
        if (t) t.textContent = vnd(sum);
      }
    });
    if (tong) tong.textContent = vnd(all);
    if (facts) facts.textContent = raw ? shown + ' kết quả cho "' + raw + '"' : factsAll;
    none.hidden = shown > 0 || !cards.length;
  }
  input.addEventListener('input', filter);
  window.addEventListener('pageshow', filter);  // back from a khách keeps the typed text
})();
</script>"""


def debts_page(dealer_rows: list, customer_rows: list, loc: str, today: str,
               settlements: list = None, day: str = "", q: str = "") -> str:
    """Công nợ tab — who still owes, how much, who to chase first. ``loc``: 'tat-ca'
    (both), 'kh' (khách lẻ đơn still owing, from order_payments), 'dl' (đại lý sổ
    nợ) or 'da-thu' (Đã thu — the money that came in, grouped by day). Tìm first
    (Hughie, 05/12/2026: "give a search bar in công nợ"): typing a tên or SĐT
    narrows every tab's cards in place. The view's total leads; each card puts its
    amount on the right edge with how long it has waited, Zalo / Gọi to chase, and
    Thu tiền for all of it or part."""
    qs = f"&q={quote_plus(q)}" if q else ""
    tabs = (("tat-ca", "Tất cả"), ("kh", "Khách lẻ"), ("dl", "Đại lý"), ("da-thu", "Đã thu"))
    out = [_tim_form("/cong-no", q, "Tìm tên hoặc SĐT…", {"loc": loc, "ngay": day}),
           '<nav class="filters">' + "".join(
               f'<a class="{"on" if loc == k else ""}" href="/cong-no?loc={k}{qs}">{lbl}</a>'
               for k, lbl in tabs) + "</nav>"]
    tail = '<div class="empty" id="tim-none" hidden>Không tìm thấy ai.</div>' + _TIM_JS

    if loc == "da-thu":
        out.append(_settlements_block(settlements or [], day, today))
        return "".join(out) + tail

    next_url = f"/cong-no?loc={loc}"
    dealer_rows = dealer_rows if loc in ("tat-ca", "dl") else []
    customer_rows = customer_rows if loc in ("tat-ca", "kh") else []
    dl_total = sum(d["balance"] for d in dealer_rows)
    kh_total = sum(o["balance_vnd"] for o in customer_rows)
    dl_since = {d["id"]: d["last_payment"] or d["first_charge"] for d in dealer_rows}
    late = (sum(_days_since(s, today) >= 30 for s in dl_since.values())
            + sum(bool(o["install_date"]) and o["install_date"] <= today
                  and _days_since(o["install_date"], today) >= 30 for o in customer_rows))
    parts = (([f"{len(dealer_rows)} đại lý"] if dealer_rows else [])
             + ([f"{len(customer_rows)} đơn khách lẻ"] if customer_rows else [])
             + ([f"{late} khoản quá 30 ngày"] if late else [])) or ["Không ai còn nợ."]
    label = {"kh": "Khách lẻ còn nợ", "dl": "Đại lý còn nợ"}.get(loc, "Tổng còn nợ")
    out.append(f"""
<div class="card">
  <div class="money-head{"" if dl_total + kh_total else " ok"}"><span>{label}</span><b id="tim-tong">{fmt_vnd(dl_total + kh_total)}</b></div>
  <div class="sub" id="tim-facts">{" · ".join(parts)}</div>
</div>""")

    def _section(title: str, total: int, cards: list) -> None:
        # Tất cả shows a group only when someone in it owes; the section's own tab
        # says so when nobody does (the header card already reads 0đ).
        if loc == "tat-ca" and cards:
            out.append(f'<h2>{title} · <span class="tong">{fmt_vnd(total)}</span></h2>')
        if cards:
            out.append(f'<div class="cards-grid">{"".join(cards)}</div>')

    _section("Đại lý", dl_total, [f"""
<div class="card"{_tim_data(d["name"], d["phone"])} data-v="{d["balance"]}">
  <a href="/cong-no/{d["id"]}" class="card-top">
    <div class="card-main"><div class="name">{esc(d["name"])}</div>
      <div class="sub">{f"Trả lần cuối {fmt_date(d['last_payment'])}" if d["last_payment"] else "Chưa trả lần nào"}</div></div>
    <div class="card-money big"><b>{fmt_vnd(d["balance"])}</b>{_age_chip(dl_since[d["id"]], today)}</div>
  </a>
  {contact_buttons(d["phone"], d["zalo_phone"] or "", customer_id=d["id"], extra=_thu_open(_thu_tien_form(
      f'd{d["id"]}', f'/cong-no/{d["id"]}/them', f'/cong-no/{d["id"]}/thanh-toan-du', d["balance"],
      next_url, today, date_name="entry_date",
      hidden='<input type="hidden" name="entry_type" value="payment">')))}
</div>""" for d in dealer_rows])

    _section("Khách lẻ", kh_total, [f"""
<div class="card"{_tim_data(f"{o['customer_name']} #{o['id']}", o["phone"])} data-v="{o["balance_vnd"]}">
  <a href="/don-hang/{o["id"]}" class="card-top">
    <div class="card-main"><div class="name">{esc(o["customer_name"])}</div>
      <div class="sub">Đơn #{o["id"]} · {esc(_order_products_label(o) or "Sản phẩm")} · {_install_text(o)}</div>
      <div class="sub">Tổng {fmt_vnd(o["value_vnd"])}{f" · đã thu {fmt_vnd(o['paid_vnd'])}" if o.get("paid_vnd") else ""}</div></div>
    <div class="card-money big"><b>{fmt_vnd(o["balance_vnd"])}</b>{
        _age_chip(o["install_date"], today) if o["install_date"] and o["install_date"] <= today else ""}</div>
  </a>
  {contact_buttons(o["phone"], o["zalo_phone"] or "", customer_id=o["customer_id"], extra=_thu_open(_thu_tien_form(
      f'o{o["id"]}', f'/don-hang/{o["id"]}/thanh-toan', f'/don-hang/{o["id"]}/thu-du',
      o["balance_vnd"], next_url, today)))}
</div>""" for o in customer_rows])

    if not dealer_rows and not customer_rows and (q or loc != "tat-ca"):
        out.append('<div class="empty">Không tìm thấy ai.</div>' if q else
                   f'<div class="empty">Không có {"đại lý" if loc == "dl" else "khách lẻ"} nào còn nợ.</div>')
    return "".join(out) + tail


def _age_chip(since: str, today: str) -> str:
    """How long this money has waited — red from 30 ngày, the old card's red edge."""
    n = _days_since(since, today)
    return f'<span class="chip {"warn" if n >= 30 else "sent"}">{n} ngày</span>'


def _settlement_card(r: dict) -> str:
    """One Đã-thu row: a fully-paid KH đơn (links to the order) or a ĐL công nợ
    payment (links to that dealer's sổ nợ)."""
    if r["kind"] == "KH":
        link = f'/don-hang/{r["ref"]}'
        meth = f' · {esc(r["method"])}' if (r.get("method") or "").strip() else ""
        sub = f'Đơn #{r["ref"]} · đã thu đủ{meth}'
        chip = type_chip("KH")
    else:
        link = f'/cong-no/{r["ref"]}'
        meth = f' · {esc(r["method"])}' if (r.get("method") or "").strip() else ""
        note = f' · {esc(r["note"])}' if (r.get("note") or "").strip() else ""
        sp = PRODUCT_LABELS.get(r.get("product") or "", "")
        don = (f' đơn #{r["order_id"]}' + (f" · {sp.capitalize()}" if sp else "")) if r.get("order_id") else ""
        sub = f'Thanh toán{don}{meth}{note}'
        chip = type_chip("DL")
    return f"""
<div class="card"{_tim_data(r["name"])} data-v="{r["amount_vnd"]}">
  <a href="{link}">
    <div class="name">{esc(r["name"])} <span class="chip won">{fmt_vnd(r["amount_vnd"])}</span> {chip}</div>
    <div class="sub">{sub}</div>
  </a>
</div>"""


def _settlements_block(rows: list, day: str, today: str) -> str:
    """Đã thu tab: a date picker (blank = mọi ngày) over the settled-money record,
    grouped by ngày thu (newest first) with a per-day subtotal — mirrors how Đơn
    hàng groups by ngày chốt and how báo cáo totals tiền thu trong ngày."""
    picker = f"""
<form method="get" action="/cong-no" class="row mb-3">
  <input type="hidden" name="loc" value="da-thu">
  <input type="date" name="ngay" value="{esc(day)}" class="grow-2">
  <button class="btn done">Xem</button>
  {'<a class="btn done" href="/cong-no?loc=da-thu">Mọi ngày</a>' if day else ''}
</form>"""
    if not rows:
        empty = ('<div class="empty">Chưa thu khoản nào ngày này.</div>' if day
                 else '<div class="empty">Chưa có khoản đã thu nào.</div>')
        return picker + empty
    parts = [picker]
    for d, grp in groupby(rows, key=lambda r: r.get("pay_date") or ""):
        grp = list(grp)
        total = sum(r["amount_vnd"] for r in grp)
        parts.append(f'<div class="day-h">{_order_day_header(d, today)} — <span class="tong">{fmt_vnd(total)}</span></div>'
                     f'<div class="cards-grid">{"".join(_settlement_card(r) for r in grp)}</div>')
    return "".join(parts)


def _days_since(d: str, today: str) -> int:
    from datetime import datetime
    return (datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(d, "%Y-%m-%d")).days


def ledger_page(c: dict, entries: list, balance: int, today: str = "",
                orders: list | None = None) -> str:
    """Sổ nợ of one đại lý, in the order the work goes (Hughie, 05/12/2026: "only have
    đơn number, how to check which one have done and which not"): còn nợ first and
    biggest, with Zalo · Gọi · Thu tiền for the whole sổ; each đơn still owing, oldest
    first (the one to chase, and the one lump money clears first), with what it owes
    and its own Thu tiền — Đã thu đủ there pays that đơn alone; what the sổ holds that
    no đơn explains; đơn not in the sổ yet; the đơn đã thu đủ folded away; then every
    line newest first, naming its đơn's sản phẩm, "còn …" being what the sổ owed after
    it as on the paper sổ. ``orders``: the đại lý's đơn through store.with_dl_share."""
    me = f"/cong-no/{c['id']}"
    priced = [o for o in (orders or []) if (o.get("value_vnd") or 0) > 0]  # newest first
    owing = [o for o in reversed(priced) if o.get("in_so_no") and o["balance_vnd"] > 0]
    outside = [o for o in reversed(priced) if not o.get("in_so_no") and o["balance_vnd"] > 0]
    paid = [o for o in priced if o["balance_vnd"] <= 0]
    khong_don = balance - sum(o["balance_vnd"] for o in owing)
    last_pay = max((e["entry_date"] for e in entries if e["entry_type"] == "payment"
                    and not (e.get("note") or "").startswith(DIEU_CHINH_NOTES)), default="")
    facts = ([f"{len(owing)} đơn còn nợ" if owing else "Không đơn nào còn nợ"]
             + ([f"{len(outside)} đơn chưa ghi sổ"] if outside else [])
             + ([f"{len(paid)} đơn đã thu đủ"] if paid else [])
             + ([f"trả lần cuối {fmt_date(last_pay)}"] if last_pay else []))

    def top(o: dict, right: str, ink: bool, line: str = "") -> str:
        # The đơn's own page is one tap away: hạng mục, hóa đơn, its sổ nợ lines.
        return (f'<a href="/don-hang/{o["id"]}" class="card-top"><div class="card-main">'
                f'<div class="name">#{o["id"]} · {esc(_order_products_label(o) or "Sản phẩm")}</div>'
                f'<div class="sub">{_don_dates(o)}</div>{line}</div>'
                f'<div class="card-money{" ink" if ink else ""}">{right}</div></a>')

    def money(amount: int, tail: str) -> str:
        return f"<b>{fmt_vnd(amount)}</b>{tail}"

    def owing_card(o: dict) -> str:
        bal, tra = o["balance_vnd"], o["value_vnd"] - o["balance_vnd"]
        line = (f'<div class="sub">Tổng {fmt_vnd(o["value_vnd"])} · '
                + (f"đã trả {fmt_vnd(tra)}" if tra > 0 else "chưa trả") + "</div>")
        form = _thu_tien_form(
            f"o{o['id']}", f"{me}/them", f"/don-hang/{o['id']}/thu-du", bal, me, today,
            date_name="entry_date",
            hidden=('<input type="hidden" name="entry_type" value="payment">'
                    f'<input type="hidden" name="order_id" value="{o["id"]}">'),
            hint='<div class="sub mt-2">Trả dư thì trừ tiếp vào đơn cũ nhất còn nợ.</div>')
        return (f'<div class="card">{top(o, money(bal, "<small>còn nợ</small>"), False, line)}'
                f'<div class="row">{_thu_open(form)}</div></div>')

    chua_ghi = '<span class="chip chasing">Chưa ghi sổ</span>'
    da_thu = '<span class="chip won">Đã thu đủ</span>'

    out = []
    if owing or khong_don > 0:
        cards = [owing_card(o) for o in owing]
        if khong_don > 0:
            cards.append(
                '<div class="card"><div class="card-top"><div class="card-main">'
                '<div class="name">Ghi nợ không theo đơn</div>'
                '<div class="sub">Dòng ghi nợ không chọn đơn nào — xem ở Sổ nợ bên dưới.</div></div>'
                f'<div class="card-money"><b>{fmt_vnd(khong_don)}</b><small>còn nợ</small></div></div></div>')
        out.append(f'<h2>{f"Đơn còn nợ · {len(owing)}" if owing else "Còn nợ"}</h2>'
                   f'<div class="cards-grid">{"".join(cards)}</div>')
    if outside:
        out.append(
            f'<h2>Chưa ghi vào sổ nợ · {len(outside)} đơn</h2>'
            '<div class="sub mb-2">Đơn làm trước khi sổ nợ tự ghi. Đại lý còn nợ đơn nào thì bấm '
            'Ghi vào sổ nợ; đã trả rồi thì để nguyên.</div><div class="cards-grid">'
            + "".join(f'<div class="card">{top(o, money(o["value_vnd"], chua_ghi), True)}'
                      f'<div class="row">{_ghi_so_no_form(c["id"], o["id"], o["balance_vnd"], me)}</div></div>'
                      for o in outside) + "</div>")
    if paid:
        out.append(
            f'<details class="card mt-3"><summary>Đã thu đủ · {len(paid)} đơn</summary>'
            '<div class="cards-grid mt-2">'
            + "".join(f'<div class="card">{top(o, money(o["value_vnd"], da_thu), True)}</div>'
                      for o in paid) + "</div></details>")

    pay = _thu_tien_form(f"d{c['id']}", f"{me}/them", f"{me}/thanh-toan-du", balance, me, today,
                         date_name="entry_date", full_label="Trả hết sổ nợ",
                         hidden='<input type="hidden" name="entry_type" value="payment">',
                         hint='<div class="sub mt-2">Tiền ghi ở đây trừ đơn cũ nhất trước. '
                              'Trả riêng một đơn thì bấm Thu tiền ở đơn đó.</div>')
    labels = {o["id"]: _order_products_label(o) for o in (orders or [])}
    rows = "".join(_so_no_row(c["id"], e, me, don=labels.get(e["order_id"], ""))
                   for e in reversed(entries))
    return f"""
<div class="card">
  <div class="money-head{"" if balance > 0 else " ok"}"><span>{"Còn nợ" if balance >= 0 else "Trả dư"}</span><b>{fmt_vnd(abs(balance))}</b></div>
  <div class="sub">{esc(c["name"])}{f" · {esc(c['phone'])}" if c.get("phone") else ""}</div>
  <div class="sub">{" · ".join(facts)}</div>
  {contact_buttons(c["phone"], c.get("zalo_phone") or "", customer_id=c["id"], extra=_thu_open(pay), sdt=False)}
  <div class="row"><a class="btn done fit" href="/khach/{c["id"]}">Xem khách</a>{
      f'<a class="btn done" href="/khach/{c["id"]}/hoa-don">In phiếu tính tiền</a>' if orders else ""}</div>
</div>
{"".join(out)}
<h2>Sổ nợ · {len(entries)} dòng, mới nhất trên cùng</h2>
<div class="row"><a class="btn danger" href="{me}/them?loai=charge">+ Ghi nợ</a></div>
<div class="card">{rows or '<div class="empty">Chưa có ghi chép nào.</div>'}</div>"""


def debt_entry_form_page(c: dict, loai: str, today: str, order_id: str = "", tien: str = "") -> str:
    val = fmt_vnd(int(tien))[:-1] if tien.isdigit() else ""
    return f"""
<div class="card"><div class="name">{esc(c["name"])}</div></div>
<form method="post" action="/cong-no/{c["id"]}/them">
  {f'<input type="hidden" name="order_id" value="{esc(order_id)}">' if order_id else ""}
  <label>Loại</label>
  <div class="seg">
    <label><input type="radio" name="entry_type" value="charge" {"checked" if loai != "payment" else ""}><span>Ghi nợ</span></label>
    <label><input type="radio" name="entry_type" value="payment" {"checked" if loai == "payment" else ""}><span>Thanh toán</span></label>
  </div>
  <label>Số tiền (VND) *</label>
  <input name="amount_vnd" required inputmode="numeric" oninput="fmtMoney(this)" value="{esc(val)}">
  <label>Ngày</label>
  <input type="date" name="entry_date" value="{today}" required>
  <label>Nội dung</label>
  <input name="note" placeholder="VD: 5 bộ cửa cuốn / chuyển khoản">
  <button class="btn big mt-4">Lưu</button>
</form>"""


# ---------------------------------------------------------------- báo cáo

def _report_toggle(active: str) -> str:
    """Ngày / Tháng switch shared by both báo cáo modes."""
    return '<div class="row mb-3">' + "".join(
        f'<a class="btn {"call" if active == key else "done"}" href="/bao-cao?che_do={key}">{lbl}</a>'
        for key, lbl in (("ngay", "Theo ngày"), ("thang", "Theo tháng"))
    ) + "</div>"


def reports_page(r: dict) -> str:
    """Daily by default (end-of-day reconciliation); monthly when the toggle is
    set to Theo tháng."""
    return _daily_report_page(r) if r.get("mode") == "day" else _monthly_report_page(r)


def _daily_report_page(r: dict) -> str:
    day = r["day"]
    ty_le = f"{round(r['ty_le_chot'] * 100)}%" if r["ty_le_chot"] is not None else "—"

    thu_cards = "".join(
        f'<div class="stat-card"><div class="n">{fmt_vnd_short(x["total"])}</div>'
        f'<div class="lbl">{esc(x["method"])}</div></div>'
        for x in r["thu_theo_hinh_thuc"]
    ) or '<div class="empty">Chưa thu khoản nào trong ngày.</div>'

    kind_lbl = {"coc": "Cọc", "thanh_toan": "Thanh toán"}
    pay_rows = "".join(
        f'<tr><td>{esc(p["name"])}</td>'
        f'<td>{esc((p["method"] or "").strip() or "—")}</td>'
        f'<td>{kind_lbl.get(p["kind"], p["kind"])}</td>'
        f'<td class="run">{fmt_vnd(p["amount_vnd"])}</td></tr>'
        for p in r["thu_list"]
    )
    pay_block = (
        '<div class="card scroll-x"><table class="ledger">'
        '<tr><th>Khách</th><th>Hình thức</th><th>Loại</th><th style="text-align:right">Số tiền</th></tr>'
        f'{pay_rows}</table></div>'
        if r["thu_list"] else ""
    )

    stat_row = f"""
<div class="stat-row">
  <div class="stat-card"><div class="n">{r["gui"]}</div><div class="lbl">Báo giá đã gửi</div></div>
  <div class="stat-card"><div class="n">{r["chot"]}</div><div class="lbl">Đã chốt</div></div>
  <div class="stat-card"><div class="n">{r["mat"]}</div><div class="lbl">Đã mất</div></div>
  <div class="stat-card"><div class="n">{ty_le}</div><div class="lbl">Tỷ lệ chốt</div></div>
</div>
<div class="total">Giá trị chốt trong ngày: {fmt_vnd(r["gia_tri_chot"])}</div>"""

    sp_rows = "".join(
        f'<tr><td>{esc(PRODUCT_LABELS.get(x["product"], x["product"]))}</td><td>{fmt_vnd(x["total"])}</td></tr>'
        for x in r["doanh_thu_theo_sp"]
    )
    sp_block = (
        f'<h2>Doanh thu theo sản phẩm</h2><div class="card scroll-x">'
        f'<table class="ledger"><tr><th>Sản phẩm</th><th>Doanh thu</th></tr>{sp_rows}</table></div>'
        if r["doanh_thu_theo_sp"] else ""
    )

    return f"""
{_report_toggle("ngay")}
<form method="get" action="/bao-cao" class="row mb-3">
  <input type="hidden" name="che_do" value="ngay">
  <input type="date" name="ngay" value="{esc(day)}" class="grow-2">
  <button class="btn done">Xem</button>
</form>
<div class="card"><div class="name">Báo cáo ngày {fmt_date(day)}</div></div>
<h2>Tiền thu trong ngày — {fmt_vnd(r["thu_total"])}</h2>
<div class="stat-row">{thu_cards}</div>
{pay_block}
<h2>Hoạt động trong ngày</h2>
{stat_row}
{sp_block}"""


def _monthly_report_page(r: dict) -> str:
    month = r["month"]
    display_month = f"{month[5:7]}/{month[:4]}" if len(month) == 7 else esc(month)
    ty_le = f"{round(r['ty_le_chot'] * 100)}%" if r["ty_le_chot"] is not None else "—"
    avg_days = f"{r['avg_days_to_close']} ngày" if r["avg_days_to_close"] is not None else "—"

    stat_row = f"""
<div class="stat-row">
  <div class="stat-card"><div class="n">{r["gui"]}</div><div class="lbl">Báo giá đã gửi</div></div>
  <div class="stat-card"><div class="n">{r["chot"]}</div><div class="lbl">Đã chốt</div></div>
  <div class="stat-card"><div class="n">{r["mat"]}</div><div class="lbl">Đã mất</div></div>
  <div class="stat-card"><div class="n">{ty_le}</div><div class="lbl">Tỷ lệ chốt</div></div>
</div>
<div class="total">Tổng giá trị chốt: {fmt_vnd(r["gia_tri_chot"])} — Trung bình gửi→chốt: {avg_days}</div>"""

    ly_do_rows = "".join(
        f'<tr><td>{esc(LOST_REASON_LABELS.get(x["reason"], x["reason"]))}</td><td>{x["n"]}</td></tr>'
        for x in r["ly_do_mat"]
    )
    ly_do_block = (
        f'<h2>Lý do mất</h2><div class="card scroll-x">'
        f'<table class="ledger"><tr><th>Lý do</th><th>Số lượng</th></tr>{ly_do_rows}</table></div>'
        if r["ly_do_mat"] else
        '<h2>Lý do mất</h2><div class="empty">Không có báo giá mất trong tháng.</div>'
    )

    sp_rows = "".join(
        f'<tr><td>{esc(PRODUCT_LABELS.get(x["product"], x["product"]))}</td><td>{fmt_vnd(x["total"])}</td></tr>'
        for x in r["doanh_thu_theo_sp"]
    )
    sp_block = (
        f'<h2>Doanh thu theo sản phẩm</h2><div class="card scroll-x">'
        f'<table class="ledger"><tr><th>Sản phẩm</th><th>Doanh thu</th></tr>{sp_rows}</table></div>'
        if r["doanh_thu_theo_sp"] else
        '<h2>Doanh thu theo sản phẩm</h2><div class="empty">Chưa có đơn chốt trong tháng.</div>'
    )

    cong_no_block = f"""
<h2>Công nợ</h2>
<div class="stat-row">
  <div class="stat-card"><div class="n">{fmt_vnd_short(r["cong_no_total"])}</div><div class="lbl">Tổng dư nợ hiện tại</div></div>
  <div class="stat-card"><div class="n">{r["cong_no_qua_han"]}</div><div class="lbl">Đại lý quá 30 ngày chưa trả</div></div>
</div>"""

    cs_rows = "".join(
        f'<tr><td>{esc(_TOUCH_KIND_LABELS.get(x["kind"], x["kind"]))}</td><td>{x["n"]}</td></tr>'
        for x in r["cham_soc"]
    )
    cs_block = (
        f'<h2>Chăm sóc khách hàng</h2><div class="card scroll-x">'
        f'<table class="ledger"><tr><th>Loại</th><th>Số lượt</th></tr>{cs_rows}</table></div>'
        if r["cham_soc"] else
        '<h2>Chăm sóc khách hàng</h2><div class="empty">Chưa có lượt chăm sóc nào trong tháng.</div>'
    )

    return f"""
{_report_toggle("thang")}
<form method="get" action="/bao-cao" class="row mb-3">
  <input type="hidden" name="che_do" value="thang">
  <input type="month" name="thang" value="{esc(month)}" class="grow-2">
  <button class="btn done">Xem</button>
</form>
<div class="card"><div class="name">Báo cáo tháng {display_month}</div></div>
{stat_row}
{ly_do_block}
{sp_block}
{cong_no_block}
{cs_block}"""


# ---------------------------------------------------------------- Zalo OA admin

def _bot_card(health: dict | None, name: str, container: str, scan: str, qr: str, extra: str = "") -> str:
    """Status card for one zca-js bot container on /zalo."""
    if health is None:
        return ('<div class="card"><div class="sub"><span class="chip warn">Không kết nối được</span> '
                f'kiểm tra container {container}</div></div>')
    if health.get("awaitingQR"):
        return (f'<div class="card"><div class="sub">Đang chờ quét mã QR — {scan}</div>'
                f'<img src="{qr}" style="max-width:240px;display:block;margin-top:8px" /></div>')
    if health.get("loggedIn"):
        return f'<div class="card"><div class="sub"><span class="chip won">Đã kết nối</span> {name}</div>{extra}</div>'
    return f'<div class="card"><div class="sub"><span class="chip warn">Mất kết nối</span> {name}</div></div>'


def zalo_admin_page(connected: bool, configured: bool, unlinked: list,
                    bot_configured: bool = False, bot_health: dict = None,
                    split: bool = False, dm_health: dict = None) -> str:
    if not configured:
        status = '<div class="card"><div class="sub">Chưa có ZALO_APP_ID/ZALO_APP_SECRET trong .env</div></div>'
    elif connected:
        status = ('<div class="card"><div class="sub"><span class="chip won">Đã kết nối</span> Zalo OA</div>'
                  '<a class="btn done w-full mt-2" href="/zalo/oauth/start">'
                  'Kết nối lại</a></div>')
    else:
        status = ('<div class="card"><div class="sub">Chưa kết nối — bấm để đăng nhập Zalo và cấp quyền</div>'
                  '<a class="btn zalo w-full mt-2" href="/zalo/oauth/start">'
                  'Kết nối Zalo OA</a></div>')

    phu = "dùng tài khoản Zalo phụ để quét"
    if not bot_configured:
        bot_status = '<div class="card"><div class="sub">Chưa cấu hình BOT_URL/BOT_TOKEN trong .env</div></div>'
    else:
        # split = the group bot runs on Hiếu's own Zalo, the burner only messages strangers
        bot_status = _bot_card(bot_health, "Bot nhóm", "htp-crm-bot",
                               "dùng Zalo cá nhân của Hiếu để quét" if split else phu, "/zalo/bot/qr",
                               '<form method="post" action="/zalo/bot/gui" class="mt-2">'
                               '<button class="btn done w-full" type="submit">'
                               'Gửi bảng công việc vào nhóm</button></form>')
    bot_html = f"<h2>Bot nhóm</h2>{bot_status}"
    if bot_configured and split:
        bot_html += "<h2>Bot nhắn khách</h2>" + _bot_card(dm_health, "Bot nhắn khách", "htp-crm-bot-dm",
                                                          phu, "/zalo/bot/qr?acc=dm")

    if unlinked:
        rows = "".join(f"""
<div class="card">
  <div class="sub">{esc(e["event_name"])} — {fmt_date(e["received_at"])}</div>
  {f'<div class="sub">"{esc(e["text"])}"</div>' if e.get("text") else ""}
  <div class="sub" style="word-break:break-all">id: {esc(e["zalo_user_id"])}</div>
</div>""" for e in unlinked)
        unlinked_html = f"""<h2>Tin nhắn Zalo chưa gắn khách ({len(unlinked)})</h2>
<div class="card"><div class="sub">Vào trang khách hàng tương ứng → "Gắn Zalo" → dán id ở trên.</div></div>
{rows}"""
    else:
        unlinked_html = '<h2>Tin nhắn Zalo chưa gắn khách</h2><div class="empty">Chưa có tin nhắn nào.</div>'

    return f"{status}{bot_html}{unlinked_html}"


# ---------------------------------------------------------------- leads queue & copilot


def leads_page(leads: list[dict], now_utc=None, owner: str = "") -> str:
    """Queue of active stage='lead' records showing age badges and callback actions."""
    from datetime import datetime, timezone
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)

    uncalled_count = sum(1 for l in leads if not l.get("called_at"))
    overdue_count = 0
    cards = []

    for l in leads:
        lead_id = l["id"]
        name = esc(l.get("name") or "Khách mới")
        phone = l.get("phone") or ""
        district = esc(l.get("district") or "")
        note = esc(l.get("note") or "")
        owner_name = esc(owner or "—")  # LEAD_OWNER_NAME; the per-row lead_owner is never set
        ack_at = l.get("acknowledged_at")
        called_at = l.get("called_at")
        photo_id = l.get("latest_photo_event_id")

        # Age calculation
        rec_str = l.get("lead_received_at")
        mins = 0
        if rec_str:
            try:
                rec_dt = datetime.fromisoformat(rec_str)
                if rec_dt.tzinfo is None:
                    rec_dt = rec_dt.replace(tzinfo=timezone.utc)
                mins = max(0, int((now_utc - rec_dt).total_seconds() // 60))
            except Exception:
                mins = 0

        if not called_at and mins >= 5:
            overdue_count += 1

        if mins < 5:
            age_badge = f'<span class="badge" style="background:#e6f4ea; color:#137333; font-weight:700; padding:4px 10px; border-radius:12px;">⏱️ {mins}p trước (Trong hạn 5m)</span>'
        elif mins < 15:
            age_badge = f'<span class="badge" style="background:#fef7e0; color:#b06000; font-weight:700; padding:4px 10px; border-radius:12px;">⚠️ {mins}p trước (Quá 5m — Cần gọi!)</span>'
        else:
            age_badge = f'<span class="badge" style="background:#fce8e6; color:#c5221f; font-weight:800; padding:4px 10px; border-radius:12px; border:1px solid #c5221f;">🚨 {mins}p trước (LEO THANG TELEGRAM)</span>'

        ack_badge = (
            f'<span class="badge" style="background:#e8f0fe; color:#1a73e8; padding:3px 8px; border-radius:8px;">✓ Đã nhận: {owner_name}</span>'
            if ack_at else
            '<span class="badge" style="background:#f1f3f4; color:#5f6368; padding:3px 8px; border-radius:8px;">Chưa nhận</span>'
        )

        called_badge = (
            f'<span class="badge" style="background:#e6f4ea; color:#137333; padding:3px 8px; border-radius:8px;">✓ Đã liên hệ</span>'
            if called_at else
            '<span class="badge" style="background:#fce8e6; color:#c5221f; font-weight:700; padding:3px 8px; border-radius:8px;">Chưa liên hệ</span>'
        )

        photo_html = ""
        if photo_id:
            photo_html = f"""
<div class="mt-2">
  <a href="/api/leads/media/{photo_id}" target="_blank">
    <img src="/api/leads/media/{photo_id}" alt="Ảnh công trình" style="max-height:110px; border-radius:6px; border:1px solid #ddd; object-fit:cover;">
  </a>
</div>"""

        ack_btn = ""
        if not ack_at:
            ack_btn = f"""
<form method="post" action="/api/leads/{lead_id}/ack" style="display:inline;">
  <button type="submit" class="btn" style="background:#1a73e8; color:#fff; font-weight:600;">Nhận lead</button>
</form>"""

        called_btn = ""
        if not called_at:
            called_btn = f"""
<details style="display:inline-block; position:relative;">
  <summary class="btn done" style="cursor:pointer; display:inline-block; font-weight:600;">✓ Báo đã gọi</summary>
  <form method="post" action="/api/leads/{lead_id}/called" class="card" style="position:absolute; right:0; z-index:20; background:#fff; box-shadow:0 6px 18px rgba(0,0,0,0.2); width:280px; padding:12px;">
    <div style="font-weight:700; font-size:14px; margin-bottom:6px;">Kết quả cuộc gọi:</div>
    <select name="call_outcome" style="width:100%; margin-bottom:8px;">
      <option value="survey_booked">Đã chốt lịch khảo sát</option>
      <option value="quoted">Đã báo giá qua điện thoại</option>
      <option value="call_back_later">Khách hẹn gọi lại sau</option>
      <option value="no_answer">Không nghe máy / Bận</option>
      <option value="other">Khác</option>
    </select>
    <input name="note" placeholder="Ghi chú nhanh..." style="width:100%; margin-bottom:8px;">
    <button type="submit" class="btn done w-full">Lưu kết quả gọi</button>
  </form>
</details>"""

        cards.append(f"""
<div class="card" style="border-left:4px solid {'#137333' if called_at else ('#c5221f' if mins >= 15 else '#f2994a')};">
  <div class="row between" style="align-items:flex-start;">
    <div>
      <div class="name" style="font-size:18px;">{name}</div>
      <div class="sub" style="margin-top:2px;">
        {f'Khu vực: <strong>{district}</strong> · ' if district else ''}Người phụ trách: <strong>{owner_name}</strong>
      </div>
    </div>
    <div style="text-align:right;">{age_badge}</div>
  </div>

  <div class="row mt-2" style="gap:8px; align-items:center;">
    {ack_badge}
    {called_badge}
  </div>

  {f'<div class="sub mt-2" style="background:#f8f9fa; padding:10px; border-radius:6px; font-style:italic;">"{note}"</div>' if note else ''}
  {photo_html}

  <div class="row between mt-3" style="align-items:center; flex-wrap:wrap; gap:8px;">
    <div>
      {f'<a href="tel:{phone}" class="btn" style="background:#0f4c81; color:#fff; font-weight:700; font-size:15px; padding:8px 14px; text-decoration:none;">📞 Gọi {phone}</a>' if phone else ''}
    </div>
    <div class="row" style="gap:6px;">
      {ack_btn}
      {called_btn}
      <a href="/khach/{lead_id}" class="btn" style="background:#f1f3f4; color:#333; text-decoration:none;">Chi tiết &rarr;</a>
      <form method="post" action="/khach/{lead_id}/xoa" style="display:inline;"
        onsubmit="return confirm('Xóa lead này? Dùng cho số ảo, chọc phá, lừa đảo. Không hoàn tác được.')">
        <input type="hidden" name="next" value="/leads">
        <button type="submit" class="btn danger">Xóa</button>
      </form>
    </div>
  </div>
</div>""")

    cards_html = "".join(cards) if cards else '<div class="empty">Hiện không có lead nào đang mở.</div>'

    return f"""
<div class="stat-row">
  <div class="stat-card">
    <div class="n">{len(leads)}</div>
    <div class="lbl">Tổng lead đang mở</div>
  </div>
  <div class="stat-card">
    <div class="n" style="color:{'#c5221f' if uncalled_count > 0 else '#137333'}">{uncalled_count}</div>
    <div class="lbl">Chưa liên hệ</div>
  </div>
  <div class="stat-card">
    <div class="n" style="color:{'#c5221f' if overdue_count > 0 else '#137333'}">{overdue_count}</div>
    <div class="lbl">Quá hạn 5 phút</div>
  </div>
</div>
<div class="cards-grid mt-3">
  {cards_html}
</div>"""


def calibration_dashboard_page(stats: dict, recent_quotes: list[dict]) -> str:
    """Analytics dashboard comparing pricing.py table prices against Ba's actual charged prices."""
    total = stats.get("total", 0)
    within_5 = stats.get("within_5_pct_rate", 0.0)
    median_delta = stats.get("median_delta_pct_overall", 0.0)
    by_product = stats.get("by_product", {})
    streaks = stats.get("streaks", {})

    cuacuon_streak = streaks.get("quote_cuacuon", 0)
    cuakeo_streak = streaks.get("quote_cuakeo", 0)

    cuacuon_badge = (
        f'<span class="badge" style="background:#e6f4ea; color:#137333; font-weight:700;">{cuacuon_streak}/30 (Đủ điều kiện Auto-send)</span>'
        if cuacuon_streak >= 30 else
        f'<span class="badge" style="background:#fef7e0; color:#b06000;">{cuacuon_streak}/30 (Cần thêm {30 - cuacuon_streak} tin không sửa)</span>'
    )

    rows = []
    for q in recent_quotes:
        c_name = esc(q.get("customer_name") or "")
        ptype = esc(q.get("product_type") or "cuacuon")
        table_val = fmt_vnd(q.get("table_total_vnd"))
        actual_val = fmt_vnd(q.get("actual_quoted_vnd"))
        delta_val = fmt_vnd(q.get("price_delta_vnd"))
        delta_pct = q.get("price_delta_pct") or 0.0
        reason = esc(q.get("discount_reason") or "—")
        sign = "+" if delta_pct > 0 else ""
        date_str = fmt_date(q.get("sent_at") or q.get("created_at"))
        rows.append(f"""
<tr>
  <td style="padding:8px;"><strong>{c_name}</strong><br><span class="sub">{ptype}</span></td>
  <td style="padding:8px; text-align:right;">{table_val}</td>
  <td style="padding:8px; text-align:right; font-weight:700;">{actual_val}</td>
  <td style="padding:8px; text-align:right; color:{'#137333' if abs(delta_pct) <= 5 else '#c5221f'}; font-weight:600;">
    {sign}{delta_pct:.1f}%<br><span class="sub">{delta_val}</span>
  </td>
  <td style="padding:8px;">{reason}</td>
  <td style="padding:8px;" class="sub">{date_str}</td>
</tr>""")

    table_html = "".join(rows) if rows else '<tr><td colspan="6" class="empty" style="text-align:center; padding:16px;">Chưa có dữ liệu hiệu chuẩn nào.</td></tr>'

    return f"""
<div class="stat-row">
  <div class="stat-card">
    <div class="n">{total}</div>
    <div class="lbl">Báo giá đã hiệu chuẩn</div>
  </div>
  <div class="stat-card">
    <div class="n" style="color:{'#137333' if within_5 >= 70 else '#b06000'}">{within_5}%</div>
    <div class="lbl">Khớp trong ±5%</div>
  </div>
  <div class="stat-card">
    <div class="n">{median_delta:+.1f}%</div>
    <div class="lbl">Lệch trung vị (Median Delta)</div>
  </div>
</div>

<div class="card mt-3">
  <div style="font-weight:700; font-size:16px; margin-bottom:8px;">🚦 Cổng Kích Hoạt Tự Động Gửi (Auto-Send Gate)</div>
  <div class="sub mb-2">Quy tắc: Chỉ kích hoạt tự động gửi cho loại cửa có <strong>30 tin nhắn liên tiếp</strong> gửi đi mà không cần Ba sửa nội dung.</div>
  <div class="row between mt-2" style="padding:8px 12px; background:#f8f9fa; border-radius:6px;">
    <div><strong>Cửa cuốn (quote_cuacuon):</strong></div>
    <div>{cuacuon_badge}</div>
  </div>
  <div class="row between mt-2" style="padding:8px 12px; background:#f8f9fa; border-radius:6px;">
    <div><strong>Cửa kéo (quote_cuakeo):</strong></div>
    <div><span class="badge" style="background:#fef7e0; color:#b06000;">{cuakeo_streak}/30</span></div>
  </div>
</div>

<div class="card mt-3">
  <div style="font-weight:700; font-size:16px; margin-bottom:8px;">📊 Phân Tích Lệch Giá Theo Sản Phẩm</div>
  <div class="row mt-2" style="gap:16px;">
    <div class="grow" style="background:#f8f9fa; padding:10px; border-radius:6px;">
      <div class="sub">Cửa cuốn ({by_product.get('cuacuon', {}).get('count', 0)} đơn)</div>
      <div style="font-size:18px; font-weight:700;">{by_product.get('cuacuon', {}).get('median_delta_pct', 0.0):+.1f}%</div>
    </div>
    <div class="grow" style="background:#f8f9fa; padding:10px; border-radius:6px;">
      <div class="sub">Cửa kéo ({by_product.get('cuakeo', {}).get('count', 0)} đơn)</div>
      <div style="font-size:18px; font-weight:700;">{by_product.get('cuakeo', {}).get('median_delta_pct', 0.0):+.1f}%</div>
    </div>
  </div>
</div>

<h2 class="mt-4">Lịch sử hiệu chuẩn gần đây</h2>
<div class="card" style="overflow-x:auto;">
  <table style="width:100%; border-collapse:collapse; font-size:14px;">
    <thead>
      <tr style="border-bottom:2px solid #eee; text-align:left;">
        <th style="padding:8px;">Khách</th>
        <th style="padding:8px; text-align:right;">Bảng giá</th>
        <th style="padding:8px; text-align:right;">Ba chốt</th>
        <th style="padding:8px; text-align:right;">Lệch</th>
        <th style="padding:8px;">Lý do</th>
        <th style="padding:8px;">Ngày</th>
      </tr>
    </thead>
    <tbody>
      {table_html}
    </tbody>
  </table>
</div>"""

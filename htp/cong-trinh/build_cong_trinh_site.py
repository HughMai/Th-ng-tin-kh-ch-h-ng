# -*- coding: utf-8 -*-
"""Build the Công trình pages in the LIVE hungthanhphat.vn skin.

Unlike build_cong_trinh.py (a standalone light "Sổ giấy" microsite), this
generator matches the real hungthanhphat.vn design so the pages drop straight
into the existing site as its "Công Trình" destination:

  Fonts   Inter (body) + Playfair Display (cream serif headings)
  Colors  navy #0a2540 (brand) · darkest #06182c (footer) · #f9fafb sections
  Chrome  dark header + phone pill, dark multi-column footer, floating Zalo/call

Output (kept separate from the standalone build, in ./site/):
  site/cong-trinh.html        list of công trình (filterable)
  site/du-an-<id>.html        one detail page per công trình

Data/scan logic is reused from build_cong_trinh.py — only the skin differs.

    python build_cong_trinh_site.py
"""
import os, html
from build_cong_trinh import (
    collect, CAT_NAME, CAT_ORDER, cat_hash, describe, info_rows,
    card_html, BIZ, tel, zalo,
)

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
SITE_URL = "https://hungthanhphat.vn"

# links on the real site (so nav/footer resolve in preview AND after deploy)
NAV = {
    "home":    SITE_URL + "/",
    "gioi":    SITE_URL + "/#gioi-thieu",
    "sanpham": SITE_URL + "/#san-pham",
    "duan":    SITE_URL + "/#du-an",
    "lienhe":  SITE_URL + "/#lien-he",
}
PRODUCT_LINKS = [
    ("Cửa Cuốn Nhôm", "/cua-cuon-nhom-can-tho"),
    ("Cửa Nhôm Kính", "/cua-nhom-kinh-can-tho"),
    ("Cửa Kéo", "/cua-keo-can-tho"),
    ("Cửa Kéo Thép", "/cua-keo-thep-can-tho"),
    ("Lan Can Nhôm Kính", "/lan-can-nhom-kinh-can-tho"),
    ("Sửa Chữa Cửa Cuốn", "/sua-chua-cua-cuon-can-tho"),
]
# the "Sản Phẩm" hover dropdown (icon, label, path) — replicates mitadoor.com.vn
PRODUCT_MENU = [
    ("🚪", "Cửa cuốn", "/cua-cuon-nhom-can-tho"),
    ("🪟", "Cửa nhôm kính", "/cua-nhom-kinh-can-tho"),
    ("🚧", "Cửa kéo", "/cua-keo-can-tho"),
    ("🛡️", "Cửa kéo thép", "/cua-keo-thep-can-tho"),
    ("🧱", "Lan can & cầu thang kính", "/lan-can-nhom-kinh-can-tho"),
    ("🏭", "Cửa cuốn nhà xưởng", "/cua-cuon-nha-xuong-can-tho"),
    ("🔧", "Sửa chữa cửa cuốn", "/sua-chua-cua-cuon-can-tho"),
]

def product_menu_html():
    e = html.escape
    return "\n".join(
        '<a class="dd-item" href="' + SITE_URL + h + '" role="menuitem">'
        '<span class="di">' + ic + '</span>' + e(lbl) + "</a>"
        for ic, lbl, h in PRODUCT_MENU
    )

# ---- site-skinned pieces reused from the imported card_html markup -----------
def gallery_html(it):
    e = html.escape
    return "\n".join(
        '<button class="shot" type="button"><img loading="lazy" decoding="async" '
        'src="' + e("../" + it["rel"] + "/" + f) + '" alt="' + e(it["title"]) + '"></button>'
        for f in it["imgs"]
    )

def _fill(doc, extra):
    B = BIZ
    base = {
        "{{FULL}}": B["full"], "{{TAGLINE}}": "Bảo vệ ngôi nhà bạn",
        "{{PHONE_MAIN}}": B["phone_main"], "{{PHONE_ALT}}": B["phone_alt"],
        "{{TEL_MAIN}}": tel(B["phone_main"]), "{{TEL_ALT}}": tel(B["phone_alt"]),
        "{{ZALO}}": zalo(B["phone_main"]), "{{ADDRESS}}": B["address"],
        "{{BAOGIA}}": B["baogia_url"], "{{COVERAGE}}": B["coverage"],
        "{{EMAIL}}": "hungthanhphat6688@gmail.com",
        "{{HOME}}": NAV["home"], "{{GIOI}}": NAV["gioi"], "{{SANPHAM}}": NAV["sanpham"],
        "{{DUAN}}": NAV["duan"], "{{LIENHE}}": NAV["lienhe"], "{{SITE_URL}}": SITE_URL,
        "{{FOOT_PRODUCTS}}": "\n".join(
            '<a href="' + SITE_URL + h + '">' + html.escape(n) + "</a>" for n, h in PRODUCT_LINKS),
        "{{PRODUCT_MENU}}": product_menu_html(),
    }
    base.update(extra)
    for k, v in base.items():
        doc = doc.replace(k, v)
    return doc

# ---- detail page -------------------------------------------------------------
def build_detail(it, all_items):
    e = html.escape
    same = [x for x in all_items if x["cat"] == it["cat"] and x["id"] != it["id"]]
    rest = [x for x in all_items if x["cat"] != it["cat"]]
    related = (same + rest)[:6]
    related_cards = "\n".join(
        card_html(x, href_prefix="du-an-", img_prefix="../") for x in related)

    sub = []
    if it["loc"]:
        sub.append('<span>📍 ' + e(it["loc"]) + "</span>")
    if it["date"]:
        sub.append('<span>🗓 ' + e(it["date"]) + "</span>")
    sub.append('<span>🖼 ' + str(len(it["imgs"])) + " ảnh thực tế</span>")

    doc = _fill(DETAIL_TEMPLATE, {
        "{{TITLE}}": e(it["title"]),
        "{{CAT_NAME}}": e(CAT_NAME[it["cat"]]),
        "{{CAT_HASH}}": cat_hash(it["cat"]),
        "{{COVER}}": e("../" + it["rel"] + "/" + it["cover"]),
        "{{SUB}}": "".join(sub),
        "{{DESC}}": e(describe(it)),
        "{{INFO_ROWS}}": info_rows(it),
        "{{GALLERY}}": gallery_html(it),
        "{{RELATED}}": related_cards,
        "{{LB_TITLE}}": e(it["title"]),
    })
    open(os.path.join(SITE, "du-an-" + it["id"] + ".html"), "w", encoding="utf-8").write(doc)

# ---- list page ---------------------------------------------------------------
def build_list(items):
    counts = {k: 0 for k in CAT_ORDER}
    for it in items:
        counts[it["cat"]] += 1
    total = len(items)
    photos = sum(len(it["imgs"]) for it in items)

    items = sorted(items, key=lambda it: (CAT_ORDER.index(it["cat"]), it["id"]))
    cards = "\n".join(card_html(it, href_prefix="du-an-", img_prefix="../") for it in items)

    pills = ['<button class="pill on" data-filter="all">Tất cả <b>' + str(total) + "</b></button>"]
    for k in CAT_ORDER:
        if counts[k]:
            pills.append('<button class="pill" data-filter="' + k + '">'
                         + html.escape(CAT_NAME[k]) + " <b>" + str(counts[k]) + "</b></button>")

    doc = _fill(LIST_TEMPLATE, {
        "{{TOTAL}}": str(total), "{{PHOTOS}}": str(photos),
        "{{PILLS}}": "\n".join(pills), "{{CARDS}}": cards,
    })
    open(os.path.join(SITE, "cong-trinh.html"), "w", encoding="utf-8").write(doc)
    return total, photos, counts

def build():
    items = collect()
    os.makedirs(SITE, exist_ok=True)
    total, photos, counts = build_list(items)
    for it in items:
        build_detail(it, items)
    print("wrote site/cong-trinh.html")
    print(f"wrote {len(items)} detail pages -> site/du-an-*.html")
    print(f"  {total} công trình · {photos} ảnh")
    for k in CAT_ORDER:
        if counts[k]:
            print(f"    {CAT_NAME[k]:30} {counts[k]}")

# ==============================================================================
# CSS — hungthanhphat.vn design tokens
# ==============================================================================
CSS = r"""
:root{
  --font:'Inter',system-ui,'Segoe UI',Roboto,sans-serif;
  --serif:'Playfair Display',Georgia,serif;
  --navy:#0a2540; --navy-deep:#06182c; --navy-soft:#0f2f52;
  --cream:#f3ead6; --ink:#0a2342; --muted:#475569; --faint:#64748b;
  --paper:#f9fafb; --paper2:#f1f5f9; --surface:#fff; --line:#e1e7ef;
  --green:#10b981; --zalo:#0068ff;
  --r:10px; --r-lg:14px; --r-pill:999px; --shadow:0 1px 3px rgba(10,37,64,.08);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:var(--font);background:var(--surface);color:var(--ink);
 line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%}
:focus-visible{outline:2px solid var(--navy);outline-offset:2px}
.serif{font-family:var(--serif)}

/* header */
.site-head{position:sticky;top:0;z-index:30;background:var(--navy);color:#fff;
 border-bottom:1px solid rgba(255,255,255,.08)}
.head-in{max-width:1160px;margin:0 auto;display:flex;align-items:center;gap:18px;
 padding:12px 18px;min-height:62px}
.logo{display:flex;align-items:center;gap:11px}
.logo-mark{width:38px;height:38px;border-radius:9px;background:#fff;color:var(--navy);
 font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center;letter-spacing:-.02em}
.logo-txt{font-weight:700;font-size:16px;line-height:1.1}
.logo-txt small{display:block;font-weight:400;font-size:10.5px;letter-spacing:.16em;
 text-transform:uppercase;color:rgba(255,255,255,.6)}
.head-nav{display:none;align-items:center;gap:2px;margin-left:auto}
.head-nav > a,.nav-link{display:inline-flex;align-items:center;gap:6px;padding:10px 13px;border-radius:8px;
 font-family:var(--font);font-size:14.5px;font-weight:500;color:rgba(255,255,255,.8);
 background:none;border:0;cursor:pointer;white-space:nowrap}
.head-nav > a:hover,.nav-link:hover{color:#fff;background:rgba(255,255,255,.09)}
.head-nav > a.on{color:#fff;position:relative}
.head-nav > a.on::after{content:"";position:absolute;left:13px;right:13px;bottom:4px;height:2px;
 background:var(--green);border-radius:2px}
.caret{font-size:10px;opacity:.85}
/* Sản Phẩm hover dropdown (mitadoor pattern) */
.nav-item{position:relative}
.dd{display:none;position:absolute;left:0;top:calc(100% + 9px);min-width:256px;background:#fff;
 border:1px solid var(--line);border-top:3px solid var(--green);border-radius:12px;
 box-shadow:0 16px 36px rgba(6,24,44,.24);padding:8px;z-index:40}
.dd::before{content:"";position:absolute;left:0;right:0;top:-9px;height:9px}
.has-dd:hover .dd,.has-dd:focus-within .dd,.has-dd.open .dd{display:block}
.has-dd.open .caret,.has-dd:hover .caret{transform:rotate(180deg)}
.dd-item{display:flex;align-items:center;gap:11px;padding:10px 12px;border-radius:8px;
 color:var(--ink);font-size:14.5px;font-weight:500;white-space:nowrap}
.dd-item:hover{background:var(--paper2);color:var(--navy)}
.dd-item .di{width:28px;height:28px;border-radius:8px;background:var(--paper2);flex:0 0 auto;
 display:flex;align-items:center;justify-content:center;font-size:15px}
.head-phone{display:none;align-items:center;gap:7px;margin-left:14px;font-weight:600;font-size:14.5px;
 background:rgba(255,255,255,.1);padding:9px 15px;border-radius:var(--r-pill)}
.burger{display:inline-flex;align-items:center;justify-content:center;margin-left:auto;
 width:44px;height:44px;border-radius:9px;background:rgba(255,255,255,.1);border:0;color:#fff;
 font-size:20px;cursor:pointer}
@media(min-width:860px){.head-nav{display:flex}.head-phone{display:inline-flex}.burger{display:none}}
/* mobile: hamburger reveals the bar as a stacked panel */
@media(max-width:859px){
  .head-nav.open{display:flex;flex-direction:column;align-items:stretch;position:absolute;
   left:0;right:0;top:100%;background:var(--navy);border-top:1px solid rgba(255,255,255,.1);
   padding:8px 12px 14px;gap:2px;box-shadow:0 16px 32px rgba(6,24,44,.42);z-index:40}
  .head-nav.open > a,.head-nav.open .nav-link{width:100%;justify-content:flex-start;padding:13px 12px}
  .head-nav.open .nav-item{width:100%}
  .head-nav.open .dd{position:static;box-shadow:none;border:0;border-radius:8px;
   background:rgba(255,255,255,.05);margin:2px 0 6px;padding:5px;min-width:0}
  .head-nav.open .dd::before{display:none}
  .head-nav.open .dd-item{color:#fff}
  .head-nav.open .dd-item:hover{background:rgba(255,255,255,.08)}
  .head-nav.open .dd-item .di{background:rgba(255,255,255,.12)}
}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;
 min-height:48px;padding:0 22px;border-radius:var(--r);font-weight:600;font-size:15.5px;
 border:1px solid transparent;cursor:pointer;font-family:var(--font)}
.btn.solid{background:var(--navy);color:#fff}
.btn.light{background:#fff;color:var(--navy)}
.btn.ghost{background:rgba(255,255,255,.1);color:#fff;border-color:rgba(255,255,255,.22)}
.btn.outline{background:#fff;color:var(--navy);border-color:var(--line)}

/* section shell */
.sec{max-width:1160px;margin:0 auto;padding:0 18px}
.eyebrow{font-size:12px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--green)}
.sec-title{font-family:var(--serif);font-weight:800;font-size:clamp(24px,4vw,36px);
 line-height:1.15;margin:8px 0 0;color:var(--ink)}

/* cards + grid (list + related share) */
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.card{border:1px solid var(--line);border-radius:var(--r-lg);overflow:hidden;background:var(--surface);
 box-shadow:var(--shadow);display:flex;flex-direction:column;text-align:left;color:inherit;
 transition:transform .14s,box-shadow .14s,border-color .14s}
.card:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(10,37,64,.13);border-color:#cfdbe8}
.thumb{position:relative;aspect-ratio:4/3;background:var(--paper2)}
.thumb img{width:100%;height:100%;object-fit:cover}
.chip{position:absolute;left:9px;top:9px;background:rgba(10,37,64,.92);color:#fff;
 font-size:11.5px;font-weight:600;padding:3px 10px;border-radius:var(--r-pill)}
.count{position:absolute;right:9px;bottom:9px;background:rgba(6,24,44,.78);color:#fff;
 font-size:11.5px;font-weight:600;padding:3px 9px;border-radius:var(--r-pill)}
.cbody{padding:13px 15px 15px}
.ctitle{font-weight:600;font-size:15.5px;line-height:1.32;color:var(--ink)}
.cmeta{margin-top:5px;font-size:13px;color:var(--faint)}
.cmeta .date{font-variant-numeric:tabular-nums}

/* footer */
.site-foot{background:var(--navy-deep);color:rgba(255,255,255,.72);
 padding:44px 18px 0;font-size:14.5px;margin-top:8px}
.foot-grid{max-width:1160px;margin:0 auto;display:grid;gap:30px;
 grid-template-columns:1fr;padding-bottom:30px}
@media(min-width:760px){.foot-grid{grid-template-columns:1.4fr 1fr 1fr}}
.foot-brand .fb-name{display:flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:17px;margin-bottom:12px}
.foot-brand p{margin:0;max-width:42ch;line-height:1.7}
.foot h4{color:#fff;font-size:13px;letter-spacing:.12em;text-transform:uppercase;margin:0 0 14px;font-weight:600}
.foot ul{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.foot a:hover{color:#fff}
.foot .green{color:var(--green);font-weight:600}
.foot-bottom{border-top:1px solid rgba(255,255,255,.1)}
.foot-bottom .in{max-width:1160px;margin:0 auto;padding:16px 0;display:flex;flex-wrap:wrap;gap:8px 16px;
 justify-content:space-between;font-size:13px;color:rgba(255,255,255,.55)}
.foot-bottom .plinks{display:flex;flex-wrap:wrap;gap:6px 14px}

/* floating contact widget (matches live site) */
.fab{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:35;
 display:flex;flex-direction:column;gap:10px}
.fab a{width:52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;
 color:#fff;font-size:22px;box-shadow:0 6px 18px rgba(6,24,44,.3)}
.fab a.z{background:var(--zalo)}
.fab a.c{background:var(--green)}

/* lightbox */
.lb{position:fixed;inset:0;z-index:60;background:rgba(6,24,44,.95);display:none;flex-direction:column}
.lb.open{display:flex}
.lb-top{display:flex;align-items:center;justify-content:space-between;padding:14px 16px;color:#fff}
.lb-title{font-weight:600;font-size:16px;padding-right:12px}
.lb-x{background:none;border:0;color:#fff;font-size:30px;line-height:1;cursor:pointer;padding:0 6px}
.lb-stage{flex:1;position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden}
.lb-stage img{max-width:100%;max-height:100%;object-fit:contain}
.lb-nav{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.14);
 border:0;color:#fff;font-size:30px;width:52px;height:52px;border-radius:50%;cursor:pointer}
.lb-prev{left:12px}.lb-next{right:12px}
.lb-foot{padding:14px 16px calc(18px + env(safe-area-inset-bottom,0px));display:flex;gap:10px;justify-content:center}
.lb-count{color:rgba(255,255,255,.7);font-size:13px;font-variant-numeric:tabular-nums;align-self:center}
.lb-foot .btn{min-height:46px}

/* ---- list page ---- */
.hero{background:radial-gradient(120% 130% at 80% -10%,var(--navy-soft),var(--navy) 55%,var(--navy-deep));
 color:#fff;padding:46px 0 40px}
.hero .eyebrow{color:var(--green)}
.hero h1{font-family:var(--serif);font-weight:800;font-size:clamp(30px,6vw,52px);line-height:1.08;
 margin:12px 0 14px;color:#fff}
.hero .lead{color:rgba(255,255,255,.8);font-size:16.5px;max-width:60ch;margin:0}
.stats{display:flex;gap:30px;margin:22px 0 24px;flex-wrap:wrap}
.stat b{font-family:var(--serif);font-size:32px;color:var(--cream);font-weight:800;display:block;line-height:1}
.stat span{font-size:12.5px;color:rgba(255,255,255,.6);text-transform:uppercase;letter-spacing:.08em}
.hero-cta{display:flex;gap:12px;flex-wrap:wrap}
.filters{position:sticky;top:62px;z-index:20;background:rgba(255,255,255,.96);
 backdrop-filter:blur(6px);border-bottom:1px solid var(--line);padding:12px 0}
.filters .in{max-width:1160px;margin:0 auto;padding:0 18px;display:flex;gap:9px;overflow-x:auto;scrollbar-width:none}
.filters .in::-webkit-scrollbar{display:none}
.pill{flex:0 0 auto;min-height:40px;padding:0 16px;border-radius:var(--r-pill);
 border:1px solid var(--line);background:#fff;color:var(--muted);
 font-family:var(--font);font-size:14px;font-weight:500;white-space:nowrap;cursor:pointer}
.pill b{font-weight:700;margin-left:4px;opacity:.65}
.pill.on{background:var(--navy);color:#fff;border-color:var(--navy)}
.list-wrap{padding:26px 0 44px}

/* ---- detail page ---- */
.crumb{max-width:1160px;margin:0 auto;padding:13px 18px;font-size:13px;color:var(--faint);
 display:flex;flex-wrap:wrap;gap:7px;align-items:center}
.crumb a{color:var(--navy);font-weight:500}
.crumb a:hover{text-decoration:underline}
.crumb .sep{opacity:.45}
.crumb .cur{color:var(--muted)}
.dhero{position:relative;min-height:clamp(240px,42vw,380px);display:flex;align-items:flex-end;
 background:var(--navy-deep);overflow:hidden}
.dhero .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.42}
.dhero .grad{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,24,44,.15),rgba(6,24,44,.9))}
.dhero .in{position:relative;max-width:1160px;margin:0 auto;width:100%;padding:26px 18px 30px;color:#fff}
.dhero .eyebrow{color:var(--green)}
.dhero h1{font-family:var(--serif);font-weight:800;color:#fff;margin:8px 0 12px;
 font-size:clamp(24px,5vw,40px);line-height:1.12}
.dhero .sub{color:rgba(255,255,255,.9);font-size:14.5px;display:flex;flex-wrap:wrap;gap:16px}
.dhero .sub span{display:inline-flex;align-items:center;gap:6px}
.detail{max-width:1160px;margin:0 auto;padding:28px 18px 16px;display:grid;gap:28px;grid-template-columns:1fr}
@media(min-width:920px){.detail{grid-template-columns:1fr 320px;align-items:start}}
.maincol{min-width:0}
.desc{font-size:16.5px;color:var(--muted);line-height:1.7;margin:0 0 24px}
.sub-h{font-size:12px;text-transform:uppercase;letter-spacing:.12em;font-weight:700;color:var(--green);margin:0 0 14px}
.gallery{display:grid;gap:9px;grid-template-columns:repeat(auto-fill,minmax(155px,1fr))}
.shot{padding:0;border:1px solid var(--line);border-radius:11px;overflow:hidden;cursor:pointer;
 background:var(--paper2);aspect-ratio:4/3}
.shot img{width:100%;height:100%;object-fit:cover;transition:transform .25s}
.shot:hover img{transform:scale(1.06)}
.side{display:grid;gap:18px}
@media(min-width:920px){.side{position:sticky;top:82px}}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);padding:18px 20px;box-shadow:var(--shadow)}
.panel h3{margin:0 0 12px;font-size:16px;font-family:var(--serif);font-weight:700;color:var(--ink)}
.info-row{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line);font-size:14px}
.info-row:last-child{border-bottom:0}
.info-row .k{color:var(--faint)}
.info-row .v{color:var(--ink);font-weight:600;text-align:right}
.cta-panel{background:var(--navy);color:#fff;border-color:var(--navy)}
.cta-panel h3{color:#fff}
.cta-panel p{margin:0 0 4px;font-size:13.5px;color:rgba(255,255,255,.82)}
.cta-panel .btn{width:100%;margin-top:9px}
.related{max-width:1160px;margin:0 auto;padding:16px 18px 48px}
.related .sub-h{margin-bottom:16px}
.backlink{display:inline-block;margin:0 0 6px;color:var(--navy);font-weight:600;font-size:14.5px}
.backlink:hover{text-decoration:underline}
"""

# ==============================================================================
# Shared chrome fragments
# ==============================================================================
HEAD = r"""<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
<style>__CSS__</style>"""

HEADER = r"""<header class="site-head">
  <div class="head-in">
    <a class="logo" href="{{HOME}}">
      <span class="logo-mark">HTP</span>
      <span class="logo-txt">Hưng Thành Phát<small>{{TAGLINE}} · Door</small></span>
    </a>
    <button class="burger" id="htpBurger" aria-label="Menu" aria-expanded="false">☰</button>
    <nav class="head-nav" id="htpNav">
      <a href="{{HOME}}">Trang Chủ</a>
      <a href="{{GIOI}}">Giới Thiệu</a>
      <div class="nav-item has-dd" id="htpSp">
        <button type="button" class="nav-link dd-toggle" aria-haspopup="true" aria-expanded="false">
          Sản Phẩm <span class="caret">▾</span></button>
        <div class="dd" role="menu">
{{PRODUCT_MENU}}
        </div>
      </div>
      <a class="on" href="{{CT_HREF}}">Công Trình</a>
      <a href="{{LIENHE}}">Liên Hệ</a>
    </nav>
    <a class="head-phone" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
  </div>
</header>
<script>
(function(){
  var burger=document.getElementById('htpBurger'),nav=document.getElementById('htpNav'),
      sp=document.getElementById('htpSp'),tog=sp&&sp.querySelector('.dd-toggle');
  if(burger)burger.addEventListener('click',function(){
    var o=nav.classList.toggle('open');burger.setAttribute('aria-expanded',o);});
  if(tog)tog.addEventListener('click',function(e){
    e.preventDefault();var o=sp.classList.toggle('open');tog.setAttribute('aria-expanded',o);});
  document.addEventListener('click',function(e){
    if(sp&&!sp.contains(e.target))sp.classList.remove('open');
    if(nav&&burger&&!nav.contains(e.target)&&!burger.contains(e.target)){
      nav.classList.remove('open');burger.setAttribute('aria-expanded','false');}
  });
})();
</script>"""

FOOTER = r"""<footer class="site-foot foot">
  <div class="foot-grid">
    <div class="foot-brand">
      <div class="fb-name"><span class="logo-mark">HTP</span> Hưng Thành Phát Door</div>
      <p>Đơn vị tiên phong trong lĩnh vực cung cấp và lắp đặt cửa cuốn, cửa nhôm kính, cửa kéo
         cao cấp — đồng hành cùng khách hàng từ năm 2005.</p>
    </div>
    <div>
      <h4>Liên kết nhanh</h4>
      <ul>
        <li><a href="{{HOME}}">Trang Chủ</a></li>
        <li><a href="{{GIOI}}">Giới Thiệu</a></li>
        <li><a href="{{SANPHAM}}">Sản Phẩm</a></li>
        <li><a href="{{CT_HREF}}">Công Trình</a></li>
        <li><a href="{{LIENHE}}">Liên Hệ</a></li>
      </ul>
    </div>
    <div>
      <h4>Thông tin liên hệ</h4>
      <ul>
        <li>Hotline: <a href="{{TEL_MAIN}}">{{PHONE_MAIN}}</a> · <a href="{{TEL_ALT}}">{{PHONE_ALT}}</a></li>
        <li>Email: <a href="mailto:{{EMAIL}}">{{EMAIL}}</a></li>
        <li>{{ADDRESS}}</li>
        <li><a class="green" href="{{DUAN}}">Xem bản đồ showroom →</a></li>
      </ul>
    </div>
  </div>
  <div class="foot-bottom"><div class="in">
    <div class="plinks">{{FOOT_PRODUCTS}}</div>
    <div>© 2026 Hưng Thành Phát Door</div>
  </div></div>
</footer>"""

FAB = r"""<div class="fab">
  <a class="z" href="{{ZALO}}" aria-label="Nhắn Zalo">💬</a>
  <a class="c" href="{{TEL_MAIN}}" aria-label="Gọi {{PHONE_MAIN}}">📞</a>
</div>"""

# ==============================================================================
# LIST PAGE
# ==============================================================================
LIST_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Công Trình Tiêu Biểu | Hưng Thành Phát Door</title>
<meta name="description" content="{{TOTAL}} công trình cửa cuốn, cửa kéo, cửa nhôm kính, lan can kính do Hưng Thành Phát thi công tại {{COVERAGE}}. Gọi {{PHONE_MAIN}} để được báo giá.">
<meta property="og:title" content="Công Trình Tiêu Biểu — Hưng Thành Phát Door">
<meta property="og:description" content="{{TOTAL}} công trình thực tế tại {{COVERAGE}}.">
<meta property="og:type" content="website">
__HEAD__
</head>
<body>
__HEADER__

<section class="hero"><div class="sec">
  <div class="eyebrow">Hoạt động &amp; Dự án</div>
  <h1>Công trình tiêu biểu</h1>
  <p class="lead">Hơn {{TOTAL}} công trình cửa cuốn, cửa kéo, cửa nhôm kính, lan can &amp; cầu thang kính
     do đội ngũ Hưng Thành Phát thi công thực tế tại {{COVERAGE}}. Bấm vào từng công trình để xem chi tiết.</p>
  <div class="stats">
    <div class="stat"><b>{{TOTAL}}</b><span>công trình</span></div>
    <div class="stat"><b>{{PHOTOS}}</b><span>hình thực tế</span></div>
    <div class="stat"><b>15+</b><span>năm kinh nghiệm</span></div>
  </div>
  <div class="hero-cta">
    <a class="btn light" href="{{TEL_MAIN}}">📞 Gọi {{PHONE_MAIN}}</a>
    <a class="btn ghost" href="{{BAOGIA}}">Nhận báo giá miễn phí</a>
  </div>
</div></section>

<nav class="filters"><div class="in" id="pills">
{{PILLS}}
</div></nav>

<main class="sec list-wrap">
  <div class="grid" id="grid">
{{CARDS}}
  </div>
</main>

__FOOTER__
__FAB__

<script>
(function(){
  var pills=document.getElementById('pills');
  var cards=[].slice.call(document.querySelectorAll('.card'));
  function applyFilter(f,scroll){
    var pill=pills.querySelector('.pill[data-filter="'+f+'"]'); if(!pill)return;
    pills.querySelectorAll('.pill').forEach(function(p){p.classList.remove('on');});
    pill.classList.add('on');
    cards.forEach(function(c){c.style.display=(f==='all'||c.getAttribute('data-cat')===f)?'':'none';});
    if(scroll)window.scrollTo({top:0,behavior:'smooth'});
  }
  pills.addEventListener('click',function(e){var b=e.target.closest('.pill');if(!b)return;
    applyFilter(b.getAttribute('data-filter'),true);});
  function fromHash(){var h=(location.hash||'').replace('#','').replace(/-/g,'_');if(h)applyFilter(h,false);}
  fromHash();window.addEventListener('hashchange',fromHash);
})();
</script>
</body>
</html>
"""

# ==============================================================================
# DETAIL PAGE
# ==============================================================================
DETAIL_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}} — Công trình | Hưng Thành Phát Door</title>
<meta name="description" content="{{DESC}}">
<meta property="og:title" content="{{TITLE}} — Hưng Thành Phát Door">
<meta property="og:description" content="Công trình {{CAT_NAME}} do Hưng Thành Phát thi công thực tế. Gọi {{PHONE_MAIN}} để được báo giá.">
<meta property="og:type" content="article">
<meta property="og:image" content="{{COVER}}">
__HEAD__
</head>
<body>
__HEADER__

<nav class="crumb">
  <a href="{{HOME}}">Trang chủ</a><span class="sep">›</span>
  <a href="cong-trinh.html">Công trình</a><span class="sep">›</span>
  <a href="cong-trinh.html#{{CAT_HASH}}">{{CAT_NAME}}</a><span class="sep">›</span>
  <span class="cur">{{TITLE}}</span>
</nav>

<section class="dhero">
  <img class="bg" src="{{COVER}}" alt="{{TITLE}}" decoding="async">
  <div class="grad"></div>
  <div class="in">
    <div class="eyebrow">{{CAT_NAME}}</div>
    <h1>{{TITLE}}</h1>
    <div class="sub">{{SUB}}</div>
  </div>
</section>

<main class="detail">
  <div class="maincol">
    <p class="desc">{{DESC}}</p>
    <div class="sub-h">Hình thực tế tại công trình</div>
    <div class="gallery" id="gallery">
{{GALLERY}}
    </div>
  </div>
  <aside class="side">
    <div class="panel">
      <h3>Thông tin công trình</h3>
{{INFO_ROWS}}
    </div>
    <div class="panel cta-panel">
      <h3>Cần công trình tương tự?</h3>
      <p>Nhận tư vấn &amp; báo giá miễn phí cho công trình của bạn.</p>
      <a class="btn light" href="{{TEL_MAIN}}">📞 Gọi {{PHONE_MAIN}}</a>
      <a class="btn ghost" href="{{BAOGIA}}">📝 Nhận báo giá</a>
    </div>
  </aside>
</main>

<section class="related">
  <a class="backlink" href="cong-trinh.html">← Xem tất cả công trình</a>
  <div class="sub-h">Công trình liên quan</div>
  <div class="grid">
{{RELATED}}
  </div>
</section>

__FOOTER__
__FAB__

<div class="lb" id="lb" aria-hidden="true">
  <div class="lb-top">
    <div class="lb-title">{{LB_TITLE}}</div>
    <button class="lb-x" id="lbX" aria-label="Đóng">×</button>
  </div>
  <div class="lb-stage">
    <button class="lb-nav lb-prev" id="lbPrev" aria-label="Trước">‹</button>
    <img id="lbImg" alt="">
    <button class="lb-nav lb-next" id="lbNext" aria-label="Sau">›</button>
  </div>
  <div class="lb-foot">
    <span class="lb-count" id="lbCount"></span>
    <a class="btn light" href="{{TEL_MAIN}}">📞 Gọi báo giá</a>
    <a class="btn ghost" href="{{BAOGIA}}">Nhận báo giá</a>
  </div>
</div>

<script>
(function(){
  var shots=[].slice.call(document.querySelectorAll('#gallery .shot img'));
  var gal=shots.map(function(im){return im.getAttribute('src');});
  var lb=document.getElementById('lb'),img=document.getElementById('lbImg'),count=document.getElementById('lbCount');
  var idx=0;
  function show(){img.src=gal[idx];count.textContent=(idx+1)+' / '+gal.length;}
  function open(i){idx=i;show();lb.classList.add('open');lb.setAttribute('aria-hidden','false');document.body.style.overflow='hidden';}
  function close(){lb.classList.remove('open');lb.setAttribute('aria-hidden','true');document.body.style.overflow='';img.src='';}
  function step(d){idx=(idx+d+gal.length)%gal.length;show();}
  shots.forEach(function(im,i){im.parentNode.addEventListener('click',function(){open(i);});});
  document.getElementById('lbX').addEventListener('click',close);
  document.getElementById('lbPrev').addEventListener('click',function(){step(-1);});
  document.getElementById('lbNext').addEventListener('click',function(){step(1);});
  lb.addEventListener('click',function(e){if(e.target===lb)close();});
  document.addEventListener('keydown',function(e){if(!lb.classList.contains('open'))return;
    if(e.key==='Escape')close();else if(e.key==='ArrowLeft')step(-1);else if(e.key==='ArrowRight')step(1);});
  var x0=null;
  lb.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});
  lb.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;
    if(Math.abs(dx)>40)step(dx<0?1:-1);x0=null;});
})();
</script>
</body>
</html>
"""

# ---- assemble templates (inject shared chrome + CSS) -------------------------
def _compose(t):
    t = t.replace("__HEAD__", HEAD).replace("__HEADER__", HEADER)
    t = t.replace("__FOOTER__", FOOTER).replace("__FAB__", FAB)
    t = t.replace("__CSS__", CSS)
    t = t.replace("{{CT_HREF}}", "cong-trinh.html")
    return t

LIST_TEMPLATE = _compose(LIST_TEMPLATE)
DETAIL_TEMPLATE = _compose(DETAIL_TEMPLATE)

if __name__ == "__main__":
    build()

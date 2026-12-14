# -*- coding: utf-8 -*-
"""Build the public Công trình (portfolio) section for Hưng Thành Phát.

Mirrors Mitadoor's "Công Trình Tiêu Biểu" pattern:
  - cong-trinh.html        -> filterable grid; each card links to a detail page
  - du-an/<id>.html        -> one detail page per công trình (real URL = good SEO)
                              breadcrumb + cover hero + info panel + photo gallery
                              + conversion sidebar + "Công trình liên quan" grid

Run it again any time you add/rename a project folder or fix a _label.txt:

    python build_cong_trinh.py

It scans:
  projects/nkXX-* , projects/pXX-*   (each folder = 1 công trình, has _label.txt)
  project-01-* , project-02-*        (older HaiDoor merges, no label)

Design DNA from product/htp-crm/DESIGN.md (the "Sổ giấy" system):
  Be Vietnam Pro · marine blue #0f4c81 · warm paper #f4f3f1 · warm near-black ink.

Conversion spine (click -> call -> booking):
  tel: links, Zalo link, and the real CRM lead form at crm.hungthanhphat.vn/yeu-cau.
"""
import os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
DETAIL_DIR = os.path.join(HERE, "du-an")

# ---- business facts (mirror product/htp-crm COMPANY defaults) ----------------
BIZ = {
    "name": "HƯNG THÀNH PHÁT",
    "full": "HƯNG THÀNH PHÁT DOOR",
    "tagline": "Cửa Cuốn · Cửa Kéo · Cửa Nhôm Kính",
    "phone_main": "0974 387 181",  # Hughie, every online customer (7/12/2026)
    "phone_alt": "0963 021 639",  # Dad
    "address": "235 – 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ",
    "baogia_url": "https://crm.hungthanhphat.vn/yeu-cau",
    "coverage": "Cần Thơ · Sóc Trăng · Vĩnh Long",
}
def tel(p): return "tel:+84" + re.sub(r"\D", "", p).lstrip("0")
def zalo(p): return "https://zalo.me/" + re.sub(r"\D", "", p)

# ---- category taxonomy -------------------------------------------------------
CATS = [
    ("lan_can",   "Lan can & cầu thang kính", ["lan can", "cầu thang", "thang kính"]),
    ("cong_vach", "Cổng, vách & phòng tắm",   ["cổng", "vách", "phòng tắm", "cửa lưới", "veranda", "võng"]),
    ("cua_cuon",  "Cửa cuốn",                 ["cửa cuốn", "cuốn", "cc-"]),
    ("cua_keo",   "Cửa kéo",                  ["cửa kéo", "kéo"]),
    ("nhom_kinh", "Cửa nhôm kính",            ["nhôm", "kính", "shopfront", "shophouse",
                                               "biệt thự", "cửa đi", "cửa sổ", "toà nhà",
                                               "tòa nhà", "mặt kính", "nội thất", "hoa văn"]),
    ("nha_xuong", "Nhà xưởng & công trình lớn", ["xưởng", "khung thép", "garage", "carport"]),
]
CAT_NAME = {k: n for k, n, _ in CATS}
CAT_NAME["khac"] = "Khác"
CAT_ORDER = [k for k, _, _ in CATS] + ["khac"]

def classify(text):
    t = text.lower()
    for key, _, kws in CATS:
        if any(k in t for k in kws):
            return key
    return "khac"

def cat_hash(cat):  # 'cua_cuon' -> 'cua-cuon' so cong-trinh.html#cua-cuon auto-filters
    return cat.replace("_", "-")

DATE_RE = re.compile(r"\((\d{1,2}/\d{1,2}/\d{4}|\d{1,2}/\d{4})\)")

def parse_label(raw, folder):
    """Return (title, location, date). Label shapes seen in the wild:
       'Desc — Location (DD/MM/YYYY)'  |  'Desc (lẻ)'  |  'Desc'"""
    raw = raw.strip().split("\n")[0].strip() if raw else folder
    date = ""
    m = DATE_RE.search(raw)
    if m:
        date = m.group(1)
        raw = DATE_RE.sub("", raw).strip()
    raw = raw.replace("(lẻ)", "").strip(" —-·")
    location = ""
    if "—" in raw:
        left, right = raw.split("—", 1)
        title, location = left.strip(), right.strip()
    else:
        title = raw
    return title or folder, location, date

def images(folder):
    photos = sorted(f for f in os.listdir(folder)
                    if f.lower().endswith((".jpg", ".jpeg", ".png"))
                    and os.path.isfile(os.path.join(folder, f)))
    selection = os.path.join(folder, "_anh-dang.txt")
    if not photos or not os.path.isfile(selection):
        return photos
    with open(selection, encoding="utf-8-sig") as source:
        selected = [line.strip() for line in source if line.strip()]
    if not selected or len(set(selected)) != len(selected):
        raise ValueError(f"{selection}: list each selected photo once, in posting order")
    for name in selected:
        if name not in photos:
            raise ValueError(f"{selection}: photo not found in this project: {name}")
    return selected

# ---- scan --------------------------------------------------------------------
def collect():
    items = []
    pdir = os.path.join(HERE, "projects")
    if os.path.isdir(pdir):
        for d in sorted(os.listdir(pdir)):
            fp = os.path.join(pdir, d)
            if not os.path.isdir(fp):
                continue
            imgs = images(fp)
            if not imgs:
                continue
            lbl_path = os.path.join(fp, "_label.txt")
            raw = open(lbl_path, encoding="utf-8").read() if os.path.exists(lbl_path) else d
            title, loc, date = parse_label(raw, d)
            # Page keeper's approved write-up (the post's ## Website section) replaces the template.
            writeup = ""
            wp = os.path.join(fp, "_bai-viet.md")
            if os.path.exists(wp):
                body = open(wp, encoding="utf-8").read().strip()
                if body.lower().startswith("title:"):
                    first, _, body = body.partition("\n")
                    title = first.split(":", 1)[1].strip() or title
                writeup = body.strip()
            items.append({
                "id": d, "cat": classify(raw),
                "title": title, "loc": loc, "date": date,
                "rel": "projects/" + d, "cover": imgs[0], "imgs": imgs, "writeup": writeup,
            })
    for d in sorted(os.listdir(HERE)):
        fp = os.path.join(HERE, d)
        if os.path.isdir(fp) and d.startswith("project-"):
            imgs = images(fp)
            if not imgs:
                continue
            lbl_path = os.path.join(fp, "_label.txt")
            raw = open(lbl_path, encoding="utf-8").read() if os.path.exists(lbl_path) else ""
            title, loc, date = parse_label(raw or d.replace("-", " "), d)
            items.append({
                "id": d, "cat": classify(raw or d.replace("-", " ")),
                "title": title if raw else title.title(), "loc": loc, "date": date,
                "rel": d, "cover": imgs[0], "imgs": imgs,
            })
    return items

# ---- honest, templated per-project description (no fabricated facts) ----------
def describe(it):
    if it.get("writeup"):
        return it["writeup"]  # paragraphs split by blank lines; the site renders each as a <p>
    cat = CAT_NAME[it["cat"]].lower()
    lead = "Công trình " + cat + " do Hưng Thành Phát thi công"
    if it["loc"]:
        lead += " tại " + it["loc"]
    lead += "."
    parts = [lead]
    if it["date"]:
        parts.append("Thời gian hoàn thành: " + it["date"] + ".")
    parts.append("Toàn bộ hình bên dưới được chụp thực tế tại công trình, không phải ảnh mẫu.")
    parts.append("Sản phẩm dùng vật tư chính hãng, lắp đặt và bảo hành tận nơi. "
                 "Gọi " + BIZ["phone_main"] + " để được tư vấn và báo giá cho công trình của bạn.")
    return " ".join(parts)

# ---- shared card (used on the list page and in "Công trình liên quan") -------
def card_html(it, href_prefix="", img_prefix=""):
    e = html.escape
    href = href_prefix + it["id"] + ".html"
    cover = img_prefix + it["rel"] + "/" + it["cover"]
    badge = ('<span class="count">' + str(len(it["imgs"])) + " ảnh</span>") if len(it["imgs"]) > 1 else ""
    meta = []
    if it["loc"]:
        meta.append('<span class="loc">' + e(it["loc"]) + "</span>")
    if it["date"]:
        meta.append('<span class="date">' + e(it["date"]) + "</span>")
    return (
        '<a class="card" data-cat="' + it["cat"] + '" href="' + e(href) + '">'
        '<div class="thumb"><img loading="lazy" decoding="async" '
        'src="' + e(cover) + '" alt="' + e(it["title"]) + '">'
        '<span class="chip">' + e(CAT_NAME[it["cat"]]) + "</span>" + badge + "</div>"
        '<div class="cbody"><div class="ctitle">' + e(it["title"]) + "</div>"
        + ('<div class="cmeta">' + " · ".join(meta) + "</div>" if meta else "")
        + "</div></a>"
    )

# ---- detail page (one per công trình) ----------------------------------------
def info_rows(it):
    e = html.escape
    rows = [("Loại cửa / hạng mục", CAT_NAME[it["cat"]])]
    if it["loc"]:
        rows.append(("Địa điểm", it["loc"]))
    if it["date"]:
        rows.append(("Thời gian", it["date"]))
    rows.append(("Số hình thực tế", str(len(it["imgs"])) + " ảnh"))
    rows.append(("Đơn vị thi công", "Hưng Thành Phát"))
    return "\n".join(
        '<div class="info-row"><span class="k">' + e(k) + '</span>'
        '<span class="v">' + e(v) + "</span></div>" for k, v in rows)

def gallery_html(it):
    e = html.escape
    shots = []
    for f in it["imgs"]:
        src = "../" + it["rel"] + "/" + f
        shots.append('<button class="shot" type="button"><img loading="lazy" decoding="async" '
                     'src="' + e(src) + '" alt="' + e(it["title"]) + '"></button>')
    return "\n".join(shots)

def build_detail(it, all_items):
    e = html.escape
    B = BIZ
    cover = "../" + it["rel"] + "/" + it["cover"]

    # related: same category first, then fill from anything else, up to 6
    same = [x for x in all_items if x["cat"] == it["cat"] and x["id"] != it["id"]]
    rest = [x for x in all_items if x["cat"] != it["cat"]]
    related = (same + rest)[:6]
    related_cards = "\n".join(card_html(x, href_prefix="", img_prefix="../") for x in related)

    sub = []
    if it["loc"]:
        sub.append('<span>📍 ' + e(it["loc"]) + "</span>")
    if it["date"]:
        sub.append('<span>🗓 ' + e(it["date"]) + "</span>")
    sub.append('<span>🖼 ' + str(len(it["imgs"])) + " ảnh thực tế</span>")

    doc = DETAIL_TEMPLATE
    repl = {
        "{{NAME}}": B["name"], "{{FULL}}": B["full"], "{{TAGLINE}}": B["tagline"],
        "{{PHONE_MAIN}}": B["phone_main"], "{{PHONE_ALT}}": B["phone_alt"],
        "{{TEL_MAIN}}": tel(B["phone_main"]), "{{TEL_ALT}}": tel(B["phone_alt"]),
        "{{ZALO}}": zalo(B["phone_main"]), "{{ADDRESS}}": B["address"],
        "{{BAOGIA}}": B["baogia_url"], "{{COVERAGE}}": B["coverage"],
        "{{TITLE}}": e(it["title"]),
        "{{CAT_NAME}}": e(CAT_NAME[it["cat"]]),
        "{{CAT_HASH}}": cat_hash(it["cat"]),
        "{{COVER}}": e(cover),
        "{{SUB}}": "".join(sub),
        "{{DESC}}": e(describe(it)),
        "{{INFO_ROWS}}": info_rows(it),
        "{{GALLERY}}": gallery_html(it),
        "{{RELATED}}": related_cards,
        "{{LB_TITLE}}": e(it["title"]),
    }
    for k, v in repl.items():
        doc = doc.replace(k, v)
    out = os.path.join(DETAIL_DIR, it["id"] + ".html")
    open(out, "w", encoding="utf-8").write(doc)

# ---- list page (cong-trinh.html) ---------------------------------------------
def build_list(items):
    counts = {k: 0 for k in CAT_ORDER}
    for it in items:
        counts[it["cat"]] += 1
    total = len(items)
    photos = sum(len(it["imgs"]) for it in items)

    items = sorted(items, key=lambda it: (CAT_ORDER.index(it["cat"]), it["id"]))
    cards = "\n".join(card_html(it, href_prefix="du-an/", img_prefix="") for it in items)

    pills = ['<button class="pill on" data-filter="all">Tất cả '
             '<b>' + str(total) + "</b></button>"]
    for k in CAT_ORDER:
        if counts[k]:
            pills.append('<button class="pill" data-filter="' + k + '">'
                         + html.escape(CAT_NAME[k]) + " <b>" + str(counts[k]) + "</b></button>")
    pills_html = "\n".join(pills)

    B = BIZ
    doc = LIST_TEMPLATE
    doc = doc.replace("{{NAME}}", B["name"]).replace("{{FULL}}", B["full"])
    doc = doc.replace("{{TAGLINE}}", B["tagline"])
    doc = doc.replace("{{PHONE_MAIN}}", B["phone_main"]).replace("{{PHONE_ALT}}", B["phone_alt"])
    doc = doc.replace("{{TEL_MAIN}}", tel(B["phone_main"])).replace("{{TEL_ALT}}", tel(B["phone_alt"]))
    doc = doc.replace("{{ZALO}}", zalo(B["phone_main"]))
    doc = doc.replace("{{ADDRESS}}", B["address"]).replace("{{BAOGIA}}", B["baogia_url"])
    doc = doc.replace("{{COVERAGE}}", B["coverage"])
    doc = doc.replace("{{TOTAL}}", str(total)).replace("{{PHOTOS}}", str(photos))
    doc = doc.replace("{{PILLS}}", pills_html).replace("{{CARDS}}", cards)

    open(os.path.join(HERE, "cong-trinh.html"), "w", encoding="utf-8").write(doc)
    return total, photos, counts

# ---- orchestrate -------------------------------------------------------------
def build():
    items = collect()
    os.makedirs(DETAIL_DIR, exist_ok=True)
    total, photos, counts = build_list(items)
    for it in items:
        build_detail(it, items)
    print("wrote cong-trinh.html")
    print(f"wrote {len(items)} detail pages -> du-an/")
    print(f"  {total} công trình · {photos} ảnh")
    for k in CAT_ORDER:
        if counts[k]:
            print(f"    {CAT_NAME[k]:30} {counts[k]}")

# ==============================================================================
# Shared CSS — split so both pages pull the common system, each adds its own.
# ==============================================================================
CSS_COMMON = r"""
:root{
  --font:'Be Vietnam Pro',system-ui,'Segoe UI',Roboto,sans-serif;
  --ink:#292524; --ink-muted:#57534e; --ink-faint:#6f6a64;
  --brand:#0f4c81; --brand-deep:#0c3d68; --brand-soft:#eef3f8;
  --zalo:#0068ff; --call:#146c34;
  --paper:#f4f3f1; --surface:#fff; --line:#e6e4e0; --line-strong:#d3d0cb;
  --r-md:10px; --r-lg:14px; --r-pill:999px; --shadow:0 1px 3px rgba(41,37,36,.09);
  --bar-h:64px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:var(--font);background:var(--paper);color:var(--ink);
 line-height:1.5;-webkit-font-smoothing:antialiased;
 padding-bottom:calc(var(--bar-h) + env(safe-area-inset-bottom,0px))}
@media(min-width:760px){body{padding-bottom:0}}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%}
:focus-visible{outline:2px solid var(--brand);outline-offset:2px}

/* header */
.top{position:sticky;top:0;z-index:20;background:var(--brand);color:#fff;
 display:flex;align-items:center;justify-content:space-between;
 padding:0 16px;min-height:54px}
.top .brand{font-weight:700;letter-spacing:.02em;font-size:17px}
.top .brand small{display:block;font-weight:400;font-size:11px;opacity:.75;letter-spacing:.04em}
.top nav{display:none;gap:18px;align-items:center}
.top nav a{font-size:14.5px;color:rgba(255,255,255,.82);font-weight:500}
.top nav a.act{color:#fff}
.top .tphone{display:none;font-weight:600;font-size:15px;color:#fff}
@media(min-width:760px){.top nav{display:flex}.top .tphone{display:inline-flex;align-items:center;gap:6px}}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;
 min-height:50px;padding:0 22px;border-radius:var(--r-md);font-weight:600;font-size:16px;
 border:1px solid transparent;cursor:pointer;font-family:var(--font)}
.btn.call{background:var(--call);color:#fff}
.btn.quote{background:var(--brand);color:#fff}
.btn.ghost{background:var(--surface);color:var(--brand);border-color:var(--line-strong)}

/* cards + grid (list page and related grid share this) */
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}
.card{padding:0;border:1px solid var(--line);border-radius:var(--r-lg);overflow:hidden;
 background:var(--surface);box-shadow:var(--shadow);cursor:pointer;text-align:left;
 font-family:var(--font);color:inherit;display:flex;flex-direction:column;transition:transform .12s,box-shadow .12s}
.card:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(41,37,36,.12)}
.thumb{position:relative;aspect-ratio:4/3;background:#eceae7}
.thumb img{width:100%;height:100%;object-fit:cover}
.chip{position:absolute;left:8px;top:8px;background:rgba(15,76,129,.92);color:#fff;
 font-size:11.5px;font-weight:600;padding:3px 9px;border-radius:var(--r-pill)}
.count{position:absolute;right:8px;bottom:8px;background:rgba(41,37,36,.72);color:#fff;
 font-size:11.5px;font-weight:600;padding:3px 8px;border-radius:var(--r-pill)}
.cbody{padding:11px 13px 13px}
.ctitle{font-weight:600;font-size:15px;line-height:1.3}
.cmeta{margin-top:4px;font-size:13px;color:var(--ink-faint)}
.cmeta .date{font-variant-numeric:tabular-nums}

/* sticky mobile action bar */
.actionbar{position:fixed;left:0;right:0;bottom:0;z-index:25;display:flex;
 background:var(--surface);border-top:1px solid var(--line-strong);
 padding-bottom:env(safe-area-inset-bottom,0px)}
.actionbar a{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;
 gap:2px;min-height:var(--bar-h);font-size:12.5px;font-weight:600;color:var(--ink-muted)}
.actionbar a .ic{font-size:20px;line-height:1}
.actionbar a.call{color:var(--call)}
.actionbar a.zalo{color:var(--zalo)}
.actionbar a.quote{color:#fff;background:var(--brand)}
@media(min-width:760px){.actionbar{display:none}}

/* footer */
footer{background:var(--brand-deep);color:rgba(255,255,255,.85);padding:28px 16px 40px}
footer .in{max-width:1040px;margin:0 auto;display:grid;gap:6px;font-size:14.5px}
footer .fname{font-size:17px;font-weight:700;color:#fff}
footer a{color:#fff;font-weight:600}

/* lightbox */
.lb{position:fixed;inset:0;z-index:40;background:rgba(20,18,17,.94);display:none;flex-direction:column}
.lb.open{display:flex}
.lb-top{display:flex;align-items:center;justify-content:space-between;padding:14px 16px;color:#fff}
.lb-title{font-weight:600;font-size:16px;padding-right:12px}
.lb-x{background:none;border:0;color:#fff;font-size:30px;line-height:1;cursor:pointer;padding:0 6px}
.lb-stage{flex:1;position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden}
.lb-stage img{max-width:100%;max-height:100%;object-fit:contain}
.lb-nav{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.14);
 border:0;color:#fff;font-size:30px;width:52px;height:52px;border-radius:50%;cursor:pointer}
.lb-prev{left:12px}.lb-next{right:12px}
.lb-foot{padding:14px 16px calc(18px + env(safe-area-inset-bottom,0px));
 display:flex;gap:10px;justify-content:center;align-items:center}
.lb-count{color:rgba(255,255,255,.7);font-size:13px;font-variant-numeric:tabular-nums;align-self:center}
.lb-foot .btn{min-height:48px}
"""

CSS_LIST = r"""
.hero{background:linear-gradient(180deg,var(--brand-soft),var(--paper));
 padding:34px 16px 26px;border-bottom:1px solid var(--line)}
.hero .in{max-width:1040px;margin:0 auto}
.eyebrow{font-size:12.5px;text-transform:uppercase;letter-spacing:.14em;font-weight:600;color:var(--brand)}
h1{font-size:clamp(26px,6vw,40px);line-height:1.12;letter-spacing:-.02em;margin:8px 0 10px}
.lead{color:var(--ink-muted);font-size:16.5px;max-width:60ch;margin:0}
.stats{display:flex;gap:22px;margin:16px 0 20px;flex-wrap:wrap}
.stat b{font-size:24px;color:var(--brand);font-weight:700;display:block;line-height:1}
.stat span{font-size:12.5px;color:var(--ink-faint);text-transform:uppercase;letter-spacing:.06em}
.cta{display:flex;gap:10px;flex-wrap:wrap}

.filters{position:sticky;top:54px;z-index:15;background:var(--paper);
 border-bottom:1px solid var(--line);padding:11px 16px}
.filters .in{max-width:1040px;margin:0 auto;display:flex;gap:8px;overflow-x:auto;
 -webkit-overflow-scrolling:touch;scrollbar-width:none}
.filters .in::-webkit-scrollbar{display:none}
.pill{flex:0 0 auto;min-height:40px;padding:0 15px;border-radius:var(--r-pill);
 border:1px solid var(--line-strong);background:var(--surface);color:var(--ink-muted);
 font-family:var(--font);font-size:14.5px;font-weight:500;white-space:nowrap;cursor:pointer}
.pill b{font-weight:700;margin-left:3px;opacity:.7}
.pill.on{background:var(--brand);color:#fff;border-color:var(--brand)}
.pill.on b{opacity:.85}

.wrap{max-width:1040px;margin:0 auto;padding:20px 16px 40px}
"""

CSS_DETAIL = r"""
/* breadcrumb */
.crumb{max-width:1040px;margin:0 auto;padding:11px 16px;font-size:13px;color:var(--ink-faint);
 display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.crumb a{color:var(--brand);font-weight:500}
.crumb .sep{opacity:.5}
.crumb .cur{color:var(--ink-muted)}

/* cover hero */
.dhero{position:relative;min-height:clamp(220px,40vw,340px);display:flex;align-items:flex-end;
 background:var(--brand-deep);overflow:hidden}
.dhero .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.5}
.dhero .grad{position:absolute;inset:0;
 background:linear-gradient(180deg,rgba(12,61,104,.1),rgba(12,61,104,.88))}
.dhero .in{position:relative;max-width:1040px;margin:0 auto;width:100%;padding:22px 16px 24px;color:#fff}
.dhero .eyebrow{font-size:12.5px;text-transform:uppercase;letter-spacing:.12em;font-weight:600;color:#bcd3ea}
.dhero h1{color:#fff;margin:6px 0 10px;font-size:clamp(22px,5vw,34px);line-height:1.15;letter-spacing:-.01em}
.dhero .sub{color:rgba(255,255,255,.9);font-size:14.5px;display:flex;flex-wrap:wrap;gap:14px}
.dhero .sub span{display:inline-flex;align-items:center;gap:5px}

/* detail body layout */
.detail{max-width:1040px;margin:0 auto;padding:24px 16px 12px;display:grid;gap:24px;grid-template-columns:1fr}
@media(min-width:900px){.detail{grid-template-columns:1fr 300px;align-items:start}}
.maincol{min-width:0}
.desc{font-size:16px;color:var(--ink-muted);line-height:1.65;margin:0 0 22px}
.sec-h{font-size:12.5px;text-transform:uppercase;letter-spacing:.1em;font-weight:700;color:var(--brand);margin:0 0 12px}

/* photo gallery */
.gallery{display:grid;gap:8px;grid-template-columns:repeat(auto-fill,minmax(148px,1fr))}
.shot{padding:0;border:1px solid var(--line);border-radius:10px;overflow:hidden;cursor:pointer;
 background:#eceae7;aspect-ratio:4/3}
.shot img{width:100%;height:100%;object-fit:cover;transition:transform .2s}
.shot:hover img{transform:scale(1.05)}

/* sidebar */
.side{display:grid;gap:16px}
@media(min-width:900px){.side{position:sticky;top:70px}}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);
 padding:16px 18px;box-shadow:var(--shadow)}
.panel h3{margin:0 0 10px;font-size:15.5px}
.info-row{display:flex;justify-content:space-between;gap:14px;padding:9px 0;
 border-bottom:1px solid var(--line);font-size:14px}
.info-row:last-child{border-bottom:0}
.info-row .k{color:var(--ink-faint)}
.info-row .v{color:var(--ink);font-weight:600;text-align:right}
.cta-panel{background:var(--brand-soft);border-color:#d3e0ee}
.cta-panel p{margin:0 0 6px;font-size:13.5px;color:var(--ink-muted)}
.cta-panel .btn{width:100%;margin-top:8px}

/* related */
.related{max-width:1040px;margin:0 auto;padding:14px 16px 44px}
.related .sec-h{margin-bottom:14px}
.backlink{display:inline-block;margin:0 0 4px;color:var(--brand);font-weight:600;font-size:14.5px}
"""

# ==============================================================================
# LIST PAGE — cong-trinh.html
# ==============================================================================
LIST_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Công trình đã thực hiện — {{FULL}}</title>
<meta name="description" content="{{TOTAL}} công trình cửa cuốn, cửa kéo, cửa nhôm kính, lan can kính do Hưng Thành Phát thi công tại {{COVERAGE}}. Gọi {{PHONE_MAIN}} để được báo giá.">
<meta property="og:title" content="Công trình đã thực hiện — {{FULL}}">
<meta property="og:description" content="{{TOTAL}} công trình thực tế tại {{COVERAGE}}. Cửa cuốn · Cửa kéo · Nhôm kính · Lan can kính.">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>__CSS__</style>
</head>
<body>

<header class="top">
  <div class="brand">{{NAME}}<small>{{TAGLINE}}</small></div>
  <nav>
    <a href="index.html">Trang chủ</a>
    <a class="act" href="cong-trinh.html">Công trình</a>
    <a href="san-pham.html">Sản phẩm</a>
    <a href="{{BAOGIA}}">Báo giá</a>
    <a class="tphone" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
  </nav>
</header>

<section class="hero"><div class="in">
  <div class="eyebrow">Hưng Thành Phát · Cần Thơ</div>
  <h1>Công trình đã thực hiện</h1>
  <p class="lead">Cửa cuốn, cửa kéo, cửa nhôm kính, lan can &amp; cầu thang kính —
     lắp đặt thực tế tại {{COVERAGE}}. Bấm vào từng công trình để xem chi tiết &amp; hình thực tế.</p>
  <div class="stats">
    <div class="stat"><b>{{TOTAL}}</b><span>công trình</span></div>
    <div class="stat"><b>{{PHOTOS}}</b><span>hình thực tế</span></div>
    <div class="stat"><b>15+</b><span>năm kinh nghiệm</span></div>
  </div>
  <div class="cta">
    <a class="btn call" href="{{TEL_MAIN}}">📞 Gọi ngay {{PHONE_MAIN}}</a>
    <a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>
    <a class="btn ghost" href="{{ZALO}}">Nhắn Zalo</a>
  </div>
</div></section>

<nav class="filters"><div class="in" id="pills">
{{PILLS}}
</div></nav>

<main class="wrap">
  <div class="grid" id="grid">
{{CARDS}}
  </div>
</main>

<footer><div class="in">
  <div class="fname">{{FULL}}</div>
  <div>{{TAGLINE}}</div>
  <div>{{ADDRESS}}</div>
  <div>Điện thoại: <a href="{{TEL_MAIN}}">{{PHONE_MAIN}}</a> · <a href="{{TEL_ALT}}">{{PHONE_ALT}}</a></div>
  <div style="margin-top:8px;opacity:.7">© 2026 Hưng Thành Phát</div>
</div></footer>

<div class="actionbar">
  <a class="call" href="{{TEL_MAIN}}"><span class="ic">📞</span>Gọi</a>
  <a class="zalo" href="{{ZALO}}"><span class="ic">💬</span>Zalo</a>
  <a class="quote" href="{{BAOGIA}}"><span class="ic">📝</span>Nhận báo giá</a>
</div>

<script>
(function(){
  var pills=document.getElementById('pills');
  var cards=[].slice.call(document.querySelectorAll('.card'));
  function applyFilter(f,scroll){
    var pill=pills.querySelector('.pill[data-filter="'+f+'"]');
    if(!pill)return;
    pills.querySelectorAll('.pill').forEach(function(p){p.classList.remove('on');});
    pill.classList.add('on');
    cards.forEach(function(c){
      c.style.display=(f==='all'||c.getAttribute('data-cat')===f)?'':'none';
    });
    if(scroll)window.scrollTo({top:0,behavior:'smooth'});
  }
  pills.addEventListener('click',function(e){
    var b=e.target.closest('.pill'); if(!b)return;
    applyFilter(b.getAttribute('data-filter'),true);
  });
  function fromHash(){
    var h=(location.hash||'').replace('#','').replace(/-/g,'_');
    if(h)applyFilter(h,false);
  }
  fromHash();
  window.addEventListener('hashchange',fromHash);
})();
</script>
</body>
</html>
"""

# ==============================================================================
# DETAIL PAGE — du-an/<id>.html
# ==============================================================================
DETAIL_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}} — Công trình {{FULL}}</title>
<meta name="description" content="{{DESC}}">
<meta property="og:title" content="{{TITLE}} — Hưng Thành Phát">
<meta property="og:description" content="Công trình {{CAT_NAME}} do Hưng Thành Phát thi công thực tế. Gọi {{PHONE_MAIN}} để được báo giá.">
<meta property="og:type" content="article">
<meta property="og:image" content="{{COVER}}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>__CSS__</style>
</head>
<body>

<header class="top">
  <div class="brand">{{NAME}}<small>{{TAGLINE}}</small></div>
  <nav>
    <a href="../index.html">Trang chủ</a>
    <a class="act" href="../cong-trinh.html">Công trình</a>
    <a href="../san-pham.html">Sản phẩm</a>
    <a href="{{BAOGIA}}">Báo giá</a>
    <a class="tphone" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
  </nav>
</header>

<nav class="crumb">
  <a href="../index.html">Trang chủ</a><span class="sep">›</span>
  <a href="../cong-trinh.html">Công trình</a><span class="sep">›</span>
  <a href="../cong-trinh.html#{{CAT_HASH}}">{{CAT_NAME}}</a><span class="sep">›</span>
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
    <div class="sec-h">Hình thực tế tại công trình</div>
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
      <p>Cần công trình tương tự? Nhận tư vấn &amp; báo giá miễn phí.</p>
      <a class="btn call" href="{{TEL_MAIN}}">📞 Gọi {{PHONE_MAIN}}</a>
      <a class="btn quote" href="{{BAOGIA}}">📝 Nhận báo giá</a>
      <a class="btn ghost" href="{{ZALO}}">💬 Nhắn Zalo</a>
    </div>
  </aside>
</main>

<section class="related">
  <a class="backlink" href="../cong-trinh.html">← Xem tất cả công trình</a>
  <div class="sec-h">Công trình liên quan</div>
  <div class="grid">
{{RELATED}}
  </div>
</section>

<footer><div class="in">
  <div class="fname">{{FULL}}</div>
  <div>{{TAGLINE}}</div>
  <div>{{ADDRESS}}</div>
  <div>Điện thoại: <a href="{{TEL_MAIN}}">{{PHONE_MAIN}}</a> · <a href="{{TEL_ALT}}">{{PHONE_ALT}}</a></div>
  <div style="margin-top:8px;opacity:.7">© 2026 Hưng Thành Phát</div>
</div></footer>

<div class="actionbar">
  <a class="call" href="{{TEL_MAIN}}"><span class="ic">📞</span>Gọi</a>
  <a class="zalo" href="{{ZALO}}"><span class="ic">💬</span>Zalo</a>
  <a class="quote" href="{{BAOGIA}}"><span class="ic">📝</span>Nhận báo giá</a>
</div>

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
    <a class="btn call" href="{{TEL_MAIN}}">📞 Gọi báo giá</a>
    <a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>
  </div>
</div>

<script>
(function(){
  var shots=[].slice.call(document.querySelectorAll('#gallery .shot img'));
  var gal=shots.map(function(im){return im.getAttribute('src');});
  var lb=document.getElementById('lb'),img=document.getElementById('lbImg'),
      count=document.getElementById('lbCount');
  var idx=0;
  function show(){img.src=gal[idx];count.textContent=(idx+1)+' / '+gal.length;}
  function open(i){idx=i;show();lb.classList.add('open');lb.setAttribute('aria-hidden','false');
    document.body.style.overflow='hidden';}
  function close(){lb.classList.remove('open');lb.setAttribute('aria-hidden','true');
    document.body.style.overflow='';img.src='';}
  function step(d){idx=(idx+d+gal.length)%gal.length;show();}
  shots.forEach(function(im,i){im.parentNode.addEventListener('click',function(){open(i);});});
  document.getElementById('lbX').addEventListener('click',close);
  document.getElementById('lbPrev').addEventListener('click',function(){step(-1);});
  document.getElementById('lbNext').addEventListener('click',function(){step(1);});
  lb.addEventListener('click',function(e){if(e.target===lb)close();});
  document.addEventListener('keydown',function(e){
    if(!lb.classList.contains('open'))return;
    if(e.key==='Escape')close();else if(e.key==='ArrowLeft')step(-1);else if(e.key==='ArrowRight')step(1);
  });
  var x0=null;
  lb.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});
  lb.addEventListener('touchend',function(e){
    if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;
    if(Math.abs(dx)>40)step(dx<0?1:-1);x0=null;});
})();
</script>
</body>
</html>
"""

LIST_TEMPLATE = LIST_TEMPLATE.replace("__CSS__", CSS_COMMON + CSS_LIST)
DETAIL_TEMPLATE = DETAIL_TEMPLATE.replace("__CSS__", CSS_COMMON + CSS_DETAIL)

if __name__ == "__main__":
    build()

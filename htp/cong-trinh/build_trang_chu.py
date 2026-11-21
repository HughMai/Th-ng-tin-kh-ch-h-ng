# -*- coding: utf-8 -*-
"""Build index.html — the public home page (Trang chủ) for Hưng Thành Phát.

    python build_trang_chu.py

Scans the portfolio folders to pick a cover per product category and a set of
"công trình tiêu biểu" proof photos, then emits a static index.html that ties
the site together: hero -> products -> proof -> why-us -> báo giá.
Same design DNA + click->call->booking CTA spine as cong-trinh.html / san-pham.html.
"""
import os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))

BIZ = {
    "name": "HƯNG THÀNH PHÁT", "full": "HƯNG THÀNH PHÁT DOOR",
    "tagline": "Cửa Cuốn · Cửa Kéo · Cửa Nhôm Kính",
    "phone_main": "0945 042 345", "phone_alt": "0913 574 077",
    "address": "235 – 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ",
    "baogia_url": "https://crm.hungthanhphat.vn/yeu-cau",
    "coverage": "Cần Thơ · Sóc Trăng · Vĩnh Long",
}
def tel(p): return "tel:+84" + re.sub(r"\D", "", p).lstrip("0")
def zalo(p): return "https://zalo.me/" + re.sub(r"\D", "", p)

CATS = [
    ("lan_can",   ["lan can", "cầu thang", "thang kính"]),
    ("cong_vach", ["cổng", "vách", "phòng tắm", "cửa lưới", "veranda", "võng"]),
    ("cua_cuon",  ["cửa cuốn", "cuốn", "cc-"]),
    ("cua_keo",   ["cửa kéo", "kéo"]),
    ("nhom_kinh", ["nhôm", "kính", "shopfront", "shophouse", "biệt thự", "cửa đi",
                   "cửa sổ", "toà nhà", "tòa nhà", "mặt kính", "nội thất", "hoa văn"]),
    ("nha_xuong", ["xưởng", "khung thép", "garage", "carport"]),
]
def classify(t):
    t = t.lower()
    for k, kws in CATS:
        if any(w in t for w in kws):
            return k
    return "khac"

# product cards: id used as san-pham anchor + cong-trinh hash
PRODUCTS = [
    ("cua_cuon",  "cua-cuon",  "Cửa cuốn",                  "Mitadoor nhôm CN Đức, tốc độ cao, tấm liền, inox"),
    ("nhom_kinh", "nhom-kinh", "Cửa nhôm kính",             "Hệ cửa đi & cửa sổ, kính cường lực cách âm"),
    ("cua_keo",   "cua-keo",   "Cửa kéo",                   "Đài Loan & CN Đức — thép, nhôm, inox, hoa văn cổ"),
    ("lan_can",   "lan-can",   "Lan can & cầu thang kính",  "Kính cường lực, phụ kiện inox/nhôm chắc chắn"),
    ("cong_vach", "cong-vach", "Cổng xếp & vách kính",      "Cổng xếp điện, vách kính, phòng tắm kính"),
]

WHY = [
    ("🏅", "Đại lý Mitadoor chính hãng", "Sản phẩm đúng hãng, bảo hành theo hãng."),
    ("📐", "Khảo sát & báo giá tận nơi", "Miễn phí — đo đúng, báo đúng, không phát sinh."),
    ("🛠️", "Tự thi công, không qua thầu phụ", "Thợ nhà làm, chịu trách nhiệm tới cùng."),
    ("📍", "Lắp khắp miền Tây", "Cần Thơ, Sóc Trăng, Vĩnh Long và lân cận."),
]

def scan():
    pdir = os.path.join(HERE, "projects")
    rows = []
    for d in sorted(os.listdir(pdir)):
        p = os.path.join(pdir, d)
        if not os.path.isdir(p):
            continue
        lbl_p = os.path.join(p, "_label.txt")
        lbl = open(lbl_p, encoding="utf-8").read().strip().split("\n")[0] if os.path.exists(lbl_p) else d
        imgs = sorted(f for f in os.listdir(p) if f.lower().endswith((".jpg", ".png")))
        if imgs:
            rows.append({"dir": d, "cat": classify(lbl), "title": re.split(r"\s+—\s+", lbl)[0],
                         "n": len(imgs), "cover": "projects/%s/%s" % (d, imgs[0])})
    for d in sorted(os.listdir(HERE)):
        p = os.path.join(HERE, d)
        if os.path.isdir(p) and d.startswith("project-"):
            imgs = sorted(f for f in os.listdir(p) if f.lower().endswith((".jpg", ".png")))
            if imgs:
                rows.append({"dir": d, "cat": classify(d.replace("-", " ")),
                             "title": d.replace("-", " ").title(),
                             "n": len(imgs), "cover": "%s/%s" % (d, imgs[0])})
    return rows

def build():
    rows = scan()
    total = len(rows)
    photos = sum(r["n"] for r in rows)

    # cover per product category = project with most photos in that category
    cover = {}
    for cat, *_ in [(c,) for c in {r["cat"] for r in rows}]:
        pass
    for cat in {r["cat"] for r in rows}:
        c = sorted([r for r in rows if r["cat"] == cat], key=lambda r: -r["n"])
        if c:
            cover[cat] = c[0]["cover"]

    prod_cards = ""
    for cat, anchor, name, sub in PRODUCTS:
        img = cover.get(cat, "")
        prod_cards += (
            '<a class="pcard" href="san-pham.html#' + anchor + '">'
            '<div class="pthumb"><img loading="lazy" decoding="async" src="' + html.escape(img) + '" alt="' + html.escape(name) + '"></div>'
            '<div class="pbody"><div class="pname">' + html.escape(name) + '</div>'
            '<div class="psub">' + html.escape(sub) + '</div></div></a>'
        )

    # proof strip: 8 projects with most photos, one per category first then fill
    proof, used_cat = [], set()
    for r in sorted(rows, key=lambda r: -r["n"]):
        if r["cat"] not in used_cat and r["cat"] != "khac":
            proof.append(r); used_cat.add(r["cat"])
    for r in sorted(rows, key=lambda r: -r["n"]):
        if len(proof) >= 8:
            break
        if r not in proof and r["cat"] != "khac":
            proof.append(r)
    proof_cards = ""
    for r in proof[:8]:
        proof_cards += (
            '<a class="proof" href="cong-trinh.html#' + r["cat"].replace("_", "-") + '">'
            '<img loading="lazy" decoding="async" src="' + html.escape(r["cover"]) + '" alt="' + html.escape(r["title"]) + '">'
            '<span class="ptitle">' + html.escape(r["title"]) + '</span></a>'
        )

    why_cards = "".join(
        '<div class="why"><div class="wic">' + ic + '</div>'
        '<div class="wname">' + html.escape(n) + '</div>'
        '<div class="wsub">' + html.escape(s) + '</div></div>'
        for ic, n, s in WHY)

    B = BIZ
    doc = TEMPLATE
    for k, v in {
        "{{NAME}}": B["name"], "{{FULL}}": B["full"], "{{TAGLINE}}": B["tagline"],
        "{{PHONE_MAIN}}": B["phone_main"], "{{PHONE_ALT}}": B["phone_alt"],
        "{{TEL_MAIN}}": tel(B["phone_main"]), "{{TEL_ALT}}": tel(B["phone_alt"]),
        "{{ZALO}}": zalo(B["phone_main"]), "{{ADDRESS}}": B["address"],
        "{{BAOGIA}}": B["baogia_url"], "{{COVERAGE}}": B["coverage"],
        "{{TOTAL}}": str(total), "{{PHOTOS}}": str(photos),
        "{{PRODUCTS}}": prod_cards, "{{PROOF}}": proof_cards, "{{WHY}}": why_cards,
        "{{HERO}}": cover.get("nhom_kinh", proof[0]["cover"] if proof else ""),
    }.items():
        doc = doc.replace(k, v)
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(doc)
    print("wrote index.html")
    print("  %d công trình · %d ảnh · %d product cards · %d proof" % (total, photos, len(PRODUCTS), len(proof[:8])))

TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{FULL}} — Cửa cuốn, cửa kéo, nhôm kính | Đại lý Mitadoor Cần Thơ</title>
<meta name="description" content="Hưng Thành Phát — đại lý Mitadoor chính hãng tại Cần Thơ. Cửa cuốn, cửa kéo, cửa nhôm kính, lan can & cầu thang kính. {{TOTAL}} công trình thực tế. Gọi {{PHONE_MAIN}} báo giá tận nơi.">
<meta property="og:title" content="{{FULL}} — Đại lý Mitadoor chính hãng">
<meta property="og:description" content="Cửa cuốn · cửa kéo · nhôm kính · lan can kính. {{TOTAL}} công trình tại {{COVERAGE}}.">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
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
.top{position:sticky;top:0;z-index:20;background:var(--brand);color:#fff;
 display:flex;align-items:center;justify-content:space-between;padding:0 16px;min-height:54px}
.top .brand{font-weight:700;letter-spacing:.02em;font-size:17px}
.top .brand small{display:block;font-weight:400;font-size:11px;opacity:.75;letter-spacing:.04em}
.top nav{display:none;gap:18px;align-items:center}
.top nav a{font-size:14.5px;color:rgba(255,255,255,.82);font-weight:500}
.top nav a.act{color:#fff}
.top .tphone{display:none}
@media(min-width:760px){.top nav{display:flex}.top .tphone{display:inline-flex;gap:6px;font-weight:600;color:#fff}}
/* hero */
.hero{position:relative;color:#fff;overflow:hidden}
.hero .bg{position:absolute;inset:0;z-index:0}
.hero .bg img{width:100%;height:100%;object-fit:cover}
.hero .scrim{position:absolute;inset:0;z-index:1;
 background:linear-gradient(120deg,rgba(12,61,104,.94) 0%,rgba(12,61,104,.78) 45%,rgba(12,61,104,.5) 100%)}
.hero .in{position:relative;z-index:2;max-width:1040px;margin:0 auto;padding:52px 16px 44px}
.eyebrow{font-size:12.5px;text-transform:uppercase;letter-spacing:.14em;font-weight:600;color:#bcd6ee}
.hero h1{font-size:clamp(28px,6vw,46px);line-height:1.1;letter-spacing:-.02em;margin:10px 0 12px;max-width:16ch}
.hero .lead{font-size:17px;color:rgba(255,255,255,.9);max-width:52ch;margin:0 0 22px}
.cta{display:flex;gap:10px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:50px;padding:0 22px;
 border-radius:var(--r-md);font-weight:600;font-size:15.5px;border:1px solid transparent;cursor:pointer;font-family:var(--font)}
.btn.call{background:var(--call);color:#fff}
.btn.quote{background:#fff;color:var(--brand)}
.btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.55)}
/* trust bar */
.trust{background:var(--brand-deep);color:#fff}
.trust .in{max-width:1040px;margin:0 auto;display:flex;flex-wrap:wrap;gap:20px 34px;padding:16px}
.trust .t b{font-size:22px;font-weight:700;color:#fff;display:block;line-height:1}
.trust .t span{font-size:12.5px;color:rgba(255,255,255,.72);text-transform:uppercase;letter-spacing:.05em}
/* sections */
.sec{max-width:1040px;margin:0 auto;padding:34px 16px 4px}
.sec h2{font-size:24px;letter-spacing:-.015em;margin:0 0 4px}
.sec .sh{color:var(--ink-muted);font-size:15px;margin:0 0 18px}
/* product cards */
.pgrid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.pcard{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);overflow:hidden;
 box-shadow:var(--shadow);display:flex;flex-direction:column;transition:transform .12s,box-shadow .12s}
.pcard:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(41,37,36,.12)}
.pthumb{aspect-ratio:4/3;background:#eceae7}
.pthumb img{width:100%;height:100%;object-fit:cover}
.pbody{padding:12px 14px 14px}
.pname{font-weight:600;font-size:16px}
.psub{font-size:13.5px;color:var(--ink-faint);margin-top:3px}
/* proof strip */
.proofgrid{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(160px,1fr))}
.proof{position:relative;aspect-ratio:1/1;border-radius:var(--r-md);overflow:hidden;border:1px solid var(--line)}
.proof img{width:100%;height:100%;object-fit:cover;transition:transform .2s}
.proof:hover img{transform:scale(1.04)}
.ptitle{position:absolute;left:0;right:0;bottom:0;padding:16px 10px 8px;color:#fff;font-size:12.5px;font-weight:500;
 background:linear-gradient(0deg,rgba(20,18,17,.82),transparent)}
.seelink{display:inline-flex;align-items:center;gap:6px;margin-top:16px;color:var(--brand);font-weight:600;font-size:15px}
/* why */
.whygrid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.why{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);padding:16px 16px 18px}
.wic{font-size:26px;line-height:1}
.wname{font-weight:600;font-size:15.5px;margin-top:8px}
.wsub{font-size:13.5px;color:var(--ink-muted);margin-top:3px}
/* báo giá band */
.band{background:var(--brand);color:#fff;margin-top:36px}
.band .in{max-width:1040px;margin:0 auto;padding:30px 16px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
.band h3{font-size:22px;margin:0 0 4px}
.band p{margin:0;color:rgba(255,255,255,.85);font-size:15px}
/* sticky bar + footer */
.actionbar{position:fixed;left:0;right:0;bottom:0;z-index:25;display:flex;background:var(--surface);
 border-top:1px solid var(--line-strong);padding-bottom:env(safe-area-inset-bottom,0px)}
.actionbar a{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;
 min-height:var(--bar-h);font-size:12.5px;font-weight:600;color:var(--ink-muted)}
.actionbar a .ic{font-size:20px;line-height:1}
.actionbar a.call{color:var(--call)}.actionbar a.zalo{color:var(--zalo)}
.actionbar a.quote{color:#fff;background:var(--brand)}
@media(min-width:760px){.actionbar{display:none}}
footer{background:var(--brand-deep);color:rgba(255,255,255,.85);padding:28px 16px 40px;margin-top:0}
footer .in{max-width:1040px;margin:0 auto;display:grid;gap:6px;font-size:14.5px}
footer .fname{font-size:17px;font-weight:700;color:#fff}
footer a{color:#fff;font-weight:600}
</style>
</head>
<body>

<header class="top">
  <div class="brand">{{NAME}}<small>{{TAGLINE}}</small></div>
  <nav>
    <a class="act" href="index.html">Trang chủ</a>
    <a href="san-pham.html">Sản phẩm</a>
    <a href="cong-trinh.html">Công trình</a>
    <a href="{{BAOGIA}}">Báo giá</a>
    <a class="tphone" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
  </nav>
</header>

<section class="hero">
  <div class="bg"><img src="{{HERO}}" alt=""></div>
  <div class="scrim"></div>
  <div class="in">
    <div class="eyebrow">Đại lý Mitadoor chính hãng · Cần Thơ</div>
    <h1>Cửa &amp; nhôm kính cho nhà bạn — làm đúng, bảo hành thật</h1>
    <p class="lead">Hưng Thành Phát cung cấp và lắp đặt trọn gói cửa cuốn, cửa kéo, cửa nhôm kính,
       lan can &amp; cầu thang kính tại {{COVERAGE}}. Khảo sát và báo giá tận nơi miễn phí.</p>
    <div class="cta">
      <a class="btn call" href="{{TEL_MAIN}}">📞 Gọi ngay {{PHONE_MAIN}}</a>
      <a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>
      <a class="btn ghost" href="{{ZALO}}">Nhắn Zalo</a>
    </div>
  </div>
</section>

<div class="trust"><div class="in">
  <div class="t"><b>{{TOTAL}}</b><span>công trình thực tế</span></div>
  <div class="t"><b>{{PHOTOS}}</b><span>hình đã lắp</span></div>
  <div class="t"><b>15+</b><span>năm kinh nghiệm</span></div>
  <div class="t"><b>Mitadoor</b><span>đại lý chính hãng</span></div>
</div></div>

<section class="sec">
  <h2>Sản phẩm</h2>
  <p class="sh">Đại lý Mitadoor chính hãng — nhấn vào từng nhóm để xem chi tiết.</p>
  <div class="pgrid">
{{PRODUCTS}}
  </div>
</section>

<section class="sec">
  <h2>Công trình tiêu biểu</h2>
  <p class="sh">Hình chụp tại công trình thực tế, không phải ảnh mẫu.</p>
  <div class="proofgrid">
{{PROOF}}
  </div>
  <a class="seelink" href="cong-trinh.html">Xem tất cả {{TOTAL}} công trình →</a>
</section>

<section class="sec">
  <h2>Vì sao chọn Hưng Thành Phát</h2>
  <div class="whygrid" style="margin-top:8px">
{{WHY}}
  </div>
</section>

<div class="band"><div class="in">
  <div><h3>Cần báo giá cửa?</h3><p>Gọi trực tiếp hoặc để lại thông tin — báo giá tận nơi miễn phí.</p></div>
  <div class="cta">
    <a class="btn call" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
    <a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>
  </div>
</div></div>

<footer><div class="in">
  <div class="fname">{{FULL}}</div>
  <div>{{TAGLINE}} · Đại lý Mitadoor chính hãng</div>
  <div>{{ADDRESS}}</div>
  <div>Điện thoại: <a href="{{TEL_MAIN}}">{{PHONE_MAIN}}</a> · <a href="{{TEL_ALT}}">{{PHONE_ALT}}</a></div>
  <div style="margin-top:8px;opacity:.7">© 2026 Hưng Thành Phát</div>
</div></footer>

<div class="actionbar">
  <a class="call" href="{{TEL_MAIN}}"><span class="ic">📞</span>Gọi</a>
  <a class="zalo" href="{{ZALO}}"><span class="ic">💬</span>Zalo</a>
  <a class="quote" href="{{BAOGIA}}"><span class="ic">📝</span>Nhận báo giá</a>
</div>

</body>
</html>
"""

if __name__ == "__main__":
    build()

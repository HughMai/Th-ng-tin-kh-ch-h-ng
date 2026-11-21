# -*- coding: utf-8 -*-
"""Build san-pham.html — the public Sản phẩm (product catalog) page for
Hưng Thành Phát, an authorised Mitadoor dealer.

    python build_san_pham.py

Product data is the Mitadoor lineup scraped from mitadoor.com.vn on 2026-07
(families -> sub-lines -> real model codes). HTP is a dealer, so the page
lists Mitadoor's range as authority, pairs each category with HTP's own
công trình photos, and drives every card to "Nhận báo giá" (into the CRM
lead form). NO prices are shown — real price depends on size, motor and
install, and quoting happens on the call. Same design DNA + CTA spine as
cong-trinh.html.

Re-run after editing MITADOOR below or swapping category covers.
"""
import os, html

HERE = os.path.dirname(os.path.abspath(__file__))

BIZ = {
    "name": "HƯNG THÀNH PHÁT", "full": "HƯNG THÀNH PHÁT DOOR",
    "tagline": "Cửa Cuốn · Cửa Kéo · Cửa Nhôm Kính",
    "phone_main": "0945 042 345", "phone_alt": "0913 574 077",
    "address": "235 – 237 (281 Cũ) Võ Văn Kiệt, Bình Thủy, Cần Thơ",
    "baogia_url": "https://crm.hungthanhphat.vn/yeu-cau",
    "coverage": "Cần Thơ · Sóc Trăng · Vĩnh Long",
}
import re
def tel(p): return "tel:+84" + re.sub(r"\D", "", p).lstrip("0")
def zalo(p): return "https://zalo.me/" + re.sub(r"\D", "", p)

# category cover photos (HTP's own công trình) + copy + Mitadoor sub-lines/models
CATEGORIES = [
    {
        "id": "cua-cuon", "name": "Cửa cuốn",
        "cover": "projects/p17-xuong-cc-xanh-build/m037.jpg",
        "blurb": "Đại lý cửa cuốn Mitadoor chính hãng — nhôm công nghệ Đức khe thoáng, "
                 "tốc độ cao, tấm liền, inox. Kèm motor và bình lưu điện chính hãng.",
        "lines": [
            ("Nhôm khe thoáng CN Đức", "MT512 · MT502R · MT503R · MT608R · MT609R · MT612R · X205R · X210R · CT5222R · VIS-50R · OT70 Super"),
            ("Xuyên sáng / tốc độ cao 6S", "CTS-100PC xuyên sáng · Deluxe 6S-90 · 6S-91 · 6S-96 · 6S-181"),
            ("Tấm liền", "MT1 · MT2 · MT3"),
            ("Inox SUS 304", "6 đệm · 7 đệm · 8 đệm · dày 12 ly"),
            ("Song ngang · mắc võng · tole", "Ống lồng ống thép/inox · mắc võng thép & inox 304 · tole CN Đài Loan"),
        ],
    },
    {
        "id": "cua-keo", "name": "Cửa kéo",
        "cover": "projects/p09-bap-kids/m017.jpg",
        "blurb": "Cửa kéo Đài Loan và công nghệ Đức — đa dạng thép, nhôm, inox, hoa văn cổ. "
                 "Bền, kéo êm, hợp mặt tiền shop và nhà phố.",
        "lines": [
            ("Công nghệ Đức", "Cửa kéo thép CN Đức · cửa kéo nhôm CN Đức"),
            ("Inox & tole", "Cửa kéo inox Mitadoor · cửa kéo tole CN Đài Loan"),
            ("Hoa văn", "Cửa kéo hoa văn cổ S9"),
        ],
    },
    {
        "id": "nhom-kinh", "name": "Cửa nhôm kính",
        "cover": "projects/nk17-toa-nha-vang-cong/n040.jpg",
        "blurb": "Hệ cửa đi và cửa sổ nhôm kính Mitadoor — hệ nhôm Châu Âu ST68, Super, DP, XF93. "
                 "Kính cường lực, cách âm cách nhiệt cho nhà phố và công trình.",
        "lines": [
            ("Hệ cửa đi", "Mở quay · mở lùa · trượt quay · xếp trượt · bản lề sàn · kính lùa xếp"),
            ("Hệ cửa sổ", "Mở quay · mở hất · mở lùa · lùa xếp · hất + quay"),
            ("Hệ nhôm", "Châu Âu ST68 · Super bản 210 · DP · XF93 · hệ mặt dựng"),
            ("Kính", "Cường lực · hộp hút chân không · dán an toàn · phản quang cách nhiệt · hoa văn"),
        ],
    },
    {
        "id": "lan-can", "name": "Lan can & cầu thang kính",
        "cover": "projects/nk10-369-nguyen-van-cu-thang-kinh/n025.jpg",
        "blurb": "Lan can kính, cầu thang kính và lan can nhôm — kính cường lực, phụ kiện inox/nhôm "
                 "chắc chắn, đẹp cho nhà phố, biệt thự, văn phòng.",
        "lines": [
            ("Cầu thang", "Cầu thang kính · cầu thang nhôm"),
            ("Lan can", "Lan can kính · lan can nhôm · ban công · hành lang"),
        ],
    },
    {
        "id": "cong-vach", "name": "Cổng xếp & vách kính",
        "cover": "projects/p18-cc-trang-vach-ton/m042.jpg",
        "blurb": "Cổng xếp hợp kim nhôm và inox chạy điện, vách kính cường lực, phòng tắm kính, "
                 "cửa lưới chống muỗi — hoàn thiện toàn bộ mặt tiền.",
        "lines": [
            ("Cổng xếp hợp kim nhôm", "MT-128Y · MT-156Y · MT-179Y · MT-17128B"),
            ("Cổng xếp inox", "MT-118 · MT-121 · MT-123 · MT-319B"),
            ("Vách & phòng tắm", "Vách kính cường lực · phòng tắm kính · cửa lưới chống muỗi"),
        ],
    },
]

ACCESSORIES = [
    ("Motor cửa cuốn", "Mitadoor AA-YH & IH Đài Loan · VG Trung Quốc"),
    ("Bình lưu điện", "Mitadoor Super · dòng thông dụng — cửa vẫn chạy khi mất điện"),
    ("Remote & an toàn", "Remote chống dò tần số MT-F9 · hệ tự dừng đảo chiều · còi báo động"),
    ("Phụ kiện nhôm kính", "Kinlong · Roto Đức · Draho · VVP Thailand · Candy VN"),
]

def esc(s): return html.escape(s)

def cat_section(c):
    lines = "".join(
        '<div class="line"><div class="lname">' + esc(n) + "</div>"
        '<div class="lmodels">' + esc(m) + "</div></div>"
        for n, m in c["lines"])
    return (
        '<section class="cat" id="' + c["id"] + '">'
        '<div class="cat-media"><img loading="lazy" decoding="async" src="'
        + esc(c["cover"]) + '" alt="' + esc(c["name"]) + '"></div>'
        '<div class="cat-body">'
        '<h2>' + esc(c["name"]) + "</h2>"
        '<p class="blurb">' + esc(c["blurb"]) + "</p>"
        '<div class="lines-h">Đại lý Mitadoor chính hãng — các dòng chúng tôi cung cấp:</div>'
        '<div class="lines">' + lines + "</div>"
        '<div class="cat-cta">'
        '<a class="btn call" href="{{TEL_MAIN}}">📞 Gọi báo giá</a>'
        '<a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>'
        '<a class="btn ghost" href="cong-trinh.html#' + c["id"] + '">Xem công trình đã lắp →</a>'
        "</div></div></section>"
    )

def build():
    nav = "".join(
        '<a class="pill" href="#' + c["id"] + '">' + esc(c["name"]) + "</a>"
        for c in CATEGORIES)
    sections = "\n".join(cat_section(c) for c in CATEGORIES)
    acc = "".join(
        '<div class="acc"><div class="aname">' + esc(n) + "</div>"
        '<div class="amodels">' + esc(m) + "</div></div>"
        for n, m in ACCESSORIES)

    doc = TEMPLATE
    doc = doc.replace("{{NAV}}", nav).replace("{{SECTIONS}}", sections).replace("{{ACC}}", acc)
    B = BIZ
    doc = (doc.replace("{{NAME}}", B["name"]).replace("{{FULL}}", B["full"])
              .replace("{{TAGLINE}}", B["tagline"])
              .replace("{{PHONE_MAIN}}", B["phone_main"]).replace("{{PHONE_ALT}}", B["phone_alt"])
              .replace("{{TEL_MAIN}}", tel(B["phone_main"])).replace("{{TEL_ALT}}", tel(B["phone_alt"]))
              .replace("{{ZALO}}", zalo(B["phone_main"]))
              .replace("{{ADDRESS}}", B["address"]).replace("{{BAOGIA}}", B["baogia_url"])
              .replace("{{COVERAGE}}", B["coverage"]))
    out = os.path.join(HERE, "san-pham.html")
    open(out, "w", encoding="utf-8").write(doc)
    print("wrote", out)
    print(f"  {len(CATEGORIES)} categories · {sum(len(c['lines']) for c in CATEGORIES)} product lines · {len(ACCESSORIES)} accessory groups")

TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sản phẩm — Đại lý Mitadoor chính hãng | {{FULL}}</title>
<meta name="description" content="Hưng Thành Phát — đại lý Mitadoor chính hãng tại Cần Thơ. Cửa cuốn, cửa kéo, cửa nhôm kính, lan can & cầu thang kính, cổng xếp. Gọi {{PHONE_MAIN}} để được báo giá.">
<meta property="og:title" content="Sản phẩm — Đại lý Mitadoor chính hãng | {{FULL}}">
<meta property="og:description" content="Cửa cuốn · cửa kéo · nhôm kính · lan can kính · cổng xếp. Đại lý Mitadoor tại {{COVERAGE}}.">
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
.hero{background:linear-gradient(180deg,var(--brand-soft),var(--paper));
 padding:32px 16px 22px;border-bottom:1px solid var(--line)}
.hero .in{max-width:1040px;margin:0 auto}
.eyebrow{font-size:12.5px;text-transform:uppercase;letter-spacing:.14em;font-weight:600;color:var(--brand)}
h1{font-size:clamp(25px,5.5vw,38px);line-height:1.14;letter-spacing:-.02em;margin:8px 0 10px}
.lead{color:var(--ink-muted);font-size:16.5px;max-width:62ch;margin:0 0 18px}
.cta{display:flex;gap:10px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;
 min-height:50px;padding:0 20px;border-radius:var(--r-md);font-weight:600;font-size:15.5px;
 border:1px solid transparent;cursor:pointer;font-family:var(--font)}
.btn.call{background:var(--call);color:#fff}
.btn.quote{background:var(--brand);color:#fff}
.btn.ghost{background:var(--surface);color:var(--brand);border-color:var(--line-strong)}
.subnav{position:sticky;top:54px;z-index:15;background:var(--paper);border-bottom:1px solid var(--line);padding:11px 16px}
.subnav .in{max-width:1040px;margin:0 auto;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
.subnav .in::-webkit-scrollbar{display:none}
.pill{flex:0 0 auto;min-height:40px;display:inline-flex;align-items:center;padding:0 15px;
 border-radius:var(--r-pill);border:1px solid var(--line-strong);background:var(--surface);
 color:var(--ink-muted);font-size:14.5px;font-weight:500;white-space:nowrap}
.wrap{max-width:1040px;margin:0 auto;padding:8px 16px 40px}
.cat{display:grid;grid-template-columns:1fr;gap:0;background:var(--surface);border:1px solid var(--line);
 border-radius:var(--r-lg);overflow:hidden;box-shadow:var(--shadow);margin-top:20px;scroll-margin-top:112px}
@media(min-width:720px){.cat{grid-template-columns:minmax(260px,42%) 1fr}}
.cat-media{position:relative;aspect-ratio:4/3;background:#eceae7}
@media(min-width:720px){.cat-media{aspect-ratio:auto}}
.cat-media img{width:100%;height:100%;object-fit:cover}
.cat-body{padding:20px 20px 22px}
.cat-body h2{font-size:22px;letter-spacing:-.01em;margin:0 0 6px}
.blurb{color:var(--ink-muted);font-size:15px;margin:0 0 14px}
.lines-h{font-size:12.5px;text-transform:uppercase;letter-spacing:.07em;color:var(--brand);font-weight:600;margin-bottom:8px}
.lines{display:grid;gap:9px;margin-bottom:16px}
.line{border-left:3px solid var(--brand-soft);padding:2px 0 2px 11px}
.lname{font-weight:600;font-size:14.5px}
.lmodels{font-size:13.5px;color:var(--ink-faint);margin-top:1px}
.cat-cta{display:flex;gap:9px;flex-wrap:wrap}
.cat-cta .btn{min-height:46px;font-size:14.5px;padding:0 16px}
.acc-wrap{max-width:1040px;margin:0 auto;padding:6px 16px 8px}
.acc-title{font-size:12.5px;text-transform:uppercase;letter-spacing:.09em;color:var(--ink-faint);
 font-weight:600;margin:26px 0 12px}
.accs{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.acc{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-md);padding:13px 14px}
.aname{font-weight:600;font-size:14.5px}
.amodels{font-size:13px;color:var(--ink-faint);margin-top:3px}
.dealer{max-width:1040px;margin:22px auto 0;padding:0 16px}
.dealer .box{background:var(--brand-soft);border:1px solid var(--brand-tint,#dce9f4);border-radius:var(--r-lg);
 padding:16px 18px;font-size:14.5px;color:var(--brand-deep)}
.dealer b{font-weight:700}
.actionbar{position:fixed;left:0;right:0;bottom:0;z-index:25;display:flex;background:var(--surface);
 border-top:1px solid var(--line-strong);padding-bottom:env(safe-area-inset-bottom,0px)}
.actionbar a{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;
 min-height:var(--bar-h);font-size:12.5px;font-weight:600;color:var(--ink-muted)}
.actionbar a .ic{font-size:20px;line-height:1}
.actionbar a.call{color:var(--call)}.actionbar a.zalo{color:var(--zalo)}
.actionbar a.quote{color:#fff;background:var(--brand)}
@media(min-width:760px){.actionbar{display:none}}
footer{background:var(--brand-deep);color:rgba(255,255,255,.85);padding:28px 16px 40px;margin-top:34px}
footer .in{max-width:1040px;margin:0 auto;display:grid;gap:6px;font-size:14.5px}
footer .fname{font-size:17px;font-weight:700;color:#fff}
footer a{color:#fff;font-weight:600}
</style>
</head>
<body>

<header class="top">
  <div class="brand">{{NAME}}<small>{{TAGLINE}}</small></div>
  <nav>
    <a href="cong-trinh.html">Công trình</a>
    <a class="act" href="san-pham.html">Sản phẩm</a>
    <a href="{{BAOGIA}}">Báo giá</a>
    <a class="tphone" href="{{TEL_MAIN}}">📞 {{PHONE_MAIN}}</a>
  </nav>
</header>

<section class="hero"><div class="in">
  <div class="eyebrow">Đại lý Mitadoor chính hãng · Cần Thơ</div>
  <h1>Sản phẩm cửa &amp; nhôm kính</h1>
  <p class="lead">Hưng Thành Phát là đại lý Mitadoor chính hãng — cung cấp và lắp đặt trọn gói
     cửa cuốn, cửa kéo, cửa nhôm kính, lan can &amp; cầu thang kính, cổng xếp tại {{COVERAGE}}.</p>
  <div class="cta">
    <a class="btn call" href="{{TEL_MAIN}}">📞 Gọi ngay {{PHONE_MAIN}}</a>
    <a class="btn quote" href="{{BAOGIA}}">Nhận báo giá</a>
    <a class="btn ghost" href="{{ZALO}}">Nhắn Zalo</a>
  </div>
</div></section>

<nav class="subnav"><div class="in">
{{NAV}}
</div></nav>

<div class="dealer"><div class="box">
  ✅ <b>Đại lý Mitadoor chính hãng</b> — sản phẩm đúng hãng, bảo hành theo hãng,
  báo giá tận nơi miễn phí. Giá tùy kích thước, motor và lắp đặt — gọi để được tư vấn đúng nhu cầu.
</div></div>

<main class="wrap">
{{SECTIONS}}
</main>

<div class="acc-wrap">
  <div class="acc-title">Motor · bình lưu điện · phụ kiện chính hãng</div>
  <div class="accs">
{{ACC}}
  </div>
</div>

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

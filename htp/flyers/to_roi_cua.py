"""Tờ rơi phát tay (A5 hai mặt) + tờ dán tường (A4) — kiểu tờ rơi ngành cửa VN, dùng ở khu nào cũng được.

Chạy:  PYTHONIOENCODING=utf-8 python to_roi_cua.py
Ra:    to-roi-cua-a5.{html,pdf}  — A5 hai mặt, 2 tờ / khổ A4 ngang: in 2 mặt, cắt đôi
       to-dan-cua-a4.{html,pdf}  — A4 dọc một mặt, dải xé số điện thoại ở dưới

Bố cục chép theo cái thị trường đang chạy (xem README, mục "Vì sao bản này trông như vậy"):
đầu tờ navy có logo + hotline (Austdoor, Á Châu), dải vàng ghi rõ bán gì, tiêu đề chữ to in hoa,
dải số liệu lớn kiểu "HƠN 4000 BỘ CỬA" của Austdoor, ô sản phẩm có ảnh thật + nhãn "TỪ … đ/m²",
ô ưu đãi có hạn, dải gọi màu vàng có QR Zalo; mặt sau là bảng giá kiểu Á Châu Door.
Nội dung giữ ba điều chỉ HTP dám in: chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại (0/24 đối thủ),
bồi thường 100% nếu sai vật tư (1/24), CO/CQ.

Giá KHÔNG gõ tay: đọc từ product/htp-crm/pricing.py qua generate.py (chỉ đọc). Ảnh đều là ảnh thật
công trình HTP (htp/cong-trinh/projects, không phải công trình đại lý).
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

import generate as F  # bảng giá: NHOM_CUON, NHOM_KINH, CUA_KEO_MAU, gia(), P (pricing)

HERE = Path(__file__).resolve().parent
HTP = HERE.parent
ANH = HERE / "anh"
PHONE = "0974 387 181"   # hotline + Zalo; qr-zalo-khach.svg opens zalo.me/0974387181
PHONE2 = "0963 021 639"  # số thứ hai, in nhỏ ở đầu tờ và dải gọi
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# ⚠️ Ưu đãi: ba chưa chốt giá bảo dưỡng (repair-offer.md). Giá thị trường Cần Thơ 300–500k/lần.
# Ba không đồng ý thì đặt OFFER = None — ô ưu đãi biến mất, phần còn lại tự giãn ra.
OFFER = ("Đặt cửa trước 31/12/2026",
         "<b>Tặng 1 lần bảo dưỡng cửa cuốn</b> (trị giá 300.000đ) · Lắp kịp trước Tết")

PROJ = HTP / "cong-trinh" / "projects"
PHOTOS = {  # tên file trong flyers/anh/ ← ảnh công trình thật
    "hero.jpg": PROJ / "p38-nha-tho-gach-cc-kem" / "m084.jpg",   # cửa cuốn lắp cho nhà đang xây
    "cuon.jpg": PROJ / "p62-nha-trang-cc-kem" / "m136.jpg",
    "keo.jpg": PROJ / "p23-keo-xanh-vlxd-linh" / "m057.jpg",
    "kinh.jpg": PROJ / "nk38-cua-nhom-4-canh-xam" / "n083.jpg",
    "tho.jpg": PROJ / "p02-cc-kem-tiled" / "m002.jpg",            # thợ xưởng đang lắp
}


def anh() -> None:
    ANH.mkdir(exist_ok=True)
    for name, src in PHOTOS.items():
        im = Image.open(src).convert("RGB")
        im.thumbnail((1100, 1100), Image.LANCZOS)
        im.save(ANH / name, quality=90, optimize=True)
    logo = HTP / "catalog" / "anh" / "logo-tron.png"   # catalog/generate.py tạo sẵn
    (ANH / "logo.png").write_bytes(logo.read_bytes())


def full(v: int) -> str:
    return f"{v:,}".replace(",", ".")


def gia_tu(kind: str) -> str:
    """Giá thấp nhất của một dòng sản phẩm (đ/m²) — để in nhãn 'TỪ …'. Đọc từ CRM, không gõ tay."""
    vals = []
    if kind == "cuon":
        vals = [F.P.get_price(p, cn, m, "KH") for _, rows in F.NHOM_CUON for _, p, cn, m in rows]
    elif kind == "keo":
        vals = [F.P.get_price("cua_keo", cn, m, "KH") for m in F.CUA_KEO_MAU for cn in ("Có lá", "Không lá")]
    elif kind == "kinh":
        vals = [F.P.get_price(p, cn, m, "KH") for _, rows in F.NHOM_KINH for _, p, cn, m in rows]
    return full(min(v for v in vals if v) * 1000)


PRODUCTS = [  # (ảnh, tên, các dòng, khóa giá)
    ("cuon.jpg", "Cửa cuốn", "Nan nhôm Đức · Úc · Đài Loan · Inox", "cuon"),
    ("keo.jpg", "Cửa kéo", "Có lá · Không lá · Đài Loan", "keo"),
    ("kinh.jpg", "Nhôm kính", "Cửa đi · Cửa sổ · Vách · Lan can", "kinh"),
]
NUMBERS = [("21 năm", "làm cửa ở Cần Thơ, từ 2005"), ("500+", "công trình đã lắp"),
           ("100%", "bồi thường nếu sai vật tư")]
CAM_KET = ["Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại", "Bồi thường 100% nếu sai vật tư",
           "Mỗi bộ cửa có giấy CO/CQ", "Báo giá trước, chốt giá nào làm giá đó"]
ADDR = "235–237 Võ Văn Kiệt (281 cũ), P. Bình Thủy, TP. Cần Thơ"
HOURS = "8:00–17:30, thứ 2 – thứ 7 · hungthanhphat.vn"
NOTES = ("Cửa dưới 5m² cộng 40.000đ/m², từ 5 đến dưới 8m² cộng 20.000đ/m² (nhôm kính không tính). "
         "Cửa cuốn Úc dưới 8m² cộng 600.000đ. Motor, lưu điện, khóa: báo giá riêng theo cửa. "
         "Dòng ghi Liên hệ là hàng đặt riêng. Số đo thực tế tại nhà là số chốt.")

FONTS = """
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("../catalog/fonts/inter-latin.woff2") format("woff2");
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("../catalog/fonts/inter-vietnamese.woff2") format("woff2");
  unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB; }
""" + "".join(f"""
@font-face {{ font-family: "Barlow C"; font-weight: {w}; font-display: block;
  src: url("fonts/barlow-condensed-{w}-latin.woff2") format("woff2");
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }}
@font-face {{ font-family: "Barlow C"; font-weight: {w}; font-display: block;
  src: url("fonts/barlow-condensed-{w}-vietnamese.woff2") format("woff2");
  unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB; }}"""
                for w in (600, 700, 800))

BASE = FONTS + """
* { box-sizing: border-box; margin: 0; padding: 0; }
/* Màu thương hiệu HTP (navy + vàng hổ phách) — trùng quy ước xanh/vàng của Austdoor; đỏ chỉ để nhấn */
:root { --navy: #0A2540; --navy2: #14365C; --amber: #FBBF24; --amber-l: #FEF3C7; --red: #D62828;
        --ink: #0F172A; --muted: #475569; --line: #E2E8F0; --zebra: #F4F7FA; }
body { font-family: "Inter", "Segoe UI", Arial, sans-serif; color: var(--ink); background: #cfd5dd;
       font-variant-numeric: tabular-nums; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
img { display: block; }
.bc { font-family: "Barlow C", "Arial Narrow", sans-serif; text-transform: uppercase; }

.hdr { background: var(--navy); color: #fff; display: flex; align-items: center; gap: 3mm; }
.hdr .logo { border-radius: 50%; background: #000; }
.hdr .nm b { display: block; font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; letter-spacing: .01em; line-height: 1; }
.hdr .nm span { display: block; color: var(--amber); font-weight: 600; margin-top: .8mm; }
.hdr .hl { margin-left: auto; text-align: right; line-height: 1.1; }
.hdr .hl span { display: block; color: #C9D4E3; }
.hdr .hl b { font-family: "Barlow C"; font-weight: 800; color: var(--amber); letter-spacing: .01em; }
.hdr .hl b i { display: block; font-style: normal; font-weight: 700; color: #fff; font-size: .62em; }
.strip { background: var(--amber); color: var(--navy); text-align: center; font-family: "Barlow C"; font-weight: 800;
         text-transform: uppercase; letter-spacing: .03em; }

.hero { display: grid; align-items: stretch; }
/* 1.08: chữ hoa tiếng Việt có dấu chồng (Ệ, Ề, Ắ) — chặt hơn là dấu đè lên dòng trên */
.hero h1 { font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; color: var(--navy); line-height: 1.08; letter-spacing: -.005em; }
.hero h1 em { font-style: normal; color: var(--red); display: block; }
.hero .sub { color: var(--ink); }
.hero .sub b { color: var(--navy); }
.hero figure { position: relative; overflow: hidden; }
.hero figure img { width: 100%; height: 100%; object-fit: cover; }
.hero figcaption { position: absolute; left: 0; bottom: 0; background: var(--navy); color: #fff; font-weight: 600; }

.nums { background: var(--navy); color: #fff; display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; }
.nums div + div { border-left: 1px solid rgba(255,255,255,.18); }
.nums b { display: block; font-family: "Barlow C"; font-weight: 800; color: var(--amber); text-transform: uppercase; line-height: 1; }
.nums span { display: block; color: #DCE4EE; line-height: 1.2; }

.prods { display: grid; grid-template-columns: repeat(3, 1fr); }
.pd { display: flex; flex-direction: column; background: #fff; border: 1px solid var(--line); }
.pd .ph { position: relative; overflow: hidden; }
.pd .ph img { width: 100%; height: 100%; object-fit: cover; }
.pd .tag { position: absolute; right: 0; bottom: 0; background: var(--amber); color: var(--navy); font-family: "Barlow C";
           font-weight: 800; line-height: 1; text-align: right; }
.pd .tag small { display: block; font-weight: 700; }
.pd h3 { font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; color: var(--navy); line-height: 1; }
.pd p { color: var(--muted); line-height: 1.3; }

.offer { display: flex; align-items: center; border: .5mm dashed var(--red); background: var(--amber-l); }
.offer .bd { background: var(--red); color: #fff; font-family: "Barlow C"; font-weight: 800; text-transform: uppercase;
             text-align: center; line-height: 1.05; align-self: stretch; display: flex; align-items: center; justify-content: center; }
.offer p { line-height: 1.35; color: var(--ink); }
.offer p b { color: var(--red); }

.cta { background: var(--amber); color: var(--navy); display: grid; align-items: center; }
.cta .k { font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; letter-spacing: .02em; }
.cta .n { font-family: "Barlow C"; font-weight: 800; line-height: .95; letter-spacing: .005em; }
.cta .n small { font-size: .45em; font-weight: 700; margin-left: .4em; }
.cta p { line-height: 1.3; }
.cta .q { background: #fff; }
.cta .q img { width: 100%; height: auto; }
.ft { background: var(--navy); color: #DCE4EE; text-align: center; line-height: 1.35; }
.ft b { color: #fff; }
"""


def header(logo_mm: float) -> str:
    return f"""<div class="hdr">
      <img class="logo" src="anh/logo.png" alt="Logo HTP" style="width:{logo_mm}mm;height:{logo_mm}mm">
      <div class="nm"><b>Hưng Thành Phát Door</b><span>Xưởng cửa cuốn ở Cần Thơ từ 2005</span></div>
      <div class="hl"><span>Hotline / Zalo</span><b>{PHONE}<i>{PHONE2}</i></b></div>
    </div>
    <div class="strip">Cửa cuốn &nbsp;•&nbsp; Cửa kéo &nbsp;•&nbsp; Cửa nhôm kính &nbsp;•&nbsp; Motor &amp; phụ kiện</div>"""


def hero() -> str:
    return """<div class="hero">
      <div class="tx">
        <h1>Chỉ cọc 30%<br>lắp xong chạy thử<em>mới trả hết</em></h1>
        <p class="sub">Xưởng <b>tự sản xuất, tự lắp</b>, không qua trung gian. Cửa chạy thử,
          anh/chị nghiệm thu, ký nhận rồi mới trả phần còn lại.</p>
      </div>
      <figure><img src="anh/hero.jpg" alt="Cửa cuốn xưởng lắp cho nhà đang xây">
        <figcaption>Công trình thật của xưởng</figcaption></figure>
    </div>"""


def nums() -> str:
    return '<div class="nums">' + "".join(f"<div><b>{n}</b><span>{t}</span></div>" for n, t in NUMBERS) + "</div>"


def prods() -> str:
    return '<div class="prods">' + "".join(f"""
      <div class="pd"><div class="ph"><img src="anh/{img}" alt="{name}">
        <div class="tag"><small>Giá từ</small>{gia_tu(k)}đ/m²</div></div>
        <div class="bd"><h3>{name}</h3><p>{lines}</p></div></div>""" for img, name, lines, k in PRODUCTS) + "</div>"


def offer() -> str:
    if not OFFER:
        return ""
    when, what = OFFER
    return f'<div class="offer"><div class="bd">Ưu đãi</div><p><b>{when}:</b> {what}</p></div>'


def cta(note: str) -> str:
    return f"""<div class="cta">
      <div><div class="k">Gọi hoặc nhắn Zalo ngay</div><div class="n">{PHONE}<small>{PHONE2}</small></div><p>{note}</p></div>
      <div class="q"><img src="qr-zalo-khach.svg" alt="QR Zalo"></div>
    </div>"""


CTA_NOTE = "Chụp ô cửa gửi Zalo, <b>báo giá trong ngày</b>. Khảo sát, đo tận nơi miễn phí nội thành Cần Thơ."

# ── A5 hai mặt ──────────────────────────────────────────────────────────────
A5_CSS = BASE + """
@page { size: A4 landscape; margin: 0; }
/* 209.6mm: Edge tính vùng in 209,9mm, đúng 210mm sẽ đẩy ra trang trắng */
.sheet { width: 297mm; height: 209.6mm; background: #fff; margin: 0 auto; display: grid;
         grid-template-columns: 1fr 1fr; overflow: hidden; page-break-after: always; }
.sheet:last-of-type { page-break-after: auto; }
.a5 { display: flex; flex-direction: column; overflow: hidden; background: #fff; }
.pad { padding: 0 6mm; }
.hdr { padding: 4mm 6mm; } .hdr .nm b { font-size: 17pt; } .hdr .nm span { font-size: 6.6pt; }
.hdr .hl span { font-size: 6.5pt; } .hdr .hl b { font-size: 14pt; }
.strip { font-size: 9.6pt; padding: 1.6mm 0; }
.hero { grid-template-columns: 1fr 50mm; gap: 4mm; margin-top: 4mm; height: 53mm; }
.hero h1 { font-size: 30pt; }
.hero .sub { font-size: 8.4pt; line-height: 1.38; margin-top: 2.5mm; }
.hero figcaption { font-size: 6.4pt; padding: .8mm 1.6mm; }
.nums { margin-top: 4mm; padding: 2.6mm 0; }
.nums b { font-size: 21pt; } .nums span { font-size: 6.6pt; margin-top: .6mm; }
.prods { gap: 2.5mm; margin-top: 3.5mm; }
.pd .ph { height: 32mm; } .pd .bd { padding: 1.6mm 2mm 2mm; }
.pd .tag { font-size: 11.5pt; padding: 1mm 1.6mm; } .pd .tag small { font-size: 6.4pt; }
.pd h3 { font-size: 12.5pt; } .pd p { font-size: 6.6pt; margin-top: .6mm; }
.offer { margin-top: 3mm; } .offer .bd { font-size: 10pt; padding: 0 2.4mm; } .offer p { font-size: 7.8pt; padding: 1.8mm 2.4mm; }
.cta { margin-top: auto; grid-template-columns: 1fr 21mm; gap: 4mm; padding: 3mm 6mm; }
.cta .k { font-size: 9.5pt; } .cta .n { font-size: 30pt; margin-top: .4mm; } .cta p { font-size: 7.4pt; margin-top: 1mm; }
.cta .q { padding: 1mm; }
.ft { font-size: 6.6pt; padding: 1.8mm 4mm; }

/* mặt sau: bảng giá kiểu Á Châu Door */
.bt { display: flex; align-items: baseline; justify-content: space-between; margin-top: 3mm; }
.bt h2 { font-family: "Barlow C"; font-weight: 800; font-size: 21pt; color: var(--navy); text-transform: uppercase; line-height: 1; }
.bt span { font-size: 7pt; color: var(--red); font-weight: 700; text-align: right; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm; margin-top: 2.2mm; }
table { width: 100%; border-collapse: collapse; font-size: 7.2pt; }
th { background: var(--navy); color: #fff; font-family: "Barlow C"; font-weight: 700; text-transform: uppercase;
     font-size: 8.4pt; letter-spacing: .02em; padding: .9mm 1.4mm; text-align: left; }
th.r, td.p { text-align: right; }
td { padding: .5mm 1.4mm; border-bottom: 1px solid var(--line); }
tr:nth-child(even) td { background: var(--zebra); }
tr.g td { background: var(--amber-l); color: var(--navy); font-weight: 800; font-size: 7pt; text-transform: uppercase; letter-spacing: .02em; }
td.p { font-weight: 700; color: var(--navy); white-space: nowrap; }
td.p.lh { color: var(--red); font-weight: 600; }
table + table { margin-top: 2mm; }
.note { font-size: 6.5pt; line-height: 1.38; color: var(--red); margin-top: 2mm; }
.ck { margin-top: 2.5mm; background: var(--navy); color: #fff; padding: 2.2mm 3mm; display: grid; grid-template-columns: 1fr 1fr; gap: 1.2mm 3mm; }
.ck h4 { grid-column: 1 / -1; font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; color: var(--amber); font-size: 10pt; }
.ck div { font-size: 7.2pt; line-height: 1.3; padding-left: 4mm; position: relative; }
.ck div::before { content: "✓"; position: absolute; left: 0; color: var(--amber); font-weight: 800; }
.rv { margin-top: 2mm; font-size: 7.4pt; color: var(--ink); }
.rv .st { color: #F59E0B; letter-spacing: .05em; margin-right: 1.2mm; }
.rv span { color: var(--muted); }
.bcta { margin-top: auto; background: var(--amber); color: var(--navy); padding: 2.6mm 6mm; display: flex; align-items: center; justify-content: space-between; }
.bcta .k { font-family: "Barlow C"; font-weight: 800; text-transform: uppercase; font-size: 10pt; line-height: 1.1; }
.bcta .n { font-family: "Barlow C"; font-weight: 800; font-size: 24pt; line-height: 1; }
@media screen { .sheet { margin-top: 8mm; } }
"""


def gia_rows(groups) -> str:
    out = []
    for name, rows in groups:
        out.append(f'<tr class="g"><td colspan="2">{name}</td></tr>')
        for label, product, cn, mau in rows:
            v = F.gia(product, cn, mau, "KH")
            out.append(f'<tr><td>{label}</td><td class="p{" lh" if v == F.LIEN_HE else ""}">{v}</td></tr>')
    return "".join(out)


def keo_rows() -> str:
    out = []
    for m in F.CUA_KEO_MAU:
        co, kh = F.gia("cua_keo", "Có lá", m, "KH"), F.gia("cua_keo", "Không lá", m, "KH")
        out.append(f'<tr><td>{m}</td><td class="p{" lh" if co == F.LIEN_HE else ""}">{co}</td>'
                   f'<td class="p{" lh" if kh == F.LIEN_HE else ""}">{kh}</td></tr>')
    return "".join(out)


def front() -> str:
    return f"""
  <div class="a5">
    {header(13)}
    <div class="pad">{hero()}</div>
    <div class="pad">{nums()}</div>
    <div class="pad">{prods()}</div>
    <div class="pad">{offer()}</div>
    {cta(CTA_NOTE)}
    <div class="ft"><b>Xưởng &amp; showroom:</b> {ADDR} · {HOURS}</div>
  </div>"""


def back() -> str:
    ck = "".join(f"<div>{c}</div>" for c in CAM_KET)
    return f"""
  <div class="a5">
    {header(13)}
    <div class="pad">
      <div class="bt"><h2>Bảng giá cửa 2026</h2><span>Đơn giá đ/m², ĐÃ GỒM công lắp đặt<br>Chưa gồm VAT 10%</span></div>
      <div class="cols">
        <div>
          <table><tr><th>Cửa cuốn</th><th class="r">đ/m²</th></tr>{gia_rows(F.NHOM_CUON)}</table>
          <table><tr><th>Cửa kéo</th><th class="r">Có lá</th><th class="r">Không lá</th></tr>{keo_rows()}</table>
        </div>
        <div><table><tr><th>Cửa nhôm kính</th><th class="r">đ/m²</th></tr>{gia_rows(F.NHOM_KINH)}</table></div>
      </div>
      <p class="note">{NOTES}</p>
      <div class="ck"><h4>Cam kết của xưởng</h4>{ck}</div>
      <p class="rv"><span class="st">★★★★★</span>"Làm việc uy tín và bảo hành rõ ràng." <span>— Cương Trương Kim, đánh giá Google</span></p>
    </div>
    <div class="bcta"><div class="k">Gọi / Zalo báo giá<br>trong ngày</div><div class="n">{PHONE}</div></div>
    <div class="ft">{ADDR} · {HOURS}</div>
  </div>"""


def to_roi() -> str:
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>Tờ rơi cửa HTP (A5)</title><style>{A5_CSS}</style></head>
<body>
<section class="sheet">{front()}{front()}</section>
<section class="sheet">{back()}{back()}</section>
</body></html>
"""


# ── A4 dán tường ────────────────────────────────────────────────────────────
A4_CSS = BASE + """
@page { size: A4; margin: 0; }
.poster { width: 210mm; height: 296.6mm; background: #fff; margin: 0 auto; overflow: hidden; display: flex; flex-direction: column; }
.pad { padding: 0 9mm; }
.hdr { padding: 5mm 9mm; } .hdr .nm b { font-size: 25pt; } .hdr .nm span { font-size: 9pt; }
.hdr .hl span { font-size: 8.5pt; } .hdr .hl b { font-size: 21pt; }
.strip { font-size: 13.5pt; padding: 2.2mm 0; }
.hero { grid-template-columns: 1fr 72mm; gap: 6mm; margin-top: 5mm; height: 62mm; }
.hero h1 { font-size: 43pt; }
.hero .sub { font-size: 11.5pt; line-height: 1.38; margin-top: 3.5mm; }
.hero figcaption { font-size: 8.5pt; padding: 1.2mm 2.2mm; }
.nums { margin-top: 5mm; padding: 3.5mm 0; }
.nums b { font-size: 30pt; } .nums span { font-size: 9pt; margin-top: .8mm; }
.prods { gap: 4mm; margin-top: 5mm; }
.pd .ph { height: 33mm; } .pd .bd { padding: 2.2mm 3mm 3mm; }
.pd .tag { font-size: 16pt; padding: 1.4mm 2.2mm; } .pd .tag small { font-size: 8.5pt; }
.pd h3 { font-size: 17pt; } .pd p { font-size: 8.8pt; margin-top: .8mm; }
.offer { margin: 4mm 0 3mm; } .offer .bd { font-size: 14pt; padding: 0 3.5mm; } .offer p { font-size: 11pt; padding: 2.6mm 3.5mm; }
.cta { margin-top: auto; grid-template-columns: 1fr 34mm; gap: 6mm; padding: 4mm 9mm; }
.cta .k { font-size: 13pt; } .cta .n { font-size: 46pt; margin-top: .6mm; } .cta p { font-size: 10pt; margin-top: 1.4mm; }
.cta .q { padding: 1.6mm; }
.ft { font-size: 8.6pt; padding: 2mm 6mm; }
.tabs { height: 41mm; display: grid; grid-template-columns: repeat(8, 1fr); border-top: .4mm dashed #94A3B8; }
.tab { display: flex; align-items: center; justify-content: center; }
.tab + .tab { border-left: .4mm dashed #94A3B8; }
.tab div { writing-mode: vertical-rl; transform: rotate(180deg); text-align: center; line-height: 1.2; }
.tab span { display: block; font-size: 7pt; color: var(--muted); }
.tab b { display: block; font-family: "Barlow C"; font-weight: 800; font-size: 14pt; color: var(--navy); }
@media screen { .poster { margin-top: 8mm; } }
"""


def to_dan() -> str:
    tab = f'<div class="tab"><div><span>Cửa cuốn · kéo · nhôm kính</span><b>{PHONE}</b><span>HTP · Zalo</span></div></div>'
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>Tờ dán cửa HTP (A4)</title><style>{A4_CSS}</style></head>
<body>
<section class="poster">
  {header(19)}
  <div class="pad">{hero()}</div>
  <div class="pad">{nums()}</div>
  <div class="pad">{prods()}</div>
  <div class="pad">{offer()}</div>
  {cta(CTA_NOTE)}
  <div class="ft"><b>Xưởng &amp; showroom:</b> {ADDR} · {HOURS}</div>
  <div class="tabs">{tab * 8}</div>
</section>
</body></html>
"""


def pdf(html: Path, pages: int) -> Path:
    """HTML → PDF bằng Edge; báo lỗi nếu số trang sai (nội dung tràn sang trang sau)."""
    import fitz  # PyMuPDF
    out = html.with_suffix(".pdf")
    out.unlink(missing_ok=True)  # Edge can return without writing; a stale PDF must not pass the page check
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(tempfile.gettempdir()) / 'edge-pdf'}",
                    f"--print-to-pdf={out}", html.as_uri()], check=True, capture_output=True)
    n = fitz.open(out).page_count
    if n != pages:
        raise SystemExit(f"{out.name} ra {n} trang, cần {pages} — có phần bị tràn")
    return out


if __name__ == "__main__":
    anh()
    for name, html, pages in [("to-roi-cua-a5", to_roi(), 2), ("to-dan-cua-a4", to_dan(), 1)]:
        f = HERE / f"{name}.html"
        f.write_text(html, encoding="utf-8")
        print(f"wrote {pdf(f, pages)}")

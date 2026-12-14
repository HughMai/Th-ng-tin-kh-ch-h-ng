"""Catalog báo giá HTP — 5 trang A4, thiết kế lại 04/11/2026, sửa theo Hughie 10/11/2026.

Ý tưởng: cái nan cửa cuốn — thứ HTP chụp thật và bán — là hình duy nhất của cả
catalog: mỗi mục mở bằng một nan, giá nằm trên một nan. Màu và chữ theo thương hiệu HTP trên web:
xanh navy #0A2540 + vàng hổ phách #FBBF24, một họ chữ Inter (đã kèm trong fonts/).

Chạy:  PYTHONIOENCODING=utf-8 python generate.py
Ra:    catalog-htp.html → catalog-htp.pdf → trang/catalog-htp-trang-1..4.jpg (bản đầy đủ = bản gốc để sửa thiết kế)
       + 3 bản theo dòng sản phẩm, cùng code nên sửa một chỗ là cả 4 bản đổi theo:
       catalog-htp-cua-cuon.pdf (trang 1–3), catalog-htp-cua-keo.pdf, catalog-htp-nhom-kinh.pdf (1 trang)
       — bot Zalo gửi bản đúng với trang web khách xin báo giá (CRM app.py catalog_line).

Giá cửa cuốn đọc từ product/htp-crm/pricing.py (bảng KH).
Mẫu có trong CRM mà chưa có giá thì tự in "Liên hệ".
"""
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "product" / "htp-crm"))
sys.path.insert(0, str(HERE.parent))
import pricing as P  # noqa: E402  (chỉ đọc)
import gia_them as G  # noqa: E402

TIER = "KH"
LIEN_HE = "Liên hệ"
SRC_IMG, IMG = HERE / "anh-ai", HERE / "anh"   # ảnh AI gốc (PNG 1024px) → ảnh nén dùng trong catalog
PAGE_PHU_KIEN = 2  # trang motor, bình tích điện, khóa ngang — các ghi chú "xem trang N" đọc số này

HOTLINE = "0963 021 639"
ADDR = "235–237 (281 cũ) Võ Văn Kiệt, P. Bình Thủy, TP. Cần Thơ"
EMAIL = "hungthanhphat6688@gmail.com"
WEB = "hungthanhphat.vn"


# ── Số ──────────────────────────────────────────────────────────────────────
def full(v: int) -> str:
    return f"{v:,}".replace(",", ".")


def price(product: str, cong_nghe: str, mau: str) -> str:
    p = P.get_price(product, cong_nghe, mau, TIER)
    return LIEN_HE if p is None else full(p * 1000)


def them_rows(variants: list) -> list[tuple[str, str]]:
    """Dòng giá của gia_them.py; dòng chưa có giá (None) thì không in."""
    return [(m, full(v)) for m, kh, dl in variants if (v := G.gia(kh, dl, TIER)) is not None]


def options(product: str, cong_nghe: str | None = None) -> list[str]:
    """Danh sách mẫu đúng như form báo giá của CRM (để catalog không thiếu/thừa mẫu)."""
    f = P.DOOR_CONFIG[product]["fields"][1]
    opts = f["option_map"][cong_nghe] if cong_nghe else f["options"]
    return [o for o in opts if o]


def zem(mau: str) -> str:
    """'6zem' -> '0.6mm (6 zem)', '1.2ly' -> '1.2mm (1.2 ly)'."""
    if mau.endswith("zem"):
        n = mau[:-3]
        return f"0.{n}mm ({n} zem)"
    n = mau[:-2]
    mm = n if "." in n else f"{n}.0"
    return f"{mm}mm ({n} ly)"


# ── Ảnh ─────────────────────────────────────────────────────────────────────
def prep_images() -> None:
    """PNG AI 1024px → JPG 900px q88 (nhẹ PDF), và logo tròn nền trong suốt."""
    IMG.mkdir(exist_ok=True)
    for src in sorted(SRC_IMG.glob("*.png")):
        dst = IMG / f"{src.stem}.jpg"
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            im = Image.open(src).convert("RGB")
            # vài ảnh AI có nền xám nhạt → kéo nền về trắng cho liền với trang
            corners = [im.getpixel(p) for p in ((5, 5), (im.width - 6, 5), (5, im.height - 6), (im.width - 6, im.height - 6))]
            gain = [min(1.15, 255 / max(1, sorted(c[k] for c in corners)[2])) for k in range(3)]
            im = Image.merge("RGB", [ch.point(lambda v, g=g: min(255, round(v * g))) for ch, g in zip(im.split(), gain)])
            im.thumbnail((900, 900), Image.LANCZOS)
            im.save(dst, quality=88, optimize=True)
    # ảnh chụp mẫu nan thật (tach_nen.py) → bản 900px cho PDF nhẹ
    for src in sorted((HERE / "anh-mau").glob("*.jpg")):
        dst = IMG / f"mau-{src.stem}.jpg"
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            im = Image.open(src).convert("RGB")
            im.thumbnail((900, 900), Image.LANCZOS)
            im.save(dst, quality=88, optimize=True)
    logo = IMG / "logo-tron.png"
    if not logo.exists():
        im = Image.open(HERE / "logo.png").convert("RGBA")
        bbox = im.convert("L").point(lambda v: 255 if v > 60 else 0).getbbox()  # vòng tròn vàng
        x0, y0, x1, y1 = bbox
        side = max(x1 - x0, y1 - y0) + 8
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        im = im.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2))
        big = 4  # khử răng cưa mép tròn
        mask = Image.new("L", (im.width * big, im.height * big), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, mask.width - 1, mask.height - 1), fill=255)
        im.putalpha(mask.resize(im.size, Image.LANCZOS))
        im.resize((600, 600), Image.LANCZOS).save(logo)


def img(name: str, cls: str = "", alt: str = "") -> str:
    return f'<img class="{cls}" src="anh/{name}.jpg" alt="{alt}">'


def mau_img(name: str, cls: str) -> str:
    """Ảnh mẫu nan thật (bản 900px do prep_images tạo từ anh-mau/)."""
    return f'<img class="{cls}" src="anh/mau-{name}.jpg" alt="">' if (IMG / f"mau-{name}.jpg").exists() else ""


# ── Khối dùng chung ─────────────────────────────────────────────────────────
def foot(page: int, total: int) -> str:
    """Chân trang: một nan navy — cam kết, hotline, số trang (export dò "Trang i/n")."""
    return f"""
  <footer class="foot">
    <img src="anh/logo-tron.png" alt="">
    <span class="foot-c">Đặt cọc 30%, lắp đặt xong mới thanh toán · Sai vật tư đã cam kết, HTP bồi thường 100% giá trị hợp đồng</span>
    <span class="foot-h">Hotline / Zalo <b>{HOTLINE}</b></span>
  </footer>
  <div class="pnum">Hưng Thành Phát Door · {ADDR} · Hình ảnh mang tính minh họa · Trang {page}/{total}</div>"""


def cover(sub: str) -> str:
    """Bìa (đầu trang 1 của mọi bản catalog): tên, dòng sản phẩm, cam kết, showroom."""
    today = date.today().strftime("%d/%m/%Y")
    return f"""
  <header class="cover">
    <div class="cv-brand">HƯNG THÀNH PHÁT</div>
    <h1>BẢNG BÁO GIÁ</h1>
    <p class="cv-sub">{sub} — Sản xuất · Lắp đặt · Bảo hành tại Cần Thơ, từ 2005</p>
    <p class="cv-tag">Giá vật tư và công lắp đặt, áp dụng từ {today}, chưa gồm VAT</p>
  </header>
  <div class="promise">
    <p><b>Đặt cọc 30%, lắp đặt xong mới thanh toán.</b> Sai vật tư đã cam kết, HTP bồi thường
      100% giá trị hợp đồng.</p>
    <p class="addr">Showroom 235–237 (281 cũ) Võ Văn Kiệt<br>P. Bình Thủy, TP. Cần Thơ<br>{EMAIL} · {WEB}</p>
  </div>"""


def slat(title: str, aside: str = "") -> str:
    """Đầu mục: một nan cửa cuốn — thân navy, mép móc vàng ở trên."""
    a = f'<span class="slat-a">{aside}</span>' if aside else ""
    return f'<h2 class="slat"><span class="slat-t">{title}</span>{a}</h2>'


def notes(items: list[str], two: bool = False) -> str:
    return f'<ul class="notes{" two" if two else ""}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def price_rows(rows: list[tuple[str, str]], unit: str = "đ/m²") -> str:
    """Bảng giá của một sản phẩm: quy cách | đơn giá (căn phải, số đều cột)."""
    body = "".join(
        f'<tr><td>{label}</td><td class="pr{" ask" if p == LIEN_HE else ""}">'
        f'{"Liên hệ" if p == LIEN_HE else p}</td></tr>' for label, p in rows)
    return f'<table class="pt"><thead><tr><th>Quy cách</th><th class="pr">{unit}</th></tr></thead><tbody>{body}</tbody></table>'


SHUTTER = '<span class="shutter"><i></i><i></i><i></i></span>'  # nan nhỏ: sản phẩm chưa có ảnh


def item(name: str, bullets: list[str], rows_html: str, pic: str | None = None, extra: str = "") -> str:
    """Một sản phẩm kiểu "menu có ảnh đầu dòng": ảnh (hoặc nan nhỏ) | tên, đặc điểm, [extra], giá."""
    lead = (f'<div class="it-pic">{img(pic, alt=name)}</div>' if pic
            else f'<div class="it-pic mark">{SHUTTER}</div>')
    bl = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""
    <article class="it">
      {lead}
      <div class="it-b">
        <h3>{name}</h3>
        <ul class="it-d">{bl}</ul>
        {extra}{rows_html}
      </div>
    </article>"""


# ── Trang 1–2: cửa cuốn nhôm công nghệ Đức — ảnh chụp mẫu nan thật ───────────
DUC = P.CUON_DUC
# (mã in trên nan, ảnh trong anh-mau/, hãng · dòng, thông số đọc từ chữ in trên nan, tên mẫu trong CRM)
# Giá đọc từ pricing.py theo "tên mẫu trong CRM".
# ⚠ KV380R ↔ "KV 380" trong CRM là giả định.
DUC_MODELS = [
    ("KV380R", "kv380r", "Kovidoor", "", "KV 380"),
    ("KV422R", "kv422r", "Kovidoor", "", "KV 422 R"),
    ("KV432R", "kv432r", "Kovidoor", "", "KV 432 R"),
    ("KV468R", "kv468r", "Kovidoor", "", "KV 468 R"),
    ("MT5222R", "mt5222r", "Mitadoor · High class", "", "MT 5222 R"),
    ("KV412", "kv412", "Kovidoor", "", "KV412"),
    ("VIS 46R", "vis46r", "Mitadoor · Superior", "", "VIS 46R"),
    ("VIS 50R", "vis50r", "Mitadoor · High level", "", "VIS 50R"),
    ("X205R", "x205r", "Mitadoor · High level", "", "X205R"),
    ("SD5231", "sd5231", "Mitadoor · Deluxe 3.0", "", "SD5231"),
    ("MT502R", "mt502r", "Mitadoor", "", "MT502R"),
    ("CT5122", "ct5122", "Mitadoor", "", "CT5122"),
    ("OT70", "ot70", "Mitadoor", "Siêu kín, không lỗ thoáng", "OT70"),
    ("AL70", "al70", "Alumdoor", "Dày 0.7 – 0.8mm", "AL70"),
    ("AL503", "al503", "Alumdoor", "Dày 1.0 – 1.1mm", "AL503"),
    ("AL75", "al75", "Alumdoor", "Dày 1.2 – 1.4mm", "AL75 khe thoáng"),
    ("AL-VIP50", "alvip50", "Alumdoor", "Dày 1.5 – 1.8mm", "AL-VIP50"),
    ("B5", "b5", "OneDoor", "Nhôm 6063-T5 · dày tối đa 1.3mm", "B5"),
    ("B7", "b7", "OneDoor", "Nhôm 6063-T5 · dày tối đa 1.3mm", "B7"),
]
PER_PAGE1 = 10  # hai hàng 5 thẻ dưới bìa; 9 thẻ còn lại sang trang 2 (ô thứ 10 là ghi chú)


def duc_price(crm: str) -> str:
    return price("cua_cuon", DUC, crm)


def duc_card(code: str, pic: str, brand: str, spec: str, crm: str) -> str:
    p = duc_price(crm)
    goc, mat = mau_img(f"{pic}_goc", "goc"), mau_img(f"{pic}_mat", "mat")
    body = (f'<div class="c-img">{goc}</div><div class="c-mat">{mat}</div>' if goc
            else f'<div class="c-img only">{mat}</div>')
    bar = (f'<div class="c-p"><b>{p}</b> đ/m²</div>' if p != LIEN_HE
           else '<div class="c-p ask">Liên hệ báo giá</div>')
    return f"""
      <div class="card">
        <div class="c-h"><b>{code}</b><span>{brand}</span></div>
        {body}<div class="c-s">{spec}</div>{bar}
      </div>"""


def page1(n: int, total: int, sub: str = "Cửa cuốn · Cửa kéo · Cửa nhôm kính") -> str:
    cards = "".join(duc_card(*m) for m in DUC_MODELS[:PER_PAGE1])
    return f"""
<section class="page p1">{cover(sub)}
  {slat("Cửa cuốn nan nhôm công nghệ Đức", "Ảnh chụp mẫu nan thật · đ/m²")}
  <div class="cards">{cards}
  </div>
{foot(n, total)}
</section>"""


def page2(n: int, total: int) -> str:
    """9 thẻ Đức còn lại + motor & phụ kiện cửa cuốn (dùng cho mọi dòng cửa cuốn)."""
    cards = "".join(duc_card(*m) for m in DUC_MODELS[PER_PAGE1:])
    m = motor_list()
    # 9 thẻ → ô thứ 10 của lưới là ghi chú (mẫu không ảnh, không giá thì bỏ — Hughie 10/11/2026)
    ask = [m[0] for m in DUC_MODELS if duc_price(m[4]) == LIEN_HE]
    ghi_chu = ["Đơn giá là <b>giá vật tư + công lắp đặt</b>, chưa gồm VAT 10%."]
    if ask:
        ghi_chu.append(f"{', '.join(ask)} chưa có giá niêm yết, gọi hotline để được báo giá.")
    ghi_chu.append("Ghé showroom xem nan thật trước khi chọn mẫu.")
    return f"""
<section class="page p2">
  {slat("Cửa cuốn nan nhôm công nghệ Đức (tiếp)", "Kovidoor · Mitadoor · Alumdoor · OneDoor")}
  <div class="cards">{cards}
      <div class="card c-note">
        <div class="c-h"><b>Ghi chú</b><span>Mẫu nan Đức, đơn giá đ/m²</span></div>
        {notes(ghi_chu)}
      </div>
  </div>
  {slat("Motor &amp; phụ kiện cửa cuốn", "Dùng cho mọi dòng cửa cuốn")}
  <div class="menu">
    <div class="col">{m[0]}
    </div>
    <div class="col">{m[1]}{m[2]}
    </div>
  </div>
{foot(n, total)}
</section>"""


# ── Trang 3: cửa cuốn tấm liền + song ngang thép ────────────────────────────
TAM_LIEN = [
    ("Cửa cuốn tole Đài Loan", "Cửa cuốn công nghệ Đài Loan", "dailoan",
     ["Cửa cuốn tấm liền bằng tole, công nghệ Đài Loan.",
      "Giá mềm nhất trong các dòng cửa cuốn.",
      "Dùng tay kèm khóa ngang, hoặc gắn motor."]),
    # ảnh đầu dòng: ảnh minh họa cùng kiểu các mục khác; màu thật nằm ở dải ô màu (uc_swatches)
    ("Cửa cuốn công nghệ Úc", "Cửa cuốn công nghệ Úc", "uc",
     ["Tấm liền tole màu dày 5.2 zem.",
      "Hai loại tole: tole màu thường và tole blusc."]),
    ("Cửa cuốn Inox SUS 304", "Inox", "inox",
     ["Inox SUS 304, chống rỉ sét.",
      "Hợp nhà gần sông, gần biển."]),
]
# 5 mẫu tole Úc chụp thật (anh-mau/uc-*.jpg, cắt từ IMG_8146–8151 ngày 10/11/2026) = dải ô màu.
# Không ghi loại tole lên ảnh: chưa biết mẫu nào là tole blusc.
UC_SWATCHES = ["uc-2", "uc-1", "uc-3", "uc-4", "uc-5"]
# Dòng của gia_them.py mà catalog không in nữa (Hughie 10/11/2026) — bảng giá vẫn đọc.
BO_KHOI_CATALOG = {"Cửa cuốn tole mạ màu", "Cửa cuốn song ngang Inox"}


def uc_label(mau: str) -> str:
    return "Tole blusc 5.2 zem" if mau.endswith("blusc") else mau


def uc_swatches() -> str:
    imgs = "".join(mau_img(n, "") for n in UC_SWATCHES)
    return (f'<figure class="sw"><div class="sw-row">{imgs}</div>'
            f'<figcaption>Ảnh chụp mẫu tole Úc thật</figcaption></figure>') if imgs else ""


def tam_lien_crm() -> str:
    out = []
    for name, cn, pic, bullets in TAM_LIEN:
        mau = [m for m in options("cua_cuon", cn) if not m.startswith("DNC")]
        uc = "Úc" in cn
        rows = [(uc_label(m) if uc else zem(m), price("cua_cuon", cn, m)) for m in mau]
        out.append(item(name, bullets, price_rows(rows), pic, extra=uc_swatches() if uc else ""))
    return "".join(out)


def them_items(groups: list) -> str:
    """Sản phẩm của gia_them.py (TOLE, SONG_NGANG), trừ những dòng đã bỏ khỏi catalog."""
    return "".join(item(name, bullets, price_rows(them_rows(variants)), pic)
                   for name, pic, bullets, variants in groups if name not in BO_KHOI_CATALOG)


def page3(n: int, total: int) -> str:
    return f"""
<section class="page">
  {slat("Cửa cuốn tấm liền &amp; song ngang", "Tole · Úc · Inox 304 · Song ngang thép · đ/m²")}
  <div class="menu">
    <div class="col">{tam_lien_crm()}
    </div>
    <div class="col">{them_items(G.TOLE)}{them_items(G.SONG_NGANG)}
    </div>
  </div>
  {notes([
      "Đơn giá là <b>giá vật tư + công lắp đặt</b>, chưa gồm VAT 10%.",
      f"Motor, bình tích điện, khóa ngang tính riêng, xem trang {PAGE_PHU_KIEN}.",
  ])}
{foot(n, total)}
</section>"""


# ── Motor & phụ kiện cửa cuốn (in ở trang 2) + cửa kéo (trang 4) ──────────────
MOTOR_TIERS = [("Moto + rmoc 300kg", "300kg", "cửa dưới 12m²"),
               ("Moto + rmoc 400kg", "400kg", "cửa 12m² đến dưới 14,5m²"),
               ("Moto + rmoc 500kg", "500kg", "cửa từ 14,5m² trở lên")]
BINH = P.CUON_BATTERY_MODELS  # ô giá để trống, viết tay


def keo_table() -> str:
    rows = []
    for m in options("cua_keo"):
        co, khong = price("cua_keo", "Có lá", m), price("cua_keo", "Không lá", m)
        rows.append(f'<tr><td>Dày {zem(m)}</td>'
                    f'<td class="pr{" ask" if co == LIEN_HE else ""}">{co}</td>'
                    f'<td class="pr{" ask" if khong == LIEN_HE else ""}">{khong}</td></tr>')
    return ('<table class="pt"><thead><tr><th>Quy cách · đ/m²</th><th class="pr">Có lá</th>'
            f'<th class="pr">Không lá</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')


def motor_list() -> list[str]:
    # "Motor 300kg" đã nói sức nâng → dòng phụ chỉ ghi cỡ cửa (một dòng, trang 2 vừa khít)
    tiers = [(label.replace("Moto + rmoc ", "Motor "), area, P.motor_cost(label, TIER))
             for label, _kg, area in MOTOR_TIERS]
    tiers.append(("Motor Úc", "cửa cuốn Úc, mọi kích thước", P.motor_cost("Moto + rmoc Úc", TIER)))
    rows = "".join(f'<tr><td><b>{name}</b><span>{sub}</span></td><td class="pr">{full(v)}</td></tr>'
                   for name, sub, v in tiers)
    motors = item("Motor cửa cuốn",
                  ["Tính theo từng bộ cửa cuốn; tải motor chọn theo diện tích cửa.",
                   "Gồm motor (tời) và rmoc."],
                  f'<table class="pt"><thead><tr><th>Loại</th><th class="pr">đ/bộ</th></tr></thead><tbody>{rows}</tbody></table>',
                  "motor")
    # Bình tích điện: ô giá để trống, có dòng kẻ mảnh để viết giá tay (Hughie 10/11/2026)
    binh_rows = "".join(f'<tr><td>{b}</td><td class="pr write"><i></i></td></tr>' for b in BINH)
    binh = item("Bình tích điện", ["Lưu điện cho motor khi cúp điện."],
                f'<table class="pt"><thead><tr><th>Loại</th><th class="pr">đ/bộ</th></tr></thead><tbody>{binh_rows}</tbody></table>',
                "binh")
    khoa = item("Khóa ngang", ["Tính một lần cho cả đơn, không nhân diện tích."],
                price_rows([("Cửa cuốn tole", full(P.accessory_cost("Khóa ngang (tole)", TIER))),
                            ("Cửa cuốn công nghệ Úc", full(P.accessory_cost("Khóa ngang (Úc)", TIER)))], "đ/cái"),
                "khoa")
    return [motors, binh, khoa]


# ── Trang 4: cửa kéo + nhôm kính ─────────────────────────────────────────────
NHOM = [
    ("Nhôm Việt", "nk_cua_di", "Nhôm trong nước: phổ thông, bền, giá hợp lý."),
    ("Nhôm Nhập", "nk_cua_so", "Profile nhập khẩu, dày và chắc hơn."),
    ("Nhôm Maxpro", "nk_maxpro", "Hệ cao cấp, cách âm, cách nhiệt."),
    ("Cửa kính bản lề sàn", "nk_ban_le_san", "Kính cường lực, hợp mặt tiền shop."),
    ("Lan can cầu thang", "lan_can", "Tính theo m² mặt lan can."),
]


def nhom_items(group: list) -> str:
    return "".join(item(cn, [note], price_rows([(m, price("nhom_kinh", cn, m)) for m in options("nhom_kinh", cn)]), pic)
                   for cn, pic, note in group)


def keo_section() -> str:
    return f"""
  {slat("Cửa kéo", "Có lá · Không lá · đ/m²")}
  <div class="menu keo">
    <div class="col keo-pics">
      <figure>{img("keo_co_la", alt="Cửa kéo có lá")}<figcaption>Cửa kéo có lá</figcaption></figure>
      <figure>{img("keo_khong_la", alt="Cửa kéo không lá")}<figcaption>Cửa kéo không lá</figcaption></figure>
    </div>
    <div class="col">{keo_table()}
    </div>
  </div>"""


def nhom_section() -> str:
    return f"""
  {slat("Cửa nhôm kính", "Nhôm Việt · Nhôm Nhập · Maxpro · Kính · Lan can · đ/m²")}
  <div class="menu">
    <div class="col">{nhom_items(NHOM[:2])}
    </div>
    <div class="col">{nhom_items(NHOM[2:])}
    </div>
  </div>"""


def lap_dat_notes() -> str:
    return notes([
        "Đơn giá là <b>giá vật tư + công lắp đặt</b>, chưa gồm VAT 10%.",
        "Khảo sát, đo đạc <b>miễn phí</b> nội thành Cần Thơ. Số đo thực tế tại công trình là số chốt.",
    ])


def page4(n: int, total: int) -> str:
    return f"""
<section class="page">{keo_section()}{nhom_section()}
  {lap_dat_notes()}
{foot(n, total)}
</section>"""


def page_keo(n: int, total: int) -> str:
    """Bản catalog riêng cửa kéo: bìa + mục cửa kéo, một trang."""
    return f"""
<section class="page p1 solo">{cover("Cửa kéo")}{keo_section()}
  {lap_dat_notes()}
{foot(n, total)}
</section>"""


def page_nhom(n: int, total: int) -> str:
    """Bản catalog riêng nhôm kính: bìa + mục nhôm kính, một trang."""
    return f"""
<section class="page p1 solo">{cover("Cửa nhôm kính")}{nhom_section()}
  {lap_dat_notes()}
{foot(n, total)}
</section>"""


CSS = """
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("fonts/inter-latin.woff2") format("woff2");
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }
@font-face { font-family: "Inter"; font-weight: 100 900; font-display: block;
  src: url("fonts/inter-vietnamese.woff2") format("woff2");
  unicode-range: U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB; }
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
/* Chủ đề bảng hiệu vàng + chữ đỏ Hưng Thành Phát, một họ chữ Inter. */
:root { --red: #C81E1E; --red-dark: #991B1B; --amber: #FACC15; --amber-deep: #EAB308;
        --mist: #D6D3D1; --tint: #FEF3C7; --line: #E7E5E4;
        --ink: #1C1917; --text: #292524; --muted: #57534E; --paper: #fff;
        --fs-brand: 42pt; --fs-1: 25pt; --fs-2: 15pt; --fs-3: 11pt; --fs-4: 9pt; --fs-5: 7.5pt; }
body { font-family: "Inter", "Segoe UI", Arial, sans-serif; color: var(--text); background: #d9dde3;
       font-size: var(--fs-4); line-height: 1.4; font-variant-numeric: tabular-nums;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; background: var(--paper); margin: 0 auto; padding: 10mm 11mm 6mm;
        display: flex; flex-direction: column; page-break-after: always; overflow: hidden; }
.page:last-of-type { page-break-after: auto; }
img { display: block; }
b { font-weight: 700; color: var(--ink); }

/* ── Bìa: nền vàng, HƯNG THÀNH PHÁT đỏ lớn ở giữa trên cùng, dưới là BẢNG BÁO GIÁ ── */
.p1 { padding-top: 0; }
.cover { background: var(--amber); color: var(--ink); margin: 0 -11mm; padding: 8mm 11mm 7.5mm;
         border-bottom: 1.6mm solid var(--red); text-align: center; }
.cv-brand { font-size: var(--fs-brand); font-weight: 900; letter-spacing: .01em; line-height: 1.05;
            color: var(--red); text-transform: uppercase; }
.cover h1 { font-size: var(--fs-1); font-weight: 800; letter-spacing: .02em; line-height: 1.1;
            margin-top: 3mm; color: var(--ink); text-transform: uppercase; }
.cv-sub { font-size: var(--fs-3); font-weight: 600; color: var(--ink); margin: 2.5mm auto 0; line-height: 1.4; }
.cv-tag { font-size: var(--fs-4); font-weight: 500; color: var(--text); margin-top: 1mm; }

.promise { display: grid; grid-template-columns: 1.35fr 1fr; gap: 8mm; align-items: end; margin: 6mm 0 1mm; }
.promise p { font-size: var(--fs-3); line-height: 1.45; color: var(--text); }
.promise p.addr { font-size: var(--fs-4); color: var(--muted); text-align: right; white-space: nowrap; }
.p1 .c-img { height: 36mm; } .p1 .c-mat { height: 13mm; }
.p2 .c-img { height: 29mm; } .p2 .c-mat { height: 10mm; }

/* ── Nan: đầu mục — thân vàng, mép móc đỏ, chữ tiêu đề đỏ đậm ── */
.slat { display: flex; justify-content: space-between; align-items: center; gap: 6mm;
        background: var(--amber); color: var(--red); padding: 2.6mm 4mm 2.4mm; margin: 6mm 0 4mm;
        border-top: 1.4mm solid var(--red); font-weight: 700; }
.slat-t { font-size: var(--fs-2); font-weight: 800; letter-spacing: -.01em; color: var(--red); }
.slat-a { font-size: var(--fs-4); font-weight: 600; color: var(--ink); text-align: right; white-space: nowrap; }
.page > .slat:first-child { margin-top: 0; }

/* ── Thẻ mẫu nan Đức: 5 cột, không viền — ảnh trên giấy trắng, giá trên một nan vàng ── */
.cards { display: grid; grid-template-columns: repeat(5, 1fr); gap: 4.5mm 3.5mm; }
.card { display: flex; flex-direction: column; }
.c-h { display: flex; flex-direction: column; padding-bottom: 1mm; }
.c-h b { font-size: var(--fs-3); font-weight: 800; letter-spacing: -.01em; color: var(--ink); }
.c-h span { font-size: var(--fs-5); color: var(--muted); }
.c-img { height: 32mm; display: flex; align-items: center; justify-content: center; }
.c-img img { max-width: 100%; max-height: 100%; }
.c-img.only { height: 46mm; }
.c-img.only img { width: 100%; height: 100%; object-fit: cover; }
.c-mat { height: 12mm; overflow: hidden; margin-top: 1mm; }
.c-mat img { width: 100%; height: 100%; object-fit: cover; }
.c-s { font-size: var(--fs-5); color: var(--muted); min-height: 5mm; padding-top: 1mm; line-height: 1.25; }
.c-p { margin-top: auto; background: var(--amber); color: var(--ink); border-top: .9mm solid var(--red);
       padding: 1.6mm 2mm 1.5mm; font-size: var(--fs-5); font-weight: 600; }
.c-p b { color: var(--red); font-size: var(--fs-3); font-weight: 800; }
.c-p.ask { background: var(--tint); color: var(--red); border-top-color: var(--amber-deep); font-weight: 700; font-size: var(--fs-4); }
.card.c-note .notes { margin-top: 1mm; font-size: var(--fs-5); }

/* ── Danh sách kiểu thực đơn: 2 cột, ảnh đầu dòng, giá căn phải ── */
.menu { display: grid; grid-template-columns: 1fr 1fr; gap: 0 9mm; align-items: start; }
.it { display: grid; grid-template-columns: 21mm 1fr; gap: 4mm; margin-bottom: 5.5mm; break-inside: avoid; }
.it-pic { align-self: start; }
.it-pic img { width: 21mm; height: 21mm; object-fit: contain; }
.it-pic.mark { display: flex; justify-content: center; padding-top: 1.2mm; }
.shutter { display: flex; flex-direction: column; gap: .7mm; width: 16mm; }
.shutter i { display: block; height: 3.2mm; background: var(--amber); border-top: .9mm solid var(--red); }
.shutter i + i { border-top-color: var(--red-dark); }
.it h3 { font-size: var(--fs-3); font-weight: 800; color: var(--red); line-height: 1.25; letter-spacing: -.01em; }
.it-d { list-style: none; margin: 1mm 0 1.8mm; color: var(--muted); font-size: var(--fs-4); line-height: 1.38; }
/* mẫu tole Úc chụp thật: dải ô màu dưới phần mô tả — ô cao để thấy gân tole,
   viền mảnh để màu sáng không lẫn vào giấy */
.sw { margin: 0 0 2mm; }
.sw-row { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.5mm; }
.sw-row img { width: 100%; height: 15mm; object-fit: cover; border: 1px solid var(--mist); }
.sw figcaption { font-size: var(--fs-5); color: var(--muted); margin-top: .8mm; }

/* bảng giá (bảng thật nên được có kẻ dòng mảnh) */
table.pt { width: 100%; border-collapse: collapse; }
.pt th { text-align: left; font-size: var(--fs-5); font-weight: 600; color: var(--muted); padding: 0 0 .8mm;
         border-bottom: 1.5px solid var(--red); }
.pt td { padding: 1.15mm 0; border-bottom: 1px solid var(--line); font-size: var(--fs-4); vertical-align: baseline; }
.pt td span { display: block; font-size: var(--fs-5); color: var(--muted); }
.pr, .pt th.pr { text-align: right; white-space: nowrap; }
td.pr { font-weight: 800; color: var(--red); font-size: var(--fs-3); }
td.pr.ask { font-weight: 700; font-size: var(--fs-4); color: var(--red-dark); }
/* ô giá để trống, viết tay (bình tích điện) */
td.write { padding-top: 1.8mm; }
td.write i { display: inline-block; width: 28mm; height: 3.6mm; border-bottom: 1px dotted var(--muted); }

/* cửa kéo */
.keo-pics { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm; margin-bottom: 3mm; }
.keo-pics img { width: 100%; height: 30mm; object-fit: contain; }
.keo-pics figcaption { font-size: var(--fs-4); font-weight: 700; color: var(--ink); text-align: center; margin-top: 1mm; }
/* bản riêng cửa kéo: cả trang chỉ một mục → ảnh lớn ngang trang, bảng giá bên dưới */
.solo .menu.keo { grid-template-columns: 1fr; }
.solo .keo-pics img { height: 78mm; }

/* ghi chú: chữ thường, đầu dòng là một nan nhỏ — không khung bo góc */
.notes { list-style: none; margin-top: 3mm; font-size: var(--fs-4); color: var(--text); line-height: 1.4; }
.notes li { position: relative; padding-left: 6mm; }
.notes li + li { margin-top: .9mm; }
.notes.two { column-count: 2; column-gap: 9mm; }
.notes.two li { break-inside: avoid; margin: 0 0 .9mm; }
.notes li::before { content: ""; position: absolute; left: 0; top: 1.5mm; width: 3.6mm; height: 1.3mm;
                    background: var(--amber); border-top: .5mm solid var(--red); }

/* chân trang: một nan vàng */
.foot { margin-top: auto; display: flex; align-items: center; gap: 4mm; background: var(--amber); color: var(--ink);
        border-top: 1.2mm solid var(--red); padding: 2mm 4mm; font-size: var(--fs-4); }
.foot img { width: 8mm; height: 8mm; }
.foot-c { flex: 1; font-weight: 600; color: var(--ink); }
.foot-h { color: var(--ink); font-weight: 600; white-space: nowrap; }
.foot-h b { color: var(--red); font-size: var(--fs-3); font-weight: 800; margin-left: 1mm; }
.pnum { text-align: center; font-size: var(--fs-5); color: var(--muted); margin-top: 1.5mm; }
@media screen { .page { margin-top: 6mm; } }
"""


def build(pages: list) -> str:
    body = "\n".join(p(i, len(pages)) for i, p in enumerate(pages, 1))
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Bảng báo giá HTP</title>
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""


# Tên file → các trang. Bản đầy đủ là bản gốc; 3 bản theo dòng sản phẩm dùng lại đúng các trang/mục của nó.
# Tên bản dòng sản phẩm = catalog-htp-<line>, <line> khớp CATALOG_LINES trong CRM app.py và bot.js.
CATALOGS = {
    "catalog-htp": [page1, page2, page3, page4],
    "catalog-htp-cua-cuon": [lambda n, t: page1(n, t, "Cửa cuốn"), page2, page3],
    "catalog-htp-cua-keo": [page_keo],
    "catalog-htp-nhom-kinh": [page_nhom],
}


EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def export(html: Path, total: int) -> None:
    """HTML → PDF (Edge in) → JPG từng trang (gửi Zalo). Báo lỗi nếu trang nào tràn."""
    import subprocess
    import tempfile
    import fitz  # PyMuPDF

    name = html.stem
    pdf = HERE / f"{name}.pdf"
    try:  # PDF cũ đang mở (Foxit, Edge…) thì Edge không ghi đè được và im lặng giữ bản cũ
        pdf.unlink(missing_ok=True)
    except PermissionError:
        raise SystemExit(f"{pdf.name} đang mở trong trình đọc PDF — đóng file đó rồi chạy lại")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(tempfile.gettempdir()) / 'edge-pdf'}",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    if doc.page_count != total:
        raise SystemExit(f"{pdf.name} ra {doc.page_count} trang, cần {total} — có trang bị tràn sang trang sau")
    jpg_dir = HERE / "trang"
    jpg_dir.mkdir(exist_ok=True)
    for old in jpg_dir.glob(f"{name}-trang-*.jpg"):  # bản cũ có thể nhiều/ít trang hơn
        old.unlink()
    for i, page in enumerate(doc, 1):
        # chân trang ("Trang i/n") phải nằm trọn trong trang — không thì nội dung đã tràn
        hit = page.search_for(f"Trang {i}/{doc.page_count}")
        if not hit or hit[0].y1 > page.rect.height - 2:
            raise SystemExit(f"{pdf.name} trang {i} bị tràn — bớt nội dung hoặc thu nhỏ ảnh")
        page.get_pixmap(dpi=200).pil_save(jpg_dir / f"{name}-trang-{i}.jpg", quality=90)
    print(f"wrote {pdf} ({doc.page_count} trang) + {jpg_dir}")


if __name__ == "__main__":
    prep_images()
    for name, pages in CATALOGS.items():
        out = HERE / f"{name}.html"
        out.write_text(build(pages), encoding="utf-8")
        print(f"wrote {out}")
        export(out, len(pages))

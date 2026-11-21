"""Sinh bảng giá KH và ĐL (HTML in được) thẳng từ bảng giá của CRM.

Chạy:  PYTHONIOENCODING=utf-8 python generate.py

Không gõ giá bằng tay ở đây. Nguồn giá duy nhất là
``product/htp-crm/pricing.py`` — ba sửa giá trong CRM thì chạy lại file này,
bảng giá in ra tự khớp. Nếu gõ tay, sớm muộn hai nơi sẽ lệch nhau.
"""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "product" / "htp-crm"))
sys.path.insert(0, str(ROOT / "htp"))
import pricing as P  # noqa: E402  (chỉ ĐỌC — không sửa CRM từ đây)
import gia_them as G  # noqa: E402  (dòng mới 04/11/2026, chưa có trong CRM)

OUT = Path(__file__).resolve().parent
LIEN_HE = "Liên hệ"


def vnd(scaled: int | None) -> str:
    """Giá bảng (nghìn đ/m²) -> chuỗi đ/m² đầy đủ. 1450 -> '1.450.000'."""
    if scaled is None:
        return LIEN_HE
    return f"{scaled * 1000:,}".replace(",", ".")


def full(v: int) -> str:
    return f"{v:,}".replace(",", ".")


def price(product: str, cong_nghe: str, mau: str, tier: str) -> str:
    return vnd(P.get_price(product, cong_nghe, mau, tier))


def them(kh: int, dl: int | None, tier: str) -> str:
    """Dòng chưa có trong CRM (gia_them.py): giá đầy đủ đ/m², ĐL chưa có → Liên hệ."""
    v = G.gia(kh, dl, tier)
    return LIEN_HE if v is None else full(v)


# ── Cấu trúc bảng: (tiêu đề nhóm, ghi chú, [dòng]) ──
# Một dòng là (tên dòng, product, công nghệ, mẫu) — giá tra trong CRM —
# hoặc (tên dòng, None, giá KH, giá ĐL) — dòng mới trong gia_them.py.

def cua_cuon_groups():
    """Trang 1, cột trái: các dòng đã có trong CRM (+ DNC Series vào nhóm Úc)."""
    return [
        ("Công nghệ Đức", "Nan nhôm 2 lớp, cách âm — dòng bán chạy nhất",
         [(m, "cua_cuon", "Cửa cuốn công nghệ Đức", m)
          for m in ["KV 380", "KV 422 R", "KV 432 R", "KV 468 R", "CT 5222 R", "MT 5222 R"]]),
        ("Inox SUS 304", "Chống rỉ, hợp nhà gần sông / gần biển",
         [(m, "cua_cuon", "Inox", m) for m in ["6zem", "8zem"]]),
        ("Công nghệ Đài Loan", "Tấm liền, giá mềm nhất",
         [(m, "cua_cuon", "Cửa cuốn công nghệ Đài Loan", m) for m in ["6zem", "8zem", "1ly"]]),
        ("Công nghệ Úc", "Tấm liền — DNC Series đã gồm ray dẫn hướng, lô cuốn, giá đỡ",
         [(m, "cua_cuon", "Cửa cuốn công nghệ Úc", m)
          for m in ["Tole màu 5.2 zem", "Tole màu 5.2 zem blusc"]]
         + [(s[0], None, s[5], s[6]) for s in G.DNC_SERIES]),
    ]


def cua_cuon_moi_groups():
    """Trang 1, cột phải: tole mạ màu / sơn tĩnh điện / siêu trường, song ngang."""
    notes = {
        "Cửa cuốn tole mạ màu": "Bền, dùng tay hoặc motor — nhà kho, Kios",
        "Cửa cuốn tole sơn tĩnh điện": "Bền màu, chống trầy — kho, Kios, garage",
        "Cửa cuốn tole siêu trường": "Nhà xưởng, kho bãi, khu công nghiệp",
        "Cửa cuốn song ngang, mắc võng thép sơn tĩnh điện": "Thép sơn tĩnh điện — TTTM, ngân hàng",
        "Cửa cuốn song ngang Inox": "Inox 304 — TTTM, ngân hàng",
    }
    short = {"Cửa cuốn song ngang, mắc võng thép sơn tĩnh điện": "Song ngang thép sơn tĩnh điện"}
    return [(short.get(name, name.replace("Cửa cuốn ", "").capitalize()), notes[name],
             [(m, None, kh, dl) for m, kh, dl in variants])
            for name, _pic, _bullets, variants in G.TOLE + G.SONG_NGANG]


def nhom_kinh_groups():
    return [
        ("Nhôm Việt", "Nhôm trong nước — phổ thông",
         [(m, "nhom_kinh", "Nhôm Việt", m)
          for m in ["Cửa đi 1.2ly", "Cửa đi 1.4ly", "Cửa đi 2.0ly", "Cửa sổ 1.2ly",
                    "Cửa sổ 1.4ly", "Vách kính 1.2ly", "Vách kính 1.4ly"]]),
        ("Nhôm Nhập", "Profile nhập khẩu — dày, chắc hơn",
         [(m, "nhom_kinh", "Nhôm Nhập", m)
          for m in ["Cửa đi 1.4ly", "Cửa đi 2.0ly", "Cửa sổ 1.4ly", "Vách kính 1.4ly"]]),
        ("Nhôm Maxpro", "Hệ cao cấp — cách âm, cách nhiệt",
         [(m, "nhom_kinh", "Nhôm Maxpro", m) for m in ["Hệ 55", "Hệ 65", "Hệ 83"]]),
        ("Cửa kính bản lề sàn", "Kính cường lực, hợp mặt tiền shop",
         [(m, "nhom_kinh", "Cửa kính bản lề sàn", m) for m in ["10 ly", "12 ly"]]),
        ("Lan can cầu thang", "Tính theo m² mặt lan can",
         [(m, "nhom_kinh", "Lan can cầu thang", m)
          for m in ["Tay gỗ", "Tay nhôm 3D 2*2", "Tay nhôm 3D 3*3",
                    "Tay nhôm 3D 4*4", "Máng cover"]]),
    ]


CUA_KEO_MAU = ["6zem", "8zem", "1ly", "1.2ly", "1.4ly", "1.6ly"]


def rows_html(groups, tier) -> str:
    out = []
    for name, note, rows in groups:
        out.append(
            f'<tr class="grp"><td colspan="2"><span class="grp-name">{name}</span>'
            f'<span class="grp-note">{note}</span></td></tr>'
        )
        for label, product, cn, mau in rows:
            p = them(cn, mau, tier) if product is None else price(product, cn, mau, tier)
            cls = "p tbd" if p == LIEN_HE else "p"
            out.append(f'<tr><td class="mau">{label}</td><td class="{cls}">{p}</td></tr>')
    return "\n".join(out)


def cua_keo_html(tier) -> str:
    out = []
    for mau in CUA_KEO_MAU:
        co = price("cua_keo", "Có lá", mau, tier)
        khong = price("cua_keo", "Không lá", mau, tier)
        cc = ' class="p tbd"' if co == LIEN_HE else ' class="p"'
        kc = ' class="p tbd"' if khong == LIEN_HE else ' class="p"'
        out.append(f'<tr><td class="mau">{mau}</td><td{cc}>{co}</td><td{kc}>{khong}</td></tr>')
    return "\n".join(out)


def phukien_html(tier) -> str:
    motor = [("Moto + rmoc 300kg", "Cửa dưới 12m²"), ("Moto + rmoc 400kg", "Cửa 12 – 14,5m²"),
             ("Moto + rmoc 500kg", "Cửa từ 14,5m² trở lên"), ("Moto + rmoc Úc", "Mọi kích thước")]
    other = [("Khóa ngang (tole)", ""), ("Khóa ngang (Úc)", ""), ("Bình Tích Điện", "Cửa vẫn chạy khi cúp điện")]
    out = ['<tr class="grp"><td colspan="2"><span class="grp-name">Moto (tính theo từng bộ cửa cuốn)</span>'
           '<span class="grp-note">Hệ thống tự chọn tier theo diện tích cửa</span></td></tr>']
    for label, note in motor:
        n = f'<span class="sub">{note}</span>' if note else ""
        out.append(f'<tr><td class="mau">{label}{n}</td>'
                   f'<td class="p">{full(P.motor_cost(label, tier))}</td></tr>')
    out.append('<tr class="grp"><td colspan="2"><span class="grp-name">Phụ kiện khác</span>'
               '<span class="grp-note">Tính 1 lần cho cả đơn, không nhân diện tích</span></td></tr>')
    for label, note in other:
        n = f'<span class="sub">{note}</span>' if note else ""
        out.append(f'<tr><td class="mau">{label}{n}</td>'
                   f'<td class="p">{full(P.accessory_cost(label, tier))}</td></tr>')
    out.append('<tr class="grp"><td colspan="2"><span class="grp-name">Phụ kiện cửa kéo</span>'
               '<span class="grp-note">Lựa chọn thêm — tính theo mét hoặc theo bộ</span></td></tr>')
    for label, dvt, kh, dl in G.PHU_KIEN_KEO:
        p = them(kh, dl, tier)
        cls = "p tbd" if p == LIEN_HE else "p"
        out.append(f'<tr><td class="mau">{label}<span class="sub">Đơn vị: {dvt}</span></td>'
                   f'<td class="{cls}">{p}</td></tr>')
    return "\n".join(out)


def worked_example(tier) -> tuple[str, str]:
    """Ví dụ thật, số tính bằng chính hàm của CRM — không gõ tay."""
    ngang, cao = 3000, 2200
    unit = P.get_price("cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", tier)
    area = P.area_m2(ngang, cao)
    per_sqm, flat = P.get_surcharges("cua_cuon", "Cửa cuốn công nghệ Đức", area)
    door = P.line_total(unit, ngang, cao, per_sqm, flat)
    motor = P.motor_cost(P.resolve_motor_label("Moto + rmoc", area), tier)
    sub = door + motor
    vat = P.vat_amount(sub, True)
    body = f"""
      <div class="ex-row"><span>Cửa cuốn Đức KV 380 — {ngang}×{cao}mm = {area:.1f}m²</span><b>{full(door)}đ</b></div>
      <div class="ex-sub">{full(unit * 1000)}đ/m² × {area:.1f}m², đã gồm phụ phí cửa nhỏ {full(per_sqm)}đ/m²</div>
      <div class="ex-row"><span>Moto + rmoc 300kg (cửa dưới 12m²)</span><b>{full(motor)}đ</b></div>
      <div class="ex-row line"><span>Cộng tiền hàng</span><b>{full(sub)}đ</b></div>
      <div class="ex-row"><span>Thuế VAT 10%</span><b>{full(vat)}đ</b></div>
      <div class="ex-row total"><span>TỔNG CỘNG</span><b>{full(sub + vat)}đ</b></div>"""
    return body, full(sub + vat)


# ─────────────────────────── HTML ───────────────────────────

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Segoe UI", Tahoma, Arial, sans-serif; background: #e9e6e0; color: var(--ink);
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
:root {
  --ink: #16130d; --muted: #6f6757; --hair: #e2dccd;
  --accent: #b8912f; --accent-soft: #fbf6e9; --accent-line: #e6d7ad; --paper: #fffdf8;
}

.page { width: 210mm; height: 296.6mm; background: var(--paper); margin: 0 auto;
        padding: 13mm 14mm 10mm; display: flex; flex-direction: column;
        page-break-after: always; overflow: hidden; }
.page:last-of-type { page-break-after: auto; }

/* ── Đầu trang ── */
.top { display: flex; align-items: flex-start; gap: 6mm; padding-bottom: 4mm;
       border-bottom: 2px solid var(--accent); }
.top-l { flex: 1; }
.kicker { font-size: 7.5pt; letter-spacing: .2em; text-transform: uppercase; color: var(--accent); font-weight: 700; }
.brand { font-size: 20pt; font-weight: 800; letter-spacing: -.01em; line-height: 1.05; margin-top: 1mm; }
.tagline { font-size: 8.5pt; color: var(--muted); margin-top: 1.5mm; }
.top-r { text-align: right; }
.badge { display: inline-block; background: var(--accent); color: #fff; font-size: 10.5pt; font-weight: 800;
         letter-spacing: .06em; padding: 2mm 4mm; border-radius: 1mm; text-transform: uppercase; }
.badge-sub { font-size: 7.5pt; color: var(--muted); margin-top: 2mm; line-height: 1.5; }
.confid { margin-top: 1.2mm; font-size: 7pt; font-weight: 800; color: var(--accent);
          letter-spacing: .04em; text-transform: uppercase; }

/* ── Khối bảng ── */
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; margin-top: 5mm; }
.sec-h { display: flex; align-items: baseline; gap: 3mm; margin-bottom: 2.5mm; }
.sec-h h2 { font-size: 11pt; font-weight: 800; letter-spacing: .02em; text-transform: uppercase; }
.sec-h .rule { flex: 1; height: 1px; background: var(--accent-line); }
.sec-h .unit { font-size: 7pt; color: var(--muted); white-space: nowrap; }

table { width: 100%; border-collapse: collapse; font-size: 8.5pt; }
thead th { font-size: 7pt; text-transform: uppercase; letter-spacing: .1em; color: var(--muted);
           font-weight: 700; text-align: right; padding: 0 0 1.5mm; border-bottom: 1px solid var(--hair); }
thead th:first-child { text-align: left; }
tbody tr { border-bottom: 1px solid #f1ede2; }
td { padding: 1.15mm 0; vertical-align: baseline; }
td.mau { color: var(--ink); }
td.mau .sub { display: block; font-size: 7pt; color: var(--muted); margin-top: .3mm; }
td.p { text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; white-space: nowrap; }
td.p.tbd { color: var(--accent); font-weight: 700; font-size: 8pt; }
tr.grp td { padding: 2.4mm 0 1.2mm; border-bottom: 1px solid var(--accent-line); }
tr.grp .grp-name { font-size: 8pt; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; color: var(--accent); }
tr.grp .grp-note { display: block; font-size: 7pt; color: var(--muted); font-weight: 400;
                   text-transform: none; letter-spacing: 0; margin-top: .3mm; }

/* ── Cách tính + ví dụ ── */
.calc { margin-top: 3.5mm; display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }
.calc.one { grid-template-columns: 1fr; }
.rules2 { column-count: 2; column-gap: 7mm; }
.rules2 .rule-item { break-inside: avoid; }
.rules2 .rule-item + .rule-item { margin-top: 0; padding-top: 1.6mm; }
.box { background: var(--accent-soft); border: 1px solid var(--accent-line); border-radius: 1.5mm; padding: 4mm 4.5mm; }
.box h3 { font-size: 8.5pt; text-transform: uppercase; letter-spacing: .08em; color: var(--accent); margin-bottom: 2.5mm; }
.rule-item { font-size: 8pt; line-height: 1.42; color: #3c362c; display: flex; gap: 2mm; }
.rule-item + .rule-item { margin-top: 1.6mm; }
.rule-item .n { color: var(--accent); font-weight: 800; }
.rule-item b { color: var(--ink); }
.ex-row { display: flex; justify-content: space-between; gap: 3mm; font-size: 8pt; padding: 1.2mm 0; }
.ex-row b { font-variant-numeric: tabular-nums; white-space: nowrap; }
.ex-sub { font-size: 7pt; color: var(--muted); padding-bottom: 1mm; }
.ex-row.line { border-top: 1px solid var(--accent-line); margin-top: 1.5mm; padding-top: 2mm; }
.ex-row.total { border-top: 2px solid var(--accent); margin-top: 1.5mm; padding-top: 2mm;
                font-size: 10pt; font-weight: 800; color: var(--accent); }

/* ── QR Zalo (trang 3) ── */
.qr { margin-top: 6mm; display: flex; align-items: center; gap: 7mm; padding: 5mm 0;
      border-top: 1px solid var(--accent-line); border-bottom: 1px solid var(--accent-line); }
.qr img { width: 34mm; height: 34mm; image-rendering: pixelated; flex: none; }
.qr-t { font-size: 13pt; font-weight: 800; }
.qr-s { font-size: 9pt; line-height: 1.5; color: #3c362c; margin-top: 1.5mm; max-width: 120mm; }

/* ── Dải quy trình 4 bước ── */
.strip { margin-top: 6mm; display: grid; grid-template-columns: repeat(4, 1fr); gap: 4mm; }
.step { border-top: 2px solid var(--accent); padding-top: 2.5mm; }
.step .sn { display: block; font-size: 8pt; font-weight: 800; color: var(--accent); letter-spacing: .08em; }
.step b { display: block; font-size: 8.5pt; margin-top: .8mm; }
.step span:last-child { display: block; font-size: 7.5pt; line-height: 1.45; color: var(--muted); margin-top: 1mm; }

/* ── Chân trang ── */
.foot { margin-top: auto; padding-top: 3.5mm; border-top: 2px solid var(--accent);
        display: flex; justify-content: space-between; align-items: flex-end; gap: 5mm; }
.foot-l { font-size: 8pt; line-height: 1.55; color: var(--muted); }
.foot-l b { color: var(--ink); font-size: 9pt; }
.foot-r { text-align: right; }
.foot-phone { font-size: 15pt; font-weight: 800; letter-spacing: .01em; line-height: 1.1; }
.foot-note { font-size: 7pt; color: var(--muted); margin-top: 1mm; }
.pnum { font-size: 7pt; color: var(--muted); text-align: center; margin-top: 2mm; letter-spacing: .1em; }

@media screen { .page { box-shadow: 0 2px 18px rgba(0,0,0,.16); margin-top: 8mm; } }
@media print  { body { background: #fff; } }
"""

TAGLINE = "Sản xuất · Lắp đặt · Bảo hành — Cửa cuốn, Cửa kéo, Cửa nhôm kính"
ADDR = "235–237 (281 cũ) Võ Văn Kiệt, P. Bình Thủy, TP. Cần Thơ"


def head() -> str:
    badge = "Bảng giá"
    today = date.today().strftime("%d/%m/%Y")
    confid = ""
    unit_line = "<br>Đơn vị: đồng / m²"
    return f"""
  <div class="top">
    <div class="top-l">
      <div class="kicker">Xưởng cửa Cần Thơ · từ 2005</div>
      <div class="brand">HƯNG THÀNH PHÁT</div>
      <div class="tagline">{TAGLINE}</div>
    </div>
    <div class="top-r">
      <div class="badge">{badge}</div>
      <div class="badge-sub">Áp dụng từ {today}{unit_line}</div>
      {confid}
    </div>
  </div>"""


def foot(page_no: int, total: int) -> str:
    extra = "Giá chưa gồm VAT. Giá có thể thay đổi theo thời điểm báo giá."
    return f"""
  <div class="foot">
    <div class="foot-l">
      <b>{ADDR}</b><br>
      08:00–17:30, Thứ 2 – Thứ 7 · hungthanhphat.vn · Zalo: 0913 574 077<br>
      {extra}
    </div>
    <div class="foot-r">
      <div class="foot-phone">0913 574 077</div>
      <div class="foot-note">Gọi hoặc nhắn Zalo để khảo sát</div>
    </div>
  </div>
  <div class="pnum">Trang {page_no}/{total}</div>"""


def _table(title: str, unit: str, head_cells: str, body: str, top: str = "") -> str:
    style = f' style="margin-top:{top}"' if top else ""
    return f"""
      <div class="sec-h"{style}><h2>{title}</h2><span class="rule"></span><span class="unit">{unit}</span></div>
      <table>
        <thead><tr>{head_cells}</tr></thead>
        <tbody>
{body}
        </tbody>
      </table>"""


def _rule(n: str, html: str) -> str:
    return f'<div class="rule-item"><span class="n">{n}</span><span>{html}</span></div>'


def build(tier: str) -> str:
    ex_body, _ = worked_example(tier)
    title = "HTP — Bảng giá"
    total = 3
    lien_he_note = ("Dòng ghi <b>Liên hệ</b> là hàng đặt riêng, chưa có giá cố định "
                    "trong bảng — gọi để báo giá theo đơn.")
    mau_dg = "<th>Mẫu</th><th>Đơn giá</th>"
    cach_tinh = "".join([
        _rule("1", "<b>Diện tích</b> = ngang (m) × cao (m). Ví dụ 3m × 2,2m = 6,6m²."),
        _rule("2", "<b>Tiền cửa</b> = đơn giá trong bảng × diện tích."),
        _rule("3", "<b>Phụ phí cửa nhỏ</b> — cửa càng nhỏ càng tốn công trên mỗi m²: dưới 5m² cộng "
                   "<b>40.000đ/m²</b>, từ 5 đến dưới 8m² cộng <b>20.000đ/m²</b>, từ 8m² trở lên không "
                   "cộng. <b>Cửa nhôm kính không áp dụng.</b>"),
        _rule("4", "<b>Cửa cuốn công nghệ Úc</b> (gồm DNC Series) dưới 8m² cộng thêm <b>600.000đ</b> "
                   "một cửa. <b>Tole mạ màu, sơn tĩnh điện, siêu trường, song ngang</b> dưới 8m² cộng "
                   f"thêm <b>{full(G.PHU_PHI_NHO)}đ</b> một cửa."),
        _rule("5", "<b>VAT 10%</b> cộng trên tổng tiền hàng, nếu anh/chị cần xuất hóa đơn."),
    ])
    can_biet = "".join([
        _rule("·", "Giá trên là <b>giá vật tư + công lắp</b>, chưa gồm VAT."),
        _rule("·", lien_he_note),
        _rule("·", "<b>Khảo sát miễn phí nội thành.</b> Số đo thực tế đo tại nhà mới là số chốt — "
                   "báo giá theo số khách đọc qua điện thoại chỉ là tạm tính."),
        _rule("·", "<b>Đặt cọc 30%, lắp đặt xong mới thanh toán.</b> Sai vật tư đã cam kết, "
                   "HTP bồi thường 100% giá trị hợp đồng."),
    ])
    vi_sao = "".join([
        _rule("·", "<b>Xưởng thật ngay Bình Thủy, làm nghề từ 2005.</b> Bên em tự khảo sát, tự sản "
                   "xuất, tự lắp — không qua trung gian, không thuê thợ ngoài."),
        _rule("·", "<b>Bồi thường 100%</b> giá trị hợp đồng nếu sai vật tư đã cam kết. Mỗi cửa giao "
                   "kèm giấy CO/CQ."),
        _rule("·", "<b>Báo giá chi tiết trước khi làm</b> — đúng con số đó, không phát sinh giữa chừng."),
        _rule("·", "<b>21 năm, hơn 500 công trình</b> khắp Cần Thơ và các tỉnh miền Tây."),
    ])
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>

<!-- ══════════ TRANG 1 — cửa cuốn ══════════ -->
<section class="page">
{head()}
  <div class="cols">
    <div>{_table("Cửa cuốn", "đ/m²", mau_dg, rows_html(cua_cuon_groups(), tier))}
    </div>
    <div>{_table("Cửa cuốn (tiếp)", "đ/m²", mau_dg, rows_html(cua_cuon_moi_groups(), tier))}
    </div>
  </div>
  <div class="calc one">
    <div class="box"><h3>Cách tính tiền</h3><div class="rules2">{cach_tinh}</div></div>
  </div>
{foot(1, total)}
</section>

<!-- ══════════ TRANG 2 — cửa kéo, phụ kiện, nhôm kính ══════════ -->
<section class="page">
{head()}
  <div class="cols">
    <div>{_table("Cửa kéo", "đ/m²", "<th>Mẫu</th><th>Có lá</th><th>Không lá</th>", cua_keo_html(tier))}
      {_table("Phụ kiện", "đ / bộ · cái · mét", "<th>Hạng mục</th><th>Đơn giá</th>", phukien_html(tier), top="6mm")}
    </div>
    <div>{_table("Cửa nhôm kính", "đ/m²", mau_dg, rows_html(nhom_kinh_groups(), tier))}
    </div>
  </div>
{foot(2, total)}
</section>

<!-- ══════════ TRANG 3 — ví dụ, cần biết, vì sao ══════════ -->
<section class="page">
{head()}
  <div class="calc">
    <div class="box"><h3>Ví dụ một đơn thật</h3>
{ex_body}
    </div>
    <div class="box"><h3>Cần biết trước khi đặt</h3>{can_biet}</div>
  </div>
  <div class="calc one">
    <div class="box"><h3>Vì sao nên chọn Hưng Thành Phát</h3>{vi_sao}</div>
  </div>

  <div class="qr">
    <img src="qr-zalo.png" alt="Mã QR Zalo 0913 574 077">
    <div>
      <div class="qr-t">Quét mã để nhắn Zalo cho xưởng</div>
      <div class="qr-s">Gửi ảnh chỗ cần làm cửa và kích thước ngang × cao — bên em gọi lại tư vấn
        và hẹn ngày khảo sát. Hoặc gọi thẳng <b>0913 574 077</b>.</div>
    </div>
  </div>

  <div class="strip">
    <div class="step"><span class="sn">01</span><b>Tư vấn</b>
      <span>Gọi hoặc nhắn Zalo, nói rõ nhu cầu và ngân sách.</span></div>
    <div class="step"><span class="sn">02</span><b>Khảo sát &amp; báo giá</b>
      <span>Thợ qua đo tận nơi, báo giá chi tiết từng hạng mục.</span></div>
    <div class="step"><span class="sn">03</span><b>Sản xuất &amp; lắp đặt</b>
      <span>Làm tại xưởng, lắp đúng ngày đã hẹn.</span></div>
    <div class="step"><span class="sn">04</span><b>Nghiệm thu &amp; bàn giao</b>
      <span>Lắp đặt xong, kiểm tra, ký nhận rồi mới thanh toán.</span></div>
  </div>
{foot(3, total)}
</section>

</body>
</html>
"""


EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def export(html: Path) -> None:
    """HTML → PDF bằng Edge (như catalog). Báo lỗi nếu trang nào tràn: chân trang
    "Trang i/n" phải nằm trọn trong trang, không thì nội dung đã bị cắt."""
    import subprocess
    import tempfile
    import fitz  # PyMuPDF

    pdf = html.with_suffix(".pdf")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(tempfile.gettempdir()) / 'edge-pdf'}",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    for i, page in enumerate(doc, 1):
        hit = page.search_for(f"Trang {i}/{doc.page_count}")
        if not hit or hit[0].y1 > page.rect.height - 2:
            raise SystemExit(f"{pdf.name}: trang {i} bị tràn")
    print(f"wrote {pdf.name} ({doc.page_count} trang)")


if __name__ == "__main__":
    for tier, name in (("KH", "bang-gia-khach-le.html"), ("DL", "bang-gia-dai-ly.html")):
        (OUT / name).write_text(build(tier), encoding="utf-8")
        print(f"wrote {name}")
        export(OUT / name)

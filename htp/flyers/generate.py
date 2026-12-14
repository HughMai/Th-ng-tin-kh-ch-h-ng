"""Sinh tờ rơi A5 hai mặt (2 tờ trên một khổ A4 ngang, in 2 mặt).

Chạy:  PYTHONIOENCODING=utf-8 python generate.py

Mặt trước = chào hàng. Mặt sau = bảng giá khách lẻ.

Hai điều quan trọng:

1. Giá ở mặt sau lấy thẳng từ ``product/htp-crm/pricing.py`` — không gõ tay.
   Ba sửa giá trong CRM thì chạy lại file này, tờ rơi tự khớp.

2. Hai tờ trên mỗi khổ A4 **giống hệt nhau**. Nhờ vậy in 2 mặt kiểu nào —
   lật cạnh dài hay cạnh ngắn — mặt trước vẫn khớp đúng mặt sau. Nếu sau này
   sửa cho hai tờ khác nhau, in 2 mặt sẽ bị lệch mặt.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "product" / "htp-crm"))
import pricing as P  # noqa: E402

OUT = Path(__file__).resolve().parent
LIEN_HE = "Liên hệ"

# Hai bản: giá khách lẻ và giá đại lý. Hai tờ giống hệt nhau, chỉ khác con số —
# không đóng dấu phân loại lên giấy (Hughie, 2026-08-11): nhìn giá là biết bản nào.
BAN = [("KH", "to-roi-khach-le"), ("DL", "to-roi-dai-ly")]
# Số gọi, số thứ hai và QR Zalo theo bản: khách lẻ dùng hotline 0974 (13/12/2026), đại lý giữ đường dây đại lý.
ZALO = {"KH": ("0974 387 181", "0963 021 639", "qr-zalo-khach.svg"),
        "DL": ("0913 574 077", "", "qr-zalo.svg")}


def gia(product: str, cong_nghe: str, mau: str, tier: str) -> str:
    v = P.get_price(product, cong_nghe, mau, tier)
    return LIEN_HE if v is None else f"{v * 1000:,}".replace(",", ".")


# ── Icon: vẽ bằng nét, không dùng ảnh — in ra sắc ở mọi khổ ──
ICON_CUON = """<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6"
  stroke-linecap="round"><rect x="6" y="6" width="28" height="6" rx="2"/>
  <path d="M8 17h24M8 22h24M8 27h24M8 32h24"/><path d="M6 14v20M34 14v20"/></svg>"""

ICON_KEO = """<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6"
  stroke-linecap="round"><rect x="6" y="7" width="28" height="26" rx="1.5"/>
  <path d="M6 7l28 26M34 7L6 33M20 7v26"/></svg>"""

ICON_KINH = """<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6"
  stroke-linecap="round"><rect x="6" y="6" width="28" height="28" rx="1.5"/>
  <path d="M20 6v28M6 20h28"/></svg>"""

PROMISES = [
    ("Sai vật tư — bồi thường 100%", "Đúng vật tư đã cam kết. Mỗi cửa kèm giấy CO/CQ."),
    ("Đặt cọc 30%", "Lắp đặt xong, nghiệm thu rồi mới thanh toán phần còn lại."),
    ("Báo giá trước, không phát sinh", "Chốt con số nào làm đúng con số đó."),
]

LINES = [
    (ICON_CUON, "Cửa cuốn", "Đức · Sơn tĩnh điện · Inox 304"),
    (ICON_KEO, "Cửa kéo", "Đài Loan · Có lá / không lá"),
    (ICON_KINH, "Nhôm kính", "Cửa đi · Cửa sổ · Vách kính"),
]

# ── Bảng giá mặt sau: (tên nhóm, [(nhãn dòng, product, công nghệ, mẫu)]) ──
NHOM_CUON = [
    ("Công nghệ Đức", [(m, "cua_cuon", "Cửa cuốn công nghệ Đức", m)
                       for m in ["KV 380", "KV 422 R", "KV 432 R", "KV 468 R",
                                 "CT 5222 R", "MT 5222 R"]]),
    ("Inox SUS 304", [(m, "cua_cuon", "Inox", m) for m in ["6zem", "8zem"]]),
    ("Công nghệ Đài Loan", [(m, "cua_cuon", "Cửa cuốn công nghệ Đài Loan", m)
                            for m in ["6zem", "8zem", "1ly"]]),
    ("Công nghệ Úc", [(m, "cua_cuon", "Cửa cuốn công nghệ Úc", m)
                      for m in ["Tole màu 5.2 zem", "Tole màu 5.2 zem blusc"]]),
]

NHOM_KINH = [
    ("Nhôm Việt", [(m, "nhom_kinh", "Nhôm Việt", m)
                   for m in ["Cửa đi 1.2ly", "Cửa đi 1.4ly", "Cửa đi 2.0ly", "Cửa sổ 1.2ly",
                             "Cửa sổ 1.4ly", "Vách kính 1.2ly", "Vách kính 1.4ly"]]),
    ("Nhôm Nhập", [(m, "nhom_kinh", "Nhôm Nhập", m)
                   for m in ["Cửa đi 1.4ly", "Cửa đi 2.0ly", "Cửa sổ 1.4ly", "Vách kính 1.4ly"]]),
    ("Nhôm Maxpro", [(m, "nhom_kinh", "Nhôm Maxpro", m) for m in ["Hệ 55", "Hệ 65", "Hệ 83"]]),
    ("Cửa kính bản lề sàn", [(m, "nhom_kinh", "Cửa kính bản lề sàn", m) for m in ["10 ly", "12 ly"]]),
    ("Lan can cầu thang", [(m, "nhom_kinh", "Lan can cầu thang", m)
                           for m in ["Tay gỗ", "Tay nhôm 3D 2*2", "Tay nhôm 3D 3*3",
                                     "Tay nhôm 3D 4*4", "Máng cover"]]),
]

CUA_KEO_MAU = ["6zem", "8zem", "1ly", "1.2ly", "1.4ly", "1.6ly"]

CSS = """
@page { size: A4 landscape; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --ink: #16130d; --paper: #fffdf8; --muted: #6f6757;
  --gold: #b8912f; --gold-br: #d8b458; --gold-line: #e7d8ae; --hair: #efe9db;
}
body { font-family: "Segoe UI", Tahoma, Arial, sans-serif; color: var(--ink); background: #e9e6e0;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }

/* Hai tờ A5 dọc cạnh nhau trên A4 ngang. 209.6mm chứ không phải 210mm —
   trình duyệt tính vùng in là 209,9mm, đúng 210mm sẽ đẩy ra trang trắng. */
.sheet { width: 297mm; height: 209.6mm; background: var(--paper); margin: 0 auto;
         display: grid; grid-template-columns: 1fr 1fr; overflow: hidden;
         page-break-after: always; }
.sheet:last-of-type { page-break-after: auto; }
.flyer { padding: 6.5mm 7.5mm 5mm; display: flex; flex-direction: column;
         border-right: 1px dashed #d8d2c4; }
.flyer:last-child { border-right: 0; }

/* ══════ MẶT TRƯỚC ══════ */
.head { background: var(--ink); color: #fff; border-radius: 2mm; padding: 4.5mm 5mm 4mm;
        text-align: center; }
.head .kicker { font-size: 6.8pt; letter-spacing: .22em; text-transform: uppercase; color: var(--gold-br); font-weight: 700; }
.head .brand { font-size: 19pt; font-weight: 800; letter-spacing: .005em; line-height: 1.05; margin-top: 1.5mm; }
.head .grule { width: 22mm; height: 1.6px; background: var(--gold-br); margin: 2.5mm auto 2mm; }
.head .tag { font-size: 7.6pt; color: #cfc7b6; letter-spacing: .02em; }

.hero { text-align: center; margin-top: 5mm; }
.hero h1 { font-size: 17pt; font-weight: 800; line-height: 1.2; letter-spacing: -.015em; }
.hero h1 em { font-style: normal; color: var(--gold); }
.hero p { font-size: 8.2pt; line-height: 1.45; color: var(--muted); margin-top: 2.5mm; }

.promises { margin-top: 4.5mm; }
.pr { display: flex; gap: 3mm; align-items: flex-start; }
.pr + .pr { margin-top: 3mm; }
.pr .tick { flex: 0 0 5mm; width: 5mm; height: 5mm; border-radius: 50%; background: var(--gold);
            color: #fff; font-size: 7pt; font-weight: 800; display: flex; align-items: center;
            justify-content: center; margin-top: .3mm; }
.pr b { display: block; font-size: 9.2pt; line-height: 1.3; }
.pr span.d { display: block; font-size: 7.6pt; line-height: 1.4; color: var(--muted); margin-top: .8mm; }

.lines { margin-top: 4.5mm; padding: 4mm 0; border-top: 1px solid var(--gold-line);
         border-bottom: 1px solid var(--gold-line);
         display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; text-align: center; }
.ln svg { width: 9mm; height: 9mm; color: var(--gold); display: block; margin: 0 auto 1.5mm; }
.ln b { font-size: 8.4pt; font-weight: 800; letter-spacing: .02em; display: block; }
.ln span { font-size: 6.9pt; line-height: 1.35; color: var(--muted); display: block; margin-top: .8mm; }

.flip { margin-top: 2.5mm; text-align: center; font-size: 7.6pt; color: var(--gold);
        font-weight: 700; letter-spacing: .04em; }
.lead { margin-top: 2mm; text-align: center; font-size: 7.4pt; color: var(--muted); line-height: 1.45; }
.lead b { color: var(--ink); }

.cta { margin-top: auto; background: var(--ink); border-radius: 2mm; padding: 4mm 5mm;
       display: flex; gap: 4.5mm; align-items: center; color: #fff; }
.cta .qbox { flex: 0 0 25mm; background: #fff; border-radius: 1.2mm; padding: 1.5mm; }
.cta .qbox img { width: 22mm; height: 22mm; display: block; }
.cta .r { flex: 1; }
.cta .lbl { font-size: 6.8pt; letter-spacing: .18em; text-transform: uppercase; color: var(--gold-br); font-weight: 700; }
.cta .phone { font-size: 19pt; font-weight: 800; letter-spacing: .01em; line-height: 1.15; margin-top: .8mm; }
.cta .note { font-size: 7.4pt; line-height: 1.45; color: #cfc7b6; margin-top: 1.5mm; }
.cta .note b { color: #fff; }

.foot { margin-top: 3mm; display: flex; align-items: flex-end; gap: 3mm; }
.foot .info { flex: 1; font-size: 7pt; line-height: 1.5; color: var(--muted); }
.foot .info b { color: var(--ink); }
.foot .proof { display: block; margin-top: 1mm; color: var(--gold); font-weight: 700;
               font-size: 6.6pt; letter-spacing: .08em; text-transform: uppercase; }
.foot .q2 { flex: 0 0 17mm; text-align: center; }
.foot .q2 img { width: 17mm; height: 17mm; display: block; }
.foot .q2 span { display: block; font-size: 5.6pt; color: #8d8474; margin-top: .6mm; line-height: 1.25; }

/* ══════ MẶT SAU — BẢNG GIÁ ══════ */
.bhead { background: var(--ink); color: #fff; border-radius: 2mm; padding: 3mm 4.5mm;
         display: flex; align-items: center; justify-content: space-between; gap: 3mm; }
.bhead .t { font-size: 12.5pt; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; }
.bhead .t span { display: block; font-size: 6.6pt; font-weight: 700; letter-spacing: .2em;
                 color: var(--gold-br); text-transform: uppercase; margin-bottom: .8mm; }
.bhead .u { text-align: right; font-size: 7pt; line-height: 1.5; color: #cfc7b6; }
.bhead .u b { color: #fff; display: block; font-size: 8pt; }

.bcols { margin-top: 3.5mm; display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
.sech { display: flex; align-items: center; gap: 2.5mm; margin-bottom: 1.5mm; }
.sech h2 { font-size: 8.6pt; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; }
.sech .r { flex: 1; height: 1px; background: var(--gold-line); }
.gtab { width: 100%; border-collapse: collapse; font-size: 7pt; }
.gtab tr { border-bottom: 1px solid var(--hair); }
.gtab td { padding: .45mm 0; }
.gtab td.p { text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; white-space: nowrap; }
.gtab td.p.tbd { color: var(--gold); font-size: 7pt; }
.gtab tr.g td { padding: 1.2mm 0 .4mm; border-bottom: 1px solid var(--gold-line);
                font-size: 7.2pt; font-weight: 800; color: var(--gold);
                text-transform: uppercase; letter-spacing: .05em; }
.gtab thead th { font-size: 6.4pt; text-transform: uppercase; letter-spacing: .1em; color: var(--muted);
                 font-weight: 700; text-align: right; padding-bottom: 1mm; border-bottom: 1px solid var(--hair); }
.gtab thead th:first-child { text-align: left; }

.bnote { margin-top: 3.5mm; border-top: 1px solid var(--gold-line); padding-top: 2.5mm; }
.bnote h3 { font-size: 7.4pt; font-weight: 800; text-transform: uppercase; letter-spacing: .08em;
            color: var(--gold); margin-bottom: 2mm; }
.bngrid { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm 5mm; }
.bn { display: flex; gap: 2mm; font-size: 6.9pt; line-height: 1.38; color: #3c362c; }

.bn .n { color: var(--gold); font-weight: 800; }
.bn b { color: var(--ink); }

.bfoot { margin-top: auto; padding-top: 3.5mm; border-top: 2px solid var(--ink);
         display: flex; align-items: flex-end; justify-content: space-between; gap: 4mm; }
.bfoot .l { font-size: 7pt; line-height: 1.5; color: var(--muted); }
.bfoot .l b { color: var(--ink); }
.bfoot .ph { text-align: right; }
.bfoot .ph .n { font-size: 15pt; font-weight: 800; line-height: 1.1; }
.bfoot .ph span { font-size: 6.4pt; color: var(--muted); }

@media screen { .sheet { box-shadow: 0 2px 18px rgba(0,0,0,.16); margin-top: 8mm; } }
@media print  { body { background: #fff; } .flyer { border-right-color: #e5e1d6; } }
"""


def gia_rows(groups, tier) -> str:
    out = []
    for name, rows in groups:
        out.append(f'<tr class="g"><td colspan="2">{name}</td></tr>')
        for label, product, cn, mau in rows:
            v = gia(product, cn, mau, tier)
            cls = "p tbd" if v == LIEN_HE else "p"
            out.append(f'<tr><td>{label}</td><td class="{cls}">{v}</td></tr>')
    return "\n".join(out)


def keo_rows(tier) -> str:
    out = []
    for m in CUA_KEO_MAU:
        co, kh = gia("cua_keo", "Có lá", m, tier), gia("cua_keo", "Không lá", m, tier)
        cc = "p tbd" if co == LIEN_HE else "p"
        kc = "p tbd" if kh == LIEN_HE else "p"
        out.append(f'<tr><td>{m}</td><td class="{cc}">{co}</td><td class="{kc}">{kh}</td></tr>')
    return "\n".join(out)


def front(tier) -> str:
    phone, phone2, qr = ZALO[tier]
    # inline style so the dealer HTML stays byte-identical
    small = (f'<small style="font-size:.55em;font-weight:700;margin-left:.4em">{phone2}</small>'
             if phone2 else "")
    promises = "\n".join(
        f'      <div class="pr"><span class="tick">✓</span><span><b>{t}</b>'
        f'<span class="d">{d}</span></span></div>' for t, d in PROMISES)
    lines = "\n".join(
        f'      <div class="ln">{icon}<b>{name}</b><span>{desc}</span></div>'
        for icon, name, desc in LINES)
    return f"""  <div class="flyer">

    <div class="head">
      <div class="kicker">Xưởng cửa Cần Thơ · từ 2005</div>
      <div class="brand">HƯNG THÀNH PHÁT</div>
      <div class="grule"></div>
      <div class="tag">Cửa cuốn · Cửa kéo · Cửa nhôm kính</div>
    </div>

    <div class="hero">
      <h1>Đặt cọc 30%, lắp đặt xong<br><em>mới thanh toán.</em></h1>
      <p>Xưởng ngay Bình Thủy. Bên em tự khảo sát, tự sản xuất,<br>tự lắp — không qua trung gian.</p>
    </div>

    <div class="promises">
{promises}
    </div>

    <div class="lines">
{lines}
    </div>

    <div class="flip">▸ Bảng giá đầy đủ ở mặt sau</div>
    <div class="lead">Khảo sát miễn phí nội thành.</div>

    <div class="cta">
      <div class="qbox"><img src="{qr}" alt="Mã QR nhắn Zalo cho Hưng Thành Phát"></div>
      <div class="r">
        <div class="lbl">Gọi hoặc nhắn Zalo</div>
        <div class="phone">{phone}{small}</div>
        <div class="note">Chụp giúp em <b>tấm hình chỗ cần lắp</b> gửi qua Zalo —
          bên em báo giá <b>trong ngày</b>. Chưa có số đo cũng được.</div>
      </div>
    </div>

    <div class="foot">
      <div class="info">
        <b>235–237 (281 cũ) Võ Văn Kiệt, P. Bình Thủy, Cần Thơ</b><br>
        08:00–17:30, Thứ 2 – Thứ 7 · hungthanhphat.vn
        <span class="proof">21 năm · hơn 500 công trình</span>
      </div>
      <div class="q2">
        <img src="qr-web.svg" alt="Mã QR xem công trình thật trên hungthanhphat.vn">
        <span>Xem công<br>trình thật</span>
      </div>
    </div>

  </div>"""


def back(tier) -> str:
    return f"""  <div class="flyer">

    <div class="bhead">
      <div class="t"><span>Hưng Thành Phát</span>Bảng giá</div>
      <div class="u"><b>đồng / m²</b>Giá cửa, đã gồm công lắp<br>Chưa gồm VAT 10%</div>
    </div>

    <div class="bcols">
      <div>
        <div class="sech"><h2>Cửa cuốn</h2><span class="r"></span></div>
        <table class="gtab">
          <tbody>
{gia_rows(NHOM_CUON, tier)}
          </tbody>
        </table>

        <div class="sech" style="margin-top:4mm"><h2>Cửa kéo</h2><span class="r"></span></div>
        <table class="gtab">
          <thead><tr><th>Mẫu</th><th>Có lá</th><th>Không lá</th></tr></thead>
          <tbody>
{keo_rows(tier)}
          </tbody>
        </table>
      </div>

      <div>
        <div class="sech"><h2>Cửa nhôm kính</h2><span class="r"></span></div>
        <table class="gtab">
          <tbody>
{gia_rows(NHOM_KINH, tier)}
          </tbody>
        </table>
      </div>
    </div>

    <div class="bnote">
      <h3>Cách tính · cần biết trước khi đặt</h3>
      <div class="bngrid">
      <div class="bn"><span class="n">1</span><span>
        <b>Tiền cửa</b> = đơn giá × diện tích (ngang m × cao m). Ví dụ cửa cuốn Đức
        KV 380 khổ 3m × 2,2m = 6,6m² → 1.450.000 × 6,6 = <b>9.570.000đ</b>.</span></div>
      <div class="bn"><span class="n">2</span><span>
        <b>Phụ phí cửa nhỏ</b> — cửa nhỏ tốn công hơn trên mỗi m²: dưới 5m² cộng
        <b>40.000đ/m²</b>, từ 5 đến dưới 8m² cộng <b>20.000đ/m²</b>. Cửa nhôm kính không tính.
        Riêng cửa cuốn công nghệ Úc dưới 8m² cộng thêm <b>600.000đ</b>.</span></div>
      <div class="bn"><span class="n">3</span><span>
        <b>Cửa cuốn chưa gồm moto và phụ kiện</b> (moto, khóa, bình lưu điện) —
        báo giá riêng tùy loại cửa và kích thước.</span></div>
      <div class="bn"><span class="n">4</span><span>
        Dòng ghi <b>Liên hệ</b> là hàng đặt riêng, chưa có giá cố định. Giá trên là
        <b>giá tham khảo</b> — số đo thực tế đo tại nhà mới là số chốt.</span></div>
      </div>
    </div>

    <div class="bfoot">
      <div class="l">
        <b>HƯNG THÀNH PHÁT</b> — 235–237 (281 cũ) Võ Văn Kiệt, P. Bình Thủy, Cần Thơ<br>
        08:00–17:30, Thứ 2 – Thứ 7 · hungthanhphat.vn · Khảo sát miễn phí nội thành
      </div>
      <div class="ph">
        <div class="n">{ZALO[tier][0]}</div>
        <span>Gọi hoặc nhắn Zalo</span>
      </div>
    </div>

  </div>"""


def build(tier: str) -> str:
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>HTP — Tờ rơi A5 hai mặt (2 tờ / khổ A4)</title>
<style>{CSS}</style>
</head>
<body>

<!-- ══════════ KHỔ 1 — MẶT TRƯỚC ══════════ -->
<section class="sheet">
{front(tier)}
{front(tier)}
</section>

<!-- ══════════ KHỔ 2 — MẶT SAU ══════════ -->
<section class="sheet">
{back(tier)}
{back(tier)}
</section>

</body>
</html>
"""


if __name__ == "__main__":
    for tier, name in BAN:
        (OUT / f"{name}.html").write_text(build(tier), encoding="utf-8")
        print(f"wrote {name}.html")

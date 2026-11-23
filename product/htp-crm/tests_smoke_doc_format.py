"""Smoke test: every customer document uses the nhôm kính template's format.

The báo giá xlsx, the hóa đơn and the biên nhận share one 10-column table —
(1) Hình minh họa … (10) Thành tiền — with an elevation drawing (doc_draw) for
every cửa line of every product family, phụ kiện under their own group row,
and the totals closing the table. A mixed job (cửa cuốn, cửa kéo, nhôm kính
cửa đi / cửa sổ / vách, lan can, a khác line, a motor) goes through all three.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_doc_format.py
"""
import io
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient
from openpyxl import load_workbook
from PIL import Image

import app
import baogia
import doc_draw
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"

# ---- 1. what gets drawn, per product family -----------------------------------
def kind(product, cong_nghe="", mau="", w=1000, h=2000, **kw):
    s = doc_draw.spec_for({"product": product, "cong_nghe": cong_nghe, "mau": mau,
                           "ngang_mm": w, "cao_mm": h, **kw})
    return s and (s["kind"], s.get("n"), s.get("la"))

assert kind("cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200) == ("cuon", None, None)
assert kind("cua_keo", "Có lá", "1ly", 3000, 2500) == ("keo", None, True)
assert kind("cua_keo", "Không lá", "8zem", 3000, 2500) == ("keo", None, False)
assert kind("nhom_kinh", "Nhôm Nhập", "Cửa đi 2.0ly", 3000, 2700) == ("di", 4, None)
assert kind("nhom_kinh", "Nhôm Việt", "Cửa đi 1.4ly", 1400, 2400) == ("di", 2, None)
assert kind("nhom_kinh", "Nhôm Việt", "Cửa đi 1.2ly", 900, 2200) == ("di", 1, None)
assert kind("nhom_kinh", "Nhôm Việt", "Cửa sổ 1.4ly", 1200, 1400) == ("so", 2, None)
assert kind("nhom_kinh", "Nhôm Việt", "Vách kính 1.4ly", 3600, 2400) == ("vach", 3, None)
assert kind("nhom_kinh", "Cửa kính bản lề sàn", "10 ly", 1800, 2400) == ("san", 2, None)
assert kind("nhom_kinh", "Lan can cầu thang", "Tay gỗ", 4000, 1000) == ("lan_can", None, None)
assert kind("nhom_kinh", "Nhôm Maxpro", "Hệ 55", 1300, 1200) == ("so", 2, None), "Maxpro: by height"
assert kind("xingfa", "", "", 2000, 2600) == ("di", 2, None), "legacy xingfa draws as nhôm kính"
# an explicit "N cánh" in the ghi chú beats the width guess
assert kind("nhom_kinh", "Nhôm Việt", "Cửa đi 1.4ly", 2000, 2600, ghi_chu="cửa 3 cánh") == ("di", 3, None)
# nothing to draw: khác, phụ kiện, no kích thước
assert kind("khac", "Cổng xếp", "", 3000, 2000) is None
assert doc_draw.spec_for({"product": "cua_cuon", "ngang_mm": None, "cao_mm": None}) is None
assert doc_draw.svg({"product": "khac", "ngang_mm": 0, "cao_mm": 0}) == ""
print("1. drawing picked per product family OK")

# ---- 2. both outputs ------------------------------------------------------------
door = {"product": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa đi 1.4ly",
        "ngang_mm": 1400, "cao_mm": 2400}
svg = doc_draw.svg(door)
assert svg.startswith('<svg class="dw"') and 'aria-label="Hình minh họa: Cửa đi 2 cánh"' in svg
assert "#" not in svg, "SVG colours come from the --dw-* tokens in app.css, no hex inline"
png = Image.open(doc_draw.png(door, 128, 90, keep=3))
assert png.format == "PNG" and png.size == (384, 270), png.size
print("2. SVG (token-coloured) and PNG (3× for print) OK")

# ---- a mixed job through all three documents ------------------------------------
cid = store.create_customer("Chị Mẫu Mới", "0907 111 222", "KH", "gioi_thieu", "45 Võ Văn Kiệt")
qid = store.create_quote_header(cid, accessories="Moto + rmoc x1", apply_vat=True)
lines = [  # (product, công nghệ, mẫu, R, C, thành tiền, SL, màu, ghi chú)
    ("cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200, 9_702_000, 1, "Xám", ""),
    ("cua_keo", "Có lá", "1ly", 2400, 2500, 4_560_000, 1, "", ""),
    ("nhom_kinh", "Nhôm Nhập", "Cửa đi 2.0ly", 3000, 2700, 20_250_000, 1, "Trắng sứ",
     "Kính cường lực 8mm"),
    ("nhom_kinh", "Nhôm Việt", "Cửa sổ 1.4ly", 1200, 1400, 7_056_000, 2, "", ""),
    ("nhom_kinh", "Nhôm Việt", "Vách kính 1.4ly", 3600, 2400, 11_232_000, 1, "", ""),
    ("nhom_kinh", "Lan can cầu thang", "Tay gỗ", 4000, 1000, 7_800_000, 1, "", ""),
    ("khac", "Cổng xếp inox", "", 3000, 2000, 12_000_000, 1, "", ""),
]
for p, cn, mau, w, h, tt, sl, ms, gc in lines:
    store.add_quote_item(qid, p, cn, mau, w, h, tt, True, mau_sac=ms, ghi_chu=gc, so_luong=sl)
items = store.quote_items_for(qid)
drawable = [i for i in items if doc_draw.spec_for(i)]
assert len(drawable) == 6, "every cửa gets a drawing; the khác line doesn't"

# ---- 3. báo giá xlsx -------------------------------------------------------------
r = client.get(f"/bao-gia/{qid}/xuat")
assert r.status_code == 200, r.status_code
ws = load_workbook(io.BytesIO(r.content)).active
cells = [c for row in ws.iter_rows() for c in row if c.value is not None]
values = [str(c.value) for c in cells]
for needle in ("Hình minh họa", "Nội dung sản phẩm", "Màu sắc", "ĐVT", "Kích thước (mm)",
               "Rộng", "Cao", "SL", "Tổng\ndiện tích\n(m²)", "Đơn giá\n(đ)", "Thành tiền\n(đ)",
               "(1)", "(10)", "I. HẠNG MỤC CỬA", "II. PHỤ KIỆN", "CỘNG TIỀN HÀNG", "THUẾ VAT",
               "TỔNG CỘNG", "CAM KẾT & ĐIỀU KHOẢN", "KHÁCH HÀNG", "NGƯỜI BÁO GIÁ",
               "Xám", "Trắng sứ", "Kính cường lực 8mm", "Moto + rmoc 300kg"):
    assert any(needle in v for v in values), f"xlsx missing {needle!r}"
assert not any(isinstance(c.value, str) and c.value.startswith("=") for c in cells), \
    "no formulas: nothing on the VPS can calculate them and Zalo previews never do"
has_sig = bool(baogia._signature_png(app.COMPANY.get("signature") or ""))
assert len(ws._images) == 1 + has_sig + len(drawable), \
    f"logo + one drawing per drawable cửa: {len(ws._images)} images"
# the cửa sổ line: 2 × 1200×1400 = 3.36 m², đơn giá per m², ×2 thành tiền
row = next(c.row for c in cells if isinstance(c.value, str) and c.value.startswith("Cửa Nhôm Kính Nhôm Việt Cửa sổ"))
got = [ws[f"{col}{row}"].value for col in "DEFGHIJ"]
assert got == ["m²", 1200, 1400, 2, 3.36, round(7_056_000 / 2 / 1.68), 7_056_000], got
# Cộng tiền hàng carries no tổng diện tích (Hughie, 23/11/2026) — label spans A:I
cong = next(c.row for c in cells if c.value == "CỘNG TIỀN HÀNG")
assert ws[f"H{cong}"].value is None, ws[f"H{cong}"].value
motor = next(c.row for c in cells if c.value == "Moto + rmoc 300kg")
assert ws[f"D{motor}"].value == "bộ" and ws[f"A{motor}"].value is None
words = next(v for v in values if v.startswith("(Bằng chữ"))
assert words == f"(Bằng chữ: {baogia.doc_so_tien(ws[f'J{cong + 2}'].value)})", words
print("3. báo giá xlsx: 10 columns, a drawing per cửa, values not formulas OK")

# ---- 4. hóa đơn + biên nhận ---------------------------------------------------------
bien_nhan = client.get(f"/bao-gia/{qid}/bien-nhan").text
oid = store.create_order_from_quote(qid)
hoa_don = client.get(f"/don-hang/{oid}/hoa-don").text
for name, html in (("biên nhận", bien_nhan), ("hóa đơn", hoa_don)):
    assert html.count('<svg class="dw"') == len(drawable), f"{name}: one drawing per cửa"
    for label in ("Cửa cuốn", "Cửa kéo có lá", "Cửa đi 4 cánh", "Cửa sổ 2 cánh",
                  "Vách kính", "Lan can"):
        assert f'aria-label="Hình minh họa: {label}"' in html, f"{name}: no {label} drawing"
    for needle in ('class="inv-tbl doc"', "(10)", "I. HẠNG MỤC CỬA", "II. PHỤ KIỆN",
                   "Cổng xếp inox", "Moto + rmoc 300kg", "Trắng sứ", "Kính cường lực 8mm",
                   '<td class="c">bộ</td>', '<th colspan="9">Cộng tiền hàng:</th>',
                   "Thuế VAT (10%)"):
        assert needle in html, f"{name} missing {needle!r}"
print("4. hóa đơn + biên nhận: same table, a drawing per cửa OK")

# ---- 5. sửa thông tin khách from the đơn hàng --------------------------------------
o = store.get_order(oid)
edit_url = f'/khach/{o["customer_id"]}/sua?next=/don-hang/{oid}'
assert edit_url in client.get(f"/don-hang/{oid}").text, "order page links to Sửa thông tin khách"
assert f'name="next" value="/don-hang/{oid}"' in client.get(edit_url).text
r = client.post(f'/khach/{o["customer_id"]}/sua', follow_redirects=False,
                data={"name": "Chị Lan Mới", "phone": "0909123456", "type": o["customer_type"],
                      "source": "khac", "address": "12 Trần Phú, Cần Thơ", "next": f"/don-hang/{oid}"})
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}", r.headers
hoa_don = client.get(f"/don-hang/{oid}/hoa-don").text
assert "CHỊ LAN MỚI" in hoa_don and "12 Trần Phú, Cần Thơ" in hoa_don and "0909123456" in hoa_don
print("5. sửa thông tin khách on the đơn hàng → back to the đơn, hóa đơn shows it OK")

print("\nAll document-format smoke tests passed.")

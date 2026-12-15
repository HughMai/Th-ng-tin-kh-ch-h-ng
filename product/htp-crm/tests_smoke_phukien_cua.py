"""Smoke test: phụ kiện belong to each cửa (18/11/2026).

Every cửa carries its own phụ kiện lines (tên · SL · giá, typed by hand; two
quick-adds pre-fill Motor + remote and Bình tích điện). On the báo giá xlsx,
the biên nhận and the hóa đơn they print as "Phụ kiện: …" rows in the Nội
dung sản phẩm column right under their cửa, the cửa's drawing spanning the
block. Lines that belong to no cửa (vận chuyển, công tháo lắp) stay a
báo-giá-level chi phí khác under "PHỤ KIỆN & KHÁC". Chốt turns each cửa's
lines into đơn hàng rows pointing at their cửa (parent_id).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_phukien_cua.py
"""
import io
import json
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_pkcua_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient
from openpyxl import load_workbook

import app
import baogia
import pricing
import store

pings = []
app._bot_send = lambda text, group="main": pings.append(text)

client = TestClient(app.app)
assert client.post("/login", data={"password": "test-pass-123"},
                   follow_redirects=False).status_code == 303

# ---- 1. the pricing helpers ----------------------------------------------------
assert pricing.phu_kien_nhanh("KH") == {
    "motor": [[12, "Motor + remote 300kg", 3_300_000], [14.5, "Motor + remote 400kg", 3_500_000],
              [None, "Motor + remote 500kg", 4_000_000]],
    "motor_uc": ["Motor + remote Úc", 5_500_000],
    "binh": ["Bình tích điện", 2_200_000],
    "catalog": {"Khóa ngang (tole)": 350_000, "Khóa ngang (Úc)": 450_000,
                "Bình tích điện YH": None, "Bình tích điện SH": None},
    "nk": pricing.NK_PHU_KIEN}, pricing.phu_kien_nhanh("KH")
# nhôm kính quick-adds (15/12/2026): kính trong + Candy đã bao gồm; kính mờ and
# khung bảo vệ × the cửa's m² (the wizard's pkPick does the ×, as for the motor tier)
assert pricing.NK_PHU_KIEN["Phụ kiện Candy"] == (0, False)
assert pricing.NK_PHU_KIEN["Lưới chống muỗi"] == (650_000, False)
assert pricing.NK_PHU_KIEN["Khung bảo vệ (850.000đ/m²)"] == (850_000, True)
assert json.loads(json.dumps(pricing.phu_kien_nhanh("DL")))["nk"]["Kính mờ cường lực 8 ly (+70.000đ/m²)"] \
    == [70_000, True], "the JS reads [giá, per_m2]"
# kính cường lực tấm lẻ: a nhôm kính kiểu on the bảng giá, × m², no small-size surcharge
assert pricing.get_price("nhom_kinh", "Kính cường lực", "8 ly", "KH") == 450
assert pricing.get_price("nhom_kinh", "Kính cường lực", "10 ly", "DL") == 500
_kinh_ban = {"product": "nhom_kinh", "cong_nghe": "Kính cường lực", "mau": "8 ly",
             "ngang_mm": 900, "cao_mm": 443, "so_luong": 1, "is_manual_price": 0}
assert baogia._door_line(_kinh_ban, "KH")["thanh_tien"] == 179_415, "as on BG-2026-0203"
assert baogia._describe(_kinh_ban) == "Kính cường lực · 8 ly"
assert pricing.phu_kien_nhanh("DL")["motor"][0][2] == 3_100_000
assert pricing.phu_kien_nhanh("DL")["binh"][1] == 2_000_000
assert pricing.gia_nhanh("DL")["Khóa ngang (Úc)"] == 400_000
assert "Bình tích điện YH" not in pricing.gia_nhanh("KH")
# the legacy motor string retains the historical Úc price
legacy_door = {"product": "cua_cuon", "ngang_mm": 3000, "cao_mm": 3000}
assert pricing.calc_phukien("Moto + rmoc Úc x1", [legacy_door], "KH") == 4_500_000
assert pricing.phukien_line_items("Moto + rmoc Úc x1", [legacy_door], "KH")[0]["total"] == 4_500_000
assert pricing.resolve_motor_label("Moto + rmoc", 11.9) == "Moto + rmoc 300kg"
assert pricing.resolve_motor_label("Moto + rmoc", 12) == "Moto + rmoc 400kg"
assert pricing.resolve_motor_label("Moto + rmoc", 14.5) == "Moto + rmoc 500kg"
# junk never raises
assert pricing.phu_kien_of({"phu_kien": "not json"}) == []
assert pricing.phu_kien_of({"phu_kien": None}) == []
assert pricing.clean_phu_kien([{"ten": "  Ray   nhôm ", "sl": "abc", "gia": "-5"}, {"ten": ""}, "x"]) \
    == [{"ten": "Ray nhôm", "sl": 1, "gia": 0, "thanh_tien": 0}]
assert pricing.encode_phu_kien([]) is None
print("1. pricing helpers OK")

# ---- 2. báo giá: phụ kiện posted with each cửa ----------------------------------
cid = store.create_customer("Anh Phụ Kiện", "0907 333 444", "KH", "gioi_thieu", "12 Trần Phú")
qid = store.create_quote_header(cid, apply_vat=True)
r = client.post(f"/bao-gia/{qid}/hang-muc/moi", data={
    "loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
    "ngang": "3000", "cao": "2200", "so_luong": "1",
    # a blank giá and a nameless row are dropped, never printed as "Đã bao gồm"
    "pk_ten": ["Motor + remote 300kg", "Bình tích điện", "Chống xô", "   "],
    "pk_sl": ["1", "1", "1", "1"],
    "pk_gia": ["3.300.000", "2.200.000", "", "100000"],
}, follow_redirects=False)
assert r.status_code == 303, r.status_code
r = client.post(f"/bao-gia/{qid}/hang-muc/moi", data={
    "loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa đi 1.4ly",
    "ngang": "1400", "cao": "2400", "so_luong": "1",
    "pk_ten": ["Phụ kiện đồng bộ: 8 bản lề, 1 bộ khóa đa điểm"], "pk_sl": ["1"], "pk_gia": ["0"],
}, follow_redirects=False)
assert r.status_code == 303, r.status_code
cuon, nhom = store.quote_items_for(qid)
assert json.loads(cuon["phu_kien"]) == [{"ten": "Motor + remote 300kg", "sl": 1, "gia": 3_300_000},
                                        {"ten": "Bình tích điện", "sl": 1, "gia": 2_200_000}], cuon["phu_kien"]
assert json.loads(nhom["phu_kien"]) == [{"ten": "Phụ kiện đồng bộ: 8 bản lề, 1 bộ khóa đa điểm",
                                         "sl": 1, "gia": 0}]
CUON, NHOM = 9_702_000, 7_392_000  # KV 380 3000×2200 (+20k/m² cửa nhỏ); Nhôm Việt 2.2tr/m²
assert (cuon["thanh_tien"], nhom["thanh_tien"]) == (CUON, NHOM)
assert store.get_quote(qid)["value_vnd"] == CUON + NHOM + 5_500_000, store.get_quote(qid)["value_vnd"]

# edit replaces the whole list
r = client.post(f"/bao-gia/{qid}/hang-muc/{cuon['id']}/sua", data={
    "loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
    "ngang": "3000", "cao": "2200", "so_luong": "1",
    "pk_ten": ["Motor + remote 300kg", "Chống xô"], "pk_sl": ["1", "1"],
    "pk_gia": ["3300000", "500.000"],
}, follow_redirects=False)
assert r.status_code == 303, r.status_code
assert [x["ten"] for x in pricing.phu_kien_of(store.get_quote_item(cuon["id"]))] == \
    ["Motor + remote 300kg", "Chống xô"]
# a line that belongs to no cửa stays on the báo giá
r = client.post(f"/bao-gia/{qid}/phu-kien", data={"extras": "Phí vận chuyển - 300.000"},
                follow_redirects=False)
assert r.status_code == 303
SUB = CUON + 3_300_000 + 500_000 + NHOM + 0 + 300_000
assert store.get_quote(qid)["value_vnd"] == SUB, (store.get_quote(qid)["value_vnd"], SUB)
TONG = SUB + round(SUB * 0.1)
print("2. báo giá: phụ kiện per cửa stored and priced OK")

# ---- 3. the báo giá pages -----------------------------------------------------------
page = client.get(f"/bao-gia/{qid}").text
for needle in ("+ Motor + remote 300kg", "+ Chống xô", "Đã bao gồm", "Phụ kiện theo cửa",
               "Chi phí khác", "Phí vận chuyển - 300.000"):
    assert needle in page, f"báo giá page missing {needle!r}"
assert "_chk" not in page, "the old phụ kiện checkboxes are back"
assert 'class="pk-catalog"' in page and "Bình tích điện YH" in page and "Khóa ngang (tole)" in page
edit = client.get(f"/bao-gia/{qid}/hang-muc/{cuon['id']}/sua").text
for needle in ('value="Motor + remote 300kg"', 'value="3.300.000"', 'data-form="1"',
               "+ Motor + remote", "+ Bình tích điện", "+ Phụ kiện khác", "const PK_NHANH"):
    assert needle in edit, f"item form missing {needle!r}"
wiz = client.get("/khach/tiep-nhan").text
assert "pkBox(type)" in wiz and "const PK_NHANH" in wiz and "const PK_CATALOG" in wiz
assert "const PK_NK" in wiz and "+ Phụ kiện nhôm kính" in wiz and "Lưới chống muỗi" in wiz
assert 'data-for="nhom_kinh"' in edit and 'data-for="cua_cuon"' in edit, "item form: both lists, one shown"
assert "Chi phí khác & đặt cọc" in wiz and "acc-chk" not in wiz
print("3. báo giá page, item form and wizard show phụ kiện under each cửa OK")

# ---- 4. báo giá xlsx -----------------------------------------------------------------
r = client.get(f"/bao-gia/{qid}/xuat")
assert r.status_code == 200, r.status_code
ws = load_workbook(io.BytesIO(r.content)).active
b = {row: str(ws[f"B{row}"].value) for row in range(1, ws.max_row + 1) if ws[f"B{row}"].value}
r_cuon = next(k for k, v in b.items() if v.startswith("Cửa Cuốn Đức KV 380"))
assert b[r_cuon + 1] == "Phụ kiện: Motor + remote 300kg" and b[r_cuon + 2] == "Phụ kiện: Chống xô"
assert [ws[f"{c}{r_cuon + 1}"].value for c in "DGIJ"] == ["bộ", 1, 3_300_000, 3_300_000]
assert [ws[f"{c}{r_cuon + 2}"].value for c in "GIJ"] == [1, 500_000, 500_000]
merged = {str(m) for m in ws.merged_cells.ranges}
assert f"A{r_cuon}:A{r_cuon + 2}" in merged, "the drawing should span the cửa and its phụ kiện"
r_nhom = r_cuon + 3
assert b[r_nhom].startswith("Cửa Nhôm Kính Nhôm Việt Cửa đi 1.4ly")
assert b[r_nhom + 1] == "Phụ kiện đồng bộ: 8 bản lề, 1 bộ khóa đa điểm", "no double 'Phụ kiện:'"
assert ws[f"I{r_nhom + 1}"].value is None and ws[f"J{r_nhom + 1}"].value == 0
assert "Đã bao gồm" in ws[f"J{r_nhom + 1}"].number_format
assert ws[f"A{r_nhom + 2}"].value == "II. PHỤ KIỆN & KHÁC" and b[r_nhom + 3] == "Phí vận chuyển"
cong = next(c.row for row in ws.iter_rows() for c in row if c.value == "CỘNG TIỀN HÀNG")
assert ws[f"J{cong}"].value == SUB and ws[f"J{cong + 2}"].value == TONG, \
    (ws[f"J{cong}"].value, ws[f"J{cong + 2}"].value)
has_sig = bool(baogia._signature_png(app.COMPANY.get("signature") or ""))
assert len(ws._images) == 1 + has_sig + 2, "logo + one drawing per cửa"
# a báo giá whose phụ kiện all sit under cửa has no II. group at all
q2 = store.create_quote_header(cid, apply_vat=False)
store.add_quote_item(q2, "cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200, CUON, False,
                     phu_kien=[{"ten": "Motor + remote 300kg", "sl": 1, "gia": 3_300_000}])
ws2 = load_workbook(io.BytesIO(client.get(f"/bao-gia/{q2}/xuat").content)).active
groups = [str(c.value) for row in ws2.iter_rows() for c in row
          if isinstance(c.value, str) and c.value.startswith(("I. ", "II. "))]
assert groups == ["I. HẠNG MỤC CỬA"], groups
print("4. báo giá xlsx: phụ kiện rows under their cửa, drawing merged across OK")

# ---- 5. biên nhận (from the báo giá) --------------------------------------------------
bn = client.get(f"/bao-gia/{qid}/bien-nhan").text
views_tong = app.views.fmt_vnd(TONG)
assert bn.count('<tbody class="doc-blk">') == 2, "one block per cửa"
assert 'rowspan="3"' in bn and 'rowspan="2"' in bn, "the drawing spans the cửa + its phụ kiện"
for needle in ("Phụ kiện: Motor + remote 300kg", "Phụ kiện: Chống xô",
               "Phụ kiện đồng bộ: 8 bản lề", "Đã bao gồm", "II. PHỤ KIỆN &amp; KHÁC",
               "Phí vận chuyển", views_tong):
    assert needle in bn, f"biên nhận missing {needle!r}"
assert "Phụ kiện: Phụ kiện" not in bn
assert bn.index("Cửa Cuốn Đức KV 380") < bn.index("Motor + remote 300kg") \
    < bn.index("Cửa Nhôm Kính") < bn.index("Phí vận chuyển"), "phụ kiện must sit under their own cửa"
print("5. biên nhận: phụ kiện inside each cửa's block OK")

# ---- 6. chốt → đơn hàng rows point at their cửa -----------------------------------------
r = client.post(f"/bao-gia/{qid}/trang-thai", data={"trang_thai": "won"}, follow_redirects=False)
assert r.status_code == 303
oid = store.get_quote(qid)["order_id"]
rows = store.order_items_for(oid)
desc = [app.views._door_desc(i) for i in rows]
assert desc == ["Cửa Cuốn Đức KV 380", "Motor + remote 300kg", "Chống xô",
                "Cửa Nhôm Kính Nhôm Việt Cửa đi 1.4ly",
                "Phụ kiện đồng bộ: 8 bản lề, 1 bộ khóa đa điểm", "Phí vận chuyển"], desc
d1, m1, x1, d2, p2, vc = rows
assert m1["parent_id"] == x1["parent_id"] == d1["id"] and p2["parent_id"] == d2["id"]
assert vc["parent_id"] is None and d1["parent_id"] is None
assert m1["sort_order"] == d1["sort_order"] and p2["sort_order"] == d2["sort_order"]
assert store.get_order(oid)["value_vnd"] == TONG, (store.get_order(oid)["value_vnd"], TONG)
assert "Motor + remote 300kg" in pings[-1] and "3.300.000" not in pings[-1], "ping: names, no VND"
hd = client.get(f"/don-hang/{oid}/hoa-don").text
for needle in ('rowspan="3"', 'rowspan="2"', "Phụ kiện: Motor + remote 300kg",
               "II. PHỤ KIỆN &amp; KHÁC", views_tong):
    assert needle in hd, f"hóa đơn missing {needle!r}"
assert client.get(f"/don-hang/{oid}/bien-nhan").text.count('<tbody class="doc-blk">') == 2
print("6. chốt: each cửa's phụ kiện become its rows; hóa đơn matches OK")

# ---- 7. đơn hàng: Sửa cửa edits the cửa's phụ kiện -----------------------------------------
form = client.get(f"/don-hang/{oid}/hang-muc/{d1['id']}/sua-cua").text
assert 'value="Motor + remote 300kg"' in form and 'value="500.000"' in form
door_form = {"loai_cua": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Đức", "mau": "KV 380",
             "ngang": "3000", "cao": "2200", "so_luong": "1", "mau_sac": "Xám"}
store.set_item_made(m1["id"])  # the xưởng ticked the motor
r = client.post(f"/don-hang/{oid}/hang-muc/{d1['id']}/sua-cua", follow_redirects=False, data={
    **door_form, "pk_ten": ["Motor + remote 300kg", "Chống xô"], "pk_sl": ["1", "1"],
    "pk_gia": ["3.300.000", "500.000"]})
assert r.status_code == 303
assert store.get_order_item(m1["id"])["made_at"], "an unchanged phụ kiện must keep its đã-làm tick"
r = client.post(f"/don-hang/{oid}/hang-muc/{d1['id']}/sua-cua", follow_redirects=False, data={
    **door_form, "pk_ten": ["Motor + remote 300kg", "Bình tích điện"], "pk_sl": ["1", "2"],
    "pk_gia": ["3.300.000", "2.200.000"]})
assert r.status_code == 303
kids = [i for i in store.order_items_for(oid) if i["parent_id"] == d1["id"]]
assert [(k["description"], k["so_luong"], k["thanh_tien"]) for k in kids] == \
    [("Motor + remote 300kg", 1, 3_300_000), ("Bình tích điện", 2, 4_400_000)], kids
sub2 = CUON + 3_300_000 + 4_400_000 + NHOM + 300_000
assert store.get_order(oid)["value_vnd"] == sub2 + round(sub2 * 0.1)
# a new cửa on the đơn hàng with its phụ kiện
r = client.post(f"/don-hang/{oid}/hang-muc/cua-moi", follow_redirects=False, data={
    "loai_cua": "cua_keo", "cong_nghe": "Có lá", "mau": "1ly", "ngang": "2400", "cao": "2500",
    "so_luong": "1", "pk_ten": ["Khóa"], "pk_sl": ["1"], "pk_gia": ["350.000"]})
assert r.status_code == 303
keo = next(i for i in store.order_items_for(oid) if i["product"] == "cua_keo")
khoa = next(i for i in store.order_items_for(oid) if i["parent_id"] == keo["id"])
assert khoa["description"] == "Khóa" and khoa["sort_order"] == keo["sort_order"]
page = client.get(f"/don-hang/{oid}").text
assert "Xóa cửa này cùng phụ kiện của nó?" in page and "pk-sub" in page
# deleting a cửa takes its phụ kiện with it
r = client.post(f"/don-hang/{oid}/hang-muc/{d1['id']}/xoa", follow_redirects=False)
assert r.status_code == 303
left = store.order_items_for(oid)
assert not any(i["id"] == d1["id"] or i["parent_id"] == d1["id"] for i in left), left
print("7. đơn hàng: Sửa cửa replaces its phụ kiện, keeps ticks, xóa cửa takes them OK")

# ---- 8. the intake wizard ----------------------------------------------------------------
units = json.dumps([{
    "product": "cua_cuon", "cong_nghe": "Cửa cuốn công nghệ Úc", "mau": "Tole màu 5.2 zem",
    "ngang": 3000, "cao": 2500, "so_luong": 1, "manual": "", "gia_manual": "",
    "mau_sac": "", "ghi_chu": "",
    "phu_kien": [{"ten": "Motor + remote Úc", "sl": 1, "gia": "4500000"},
                 {"ten": "Chống xô", "sl": 1, "gia": ""},
                 {"ten": "Bình tích điện", "sl": "2", "gia": "2200000"}]}])
r = client.post("/khach/tiep-nhan", follow_redirects=False, data={
    "name": "Chị Wizard", "phone": "0909555666", "type": "KH", "source": "khac", "units": units,
    "accessories": "Phí vận chuyển x1 =200000", "apply_vat": ""})
assert r.status_code == 303 and r.headers["location"].startswith("/bao-gia/"), r.headers.get("location")
wq = int(r.headers["location"].rsplit("/", 1)[1])
(wi,) = store.quote_items_for(wq)
assert pricing.phu_kien_of(wi) == [
    {"ten": "Motor + remote Úc", "sl": 1, "gia": 4_500_000, "thanh_tien": 4_500_000},
    {"ten": "Bình tích điện", "sl": 2, "gia": 2_200_000, "thanh_tien": 4_400_000}], wi["phu_kien"]
assert store.get_quote(wq)["accessories"] == "Phí vận chuyển x1 =200000"
# Úc 700k/m² × 7.5 m² + 20k/m² cửa nhỏ + 600k Úc = 6.000.000
assert wi["thanh_tien"] == 6_000_000, wi["thanh_tien"]
assert store.get_quote(wq)["value_vnd"] == 6_000_000 + 8_900_000 + 200_000
print("8. wizard: each unit's phụ kiện land on its cửa OK")

# ---- 9. hợp đồng from the báo giá bills them too ------------------------------------------
q3 = store.create_quote_header(cid, accessories="Phí vận chuyển x1 =300000", apply_vat=True)
store.add_quote_item(q3, "cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", 3000, 2200, CUON, False,
                     phu_kien=[{"ten": "Motor + remote 300kg", "sl": 1, "gia": 3_300_000}])
qq3, items3, cust3 = app._quote_hop_dong_source(q3)
rows3, tong3, _vat3, _tc3 = app._hop_dong_totals(items3, qq3["accessories"], "KH", True)
assert tong3 == store.get_quote(q3)["value_vnd"] == CUON + 3_300_000 + 300_000, tong3
assert [r["quy_cach"] for r in rows3][1:] == ["Motor + remote 300kg", "Phí vận chuyển"], rows3
assert client.get(f"/bao-gia/{q3}/hop-dong").status_code == 200
print("9. hợp đồng: each cửa's phụ kiện billed right after it OK")

print("\nAll phụ-kiện-theo-cửa smoke tests passed.")

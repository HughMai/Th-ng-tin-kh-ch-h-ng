"""Smoke test: làm tròn tổng tiền + thành tiền 1 bộ sửa tay (Hughie, 24/11/2026).

1. A báo giá / đơn hàng rounds its tổng (after VAT) xuống or lên to the nghìn …
   triệu. The rule is stored, so the tổng stays round when cửa change; the
   CRM pages, xlsx and hợp đồng show the "Làm tròn" row, the phiếu tính tiền
   and biên nhận only the rounded tổng (03/12/2026); a đại lý's sổ nợ gets
   the difference; chốt carries it onto the đơn.
2. A cửa's thành tiền can be typed by hand per bộ (a tiny nhôm kính charged as
   1 m²) — on the wizard, the báo giá Sửa and the đơn hàng Sửa cửa.
3. Or the tổng itself is typed (03/12/2026): kept as its difference, refused
   when half the tổng away (a dropped zero).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_lam_tron.py
"""
import io
import json
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from docx import Document
from fastapi.testclient import TestClient
from openpyxl import load_workbook

import app
import baogia
import pricing
import store

# 1. the rounding rule ------------------------------------------------------------
assert pricing.tong_tien(23_456_780, False, "xuong:100000") == (0, -56_780, 23_400_000)
assert pricing.tong_tien(23_456_780, False, "len:100000") == (0, 43_220, 23_500_000)
assert pricing.tong_tien(23_456_780, False, "len:1000")[2] == 23_457_000
assert pricing.tong_tien(10_000_000, True, "xuong:1000000") == (1_000_000, 0, 11_000_000)
assert pricing.tong_tien(23_456_780, False, "xuong:7") == (0, 0, 23_456_780), "junk rule = none"
assert pricing.tong_tien(23_456_780, False, "") == (0, 0, 23_456_780)
assert pricing.tong_tien(10_000_000, True, "tay:10500000@11000000") == (1_000_000, -500_000, 10_500_000)
assert pricing.tong_tien(1_200_000, False, "tay:10500000@11000000") == (0, 0, 1_200_000), \
    "typed for another total: never applies"
assert pricing.lam_tron_hop_le("tay:-500000") == pricing.lam_tron_hop_le("tay:5@0") == ""
assert pricing.lam_tron_hop_le("tay:--5") == pricing.lam_tron_hop_le("tay:5@x") == ""
print("1. tong_tien rounds after VAT, junk rules ignored OK")

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

NK = {"loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
      "ngang": "600", "cao": "800"}  # 0,48 m² × 2.100.000đ/m² = 1.008.000đ

# 2. thành tiền tay on the báo giá form ----------------------------------------------
cid = store.create_customer("Khách Làm Tròn", "0901000201", "KH")
qid = store.create_quote_header(cid, "", None, "", "", apply_vat=False)
client.post(f"/bao-gia/{qid}/hang-muc/moi", data=NK)
plain = store.quote_items_for(qid)[0]
assert (plain["thanh_tien"], plain["is_manual_price"]) == (1_008_000, 0), plain
client.post(f"/bao-gia/{qid}/hang-muc/moi",
            data={**NK, "manual": "1", "thanh_tien_tay": "2.100.000", "so_luong": "3"})
tay = store.quote_items_for(qid)[1]
assert (tay["thanh_tien"], tay["is_manual_price"]) == (6_300_000, pricing.MANUAL_TOTAL), tay
# Giá đặc biệt unticked + a bảng giá → the box is hidden, so a stale value is ignored.
client.post(f"/bao-gia/{qid}/hang-muc/{plain['id']}/sua", data={**NK, "thanh_tien_tay": "9.999.000"})
assert store.get_quote_item(plain["id"])["thanh_tien"] == 1_008_000, "hidden box must not price"
form = client.get(f"/bao-gia/{qid}/hang-muc/{tay['id']}/sua").text
assert "tay: 2100000" in form and "dongia: 0" in form, "edit must reload the per-bộ thành tiền"
assert "(thành tiền tay)" in client.get(f"/bao-gia/{qid}").text
print("2. báo giá thành tiền 1 bộ sửa tay ×SL, reload, ignored when hidden OK")

# 3. làm tròn on the báo giá ----------------------------------------------------------
cong = 1_008_000 + 6_300_000  # 7.308.000, không VAT
page = client.get(f"/bao-gia/{qid}").text
assert 'value="xuong:100000"' in page and "Xuống 7.300.000đ (trăm nghìn)" in page
assert "Lên 8.000.000đ (triệu)" in page
client.post(f"/bao-gia/{qid}/lam-tron", data={"lam_tron": "xuong:100000"})
assert store.get_quote(qid)["lam_tron"] == "xuong:100000"
page = client.get(f"/bao-gia/{qid}").text
assert "Làm tròn" in page and "-8.000đ" in page and "7.300.000đ" in page
assert 'value="xuong:100000" selected' in page
client.post(f"/bao-gia/{qid}/dat-coc", data={"deposit": "1.000.000"})
assert '<span>Còn lại</span><b class="amt">6.300.000đ</b>' in client.get(f"/bao-gia/{qid}").text, \
    "còn lại (under the tổng) must follow the rounded tổng"
client.post(f"/bao-gia/{qid}/lam-tron", data={"lam_tron": "len:42"})
assert store.get_quote(qid)["lam_tron"] is None, "a junk rule clears"
client.post(f"/bao-gia/{qid}/lam-tron", data={"lam_tron": "xuong:100000"})
print("3. báo giá làm tròn: options, saved, shown, còn lại OK")

# 4. documents before chốt -------------------------------------------------------------
q = store.get_quote(qid)
wb = load_workbook(io.BytesIO(baogia.build_baogia_xlsx(q, store.get_customer(cid),
                                                        store.quote_items_for(qid), app.COMPANY)[0]))
cells = {c.value: ws_row for ws_row in wb.active.iter_rows() for c in ws_row if isinstance(c.value, str)}
assert "LÀM TRÒN" in cells and cells["LÀM TRÒN"][9].value == -8_000
assert cells["TỔNG CỘNG"][9].value == 7_300_000
xlsx_tay = [row for row in wb.active.iter_rows(values_only=True) if row[9] == 6_300_000]
assert xlsx_tay, "the thành tiền tay line must print its own total"
bn = client.get(f"/bao-gia/{qid}/bien-nhan").text
assert "Làm tròn" not in bn and "7.300.000đ" in bn and "7.308.000" not in bn, "làm tròn stays off paper"
rows, tong, vat, tong_cong = app._hop_dong_totals(
    pricing.with_phu_kien(store.quote_items_for(qid)), "", "KH", False, q["lam_tron"])
assert (tong, tong_cong) == (cong, 7_300_000)
r = client.post(f"/bao-gia/{qid}/hop-dong", data={"ngay": "2026-11-24", "coc_pct": "30"})
text = "\n".join(c.text for t in Document(io.BytesIO(r.content)).tables for row in t.rows for c in row.cells)
assert "Làm tròn" in text and "7.300.000" in text and "-8.000" in text
print("4. xlsx / hợp đồng carry the làm tròn, biên nhận only the rounded tổng OK")

# 5. chốt → đơn: rule carried, value rounded, stays round as cửa change -----------------
oid = store.create_order_from_quote(qid)
o = store.get_order(oid)
assert o["lam_tron"] == "xuong:100000" and o["value_vnd"] == 7_300_000, o
door = [i for i in store.order_items_for(oid) if i["is_manual_price"] == pricing.MANUAL_TOTAL][0]
assert door["don_gia"] == 2_100_000, "chốt keeps the thành tiền tay per bộ"
client.post(f"/don-hang/{oid}/hang-muc/cua-moi", data=NK)  # +1.008.000 → 8.316.000
assert store.get_order(oid)["value_vnd"] == 8_300_000, "the rule re-rounds a changed đơn"
hd = client.get(f"/don-hang/{oid}/hoa-don").text
assert "Làm tròn" not in hd and "8.300.000đ" in hd and "8.316.000" not in hd, "làm tròn stays off paper"
assert 'value="xuong:100000" selected' in client.get(f"/don-hang/{oid}").text
client.post(f"/don-hang/{oid}/lam-tron", data={"lam_tron": "len:1000000"})
assert store.get_order(oid)["value_vnd"] == 9_000_000
assert store.get_quote(qid)["lam_tron"] == "len:1000000", "báo giá follows for its xlsx"
print("5. chốt carries the rule; đơn re-rounds; phiếu prints only the rounded tổng OK")

# 6. đơn hàng Sửa cửa thành tiền tay ------------------------------------------------------
client.post(f"/don-hang/{oid}/hang-muc/{door['id']}/sua-cua",
            data={**NK, "manual": "1", "thanh_tien_tay": "2.000.000", "so_luong": "2"})
d = store.get_order_item(door["id"])
assert (d["thanh_tien"], d["don_gia"], d["is_manual_price"]) == (4_000_000, 2_000_000, 2), d
print("6. đơn hàng Sửa cửa thành tiền tay OK")

# 7. đại lý: a làm tròn change posts the difference to the sổ nợ ---------------------------
dl = store.create_customer("Đại Lý Làm Tròn", "0901000202", "DL")
dq = store.create_quote_header(dl, "", None, "", "", apply_vat=False)
client.post(f"/bao-gia/{dq}/hang-muc/moi", data=NK)
doid = store.create_order_from_quote(dq)
before = store.dealer_balance(dl)
client.post(f"/don-hang/{doid}/lam-tron", data={"lam_tron": "xuong:10000"})
v = store.get_order(doid)["value_vnd"]
assert v % 10_000 == 0 and store.dealer_balance(dl) == before - (before - v), \
    (v, before, store.dealer_balance(dl))
assert "sổ nợ" in client.get(f"/don-hang/{doid}").text
client.post(f"/don-hang/{doid}/lam-tron", data={"lam_tron": "xuong:10000"})  # no change → no entry
assert store.dealer_balance(dl) == v
print("7. đại lý sổ nợ follows a làm tròn change OK")

# 8. wizard thành tiền tay -----------------------------------------------------------------
units = [{"product": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
          "ngang": 600, "cao": 800, "manual": "1", "thanh_tien_tay": "2100000", "so_luong": 2},
         {"product": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
          "ngang": 600, "cao": 800, "thanh_tien_tay": "2100000"}]  # not ticked → bảng giá
r = client.post("/khach/tiep-nhan", data={"name": "Khách Wizard Tay", "phone": "0901000203",
                                          "units": json.dumps(units)}, follow_redirects=False)
wq = int(r.headers["location"].rsplit("/", 1)[1])
got = [(i["thanh_tien"], i["is_manual_price"]) for i in store.quote_items_for(wq)]
assert got == [(4_200_000, 2), (1_008_000, 0)], got
print("8. wizard thành tiền tay OK")

# 9. tự điền tổng: wins over the select, kept with the total it was typed for --------------
tq = store.create_quote_header(cid, "", None, "", "", apply_vat=False)
client.post(f"/bao-gia/{tq}/hang-muc/moi", data=NK)  # 1.008.000đ
client.post(f"/bao-gia/{tq}/lam-tron", data={"lam_tron": "len:1000000", "lam_tron_tay": "980.000"})
assert store.get_quote(tq)["lam_tron"] == "tay:980000@1008000", "the typed tổng wins over the select"
page = client.get(f"/bao-gia/{tq}").text
assert 'value="tay:980000@1008000" selected>Tự điền 980.000đ' in page and 'name="lam_tron_tay"' in page
r = client.post(f"/bao-gia/{tq}/lam-tron", data={"lam_tron_tay": "98.000"})
assert r.status_code == 400 and store.get_quote(tq)["lam_tron"] == "tay:980000@1008000", \
    "a dropped zero is refused"
client.post(f"/bao-gia/{tq}/lam-tron", data={"lam_tron": "tay:980000@1008000", "lam_tron_tay": ""})
assert store.get_quote(tq)["lam_tron"] == "tay:980000@1008000", "saving the form again keeps it"
toid = store.create_order_from_quote(tq)
assert store.get_order(toid)["value_vnd"] == 980_000, "chốt carries it"
client.post(f"/don-hang/{toid}/hang-muc/cua-moi", data=NK)  # +1.008.000
assert store.get_order(toid)["value_vnd"] == 2_016_000, "typed for the old hạng mục: a cửa added drops it"
page = client.get(f"/don-hang/{toid}").text
assert '<details class="card" open><summary>Làm tròn tổng tiền' in page and "không còn áp dụng" in page, \
    "the đơn says the typed tổng dropped"
client.post(f"/don-hang/{toid}/lam-tron", data={"lam_tron_tay": "1.988.000"})
assert store.get_order(toid)["value_vnd"] == 1_988_000, "typed again for the new hạng mục"
for url in (f"/don-hang/{toid}/hoa-don", f"/don-hang/{toid}/bien-nhan",
            f"/khach/{cid}/hoa-don?chon=1&don={toid}"):
    t = client.get(url).text
    assert "Làm tròn" not in t and "1.988.000đ" in t and "2.016.000" not in t, url
# audit 05/12: deleting a hạng mục no longer leaves the old discount on what is left
gone = store.order_items_for(toid)[-1]
client.post(f"/don-hang/{toid}/hang-muc/{gone['id']}/xoa")
assert store.get_order(toid)["value_vnd"] == 1_008_000, "a hạng mục deleted drops the typed tổng too"
client.post(f"/don-hang/{doid}/lam-tron", data={"lam_tron_tay": "950.000"})
assert store.get_order(doid)["value_vnd"] == 950_000 == store.dealer_balance(dl), "sổ nợ follows"
# 03/12 rows kept the difference: startup turns each into the tổng it shows today
import sqlite3  # noqa: E402
with sqlite3.connect(os.environ["DB_PATH"]) as raw:
    raw.execute("UPDATE quotes SET lam_tron = 'tay:-28000' WHERE id = ?", (tq,))
    raw.execute("UPDATE orders SET lam_tron = 'tay:-600000' WHERE id = ?", (toid,))  # half: never applied
store._lam_tron_tay_goc()
assert store.get_quote(tq)["lam_tron"] == "tay:980000@1008000", store.get_quote(tq)["lam_tron"]
assert store.get_order(toid)["lam_tron"] is None, "a difference that wasn't applying is dropped"
print("9. tự điền tổng: wins, dropped zero refused, kept, carried, dropped when hạng mục change, "
      "off paper, sổ nợ, old rows converted OK")
print("\nALL LÀM TRÒN / THÀNH TIỀN TAY SMOKE TESTS PASSED")

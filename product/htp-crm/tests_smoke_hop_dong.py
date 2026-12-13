"""Smoke test for the hợp đồng kinh tế (.docx) export.

Rebuilds the real "THÀNH PHỐ CẦN THƠ" contract as a báo giá and asserts the
generated document fixes the arithmetic the hand-typed original got wrong:
its VAT line read 2.004.000 where 10% of 22.042.000 is 2.204.200, and its
"Bằng chữ" line read "Hai mươi ba triệu hai trăm hai mươi mốt nghìn" against a
24.046.000 total. Also covers the đơn hàng side (phụ kiện must not be billed
twice off the snapshotted order_items), the số-hợp-đồng counter, and the
không-xuất-VAT layout.

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_hop_dong.py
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

from docx import Document
from fastapi.testclient import TestClient

import app
import baogia
import hopdong
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"


def doc_text(data: bytes) -> tuple[str, list]:
    """(all paragraph text, table rows as lists of cell strings)."""
    d = Document(io.BytesIO(data))
    text = "\n".join(p.text for p in d.paragraphs)
    tables = [[[c.text.strip() for c in row.cells] for row in t.rows] for t in d.tables]
    return text, tables


# ---- the Cần Thơ job, as the family would enter it -------------------------------
cid = store.create_customer("CÔNG TY CỔ PHẦN XÂY DỰNG THÀNH PHỐ CẦN THƠ", "02923830305",
                            "KH", "khac",
                            address="530 Cách Mạng Tháng Tám, Phường Bình Thủy, TP Cần Thơ")
qid = store.create_quote_header(cid, note="Cửa kéo, cửa nhôm Việt 2 ly có lam và lắp lại cửa cuốn",
                                 apply_vat=True)
# Manual prices throughout — this is a one-off công ty job quoted off the sheet,
# and it keeps the test independent of the price-table values.
store.add_quote_item(qid, "cua_keo", "", "", 2100, 2300, 3_525_900, True,
                     mau_sac="U kem, nhíp ghi, lá kem (lá kín)")
store.add_quote_item(qid, "nhom_kinh", "", "", 960, 3190, 7_962_240, True,
                     mau_sac="Kính mờ 8 ly CL, nhôm màu trắng", ghi_chu="phụ kiện Candy")
store.add_quote_item(qid, "nhom_kinh", "", "", 960, 3020, 7_537_920, True,
                     mau_sac="Kính mờ 8 ly CL, nhôm màu trắng", ghi_chu="phụ kiện Candy")
store.add_quote_item(qid, "nhom_kinh", "", "", 600, 1250, 1_875_000, True,
                     ghi_chu="Cửa sổ")

TONG = 3_525_900 + 7_962_240 + 7_537_920 + 1_875_000   # 20.901.060
VAT = TONG // 10
TONG_CONG = TONG + VAT

# ---- form renders and suggests contract no. 1 ------------------------------------
r = client.get(f"/bao-gia/{qid}/hop-dong")
assert r.status_code == 200, f"form failed: {r.status_code}"
assert 'name="b_mst"' in r.text, "Bên B MST field missing from the form"
assert 'value="1"' in r.text, "should suggest số hợp đồng 1 for a fresh year"
assert "CÔNG TY CỔ PHẦN XÂY DỰNG" in r.text, "customer name should prefill Bên B"

# ---- export ----------------------------------------------------------------------
r = client.post(f"/bao-gia/{qid}/hop-dong", data={
    "so": "5", "ngay": "2026-08-01",
    "b_name": "CÔNG TY CỔ PHẦN XÂY DỰNG THÀNH PHỐ CẦN THƠ",
    "b_address": "530 Cách Mạng Tháng Tám, Phường Bình Thủy, TP Cần Thơ",
    "b_phone": "02923830305", "b_mst": "1800155533",
    "b_stk": "", "b_dai_dien": "Vũ Tất Dậu", "b_chuc_vu": "Giám đốc",
    "so_do": "Cửa kéo, cửa nhôm Việt 2 ly có lam và lắp lại cửa cuốn",
    "dia_chi_lap": "530 Cách Mạng Tháng Tám", "nguoi_nhan": "",
    "coc_pct": "30", "so_ngay": "07",
})
assert r.status_code == 200, f"export failed: {r.status_code} {r.text[:300]}"
assert "wordprocessingml" in r.headers["content-type"], r.headers["content-type"]
assert ".docx" in r.headers["content-disposition"], r.headers["content-disposition"]

text, tables = doc_text(r.content)

# ---- boilerplate is intact -------------------------------------------------------
for must in ("HỢP ĐỒNG KINH TẾ", "Số 5 /2026",
             "CÔNG TY TNHH-SX-TM-DV HƯNG THÀNH PHÁT", "1800711124",
             "Ông Mai Văn Trung", "Điều 1 : NỘI DUNG CÔNG VIỆC",
             "Điều 8 : TRÁCH NHIỆM CHUNG"):
    assert must in text, f"missing boilerplate: {must!r}"
# Điều 8 carries the báo giá's 100% sai vật tư promise (13/12/2026)
assert "bên A bồi thường cho bên B 100% giá trị hợp đồng" in text, "100% clause missing from Điều 8"
# Signature row is the trailing table, not a paragraph
assert tables[-1][0] == ["ĐẠI DIỆN BÊN A", "ĐẠI DIỆN BÊN B"], tables[-1][0]
assert "ngày 01 tháng 08 năm 2026" in text, "ngày ký not rendered"
assert "Vũ Tất Dậu" in text and "1800155533" in text, "Bên B fields not rendered"
# STK bên B was left blank -> dotted rule to fill in by hand, like the paper form
assert "STK" in text and "......" in text, "blank Bên B field should print dots"

# Điều 1 opener is built from the loại cửa actually on the job — cửa cuốn must
# not appear in it (the job has none), though it may appear in the free-text
# "Số đo cụ thể" line below, which is typed by hand.
noi_dung = hopdong.noi_dung_cong_viec(store.quote_items_for(qid))
assert noi_dung.endswith("cửa kéo, cửa nhôm"), noi_dung
assert noi_dung in text, "nội dung công việc line missing from the contract"

# ---- the arithmetic the original got wrong ---------------------------------------
tbl = tables[0]
assert tbl[0] == ["QUY CÁCH", "Đ.V.T", "S.L", "Đ.GIÁ", "T.TIỀN"], tbl[0]
assert len(tbl) == 1 + 4 + 3, f"expected header + 4 lines + 3 totals, got {len(tbl)}"

def money(s: str) -> int:
    return int(s.replace(".", "") or 0)

lines = tbl[1:5]
assert money(lines[0][4]) == 3_525_900, lines[0]
assert lines[0][1] == "m²" and lines[0][2] == "4,83", lines[0]
assert "KT: 2.100 x 2.300 (mm) - 01 bộ" in lines[0][0], lines[0][0]
assert lines[1][2] == "3,0624", lines[1]

tong_row, vat_row, tc_row = tbl[5], tbl[6], tbl[7]
assert tong_row[0] == "Tổng" and money(tong_row[4]) == TONG, tong_row
assert vat_row[0] == "VAT (10%)", vat_row
assert money(vat_row[4]) == VAT, f"VAT must be exactly 10%: {vat_row}"
assert money(tc_row[4]) == TONG_CONG, tc_row
assert money(tong_row[4]) + money(vat_row[4]) == money(tc_row[4]), "totals must add up"
# line items must sum to Tổng — the original's rounded-by-hand rows did not
assert sum(money(l[4]) for l in lines) == money(tong_row[4]), "lines must sum to Tổng"

# ---- bằng chữ matches the total it sits under ------------------------------------
expected_words = baogia.doc_so_tien(TONG_CONG)
assert f"Bằng chữ: {expected_words}." in text, \
    f"bằng chữ wrong.\n  got: {[l for l in text.splitlines() if 'Bằng chữ' in l]}\n  want: {expected_words}"

# ---- cọc + còn lại reconcile exactly ---------------------------------------------
coc = round(TONG_CONG * 30 / 100)
assert f"{coc:,}".replace(",", ".") in text, "cọc amount missing"
assert f"{TONG_CONG - coc:,}".replace(",", ".") in text, "số tiền còn lại missing"
assert "tương đương 30% giá trị hợp đồng" in text
assert "trong vòng 07 ngày" in text

# ---- counter advanced; a lower number must not roll it back ----------------------
assert store.next_hop_dong_so("2026") == 6, store.next_hop_dong_so("2026")
store.bump_hop_dong_so("2026", "3")
assert store.next_hop_dong_so("2026") == 6, "counter must never go backwards"
store.bump_hop_dong_so("2026", "12A")   # out-of-band number, ignored
assert store.next_hop_dong_so("2026") == 6, "non-numeric số must not move the counter"
assert store.next_hop_dong_so("2027") == 1, "each year starts its own sequence"

# ---- đơn hàng side: phụ kiện snapshotted once, not billed twice -------------------
qid2 = store.create_quote_header(cid, accessories="Thay bộ khóa tròn x2 =340000", apply_vat=True)
store.add_quote_item(qid2, "cua_cuon", "Cửa cuốn công nghệ Đức", "KV thường",
                     4000, 3000, 12_000_000, True)
store.set_quote_status(qid2, "won")
oid = store.create_order_from_quote(qid2)
o_items = store.order_items_for(oid)
assert any(i["product"] == "khac" for i in o_items), "phụ kiện should snapshot onto the order"

r = client.post(f"/don-hang/{oid}/hop-dong", data={
    "so": "6", "ngay": "2026-08-02", "b_name": "CÔNG TY CỔ PHẦN XÂY DỰNG THÀNH PHỐ CẦN THƠ",
    "coc_pct": "30", "so_ngay": "07",
})
assert r.status_code == 200, f"order export failed: {r.status_code} {r.text[:300]}"
_otext, otables = doc_text(r.content)
otbl = otables[0]
o_lines = otbl[1:-3]
assert sum(money(l[4]) for l in o_lines) == sum(i["thanh_tien"] for i in o_items), \
    "order contract must bill the snapshotted hạng mục exactly once"
assert any(l[1] == "bộ" for l in o_lines), "phụ kiện line should bill per bộ"

# ---- không xuất VAT: single T/Cộng row, no 0đ tax line ---------------------------
store.set_order_vat(oid, False)
r = client.post(f"/don-hang/{oid}/hop-dong", data={
    "so": "7", "ngay": "2026-08-03", "b_name": "X", "coc_pct": "30", "so_ngay": "07",
})
assert r.status_code == 200, r.status_code
ntext, ntables = doc_text(r.content)
assert not any(row[0].startswith("VAT") for row in ntables[0]), \
    "đơn không xuất VAT must not print a VAT row"
assert ntables[0][-1][0] == "T/Cộng", ntables[0][-1]

# ---- guard: nothing to export ----------------------------------------------------
empty_q = store.create_quote_header(cid)
r = client.get(f"/bao-gia/{empty_q}/hop-dong")
assert r.status_code == 400, f"empty quote should be rejected, got {r.status_code}"

# ---- helpers ---------------------------------------------------------------------
assert hopdong._qty(4.83) == "4,83" and hopdong._qty(3.0624) == "3,0624"
assert hopdong._qty(2.0) == "2", hopdong._qty(2.0)
assert hopdong._vnd(3_525_900) == "3.525.900"
assert hopdong._mm(2100) == "2.100"
assert hopdong._or_dots("", 5) == "....." and hopdong._or_dots(" x ") == "x"

print("ALL HỢP ĐỒNG SMOKE TESTS PASSED")

"""Smoke test: a đại lý đơn's biên nhận / hóa đơn agree with sổ nợ (Hughie, 26/11/2026).

"Phần thanh toán ghi nợ và biên nhận trên đơn hàng không sync": anh Cường's
đơn 10.263.500đ had 9.260.000đ paid and 1.000.000đ left in sổ nợ, yet the
biên nhận printed Đặt trước 0đ (it only read order_payments, a khách lẻ's). And
editing the đơn's hạng mục after chốt left the chốt charge in sổ nợ stale.

1. anh Cường's sổ nợ, as typed on the day → biên nhận Đặt trước 9.263.500đ, Còn lại 1.000.000đ.
2. Hạng mục added / edited / deleted after chốt → sổ nợ follows the đơn value.
3. Two đơn, one lump payment → it clears the oldest đơn first.
4. The đơn's own hóa đơn prints the same đã thanh toán.
5. A đơn chốt while the khách was still KH keeps its money on the đơn, and
   neither a hạng mục edit nor a VAT flip writes it into sổ nợ.
6. Money that names a đơn pays that đơn; any excess clears the oldest đơn
   (Hughie, 02/12/2026: Quí Tân Quế's cửa kéo hóa đơn said chưa thanh toán).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_dl_bien_nhan.py
"""
import os
import re
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

NK = {"loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
      "ngang": "600", "cao": "800"}  # 1.008.000đ, không VAT


def row(html: str, label: str) -> str:
    """The amount a document's summary row prints, e.g. row(html, 'CÒN LẠI'); Đặt trước /
    Đã thanh toán may carry each khoản dated in its label (views._dated)."""
    m = re.search(rf'{re.escape(label)}(?: <span class="doc-pay">[^<]*</span>)?:</th><td class="num">([\d.]+)đ', html)
    assert m, f"no {label} row"
    return m.group(1)


def bien_nhan(oid: int) -> str:
    r = client.get(f"/don-hang/{oid}/bien-nhan")
    assert r.status_code == 200, r.status_code
    return r.text


def dl_order(name: str, phone: str, tong: int) -> tuple:
    """A đại lý đơn worth ``tong`` (không VAT), charged into sổ nợ like chốt does."""
    cid = store.create_customer(name, phone, "DL")
    oid = store.create_order(cid, "cua_keo", "Cửa kéo")
    store.add_order_item(oid, description="Cửa kéo", thanh_tien=tong)
    store.add_debt_entry(cid, "charge", tong, note=f"Đơn hàng #{oid}", order_id=oid)
    return cid, oid


# 1. anh Cường's sổ nợ exactly as typed on 26/11 -------------------------------------
# The chốt charge was deleted (stale after a hạng mục edit) and re-typed by hand
# rounded and naming no đơn; the payment came in through "Ghi nợ đơn này".
cuong, c_oid = dl_order("Anh Cường", "0939000143", 10_263_500)
store.delete_debt_entry(store.ledger_for_dealer(cuong)[0]["id"], cuong)
client.post(f"/cong-no/{cuong}/them", data={"entry_type": "payment", "amount_vnd": "9.260.000",
                                             "order_id": str(c_oid)})
client.post(f"/cong-no/{cuong}/them", data={"entry_type": "charge", "amount_vnd": "10.260.000"})
assert store.dealer_balance(cuong) == 1_000_000
html = bien_nhan(c_oid)
assert (row(html, "TỔNG CỘNG"), row(html, "Đặt trước"), row(html, "CÒN LẠI")) == \
    ("10.263.500", "9.263.500", "1.000.000"), "biên nhận must agree with sổ nợ"
print("1. anh Cường: biên nhận Đặt trước 9.263.500đ, Còn lại 1.000.000đ OK")

# 2. hạng mục changed after chốt → sổ nợ follows ------------------------------------
dl = store.create_customer("Đại Lý Sửa Hạng Mục", "0939000201", "DL")
qid = store.create_quote_header(dl, "", None, "", "", apply_vat=False)
client.post(f"/bao-gia/{qid}/hang-muc/moi", data=NK)
oid = store.create_order_from_quote(qid)
assert store.dealer_balance(dl) == store.get_order(oid)["value_vnd"] == 1_008_000
client.post(f"/don-hang/{oid}/hang-muc/moi", data={"description": "Ray", "thanh_tien": "500.000"})
assert store.dealer_balance(dl) == store.get_order(oid)["value_vnd"] == 1_508_000
ray = [i for i in store.order_items_for(oid) if i["description"] == "Ray"][0]
client.post(f"/don-hang/{oid}/hang-muc/{ray['id']}/sua",
            data={"description": "Ray", "thanh_tien": "300.000"})
assert store.dealer_balance(dl) == store.get_order(oid)["value_vnd"] == 1_308_000
client.post(f"/don-hang/{oid}/hang-muc/{ray['id']}/xoa")
assert store.dealer_balance(dl) == store.get_order(oid)["value_vnd"] == 1_008_000
notes = [e["note"] for e in store.ledger_for_dealer(dl)]
assert notes.count(f"Sửa hạng mục đơn hàng #{oid}") == 3, notes
client.post(f"/don-hang/{oid}/hang-muc/{store.order_items_for(oid)[0]['id']}/sua",
            data={"description": "Cửa sổ", "thanh_tien": "1.008.000", "mau_sac": "đen"})
assert len(store.ledger_for_dealer(dl)) == 4, "no change in value → no sổ nợ line"
assert store.doc_paid(store.get_order(oid)) == 0, "a price cut naming the đơn is not money in"
print("2. hạng mục thêm / sửa / xóa after chốt → sổ nợ follows the đơn OK")

# 3. one lump payment clears the oldest đơn first ------------------------------------
lump, old = dl_order("Đại Lý Hai Đơn", "0939000301", 5_000_000)
store.create_order(lump, "cua_keo", "Cửa kéo")  # never charged → not in sổ nợ, not counted
new = store.create_order(lump, "cua_keo", "Cửa kéo")
store.add_order_item(new, description="Cửa kéo", thanh_tien=3_000_000)
store.add_debt_entry(lump, "charge", 3_000_000, note=f"Đơn hàng #{new}", order_id=new)
store.add_debt_entry(lump, "payment", 6_000_000, note="Thanh toán đủ")
old_bn, new_bn = bien_nhan(old), bien_nhan(new)
assert (row(old_bn, "Đặt trước"), row(old_bn, "CÒN LẠI")) == ("5.000.000", "0")
assert (row(new_bn, "Đặt trước"), row(new_bn, "CÒN LẠI")) == ("1.000.000", "2.000.000")
print("3. a lump payment clears the oldest đơn first (5tr paid, 1tr of 3tr) OK")

# 4. the đơn's own hóa đơn says the same ---------------------------------------------
hd = client.get(f"/don-hang/{c_oid}/hoa-don").text
assert (row(hd, "Đã thanh toán"), row(hd, "CÒN LẠI")) == ("9.263.500", "1.000.000")
print("4. hóa đơn: Đã thanh toán 9.263.500đ, Còn lại 1.000.000đ OK")

# 5. chốt while still KH, then made a đại lý: money stays on the đơn ------------------
kh = store.create_customer("Khách Thành Đại Lý", "0939000501", "KH")
kq = store.create_quote_header(kh, "", None, "", "", apply_vat=False)
client.post(f"/bao-gia/{kq}/hang-muc/moi", data=NK)
koid = store.create_order_from_quote(kq)
store.add_order_payment(koid, amount_vnd=400_000)
with store._connect() as db:
    db.execute("UPDATE customers SET type = 'DL' WHERE id = ?", (kh,))
assert (row(bien_nhan(koid), "Đặt trước"), row(bien_nhan(koid), "CÒN LẠI")) == ("400.000", "608.000")
client.post(f"/don-hang/{koid}/hang-muc/moi", data={"description": "Ray", "thanh_tien": "100.000"})
client.post(f"/don-hang/{koid}/vat", data={"apply_vat": "1"}, follow_redirects=False)
assert store.get_order(koid)["value_vnd"] == 1_218_800 and store.ledger_for_dealer(kh) == [], \
    "a đơn sổ nợ never charged must not get partial sổ nợ lines"
print("5. đơn chốt as khách lẻ keeps its money on the đơn; sổ nợ untouched OK")

# 6. money that names a đơn pays that đơn (Quí Tân Quế, cọc 10tr) --------------------


def nhom_then_keo(name: str, phone: str) -> tuple:
    """Nhôm 56.481.600đ, then a newer cửa kéo 2.535.000đ, both in sổ nợ."""
    cid, nhom = dl_order(name, phone, 56_481_600)
    keo = store.create_order(cid, "cua_keo", "Cửa kéo")
    store.add_order_item(keo, description="Cửa kéo", thanh_tien=2_535_000)
    store.add_debt_entry(cid, "charge", 2_535_000, note=f"Đơn hàng #{keo}", order_id=keo)
    return cid, nhom, keo


qui, nhom, keo = nhom_then_keo("Quí Tân Quế", "0939000601")
client.post(f"/cong-no/{qui}/them", data={"entry_type": "payment", "amount_vnd": "2.535.000",
                                           "order_id": str(keo), "method": "Tiền mặt"})
hd = client.get(f"/don-hang/{keo}/hoa-don").text
assert (row(hd, "Đã thanh toán"), row(hd, "CÒN LẠI")) == ("2.535.000", "0"), "cửa kéo đã trả đủ"
assert store.doc_paid(store.get_order(nhom)) == 0
client.post(f"/cong-no/{qui}/them", data={"entry_type": "payment", "amount_vnd": "7.465.000",
                                           "order_id": str(nhom)})
hd = client.get(f"/don-hang/{nhom}/hoa-don").text
assert (row(hd, "Đã thanh toán"), row(hd, "CÒN LẠI")) == ("7.465.000", "49.016.600")
qui2, nhom2, keo2 = nhom_then_keo("Quí Tân Quế cọc một lần", "0939000602")
store.add_debt_entry(qui2, "payment", 10_000_000, order_id=keo2)  # the whole cọc on the cửa kéo
assert store.doc_paid(store.get_order(keo2)) == 2_535_000
assert store.doc_paid(store.get_order(nhom2)) == 7_465_000, "the excess clears the nhôm"
print("6. money naming a đơn pays it, the rest of the cọc goes on the nhôm OK")

print("\nAll đại lý biên nhận / sổ nợ sync checks passed.")

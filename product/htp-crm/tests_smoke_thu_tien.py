"""Smoke test: Thu tiền on every đơn, Sửa on every khoản, the tidied Công nợ / Khách.

Hughie (30/11/2026): "on đơn hàng i have no where to input how much they pay and
adjust" + "optimize the khách and công nợ page". A đại lý đơn had no money block at
all (only "Ghi nợ đơn này", which charged the sổ nợ a second time); a khách lẻ đơn
folded its form away; no khoản could be fixed, only deleted.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_thu_tien.py
"""
import os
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
today = store.today_vn()


def kh_order(name: str, phone: str, tong: int) -> tuple:
    cid = store.create_customer(name, phone, "KH")
    oid = store.create_order(cid, "cua_cuon", "Cửa cuốn", apply_vat=False)
    store.add_order_item(oid, product="cua_cuon", description="Cửa cuốn", thanh_tien=tong)
    store.recompute_order_value(oid)
    return cid, oid


# 1. khách lẻ đơn: the form is open, Lưu is its first button, Đã thu đủ posts thu-du --
cid, oid = kh_order("Chị Thu Tiền", "0901000501", 12_000_000)
html = client.get(f"/don-hang/{oid}").text
panel = html[html.index('id="thanh-toan"'):html.index('id="tien-do"')]
assert f'action="/don-hang/{oid}/thanh-toan"' in panel and "<details" not in panel.split("pay-form")[0]
assert panel.index('<button class="btn copy">Lưu</button>') < panel.index(f'formaction="/don-hang/{oid}/thu-du"'), \
    "Enter on the phone keyboard must hit Lưu (the typed amount), not Đã thu đủ"
assert "Đã thu đủ 12.000.000đ" in panel and "<span>Còn lại</span><b>12.000.000đ</b>" in panel
print("1. khách lẻ đơn: Thu tiền open, Lưu first, Đã thu đủ → thu-du OK")

# 2. partial payment, then Sửa it; Sửa / Xóa only reach this đơn's khoản ----------------
r = client.post(f"/don-hang/{oid}/thanh-toan", data={"amount_vnd": "5.000.000", "method": "Tiền mặt",
                                                     "pay_date": "2026-11-20", "kind": "coc"},
                follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{oid}"
pay = store.order_payments_for(oid)[0]
assert (pay["amount_vnd"], pay["pay_date"], pay["kind"]) == (5_000_000, "2026-11-20", "coc")
r = client.post(f"/don-hang/{oid}/thanh-toan/{pay['id']}/sua",
                data={"amount_vnd": "4.000.000", "pay_date": "2026-11-21", "kind": "thanh_toan",
                      "method": "Chuyển khoản", "note": "khách gửi"}, follow_redirects=False)
assert r.status_code == 303
pay = store.order_payments_for(oid)[0]
assert (pay["amount_vnd"], pay["pay_date"], pay["kind"], pay["method"], pay["note"]) == \
    (4_000_000, "2026-11-21", "thanh_toan", "Chuyển khoản", "khách gửi")
assert store.get_order(oid)["balance_vnd"] == 8_000_000
_, other = kh_order("Anh Khác Đơn", "0901000502", 1_000_000)
r = client.post(f"/don-hang/{other}/thanh-toan/{pay['id']}/sua",
                data={"amount_vnd": "1", "pay_date": today})
assert r.status_code == 404, "a khoản can only be fixed from its own đơn"
client.post(f"/don-hang/{other}/thanh-toan/{pay['id']}/xoa")
assert store.order_payments_for(oid), "Xóa from another đơn must not delete this khoản"
r = client.post(f"/don-hang/{oid}/thanh-toan/{pay['id']}/sua", data={"amount_vnd": "0", "pay_date": today})
assert r.status_code == 400
html = client.get(f"/don-hang/{oid}").text
assert f'action="/don-hang/{oid}/thanh-toan/{pay["id"]}/sua"' in html and "Xóa khoản này" in html
print("2. Sửa a khoản (số tiền, ngày, loại, hình thức, ghi chú), scoped to its đơn OK")

# 3. Đã thu đủ carries its ngày --------------------------------------------------------
client.post(f"/don-hang/{oid}/thu-du", data={"method": "Tiền mặt", "pay_date": "2026-11-25"})
last = store.order_payments_for(oid)[-1]
assert (last["amount_vnd"], last["pay_date"]) == (8_000_000, "2026-11-25")
assert store.get_order(oid)["balance_vnd"] == 0
assert "+ Ghi thêm tiền" in client.get(f"/don-hang/{oid}").text, "paid đơn folds its form"
print("3. Đã thu đủ takes the ngày picked OK")

# 4. bớt lẻ on the CRM's own form, as Thu Chi does it ----------------------------------
_, le = kh_order("Cô Bớt Lẻ", "0901000503", 1_532_500)
assert "1.530.000đ" in client.get(f"/don-hang/{le}").text, "the hint names the bớt lẻ amount"
client.post(f"/don-hang/{le}/thanh-toan", data={"amount_vnd": "1.530.000"})
o = store.get_order(le)
assert (o["balance_vnd"], o["lam_tron"], o["paid_vnd"]) == (0, "xuong:10000", 1_530_000), o
print("4. 1.530.000đ on a 1.532.500đ đơn khách lẻ counts as paid OK")

# 5. đại lý đơn in sổ nợ: Thu tiền posts into the sổ, back to the đơn -----------------
dl = store.create_customer("Đại Lý Thu Tiền", "0901000504", "DL")
qid = store.create_quote_header(dl, apply_vat=False)
client.post(f"/bao-gia/{qid}/hang-muc/moi", data={"loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt",
                                                  "mau": "Cửa sổ 1.4ly", "ngang": "600", "cao": "800"})
d_oid = store.create_order_from_quote(qid)
value = store.get_order(d_oid)["value_vnd"]
assert store.dealer_balance(dl) == value > 0
html = client.get(f"/don-hang/{d_oid}").text
assert "Ghi nợ đơn này" not in html, "chốt already charged the sổ nợ; a second charge was one tap away"
assert "Thanh toán · sổ nợ đại lý" in html and f'action="/cong-no/{dl}/them"' in html
assert f'formaction="/cong-no/{dl}/thanh-toan-du"' in html
r = client.post(f"/cong-no/{dl}/them", data={"entry_type": "payment", "amount_vnd": "300.000",
                                              "order_id": str(d_oid), "method": "Chuyển khoản",
                                              "entry_date": "2026-11-28", "next": f"/don-hang/{d_oid}"},
                follow_redirects=False)
assert r.headers["location"] == f"/don-hang/{d_oid}"


def line(cust: int, entry_id: int = 0, **match) -> dict:
    # The sổ is ordered by ngày, so a back-dated khoản is not the last line.
    return [x for x in store.ledger_for_dealer(cust)
            if (not entry_id or x["id"] == entry_id) and all(x[k] == v for k, v in match.items())][-1]


e = line(dl, entry_type="payment")
assert (e["amount_vnd"], e["method"], e["order_id"], e["entry_date"]) == \
    (300_000, "Chuyển khoản", d_oid, "2026-11-28")
assert store.dealer_balance(dl) == value - 300_000
html = client.get(f"/don-hang/{d_oid}").text
assert f'<span>Còn lại</span><b>{app.views.fmt_vnd(value - 300_000)}</b>' in html
print("5. đại lý đơn: thu tiền into its sổ nợ, no second charge link OK")

# 6. Sửa a sổ nợ line, scoped to its đại lý; Xóa comes back where it was tapped --------
r = client.post(f"/cong-no/{dl}/sua/{e['id']}", data={"amount_vnd": "400.000", "entry_date": "2026-11-29",
                                                       "note": "CK sáng", "method": "Chuyển khoản",
                                                       "next": f"/don-hang/{d_oid}"},
                follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/don-hang/{d_oid}"
e2 = line(dl, e["id"])
assert (e2["amount_vnd"], e2["entry_date"], e2["note"]) == (400_000, "2026-11-29", "CK sáng")
dl2 = store.create_customer("Đại Lý Khác", "0901000505", "DL")
r = client.post(f"/cong-no/{dl2}/sua/{e['id']}", data={"amount_vnd": "1", "entry_date": today})
assert r.status_code == 404, "a sổ nợ line can only be fixed from its own đại lý"
r = client.post(f"/cong-no/{dl}/xoa/{e['id']}", data={"next": f"/don-hang/{d_oid}"}, follow_redirects=False)
assert r.headers["location"] == f"/don-hang/{d_oid}" and store.dealer_balance(dl) == value
print("6. Sửa / Xóa a sổ nợ line, scoped to its đại lý OK")

# 7. Trả hết sổ nợ carries its ngày ----------------------------------------------------
client.post(f"/cong-no/{dl}/thanh-toan-du", data={"method": "Tiền mặt", "entry_date": "2026-11-27"})
assert store.dealer_balance(dl) == 0 and line(dl, note="Thanh toán đủ")["entry_date"] == "2026-11-27"
print("7. Trả hết sổ nợ takes the ngày picked OK")

# 8. đại lý đơn no sổ nợ line names: one tap puts it in the sổ, then Thu tiền --------
v_oid = store.create_order(dl2, "khac", "Sửa motor", apply_vat=False)
store.add_order_item(v_oid, description="Motor", thanh_tien=2_000_000)
store.recompute_order_value(v_oid)
html = client.get(f"/don-hang/{v_oid}").text
assert "Ghi vào sổ nợ 2.000.000đ" in html and f'action="/cong-no/{dl2}/them"' in html
client.post(f"/cong-no/{dl2}/them", data={"entry_type": "charge", "amount_vnd": "2000000",
                                          "order_id": str(v_oid), "note": f"Đơn hàng #{v_oid}"})
html = client.get(f"/don-hang/{v_oid}").text
assert "Ghi vào sổ nợ" not in html and f'formaction="/cong-no/{dl2}/thanh-toan-du"' in html
print("8. đại lý đơn outside the sổ: Ghi vào sổ nợ, then Thu tiền OK")

# 9. Công nợ: the view's total, tabs with counts, Thu tiền on each card ---------------
cn = client.get("/cong-no").text
kh_owed = sum(x["balance_vnd"] for x in store.customer_debts())
dl_owed = sum(x["balance"] for x in store.dealer_balances())
assert f"<span>Tổng còn nợ</span><b>{app.views.fmt_vnd(kh_owed + dl_owed)}</b>" in cn
assert f"<h2>Đại lý · {app.views.fmt_vnd(dl_owed)}</h2>" in cn and "Đã thu</a>" in cn
assert cn.count('<summary class="btn done w-full">Thu tiền</summary>') == \
    len(store.customer_debts()) + len(store.dealer_balances())
assert "Tổng còn nợ" not in client.get("/cong-no?loc=da-thu").text
print("9. Công nợ: total first, a section per group that owes, Thu tiền per card OK")

# 10. Khách: newest activity first, Còn nợ filter, money on the card --------------------
client.post(f"/khach/{cid}/cham-soc", data={"note": "vừa gọi"})
html = client.get("/khach").text
assert html.index("Chị Thu Tiền") < html.index("Cô Bớt Lẻ"), "latest chăm sóc puts the khách on top"
assert 'href="/khach/moi"' in html and 'id="khach-n"' in html
no = client.get("/khach?loai=no").text
assert "Đại Lý Khác" in no and "Chị Thu Tiền" not in no, "Còn nợ lists only who owes"
assert "2.000.000đ</b><small>còn nợ</small>" in no
assert "Đại Lý Khác" not in client.get("/khach?loai=KH").text
detail = client.get(f"/khach/{dl2}").text
assert "Sổ nợ còn" in detail and f'href="/cong-no/{dl2}"' in detail
print("10. Khách: newest first, Còn nợ filter, money on each card OK")


# 11. Sổ đơn hàng: a đại lý card in the sổ nợ gets the còn nợ chip and Điều chỉnh too --
def card(html: str, oid: int) -> str:
    part = html[html.index(f'id="don-{oid}"'):]
    return part[:part.index('id="don-', 10)] if 'id="don-' in part[10:] else part


board = client.get("/don-hang").text
v_card = card(board, v_oid)
assert "còn nợ 2.000.000đ" in v_card and "Điều chỉnh" in v_card
assert f'action="/cong-no/{dl2}/them"' in v_card and f'name="order_id" value="{v_oid}"' in v_card
assert f"/don-hang/{v_oid}/thu-du" not in v_card, "a đại lý settles its whole sổ, never one card"
assert "Đã thu đủ" in card(board, d_oid), "a paid-up đại lý đơn reads Đã thu đủ"
r = client.post(f"/cong-no/{dl2}/them", data={"entry_type": "payment", "amount_vnd": "500.000",
                                              "order_id": str(v_oid), "next": "/don-hang"},
                follow_redirects=False)
assert r.headers["location"] == "/don-hang" and store.dealer_balance(dl2) == 1_500_000
assert "còn nợ 1.500.000đ" in card(client.get("/don-hang").text, v_oid)
print("11. Sổ đơn hàng: Điều chỉnh on a đại lý card goes into its sổ nợ OK")

print("thu tiền smoke: all checks passed")

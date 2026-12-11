"""Smoke test: each cọc / thanh toán printed with its ngày (Hughie, 11/12/2026).

"Bộ bé sáu thanh toán làm 2 lần, cọc 14 triệu, và vừa thanh toán 40 triệu. khi lên
phiếu tính tiền hoặc biên nhận nên ghi cụ thể ngày đặt cọc 14 triệu và ngày nhận
thêm 40 triệu, khi sau đòi họ không thể bắt bẻ mình ... cả báo giá cũng vậy."

The khoản go inside the Đã thanh toán / Đặt trước row, "(cọc 14.000.000đ ngày
30/11/2026; 40.000.000đ ngày 11/12/2026)", not rows of their own: on a full A4 the
extra rows pushed the signatures onto a second page.

1. A đại lý like A.Bé Sáu ô môn: a cọc and a later thanh toán in sổ nợ naming the
   đơn, and a hạng mục edit after chốt (its "Sửa hạng mục" lines are no money) →
   phiếu tính tiền, biên nhận, the khách's phiếu, báo giá PDF + Excel each date them.
2. A khách lẻ's đơn: its own cọc / thanh toán, dated, oldest first.
3. Sổ nợ money that names no đơn: the dated khoản don't add up to Đã thanh toán, so
   the row keeps its plain label.
4. A báo giá before chốt with a cọc: Đã thanh toán / Còn lại (that cọc has no ngày),
   and ?qr=1 asks for Còn lại, not the 30% tạm ứng (PDF + Excel).

Runs against a throwaway temp SQLite DB — never touches data/htp.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_ngay_thanh_toan.py
"""
import io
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
from openpyxl import load_workbook

import app
import store
import views

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

NK = {"loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
      "ngang": "600", "cao": "800"}


def n(v: int) -> str:
    return f"{v:,}".replace(",", ".")


def get(url: str) -> str:
    r = client.get(url)
    assert r.status_code == 200, (url, r.status_code)
    return r.text


def rows(html: str) -> list:
    """A document's summary rows, top to bottom: [(label as printed, amount)]."""
    return [(re.sub(r"<[^>]+>", "", label), amount) for label, amount in
            re.findall(r'<th colspan="\d+">((?:[^<]|</?span[^>]*>)*)</th><td class="num">([\d.]+)đ</td>', html)]


def after(html: str, label: str) -> list:
    """The summary rows under ``label`` (TỔNG CỘNG:, Tổng đơn #…:)."""
    rs = rows(html)
    i = [lbl for lbl, _ in rs].index(label)
    return rs[i + 1:]


def tong(html: str) -> int:
    return int(dict(rows(html))["TỔNG CỘNG:"].replace(".", ""))


def xlsx(url: str) -> tuple:
    """(the Excel báo giá's rows from TỔNG CỘNG on as [(A, J)], all its text)."""
    ws = load_workbook(io.BytesIO(client.get(url).content)).active
    out, on = [], False
    for r in range(1, ws.max_row + 1):
        a, j = ws[f"A{r}"].value, ws[f"J{r}"].value
        on = on or a == "TỔNG CỘNG"
        if on and isinstance(j, int):
            out.append((str(a), j))
    text = " ".join(str(c.value) for row in ws.iter_rows() for c in row if c.value)
    return out, text


def quote(name: str, phone: str, type_: str) -> tuple:
    cid = store.create_customer(name, phone, type_)
    qid = store.create_quote_header(cid)
    r = client.post(f"/bao-gia/{qid}/hang-muc/moi", data=NK, follow_redirects=False)
    assert r.status_code == 303, r.text
    return cid, qid


# 1. A.Bé Sáu ô môn: cọc, then more money later, both naming the đơn ----------------
sau, sq = quote("A.Bé Sáu ô môn", "0909000157", "DL")
so = store.create_order_from_quote(sq)
for data in ({"amount_vnd": "300.000", "entry_date": "2026-11-30", "note": "Cọc"},
             {"amount_vnd": "400.000", "entry_date": "2026-12-11", "method": "Tiền mặt"}):
    r = client.post(f"/cong-no/{sau}/them", follow_redirects=False,
                    data={"entry_type": "payment", "order_id": str(so), **data})
    assert r.status_code == 303, r.text
# hạng mục added then taken off after chốt: a "Sửa hạng mục" charge and a cut, no money
store.delete_order_item(store.add_order_item(so, description="Ke góc", thanh_tien=200_000))
assert any(e["entry_type"] == "payment" and (e["note"] or "").startswith("Sửa hạng mục")
           for e in store.ledger_for_dealer(sau)), "the cut must be in sổ nợ for this test"

dated = "(cọc 300.000đ ngày 30/11/2026; 400.000đ ngày 11/12/2026):"
bn = get(f"/don-hang/{so}/bien-nhan")
t = tong(bn)
assert after(bn, "TỔNG CỘNG:") == [(f"Đặt trước {dated}", "700.000"), ("CÒN LẠI:", n(t - 700_000))], \
    after(bn, "TỔNG CỘNG:")
assert '<span class="doc-pay">(cọc 300.000đ' in bn, "the khoản are a detail inside the row"
hd = get(f"/don-hang/{so}/hoa-don")
assert after(hd, "TỔNG CỘNG:") == [(f"Đã thanh toán {dated}", "700.000"), ("CÒN LẠI:", n(t - 700_000))]
kh = get(f"/khach/{sau}/hoa-don")
assert after(kh, f"Tổng đơn #{so}:")[0] == (f"Đã thanh toán {dated}", "700.000"), "each đơn's own khoản"
assert after(kh, "TỔNG CỘNG (1 đơn):") == [("Đã thanh toán:", "700.000"), ("CÒN LẠI:", n(t - 700_000))]
bg = get(f"/bao-gia/{sq}/pdf")
assert after(bg, "TỔNG CỘNG:") == [(f"Đã thanh toán {dated}", "700.000"), ("CÒN LẠI:", n(t - 700_000))]
tail, _ = xlsx(f"/bao-gia/{sq}/xuat")
assert tail == [("TỔNG CỘNG", t), (f"ĐÃ THANH TOÁN {dated[:-1]}", 700_000), ("CÒN LẠI", t - 700_000)], tail
print("1. đại lý: cọc 30/11 + 11/12 dated on phiếu, biên nhận, phiếu khách, báo giá PDF + Excel; "
      "Sửa hạng mục lines left out OK")

# 2. khách lẻ: the đơn's own cọc / thanh toán, oldest first ---------------------------
le, lq = quote("Chị Khách Lẻ", "0909000158", "KH")
lo = store.create_order_from_quote(lq)
store.add_order_payment(lo, "thanh_toan", 200_000, "2026-12-05", method="Chuyển khoản")
store.add_order_payment(lo, "coc", 300_000, "2026-12-01")
hd = get(f"/don-hang/{lo}/hoa-don")
dated = "(cọc 300.000đ ngày 01/12/2026; 200.000đ ngày 05/12/2026):"
assert after(hd, "TỔNG CỘNG:") == [(f"Đã thanh toán {dated}", "500.000"), ("CÒN LẠI:", n(tong(hd) - 500_000))]
assert after(get(f"/don-hang/{lo}/bien-nhan"), "TỔNG CỘNG:")[0] == (f"Đặt trước {dated}", "500.000")
print("2. khách lẻ: cọc + thanh toán dated, oldest first OK")

# 3. sổ nợ money naming no đơn: no dated list that wouldn't add up -------------------
gop, gq = quote("Anh Đại Lý Gộp", "0909000159", "DL")
go = store.create_order_from_quote(gq)
client.post(f"/cong-no/{gop}/them", data={"entry_type": "payment", "amount_vnd": "500.000",
                                          "entry_date": "2026-12-02"})
bn = get(f"/don-hang/{go}/bien-nhan")
assert after(bn, "TỔNG CỘNG:") == [("Đặt trước:", "500.000"), ("CÒN LẠI:", n(tong(bn) - 500_000))]
assert "doc-pay" not in bn
print("3. lump sổ nợ payment: plain Đặt trước, no dated list OK")

# 4. báo giá before chốt, cọc typed on it: no ngày; the QR asks for Còn lại ----------
_, cq = quote("Anh Cọc Trước", "0909000160", "KH")
client.post(f"/bao-gia/{cq}/dat-coc", data={"deposit": "300.000"}, follow_redirects=False)
bg = get(f"/bao-gia/{cq}/pdf?qr=1")
t = tong(bg)
assert after(bg, "TỔNG CỘNG:") == [("Đã thanh toán:", "300.000"), ("CÒN LẠI:", n(t - 300_000))]
assert f"<b>Còn lại:</b> {views.fmt_vnd(t - 300_000)}" in bg and "Tạm ứng" not in bg
tail, text = xlsx(f"/bao-gia/{cq}/xuat?qr=1")
assert tail == [("TỔNG CỘNG", t), ("ĐÃ THANH TOÁN", 300_000), ("CÒN LẠI", t - 300_000)], tail
assert f"Còn lại: {views.fmt_vnd(t - 300_000)}" in text and "Tạm ứng" not in text
_, fresh = quote("Anh Chưa Cọc", "0909000161", "KH")
assert "Tạm ứng 30%" in get(f"/bao-gia/{fresh}/pdf?qr=1"), "no money in: still the 30% tạm ứng"
assert "Tạm ứng 30%" in xlsx(f"/bao-gia/{fresh}/xuat?qr=1")[1], "Excel too"
print("4. báo giá before chốt: cọc + Còn lại, QR asks for Còn lại (PDF + Excel) OK")

print("\nALL NGÀY THANH TOÁN CHECKS PASSED")

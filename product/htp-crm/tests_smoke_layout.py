"""Smoke test: the tidied đơn / báo giá / khách pages and the 5-tab phone bar.

Hughie (30/11/2026): the CRM got "fuzzy and hard to use … and maneuver around".
The pages now put what's needed most at the top and fold every Sửa into one
group lower down. This pins the order:

  - phone bar: 5 tabs; Báo cáo only in the computer sidebar
  - đơn: hạng mục + giấy tờ, money, tiến độ, then "Sửa đơn", Xóa last; an empty
    đơn opens its hạng mục editor right under the head
  - báo giá: the tổng (with cọc / còn lại) and Xuất / In above the cửa; cọc,
    thuế, làm tròn, chi phí khác, ghi chú fold into "Sửa báo giá"
  - khách: đơn hàng above báo giá, Gắn Zalo at the bottom, care log shows 5

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_layout.py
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


def in_order(html: str, *marks: str) -> None:
    at = [html.index(m) for m in marks]  # ValueError = a mark is missing
    assert at == sorted(at), f"out of order: {[m for _, m in sorted(zip(at, marks))]}"


client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

# 1. phone bar ---------------------------------------------------------------------
home = client.get("/").text
nav = home[home.index('<nav class="nav">'):]
nav = nav[:nav.index("</nav>")]
assert nav.count("<a ") == 5 and "/bao-cao" not in nav, nav
assert 'href="/bao-cao"' in home, "Báo cáo stays in the computer sidebar"
print("1. phone bar: 5 tabs, Báo cáo in the sidebar OK")

# 2. đơn hàng -----------------------------------------------------------------------
cid = store.create_customer("Khách Bố Cục", "0901000301", "KH")
oid = store.create_order(cid, "cua_cuon", "Cửa cuốn", 12_000_000)
store.add_order_item(oid, product="cua_cuon", description="Cửa cuốn", ngang_mm=3000,
                     cao_mm=2800, mau_sac="ghi", thanh_tien=12_000_000)
html = client.get(f"/don-hang/{oid}").text
in_order(html, '<div class="sub strong">Hạng mục (', "Xem phiếu tính tiền", "<span>Còn lại</span>", 'id="tien-do"',
         "<h2>Sửa đơn</h2>", "Sửa ngày lắp/giao", "Sửa hạng mục / thêm dòng",
         "+ Ghi sửa chữa", "Xóa đơn hàng")
empty = store.create_order(cid, "cua_keo", "Cửa kéo", 0)
in_order(client.get(f"/don-hang/{empty}").text,
         'id="don-head"', '<details class="card" open><summary>Sửa hạng mục / thêm dòng', 'id="tien-do"')
print("2. đơn: giấy tờ + money up top, Sửa grouped, Xóa last; empty đơn opens its editor OK")

# 3. báo giá ------------------------------------------------------------------------
NK = {"loai_cua": "nhom_kinh", "cong_nghe": "Nhôm Việt", "mau": "Cửa sổ 1.4ly",
      "ngang": "600", "cao": "800"}
qid = store.create_quote_header(cid, apply_vat=False)
client.post(f"/bao-gia/{qid}/hang-muc/moi", data=NK)
client.post(f"/bao-gia/{qid}/dat-coc", data={"deposit": "500.000"})
html = client.get(f"/bao-gia/{qid}").text
in_order(html, "Tổng tiền", "Đã đặt cọc", "<span>Còn lại</span>", "Xuất Báo Giá", "600×800mm",
         "+ Thêm cửa", "<h2>Sửa báo giá</h2>", "<summary>Sửa đặt cọc</summary>",
         "<summary>Sửa thuế (VAT)</summary>", "<summary>Sửa chi phí khác</summary>",
         "Xong, lưu báo giá")
assert "Quay lại danh sách" not in html, "the top bar's ← Báo giá replaces it"
print("3. báo giá: tổng + giấy tờ above the cửa, Sửa grouped OK")

# 4. khách --------------------------------------------------------------------------
for n in range(7):
    client.post(f"/khach/{cid}/cham-soc", data={"note": f"gọi lần {n}"})
html = client.get(f"/khach/{cid}").text
in_order(html, "<h2>Đơn hàng (", "<h2>Báo giá (", "Gắn Zalo", "Lịch sử chăm sóc")
log = html[html.index("Lịch sử chăm sóc"):]
assert log[:log.index("Xem thêm")].count('class="tl-item"') == 5, "care log shows the latest 5"
assert "gọi lần 0" in log[log.index("Xem thêm"):], "older lượt fold under Xem thêm, not dropped"
print("4. khách: đơn above báo giá, Gắn Zalo low, care log 5 + Xem thêm OK")

print("layout smoke: all checks passed")

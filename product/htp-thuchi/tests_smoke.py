"""Smoke test for Sổ Thu Chi.

Covers the things that would quietly corrupt the family's book: per-person login
and the stamp it writes, day/month totals, edit/delete, START_DATE gating, and
the CRM feed (including a CRM that's down — the sổ must keep working).

The CRM feed is stubbed at app.crm_thu so this test never needs a live CRM; the
real CRM endpoint has its own test (htp-crm/tests_smoke_api_thu.py).

Runs against a throwaway temp SQLite DB — never touches data/thuchi.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke.py
"""
import os
import tempfile
import unicodedata
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_thuchi_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["SESSION_SECRET"] = "test-session-secret"
# "Bà Nội" carries a deliberately accented password — compare_digest rejects
# non-ASCII str, so this is the case that 500s if the byte-compare regresses.
os.environ["USERS"] = "Ba Mẹ:pw-bame;Kế toán:pw-ketoan;Hughie:pw-hughie;Bà Nội:mật-khẩu-có-dấu"
os.environ["COOKIE_INSECURE"] = "1"  # TestClient talks plain http://testserver
os.environ["START_DATE"] = "2026-07-01"
os.environ["CRM_URL"] = ""  # no live CRM in tests; crm_thu is stubbed below

from fastapi.testclient import TestClient

import app
import store
import views

client = TestClient(app.app)

# Kept aside before the stub below replaces it — the real one is exercised at the
# end of this file (START_DATE window + CRM-outage path).
_REAL_CRM_THU = app.crm_thu
_REAL_CRM_NO, _REAL_CRM_TRA = app.crm_no, app.crm_tra

DAY = "2026-07-20"
MONTH = "2026-07"


def login(password: str) -> None:
    client.cookies.clear()
    r = client.post("/login", data={"password": password}, follow_redirects=False)
    assert r.status_code == 303, f"login failed: {r.status_code} {r.text}"
    assert "session" in client.cookies, "no session cookie set after login"


# ---- auth --------------------------------------------------------------------
r = client.get("/ngay", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/login", \
    "day view must not be reachable without logging in"

r = client.post("/login", data={"password": "sai-mat-khau"}, follow_redirects=False)
assert r.status_code == 303 and "error=1" in r.headers["location"], "wrong password should bounce"
assert "session" not in client.cookies, "a failed login must not set a session"

# a wrong password with Vietnamese dấu must fail cleanly, not blow up
r = client.post("/login", data={"password": "sai-mật-khẩu"}, follow_redirects=False)
assert r.status_code == 303 and "error=1" in r.headers["location"], \
    "an accented wrong password should bounce, not 500"

# the login field must not let a phone keyboard "help" — a Vietnamese IME
# autocapitalising the first letter is indistinguishable from a wrong password
r = client.get("/login")
for attr in ('type="password"', 'autocapitalize="none"', 'autocorrect="off"',
             'spellcheck="false"', 'autocomplete="current-password"'):
    assert attr in r.text, f"login input is missing {attr}"

# too many wrong tries -> a Vietnamese "wait a minute" page, never a raw JSON 429
for _ in range(6):
    r = client.post("/login", data={"password": "sai"}, follow_redirects=False)
assert r.status_code == 303 and "error=cho" in r.headers["location"], \
    "throttled login should redirect with a readable message, not raise 429"
assert "đợi một phút" in client.get("/login?error=cho").text, \
    "the throttle message should render in Vietnamese on the login page"
app._buckets.clear()  # reset the throttle for the tests that follow

# every configured person can get in, and lands as themselves
for pw, who in (("pw-bame", "Ba Mẹ"), ("pw-ketoan", "Kế toán"), ("pw-hughie", "Hughie"),
                ("mật-khẩu-có-dấu", "Bà Nội")):
    login(pw)
    r = client.get("/ngay")
    assert r.status_code == 200, f"{who} could not open the day view"
    assert who in r.text, f"top bar should show who is logged in ({who})"

# ---- ghi sổ: the stamp is the point ------------------------------------------
login("pw-bame")
r = client.post("/them", data={"kind": "chi", "so_tien": "1.250.000", "ngay": DAY,
                               "mo_ta": "Mua tôn", "hinh_thuc": "tien_mat"},
                follow_redirects=False)
assert r.status_code == 303, f"POST /them -> {r.status_code} {r.text}"

rows = store.entries_between(DAY, DAY)
assert len(rows) == 1, f"expected 1 entry, got {rows}"
e = rows[0]
assert e["amount_vnd"] == 1_250_000, f"'1.250.000' should parse to 1250000, got {e['amount_vnd']}"
assert e["kind"] == "chi" and e["method"] == "tien_mat"
assert e["created_by"] == "Ba Mẹ", f"entry not stamped with who wrote it: {e}"
assert e["updated_by"] == "", "a fresh entry should have no updated_by"

# a blank/garbage amount must not create a 0đ ghost row
r = client.post("/them", data={"kind": "chi", "so_tien": "", "ngay": DAY, "mo_ta": "trống"},
                follow_redirects=False)
assert r.status_code == 303 and "loi=so-tien" in r.headers["location"], \
    "empty amount should bounce back with a message"
assert len(store.entries_between(DAY, DAY)) == 1, "a blank amount created a row"

# số tiền as people type it (audit 05/12): reading only the digits saved '500k' as
# 500đ and '1.500.000,50' as 150.000.050đ; now the shorthand is read and anything
# unclear bounces back instead of being saved as a different number
for typed, want in (("500k", 500_000), ("1tr5", 1_500_000), ("1,5tr", 1_500_000),
                    ("12.000.000đ", 12_000_000), ("12,000,000", 12_000_000)):
    assert app._parse_vnd(typed) == want, (typed, app._parse_vnd(typed))
for typed in ("1.500.000,50", "-500.000", "12.5", "abc", "99999999999999999999"):
    assert app._parse_vnd(typed) is None, typed
    r = client.post("/them", data={"kind": "chi", "so_tien": typed, "ngay": DAY, "mo_ta": "rõ?"},
                    follow_redirects=False)
    assert r.status_code == 303 and "loi=so-tien" in r.headers["location"], (typed, r.status_code)
assert len(store.entries_between(DAY, DAY)) == 1, "an unclear amount created a row"

# ---- sửa: created_by stays, updated_by records who touched it ------------------
login("pw-ketoan")
eid = e["id"]
r = client.post(f"/sua/{eid}", data={"kind": "chi", "so_tien": "1.300.000", "ngay": DAY,
                                     "mo_ta": "Mua tôn (sửa)", "hinh_thuc": "chuyen_khoan"},
                follow_redirects=False)
assert r.status_code == 303, f"POST /sua -> {r.status_code} {r.text}"
e2 = store.get_entry(eid)
assert e2["amount_vnd"] == 1_300_000 and e2["method"] == "chuyen_khoan"
assert e2["created_by"] == "Ba Mẹ", "sửa must not rewrite who originally entered it"
assert e2["updated_by"] == "Kế toán", f"sửa must record who changed it, got {e2['updated_by']}"

r = client.get(f"/sua/{eid}")
assert r.status_code == 200 and "1.300.000" in r.text, "edit form should show the grouped amount"
r = client.get("/sua/999999")
assert r.status_code == 404, "editing a row that doesn't exist should 404, not 500"

# ---- totals + CRM feed --------------------------------------------------------
login("pw-bame")
store.add_entry("thu", 2_000_000, DAY, "Bán lẻ ngoài", "tien_mat", "Ba Mẹ")

CRM_ROWS = [
    {"date": DAY, "name": "Chị Lan", "kind": "coc", "method": "tiền mặt", "amount_vnd": 5_000_000},
    {"date": DAY, "name": "Đại lý A", "kind": "thanh_toan", "method": "chuyển khoản",
     "amount_vnd": 12_000_000},
]
app.crm_thu = lambda start, end: (CRM_ROWS, "")

r = client.get(f"/ngay?ngay={DAY}")
assert r.status_code == 200
# thu = 2tr manual + 5tr cọc + 12tr công nợ = 19tr; chi = 1,3tr; còn lại = 17,7tr
assert "19.000.000đ" in r.text, "day Thu total should include the CRM money-in"
assert "1.300.000đ" in r.text, "day Chi total missing"
assert "17.700.000đ" in r.text, "còn lại should be Thu − Chi"
assert "Chị Lan" in r.text and "Đại lý A" in r.text, "CRM rows should be listed"
assert "đặt cọc" in r.text, "a cọc row should be labelled as such"
assert r.text.count('href="/sua/') == 2, "CRM rows must be read-only (no Sửa link)"

# hình thức split folds the CRM's free-text methods onto our three buckets
assert "Tiền mặt: 7.000.000đ" in r.text, "tiền mặt split wrong (2tr manual + 5tr CRM)"
assert "Chuyển khoản: 12.000.000đ" in r.text, "chuyển khoản split wrong"

# ---- tháng --------------------------------------------------------------------
r = client.get(f"/thang?thang={MONTH}")
assert r.status_code == 200
assert "19.000.000đ" in r.text and "17.700.000đ" in r.text, "month totals should match the day"
assert "20/7" in r.text, "month ledger should list the day that has movement"
assert "31/7" in r.text, "month ledger should show every day, not just active ones"

# ---- CRM down: the sổ keeps working -------------------------------------------
app.crm_thu = lambda start, end: ([], "Chưa lấy được tiền đã thu bên CRM — phần nhập tay vẫn ghi bình thường.")
r = client.get(f"/ngay?ngay={DAY}")
assert r.status_code == 200, "a CRM outage must not take the sổ down"
assert "Chưa lấy được" in r.text, "a CRM outage should say so on the page"
assert "2.000.000đ" in r.text, "manual Thu should still show while the CRM is down"

r = client.post("/them", data={"kind": "chi", "so_tien": "500000", "ngay": DAY, "mo_ta": "Xăng"},
                follow_redirects=False)
assert r.status_code == 303, "must still be able to write while the CRM is down"

# ---- xoá ----------------------------------------------------------------------
before = len(store.entries_between(DAY, DAY))
r = client.post(f"/xoa/{eid}", follow_redirects=False)
assert r.status_code == 303, f"POST /xoa -> {r.status_code}"
assert len(store.entries_between(DAY, DAY)) == before - 1, "xoá did not remove the row"
assert store.get_entry(eid) == {}, "row should be gone"
r = client.post("/xoa/999999", follow_redirects=False)
assert r.status_code == 404, "deleting a row that doesn't exist should 404, not 500"

# ---- nói để nhập: a spoken line fills the quick form, and never saves ---------
def said(text):
    v = app._parse_noi(text)
    return v["kind"], v["amount"], v["description"]


for text, want in (
    ("Thu 25 triệu, Tuấn Cái Răng", ("thu", 25_000_000, "Tuấn Cái Răng")),
    ("Chí 13 triệu tiền kính...", ("chi", 13_000_000, "Tiền kính")),
    # phone speech engines can hand back decomposed dấu; "Chí" must still read as chi
    (unicodedata.normalize("NFD", "Chí 13 triệu tiền kính"), ("chi", 13_000_000, "Tiền kính")),
    ("Chi 13.000.000đ tiền kính", ("chi", 13_000_000, "Tiền kính")),
    ("chi 13 triệu đồng tiền kính", ("chi", 13_000_000, "Tiền kính")),
    ("chi 1 triệu rưỡi tiền công", ("chi", 1_500_000, "Tiền công")),
    ("chi 1 triệu 2 tiền điện", ("chi", 1_200_000, "Tiền điện")),
    ("chi 1 triệu 250 nghìn sơn", ("chi", 1_250_000, "Sơn")),
    ("chi 1,5 triệu", ("chi", 1_500_000, "")),
    ("chi 500k đổ xăng", ("chi", 500_000, "Đổ xăng")),
    ("thu 2 tỷ công trình", ("thu", 2_000_000_000, "Công trình")),
    ("đổ xăng 200", ("chi", 200_000, "Đổ xăng")),  # bare < 1000 = nghìn; no thu/chi = chi
    ("chi 3 cái bản lề 450 nghìn", ("chi", 450_000, "3 cái bản lề")),  # the number with a unit wins
    ("chi 500 nghìn 3 cái bản lề", ("chi", 500_000, "3 cái bản lề")),  # a count, not 500.300đ
    ("thuê xe 2 triệu", ("chi", 2_000_000, "Thuê xe")),  # "thuê" is not "thu"
    ("thu tiền anh Tuấn", ("thu", None, "Tiền anh Tuấn")),  # no number: amount left blank
    ("", ("chi", None, "")),
    # what the phone's engine really returned (from the live log, 21/11) for "Chi …":
    ("Chị chỉ 100.000 hay dây nhôm lắp bóng đèn", ("chi", 100_000, "Hay dây nhôm lắp bóng đèn")),
    ("Thi 900.000 dây nhôm lắp bóng đèn", (None, 900_000, "Dây nhôm lắp bóng đèn")),  # thu or chi? ask
    ("chỉ 13 triệu tiền kính", ("chi", 13_000_000, "Tiền kính")),
    ("thủ 25 triệu anh Hùng", ("thu", 25_000_000, "Anh Hùng")),
    ("tri 200k đổ xăng", (None, 200_000, "Đổ xăng")),
    # a sound-alike is a direction only with a number right after it
    ("chị Lan 5 triệu", ("chi", 5_000_000, "Chị Lan")),
    ("thù lao thợ 500k", ("chi", 500_000, "Thù lao thợ")),
    ("thư ký 3 triệu", ("chi", 3_000_000, "Thư ký")),  # a secretary's pay is not a Thu
    ("thư 3 triệu", ("thu", 3_000_000, "")),  # but "thư" straight before a number is a garbled thu
    # Deepgram writes amounts as words (its real output on the 21/11 test phrases):
    ("chi một trăm nghìn mua dây nhôm lắp bóng đèn", ("chi", 100_000, "Mua dây nhôm lắp bóng đèn")),
    ("thu hai mươi lăm triệu chuyển khoản anh tuấn cái răng", ("thu", 25_000_000, "Anh tuấn cái răng")),
    ("chi mười ba triệu tiền kính", ("chi", 13_000_000, "Tiền kính")),
    ("thu năm triệu đặt cọc chị lan ninh kiều", ("thu", 5_000_000, "Đặt cọc chị lan ninh kiều")),
    ("chi chín trăm nghìn tiền mặt dây nhôm lắp bóng đèn", ("chi", 900_000, "Dây nhôm lắp bóng đèn")),
    ("chi hai trăm nghìn đổ xăng", ("chi", 200_000, "Đổ xăng")),
    ("chi một triệu rưỡi tiền công", ("chi", 1_500_000, "Tiền công")),
    ("chi một triệu hai tiền điện", ("chi", 1_200_000, "Tiền điện")),
    ("chi hai triệu năm trăm nghìn sơn", ("chi", 2_500_000, "Sơn")),
    ("chi ba trăm năm mươi nghìn", ("chi", 350_000, "")),
    ("chi một trăm linh năm nghìn", ("chi", 105_000, "")),
    ("chi hai trăm", ("chi", 200_000, "")),  # trăm makes it a number; bare under 1000 = nghìn
    # number words that aren't an amount stay words
    ("chi 200k mua một cái bản lề", ("chi", 200_000, "Mua một cái bản lề")),
    ("thu 3 triệu bán lẻ năm nay", ("thu", 3_000_000, "Bán lẻ năm nay")),
):
    assert said(text) == want, f"{text!r} -> {said(text)}, want {want}"

# hình thức is said every time; it sets the toggle and leaves the nội dung
for text, method, desc in (
    ("Thu 25 triệu chuyển khoản Tuấn Cái Răng", "chuyen_khoan", "Tuấn Cái Răng"),
    ("chi 500k tiền mặt đổ xăng", "tien_mat", "Đổ xăng"),
    ("thu 3 triệu CK anh Hùng", "chuyen_khoan", "Anh Hùng"),
    ("chi 200 đổ xăng", "tien_mat", "Đổ xăng"),  # not said = tiền mặt, the form default
):
    v = app._parse_noi(text)
    assert (v["method"], v["description"]) == (method, desc), f"{text!r} -> {v}"

before = len(store.entries_between(DAY, DAY))
r = client.get("/ngay", params={"ngay": DAY, "noi": "Thu 25 triệu chuyển khoản Tuấn Cái Răng"})
assert r.status_code == 200
assert 'value="25.000.000"' in r.text, "spoken amount should fill the amount field, grouped"
assert 'value="thu" checked' in r.text, "spoken 'thu' should flip the toggle to Thu"
assert 'value="chuyen_khoan" checked' in r.text, "spoken hình thức should be picked"
assert 'value="Thu 25 triệu chuyển khoản Tuấn Cái Răng"' in r.text, \
    "what was heard goes in Nội dung, editable, so a mishearing can be fixed there"
r = client.get("/ngay", params={"ngay": DAY, "noi": "chi tám triệu sáu trăm lẻ năm nghìn đồng"})
assert 'value="8.605.000"' in r.text and 'value="Chi tám triệu sáu trăm lẻ năm nghìn đồng"' in r.text, \
    "a line that is only an amount still lands in Nội dung (real Deepgram output, 21/11)"
assert len(store.entries_between(DAY, DAY)) == before, "a spoken line must never save by itself"

# ---- /nghe: the page's recording -> Deepgram -> readings for /ngay?noi= ----------
assert "data-stt" not in client.get(f"/ngay?ngay={DAY}").text, "no key: the phone's recognizer"
assert client.post("/nghe", content=b"x").status_code == 404, "no key: /nghe is off"
_real_post, got = app.requests.post, {}


def _fake_deepgram(url, params=None, headers=None, data=None, timeout=None):
    got.update(url=url, params=params, ctype=headers["Content-Type"], auth=headers["Authorization"])

    class R:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": {"channels": [{"alternatives": [{"transcript": "chi hai trăm nghìn đổ xăng"}]}]}}
    return R()


app.DEEPGRAM_API_KEY, app.requests.post = "dg-key", _fake_deepgram
assert "data-stt" in client.get(f"/ngay?ngay={DAY}").text, "key set: the page records instead"
r = client.post("/nghe", content=b"\x00audio", headers={"Content-Type": "audio/mp4"})
assert r.status_code == 200 and r.json() == {"noi": ["chi hai trăm nghìn đổ xăng"]}, r.text
assert got["params"] == {"model": "nova-3", "language": "vi"} and got["ctype"] == "audio/mp4"
assert got["auth"] == "Token dg-key"
client.post("/nghe", content=b"\x00", headers={"Content-Type": "text/html"})
assert got["ctype"] == "audio/mp4", "a non-audio content type must not be passed through"
assert client.post("/nghe", content=b"").status_code == 400, "empty recording"
assert client.post("/nghe", content=b"\x00" * 5_000_001).status_code == 400, "oversized recording"
app.requests.post = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("dg down"))
assert client.post("/nghe", content=b"\x00").status_code == 502, "Deepgram down -> 502, not a crash"
saved_cookies = dict(client.cookies)
client.cookies.clear()
assert client.post("/nghe", content=b"\x00").status_code == 401, "no session, no Deepgram spend"
client.cookies.update(saved_cookies)
app.DEEPGRAM_API_KEY, app.requests.post = "", _real_post

# the phone's other readings: the first with a sure thu/chi and an amount wins
r = client.get("/ngay", params=[("ngay", DAY), ("noi", "Thi 900.000 dây nhôm"),
                                ("noi", "Chị chỉ 900.000 mua dây nhôm"), ("noi", "Thu 9 triệu")])
assert 'value="chi" checked' in r.text and 'value="900.000"' in r.text, "should take the 2nd reading"
assert 'value="Chị chỉ 900.000 mua dây nhôm"' in r.text and "Thu 9 triệu" not in r.text

# nothing sure in any reading: Thu/Chi is left for the person, never guessed
r = client.get("/ngay", params=[("ngay", DAY), ("noi", "Thi 900.000 dây nhôm lắp bóng đèn")])
assert 'value="900.000"' in r.text and "Chưa rõ Thu hay Chi" in r.text and "callout-warn" in r.text
assert 'value="chi" checked' not in r.text and 'value="thu" checked' not in r.text, \
    "an unclear thu/chi must leave both buttons off"
assert 'value="chi" checked' in client.get(f"/ngay?ngay={DAY}").text, "a typed entry still defaults to Chi"
assert "name=\"noi\"" not in r.text and len(store.entries_between(DAY, DAY)) == before

r = client.get("/ngay", params={"ngay": DAY, "noi": '<b>chi</b> 5 triệu "x"'})
assert r.status_code == 200 and "<b>chi</b>" not in r.text, "what was heard must be escaped"
assert 'id="mic"' in client.get(f"/ngay?ngay={DAY}").text, "the day view should carry the mic"

# ---- thu tiền khách: pick whose nợ it comes off; the money goes to the CRM -----
# (CRM_URL is blank in this test, so every Thu above saved straight to the sổ.)
app.CRM_URL, app.THUCHI_TOKEN = "http://crm.test", "tok"
OPEN = [
    {"target": "o1", "type": "KH", "name": "Anh Tuấn", "address": "Cái Răng", "phone_tail": "639",
     "description": "Cửa cuốn 2 bộ", "chot_date": "2026-07-01", "value_vnd": 30_000_000,
     "paid_vnd": 10_000_000, "balance_vnd": 20_000_000},
    {"target": "d3", "type": "DL", "name": "Đại lý Phát", "address": "Bình Thủy", "phone_tail": "222",
     "description": "", "chot_date": None, "value_vnd": None, "paid_vnd": None,
     "balance_vnd": 30_000_000},
    {"target": "o2", "type": "KH", "name": "Anh Tuân", "address": "Ninh Kiều", "phone_tail": "777",
     "description": "Cửa kéo", "chot_date": "2026-07-05", "value_vnd": 15_000_000,
     "paid_vnd": 0, "balance_vnd": 15_000_000},
]
app.crm_no = lambda: (OPEN, "")
sent: list = []
app.crm_tra = lambda form: (sent.append(form), "")

ranked = [r["target"] for r in app._rank_no(OPEN, "Đặt cọc anh Tuấn Cái Răng")]
assert ranked == ["o1", "o2"], f"exact Tuấn + Cái Răng first, Tuân (no dấu match) after: {ranked}"
assert [r["target"] for r in app._rank_no(OPEN, "chị Thanh")] == [], "chị alone matches no one"
assert app._rank_no(OPEN, "tiền") == [], "'tiền' is a money word, not a name"

before = len(store.entries_between(DAY, DAY))
r = client.post("/them", data={"kind": "thu", "so_tien": "20.000.000", "ngay": DAY,
                               "mo_ta": "Đặt cọc Tuấn Cái Răng", "hinh_thuc": "chuyen_khoan"},
                follow_redirects=False)
assert r.status_code == 303 and r.headers["location"].startswith("/tru-no?"), \
    f"a Thu should go to the trừ nợ picker first, went to {r.headers.get('location')}"
assert len(store.entries_between(DAY, DAY)) == before, "nothing may be written before a person is picked"
pick_url = r.headers["location"]
ref = dict(p.split("=", 1) for p in pick_url.split("?", 1)[1].split("&"))["ref"]
assert len(ref) >= 12, "the picker URL must carry its own ref, so a reload keeps it"

r = client.get(pick_url)
assert r.status_code == 200
assert "Anh Tuấn" in r.text and "Cái Răng" in r.text and "SĐT …639" in r.text
# Nội dung holding the whole spoken line still searches on the name only
whole = client.get("/tru-no", params={"ngay": DAY, "so_tien": "5000000", "ref": "ref-test-0002",
                                      "mo_ta": "Thu 5 triệu chuyển khoản Tuấn Cái Răng"}).text
assert "Khớp với “Tuấn Cái Răng”" in whole and whole.index("Cái Răng") < whole.index("Ninh Kiều")
assert r.text.index("Cái Răng") < r.text.index("Ninh Kiều"), "best match first"
assert "Đại lý Phát" not in r.text, "someone who doesn't match isn't offered"
assert 'value="coc" checked' in r.text, "'đặt cọc' said -> the cọc toggle is on"
assert "còn 0đ" in r.text, "the card shows what is left after this payment"
assert 'data-confirm="Trừ 20.000.000đ vào nợ của Anh Tuấn — Cái Răng?"' in r.text
assert client.get(pick_url).text.count(ref) >= 3, "a reload keeps the same ref"

r = client.post("/tru-no", data={"target": "o1", "loai": "coc", "so_tien": "20000000", "ngay": DAY,
                                 "hinh_thuc": "chuyen_khoan", "mo_ta": "Đặt cọc Tuấn Cái Răng",
                                 "ref": ref}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/ngay?ngay={DAY}", r.headers
assert sent[-1] == {"target": "o1", "kind": "coc", "amount_vnd": 20_000_000, "method": "Chuyển khoản",
                    "pay_date": DAY, "note": "Sổ Thu Chi · Ba Mẹ · Đặt cọc Tuấn Cái Răng",
                    "ref": ref}, sent[-1]
assert len(store.entries_between(DAY, DAY)) == before, \
    "a khách's money lives in the CRM only — a copy here would count it twice"

# the CRM unreachable / refusing -> back to the same picker, same ref, a message
for code, words in (("mang", "Chưa chắc đã ghi được"), ("het-no", "không còn bên CRM")):
    app.crm_tra = lambda form, code=code: (None, code)
    r = client.post("/tru-no", data={"target": "o1", "so_tien": "20000000", "ngay": DAY,
                                     "ref": ref}, follow_redirects=False)
    loc = r.headers["location"]
    assert loc.startswith("/tru-no?") and f"ref={ref}" in loc and f"loi={code}" in loc, loc
    assert words in client.get(loc).text, f"{code} should explain itself on the picker"

# nobody matches -> everyone who owes is listed to pick from
r = client.get("/tru-no", params={"ngay": DAY, "so_tien": "500000", "mo_ta": "Bán sắt vụn",
                                  "ref": "ref-test-0001"})
assert "Không thấy ai tên" in r.text and "Đại lý Phát" in r.text and "Anh Tuân" in r.text

# not a khách: one tap saves it as a plain Thu in this sổ
r = client.post("/them", data={"kind": "thu", "so_tien": "500000", "ngay": DAY,
                               "mo_ta": "Bán sắt vụn", "khong_tru": "1"}, follow_redirects=False)
assert r.headers["location"] == f"/ngay?ngay={DAY}"
assert store.entries_between(DAY, DAY)[0]["description"] == "Bán sắt vụn"

# Chi never goes near the CRM
r = client.post("/them", data={"kind": "chi", "so_tien": "100000", "ngay": DAY, "mo_ta": "Nước"},
                follow_redirects=False)
assert r.headers["location"] == f"/ngay?ngay={DAY}"

# bớt lẻ: an amount the CRM takes as trả đủ (du_vnd) says so on the card
app.crm_no = lambda: ([{**OPEN[2], "balance_vnd": 1_532_500, "du_vnd": [1_530_000, 1_532_000]}], "")
card = client.get("/tru-no", params={"ngay": DAY, "so_tien": "1530000", "ref": "ref-test-0003",
                                     "q": ""}).text
assert "trả đủ (bớt lẻ 2.500đ)" in card, "1.530.000đ on a 1.532.500đ đơn reads as paid in full"
card = client.get("/tru-no", params={"ngay": DAY, "so_tien": "1531000", "ref": "ref-test-0003",
                                     "q": ""}).text
assert "còn 1.500đ" in card and "bớt lẻ" not in card, "any other amount still shows what is left"

# a CRM that can't list debts still lets the money be written down
app.crm_no = lambda: ([], "Chưa lấy được danh sách còn nợ bên CRM.")
r = client.get(pick_url)
assert "Chưa lấy được danh sách" in r.text and "ghi vào sổ thường" in r.text
app.CRM_URL, app.THUCHI_TOKEN = "", ""

# ---- the real crm_thu: START_DATE gating + outage handling --------------------
# Everything above stubbed crm_thu; this exercises the real one against a fake
# requests.get so the START_DATE window and the failure path are both covered.
app.crm_thu, app.crm_no, app.crm_tra = _REAL_CRM_THU, _REAL_CRM_NO, _REAL_CRM_TRA
assert app.crm_thu("2026-07-20", "2026-07-20") == ([], ""), \
    "with no CRM configured the app should stay quiet, not error"

app.CRM_URL, app.THUCHI_TOKEN = "http://crm.test", "tok"
asked: dict = {}


class _FakeResp:
    def raise_for_status(self):
        pass

    def json(self):
        return {"thu": CRM_ROWS}


def _fake_get(url, params=None, headers=None, timeout=None):
    asked.update(params or {})
    assert headers.get("X-Thuchi-Token") == "tok", "the CRM call must carry the token"
    return _FakeResp()


app.requests.get = _fake_get

rows, err = app.crm_thu(DAY, DAY)
assert rows == CRM_ROWS and err == "", "a healthy CRM should hand back its rows"

# START_DATE is 2026-07-01: a range starting earlier gets clamped, not truncated
# server-side, so old months can't show Thu with no Chi beside it.
app.crm_thu("2026-06-01", "2026-07-20")
assert asked["tu"] == "2026-07-01", f"start should clamp to START_DATE, asked {asked['tu']}"

# a range entirely before the sổ started shouldn't even hit the CRM
asked.clear()
assert app.crm_thu("2026-05-01", "2026-06-30") == ([], "")
assert not asked, "no CRM call should be made for dates before START_DATE"


def _boom(*a, **k):
    raise RuntimeError("CRM down")


app.requests.get = _boom
rows, err = app.crm_thu(DAY, DAY)
assert rows == [] and "Chưa lấy được" in err, "a CRM outage should degrade to a message"
assert app.crm_no()[0] == [] and "Chưa lấy được" in app.crm_no()[1], "same for the debt list"


class _Resp:
    def __init__(self, code):
        self.status_code = code

    def json(self):
        return {"name": "Anh Tuấn", "balance_vnd": 0}


# crm_tra: a timeout is "maybe written" (retry with the same ref), a 404 is "owes nothing"
for code, want in ((200, ({"name": "Anh Tuấn", "balance_vnd": 0}, "")),
                   (404, (None, "het-no")), (500, (None, "crm"))):
    def _post(url, data=None, headers=None, timeout=None, code=code):
        assert url == "http://crm.test/api/no/tra" and headers["X-Thuchi-Token"] == "tok"
        return _Resp(code)
    app.requests.post = _post
    assert app.crm_tra({"ref": "x"}) == want, (code, app.crm_tra({}))
app.requests.post = _boom
assert app.crm_tra({}) == (None, "mang")

# ---- helpers ------------------------------------------------------------------
assert app._parse_vnd("12.000.000") == 12_000_000
assert app._parse_vnd("12,000,000") == 12_000_000
assert app._parse_vnd("abc") is None
assert app._valid_day("2026-07-20") and not app._valid_day("20-07-2026")
assert app._valid_month("2026-07") and not app._valid_month("2026-7")
assert app._clean_kind("thu") == "thu" and app._clean_kind("junk") == "chi"
assert app._clean_method("junk") == "tien_mat"
assert app._parse_users("A:1;B:2") == {"1": "A", "2": "B"}
assert app._parse_users("") == {}, "no USERS configured should lock everyone out, not crash"

assert store._fold_method("Tiền mặt") == "tien_mat"
assert store._fold_method("chuyển khoản") == "chuyen_khoan"
assert store._fold_method("CK") == "chuyen_khoan"
assert store._fold_method("") == "khac"
assert len(store.days_in_month("2026-02")) == 28, "Feb 2026 has 28 days"
assert len(store.days_in_month("2024-02")) == 29, "Feb 2024 is a leap year"
assert len(store.days_in_month("2026-12")) == 31, "December rollover"
assert store.days_in_month("2026-12")[-1] == "2026-12-31"

assert views.fmt_vnd(1_250_000) == "1.250.000đ"
assert views._shift_day("2026-01-01", -1) == "2025-12-31"
assert views._shift_month("2026-01", -1) == "2025-12"
assert views._shift_month("2026-12", 1) == "2027-01"

# ---- chấm công + bảng lương -----------------------------------------------------
# Numbers are two rows off the real hand-written sheet for tháng 10/2026:
#   Hồ V Nính  31 công × 320.000 = 9.920.000, ứng 3.000.000, ăn 26 ngày × 35.000 = 910.000 → còn 7.830.000
#   Ngụy V Tấn 28,5 công × 280.000 = 7.980.000,               ăn 24 ngày × 35.000 = 840.000 → còn 8.820.000
login("pw-ketoan")
for path in ("/cong", "/luong", "/luong/in", "/tho"):
    assert client.get(path).status_code == 200
client.cookies.clear()
for path in ("/cong", "/luong", "/luong/in", "/tho"):
    r = client.get(path, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login", f"{path} must need a login"
login("pw-ketoan")

assert "Chưa có thợ" in client.get("/luong?thang=2026-10").text
client.post("/tho/them", data={"ten": "  ", "luong": "300.000"})
assert store.workers() == [], "a blank name must not add a thợ"
client.post("/tho/them", data={"ten": "Hồ Văn Nính", "luong": "320.000", "an": "35.000"})
client.post("/tho/them", data={"ten": "Ngụy Văn Tấn", "luong": "280.000", "an": "35.000"})
ninh, tan = (w["id"] for w in store.workers())

# An unchấm day offers everyone 1 công; saving drops values outside the five allowed.
r = client.get("/cong?ngay=2026-11-02")
assert "chưa chấm" in r.text and f'name="c{ninh}" value="1" checked' in r.text
client.post("/cong", data={"ngay": "2026-11-02", f"c{ninh}": "0.5", f"c{tan}": "7"})
assert {k: v["cong"] for k, v in store.day_cong("2026-11-02").items()} == {ninh: 0.5}
r = client.get("/cong?ngay=2026-11-02")
assert "Đã chấm · Kế toán" in r.text
assert f'name="c{ninh}" value="0.5" checked' in r.text
assert f'name="c{tan}" value="0" checked' in r.text, "a day already chấm defaults a missing thợ to 0"
client.post("/cong", data={"ngay": "2026-11-02", f"c{ninh}": "1"})  # re-chấm overwrites
assert store.day_cong("2026-11-02")[ninh]["cong"] == 1

# Chủ nhật is chấm 1 công (paid) but eats nothing. October 2026: 4 CN + 27 ngày làm.
oct_days = store.days_in_month("2026-10")
sundays = [d for d in oct_days if views.datetime.strptime(d, "%Y-%m-%d").weekday() == 6]
weekdays = [d for d in oct_days if d not in sundays]
assert len(sundays) == 4 and len(weekdays) == 27
for d in oct_days:  # Nính every day: 31 công; every ngày làm -> 26 ngày ăn, not 27
    store.save_day_cong(d, {ninh: 1}, "test")
for d in sundays:  # Tấn: 4 CN + 23 days + one 1,5 day = 28,5 công, 24 ngày ăn
    store.save_day_cong(d, {tan: 1}, "test")
for n, d in enumerate(weekdays[:24]):
    store.save_day_cong(d, {tan: 1.5 if n == 23 else 1}, "test")

rows = {p["worker_id"]: p for p in store.payroll("2026-10")}
assert (rows[ninh]["cong"], rows[ninh]["ngay"], rows[ninh]["earned"], rows[ninh]["meals"]) == \
    (31, 26, 9_920_000, 910_000)
assert (rows[tan]["cong"], rows[tan]["ngay"], rows[tan]["earned"], rows[tan]["con"]) == \
    (28.5, 24, 7_980_000, 8_820_000)

r = client.post("/luong", data={
    "thang": "2026-10",
    f"l{ninh}": "320.000", f"a{ninh}": "35.000", f"u{ninh}": "3.000.000", f"g{ninh}": "Đã TT",
    f"l{tan}": "280.000", f"a{tan}": "35.000", f"u{tan}": "", f"g{tan}": "",
}, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/luong?thang=2026-10"
rows = {p["worker_id"]: p for p in store.payroll("2026-10")}
assert rows[ninh]["con"] == 7_830_000 and rows[ninh]["note"] == "Đã TT"
assert rows[tan]["con"] == 8_820_000

# Tiền ăn cả tháng replaces the computed number; blank puts it back.
month_form = {"thang": "2026-10",
              f"l{ninh}": "320.000", f"a{ninh}": "35.000", f"u{ninh}": "3.000.000", f"g{ninh}": "Đã TT",
              f"l{tan}": "280.000", f"a{tan}": "35.000"}
client.post("/luong", data={**month_form, f"m{tan}": "910.000"})
assert {p["worker_id"]: p for p in store.payroll("2026-10")}[tan]["con"] == 7_980_000 + 910_000
client.post("/luong", data={**month_form, f"m{tan}": ""})
assert {p["worker_id"]: p for p in store.payroll("2026-10")}[tan]["meals"] == 840_000

# Lương goes into the sổ as one Chi on the month's last day, read live from the
# bảng lương: công + tiền ăn (Tổng Cộng + ứng). Nothing before that day arrives.
_real_today = store.today_vn
store.today_vn = lambda: "2026-10-30"
assert store.payroll_chi("2026-10-01", "2026-10-31") == [], "not before the last day"
store.today_vn = lambda: "2026-11-15"
oct_luong = (9_920_000 + 910_000) + (7_980_000 + 840_000)
assert store.payroll_chi("2026-10-01", "2026-11-30") == [
    {"date": "2026-10-31", "month": "2026-10", "amount_vnd": oct_luong,
     "advance_vnd": 3_000_000, "people": 2}], "October only: November hasn't ended"
r = client.get("/ngay?ngay=2026-10-31")
assert "Trả lương thợ tháng 10/2026" in r.text and views.fmt_vnd(oct_luong) in r.text
assert "gồm 3.000.000đ đã ứng" in r.text and 'href="/luong?thang=2026-10"' in r.text
assert "Trả lương thợ" not in client.get("/ngay?ngay=2026-10-30").text
r = client.get("/thang?thang=2026-10")
assert r.text.count(views.fmt_vnd(oct_luong)) >= 2, "in the month's Chi total and on the 31/10 row"
client.post("/luong", data={**month_form, f"u{ninh}": "2.000.000"})  # ứng changes nothing here
assert store.payroll_chi("2026-10-31", "2026-10-31")[0]["amount_vnd"] == oct_luong
client.post("/luong", data={**month_form, f"l{tan}": "300.000"})  # a raise shows at once
assert store.payroll_chi("2026-10-31", "2026-10-31")[0]["amount_vnd"] == oct_luong + 28.5 * 20_000
client.post("/luong", data=month_form)
store.today_vn = _real_today

r = client.get("/luong/excel?thang=2026-10")
assert r.status_code == 200 and "bang-luong-2026-10.xlsx" in r.headers["content-disposition"]
import io
import openpyxl
xs = openpyxl.load_workbook(io.BytesIO(r.content)).active
assert xs["A2"].value == "BẢNG LƯƠNG THÁNG 10/2026"
assert [c.value for c in xs[4]] == list(views._XL_HEADS) and xs["H4"].value == "Tổng Cộng"
assert (xs["B5"].value, xs["C5"].value, xs["F5"].value, xs["G5"].value) == ("Hồ Văn Nính", 31, 3_000_000, 910_000)
assert xs["E5"].value == "=C5*D5" and xs["H5"].value == "=E5-F5+G5", "Excel must recompute tổng cộng"
assert xs["H7"].value == "=SUM(H5:H6)" and xs.print_area == "'Lương 10-2026'!$A$1:$J$7"
assert (xs.page_setup.orientation, xs.page_setup.fitToWidth, xs.page_setup.fitToHeight) == ("landscape", 1, 1)
assert '"."' in xs["H5"].number_format, "money prints 10.810.000 whatever the PC's locale"

r = client.get("/luong/in?thang=2026-10")
assert "BẢNG LƯƠNG THÁNG 10/2026" in r.text
for shown in ("Hồ Văn Nính", "28,5", "9.920.000", "3.000.000", "7.830.000", "8.820.000",
              "16.650.000", "Ký nhận"):
    assert shown in r.text, f"print sheet is missing {shown}"

# November 2026 has 5 CN, so only 25 ngày làm: coming to all of them is still 26 ngày ăn.
for d in store.days_in_month("2026-11"):
    store.save_day_cong(d, {ninh: 1}, "test")
nov = {p["worker_id"]: p for p in store.payroll("2026-11")}[ninh]
assert (nov["cong"], nov["ngay"], nov["meals"]) == (30, 26, 910_000)

# A raise carries into later unsaved months and never rewrites a saved one.
assert store.payroll("2026-11")[1]["day_wage_vnd"] == 280_000, "Nov inherits Oct's rate"
client.post("/luong", data={"thang": "2026-11", f"l{tan}": "300.000", f"a{tan}": "35.000",
                            f"l{ninh}": "320.000", f"a{ninh}": "35.000"})
assert {p["worker_id"]: p for p in store.payroll("2026-10")}[tan]["day_wage_vnd"] == 280_000
assert {p["worker_id"]: p for p in store.payroll("2027-01")}[tan]["day_wage_vnd"] == 300_000

# Đã nghỉ: gone from chấm công and from months with nothing; old months keep them.
client.post(f"/tho/{tan}", data={"ten": "Ngụy Văn Tấn", "nghi": "1"})
assert "Ngụy Văn Tấn" not in client.get("/cong?ngay=2026-12-01").text
assert "Ngụy Văn Tấn" in client.get("/cong?ngay=2026-10-01").text, "a chấm day stays editable"
assert "Ngụy Văn Tấn" in client.get("/luong?thang=2026-10").text
assert tan not in {p["worker_id"] for p in store.payroll("2027-02")}
assert views.fmt_cong(31.0) == "31" and views.fmt_cong(28.5) == "28,5"

# ---- ảnh biên nhận: a Chi from 500k needs its photo ----------------------------
login("pw-ketoan")
JPG = b"\xff\xd8\xff\xe0" + b"bien-nhan" * 40  # the server checks the first bytes only
D12 = "2026-12-05"
NOTHING_PICKED = {"anh": ("", b"", "application/octet-stream")}  # what a browser sends
r = client.post("/them", data={"kind": "chi", "so_tien": "3.200.000", "ngay": D12,
                               "mo_ta": "Mua nhôm Xingfa"}, files=NOTHING_PICKED, follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/ngay?ngay={D12}", r.headers.get("location")
nhom = store.entries_between(D12, D12)[0]
assert nhom["anh"] == 0 and store.thieu_anh(nhom)
store.add_entry("chi", 200_000, D12, "Đổ xăng", "tien_mat", "Kế toán")
store.add_entry("thu", 5_000_000, D12, "Bán phế liệu", "tien_mat", "Kế toán")
store.add_entry("chi", 900_000, "2026-11-23", "Ray dây nhôm", "tien_mat", "Kế toán")
r = client.get(f"/ngay?ngay={D12}")
assert r.text.count("Thiếu biên nhận") == 1, "only the 3,2tr Chi: not xăng 200k, not a Thu"
assert 'enctype="multipart/form-data"' in r.text and 'name="anh"' in r.text, "quick form takes a photo"
assert "Thiếu biên nhận" not in client.get("/ngay?ngay=2026-11-23").text, \
    "a row from before photos began is never flagged"
r = client.get("/thang?thang=2026-12")
assert "1 khoản chi từ 500.000đ chưa có ảnh biên nhận" in r.text and f'href="/sua/{nhom["id"]}"' in r.text

# not an image: refused, nothing kept, and the Sửa page says so
r = client.post(f"/anh/them/{nhom['id']}", files={"anh": ("x.jpg", b"<html>no", "image/jpeg")},
                follow_redirects=False)
assert r.headers["location"] == f"/sua/{nhom['id']}?loi=anh" and store.photos(nhom["id"]) == []
assert "Ảnh không đọc được" in client.get(r.headers["location"]).text

r = client.post(f"/anh/them/{nhom['id']}", files=[("anh", ("a.jpg", JPG, "image/jpeg")),
                                                  ("anh", ("b.jpg", JPG, "image/jpeg"))],
                follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == f"/sua/{nhom['id']}"
ps = store.photos(nhom["id"])
assert len(ps) == 2 and ps[0]["created_by"] == "Kế toán"
assert (store.anh_dir() / ps[0]["file"]).read_bytes() == JPG and ps[0]["file"].endswith(".jpg")
r = client.get(f"/ngay?ngay={D12}")
assert "Thiếu biên nhận" not in r.text and "2 ảnh" in r.text
assert "chưa có ảnh biên nhận" not in client.get("/thang?thang=2026-12").text
assert f'src="/anh/{ps[0]["id"]}"' in client.get(f"/sua/{nhom['id']}").text

r = client.get(f"/anh/{ps[0]['id']}")
assert r.status_code == 200 and r.content == JPG and r.headers["content-type"] == "image/jpeg"
assert client.get("/anh/999999").status_code == 404
client.cookies.clear()
r = client.get(f"/anh/{ps[0]['id']}", follow_redirects=False)
assert r.status_code == 303 and r.headers["location"] == "/login", "biên nhận carry prices: login only"
r = client.post(f"/anh/them/{nhom['id']}", files={"anh": ("c.jpg", JPG, "image/jpeg")},
                follow_redirects=False)
assert r.status_code == 303 and len(store.photos(nhom["id"])) == 2, "no upload without a login"
login("pw-ketoan")

# straight from the quick form; an unreadable photo still saves the Chi and says so
r = client.post("/them", data={"kind": "chi", "so_tien": "1.500.000", "ngay": D12, "mo_ta": "Mua sơn"},
                files={"anh": ("c.jpg", JPG, "image/jpeg")}, follow_redirects=False)
assert r.headers["location"] == f"/ngay?ngay={D12}"
assert [e["anh"] for e in store.entries_between(D12, D12) if e["description"] == "Mua sơn"] == [1]
r = client.post("/them", data={"kind": "chi", "so_tien": "2.000.000", "ngay": D12, "mo_ta": "Mua ray"},
                files={"anh": ("d.heic", b"\x00\x00\x00\x18ftypheic", "image/heic")},
                follow_redirects=False)
assert r.headers["location"] == f"/ngay?ngay={D12}&loi=anh"
assert "ảnh không đọc được" in client.get(r.headers["location"]).text
assert [e["anh"] for e in store.entries_between(D12, D12) if e["description"] == "Mua ray"] == [0]

# xoá ảnh, then xoá the row: the rows and the files go together
f0 = store.anh_dir() / ps[0]["file"]
r = client.post(f"/anh/xoa/{ps[0]['id']}", follow_redirects=False)
assert r.headers["location"] == f"/sua/{nhom['id']}" and not f0.exists()
f1 = store.anh_dir() / store.photos(nhom["id"])[0]["file"]
client.post(f"/xoa/{nhom['id']}", follow_redirects=False)
assert not f1.exists() and store.photos(nhom["id"]) == []
assert client.post("/anh/xoa/999999", follow_redirects=False).status_code == 404

# ---- health -------------------------------------------------------------------
client.cookies.clear()
r = client.get("/health")
assert r.status_code == 200 and r.json()["status"] == "ok"

print("ALL SMOKE TESTS PASSED")

"""Smoke test: số tiền as people type it (audit 05/12/2026).

The money boxes kept only the digits, so '500k' saved 500đ, '1tr5' 15đ and
'1.500.000,50' 150.000.050đ. app._parse_vnd now reads '500k' / '1tr5' / '1,5tr'
and refuses anything unclear with a 400 instead of saving a different number.
The page's vnd() (views._JS) follows the same rules on blur.

Runs against a throwaway temp SQLite DB — never touches data/htp.db. Env vars
must be set BEFORE `import app`.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_so_tien.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"

from fastapi import HTTPException
from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
assert client.post("/login", data={"password": "test-pass-123"},
                   follow_redirects=False).status_code == 303

# ---- 1. read the way people type it ------------------------------------------------
for typed, want in (("12.000.000", 12_000_000), ("12,000,000", 12_000_000), ("12000000", 12_000_000),
                    ("12 000 000", 12_000_000), ("12.000.000đ", 12_000_000), ("500000vnd", 500_000),
                    ("500k", 500_000), ("500K", 500_000), ("1tr5", 1_500_000), ("1,5tr", 1_500_000),
                    ("1.5tr", 1_500_000), ("1tr", 1_000_000), ("12tr500", 12_500_000),
                    ("2,25k", 2_250), ("0", 0), ("", None), ("  ", None)):
    assert app._parse_vnd(typed) == want, (typed, app._parse_vnd(typed), want)
print("1. 12.000.000 / 500k / 1tr5 / 1,5tr / 12.000.000đ read OK")

# ---- 2. unclear -> refused, never saved as another number ----------------------------
for typed in ("1.500.000,50", "-500.000", "12.5", "1,5", "abc", "1,5tr5", "99999999999999999999"):
    try:
        app._parse_vnd(typed)
    except HTTPException as e:
        assert e.status_code == 400, typed
    else:
        raise AssertionError(f"{typed!r} should be refused, got {app._parse_vnd(typed)}")
cid = store.create_customer("Khách Số Tiền", "0905000111", "KH")
oid = store.create_order(cid, "cua_cuon", "Cửa cuốn", 10_000_000, store.today_vn())
r = client.post(f"/don-hang/{oid}/thanh-toan", data={"amount_vnd": "1.500.000,50"},
                follow_redirects=False)
assert r.status_code == 400 and not store.order_payments_for(oid), (r.status_code, r.text)
r = client.post(f"/don-hang/{oid}/thanh-toan", data={"amount_vnd": "500k"}, follow_redirects=False)
assert r.status_code == 303, (r.status_code, r.text)
assert [p["amount_vnd"] for p in store.order_payments_for(oid)] == [500_000]
print("2. unclear amounts refused; a 500k payment saved as 500.000 OK")

print("\nALL SỐ TIỀN SMOKE TESTS PASSED")

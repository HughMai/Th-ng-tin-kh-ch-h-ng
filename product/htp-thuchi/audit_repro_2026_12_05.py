"""Audit repros for Sổ Thu Chi (AUDIT-2026-12-05.md).

Each check asserts the CORRECT behaviour, so it FAILS while the bug exists and
passes once fixed. Same setup as tests_smoke.py: env set before import, a
throwaway SQLite DB in a temp dir, CRM stubbed — never touches data/thuchi.db.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe audit_repro_2026_12_05.py
"""
import os
import sqlite3
import tempfile
from pathlib import Path

_base = Path(os.environ.get("THUCHI_AUDIT_TMP", tempfile.gettempdir()))
_base.mkdir(parents=True, exist_ok=True)
_tmp_dir = tempfile.mkdtemp(prefix="htp_thuchi_audit_", dir=_base)
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["USERS"] = "Ba Mẹ:pw-bame;Kế toán:pw-ketoan"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["START_DATE"] = "2026-07-01"
os.environ["CRM_URL"] = ""

from fastapi.testclient import TestClient

import app
import store

# raise_server_exceptions=False so a crash shows up as the 500 a phone would see
client = TestClient(app.app, raise_server_exceptions=False)


def login(password: str) -> None:
    client.cookies.clear()
    r = client.post("/login", data={"password": password}, follow_redirects=False)
    assert r.status_code == 303 and "session" in client.cookies, "login failed"


def add(day: str, so_tien: str, kind: str = "chi", mo_ta: str = "audit"):
    return client.post("/them", data={"kind": kind, "so_tien": so_tien, "ngay": day,
                                      "mo_ta": mo_ta, "hinh_thuc": "tien_mat"},
                       follow_redirects=False)


class _Resp:
    def __init__(self, status: int, payload):
        self.status_code, self._payload = status, payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)

    def json(self):
        return self._payload


results = []


def check(name):
    def deco(fn):
        try:
            fn()
            results.append((name, "PASS", ""))
        except AssertionError as e:
            results.append((name, "FAIL", str(e)))
        except Exception as e:  # a crash is a failure too
            results.append((name, "ERROR", f"{type(e).__name__}: {e}"))
        return fn
    return deco


login("pw-ketoan")


@check("F1 amount parser: shorthand/decimals/sign must not become a different number")
def _():
    # typed -> the right VND, or None (rejected with loi=so-tien). Never another number.
    want = {"500k": 500_000, "1tr5": 1_500_000, "1,5tr": 1_500_000,
            "1.500.000,50": 1_500_000, "-500.000": None}
    wrong = {s: app._parse_vnd(s) for s, w in want.items()
             if app._parse_vnd(s) not in (None, w)}
    assert not wrong, f"saved as: {wrong} (expected the right amount or a rejection)"


@check("F1b '500k' typed as a Chi through /them is not saved as 500đ")
def _():
    add("2026-07-21", "500k")
    saved = [e["amount_vnd"] for e in store.entries_between("2026-07-21", "2026-07-21")]
    assert saved in ([], [500_000]), f"typed '500k' -> book shows {saved}"


@check("F2 an absurd amount bounces with loi=so-tien instead of a 500")
def _():
    r = add("2026-07-23", "99999999999999999999")
    assert r.status_code == 303 and "loi=so-tien" in r.headers.get("location", ""), \
        f"got HTTP {r.status_code}"


@check("F3 an impossible date is not saved where no month view will count it")
def _():
    add("2026-07-32", "100.000")
    ghost = store.entries_between("2026-07-32", "2026-07-32")
    in_month = any(e["entry_date"] == "2026-07-32"
                   for e in store.entries_between("2026-07-01", "2026-07-31"))
    assert not ghost, (f"saved {ghost[0]['amount_vnd']}đ under 2026-07-32; "
                       f"counted in July month view: {in_month}")


@check("F4 removing a person from USERS ends their session")
def _():
    login("pw-ketoan")
    saved = dict(app.USERS)
    app.USERS = {"pw-bame": "Ba Mẹ"}  # kế toán removed / password rotated
    try:
        r = client.get("/ngay", follow_redirects=False)
    finally:
        app.USERS = saved
    assert r.status_code == 303, f"removed kế toán still gets HTTP {r.status_code} on /ngay"


@check("F5 CRM_URL set but THUCHI_TOKEN missing: the page must warn, not show 0 CRM thu")
def _():
    saved = (app.CRM_URL, app.THUCHI_TOKEN)
    app.CRM_URL, app.THUCHI_TOKEN = "http://htp-crm:8000", ""
    try:
        rows, err = app.crm_thu("2026-07-20", "2026-07-20")
    finally:
        app.CRM_URL, app.THUCHI_TOKEN = saved
    assert err, f"silent: rows={rows}, no warning"


@check("F5b CRM answers 200 without a 'thu' list: the page must warn, not show 0")
def _():
    saved = (app.CRM_URL, app.THUCHI_TOKEN, app.requests.get)
    app.CRM_URL, app.THUCHI_TOKEN = "http://htp-crm:8000", "t"
    app.requests.get = lambda *a, **k: _Resp(200, {"detail": "maintenance"})
    try:
        rows, err = app.crm_thu("2026-07-20", "2026-07-20")
    finally:
        app.CRM_URL, app.THUCHI_TOKEN, app.requests.get = saved
    assert err, f"silent: rows={rows}, no warning"


def _amount_anywhere(n: int) -> bool:
    """Does the number survive anywhere in the db (an audit row, a soft-deleted row)?"""
    db = sqlite3.connect(os.environ["DB_PATH"])
    try:
        for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            for row in db.execute(f"SELECT * FROM {t}"):
                if n in row or str(n) in " ".join(map(str, row)):
                    return True
    finally:
        db.close()
    return False


@check("F6 a deleted expense leaves a trace (who/when/how much)")
def _():
    login("pw-ketoan")
    add("2026-07-24", "777.777")
    eid = store.entries_between("2026-07-24", "2026-07-24")[0]["id"]
    client.post(f"/xoa/{eid}", follow_redirects=False)
    assert _amount_anywhere(777_777), "777.777đ Chi deleted: nothing in the db says it existed"


@check("F6b editing an amount keeps the old amount somewhere")
def _():
    add("2026-07-25", "888.888")
    eid = store.entries_between("2026-07-25", "2026-07-25")[0]["id"]
    client.post(f"/sua/{eid}", data={"kind": "chi", "so_tien": "88.888", "ngay": "2026-07-25",
                                     "mo_ta": "audit", "hinh_thuc": "tien_mat"},
                follow_redirects=False)
    assert store.get_entry(eid)["amount_vnd"] == 88_888, "edit did not apply"
    assert _amount_anywhere(888_888), "888.888 -> 88.888: the old amount is gone for good"


print()
for name, status, why in results:
    print(f"[{status}] {name}" + (f"\n        {why}" if why else ""))
failed = [r for r in results if r[1] != "PASS"]
print(f"\n{len(results) - len(failed)}/{len(results)} pass; {len(failed)} fail while the bugs exist")

"""Smoke test: inner pages carry "← <parent>" in the top bar; tab pages don't.

Installed on the phone the CRM has no browser Back, and Android's Back replays
every save on a page, so the only way up used to be a link at the very bottom.
This guards the top-bar link:

  - a page under a tab links up to that tab, labelled with the tab's name
  - a page under another page links up to it as "← Quay lại"
  - the tab pages themselves (Hôm nay, Khách, ...) have no back link

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_top_back.py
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

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

r = client.post("/khach/moi", data={"name": "Test Lên Trên", "phone": "0900000077",
                                     "source": "google"}, follow_redirects=False)
assert r.status_code == 303, r.status_code
cid = int(r.headers["location"].rstrip("/").split("/")[-1])

html = client.get(f"/khach/{cid}").text
assert '<a class="top-back" href="/khach">← Khách</a><span class="top-t">Test Lên Trên</span>' in html
print("1. khách detail -> ← Khách OK")

html = client.get(f"/khach/{cid}/sua").text
assert f'<a class="top-back" href="/khach/{cid}">← Quay lại</a>' in html
print("2. sửa khách -> ← Quay lại to the khách OK")

for tab in ("/", "/khach", "/bao-gia", "/don-hang", "/cong-no", "/bao-cao"):
    html = client.get(tab).text
    assert 'class="top-back"' not in html, f"{tab} is a tab: no back link"
    assert '<span class="top-t">' in html, f"{tab} lost its title"
print("3. tab pages: title, no back link OK")

print("top-back smoke: all checks passed")

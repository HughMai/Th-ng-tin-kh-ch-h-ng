"""Smoke test: staff must choose "Khách biết mình qua đâu?" — no silent default.

Before this, the intake wizard's source dropdown opened on "Giới thiệu", so any
lead nobody asked about was filed as a referral. Once Google Ads runs, that
silently credits paid leads to word of mouth. This guards the fix:

  - the wizard and the new-customer form open on a blank "— Chọn —"
  - the wizard's JS blocks step 1 and submit while the source is blank
  - the edit form still shows the stored source (no blank on edit)
  - a blank or tampered source posted anyway is stored as "khac", never crashes

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_source_required.py
"""
import os
import tempfile
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_crm_test_")
os.environ["DB_PATH"] = str(Path(_tmp_dir) / "test.db")
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["WEB_LEAD_TOKEN"] = "test-web-token"

from fastapi.testclient import TestClient

import app
import store

client = TestClient(app.app)
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"

# Wizard: blank first option, nothing pre-selected, JS guard present.
html = client.get("/khach/tiep-nhan").text
assert '<select name="source" id="c_source"><option value="">— Chọn —</option>' in html, "wizard must open blank"
assert 'Chọn "Khách biết mình qua đâu?"' in html, "wizard JS must block a blank source"

# New-customer form: blank option selected + required.
html = client.get("/khach/moi").text
assert '<select name="source" required><option value="" selected>— Chọn —</option>' in html

# A blank or tampered source still saves, as "khac".
for i, bad in enumerate(["", "hack'; drop"]):
    r = client.post("/khach/moi", data={"name": f"Test Nguồn {i}", "phone": f"090000000{i}",
                                         "source": bad}, follow_redirects=False)
    assert r.status_code == 303, r.status_code
    cid = int(r.headers["location"].rstrip("/").split("/")[-1])
    assert store.get_customer(cid)["source"] == "khac"

# A real choice is kept, and the edit form shows it with no blank option.
r = client.post("/khach/moi", data={"name": "Test Google", "phone": "0900000009",
                                     "source": "google"}, follow_redirects=False)
cid = int(r.headers["location"].rstrip("/").split("/")[-1])
assert store.get_customer(cid)["source"] == "google"
html = client.get(f"/khach/{cid}/sua").text
assert '<option value="google" selected>Google</option>' in html
assert "— Chọn —" not in html

print("source-required smoke: all checks passed")

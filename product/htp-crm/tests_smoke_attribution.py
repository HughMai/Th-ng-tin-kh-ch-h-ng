"""Smoke test: web-lead ad attribution (source + source_detail).

Before this, every website lead was written with source='khac' — so once paid
ads start, Google Ads traffic and Mom's Facebook network landed in the same
bucket and CAC per channel was unanswerable. This guards the fix:

  - attribution_from_utm maps utm tags to (coarse source, precise detail)
  - the utm tags survive the landing page -> POST -> redirect round trip
  - they also survive a validation re-render (a corrected phone number must
    not cost the attribution)
  - a repeat phone keeps its FIRST-touch attribution, so remarketing cannot
    steal credit from the campaign that actually found the customer
  - staff-entered customers are untouched — no false precision

Runs against a throwaway temp SQLite DB — never touches data/htp.db. Env vars
must be set BEFORE `import app`.

Run with: PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke_attribution.py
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

# 1. The pure mapping. Paid vs organic is the whole point of the column.
cases = [
    (("google", "cpc", ""),            ("google", "google_ads")),
    (("google", "organic", ""),        ("google", "google_organic")),
    (("Google", "CPC", ""),            ("google", "google_ads")),        # case-insensitive
    (("facebook", "paid_social", ""),  ("facebook", "facebook_ads")),
    (("fb", "cpc", ""),                ("facebook", "facebook_ads")),
    (("instagram", "", ""),            ("facebook", "facebook_organic")),
    (("zalo", "", ""),                 ("khac", "zalo")),
    (("chotot", "cpc", ""),            ("khac", "chotot_ads")),
    (("chotot", "", ""),               ("khac", "chotot")),
    (("", "", ""),                     ("khac", "website")),
]
for args, expected in cases:
    got = store.attribution_from_utm(*args)
    assert got == expected, f"attribution_from_utm{args} -> {got}, want {expected}"

# Campaign name rides along so per-campaign CAC is possible.
assert store.attribution_from_utm("google", "cpc", "sua-chua") == ("google", "google_ads:sua-chua")

# 2. GET with utm tags renders them as hidden fields for the POST to carry.
r = client.get("/yeu-cau?utm_source=google&utm_medium=cpc&utm_campaign=sua-chua")
assert r.status_code == 200
for frag in ('name="utm_source" value="google"', 'name="utm_medium" value="cpc"',
             'name="utm_campaign" value="sua-chua"'):
    assert frag in r.text, f"missing hidden field: {frag}\n"

# Untagged visit still renders the form (empty hidden fields, no crash).
r = client.get("/yeu-cau")
assert r.status_code == 200 and 'name="utm_source" value=""' in r.text

# 3. A tagged submission stores the attribution.
r = client.post("/yeu-cau", data={
    "ten": "Anh Tư Quảng Cáo", "sdt": "0939 111 222", "khu_vuc": "Ninh Kiều",
    "nhu_cau": "sua_chua", "website": "",
    "utm_source": "google", "utm_medium": "cpc", "utm_campaign": "sua-chua",
}, follow_redirects=False)
assert r.status_code == 303, r.text
c = store.find_customer_by_phone("0939111222")
assert c["source"] == "google", f"want google, got {c['source']}"
assert c["source_detail"] == "google_ads:sua-chua", f"got {c['source_detail']}"

# 4. An untagged submission is honest about what it doesn't know.
r = client.post("/yeu-cau", data={
    "ten": "Chị Năm Tự Nhiên", "sdt": "0939 333 444", "nhu_cau": "khac", "website": "",
}, follow_redirects=False)
assert r.status_code == 303
c2 = store.find_customer_by_phone("0939333444")
assert (c2["source"], c2["source_detail"]) == ("khac", "website"), \
    f"untagged lead: {c2['source']}/{c2['source_detail']}"

# 5. First touch wins — a later remarketing click must not overwrite credit.
r = client.post("/yeu-cau", data={
    "ten": "Anh Tư Quảng Cáo", "sdt": "0939111222", "nhu_cau": "cua_cuon", "website": "",
    "utm_source": "facebook", "utm_medium": "paid_social", "utm_campaign": "remarketing",
}, follow_redirects=False)
assert r.status_code == 303
c = store.find_customer_by_phone("0939111222")
assert c["source_detail"] == "google_ads:sua-chua", \
    f"first-touch attribution was overwritten: {c['source_detail']}"

# 6. Validation re-render keeps the tags, or a typo'd phone loses attribution.
r = client.post("/yeu-cau", data={
    "ten": "Anh Sáu", "sdt": "123", "nhu_cau": "khac", "website": "",
    "utm_source": "facebook", "utm_medium": "paid_social", "utm_campaign": "kiem-tra",
})
assert r.status_code == 200 and "kiểm tra lại" in r.text
for frag in ('name="utm_source" value="facebook"', 'name="utm_medium" value="paid_social"',
             'name="utm_campaign" value="kiem-tra"'):
    assert frag in r.text, f"re-render dropped attribution: {frag}"

# 7. The JSON API (hungthanhphat.vn forward) carries tags too.
r = client.post("/api/yeu-cau", headers={"X-Web-Token": "test-web-token"},
                json={"name": "Web Khách Ads", "phone": "0987 555 666",
                      "need": "Cửa cuốn", "utm_source": "google",
                      "utm_medium": "cpc", "utm_campaign": "cua-cuon-hub"})
assert r.status_code == 200, r.text
wc = store.find_customer_by_phone("0987555666")
assert (wc["source"], wc["source_detail"]) == ("google", "google_ads:cua-cuon-hub"), \
    f"API attribution: {wc['source']}/{wc['source_detail']}"

# API without tags still works — the website may not forward them yet.
r = client.post("/api/yeu-cau", headers={"X-Web-Token": "test-web-token"},
                json={"name": "Web Khách Trơn", "phone": "0987 777 888"})
assert r.status_code == 200, r.text
wc2 = store.find_customer_by_phone("0987777888")
assert (wc2["source"], wc2["source_detail"]) == ("khac", "website")

# 8. Staff-entered customers are untouched — no invented attribution.
cid = store.create_customer("Khách Đi Ngang", "0900000111", source="vang_lai")
sc = store.get_customer(cid)
assert sc["source"] == "vang_lai" and not sc["source_detail"], \
    f"manual add must not fabricate a detail: {sc['source_detail']}"

# 9. The detail shows on the customer page so it is actually readable.
r = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
assert r.status_code == 303, f"login failed: {r.status_code}"
r = client.get(f"/khach/{store.find_customer_by_phone('0939111222')['id']}")
assert r.status_code == 200 and "google_ads:sua-chua" in r.text, \
    "source_detail must be visible on the customer page"

print("OK — tests_smoke_attribution: utm mapping (paid vs organic), tags survive "
      "landing->POST and validation re-render, first-touch wins on repeat phone, "
      "JSON API attributed, manual adds untouched, detail visible on /khach")

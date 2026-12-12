"""HTP CRM perf probe: times every GET page/API on a big throwaway DB.

Never touches data/htp.db. It seeds its own DB (~2k khách, 3k báo giá, 1.5k
đơn hàng + payments, việc, leads, công nợ) with the app's own store functions,
copies it fresh for every run, and counts SQL statements and connections per
request with sqlite3 set_trace_callback.

  cd product/htp-crm
  PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/perf_probe.py              # rank all routes
  ... scripts/perf_probe.py --explain /don-hang      # statements + EXPLAIN QUERY PLAN for one route
  ... scripts/perf_probe.py --app-dir <copy>         # same dataset, other code tree (before/after)
  ... scripts/perf_probe.py --reseed                 # rebuild the dataset
"""
import argparse
import os
import random
import re
import shutil
import sqlite3
import statistics
import sys
import tempfile
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--app-dir", default=str(Path(__file__).resolve().parent.parent))
ap.add_argument("--work", default=str(Path(tempfile.gettempdir()) / "htp_crm_perf"))
ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--reseed", action="store_true")
ap.add_argument("--explain", default="", help="route path (with ids filled) to dump queries for")
ap.add_argument("--only", default="", help="substring filter on route path")
args = ap.parse_args()

APP = Path(args.app_dir).resolve()
WORK = Path(args.work).resolve()
WORK.mkdir(parents=True, exist_ok=True)
SEED_DB, RUN_DB = WORK / "seed.db", WORK / "run.db"
assert RUN_DB != (APP / "data" / "htp.db").resolve(), "refusing to touch the real DB"

os.environ.update(DB_PATH=str(RUN_DB), FAMILY_PASSWORD="perf-pass",
                  SESSION_SECRET="perf-secret", COOKIE_INSECURE="1")
for k in ("ZALO_APP_ID", "ZALO_APP_SECRET", "ZALO_WEBHOOK_TOKEN", "ZALO_OA_SECRET_KEY",
          "THUCHI_TOKEN", "FB_APP_ID", "FB_APP_SECRET", "FB_PAGE_ID", "FB_PAGE_TOKEN",
          "FB_VERIFY_TOKEN", "FB_USER_TOKEN"):
    os.environ[k] = ""  # load_dotenv never overrides: the probe makes no outbound calls
sys.path.insert(0, str(APP))
os.chdir(APP)

S = {"q": 0, "c": 0, "sql": None, "fast": False}
_real_connect = sqlite3.connect


def _trace(stmt):
    S["q"] += 1
    if S["sql"] is not None:
        S["sql"].append(stmt)


def _counting_connect(*a, **k):
    con = _real_connect(*a, **k)
    S["c"] += 1
    if S["fast"]:
        con.execute("PRAGMA synchronous=OFF")  # seeding only
    con.set_trace_callback(_trace)
    return con


sqlite3.connect = _counting_connect


def seed():
    import pricing
    import store
    for suf in ("", "-wal", "-shm"):
        Path(str(SEED_DB) + suf).unlink(missing_ok=True)
    store.configure(str(SEED_DB))
    S["fast"] = True
    rnd = random.Random(42)
    today = date.fromisoformat(store.today_vn())
    ago = lambda n: (today - timedelta(days=n)).isoformat()
    ho = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Võ", "Đặng", "Bùi", "Đỗ"]
    ten = ["Hùng", "Lan", "Tuấn", "Minh", "Phát", "Thảo", "Dũng", "Hoa", "Khoa", "Nam"]
    duong = ["Trần Phú", "Lê Lợi", "Nguyễn Huệ", "Võ Văn Kiệt", "30/4", "Mậu Thân"]
    sources = ["gioi_thieu", "facebook", "google", "khac"]
    custs, dls = [], []
    for i in range(2000):
        t = "DL" if i % 10 == 0 else "KH"
        name = (f"Đại lý {ten[i % 10]} {i}" if t == "DL"
                else f"{'Anh' if i % 2 else 'Chị'} {ho[i % 10]} {ten[(i // 10) % 10]} {i}")
        cid = store.create_customer(name, f"09{i:08d}", t, sources[i % 4],
                                    f"{i % 300} {duong[i % 6]}, Cần Thơ")
        custs.append((cid, t))
        if t == "DL":
            dls.append(cid)
    models = [("cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380"),
              ("nhom_kinh", "Nhôm Việt", "Cửa sổ 1.2ly")]
    quotes = []
    for i in range(3000):
        cid, t = custs[rnd.randrange(len(custs))] if i >= 600 else custs[i % 40]  # a few heavy khách
        qid = store.create_quote_header(cid, accessories="Motor x1, Remote x2",
                                        deposit_vnd=None, note="")
        for _ in range(rnd.randint(1, 3)):
            prod, cn, mau = models[rnd.randrange(2)]
            w, h = rnd.randint(9, 50) * 100, rnd.randint(18, 35) * 100
            price = pricing.get_price(prod, cn, mau, t)
            total = pricing.line_total(price, w, h) if price else 5_000_000
            store.add_quote_item(qid, prod, cn, mau, w, h, total, is_manual_price=False)
        quotes.append(qid)
    orders = []
    for qid in quotes[:1500]:
        oid = store.create_order_from_quote(qid)
        if not oid:
            continue
        orders.append(oid)
        r = rnd.random()
        store.set_order_install(oid, ago(rnd.randint(-20, 400)))
        store.add_order_payment(oid, "coc", rnd.randint(2, 10) * 1_000_000, ago(rnd.randint(0, 400)))
        if r < 0.7:
            store.set_order_stage(oid, "dang_lap")
            store.add_order_payment(oid, "thanh_toan", rnd.randint(5, 30) * 1_000_000,
                                    ago(rnd.randint(0, 400)))
        elif r < 0.85:
            store.set_order_stage(oid, "dang_san_xuat")
    for qid in quotes[1500:2100]:
        store.set_quote_status(qid, "lost", "giá cao")
    for i in range(1500):
        rid = store.create_reminder(custs[rnd.randrange(len(custs))][0], ago(rnd.randint(-30, 60)),
                                    f"Gọi lại khách về màu cửa #{i}")
        if i % 2 and rid:
            store.mark_reminder_done(rid)
    for i in range(300):
        store.add_web_lead(f"Khách web {i}", f"08{i:08d}", "Bình Thủy", "Cửa cuốn")
    for cid in dls:
        for _ in range(3):
            store.add_debt_entry(cid, rnd.choice(["charge", "charge", "payment"]),
                                 rnd.randint(2, 40) * 1_000_000, ago(rnd.randint(0, 200)), "hàng")
    spread_dates(SEED_DB)
    S["fast"] = False


def spread_dates(path):
    """Spread báo giá / đơn dates over a year, like real use, then fold the WAL in."""
    db = _real_connect(str(path))
    db.execute("UPDATE quotes SET sent_date = date('now', '-' || (abs(random()) % 365) || ' days'),"
               " created_at = datetime('now', '-' || (abs(random()) % 365) || ' days')")
    db.execute("UPDATE orders SET created_at = datetime('now', '-' || (abs(random()) % 365) || ' days')")
    db.commit()
    db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    db.close()


if args.reseed or not SEED_DB.exists():
    t0 = time.perf_counter()
    seed()
    print(f"seeded {SEED_DB} in {time.perf_counter() - t0:.0f}s")
for suf in ("", "-wal", "-shm"):
    Path(str(RUN_DB) + suf).unlink(missing_ok=True)
shutil.copy(SEED_DB, RUN_DB)

from fastapi.testclient import TestClient  # noqa: E402

import app  # noqa: E402  (configures store on RUN_DB, runs this tree's migrations)

client = TestClient(app.app)
assert client.post("/login", data={"password": "perf-pass"}, follow_redirects=False).status_code == 303

with _real_connect(str(RUN_DB)) as db:
    one = lambda sql: db.execute(sql).fetchone()
    sizes = {t: one(f"SELECT COUNT(*) FROM {t}")[0] for t in
             ("customers", "quotes", "quote_items", "orders", "order_items", "order_payments",
              "reminders", "debt_entries")}
    heavy_c = one("SELECT customer_id FROM quotes GROUP BY customer_id ORDER BY COUNT(*) DESC")[0]
    q_id = one("SELECT quote_id FROM quote_items GROUP BY quote_id ORDER BY COUNT(*) DESC")[0]
    qi_id = one(f"SELECT id FROM quote_items WHERE quote_id={q_id}")[0]
    o_id = one("SELECT order_id FROM order_items GROUP BY order_id ORDER BY COUNT(*) DESC")[0]
    oi_id = one(f"SELECT id FROM order_items WHERE order_id={o_id}")[0]
    v_id = one("SELECT id FROM reminders WHERE done_at IS NULL ORDER BY id")[0] if any(
        r[1] == "done_at" for r in db.execute("PRAGMA table_info(reminders)")) else 1
    oq_id = one(f"SELECT quote_id FROM orders WHERE id={o_id}")[0] or q_id

SKIP = ("/zalo", "/bot/", "/fb/", "/sw.js", "/manifest", "/health", "/login", "/api/leads/media",
        "/yeu-cau")
paths = []
for r in app.app.routes:
    p = getattr(r, "path", "")
    if "GET" not in (getattr(r, "methods", None) or ()) or p.startswith(SKIP):
        continue
    qid = oq_id if "{order_id}" in p else q_id
    paths.append(p.replace("{customer_id}", str(heavy_c)).replace("{viec_id}", str(v_id))
                 .replace("{order_id}", str(o_id)).replace("{quote_id}", str(qid))
                 .replace("{item_id}", str(oi_id if p.startswith("/don-hang") else qi_id)))
paths += ["/khach?q=nguyen", "/api/khach/tim?q=0900", "/bao-cao?che_do=thang", "/cong-no?loc=tat-ca"]
paths = [p for p in paths if args.only in p]


def hit(path):
    S["q"] = S["c"] = 0
    t0 = time.perf_counter()
    resp = client.get(path, follow_redirects=False)
    return (time.perf_counter() - t0) * 1000, resp, S["q"], S["c"]


if args.explain:
    S["sql"] = []
    ms, resp, nq, nc = hit(args.explain)
    print(f"{args.explain}: {ms:.0f} ms, {nq} stmts, {nc} connections, {len(resp.content)} B")
    norm = Counter(re.sub(r"\b\d+\b|'[^']*'", "?", s)[:160] for s in S["sql"])
    for s, n in norm.most_common(12):
        print(f"{n:5d}x  {s}")
    with _real_connect(str(RUN_DB)) as db:
        seen = set()
        for s in S["sql"]:
            k = re.sub(r"\b\d+\b|'[^']*'", "?", s)
            if not s.lstrip().upper().startswith("SELECT") or k in seen:
                continue
            seen.add(k)
            try:
                plan = [row[3] for row in db.execute("EXPLAIN QUERY PLAN " + s)]
            except sqlite3.Error as e:
                plan = [f"(n/a: {e})"]
            if any("SCAN" in p for p in plan):
                print("SCAN:", k[:140], "->", " | ".join(plan))
    sys.exit()

print("dataset:", sizes, f"| heavy khách={heavy_c} quote={q_id} order={o_id}")
rows = []
for p in paths:
    hit(p)  # warm-up
    runs = [hit(p) for _ in range(args.reps)]
    ms = statistics.median(r[0] for r in runs)
    _, resp, nq, nc = runs[-1]
    rows.append((ms, p, resp.status_code, nq, nc, len(resp.content)))
rows.sort(reverse=True)
print(f"{'ms':>8} {'stmts':>6} {'conns':>6} {'KB':>7} st  route")
for ms, p, st, nq, nc, b in rows:
    print(f"{ms:8.1f} {nq:6d} {nc:6d} {b / 1024:7.1f} {st}  {p}")

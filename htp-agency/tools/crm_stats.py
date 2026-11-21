"""Standard HTP CRM numbers for the agency. Read-only; counts only (no names, no phones).

    python htp-agency/tools/crm_stats.py                      # every report
    python htp-agency/tools/crm_stats.py stages buyers        # just these
    python htp-agency/tools/crm_stats.py --since 2026-10-24 accessories
    python htp-agency/tools/crm_stats.py --db path/to/htp.db

Reports: overview, stages, buyers, sources, quotes, after_sale, accessories, money.
--since keeps orders/quotes created on or after that date (for measuring a campaign).
Default DB: newest product/htp-crm/data/prod-snapshot-*.db (pull one with pull_snapshot.sh).
"""
import argparse
import datetime as dt
import re
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "product" / "htp-crm" / "data"
STAGES = {"cho_san_xuat": "Chờ sản xuất", "dang_san_xuat": "Đang sản xuất", "dang_lap": "Đã lắp đặt/đã giao"}
MOTOR = r"mo ?to|mô ?tơ|motor|remote|rmote|rmoc"
BATTERY = r"lưu điện|tích điện|bình"
TODAY = dt.date.today()


def M(v):
    return f"{(v or 0) / 1e6:,.1f}M"


def pct(a, b):
    return f"{a / b:.0%}" if b else "–"


def day(s):
    return dt.date.fromisoformat(s[:10]) if s else None


def buyer(o):
    """One real buyer per phone number: the CRM has several records per phone."""
    return re.sub(r"\D", "", o["phone"] or "") or f"id{o['customer_id']}"


def item_kind(i):
    """Door type of one order line; 'khac' lines are sorted by their text."""
    cn, text = (i["cong_nghe"] or "").lower(), f"{i['description'] or ''} {i['ghi_chu'] or ''}".lower()
    if i["product"] in ("cua_cuon", "cua_keo", "nhom_kinh"):
        return i["product"]
    if "cửa cuốn" in cn:
        return "cua_cuon"
    if any(x in cn for x in ("kính", "nhôm", "alu", "tôn", "tole")):
        return "nhom_kinh/alu/tôn"
    if re.search(MOTOR + "|công tắc|" + BATTERY + "|khóa|khoá|chống xô|c xô", text):
        return "phụ kiện"
    if re.search(r"vận chuyển|công|lắp|thay|sửa|tháo|ray", text):
        return "dịch vụ/sửa"
    return "unlabelled"


def overview(db, orders, items, since):
    n, vals = len(orders), sorted(o["value_vnd"] for o in orders)
    if not n:
        return print("no orders")
    tot, first, last = sum(vals), day(min(o["created_at"] for o in orders)), day(max(o["created_at"] for o in orders))
    span = (last - first).days + 1
    print(f"orders {n} · {first} → {last} ({span} days) · total {M(tot)} · per 30 days {M(tot / span * 30)}")
    print(f"avg {M(tot / n)} · median {M(statistics.median(vals))}")
    months = defaultdict(lambda: [0, 0])
    for o in orders:
        months[o["created_at"][:7]][0] += 1
        months[o["created_at"][:7]][1] += o["value_vnd"]
    print("by month: " + " · ".join(f"{m} {c} orders {M(v)}" for m, (c, v) in sorted(months.items())))
    for field, label in (("product", "by product"), ("ctype", "by KH/ĐL")):
        groups = defaultdict(list)
        for o in orders:
            groups[o[field]].append(o["value_vnd"])
        print(f"{label}: " + " · ".join(f"{k} {len(v)} orders {M(sum(v))} ({pct(sum(v), tot)})"
                                       for k, v in sorted(groups.items(), key=lambda kv: -sum(kv[1]))))
    mix = defaultdict(int)
    for i in items:
        mix[item_kind(i)] += i["thanh_tien"] or 0
    print("item mix (pre-VAT, mixed orders split by line): "
          + " · ".join(f"{k} {M(v)} ({pct(v, sum(mix.values()))})" for k, v in sorted(mix.items(), key=lambda kv: -kv[1])))
    big = [v for v in vals if v >= 50e6]
    print(f"VAT on {sum(1 for o in orders if o['apply_vat'])}/{n} · orders ≥50M: {len(big)} = {M(sum(big))} ({pct(sum(big), tot)})")


def stages(db, orders, items, since):
    c = Counter(o["stage"] for o in orders)
    print(" · ".join(f"{label} ({k}) {c[k]}" for k, label in STAGES.items()))
    print(f"CRM Đơn hàng screen (active only) shows {c['cho_san_xuat'] + c['dang_san_xuat']}; "
          f"the Đã lắp đặt view holds {c['dang_lap']}")
    print(f"install_date blank on {sum(1 for o in orders if not o['install_date'])}/{len(orders)}")
    ages = sorted((TODAY - day(o["created_at"])).days for o in orders if o["stage"] == "dang_san_xuat")
    if ages:
        print(f"đang sản xuất age (days, as of {TODAY}): median {statistics.median(ages):.0f} · >30 days {sum(a > 30 for a in ages)}")


def buyers(db, orders, items, since):
    by = defaultdict(list)
    for o in orders:
        by[buyer(o)].append(o)
    tot = sum(o["value_vnd"] for o in orders)
    rep = {k: v for k, v in by.items() if len(v) >= 2}
    gaps = [(day(b["created_at"]) - day(a["created_at"])).days
            for v in rep.values() for a, b in zip(sorted(v, key=lambda o: o["created_at"]),
                                                  sorted(v, key=lambda o: o["created_at"])[1:])]
    print(f"buyers (merged by phone) {len(by)} · repeat (2+ orders) {len(rep)} ({pct(len(rep), len(by))}) "
          f"= {pct(sum(o['value_vnd'] for v in rep.values() for o in v), tot)} of revenue")
    if gaps:
        print(f"median gap between repeat orders {statistics.median(gaps):.0f} days · "
              f"repeat by type {dict(Counter(v[0]['ctype'] for v in rep.values()))}")
    top = sorted((sum(o["value_vnd"] for o in v) for v in by.values()), reverse=True)
    print(f"top 10 buyers = {pct(sum(top[:10]), tot)} of revenue")
    phones = Counter(re.sub(r"\D", "", r["phone"] or "") for r in db.execute("SELECT phone FROM customers"))
    dup = {p: n for p, n in phones.items() if p and n > 1}
    print(f"duplicate records: {len(dup)} phones shared by {sum(dup.values())} customer records")


def sources(db, orders, items, since):
    recs = Counter(r["source"] for r in db.execute("SELECT source FROM customers"))
    val = defaultdict(int)
    for o in orders:
        val[o["source"]] += o["value_vnd"]
    print("customer records by source: " + " · ".join(f"{k} {n}" for k, n in recs.most_common()))
    print("order value by source: " + " · ".join(f"{k} {M(v)}" for k, v in sorted(val.items(), key=lambda kv: -kv[1])))
    detail = db.execute("SELECT count(*) FROM customers WHERE coalesce(source_detail,'') != ''").fetchone()[0]
    print(f"source_detail filled on {detail}/{sum(recs.values())}")
    if recs.most_common(1)[0][1] >= 0.9 * sum(recs.values()):
        print("⚠️ ≥90% of records share one source: intake default, not real data (see memory.md)")


def quotes(db, orders, items, since):
    where, args = ("WHERE q.created_at >= ?", [since]) if since else ("", [])
    qs = [dict(r) for r in db.execute(
        f"SELECT q.*, c.type AS ctype FROM quotes q JOIN customers c ON c.id = q.customer_id {where}", args)]
    print("quotes by status: " + " · ".join(f"{k} {n}" for k, n in Counter(q["status"] for q in qs).most_common()))
    lost = [q for q in qs if q["status"] == "lost"]
    print("lost reasons: " + (" · ".join(f"{k or '(blank)'} {n}" for k, n in Counter(q["lost_reason"] for q in lost).most_common()) or "none"))
    recent = [q for q in lost if (TODAY - day(q["updated_at"] or q["created_at"])).days <= 14]
    print(f"lost in the last 14 days: {len(recent)} worth {M(sum(q['value_vnd'] or 0 for q in recent))} · "
          + " · ".join(f"{t} {sum(q['ctype'] == t for q in recent)}" for t in ("KH", "DL")))
    qdate = {q["id"]: day(q["created_at"]) for q in qs}
    linked = [o for o in orders if o["quote_id"] in qdate]
    same = sum(1 for o in linked if qdate[o["quote_id"]] == day(o["created_at"]))
    print(f"order created the same day as its quote: {same}/{len(linked)} (high = quotes are logged only after closing)")


def after_sale(db, orders, items, since):
    asked = [o["review_requested_at"] for o in orders if o["review_requested_at"]]
    print(f"review asked on {len(asked)}/{len(orders)} orders · last ask {max(asked)[:10] if asked else 'never'}")
    kh = [o for o in orders if o["ctype"] == "KH" and not o["review_requested_at"]]
    inst = [o for o in kh if o["stage"] == "dang_lap"]
    print(f"KH never asked: {len(kh)} orders / {len({buyer(o) for o in kh})} buyers · "
          f"of those marked installed (dang_lap): {len(inst)} orders / {len({buyer(o) for o in inst})} buyers")
    print(f"check-ins done {sum(1 for o in orders if o['checkin_done_at'])} · "
          f"warranty-expiry notices {sum(1 for o in orders if o['expiry_notified_at'])} · "
          f"service calls {db.execute('SELECT count(*) FROM service_calls').fetchone()[0]} · "
          f"warranty months {dict(Counter(o['warranty_months'] for o in orders))}")


def accessories(db, orders, items, since):
    otype = {o["id"]: o["ctype"] for o in orders}
    cuon, motor, battery = set(), set(), set()
    for i in items:
        text = f"{i['description'] or ''} {i['ghi_chu'] or ''}".lower()
        if i["product"] == "cua_cuon" or "cửa cuốn" in (i["cong_nghe"] or "").lower():
            cuon.add(i["order_id"])
        if re.search(MOTOR, text):
            motor.add(i["order_id"])
        if re.search(BATTERY, text):
            battery.add(i["order_id"])
    gap = (cuon & motor) - battery
    print(f"cửa cuốn orders {len(cuon)} · motorized {len(cuon & motor)} · with battery {len(cuon & battery)} · "
          f"motorized, no battery {len(gap)} (KH {sum(otype[o] == 'KH' for o in gap)}, ĐL {sum(otype[o] == 'DL' for o in gap)})")
    print("(keyword match on item text; motor bundled into a door line without the word is missed)")


def money(db, orders, items, since):
    paid = defaultdict(int)
    for r in db.execute("SELECT order_id, amount_vnd FROM order_payments"):
        paid[r["order_id"]] += r["amount_vnd"]
    for t in ("KH", "DL"):
        v = [o for o in orders if o["ctype"] == t]
        full = sum(paid[o["id"]] >= o["value_vnd"] for o in v)
        none = sum(paid[o["id"]] == 0 for o in v)
        owed = sum(max(o["value_vnd"] - paid[o["id"]], 0) for o in v)
        print(f"{t}: {len(v)} orders · fully paid {full} · partial {len(v) - full - none} · nothing recorded {none} · open {M(owed)}")
    d = dict(db.execute("SELECT entry_type, sum(amount_vnd) FROM debt_entries GROUP BY entry_type").fetchall())
    print(f"công nợ (all time): charged {M(d.get('charge'))} · paid {M(d.get('payment'))} · "
          f"outstanding {M((d.get('charge') or 0) - (d.get('payment') or 0))}")


REPORTS = {f.__name__: f for f in (overview, stages, buyers, sources, quotes, after_sale, accessories, money)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reports", nargs="*", help="report names (default: all)")
    ap.add_argument("--db", type=Path)
    ap.add_argument("--since", help="YYYY-MM-DD")
    a = ap.parse_args()
    unknown = [r for r in a.reports if r not in REPORTS and r != "all"]
    if unknown:
        sys.exit(f"unknown report(s) {unknown}; choose from {list(REPORTS)}")
    snaps = sorted(DATA.glob("prod-snapshot-*.db"))
    path = a.db or (snaps[-1] if snaps else DATA / "htp.db")
    db = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    where, args = ("WHERE o.created_at >= ?", [a.since]) if a.since else ("", [])
    orders = [dict(r) for r in db.execute(
        "SELECT o.*, c.type AS ctype, c.phone AS phone, c.source AS source "
        f"FROM orders o JOIN customers c ON c.id = o.customer_id {where}", args)]
    ids = {o["id"] for o in orders}
    items = [dict(r) for r in db.execute("SELECT * FROM order_items") if r["order_id"] in ids]
    n_cust = db.execute("SELECT count(*) FROM customers").fetchone()[0]
    print(f"DB {path.name} · {n_cust} customer records · today {TODAY}"
          + (f" · orders since {a.since}" if a.since else "")
          + (" · ⚠️ DEMO DATA: pull a snapshot first" if path.name == "htp.db" else ""))
    for name in (a.reports if a.reports and "all" not in a.reports else REPORTS):
        print(f"\n== {name}")
        REPORTS[name](db, orders, items, a.since)


if __name__ == "__main__":
    main()

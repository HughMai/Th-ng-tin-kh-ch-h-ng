"""Monday scorecard: last week's numbers against the 4 weeks before it.

Pulls rows read-only from the VPS (the CRM and Thu Chi databases opened with mode=ro, the
Google Ads script's daily payloads, Meta's Graph API with the token the 07:05 report already
uses) and prints a Markdown scorecard. Changes nothing anywhere.

    python agents/scorecard/scorecard.py                    # the last full Mon-Sun week
    python agents/scorecard/scorecard.py --week 2026-11-30  # the week holding that day

Money is before VAT and rounding (orders.value_vnd, Google's cost); Meta's is what Meta bills.
Exit 0, or 2 when the VPS can't be reached.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone

SSH = ["ssh", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "hermes", "python3", "-"]
UTC_TO_VN = timedelta(hours=7)  # CRM created_at is SQLite datetime('now'), which is UTC
OPEN_QUOTES = ("sent", "chasing")
FUNNEL = ("facebook", "google", "gioi_thieu")

REMOTE = r'''
import glob, json, re, sqlite3, sys
from pathlib import Path
since, until = sys.argv[1], sys.argv[2]
ro = lambda path: sqlite3.connect("file:%s?mode=ro" % path, uri=True)
crm, tc = ro("/opt/htp-crm/data/htp.db"), ro("/opt/htp-thuchi/data/thuchi.db")
q = lambda db, sql: [list(r) for r in db.execute(sql)]
out = {
    "customers": q(crm, "SELECT id, type, source, created_at, CASE WHEN type = 'DL' THEN name END FROM customers"),
    "orders": q(crm, "SELECT customer_id, value_vnd, created_at FROM orders"),
    "quotes": q(crm, "SELECT value_vnd, status, created_at FROM quotes"),
    "payments": q(crm, "SELECT amount_vnd, pay_date FROM order_payments"),
    "debt": q(crm, "SELECT entry_type, amount_vnd, entry_date FROM debt_entries"),
    "thuchi": q(tc, "SELECT kind, amount_vnd, entry_date FROM entries"),
    "google": {},
    "meta": {},
}
for f in glob.glob("/opt/ads-review/done/*.json"):
    p = json.load(open(f, encoding="utf-8"))
    if isinstance(p.get("spend"), dict):
        out["google"][p["date"]] = p["spend"]
try:
    sys.path.insert(0, "/opt/ads-review")
    import meta_daily
    env = dict(re.findall(r'(?m)^\s*([A-Z_]+)\s*=\s*"?([^"\r\n]*)"?\s*$', Path("/opt/ads-review/meta.env").read_text(encoding="utf-8")))
    tok = env["FB_USER_TOKEN"]
    for a in meta_daily.graph("me/adaccounts", tok, fields="name", limit=50):
        for r in meta_daily.graph(a["id"] + "/insights", tok, level="account", fields="spend", time_increment=1,
                                  limit=500, time_range=json.dumps({"since": since, "until": until})):
            out["meta"][r["date_start"]] = out["meta"].get(r["date_start"], 0) + float(r["spend"])
except Exception as e:
    out["meta_error"] = str(e)[:200]
print(json.dumps(out, ensure_ascii=False))
'''


def vn_day(s):
    """A CRM timestamp (UTC 'YYYY-MM-DD HH:MM:SS') or a typed date ('YYYY-MM-DD') as the Vietnam date."""
    return date.fromisoformat(s) if len(s) == 10 else (datetime.fromisoformat(s) + UTC_TO_VN).date()


def weeks_back(monday, n=5):
    """[(start, end)] for the week starting `monday`, then the n-1 weeks before it."""
    return [(monday - timedelta(days=7 * k), monday - timedelta(days=7 * k - 6)) for k in range(n)]


def compute(data, weeks):
    """One dict of numbers per week, in the order given (newest first)."""
    cust = {c[0]: c for c in data["customers"]}  # id -> [id, type, source, created_at, dealer name or None]
    out = []
    for start, end in weeks:
        def inw(s):
            return bool(s) and start <= vn_day(s) <= end
        orders = [o for o in data["orders"] if inw(o[2])]
        dl = [o for o in orders if o[0] in cust and cust[o[0]][1] == "DL"]
        quotes = [x for x in data["quotes"] if inw(x[2])]
        # The Ads script runs 20:00-21:00 and reports that day, so Sunday's payload covers Mon-Sun. It sends none on
        # a day with no open search terms; then the newest earlier one in the week stands in, labelled with its date.
        g = max((d for d in data["google"] if start.isoformat() <= d <= end.isoformat()), default=None)
        out.append({
            "start": start, "end": end,
            "orders": (len(orders), sum(o[1] or 0 for o in orders)),
            "dealer_orders": (len(dl), sum(o[1] or 0 for o in dl)),
            "dealers": sorted({cust[o[0]][4] for o in dl if cust[o[0]][4]}),
            "new_quotes": (len(quotes), sum(x[0] or 0 for x in quotes)),
            "new_customers": Counter(c[2] or "?" for c in data["customers"] if inw(c[3])),
            "collected_khach": sum(a or 0 for a, d in data["payments"] if inw(d)),
            "collected_dl": sum(a or 0 for t, a, d in data["debt"] if t == "payment" and inw(d)),
            "thu_other": sum(a or 0 for k, a, d in data["thuchi"] if k == "thu" and inw(d)),
            "chi": sum(a or 0 for k, a, d in data["thuchi"] if k == "chi" and inw(d)),
            "cong_no": sum((a or 0) * (1 if t == "charge" else -1) for t, a, d in data["debt"] if d and vn_day(d) <= end),
            "meta": None if "meta_error" in data else sum(v for d, v in data["meta"].items() if inw(d)),
            "google": data["google"][g]["d7"] if g else None,
            "google_to": g,
        })
    return out


def funnel(data, last4):
    """[(source, spend or None, new customers, of those ordered)] over the 4 newest weeks."""
    start, end = last4[-1]["start"], last4[0]["end"]
    ordered = {o[0] for o in data["orders"]}
    rows = []
    for src in FUNNEL:
        new = [c for c in data["customers"] if c[2] == src and c[3] and start <= vn_day(c[3]) <= end]
        key = {"facebook": "meta", "google": "google"}.get(src)
        spends = [w[key] for w in last4] if key else [None]
        rows.append((src, None if None in spends else sum(spends), len(new), sum(c[0] in ordered for c in new)))
    return rows


def m(v):
    """Money the way the session log writes it: 850k, 12.3M."""
    if v is None:
        return "n/a"
    if not v:
        return "0"
    return f"{v / 1e3:,.0f}k" if abs(v) < 1e6 else f"{v / 1e6:,.1f}M"


def arrow(now, avg):
    if not avg:
        return " ▲" if now else ""
    return " ▲" if now > avg * 1.1 else " ▼" if now < avg * 0.9 else ""


def render(data, weeks):
    w = compute(data, weeks)
    cur, prev = w[0], w[1:]

    def avg(f):
        vals = [f(x) for x in prev]
        return None if None in vals else sum(vals) / len(vals)

    def count_money(key):
        n, v = cur[key]
        av = avg(lambda x: x[key][1])
        return f"{n} · {m(v)}{arrow(v, av)}", f"{avg(lambda x: x[key][0]):.1f} · {m(av)}"

    def money(f):
        v, av = f(cur), avg(f)
        return f"{m(v)}{'' if v is None or av is None else arrow(v, av)}", m(av)

    collected = lambda x: x["collected_khach"] + x["collected_dl"]
    got, got_avg = money(collected)
    g_cell, g_avg = money(lambda x: x["google"])
    if cur["google_to"] and cur["google_to"] != cur["end"].isoformat():
        g_cell += f" (7 days to {date.fromisoformat(cur['google_to']).strftime('%d/%m')})"
    nc = cur["new_customers"]
    debt_move = cur["cong_no"] - w[1]["cong_no"]
    rows = [
        ("Orders", *count_money("orders")),
        ("of which đại lý", *count_money("dealer_orders")),
        ("New quotes", *count_money("new_quotes")),
        ("New customers", f"{sum(nc.values())}" + (": " + ", ".join(f"{k} {v}" for k, v in nc.most_common()) if nc else ""),
         f"{avg(lambda x: sum(x['new_customers'].values())):.1f}"),
        ("Collected", f"{got} (khách {m(cur['collected_khach'])}, đại lý {m(cur['collected_dl'])}"
         + (f", thu khác {m(cur['thu_other'])}" if cur["thu_other"] else "") + ")", got_avg),
        ("Chi in Thu Chi", *money(lambda x: x["chi"])),
        ("Facebook ad spend", *money(lambda x: x["meta"])),
        ("Google ad spend", g_cell, g_avg),
        ("Công nợ đại lý, end of week", f"{m(cur['cong_no'])} ({'+' if debt_move >= 0 else '-'}{m(abs(debt_move))} charged minus paid in the week)", ""),
    ]
    open_q = [x for x in data["quotes"] if x[1] in OPEN_QUOTES]
    d = lambda x: x.strftime("%d/%m")
    lines = [f"# Monday scorecard: {d(cur['start'])} to {d(cur['end'])}", "",
             "| | Last week | Avg of the 4 weeks before |", "|---|---|---|",
             *(f"| {a} | {b} | {c} |" for a, b, c in rows), "",
             f"- Dealers who ordered: {', '.join(cur['dealers']) or 'none'}",
             f"- Open quotes now: {len(open_q)} · {m(sum(x[0] or 0 for x in open_q))}", "",
             f"## Where customers came from, last 4 weeks ({d(w[3]['start'])} to {d(cur['end'])})", "",
             "| Source | Spend | New customers in the CRM | Of those, ordered | Spend per ordered customer |",
             "|---|---|---|---|---|"]
    for src, spend, new, won in funnel(data, w[:4]):
        cost = "–" if src == "gioi_thieu" else m(spend) if spend is None else m(spend / won) if won else "no order yet"
        lines.append(f"| {src} | {'–' if src == 'gioi_thieu' else m(spend)} | {new} | {won} | {cost} |")
    if "meta_error" in data:
        lines.append(f"\nMeta failed: {data['meta_error']}")
    if cur["google"] is None:
        lines.append("\nGoogle spend is n/a: no Ads script report with spend is dated in this week. Reports carry it once"
                     " `htp/ads/agent/daily-review.js` (09/12) is pasted into Google Ads.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--week", type=date.fromisoformat, help="any day of the week to report (default: the last full week)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    day = args.week or (datetime.now(timezone.utc) + UTC_TO_VN).date() - timedelta(days=7)
    weeks = weeks_back(day - timedelta(days=day.weekday()))
    try:
        # bytes, not text=True: on Windows text stdin turns \n into \r\n
        p = subprocess.run(SSH + [weeks[-1][0].isoformat(), weeks[0][1].isoformat()],
                           input=REMOTE.encode(), capture_output=True, timeout=180)
        data = json.loads(p.stdout) if p.returncode == 0 else None
        why = p.stderr.decode("utf-8", "replace").strip()[-300:]
    except (subprocess.TimeoutExpired, ValueError) as e:
        data, why = None, str(e)
    if data is None:
        print(f"# Monday scorecard\n\nVPS unreachable: {why or 'no output'}")
        return 2
    print(render(data, weeks))
    return 0


if __name__ == "__main__":
    sys.exit(main())

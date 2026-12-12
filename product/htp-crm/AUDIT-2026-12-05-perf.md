# HTP CRM: performance audit, 2026-12-05

Every GET page and API was timed with FastAPI TestClient against a seeded throwaway DB
on the Windows laptop, not the VPS. Product code was not changed. Fixes were measured
on a copy of the code in a scratch dir. The time box was 15 minutes, so only the
index fix was measured. The N+1 and payload fixes below are proposals, not measured.

**Caveat:** run-to-run noise on this laptop is about ±30%. Routes the indexes cannot
affect still moved by that much between runs. Trust the statement, connection and KB
columns more than small ms differences. The VPS CPU is slower, so expect higher ms there.

## Slowest routes (median of 3, after 1 warm-up)

| # | Route | ms | Stmts / conns per request | HTML | Cause | Minimal fix | After (indexes only) |
|---|---|---|---|---|---|---|---|
| 1 | `/don-hang` | **803** | **632 / 316** | 1.5 MB | N+1: `with_dl_share()` calls `doc_paid()` once per đại lý đơn in the sổ nợ (155 đơn here, run for both the active and completed lists). Each call opens its own connection and runs 2 queries, and `doc_paid`'s query scans `debt_entries` because `order_id` has no index | Work out the ĐL paid amounts once per request (one grouped query over `debt_entries` for the named order ids, or memoize `doc_paid` per customer inside `with_dl_share`), plus `CREATE INDEX idx_debt_order ON debt_entries(order_id)` | 630 ms (index only; the 316 connections remain) |
| 2 | `/` (Hôm nay) | **489** | 42 / 21 | **3.4 MB** | Payload: the board renders every open việc, báo giá to chase and install, with no cap. Also 7× `SELECT COUNT(*) … FROM order_items WHERE order_id = ?`, one per install card | Cap each column at about 30 cards plus a "xem thêm" link. Batch the item counts into one `GROUP BY order_id` | 324 (noise; payload unchanged) |
| 3 | `/bao-gia` | 280 | 6 / 3 | **3.9 MB** | Renders all 3,000 báo giá, open and archived, in one page | Render open quotes only and put the archive behind a link with `LIMIT 100` | 239 |
| 4 | `/bao-gia/{id}/xuat` (xlsx) | 277 | 6 / 3 | 112 KB | CPU, not SQL: openpyxl workbook plus PNG door drawings (`doc_draw`) | Nothing needed for an on-demand export | 143 (noise) |
| 5 | `/cong-no` | 189 | 6 / 3 | 1.9 MB | Lists every khách in the ledger | Default to "còn nợ" rows only, or paginate | 213 |
| 6 | `/khach` | 183 | 9 / 3 | 2.2 MB | The whole sổ khách (2,300 rows) on every load | First 100 rows plus search. `/api/khach/tim` already answers in 44 ms | 142 |
| 7 | `/bao-gia/nhieu-hang-muc` | 154 | 2 / 1 | 476 KB | The customer picker embeds all 2,300 khách | Use the existing `/api/khach/tim` typeahead | 85 |
| 8 | `/khach/{id}/hoa-don` | 116 | 28 / 14 | 240 KB | N+1: `order_items_for()` once per picked đơn (app.py:2073), plus drawings | One `WHERE order_id IN (…)` query | 75 |
| 9 | `/bao-gia/moi` | 102 | 2 / 1 | 454 KB | Same embedded customer picker | Same as #7 | 78 |
| 10 | `/don-hang/{id}/bien-nhan` | 87 | 10 / 5 | 91 KB | SVG drawing per cửa | Fine as is | n/a |
| — | `/khach/{id}` (heavy khách, 18 báo giá) | 59 | **53 / 26** | 43 KB | N+1: `quote_items_for()` once per báo giá (app.py:982). `quotes`, `orders` and `reminders` lookups by `customer_id` do a full table scan (no index) | One `SELECT * FROM quote_items WHERE quote_id IN (…)` query, plus indexes on `quotes(customer_id)`, `orders(customer_id)` and `reminders(customer_id, done_at)` | 52 |

Everything else answered in under 45 ms: đơn detail 19 ms, báo giá editor 11 ms,
hợp đồng docx 13 ms, báo cáo 11–23 ms, search 44 ms.

## Fix that applies everywhere

`store._connect()` opens a new connection for every store call and runs
`PRAGMA journal_mode=WAL` on each one. That pragma is half of all statements: 316 of
632 on `/don-hang`, 21 of 42 on `/`. WAL mode is stored in the DB file, so setting it
once in `configure()` is enough. Dropping it from `_connect()` and folding the N+1
loops above into single queries removes most of the per-request overhead.

## Index patch that was measured

This was added to `configure()` in the scratch copy, after `idx_touches_customer`. It
is all `IF NOT EXISTS`, so it is safe on the live DB:

```python
db.execute("CREATE INDEX IF NOT EXISTS idx_quotes_customer ON quotes(customer_id)")
db.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)")
db.execute("CREATE INDEX IF NOT EXISTS idx_orders_quote ON orders(quote_id)")
db.execute("CREATE INDEX IF NOT EXISTS idx_reminders_customer ON reminders(customer_id, done_at)")
db.execute("CREATE INDEX IF NOT EXISTS idx_debt_order ON debt_entries(order_id)")
```

## Dataset

The dataset was seeded by `scripts/perf_probe.py` through the app's own store
functions: `create_customer`, `create_quote_header`, `add_quote_item`,
`create_order_from_quote`, `add_order_payment`, `create_reminder`, `add_web_lead` and
`add_debt_entry`. Báo giá and đơn dates are spread over the past year.

| Table | Rows |
|---|---|
| customers (2,000 + 300 web leads; 10% ĐL) | 2,300 |
| quotes / quote_items | 3,000 / 5,905 |
| orders (all chốt from báo giá; 70% đã lắp) / order_items | 1,500 / 5,944 |
| order_payments | 2,580 |
| reminders (việc; half done) | 1,800 |
| debt_entries | 755 |

## How to rerun

```bash
cd product/htp-crm
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/perf_probe.py                   # rank all routes
MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe scripts/perf_probe.py --explain /don-hang
.venv/Scripts/python.exe scripts/perf_probe.py --app-dir <patched copy> --work <other dir>   # before/after
.venv/Scripts/python.exe scripts/perf_probe.py --reseed                                  # rebuild the dataset
```

- The first run seeds about 5 minutes of data into `%TEMP%/htp_crm_perf/seed.db`.
  Later runs copy it to `run.db`, so `data/htp.db` is never touched. Zalo and FB env
  vars are blanked, so the probe makes no outbound calls.
- `--explain` prints the repeated statements and every SELECT whose plan contains a
  SCAN. In Git Bash, set `MSYS_NO_PATHCONV=1`, or `/don-hang` gets rewritten into a
  Windows path.
- Known gap: the final `spread_dates()` step was fixed after this run. It now commits
  before the WAL checkpoint, and the old version failed with "database table is
  locked". The fixed seed has not been rerun end to end. The numbers above come from
  the same data with the dates spread by a one-off fix-up.

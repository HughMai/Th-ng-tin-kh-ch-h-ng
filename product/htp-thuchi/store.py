"""SQLite store for Sổ Thu Chi (Hưng Thành Phát — sổ thu chi hằng ngày).

Mirrors product/htp-crm/store.py: a module-global ``_db_path`` set by
``configure()``, a ``_connect()`` contextmanager (WAL + Row factory), and
``CREATE TABLE IF NOT EXISTS`` schema.

ONE table: entries. Tiền khách trả (cọc, thanh toán, công nợ đại lý) is NOT
stored here — it's read live from the CRM over /api/thu at render time, so a
correction made in the CRM shows up immediately and can never drift.

Dates are local Vietnam dates as TEXT 'YYYY-MM-DD' (see ``today_vn()``).
Money is INTEGER VND. Never use SQLite date('now') for day logic (UTC).
"""
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator
from zoneinfo import ZoneInfo

_db_path = "data/thuchi.db"

_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

# Hình thức thanh toán — same three buckets the CRM's daily_report splits on.
METHODS = ("tien_mat", "chuyen_khoan", "khac")
METHOD_LABELS = {"tien_mat": "Tiền mặt", "chuyen_khoan": "Chuyển khoản", "khac": "Khác"}


def today_vn() -> str:
    """Today's date in Vietnam as 'YYYY-MM-DD' (every day view keys off this)."""
    return datetime.now(_TZ).strftime("%Y-%m-%d")


def now_vn() -> str:
    """Timestamp in Vietnam for created_at/updated_at stamps."""
    return datetime.now(_TZ).strftime("%Y-%m-%d %H:%M:%S")


def configure(db_path: str) -> None:
    """Set the database file location and create the schema if it's missing."""
    global _db_path
    _db_path = db_path
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with _connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS entries (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                kind         TEXT NOT NULL CHECK (kind IN ('thu','chi')),
                amount_vnd   INTEGER NOT NULL CHECK (amount_vnd > 0),
                entry_date   TEXT NOT NULL,
                description  TEXT NOT NULL DEFAULT '',
                method       TEXT NOT NULL DEFAULT 'tien_mat'
                             CHECK (method IN ('tien_mat','chuyen_khoan','khac')),
                created_by   TEXT NOT NULL DEFAULT '',
                created_at   TEXT NOT NULL DEFAULT '',
                updated_by   TEXT NOT NULL DEFAULT '',
                updated_at   TEXT NOT NULL DEFAULT ''
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_entries_date ON entries (entry_date)")
        # Chấm công + bảng lương. A thợ is never deleted (old months point at
        # them); left_work only hides them from new chấm công.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS workers (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT NOT NULL,
                day_wage_vnd  INTEGER NOT NULL DEFAULT 0 CHECK (day_wage_vnd >= 0),
                meal_vnd      INTEGER NOT NULL DEFAULT 0 CHECK (meal_vnd >= 0),
                left_work     INTEGER NOT NULL DEFAULT 0,
                created_by    TEXT NOT NULL DEFAULT '',
                created_at    TEXT NOT NULL DEFAULT ''
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                worker_id   INTEGER NOT NULL REFERENCES workers(id),
                work_date   TEXT NOT NULL,
                cong        REAL NOT NULL CHECK (cong >= 0 AND cong <= 3),
                updated_by  TEXT NOT NULL DEFAULT '',
                updated_at  TEXT NOT NULL DEFAULT '',
                PRIMARY KEY (worker_id, work_date)
            )
            """
        )
        # One row per thợ per month, written when the bảng lương is saved. The
        # rates are a snapshot so a later raise never rewrites a paid month.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS payroll (
                month         TEXT NOT NULL,
                worker_id     INTEGER NOT NULL REFERENCES workers(id),
                day_wage_vnd  INTEGER NOT NULL CHECK (day_wage_vnd >= 0),
                meal_vnd      INTEGER NOT NULL CHECK (meal_vnd >= 0),
                advance_vnd   INTEGER NOT NULL DEFAULT 0 CHECK (advance_vnd >= 0),
                note          TEXT NOT NULL DEFAULT '',
                updated_by    TEXT NOT NULL DEFAULT '',
                updated_at    TEXT NOT NULL DEFAULT '',
                PRIMARY KEY (month, worker_id)
            )
            """
        )
        # Tiền ăn typed for the whole month (NULL = tính theo ngày). Added after
        # payroll went live, so older databases get the column here.
        if "meals_override_vnd" not in {r["name"] for r in db.execute("PRAGMA table_info(payroll)")}:
            db.execute("ALTER TABLE payroll ADD COLUMN meals_override_vnd INTEGER")
        # Ảnh biên nhận: the picture is a file in anh_dir(), one row per file here.
        # Files, not BLOBs, so the nightly snapshot stays small enough for Telegram.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS photos (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_id    INTEGER NOT NULL REFERENCES entries(id),
                file        TEXT NOT NULL,
                created_by  TEXT NOT NULL DEFAULT '',
                created_at  TEXT NOT NULL DEFAULT ''
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_photos_entry ON photos (entry_id)")


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(_db_path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    try:
        yield db
        db.commit()
    finally:
        db.close()


# ---------------------------------------------------------------- ghi sổ

def add_entry(kind: str, amount_vnd: int, entry_date: str, description: str,
              method: str, who: str) -> int:
    """Ghi một dòng thu hoặc chi. ``who`` is the logged-in person's name — every
    row carries who wrote it so a number that looks wrong two months later has
    someone to ask."""
    stamp = now_vn()
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO entries (kind, amount_vnd, entry_date, description, method, "
            "created_by, created_at, updated_by, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, '', '')",
            (kind, int(amount_vnd), entry_date, description.strip(), method, who, stamp),
        )
        return cur.lastrowid


def get_entry(entry_id: int) -> dict:
    with _connect() as db:
        r = db.execute("SELECT * FROM entries WHERE id = ?", (entry_id,)).fetchone()
    return dict(r) if r else {}


def update_entry(entry_id: int, kind: str, amount_vnd: int, entry_date: str,
                 description: str, method: str, who: str) -> None:
    """Sửa một dòng đã ghi. created_by stays; updated_by/updated_at record who
    touched it last (the family fixes its own typos, but the book still says who)."""
    with _connect() as db:
        db.execute(
            "UPDATE entries SET kind = ?, amount_vnd = ?, entry_date = ?, description = ?, "
            "method = ?, updated_by = ?, updated_at = ? WHERE id = ?",
            (kind, int(amount_vnd), entry_date, description.strip(), method,
             who, now_vn(), entry_id),
        )


def delete_entry(entry_id: int) -> None:
    """Xoá a row, and its ảnh biên nhận with it."""
    gone = photos(entry_id)
    with _connect() as db:
        db.execute("DELETE FROM photos WHERE entry_id = ?", (entry_id,))
        db.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    for p in gone:
        (anh_dir() / p["file"]).unlink(missing_ok=True)


# ---------------------------------------------------------------- ảnh biên nhận

# A Chi from ANH_TU_VND up says "thiếu biên nhận" until it has a photo. 500k, not
# 1tr: the sổ already holds a 900k ray nhôm purchase. Rows dated before
# ANH_TU_NGAY are left alone, since photos didn't exist yet.
ANH_TU_VND = 500_000
ANH_TU_NGAY = "2026-12-01"


def thieu_anh(e: dict) -> bool:
    """``e`` comes from entries_between, which counts its photos into ``anh``."""
    return (e["kind"] == "chi" and e["amount_vnd"] >= ANH_TU_VND
            and e["entry_date"] >= ANH_TU_NGAY and not e.get("anh"))


def anh_dir() -> Path:
    """Photos sit beside the database: data/anh/ (host /opt/htp-thuchi/data/anh)."""
    return Path(_db_path).parent / "anh"


def add_photo(entry_id: int, data: bytes, ext: str, who: str) -> int:
    """Keep one checked image (app._anh_ext) for a row. The name is ours, never
    the upload's, so nothing a phone sends can pick the path."""
    name = f"{entry_id}-{secrets.token_hex(8)}.{ext}"
    anh_dir().mkdir(parents=True, exist_ok=True)
    (anh_dir() / name).write_bytes(data)
    with _connect() as db:
        return db.execute(
            "INSERT INTO photos (entry_id, file, created_by, created_at) VALUES (?, ?, ?, ?)",
            (entry_id, name, who, now_vn()),
        ).lastrowid


def photos(entry_id: int) -> list:
    with _connect() as db:
        return [dict(r) for r in db.execute(
            "SELECT * FROM photos WHERE entry_id = ? ORDER BY id", (entry_id,))]


def get_photo(photo_id: int) -> dict:
    with _connect() as db:
        r = db.execute("SELECT * FROM photos WHERE id = ?", (photo_id,)).fetchone()
    return dict(r) if r else {}


def delete_photo(photo_id: int) -> None:
    p = get_photo(photo_id)
    with _connect() as db:
        db.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
    if p:
        (anh_dir() / p["file"]).unlink(missing_ok=True)


# ---------------------------------------------------------------- xem sổ

def entries_between(start: str, end: str) -> list:
    """Manual entries in a VN date range, inclusive. Newest first within a day
    so a fresh entry lands at the top of the list the person just typed into.
    ``anh`` is how many ảnh biên nhận the row has."""
    with _connect() as db:
        rows = db.execute(
            "SELECT e.*, (SELECT COUNT(*) FROM photos p WHERE p.entry_id = e.id) AS anh "
            "FROM entries e WHERE e.entry_date BETWEEN ? AND ? "
            "ORDER BY e.entry_date DESC, e.id DESC", (start, end),
        ).fetchall()
    return [dict(r) for r in rows]


def totals(entries: list, crm_thu: list, luong: list = ()) -> dict:
    """Thu / Chi / Còn lại for a set of rows. ``crm_thu`` are the CRM money-in
    rows (already date-filtered by the caller) — they always count as Thu;
    ``luong`` (``payroll_chi``) always counts as Chi."""
    thu = sum(e["amount_vnd"] for e in entries if e["kind"] == "thu")
    thu += sum(int(p["amount_vnd"]) for p in crm_thu)
    chi = sum(e["amount_vnd"] for e in entries if e["kind"] == "chi")
    chi += sum(p["amount_vnd"] for p in luong)
    return {"thu": thu, "chi": chi, "con_lai": thu - chi}


def by_method(entries: list, crm_thu: list) -> list:
    """Thu split by hình thức (tiền mặt / chuyển khoản / khác) — the number the
    family reconciles against cash in the drawer at end of day. Mirrors the CRM's
    thu_theo_hinh_thuc. CRM methods are free text, so anything unrecognised
    (including blank) folds into Khác."""
    tally: dict = {}
    for e in entries:
        if e["kind"] != "thu":
            continue
        tally[e["method"]] = tally.get(e["method"], 0) + e["amount_vnd"]
    for p in crm_thu:
        m = _fold_method(p.get("method"))
        tally[m] = tally.get(m, 0) + int(p["amount_vnd"])
    return [{"method": m, "label": METHOD_LABELS[m], "total": t}
            for m, t in sorted(tally.items(), key=lambda kv: kv[1], reverse=True)]


def _fold_method(raw) -> str:
    """CRM `method` is a free-text column typed by hand. Map the shapes the family
    actually enters onto our three buckets; everything else is Khác."""
    s = (raw or "").strip().lower()
    if not s:
        return "khac"
    if "mat" in s or "mặt" in s or s in ("tm", "cash"):
        return "tien_mat"
    if "chuyen" in s or "chuyển" in s or "khoan" in s or "khoản" in s or s in ("ck", "bank"):
        return "chuyen_khoan"
    return "khac"


def days_in_month(month: str) -> list:
    """Every 'YYYY-MM-DD' in a 'YYYY-MM', oldest first."""
    year, mon = int(month[:4]), int(month[5:7])
    nxt_y, nxt_m = (year + 1, 1) if mon == 12 else (year, mon + 1)
    first = datetime(year, mon, 1)
    total = (datetime(nxt_y, nxt_m, 1) - first).days
    return [first.replace(day=d).strftime("%Y-%m-%d") for d in range(1, total + 1)]


def month_rows(month: str, entries: list, crm_thu: list, luong: list = ()) -> list:
    """One row per day of the month: thu, chi, còn lại. Days with no movement are
    kept so the month reads like a calendar, not a filtered list."""
    per_day: dict = {}
    for e in entries:
        d = per_day.setdefault(e["entry_date"], {"thu": 0, "chi": 0})
        d[e["kind"]] += e["amount_vnd"]
    for p in crm_thu:
        d = per_day.setdefault(p["date"], {"thu": 0, "chi": 0})
        d["thu"] += int(p["amount_vnd"])
    for p in luong:
        per_day.setdefault(p["date"], {"thu": 0, "chi": 0})["chi"] += p["amount_vnd"]
    rows = []
    for day in days_in_month(month):
        d = per_day.get(day, {"thu": 0, "chi": 0})
        rows.append({"day": day, "thu": d["thu"], "chi": d["chi"],
                     "con_lai": d["thu"] - d["chi"]})
    return rows


# ---------------------------------------------------------------- chấm công

def add_worker(name: str, day_wage_vnd: int, meal_vnd: int, who: str) -> int:
    """Thêm thợ. The two rates are where the first bảng lương starts; after that
    they're changed on the bảng lương itself (see ``payroll``)."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO workers (name, day_wage_vnd, meal_vnd, created_by, created_at) "
            "VALUES (?, ?, ?, ?, ?)", (name.strip(), int(day_wage_vnd), int(meal_vnd), who, now_vn()),
        )
        return cur.lastrowid


def update_worker(worker_id: int, name: str, left_work: bool) -> None:
    with _connect() as db:
        db.execute("UPDATE workers SET name = ?, left_work = ? WHERE id = ?",
                   (name.strip(), 1 if left_work else 0, worker_id))


def workers() -> list:
    """Every thợ, in the order they were added — that order is the TT on paper."""
    with _connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM workers ORDER BY id")]


def day_cong(day: str) -> dict:
    """{worker_id: row} for one day. A day with no rows hasn't been chấm yet."""
    with _connect() as db:
        rows = db.execute("SELECT * FROM attendance WHERE work_date = ?", (day,)).fetchall()
    return {r["worker_id"]: dict(r) for r in rows}


def save_day_cong(day: str, cong_by_worker: dict, who: str) -> None:
    stamp = now_vn()
    with _connect() as db:
        db.executemany(
            "INSERT INTO attendance (worker_id, work_date, cong, updated_by, updated_at) "
            "VALUES (?, ?, ?, ?, ?) ON CONFLICT (worker_id, work_date) DO UPDATE SET "
            "cong = excluded.cong, updated_by = excluded.updated_by, updated_at = excluded.updated_at",
            [(wid, day, float(c), who, stamp) for wid, c in cong_by_worker.items()],
        )


# ---------------------------------------------------------------- bảng lương

# A month is 4 tuần with 4 ngày nghỉ, so a thợ who comes every working day
# gets 26 ngày tiền ăn whatever the calendar says (25 in a 5-Sunday month, 27 in
# a 4-Sunday one). Anyone short of that gets the days they actually came.
FULL_MEAL_DAYS = 26


def payroll(month: str) -> list:
    """Bảng lương: one row per thợ still working or with anything this month.

    Còn lại = công × lương/ngày − ứng + tiền ăn, which is how the paper sheet adds
    up. Chủ nhật is chấm as a paid công but eats nothing, so ngày ăn counts only
    Mon–Sat days with công (a ½ day counts); every one of them -> FULL_MEAL_DAYS.
    A tiền ăn typed for the month replaces all that. Rates come from this month's
    saved row, else the thợ's latest earlier month (so a raise carries forward
    until changed), else what was typed when the thợ was added."""
    days = days_in_month(month)
    work_days = sum(1 for d in days if datetime.strptime(d, "%Y-%m-%d").weekday() != 6)
    with _connect() as db:
        ws = db.execute("SELECT * FROM workers ORDER BY id").fetchall()
        cong = {r["worker_id"]: r for r in db.execute(
            "SELECT worker_id, SUM(cong) AS cong, "
            "SUM(cong > 0 AND strftime('%w', work_date) <> '0') AS ngay FROM attendance "
            "WHERE work_date BETWEEN ? AND ? GROUP BY worker_id", (days[0], days[-1]))}
        saved = {r["worker_id"]: r for r in db.execute(
            "SELECT * FROM payroll WHERE month = ?", (month,))}
        earlier = {r["worker_id"]: r for r in db.execute(
            "SELECT p.* FROM payroll p JOIN (SELECT worker_id, MAX(month) AS m FROM payroll "
            "WHERE month < ? GROUP BY worker_id) x ON p.worker_id = x.worker_id AND p.month = x.m",
            (month,))}
    rows = []
    for w in ws:
        c, s = cong.get(w["id"]), saved.get(w["id"])
        if w["left_work"] and not c and not s:
            continue
        rate = s or earlier.get(w["id"]) or w
        total_cong = c["cong"] if c else 0.0
        ngay = c["ngay"] if c else 0
        meal_days = FULL_MEAL_DAYS if ngay >= work_days else min(ngay, FULL_MEAL_DAYS)
        override = s["meals_override_vnd"] if s else None
        earned = round(total_cong * rate["day_wage_vnd"])
        meals = override if override is not None else meal_days * rate["meal_vnd"]
        advance = s["advance_vnd"] if s else 0
        rows.append({
            "worker_id": w["id"], "name": w["name"], "cong": total_cong, "ngay": meal_days,
            "day_wage_vnd": rate["day_wage_vnd"], "meal_vnd": rate["meal_vnd"],
            "earned": earned, "advance_vnd": advance, "meals": meals,
            "meals_auto": meal_days * rate["meal_vnd"], "meals_override": override,
            "con": earned - advance + meals, "note": s["note"] if s else "",
        })
    return rows


def save_payroll(month: str, rows: dict, who: str) -> None:
    """rows: {worker_id: (day_wage_vnd, meal_vnd, advance_vnd, note, meals_override_vnd|None)}."""
    stamp = now_vn()
    with _connect() as db:
        db.executemany(
            "INSERT INTO payroll (month, worker_id, day_wage_vnd, meal_vnd, advance_vnd, note, "
            "meals_override_vnd, updated_by, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (month, worker_id) DO UPDATE SET day_wage_vnd = excluded.day_wage_vnd, "
            "meal_vnd = excluded.meal_vnd, advance_vnd = excluded.advance_vnd, note = excluded.note, "
            "meals_override_vnd = excluded.meals_override_vnd, "
            "updated_by = excluded.updated_by, updated_at = excluded.updated_at",
            [(month, wid, int(wage), int(meal), int(adv), note.strip(), override, who, stamp)
             for wid, (wage, meal, adv, note, override) in rows.items()],
        )


def payroll_chi(start: str, end: str) -> list:
    """Lương thợ as one Chi on the last day of each month in [start, end], once
    that day has come. Read from the bảng lương on every render and never copied
    into ``entries`` (same reason as the CRM rows): a fix on the bảng lương shows
    in the sổ on the next refresh, and the two books can't disagree.

    The amount is the month's whole lương, công + tiền ăn: the Tổng Cộng paid at
    the end plus the ứng handed out during the month. Ứng lives only on the bảng
    lương, so it must not also be typed into the sổ."""
    today, out, month = today_vn(), [], start[:7]
    while month <= end[:7]:
        last = days_in_month(month)[-1]
        if start <= last <= min(end, today):
            rows = payroll(month)
            amount = sum(r["earned"] + r["meals"] for r in rows)
            if amount > 0:
                out.append({"date": last, "month": month, "amount_vnd": amount,
                            "advance_vnd": sum(r["advance_vnd"] for r in rows),
                            "people": sum(1 for r in rows if r["earned"] or r["meals"])})
        y, m = int(month[:4]), int(month[5:7])
        month = f"{y + m // 12:04d}-{m % 12 + 1:02d}"
    return out

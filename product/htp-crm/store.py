"""SQLite store for the HTP CRM (Hưng Thành Phát — cửa cuốn / cửa kéo / nhôm kính).

Mirrors product/qr-menu/store.py: a module-global ``_db_path`` set by
``configure()``, a ``_connect()`` contextmanager (WAL + Row factory), and
``CREATE TABLE IF NOT EXISTS`` schema. Single-tenant, family-run.

Six tables: customers, quotes, orders, service_calls, reminders, debt_entries.
All follow-up logic ("chase this quote today", "warranty expiring") is computed
at READ time from dates — no cron, no background jobs.

Dates are local Vietnam dates as TEXT 'YYYY-MM-DD' (see ``today_vn()``).
Money is INTEGER VND. Never use SQLite date('now') for due-date logic (UTC).
"""
import json
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional
from zoneinfo import ZoneInfo

import pricing

_db_path = "data/htp.db"

# ---- follow-up rules (edit here; deliberately not a config UI) --------------
CHASE_FIRST_DAYS = 2    # quote sent, never contacted -> chase after N days
CHASE_SECOND_DAYS = 5   # quote >= N days old -> stronger template ("Lần 2")
RECONTACT_DAYS = 3      # after "Đã nhắn" -> hide for N days, then re-surface
CHECKIN_MONTHS = 6      # post-install courtesy check-in
EXPIRY_WARN_DAYS = 30   # warranty-expiring nudge window
DEBT_OVERDUE_DAYS = 30  # dealer with no payment for N days -> "cần thu"
REVIEW_ASK_DAYS = 14    # ask KH for a Google review within N days of install
KH_DEBT_DAYS = 7        # KH order installed N days ago, still unpaid -> "còn nợ"

_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def today_vn() -> str:
    """Today's date in Vietnam as 'YYYY-MM-DD' (all due-date math keys off this)."""
    return datetime.now(_TZ).strftime("%Y-%m-%d")


def strip_diacritics(s: str) -> str:
    """Lowercase + fold Vietnamese diacritics so 'hung' matches 'Hùng'."""
    s = (s or "").lower().replace("đ", "d")
    nfd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


def normalize_phone(s: str) -> str:
    """Digits only ('090 123-4567' -> '0901234567')."""
    return "".join(c for c in (s or "") if c.isdigit())


def bao_gia_so(quote_id: int, date: str = "") -> str:
    """Human-facing báo giá number 'BG-2026-0042' — derived from the row id +
    its year, not stored. Not a gapless legal sequence; just a stable reference
    the customer can quote back. Year from sent_date (fallback: today VN)."""
    year = (date or "")[:4]
    if not (len(year) == 4 and year.isdigit()):
        year = today_vn()[:4]
    return f"BG-{year}-{int(quote_id):04d}"


def next_hop_dong_so(nam: str) -> int:
    """The số hợp đồng to suggest for ``nam`` — last used + 1, starting at 1.
    Unlike bao_gia_so this is a real counter, because a contract number is
    referenced in a signed document and two contracts must never share one."""
    with _connect() as db:
        row = db.execute("SELECT last_so FROM hop_dong_seq WHERE nam = ?", (nam,)).fetchone()
    return (row["last_so"] if row else 0) + 1


def bump_hop_dong_so(nam: str, so) -> None:
    """Record that ``so`` has been used, so the next export suggests the one
    after it. Never moves the counter backwards — re-exporting contract 3 after
    5 exists must not hand out 4 again. A non-numeric số (e.g. '12A') is a
    deliberate out-of-band number and leaves the sequence alone."""
    try:
        n = int(str(so).strip())
    except (TypeError, ValueError):
        return
    with _connect() as db:
        db.execute(
            "INSERT INTO hop_dong_seq (nam, last_so) VALUES (?, ?) "
            "ON CONFLICT(nam) DO UPDATE SET last_so = MAX(last_so, excluded.last_so)",
            (nam, n),
        )


def configure(db_path: str) -> None:
    """Set the database file location and create the schema if it's missing."""
    global _db_path
    _db_path = db_path
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with _connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL,
                name_search TEXT NOT NULL,
                phone       TEXT NOT NULL DEFAULT '',
                zalo_phone  TEXT,
                type        TEXT NOT NULL DEFAULT 'KH' CHECK (type IN ('KH','DL')),
                source      TEXT NOT NULL DEFAULT 'khac'
                            CHECK (source IN ('gioi_thieu','facebook','google','vang_lai','khac')),
                address     TEXT,
                note        TEXT,
                created_at  TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_customers_search ON customers(name_search)")
        _migrate_customers_columns(db)
        db.execute("CREATE INDEX IF NOT EXISTS idx_customers_fb_psid ON customers(fb_psid)")
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS quotes (
                id                INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id       INTEGER NOT NULL REFERENCES customers(id),
                product           TEXT NOT NULL CHECK (product IN ('nhom_kinh','cua_cuon','cua_keo','khac')),
                description       TEXT,
                value_vnd         INTEGER,
                sent_date         TEXT NOT NULL,
                status            TEXT NOT NULL DEFAULT 'sent'
                                  CHECK (status IN ('sent','chasing','won','lost')),
                lost_reason       TEXT,
                last_contact_date TEXT,
                order_id          INTEGER REFERENCES orders(id),
                created_at        TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at        TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_quotes_status ON quotes(status, sent_date)")
        _migrate_quotes_columns(db)
        # Multi-item quotes: one báo giá can hold several door-unit line items
        # (matching the original calculator's multi-unit-per-visit model).
        # product's CHECK is fresh here (no legacy quotes.product data to fight),
        # so it can include 'xingfa' from day one; quotes.product stays limited
        # to its original values and maps to 'khac' for mixed/xingfa-only quotes
        # (see recompute_quote_derived_fields).
        # cong_nghe/mau are reused generically per product type — they map to
        # differently-labeled fields per door type (see pricing.DOOR_CONFIG):
        #   cua_cuon/nhom_kinh: cong_nghe = "Công nghệ"/"Phân loại", mau = "Chọn loại/mẫu"
        #   cua_keo: cong_nghe = "Loại" (Có lá/Không lá), mau = "Chọn mẫu" (6zem/8zem/...)
        #   xingfa: cong_nghe is NULL (no first-level select), mau = "Chọn mẫu"
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS quote_items (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                quote_id        INTEGER NOT NULL REFERENCES quotes(id),
                product         TEXT NOT NULL CHECK (product IN ('nhom_kinh','cua_cuon','cua_keo','xingfa','khac')),
                cong_nghe       TEXT,
                mau             TEXT,
                ngang_mm        INTEGER NOT NULL,
                cao_mm          INTEGER NOT NULL,
                mau_sac         TEXT,
                ghi_chu         TEXT,
                so_luong        INTEGER NOT NULL DEFAULT 1,
                phu_kien        TEXT,
                thanh_tien      INTEGER NOT NULL,
                is_manual_price INTEGER NOT NULL DEFAULT 0,
                sort_order      INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_quote_items_quote ON quote_items(quote_id)")
        _migrate_quote_items_columns(db)
        _migrate_quote_items_product_check(db)
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id                 INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id        INTEGER NOT NULL REFERENCES customers(id),
                quote_id           INTEGER REFERENCES quotes(id),
                product            TEXT NOT NULL CHECK (product IN ('nhom_kinh','cua_cuon','cua_keo','khac')),
                description        TEXT,
                value_vnd          INTEGER,
                install_date       TEXT,
                warranty_months    INTEGER NOT NULL DEFAULT 24,
                checkin_done_at    TEXT,
                expiry_notified_at TEXT,
                review_requested_at TEXT,
                created_at         TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at         TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_orders_install ON orders(install_date)")
        _migrate_orders_columns(db)
        # Invoice line items ("hạng mục hóa đơn"): per-order billing rows so a won
        # job keeps its per-door detail (kích thước, màu, giá) instead of collapsing
        # into a lump orders.value_vnd. Snapshot-copied from quote_items on chốt
        # (see snapshot_order_items_from_quote); once items exist, SUM(thanh_tien)
        # is the source of truth for orders.value_vnd (recompute_order_value).
        # ngang_mm/cao_mm are nullable and product allows 'khac' because phụ kiện
        # and generic/lump lines are also invoice rows here, unlike quote_items.
        # parent_id ties a phụ kiện row to its cửa (NULL for a cửa or a line that
        # belongs to no cửa); it shares the cửa's sort_order, so every
        # ORDER BY sort_order, id list reads it right under the cửa.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS order_items (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id        INTEGER NOT NULL REFERENCES orders(id),
                product         TEXT NOT NULL DEFAULT 'khac'
                                CHECK (product IN ('nhom_kinh','cua_cuon','cua_keo','xingfa','khac')),
                cong_nghe       TEXT,
                mau             TEXT,
                ngang_mm        INTEGER,
                cao_mm          INTEGER,
                mau_sac         TEXT,
                ghi_chu         TEXT,
                description     TEXT,
                so_luong        INTEGER NOT NULL DEFAULT 1,
                don_gia         INTEGER,
                thanh_tien      INTEGER NOT NULL,
                is_manual_price INTEGER NOT NULL DEFAULT 0,
                sort_order      INTEGER NOT NULL DEFAULT 0,
                parent_id       INTEGER REFERENCES order_items(id),
                created_at      TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id)")
        _migrate_order_items_columns(db)
        # Payments against an order (cọc + thanh toán). Balance is derived at
        # READ time (orders.value_vnd - SUM(amount_vnd)) — same no-cron pattern
        # as debt_entries. This covers KH (retail) jobs; dealers (ĐL) keep using
        # the running-credit debt_entries ledger instead.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS order_payments (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id    INTEGER NOT NULL REFERENCES orders(id),
                kind        TEXT NOT NULL DEFAULT 'thanh_toan'
                            CHECK (kind IN ('coc','thanh_toan')),
                amount_vnd  INTEGER NOT NULL CHECK (amount_vnd > 0),
                pay_date    TEXT NOT NULL,
                method      TEXT,
                note        TEXT,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_order_payments_order ON order_payments(order_id)")
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS service_calls (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id   INTEGER NOT NULL REFERENCES orders(id),
                call_date  TEXT NOT NULL,
                issue      TEXT NOT NULL,
                resolution TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                due_date    TEXT NOT NULL,
                note        TEXT NOT NULL,
                done_at     TEXT,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        _migrate_reminders_columns(db)
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS debt_entries (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                entry_type  TEXT NOT NULL CHECK (entry_type IN ('charge','payment')),
                amount_vnd  INTEGER NOT NULL CHECK (amount_vnd > 0),
                entry_date  TEXT NOT NULL,
                note        TEXT,
                order_id    INTEGER REFERENCES orders(id),
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_debt_customer ON debt_entries(customer_id, entry_date)"
        )
        _migrate_debt_entries_columns(db)
        _migrate_payment_refs(db)
        # Raw Zalo OA webhook events (follows, inbound messages). Kept even after
        # a customer is linked — it's the audit trail for figuring out who's who.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS zalo_events (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                zalo_user_id  TEXT NOT NULL,
                event_name    TEXT NOT NULL,
                text          TEXT,
                received_at   TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_zalo_events_user ON zalo_events(zalo_user_id)")
        # Số hợp đồng, one sequence per year ("Số 5 /2026"). Only a suggestion —
        # the export form lets the number be overridden, and bump_hop_dong_so
        # never moves the counter backwards, so a one-off out-of-band number
        # can't reset the series.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS hop_dong_seq (
                nam     TEXT PRIMARY KEY,
                last_so INTEGER NOT NULL
            )
            """
        )
        # Care/interaction log ("chăm sóc") — append-only, never edited. Proves
        # follow-up volume happened (Hormozi: "volume negates luck") instead of
        # letting quotes.last_contact_date silently overwrite the history.
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS touches (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                quote_id    INTEGER REFERENCES quotes(id),
                order_id    INTEGER REFERENCES orders(id),
                kind        TEXT NOT NULL CHECK (kind IN
                            ('goi','zalo','zalo_api','trang_thai','ghi_chu','nhac_xong','bao_tri','danh_gia')),
                detail      TEXT,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_touches_customer ON touches(customer_id, created_at)")
        # The numbered list last sent to the Zalo group lived here until 05/12, when
        # "xong <N>" moved to the đơn's own id (app._XONG_RE): nothing reads it now.
        db.execute("DROP TABLE IF EXISTS bot_digest_items")
        db.execute("DROP TABLE IF EXISTS bot_digest")
        # Backfill khách-chính stage for rows that predate the split: anyone with
        # an order or a won quote is a converted customer. Idempotent + safe to
        # run every startup — it only promotes lead -> customer, never demotes.
        db.execute(
            "UPDATE customers SET stage='customer' WHERE stage='lead' AND ("
            "id IN (SELECT customer_id FROM quotes WHERE status='won') "
            "OR id IN (SELECT customer_id FROM orders))"
        )
        # Lead SLA events timeline & photo storage
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS lead_events (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id      INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
                event_type       TEXT NOT NULL,
                actor            TEXT NOT NULL,
                summary          TEXT,
                media_local_path TEXT,
                media_mime       TEXT,
                payload_json     TEXT,
                created_at       TEXT NOT NULL
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_lead_events_customer ON lead_events(customer_id, created_at DESC)")
        # Quote drafts & calibration against Ba's actual charged prices
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS quote_drafts (
                id                     INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id            INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
                source_event_id        INTEGER REFERENCES lead_events(id),
                intent_key             TEXT NOT NULL,
                product_type           TEXT,
                extracted_specs_json   TEXT NOT NULL,
                pricing_engine_version TEXT NOT NULL,
                table_subtotal_vnd     INTEGER,
                table_vat_vnd          INTEGER,
                table_total_vnd        INTEGER,
                ups_addon_vnd          INTEGER DEFAULT 0,
                range_low_vnd          INTEGER,
                range_high_vnd         INTEGER,
                draft_text             TEXT NOT NULL,
                status                 TEXT NOT NULL DEFAULT 'draft',
                edited_before_send     INTEGER,
                actual_quoted_vnd      INTEGER,
                price_delta_vnd        INTEGER,
                price_delta_pct        REAL,
                discount_reason        TEXT,
                ba_notes               TEXT,
                created_at             TEXT NOT NULL,
                sent_at                TEXT
            )
            """
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_quote_drafts_calibration ON quote_drafts(product_type, status, sent_at DESC)")
    # Outside configure()'s transaction — the snapshot helpers open their own
    # connections and would deadlock against an uncommitted write lock.
    _backfill_order_items()
    _backfill_order_deposits()
    _lam_tron_tay_goc()  # before the recompute, which re-prices every đơn through tong_tien
    _recompute_order_values_with_vat()


init_db = configure


def _lam_tron_tay_goc() -> None:
    """'tay:<difference>' (03/12) becomes 'tay:<tổng>@<gốc>' (05/12): the tổng each báo
    giá / đơn shows now, tied to the total it shows it for, so a later hạng mục change
    stops carrying the difference onto other lines (pricing.tong_tien). A difference
    that wasn't applying (half the tổng or more) is dropped. Converted rows carry the
    '@', so this is idempotent, safe to run every startup (same contract as the backfills)."""
    with _connect() as db:
        for table, cong_sql in (
            ("quotes", "SELECT COALESCE(value_vnd, 0) FROM quotes WHERE id = ?"),
            ("orders", "SELECT COALESCE(SUM(thanh_tien), 0) FROM order_items WHERE order_id = ?"),
        ):
            for r in db.execute(f"SELECT id, apply_vat, lam_tron FROM {table} "
                                "WHERE lam_tron LIKE 'tay:%' AND lam_tron NOT LIKE '%@%'").fetchall():
                goc = pricing.tong_tien(db.execute(cong_sql, (r["id"],)).fetchone()[0],
                                        bool(r["apply_vat"]))[2]
                lech = r["lam_tron"][4:]
                lech = int(lech) if lech.removeprefix("-").isdecimal() else 0
                db.execute(f"UPDATE {table} SET lam_tron = ? WHERE id = ?",
                           (f"tay:{goc + lech}@{goc}" if lech and abs(lech) * 2 < goc else None,
                            r["id"]))


def _backfill_order_deposits() -> None:
    """Seed a 'coc' payment from the linked quote's đặt cọc for orders that
    predate order_payments, so historical KH jobs don't show a false full
    balance in "Khách lẻ còn nợ". Only touches orders with zero payments —
    idempotent, safe to run every startup (same contract as the item backfill)."""
    with _connect() as db:
        rows = db.execute(
            "SELECT o.id, q.deposit_vnd FROM orders o JOIN quotes q ON q.id = o.quote_id "
            "WHERE q.deposit_vnd IS NOT NULL AND q.deposit_vnd > 0 "
            "AND o.id NOT IN (SELECT order_id FROM order_payments)"
        ).fetchall()
        pending = [dict(r) for r in rows]
    for o in pending:
        add_order_payment(o["id"], "coc", o["deposit_vnd"], note="Cọc từ báo giá (cũ)")


def _backfill_order_items() -> None:
    """Backfill invoice lines for orders that predate order_items: snapshot from
    the linked quote when there is one, else one generic line from the lump
    value_vnd. Idempotent — only touches orders with zero items, safe to run
    every startup (same contract as the stage backfill above)."""
    with _connect() as db:
        rows = db.execute(
            "SELECT id, quote_id, description, value_vnd FROM orders "
            "WHERE id NOT IN (SELECT order_id FROM order_items)"
        ).fetchall()
        pending = [dict(r) for r in rows]
    for o in pending:
        if o["quote_id"]:
            snapshot_order_items_from_quote(o["id"], o["quote_id"])
        elif o["value_vnd"]:
            add_order_item(o["id"], description=o["description"] or "Đơn hàng",
                           thanh_tien=o["value_vnd"], sync_so_no=False)


def _recompute_order_values_with_vat() -> None:
    """Re-derive every order's value_vnd from its (pre-VAT) invoice lines so orders
    created before value_vnd became VAT-inclusive pick up the tax. Idempotent —
    recompute_order_value reads the line items and re-applies the rate each run
    (honouring orders.apply_vat), so this is safe to run on every startup (same
    contract as the backfills)."""
    with _connect() as db:
        ids = [r["order_id"] for r in
               db.execute("SELECT DISTINCT order_id FROM order_items").fetchall()]
    for oid in ids:
        recompute_order_value(oid)


def _migrate_customers_columns(db: sqlite3.Connection) -> None:
    """Additive columns for Zalo OA API linking + folded address search."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(customers)")}
    for col, coltype in (
        ("zalo_user_id", "TEXT"),        # Zalo's opaque per-OA user id, from a webhook event
        ("zalo_linked_at", "TEXT"),      # when staff confirmed the link
        ("zalo_last_inbound_at", "TEXT"),  # last time this customer messaged the OA — gates send window
        ("address_search", "TEXT"),      # folded address so search matches "tran phu" -> "Trần Phú"
        ("stage", "TEXT NOT NULL DEFAULT 'lead'"),  # lead (xin báo giá) -> customer (khách chính, on chốt)
        ("email", "TEXT"),               # completes the contact profile (name/phone/email/address)
        ("source_detail", "TEXT"),       # machine attribution for web leads (utm) — see attribution_from_utm
        ("lead_owner", "TEXT DEFAULT 'shop_owner'"),
        ("lead_status", "TEXT DEFAULT 'new'"),
        ("district", "TEXT"),
        ("lead_received_at", "TEXT"),
        ("acknowledged_at", "TEXT"),
        ("called_at", "TEXT"),
        ("first_quoted_at", "TEXT"),
        ("last_sla_alert_at", "TEXT"),
        ("sla_alert_count", "INTEGER DEFAULT 0"),
        ("escalated_tg_at", "TEXT"),
        ("fb_psid", "TEXT"),             # Messenger sender id (page-scoped) — the /fb/webhook bot's thread
    ):
        if col not in existing:
            db.execute(f"ALTER TABLE customers ADD COLUMN {col} {coltype}")
    # Backfill folded address for rows created before the column existed.
    for row in db.execute("SELECT id, address FROM customers WHERE address_search IS NULL").fetchall():
        db.execute("UPDATE customers SET address_search = ? WHERE id = ?",
                   (strip_diacritics(row["address"] or ""), row["id"]))


def _migrate_quotes_columns(db: sqlite3.Connection) -> None:
    """Additive columns for the multi-item quote flow. quotes.product/status
    CHECK constraints are left untouched (SQLite can't cheaply ALTER a CHECK);
    mixed/xingfa-only multi-item quotes map quotes.product to 'khac' instead
    (see recompute_quote_derived_fields)."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(quotes)")}
    for col, coltype in (
        ("accessories", "TEXT"),      # "Motor x2, Remote x1" — unpriced summary, matches original tool
        ("deposit_vnd", "INTEGER"),
        ("install_date", "TEXT"),     # desired install date AT QUOTING TIME — distinct from orders.install_date
        ("note", "TEXT"),             # free-text notes; description is overwritten by recompute_quote_derived_fields
        ("apply_vat", "INTEGER NOT NULL DEFAULT 1"),  # bill this báo giá with VAT? copied onto the order at chốt
        ("lam_tron", "TEXT"),  # làm tròn tổng tiền 'xuong:100000' (pricing.tong_tien); copied at chốt
    ):
        if col not in existing:
            db.execute(f"ALTER TABLE quotes ADD COLUMN {col} {coltype}")


def _migrate_orders_columns(db: sqlite3.Connection) -> None:
    """Additive columns for production tracking: a stage the job is at and an
    urgent (làm gấp) flag that pins it to the top of the Tiến độ board."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(orders)")}
    for col, coltype in (
        ("stage", "TEXT NOT NULL DEFAULT 'cho_san_xuat'"),  # cho_san_xuat|dang_san_xuat|dang_lap
        ("urgent", "INTEGER NOT NULL DEFAULT 0"),
        ("urgent_at", "TEXT"),  # when it was flagged gấp (for the notify message)
        ("note", "TEXT"),  # ghi chú sản xuất/lắp đặt — carried from the báo giá on chốt, editable after
        ("dia_chi", "TEXT"),  # địa chỉ lắp đặt of this đơn (khách with several nhà/cửa hàng); NULL = the khách's address
        ("apply_vat", "INTEGER NOT NULL DEFAULT 1"),  # from the báo giá at chốt; editable after (set_order_vat)
        ("lam_tron", "TEXT"),  # from the báo giá at chốt; editable after (set_order_lam_tron)
    ):
        if col not in existing:
            db.execute(f"ALTER TABLE orders ADD COLUMN {col} {coltype}")
    # 4 stages → 3: 'hoan_thanh' folded into 'dang_lap' (đã lắp đặt/đã giao is
    # the terminal stage now). Idempotent — a no-op once every row is migrated.
    db.execute("UPDATE orders SET stage = 'dang_lap' WHERE stage = 'hoan_thanh'")


def _migrate_reminders_columns(db: sqlite3.Connection) -> None:
    """Additive: a nhắc with a giờ hẹn is a việc (sửa cửa / remote / motor) —
    booked from Hôm nay's "+ Thêm việc" and listed in its own column."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(reminders)")}
    for col, coltype in (
        ("due_time", "TEXT"),  # 'HH:MM' giờ hẹn; set = a việc, NULL = a plain nhắc
        ("dia_chi", "TEXT"),   # where the việc is; NULL = the khách's address (like orders.dia_chi)
        ("order_id", "INTEGER REFERENCES orders(id)"),  # the việc's đơn once Tính tiền made one
    ):
        if col not in existing:
            db.execute(f"ALTER TABLE reminders ADD COLUMN {col} {coltype}")


def _migrate_quote_items_columns(db: sqlite3.Connection) -> None:
    """Additive: mau_sac (door colour) — captured by the intake wizard. Distinct
    from the overloaded ``mau`` column, which holds the priced model, not colour.
    ghi_chu (free-text note per door) — carried onto order_items on chốt.
    so_luong (số lượng cửa giống hệt nhau) — a đại lý ordering 5 identical doors
    files them as ONE line ×5 instead of five re-typed lines. Existing rows are
    single doors, hence DEFAULT 1. phu_kien — this cửa's phụ kiện, JSON
    [{ten, sl, gia}] (pricing.encode_phu_kien); NULL = none."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(quote_items)")}
    if "mau_sac" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN mau_sac TEXT")
    if "ghi_chu" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN ghi_chu TEXT")
    if "so_luong" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN so_luong INTEGER NOT NULL DEFAULT 1")
    if "phu_kien" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN phu_kien TEXT")
    if "khoa" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN khoa TEXT")
        _backfill_khoa(db, "quote_items")
    if "ray_mang" not in existing:
        db.execute("ALTER TABLE quote_items ADD COLUMN ray_mang TEXT")


# "Trong khóa phải", "tk;phải", "Lá kín. Trong khoá trái" — how the family typed
# a cửa kéo's khóa into ghi chú before it had its own field.
_KHOA_NOTE = re.compile(r"(?:trong\s*kh(?:óa|oá)|\btk)\W*(phải|trái)", re.I)


def _backfill_khoa(db: sqlite3.Connection, table: str) -> None:
    """One-off, when the khoa column lands: lift the khóa out of ghi chú so a
    cửa kéo already on the books prints as 1 cánh on the sổ xưởng."""
    rows = db.execute(f"SELECT id, ghi_chu FROM {table} "
                      "WHERE product = 'cua_keo' AND ghi_chu IS NOT NULL").fetchall()
    for r in rows:
        m = _KHOA_NOTE.search(unicodedata.normalize("NFC", r["ghi_chu"]))
        if m:
            db.execute(f"UPDATE {table} SET khoa = ? WHERE id = ?", (m.group(1).lower(), r["id"]))


def _migrate_quote_items_product_check(db: sqlite3.Connection) -> None:
    """One-time table rebuild so quote_items.product accepts 'khac' — the
    intake wizard's free-form "Khác" line (custom name in cong_nghe, manual
    price). SQLite can't ALTER a CHECK, so this is the standard rename-copy-drop
    rebuild; order_items already allowed 'khac' from day one. Runs AFTER
    _migrate_quote_items_columns so mau_sac/ghi_chu exist on old DBs."""
    row = db.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='quote_items'"
    ).fetchone()
    if not row or "'khac'" in row["sql"]:
        return
    db.execute("ALTER TABLE quote_items RENAME TO quote_items_old")
    db.execute(
        """
        CREATE TABLE quote_items (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            quote_id        INTEGER NOT NULL REFERENCES quotes(id),
            product         TEXT NOT NULL CHECK (product IN ('nhom_kinh','cua_cuon','cua_keo','xingfa','khac')),
            cong_nghe       TEXT,
            mau             TEXT,
            ngang_mm        INTEGER NOT NULL,
            cao_mm          INTEGER NOT NULL,
            mau_sac         TEXT,
            ghi_chu         TEXT,
            so_luong        INTEGER NOT NULL DEFAULT 1,
            phu_kien        TEXT,
            khoa            TEXT,
            ray_mang        TEXT,
            thanh_tien      INTEGER NOT NULL,
            is_manual_price INTEGER NOT NULL DEFAULT 0,
            sort_order      INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    db.execute(
        "INSERT INTO quote_items (id, quote_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
        "mau_sac, ghi_chu, so_luong, phu_kien, khoa, ray_mang, thanh_tien, is_manual_price, sort_order) "
        "SELECT id, quote_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
        "mau_sac, ghi_chu, so_luong, phu_kien, khoa, ray_mang, thanh_tien, is_manual_price, sort_order "
        "FROM quote_items_old"
    )
    db.execute("DROP TABLE quote_items_old")
    db.execute("CREATE INDEX IF NOT EXISTS idx_quote_items_quote ON quote_items(quote_id)")


def _migrate_order_items_columns(db: sqlite3.Connection) -> None:
    """Additive: ghi_chu (free-text note per door), snapshotted from the quote
    item on chốt — same field as quote_items.ghi_chu. made_at marks a single
    hạng mục as produced ("xong 3.2" in the group, or the tick list on the đơn
    hàng page) — the order's stage only moves when the last one is ticked.
    parent_id — the cửa a phụ kiện row belongs to (NULL for everything older)."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(order_items)")}
    if "ghi_chu" not in existing:
        db.execute("ALTER TABLE order_items ADD COLUMN ghi_chu TEXT")
    if "made_at" not in existing:
        db.execute("ALTER TABLE order_items ADD COLUMN made_at TEXT")
    if "parent_id" not in existing:
        db.execute("ALTER TABLE order_items ADD COLUMN parent_id INTEGER REFERENCES order_items(id)")
    if "khoa" not in existing:  # cửa kéo trong khóa 'phải'/'trái' (1 cánh); NULL = 2 cánh
        db.execute("ALTER TABLE order_items ADD COLUMN khoa TEXT")
        _backfill_khoa(db, "order_items")
    if "ray_mang" not in existing:
        db.execute("ALTER TABLE order_items ADD COLUMN ray_mang TEXT")


def _migrate_debt_entries_columns(db: sqlite3.Connection) -> None:
    """Additive: hình thức thanh toán (tiền mặt / chuyển khoản) on a ĐL payment,
    mirroring order_payments.method so the daily báo cáo can total both KH and ĐL
    money by method. Charges leave it NULL."""
    existing = {row["name"] for row in db.execute("PRAGMA table_info(debt_entries)")}
    if "method" not in existing:
        db.execute("ALTER TABLE debt_entries ADD COLUMN method TEXT")


def _migrate_payment_refs(db: sqlite3.Connection) -> None:
    """Additive: ``ref`` is Sổ Thu Chi's key for a payment it recorded (POST
    /api/no/tra). Unique, so a double tap or a retry after a timeout can never
    take the same money off a customer twice. NULL for everything typed here."""
    for table in ("order_payments", "debt_entries"):
        if "ref" not in {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}:
            db.execute(f"ALTER TABLE {table} ADD COLUMN ref TEXT")
        db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS idx_{table}_ref ON {table}(ref) "
                   "WHERE ref IS NOT NULL")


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


# ---------------------------------------------------------------- customers

def create_customer(name: str, phone: str, type_: str = "KH", source: str = "khac",
                    address: str = "", note: str = "", zalo_phone: str = "",
                    stage: str = "customer", email: str = "",
                    source_detail: str = "") -> int:
    """stage defaults to 'customer': anyone the family types in by hand (Thêm
    khách, or the tiếp-nhận wizard) is someone they're already dealing with, and
    /khach lists khách chính by default — defaulting to 'lead' filed every manual
    add somewhere with no link to it, so the row saved and then vanished. Only
    add_web_lead(), where 'lead' is the actual meaning, still passes it."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO customers (name, name_search, phone, zalo_phone, type, source, address, "
            "address_search, note, stage, email, source_detail) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (name.strip(), strip_diacritics(name), normalize_phone(phone),
             normalize_phone(zalo_phone) or None, type_, source,
             address.strip() or None, strip_diacritics(address), note.strip() or None, stage,
             email.strip() or None, source_detail.strip() or None),
        )
        return cur.lastrowid


def promote_customer(customer_id: int) -> None:
    """Lead -> khách chính. Called on conversion (won quote / order created).
    Idempotent; never demotes."""
    with _connect() as db:
        db.execute(
            "UPDATE customers SET stage='customer', updated_at=datetime('now') "
            "WHERE id=? AND stage!='customer'",
            (customer_id,),
        )


def update_customer(customer_id: int, name: str, phone: str, type_: str, source: str,
                    address: str = "", note: str = "", zalo_phone: str = "",
                    email: str = "") -> bool:
    with _connect() as db:
        old = db.execute("SELECT type FROM customers WHERE id=?", (customer_id,)).fetchone()
        cur = db.execute(
            "UPDATE customers SET name=?, name_search=?, phone=?, zalo_phone=?, type=?, source=?, "
            "address=?, address_search=?, note=?, email=?, updated_at=datetime('now') WHERE id=?",
            (name.strip(), strip_diacritics(name), normalize_phone(phone),
             normalize_phone(zalo_phone) or None, type_, source,
             address.strip() or None, strip_diacritics(address), note.strip() or None,
             email.strip() or None, customer_id),
        )
        ok = cur.rowcount > 0
    if ok and (old["type"] == "DL") != (type_ == "DL"):  # KH ↔ ĐL = the other bảng giá
        reprice_open_quotes(customer_id)
        if type_ == "DL":  # what the khách lẻ still owed moves into the sổ nợ, oldest đơn first
            for o in reversed(orders_for_customer(customer_id)):
                ghi_so_no(o["id"])
    return ok


def reprice_open_quotes(customer_id: int) -> None:
    """After a KH ↔ ĐL switch, every báo giá not yet chốt moves to the new bảng
    giá: a table-priced cửa gets what Sửa hạng mục would charge, and a quick-add
    phụ kiện (motor, bình tích điện) still at the old bảng giá's price gets the
    new one. Giá tay stays as typed, and so does a cửa the new bảng giá has no
    price for. Đơn đã chốt keep the agreed price: that money is already on the
    đơn or in sổ nợ."""
    with _connect() as db:
        ct = db.execute("SELECT type FROM customers WHERE id=?", (customer_id,)).fetchone()["type"]
        old_gia, new_gia = pricing.gia_nhanh("KH" if ct == "DL" else "DL"), pricing.gia_nhanh(ct)
        # A quick quote (no hạng mục, no phụ kiện) holds a lump value typed by
        # hand; recomputing it would zero it.
        quote_ids = [r["id"] for r in db.execute(
            "SELECT id FROM quotes q WHERE customer_id=? AND order_id IS NULL AND "
            "(accessories != '' OR EXISTS (SELECT 1 FROM quote_items WHERE quote_id=q.id))",
            (customer_id,))]
        items = db.execute(
            "SELECT qi.* FROM quote_items qi JOIN quotes q ON q.id = qi.quote_id "
            "WHERE q.customer_id=? AND q.order_id IS NULL", (customer_id,)).fetchall()
        for it in items:
            thanh_tien = it["thanh_tien"]
            price = None if it["is_manual_price"] else pricing.get_price(
                it["product"], it["cong_nghe"], it["mau"], ct)
            if price is not None:  # same maths as app._price_quote_item
                per_sqm, flat = pricing.get_surcharges(
                    it["product"], it["cong_nghe"], pricing.area_m2(it["ngang_mm"], it["cao_mm"]))
                thanh_tien = pricing.line_total(price, it["ngang_mm"], it["cao_mm"], per_sqm,
                                                flat) * max(1, it["so_luong"] or 1)
            pk = pricing.phu_kien_of(dict(it))
            for x in pk:
                if old_gia.get(x["ten"]) == x["gia"]:  # a quick-add nobody re-priced
                    x["gia"] = new_gia[x["ten"]]
            db.execute("UPDATE quote_items SET thanh_tien=?, phu_kien=? WHERE id=?",
                       (thanh_tien, pricing.encode_phu_kien(pk) if pk else it["phu_kien"],
                        it["id"]))
    for qid in quote_ids:
        recompute_quote_derived_fields(qid)


def delete_customer(customer_id: int) -> None:
    """Deletes the customer AND every related record — quote_items/quotes,
    order_items/order_payments/service_calls/orders, debt_entries, reminders,
    touches, quote_drafts, lead_events. Irreversible; the UI gates this behind a
    double confirm() on the "Xóa khách hàng" button (customers_page) since it
    wipes real order/warranty/debt history, and one confirm() on a lead's Xóa
    in Hàng đợi Leads (a lead has none of that history)."""
    with _connect() as db:
        order_ids = [r["id"] for r in
                     db.execute("SELECT id FROM orders WHERE customer_id=?", (customer_id,)).fetchall()]
        quote_ids = [r["id"] for r in
                     db.execute("SELECT id FROM quotes WHERE customer_id=?", (customer_id,)).fetchall()]
        for oid in order_ids:
            db.execute("DELETE FROM order_items WHERE order_id=?", (oid,))
            db.execute("DELETE FROM order_payments WHERE order_id=?", (oid,))
            db.execute("DELETE FROM service_calls WHERE order_id=?", (oid,))
        for qid in quote_ids:
            db.execute("DELETE FROM quote_items WHERE quote_id=?", (qid,))
        db.execute("DELETE FROM orders WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM quotes WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM debt_entries WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM reminders WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM touches WHERE customer_id=?", (customer_id,))
        # ON DELETE CASCADE never fires: _connect() leaves foreign_keys off
        db.execute("DELETE FROM quote_drafts WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM lead_events WHERE customer_id=?", (customer_id,))
        db.execute("DELETE FROM customers WHERE id=?", (customer_id,))


def get_customer(customer_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return dict(r) if r else None


def list_customers(q: str = "", type_filter: str = "", stage_filter: str = "") -> list:
    """Search by folded name, phone digits, or folded address; optional KH/DL and
    stage (lead|customer) filters. No stage_filter = all (used by the pickers)."""
    sql = "SELECT * FROM customers"
    where, params = [], []
    if q:
        where.append("(name_search LIKE ? OR phone LIKE ? OR address_search LIKE ?)")
        folded = f"%{strip_diacritics(q)}%"
        digits = f"%{normalize_phone(q) or q}%"
        params += [folded, digits, folded]
    if type_filter in ("KH", "DL"):
        where.append("type = ?")
        params.append(type_filter)
    if stage_filter in ("lead", "customer"):
        where.append("stage = ?")
        params.append(stage_filter)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY name_search"
    with _connect() as db:
        rows = db.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def with_money(rows: list) -> list:
    """The Khách list's money and order: per khách số đơn, tổng mua, còn nợ (ĐL: its
    sổ nợ; KH: what its đơn still owe — the same two sources as /cong-no), newest
    activity first (đơn, báo giá, chăm sóc, the card itself). By name was a phone
    book where every "anh …" sat together. Small shop: four grouped queries."""
    if not rows:
        return rows
    with _connect() as db:
        don = {r["customer_id"]: r for r in db.execute(
            "SELECT o.customer_id, COUNT(*) AS n, COALESCE(SUM(o.value_vnd), 0) AS tong, "
            "MAX(o.created_at) AS last_at, SUM(MAX(0, COALESCE(o.value_vnd, 0) - "
            "  (SELECT COALESCE(SUM(p.amount_vnd), 0) FROM order_payments p WHERE p.order_id = o.id))) AS no "
            "FROM orders o GROUP BY o.customer_id")}
        so_no = dict(db.execute(
            "SELECT customer_id, SUM(CASE WHEN entry_type = 'charge' THEN amount_vnd "
            "ELSE -amount_vnd END) FROM debt_entries GROUP BY customer_id").fetchall())
        bao_gia = dict(db.execute(
            "SELECT customer_id, MAX(created_at) FROM quotes GROUP BY customer_id").fetchall())
        cham_soc = dict(db.execute(
            "SELECT customer_id, MAX(created_at) FROM touches GROUP BY customer_id").fetchall())
    for c in rows:
        d = don.get(c["id"])
        c["n_don"], c["tong_mua"] = (d["n"], d["tong"]) if d else (0, 0)
        c["con_no"] = (max(0, so_no.get(c["id"]) or 0) if c["type"] == "DL"
                       else (d["no"] if d else 0))
        c["last_at"] = max(filter(None, (c["created_at"], d and d["last_at"],
                                         bao_gia.get(c["id"]), cham_soc.get(c["id"]))))
    return sorted(rows, key=lambda c: c["last_at"], reverse=True)


def find_customer_by_phone(phone: str) -> Optional[dict]:
    p = normalize_phone(phone)
    if not p:
        return None
    with _connect() as db:
        r = db.execute("SELECT * FROM customers WHERE phone = ?", (p,)).fetchone()
    return dict(r) if r else None


def find_customer_by_name_phone(name: str, phone: str) -> Optional[dict]:
    """The same person typed in again — folded name AND phone both match. Powers
    the "don't mint a second card" rule on the intake wizard and Thêm khách: a
    đại lý who orders every week gets one card, not twenty.

    Phone alone is deliberately not enough: a household or a shop shares one
    number, and two different names on it are two different customers — that
    case stays warn-and-merge (see customers_sharing_phone)."""
    p, n = normalize_phone(phone), strip_diacritics(name)
    if not p or not n:
        return None
    with _connect() as db:
        r = db.execute(
            "SELECT * FROM customers WHERE phone = ? AND name_search = ? ORDER BY id LIMIT 1",
            (p, n),
        ).fetchone()
    return dict(r) if r else None


def backfill_customer_contact(customer_id: int, address: str = "", email: str = "",
                              zalo_phone: str = "", note: str = "") -> bool:
    """Fill only the contact columns this customer is still missing, then append
    any new ghi chú. Used when a new job attaches to an existing card: whatever
    the family just typed that the card lacks is kept, but nothing already on
    file is overwritten — a repeat job at a different address must not silently
    rewrite the address, that stays an explicit "Sửa khách" edit."""
    with _connect() as db:
        row = db.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
        if not row:
            return False
        c = dict(row)
        sets = {}
        for col, val in (("address", address.strip()), ("email", email.strip()),
                         ("zalo_phone", normalize_phone(zalo_phone))):
            if val and not c.get(col):
                sets[col] = val
        if "address" in sets:
            sets["address_search"] = strip_diacritics(sets["address"])
        new_note = (note or "").strip()
        if new_note and new_note not in (c.get("note") or ""):
            sets["note"] = f"{c['note']}\n{new_note}" if c.get("note") else new_note
        if not sets:
            return False
        cols = ", ".join(f"{col} = ?" for col in sets)
        db.execute(f"UPDATE customers SET {cols}, updated_at = datetime('now') WHERE id = ?",
                   (*sets.values(), customer_id))
    return True


def customers_sharing_phone(customer_id: int) -> list:
    """Other customers with the SAME phone as this one — powers the "⚠️ trùng
    SĐT" warning on the customer page (duplicates are warned, never blocked)."""
    with _connect() as db:
        row = db.execute("SELECT phone FROM customers WHERE id = ?", (customer_id,)).fetchone()
        if not row or not row["phone"]:
            return []
        rows = db.execute(
            "SELECT id, name, type FROM customers WHERE phone = ? AND id != ? ORDER BY id",
            (row["phone"], customer_id),
        ).fetchall()
    return [dict(r) for r in rows]


# Every table that carries a customers(id) foreign key — merge reassigns them all.
_CUSTOMER_FK_TABLES = ("quotes", "orders", "reminders", "debt_entries", "touches")


def merge_customers(survivor_id: int, dup_id: int) -> bool:
    """Fold duplicate customer ``dup_id`` into ``survivor_id`` (same person, same
    phone). Every quote / order / reminder / debt entry / touch is reassigned to
    the survivor; the survivor backfills any contact field it's missing from the
    dup (Zalo link, zalo_phone, email, address, note) and is promoted to "khách
    chính" if the dup was one; then the dup row is deleted. One transaction.
    Returns False if either id is unknown or they're the same row."""
    if survivor_id == dup_id:
        return False
    with _connect() as db:
        surv = db.execute("SELECT * FROM customers WHERE id = ?", (survivor_id,)).fetchone()
        dup = db.execute("SELECT * FROM customers WHERE id = ?", (dup_id,)).fetchone()
        if not surv or not dup:
            return False
        surv, dup = dict(surv), dict(dup)
        for tbl in _CUSTOMER_FK_TABLES:  # tbl is from a fixed whitelist, not user input
            db.execute(f"UPDATE {tbl} SET customer_id = ? WHERE customer_id = ?",
                       (survivor_id, dup_id))
        backfill = {col: dup[col] for col in
                    ("zalo_user_id", "zalo_linked_at", "zalo_last_inbound_at",
                     "zalo_phone", "email", "address", "address_search", "note")
                    if not surv.get(col) and dup.get(col)}
        if dup.get("stage") == "customer" and surv.get("stage") != "customer":
            backfill["stage"] = "customer"
        if backfill:
            sets = ", ".join(f"{c} = ?" for c in backfill)
            db.execute(f"UPDATE customers SET {sets}, updated_at = datetime('now') WHERE id = ?",
                       (*backfill.values(), survivor_id))
        db.execute("DELETE FROM customers WHERE id = ?", (dup_id,))
    return True


# ---------------------------------------------------------------- touches (chăm sóc)

def add_touch(customer_id: int, kind: str, detail: str = "", quote_id: Optional[int] = None,
              order_id: Optional[int] = None) -> int:
    """Append-only care/interaction log entry. Called from the mutation points
    listed in SIMPLIFY-PLAN.md — never edited or deleted afterward."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO touches (customer_id, quote_id, order_id, kind, detail) VALUES (?, ?, ?, ?, ?)",
            (customer_id, quote_id, order_id, kind, (detail or "").strip() or None),
        )
        return cur.lastrowid


def list_touches(customer_id: int, limit: int = 20) -> list:
    """Newest first, with days_ago (VN calendar) for the customer timeline."""
    with _connect() as db:
        rows = db.execute(
            "SELECT *, CAST(julianday(?) - julianday(substr(created_at, 1, 10)) AS INTEGER) AS days_ago "
            "FROM touches WHERE customer_id = ? ORDER BY created_at DESC, id DESC LIMIT ?",
            (today_vn(), customer_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- quotes

def create_quote(customer_id: int, product: str, description: str = "",
                 value_vnd: Optional[int] = None, sent_date: str = "",
                 apply_vat: bool = False) -> int:
    # apply_vat is written explicitly: the column's DEFAULT 1 exists only so
    # rows from before the opt-out keep their VAT — new báo giá start không VAT.
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO quotes (customer_id, product, description, value_vnd, sent_date, apply_vat) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (customer_id, product, description.strip() or None, value_vnd,
             sent_date or today_vn(), 1 if apply_vat else 0),
        )
        return cur.lastrowid


def get_quote(quote_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute(
            "SELECT q.*, c.name AS customer_name, c.phone, c.zalo_phone, c.type AS customer_type "
            "FROM quotes q JOIN customers c ON c.id = q.customer_id WHERE q.id = ?",
            (quote_id,),
        ).fetchone()
    return dict(r) if r else None


def list_quotes(segment: str = "open") -> list:
    """segment: open (sent+chasing) | won | lost | all.
    'all' (the /bao-gia board) excludes won quotes whose order has reached
    hoàn thành — those move to quotes_archived() instead. 'won'/'lost' stay
    exhaustive since báo cáo/reporting reads those segments directly."""
    base = (
        "SELECT q.*, c.name AS customer_name, c.phone, c.zalo_phone, "
        "CAST(julianday(?) - julianday(q.sent_date) AS INTEGER) AS days_sent, "
        "(SELECT COUNT(*) FROM quote_items qi WHERE qi.quote_id = q.id) AS item_count "
        "FROM quotes q JOIN customers c ON c.id = q.customer_id"
    )
    params: list = [today_vn()]
    if segment == "open":
        base += " WHERE q.status IN ('sent','chasing')"
    elif segment in ("won", "lost"):
        base += " WHERE q.status = ?"
        params.append(segment)
    elif segment == "all":
        base += (" WHERE NOT (q.status = 'won' AND q.order_id IN "
                  "(SELECT id FROM orders WHERE stage = 'dang_lap'))")
    base += " ORDER BY q.sent_date DESC, q.id DESC"
    with _connect() as db:
        rows = db.execute(base, params).fetchall()
    return [dict(r) for r in rows]


def quotes_archived() -> list:
    """Won quotes whose order has been lắp đặt/giao — archived out of the
    default báo giá board, still viewable in a collapsed section."""
    with _connect() as db:
        rows = db.execute(
            "SELECT q.*, c.name AS customer_name, c.phone, c.zalo_phone "
            "FROM quotes q JOIN customers c ON c.id = q.customer_id "
            "JOIN orders o ON o.id = q.order_id "
            "WHERE q.status = 'won' AND o.stage = 'dang_lap' "
            "ORDER BY o.updated_at DESC, q.id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def open_quotes_summary() -> dict:
    """Count + total VND sitting in the open pipeline (the header number)."""
    with _connect() as db:
        r = db.execute(
            "SELECT COUNT(*) AS n, COALESCE(SUM(value_vnd), 0) AS total "
            "FROM quotes WHERE status IN ('sent','chasing')"
        ).fetchone()
    return {"n": r["n"], "total": r["total"]}


def quotes_for_customer(customer_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM quotes WHERE customer_id = ? ORDER BY sent_date DESC, id DESC",
            (customer_id,),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- multi-item quotes

def create_quote_header(customer_id: int, accessories: str = "", deposit_vnd: Optional[int] = None,
                        install_date: str = "", note: str = "", apply_vat: bool = False) -> int:
    """Starts a multi-item báo giá: inserted immediately as status='sent',
    product='khac'. No draft state — items are added afterward via
    add_quote_item(), which keeps value_vnd/product/description in sync.

    Recomputes before returning so a phụ-kiện-only quote (no cửa, which is
    ordinary work — khóa, bình tích điện, chi phí khác) carries its real total
    instead of the 0đ the INSERT starts with. calc_phukien() prices non-motor
    accessories fine with zero items; only motors need a cửa, since their tier
    comes from the door's area."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO quotes (customer_id, product, description, value_vnd, sent_date, "
            "accessories, deposit_vnd, install_date, note, apply_vat) "
            "VALUES (?, 'khac', NULL, 0, ?, ?, ?, ?, ?, ?)",
            (customer_id, today_vn(), accessories or None, deposit_vnd, install_date or None,
             note or None, 1 if apply_vat else 0),
        )
        quote_id = cur.lastrowid
    recompute_quote_derived_fields(quote_id)
    return quote_id


def add_quote_item(quote_id: int, product: str, cong_nghe: str, mau: str,
                   ngang_mm: int, cao_mm: int, thanh_tien: int, is_manual_price: bool,
                   mau_sac: str = "", ghi_chu: str = "", so_luong: int = 1,
                   phu_kien: list = None, khoa: str = "", *, ray_mang: str | None = None) -> int:
    """``thanh_tien`` is the LINE total (đơn giá một cửa × so_luong) — callers
    price one door and multiply, so every SUM(thanh_tien) total stays right
    without knowing about quantities. ``phu_kien`` = this cửa's phụ kiện lines
    [{ten, sl, gia}]; they price on top of thanh_tien (see
    recompute_quote_derived_fields)."""
    with _connect() as db:
        next_sort = db.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 AS n FROM quote_items WHERE quote_id = ?",
            (quote_id,),
        ).fetchone()["n"]
        cur = db.execute(
            "INSERT INTO quote_items (quote_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
            "mau_sac, ghi_chu, so_luong, phu_kien, khoa, ray_mang, thanh_tien, is_manual_price, sort_order) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (quote_id, product, cong_nghe or None, mau or None, ngang_mm, cao_mm,
             (mau_sac or None), (ghi_chu or "").strip() or None, max(1, so_luong),
             pricing.encode_phu_kien(phu_kien), _khoa(product, khoa), _ray_mang(product, ray_mang), thanh_tien,
             int(is_manual_price), next_sort),
        )
        item_id = cur.lastrowid
    recompute_quote_derived_fields(quote_id)
    return item_id


def _khoa(product: str, khoa: str) -> Optional[str]:
    """Trong khóa only means something on a cửa kéo, and only 'phải'/'trái'."""
    k = (khoa or "").strip().lower()
    return k if product == "cua_keo" and k in ("phải", "trái") else None


def _ray_mang(product: str, ray_mang: str | None) -> str | None:
    """A cửa kéo's explicit ray type. NULL uses the note or phụ kiện on print."""
    value = (ray_mang or "").strip()
    return value if product == "cua_keo" and value in pricing.RAY_MANG_OPTIONS else None


_CAP_FIELDS = ("mau_sac", "ghi_chu", "description")


def _item(r) -> dict:
    """A quote / order item row with màu sắc, ghi chú and mô tả starting
    uppercase (pricing.cap_text) on every page, document and message that
    reads it. The stored text is left as typed."""
    d = dict(r)
    for k in _CAP_FIELDS:
        if d.get(k):
            d[k] = pricing.cap_text(d[k])
    return d


def get_quote_item(item_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute("SELECT * FROM quote_items WHERE id = ?", (item_id,)).fetchone()
    return _item(r) if r else None


def update_quote_item(item_id: int, product: str, cong_nghe: str, mau: str,
                      ngang_mm: int, cao_mm: int, thanh_tien: int, is_manual_price: bool,
                      mau_sac: str = "", ghi_chu: str = "", so_luong: int = 1,
                      phu_kien: list = None, khoa: str = "", *, ray_mang: str | None = None) -> None:
    """Edit an already-added bộ cửa (wrong kích thước, đổi màu, đổi số lượng…).
    The form always posts every field, so a blank màu clears it. ``phu_kien``
    replaces the cửa's lines — the form always posts the whole list."""
    with _connect() as db:
        r = db.execute("SELECT quote_id FROM quote_items WHERE id = ?", (item_id,)).fetchone()
        if not r:
            return
        quote_id = r["quote_id"]
        db.execute(
            "UPDATE quote_items SET product=?, cong_nghe=?, mau=?, ngang_mm=?, cao_mm=?, "
            "so_luong=?, thanh_tien=?, is_manual_price=?, mau_sac=?, ghi_chu=?, phu_kien=?, "
            "khoa=?, ray_mang=CASE WHEN ? THEN ray_mang ELSE ? END WHERE id=?",
            (product, cong_nghe or None, mau or None, ngang_mm, cao_mm, max(1, so_luong),
             thanh_tien, int(is_manual_price), (mau_sac or "").strip() or None,
             (ghi_chu or "").strip() or None,
             pricing.encode_phu_kien(phu_kien), _khoa(product, khoa),
             product == "cua_keo" and ray_mang is None, _ray_mang(product, ray_mang), item_id),
        )
    recompute_quote_derived_fields(quote_id)


def delete_quote_item(item_id: int) -> None:
    with _connect() as db:
        r = db.execute("SELECT quote_id FROM quote_items WHERE id = ?", (item_id,)).fetchone()
        if not r:
            return
        quote_id = r["quote_id"]
        db.execute("DELETE FROM quote_items WHERE id = ?", (item_id,))
    recompute_quote_derived_fields(quote_id)


def quote_items_for(quote_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM quote_items WHERE quote_id = ? ORDER BY sort_order", (quote_id,)
        ).fetchall()
    return [_item(r) for r in rows]


_SINGLE_TYPE_PRODUCTS = {"nhom_kinh", "cua_cuon", "cua_keo"}


def recompute_quote_derived_fields(quote_id: int) -> None:
    """Single source of truth for keeping quotes.value_vnd/product/description
    in sync with quote_items, called after every add/delete. Nowhere else
    derives these fields. value_vnd is the pre-VAT Tổng cộng: door line totals
    with each cửa's own phụ kiện, plus the báo giá's quotes.accessories (old
    quotes' motors tiered per Cửa Cuốn area + locks/battery, and chi phí khác)."""
    items = quote_items_for(quote_id)
    with _connect() as db:
        r = db.execute(
            "SELECT q.accessories, c.type AS customer_type FROM quotes q "
            "JOIN customers c ON c.id = q.customer_id WHERE q.id = ?",
            (quote_id,),
        ).fetchone()
    accessories = (r["accessories"] if r else "") or ""
    customer_type = (r["customer_type"] if r else "KH")
    door_total = sum(i["thanh_tien"] + pricing.phu_kien_total(i) for i in items)
    value_vnd = door_total + pricing.calc_phukien(accessories, items, customer_type)
    distinct = {i["product"] for i in items}
    if len(distinct) == 1 and next(iter(distinct)) in _SINGLE_TYPE_PRODUCTS:
        product = next(iter(distinct))
    else:
        product = "khac"  # covers: 0 items, xingfa-only, and any mixed-type case
    description = f"{len(items)} hạng mục" if items else None
    with _connect() as db:
        db.execute(
            "UPDATE quotes SET value_vnd = ?, product = ?, description = ?, updated_at = datetime('now') "
            "WHERE id = ?",
            (value_vnd, product, description, quote_id),
        )


def mark_quote_contacted(quote_id: int) -> bool:
    """'Đã nhắn' — stamp today; a fresh 'sent' quote moves to 'chasing'."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET last_contact_date = ?, "
            "status = CASE WHEN status = 'sent' THEN 'chasing' ELSE status END, "
            "updated_at = datetime('now') "
            "WHERE id = ? AND status IN ('sent','chasing')",
            (today_vn(), quote_id),
        )
        ok = cur.rowcount > 0
        row = db.execute("SELECT customer_id FROM quotes WHERE id = ?", (quote_id,)).fetchone() if ok else None
    if ok and row:
        add_touch(row["customer_id"], "zalo", f"Đã nhắn báo giá #{quote_id}", quote_id=quote_id)
    return ok


def delete_quote(quote_id: int) -> bool:
    """Xóa a báo giá from the Mất column — purges its hạng mục. Only a lost quote
    that no đơn hàng points at can go (a won-then-dragged-to-Mất quote still
    backs a real order). Keeps the customer's lịch sử chăm sóc, only detaching
    the dangling quote_id — same contract as delete_order."""
    with _connect() as db:
        q = db.execute("SELECT status FROM quotes WHERE id = ?", (quote_id,)).fetchone()
        if not q or q["status"] != "lost":
            return False
        if db.execute("SELECT 1 FROM orders WHERE quote_id = ?", (quote_id,)).fetchone():
            return False
        db.execute("UPDATE touches SET quote_id = NULL WHERE quote_id = ?", (quote_id,))
        db.execute("DELETE FROM quote_items WHERE quote_id = ?", (quote_id,))
        cur = db.execute("DELETE FROM quotes WHERE id = ?", (quote_id,))
    return cur.rowcount > 0


def set_quote_status(quote_id: int, status: str, lost_reason: str = "") -> bool:
    with _connect() as db:
        old = db.execute("SELECT customer_id, status FROM quotes WHERE id = ?", (quote_id,)).fetchone()
        cur = db.execute(
            "UPDATE quotes SET status = ?, lost_reason = ?, updated_at = datetime('now') WHERE id = ?",
            (status, lost_reason or None, quote_id),
        )
    ok = cur.rowcount > 0
    if status == "won" and old:
        promote_customer(old["customer_id"])  # a won quote ⇒ khách chính
    if ok and old:
        detail = f"{old['status']} → {status}" + (f" ({lost_reason})" if status == "lost" and lost_reason else "")
        add_touch(old["customer_id"], "trang_thai", detail, quote_id=quote_id)
    return ok


def update_quote_notes(quote_id: int, install_date: str, note: str) -> bool:
    """Ngày lắp đặt dự kiến + ghi chú are adjustable any time, same as đặt cọc."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET install_date=?, note=?, updated_at=datetime('now') WHERE id=?",
            (install_date or None, note.strip() or None, quote_id),
        )
        return cur.rowcount > 0


def update_quote_accessories(quote_id: int, accessories: str) -> None:
    """Phụ kiện selection is adjustable any time after creation, same as
    đặt cọc/ghi chú. Feeds value_vnd via calc_phukien, so recompute after."""
    with _connect() as db:
        db.execute(
            "UPDATE quotes SET accessories=?, updated_at=datetime('now') WHERE id=?",
            (accessories or None, quote_id),
        )
    recompute_quote_derived_fields(quote_id)


def set_quote_deposit(quote_id: int, deposit_vnd: Optional[int]) -> bool:
    """Đặt cọc is adjustable any time after the quote is created."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET deposit_vnd = ?, updated_at = datetime('now') WHERE id = ?",
            (deposit_vnd, quote_id),
        )
        return cur.rowcount > 0


def set_quote_vat(quote_id: int, apply_vat: bool) -> bool:
    """Có/không xuất VAT is adjustable any time before chốt, same as đặt cọc.
    Nothing to recompute — quotes.value_vnd is the pre-VAT Cộng tiền hàng either
    way; the flag only decides whether the summary/xlsx add the tax line, and
    what the order inherits at chốt."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET apply_vat = ?, updated_at = datetime('now') WHERE id = ?",
            (1 if apply_vat else 0, quote_id),
        )
        return cur.rowcount > 0


def link_quote_order(quote_id: int, order_id: int) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET order_id = ?, updated_at = datetime('now') WHERE id = ?",
            (order_id, quote_id),
        )
        return cur.rowcount > 0


def quotes_to_chase(today: str = "") -> list:
    """Hôm nay section A. Never-contacted quotes surface CHASE_FIRST_DAYS after
    sent_date; after a nudge they hide for RECONTACT_DAYS then re-surface —
    forever, until won/lost. >= CHASE_SECOND_DAYS old -> nudge_level 2."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            """
            SELECT q.*, c.name AS customer_name, c.phone, c.zalo_phone,
                   CAST(julianday(?) - julianday(q.sent_date) AS INTEGER) AS days_sent,
                   CASE WHEN julianday(?) - julianday(q.sent_date) >= ? THEN 2 ELSE 1 END AS nudge_level
            FROM quotes q JOIN customers c ON c.id = q.customer_id
            WHERE q.status IN ('sent','chasing')
              AND julianday(?) - julianday(COALESCE(q.last_contact_date, q.sent_date))
                  >= CASE WHEN q.last_contact_date IS NULL THEN ? ELSE ? END
            ORDER BY q.value_vnd DESC
            """,
            (today, today, CHASE_SECOND_DAYS, today, CHASE_FIRST_DAYS, RECONTACT_DAYS),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- orders

def create_order(customer_id: int, product: str, description: str = "",
                 value_vnd: Optional[int] = None, install_date: str = "",
                 warranty_months: int = 24, quote_id: Optional[int] = None,
                 note: str = "", apply_vat: bool = False,
                 stage: str = "cho_san_xuat", lam_tron: str = "") -> int:
    # apply_vat is set on the INSERT, not patched afterwards: the generic invoice
    # line below recomputes value_vnd immediately, and so does the chốt path's
    # snapshot — both read orders.apply_vat, so it has to be right from row one.
    # stage is on the INSERT for the same reason: a finished job typed in from
    # the sổ cũ must never land on the Tiến độ board as work waiting to be made.
    # set_order_stage() after the fact would also log a phantom "đổi trạng thái"
    # touch on every imported row.
    if stage not in _ORDER_STAGES:
        raise ValueError(f"unknown stage: {stage}")
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO orders (customer_id, quote_id, product, description, value_vnd, "
            "install_date, warranty_months, note, apply_vat, stage, lam_tron) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (customer_id, quote_id, product, description.strip() or None, value_vnd,
             install_date or None, warranty_months, (note or "").strip() or None,
             1 if apply_vat else 0, stage, pricing.lam_tron_hop_le(lam_tron) or None),
        )
        order_id = cur.lastrowid
    if value_vnd:
        # Quick orders (no quote) still get one generic invoice line so every
        # đơn hàng is billable. The chốt path snapshot below DELETE-then-replaces
        # this with the quote's real lines — no duplicates.
        add_order_item(order_id, description=description.strip() or "Đơn hàng",
                       thanh_tien=value_vnd, sync_so_no=False)  # chốt / the sổ cũ import charge it
    promote_customer(customer_id)  # an order ⇒ khách chính (covers seed + chốt paths)
    return order_id


def count_past_orders() -> int:
    """How many sổ-cũ jobs have been typed in so far — the running total on
    /khach-cu. A history row is the only kind with no money and no báo giá
    behind it, so that pair identifies them without needing a marker column."""
    with _connect() as db:
        return db.execute(
            "SELECT COUNT(*) AS n FROM orders WHERE value_vnd IS NULL AND quote_id IS NULL"
        ).fetchone()["n"]


def create_order_from_quote(quote_id: int) -> Optional[int]:
    """Turn a won quote into a production job (đơn hàng) and link them. Carries
    the quote's product/value/desired install date; stage starts 'cho_san_xuat'.
    Idempotent-ish: if the quote already has an order, returns that order id.
    Đại lý customers also get their sổ nợ charged here — chốt is the moment a
    dealer owes for the job, so the debt_entries ledger gets a 'charge' for the
    order's VAT-inclusive value (+ an offsetting 'payment' if a cọc was already
    recorded), same append-only-ledger contract as add_debt_entry."""
    q = get_quote(quote_id)
    if not q:
        return None
    if q.get("order_id"):
        return q["order_id"]
    product = q["product"] if q["product"] in ("nhom_kinh", "cua_cuon", "cua_keo") else "khac"
    oid = create_order(q["customer_id"], product, q.get("description") or "",
                       q.get("value_vnd"), q.get("install_date") or "", 24, quote_id,
                       note=q.get("note") or "", apply_vat=bool(q.get("apply_vat", 1)),
                       lam_tron=q.get("lam_tron") or "")
    link_quote_order(quote_id, oid)
    snapshot_order_items_from_quote(oid, quote_id)
    if q.get("deposit_vnd") and q.get("customer_type") != "DL":
        # carry the báo giá's đặt cọc as the order's first payment — KH only;
        # ĐL money is tracked in debt_entries below (the order page shows no
        # payment block for dealers, and daily_report/settlements count KH
        # order_payments + ĐL debt_entries, so a dealer row here would be a
        # phantom that double-counts the cọc)
        add_order_payment(oid, "coc", q["deposit_vnd"], note="Cọc từ báo giá")
    if q.get("customer_type") == "DL":
        order_value = get_order(oid)["value_vnd"]
        if order_value:
            add_debt_entry(q["customer_id"], "charge", order_value,
                           note=f"Đơn hàng #{oid}", order_id=oid)
            if q.get("deposit_vnd"):
                add_debt_entry(q["customer_id"], "payment", q["deposit_vnd"],
                               note="Cọc từ báo giá", order_id=oid)
    return oid


# ------------------------------------------------- order items (hạng mục hóa đơn)

def order_items_for(order_id: int) -> list:
    # id breaks the tie a cửa and its phụ kiện share on sort_order: the cửa
    # is always inserted first, so its rows follow it.
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY sort_order, id", (order_id,)
        ).fetchall()
    return [_item(r) for r in rows]


def _insert_phu_kien(db: sqlite3.Connection, order_id: int, parent_id: int, sort: int,
                     lines: list) -> None:
    """A cửa's phụ kiện as invoice rows under it: same sort_order as the cửa,
    parent_id pointing at it. ``lines`` are pricing.clean_phu_kien lines."""
    db.executemany(
        "INSERT INTO order_items (order_id, product, description, so_luong, don_gia, "
        "thanh_tien, sort_order, parent_id) VALUES (?, 'khac', ?, ?, ?, ?, ?, ?)",
        [(order_id, x["ten"], x["sl"], x["gia"], x["thanh_tien"], sort, parent_id)
         for x in lines],
    )


def order_item_phu_kien(item_id: int) -> list:
    """One đơn hàng cửa's phụ kiện rows as clean lines [{ten, sl, gia, thanh_tien}]
    — prefills the Sửa cửa form."""
    with _connect() as db:
        rows = db.execute(
            "SELECT description, so_luong, don_gia, thanh_tien FROM order_items "
            "WHERE parent_id = ? ORDER BY id", (item_id,)
        ).fetchall()
    return pricing.clean_phu_kien([
        {"ten": r["description"], "sl": r["so_luong"],
         "gia": r["don_gia"] if r["don_gia"] is not None else r["thanh_tien"] // max(1, r["so_luong"])}
        for r in rows])


def set_order_item_phu_kien(item_id: int, lines: list) -> bool:
    """Replace a đơn hàng cửa's phụ kiện with ``lines`` (the Sửa cửa / Thêm cửa
    form posts the whole list). Unchanged lines are left alone, so re-saving a
    cửa for its màu doesn't reset the phụ kiện's đã-làm ticks."""
    new = pricing.clean_phu_kien(lines)
    with _connect() as db:
        r = db.execute("SELECT order_id, sort_order FROM order_items WHERE id = ?",
                       (item_id,)).fetchone()
        if not r:
            return False
    if [(x["ten"], x["sl"], x["gia"]) for x in order_item_phu_kien(item_id)] == \
            [(x["ten"], x["sl"], x["gia"]) for x in new]:
        return True
    with _connect() as db:
        db.execute("DELETE FROM order_items WHERE parent_id = ?", (item_id,))
        _insert_phu_kien(db, r["order_id"], item_id, r["sort_order"], new)
    recompute_order_value(r["order_id"], f"Sửa hạng mục đơn hàng #{r['order_id']}")
    return True


def add_order_item(order_id: int, description: str = "", thanh_tien: int = 0, so_luong: int = 1,
                   don_gia: Optional[int] = None, product: str = "khac", cong_nghe: str = "",
                   mau: str = "", ngang_mm: Optional[int] = None, cao_mm: Optional[int] = None,
                   mau_sac: str = "", is_manual_price: bool = True, ghi_chu: str = "",
                   khoa: str = "", sync_so_no: bool = True, *, ray_mang: str | None = None) -> int:
    with _connect() as db:
        next_sort = db.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 AS n FROM order_items WHERE order_id = ?",
            (order_id,),
        ).fetchone()["n"]
        cur = db.execute(
            "INSERT INTO order_items (order_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
            "mau_sac, ghi_chu, description, so_luong, don_gia, thanh_tien, is_manual_price, "
            "sort_order, khoa, ray_mang) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (order_id, product, cong_nghe or None, mau or None, ngang_mm, cao_mm,
             mau_sac or None, (ghi_chu or "").strip() or None, (description or "").strip() or None,
             so_luong, don_gia, thanh_tien, int(is_manual_price), next_sort,
             _khoa(product, khoa), _ray_mang(product, ray_mang)),
        )
        item_id = cur.lastrowid
    recompute_order_value(order_id, f"Sửa hạng mục đơn hàng #{order_id}" if sync_so_no else "")
    return item_id


def get_order_item(item_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute("SELECT * FROM order_items WHERE id = ?", (item_id,)).fetchone()
    return _item(r) if r else None


def update_order_item_door(item_id: int, product: str, cong_nghe: str, mau: str,
                           ngang_mm: int, cao_mm: int, thanh_tien: int,
                           is_manual_price: bool, ghi_chu: str = "", so_luong: int = 1,
                           mau_sac: str = "", khoa: str = "", *, ray_mang: str | None = None) -> bool:
    """Re-spec a door line on an đơn hàng with the full calculator (loại cửa,
    mẫu, kích thước → giá), mirroring update_quote_item for order_items. A line
    can be several identical doors (a đại lý ordering 5 of the same), so don_gia
    holds the per-door price and thanh_tien the line total — exactly the pair
    the hóa đơn's Đơn giá/Thành tiền columns print. Reprices the order via
    recompute_order_value. Leaves description NULL so the door spec (not a
    free-text label) drives the row — matches how chốt snapshots door lines."""
    so_luong = max(1, so_luong)
    with _connect() as db:
        r = db.execute("SELECT order_id FROM order_items WHERE id = ?", (item_id,)).fetchone()
        if not r:
            return False
        order_id = r["order_id"]
        db.execute(
            "UPDATE order_items SET product=?, cong_nghe=?, mau=?, ngang_mm=?, cao_mm=?, "
            "mau_sac=?, ghi_chu=?, description=NULL, so_luong=?, don_gia=?, thanh_tien=?, "
            "is_manual_price=?, khoa=?, ray_mang=CASE WHEN ? THEN ray_mang ELSE ? END WHERE id=?",
            (product, cong_nghe or None, mau or None, ngang_mm, cao_mm,
             (mau_sac or "").strip() or None,
             (ghi_chu or "").strip() or None, so_luong, thanh_tien // so_luong, thanh_tien,
             int(is_manual_price), _khoa(product, khoa), product == "cua_keo" and ray_mang is None,
             _ray_mang(product, ray_mang), item_id),
        )
    recompute_order_value(order_id, f"Sửa hạng mục đơn hàng #{order_id}")
    return True


def update_order_item(item_id: int, description: str, so_luong: int, thanh_tien: int,
                      don_gia: Optional[int] = None, mau_sac: str = "") -> bool:
    """Invoice-line edit: label/qty/price/màu sắc. Door spec columns (product,
    kích thước, mẫu) stay as snapshotted — respec goes through sua-cua."""
    with _connect() as db:
        r = db.execute("SELECT order_id FROM order_items WHERE id = ?", (item_id,)).fetchone()
        if not r:
            return False
        order_id = r["order_id"]
        db.execute(
            "UPDATE order_items SET description=?, so_luong=?, don_gia=?, thanh_tien=?, mau_sac=? "
            "WHERE id=?",
            ((description or "").strip() or None, so_luong, don_gia, thanh_tien,
             (mau_sac or "").strip() or None, item_id),
        )
    recompute_order_value(order_id, f"Sửa hạng mục đơn hàng #{order_id}")
    return True


def delete_order_item(item_id: int) -> None:
    """Delete one line; a cửa takes its phụ kiện with it, so they can't stay
    billed under no cửa."""
    with _connect() as db:
        r = db.execute("SELECT order_id FROM order_items WHERE id = ?", (item_id,)).fetchone()
        if not r:
            return
        order_id = r["order_id"]
        db.execute("DELETE FROM order_items WHERE id = ? OR parent_id = ?", (item_id, item_id))
    recompute_order_value(order_id, f"Sửa hạng mục đơn hàng #{order_id}")


# VAT applied to order totals. Quotes stay pre-VAT (recompute_quote_derived_fields);
# an order's value_vnd is the amount the customer actually owes — it matches the
# báo giá's TỔNG CỘNG and the hóa đơn's Tổng tiền, so the đơn hàng price and còn nợ
# (both derived from value_vnd) already include VAT — unless the job was billed
# không VAT (orders.apply_vat = 0), in which case value_vnd is the bare subtotal.
# The rate itself lives in pricing.vat_amount().


def recompute_order_value(order_id: int, ledger_note: str = "") -> None:
    """Once an order has invoice lines, value_vnd = SUM(thanh_tien) + VAT (0đ of
    it when apply_vat is off), làm tròn by orders.lam_tron (pricing.tong_tien)
    — the total the customer owes (mirrors the báo giá
    TỔNG CỘNG and the hóa đơn Tổng tiền; per-line thanh_tien stay pre-VAT). Zero
    items = legacy/lump order — leave value_vnd untouched.

    ``ledger_note`` marks a change after chốt (hạng mục, VAT, làm tròn): a đại lý
    đơn in sổ nợ was charged its old value, so the difference goes on the ledger
    as an offsetting entry under that note — the ledger is append-only, like a
    paper sổ nợ. A đại lý đơn not in its sổ yet (a việc's Tính tiền, chốt while
    the khách was KH) goes in whole (ghi_so_no). Chốt and the startup backfills
    pass none: chốt charges the full value itself."""
    with _connect() as db:
        r = db.execute(
            "SELECT COUNT(*) AS n, COALESCE(SUM(i.thanh_tien), 0) AS total, "
            "(SELECT apply_vat FROM orders WHERE id = ?) AS apply_vat, "
            "(SELECT lam_tron FROM orders WHERE id = ?) AS lam_tron, "
            "(SELECT COALESCE(value_vnd, 0) FROM orders WHERE id = ?) AS before "
            "FROM order_items i WHERE i.order_id = ?",
            (order_id, order_id, order_id, order_id),
        ).fetchone()
        if not r["n"]:
            return
        value = pricing.tong_tien(r["total"], bool(r["apply_vat"]), r["lam_tron"])[2]
        db.execute(
            "UPDATE orders SET value_vnd = ?, updated_at = datetime('now') WHERE id = ?",
            (value, order_id),
        )
        dl = ledger_note and value != r["before"] and db.execute(
            "SELECT o.customer_id FROM orders o JOIN customers c ON c.id = o.customer_id "
            f"WHERE o.id = ? AND c.type = 'DL' AND {_IN_SO_NO}", (order_id,)).fetchone()
    if dl:
        delta = value - r["before"]
        add_debt_entry(dl["customer_id"], "charge" if delta > 0 else "payment", abs(delta),
                       note=ledger_note, order_id=order_id)
    if ledger_note:  # a change after chốt — the locked báo giá follows the đơn
        ghi_so_no(order_id)
        sync_quote_from_order(order_id)


# A đơn's price cut after chốt goes into sổ nợ as a 'payment' under one of these notes
# (the ledger_note its callers pass above): it lowers what the đại lý owes, yet no money
# came in, so Đã thu, báo cáo, Sổ Thu Chi (/api/thu) and "trả lần cuối" leave it out
# (05/12/2026: 21.017.000đ of VAT / làm tròn cuts had been read as tiền thu).
DIEU_CHINH_NOTES = ("Sửa hạng mục đơn hàng #", "Điều chỉnh VAT đơn hàng #", "Làm tròn đơn hàng #")
_TIEN_VAO = ("e.entry_type = 'payment' AND NOT ("
             + " OR ".join(f"COALESCE(e.note, '') LIKE '{p}%'" for p in DIEU_CHINH_NOTES) + ")")


def sync_quote_from_order(order_id: int) -> None:
    """Mirror a đơn hàng's hạng mục back onto its báo giá, so the two never
    drift (Hughie, 02/12/2026: đơn #138 was re-measured to 3.5tr while BG-0141
    still read 5tr). After chốt the báo giá is locked (_reject_if_ordered), so
    the đơn is the one source of truth: cửa lines (anything with kích thước)
    become quote_items with their phụ kiện rows as phu_kien; lines without kích
    thước become free-form chi phí khác in quotes.accessories. VAT and làm tròn
    follow too, so both pages print the same Tổng. Legacy lump orders (no
    hạng mục) are left alone."""
    with _connect() as db:
        o = db.execute("SELECT quote_id, apply_vat, lam_tron FROM orders WHERE id = ?",
                       (order_id,)).fetchone()
        # mid-chốt create_order's placeholder line runs before link_quote_order —
        # the báo giá isn't the đơn's yet, and must not be overwritten by it
        if not o or not o["quote_id"] or not db.execute(
                "SELECT 1 FROM quotes WHERE id = ? AND order_id = ?",
                (o["quote_id"], order_id)).fetchone():
            return
        rows = [dict(r) for r in db.execute(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY sort_order, id", (order_id,))]
        if not rows:
            return
        kids: dict = {}
        for r in rows:
            if r["parent_id"]:
                kids.setdefault(r["parent_id"], []).append(r)
        doors, extras = [], []
        for r in rows:
            if r["parent_id"]:
                continue
            if r["ngang_mm"] and r["cao_mm"]:
                doors.append(r)
                continue
            sl = max(1, r["so_luong"] or 1)
            gia = r["don_gia"] if r["don_gia"] is not None and r["don_gia"] * sl == r["thanh_tien"] \
                else None
            if gia is None:  # don_gia doesn't multiply out — keep the exact line total
                sl, gia = 1, r["thanh_tien"]
            ten = (r["description"] or r["cong_nghe"] or "Chi phí khác").replace(",", " ").strip()
            extras.append(f"{ten} x{sl} ={gia}")
        qid = o["quote_id"]
        # báo cáo reads a won quote's updated_at as its chốt date — keep it
        chot_at = db.execute("SELECT updated_at FROM quotes WHERE id = ?", (qid,)).fetchone()
        db.execute("DELETE FROM quote_items WHERE quote_id = ?", (qid,))
        for sort, r in enumerate(doors):
            pk = [{"ten": k["description"], "sl": k["so_luong"],
                   "gia": k["don_gia"] if k["don_gia"] is not None
                   else k["thanh_tien"] // max(1, k["so_luong"] or 1)}
                  for k in kids.get(r["id"], [])]
            db.execute(
                "INSERT INTO quote_items (quote_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
                "mau_sac, ghi_chu, so_luong, phu_kien, khoa, ray_mang, thanh_tien, is_manual_price, sort_order) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qid, r["product"],
                 (r["description"] or r["cong_nghe"]) if r["product"] == "khac" else r["cong_nghe"],
                 r["mau"], r["ngang_mm"], r["cao_mm"], r["mau_sac"], r["ghi_chu"],
                 max(1, r["so_luong"] or 1), pricing.encode_phu_kien(pk), r["khoa"], r["ray_mang"],
                 r["thanh_tien"], int(r["is_manual_price"] or 0), sort),
            )
        db.execute("UPDATE quotes SET accessories = ?, apply_vat = ?, lam_tron = ? WHERE id = ?",
                   (", ".join(extras) or None, o["apply_vat"], o["lam_tron"], qid))
    recompute_quote_derived_fields(qid)
    if chot_at:
        with _connect() as db:
            db.execute("UPDATE quotes SET updated_at = ? WHERE id = ?", (chot_at["updated_at"], qid))


def snapshot_order_items_from_quote(order_id: int, quote_id: int) -> None:
    """Copy the won quote's line items onto the order as invoice lines — each
    cửa followed by its own phụ kiện (parent_id), then the báo giá-level phụ
    kiện / chi phí khác — so the đơn hàng keeps per-door detail even if the
    quote is edited later. DELETE-then-insert = idempotent (re-chốt, startup
    backfill). Quick quotes (no items, lump value_vnd) become one generic line."""
    q = get_quote(quote_id)
    if not q:
        return
    items = quote_items_for(quote_id)
    phukien = pricing.phukien_line_items(q.get("accessories") or "", items,
                                         q.get("customer_type") or "KH")
    with _connect() as db:
        db.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
        sort = 0
        for it in items:
            # so_luong rides across so a "5 cửa giống nhau" quote line stays one
            # ×5 invoice line; don_gia is the per-door price the hóa đơn prints.
            sl = max(1, it.get("so_luong") or 1)
            cur = db.execute(
                "INSERT INTO order_items (order_id, product, cong_nghe, mau, ngang_mm, cao_mm, "
                "mau_sac, ghi_chu, so_luong, don_gia, thanh_tien, is_manual_price, sort_order, khoa, ray_mang) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (order_id, it["product"], it["cong_nghe"], it["mau"], it["ngang_mm"],
                 it["cao_mm"], it["mau_sac"], it["ghi_chu"], sl,
                 it["thanh_tien"] // sl, it["thanh_tien"], it["is_manual_price"], sort,
                 it.get("khoa"), it.get("ray_mang")),
            )
            _insert_phu_kien(db, order_id, cur.lastrowid, sort, pricing.phu_kien_of(it))
            sort += 1
        for p in phukien:
            db.execute(
                "INSERT INTO order_items (order_id, product, description, so_luong, don_gia, "
                "thanh_tien, sort_order) VALUES (?, 'khac', ?, ?, ?, ?, ?)",
                (order_id, p["name"], p["qty"], p["unit_cost"], p["total"], sort),
            )
            sort += 1
        if not items and not phukien and q.get("value_vnd"):
            # Legacy quick quote: a lump value_vnd with nothing itemised. Must also
            # check phukien — a phụ-kiện-only quote has no cửa but its value_vnd is
            # exactly the phụ kiện just inserted above, so adding the lump line too
            # billed the accessories twice (2.9tr -> 5.8tr, 6.38tr after VAT).
            db.execute(
                "INSERT INTO order_items (order_id, product, description, so_luong, don_gia, "
                "thanh_tien, is_manual_price, sort_order) VALUES (?, 'khac', ?, 1, ?, ?, 1, 0)",
                (order_id, (q.get("description") or "").strip() or "Đơn hàng",
                 q["value_vnd"], q["value_vnd"]),
            )
    recompute_order_value(order_id)


# ------------------------------------------------- order payments (thanh toán)

def add_order_payment(order_id: int, kind: str = "thanh_toan", amount_vnd: int = 0,
                      pay_date: str = "", method: str = "", note: str = "",
                      ref: Optional[str] = None) -> int:
    """Record a cọc/thanh toán against an order. Balance is derived at read time
    (value_vnd - SUM payments), same contract as dealer_balance()."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO order_payments (order_id, kind, amount_vnd, pay_date, method, note, ref) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (order_id, kind, amount_vnd, pay_date or today_vn(),
             (method or "").strip() or None, (note or "").strip() or None, ref),
        )
        return cur.lastrowid


def order_payments_for(order_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM order_payments WHERE order_id = ? ORDER BY pay_date, id",
            (order_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def order_paid(order_id: int) -> int:
    with _connect() as db:
        r = db.execute(
            "SELECT COALESCE(SUM(amount_vnd), 0) AS paid FROM order_payments WHERE order_id = ?",
            (order_id,),
        ).fetchone()
    return r["paid"]


def delete_order_payment(payment_id: int, order_id: Optional[int] = None) -> bool:
    """Remove a cọc/thanh toán entry — reopens a KH order that was marked paid
    by mistake. Balance is derived, so deleting the payment restores the
    outstanding balance (the reverse of add_order_payment). With order_id the
    delete only touches that đơn's payment, as delete_debt_entry does per dealer."""
    with _connect() as db:
        if order_id is None:
            cur = db.execute("DELETE FROM order_payments WHERE id = ?", (payment_id,))
        else:
            cur = db.execute("DELETE FROM order_payments WHERE id = ? AND order_id = ?",
                             (payment_id, order_id))
        return cur.rowcount > 0


def update_order_payment(payment_id: int, order_id: int, kind: str, amount_vnd: int,
                         pay_date: str, method: str = "", note: str = "") -> bool:
    """Sửa một khoản cọc / thanh toán typed wrong (số tiền, ngày, hình thức). Scoped
    to the đơn. Thu Chi reads these rows live over /api/thu and keeps no copy, so
    the fix shows there too; a Thu Chi row keeps its ref."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE order_payments SET kind = ?, amount_vnd = ?, pay_date = ?, method = ?, note = ? "
            "WHERE id = ? AND order_id = ?",
            (kind, amount_vnd, pay_date, (method or "").strip() or None,
             (note or "").strip() or None, payment_id, order_id),
        )
        return cur.rowcount > 0


_ORDER_STAGES = ("cho_san_xuat", "dang_san_xuat", "dang_lap")


def set_order_stage(order_id: int, stage: str) -> bool:
    """Reaching đã lắp đặt/đã giao stamps ngày lắp = today when it's blank (or a
    plan still in the future — it can't have been installed tomorrow). Bảo hành,
    xin đánh giá, bảo trì 6T and Khách lẻ còn nợ all key off install_date, so a
    đơn marked đã giao without one silently dropped out of every follow-up."""
    if stage not in _ORDER_STAGES:
        raise ValueError(f"unknown stage: {stage}")
    today = today_vn()
    with _connect() as db:
        old = db.execute("SELECT customer_id, stage FROM orders WHERE id = ?", (order_id,)).fetchone()
        cur = db.execute(
            "UPDATE orders SET stage = ?, updated_at = datetime('now'), "
            "install_date = CASE WHEN ? = 'dang_lap' AND (install_date IS NULL OR install_date > ?) "
            "                    THEN ? ELSE install_date END "
            "WHERE id = ?",
            (stage, stage, today, today, order_id),
        )
    ok = cur.rowcount > 0
    if ok and old:
        add_touch(old["customer_id"], "trang_thai", f"{old['stage']} → {stage}", order_id=order_id)
    return ok


def set_order_urgent(order_id: int, urgent: bool) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE orders SET urgent = ?, "
            "urgent_at = CASE WHEN ? THEN datetime('now') ELSE NULL END, "
            "updated_at = datetime('now') WHERE id = ?",
            (1 if urgent else 0, 1 if urgent else 0, order_id),
        )
        return cur.rowcount > 0


_ORDER_SELECT = (
    # address = where this đơn is lắp đặt (its own dia_chi, else the khách's);
    # customer_address = the khách's own, for documents addressed to the buyer.
    "SELECT o.*, c.name AS customer_name, c.phone, c.zalo_phone, "
    "COALESCE(o.dia_chi, c.address) AS address, c.address AS customer_address, "
    "c.email, c.type AS customer_type, "
    "date(o.created_at, '+7 hours') AS chot_date, "  # created_at is UTC; +7h = VN calendar day
    "CASE WHEN o.install_date IS NOT NULL "
    "     THEN date(o.install_date, '+' || o.warranty_months || ' months') END AS expiry_date, "
    "(SELECT COALESCE(SUM(amount_vnd), 0) FROM order_payments p WHERE p.order_id = o.id) AS paid_vnd, "
    "COALESCE(o.value_vnd, 0) - "
    "  (SELECT COALESCE(SUM(amount_vnd), 0) FROM order_payments p WHERE p.order_id = o.id) AS balance_vnd "
    "FROM orders o JOIN customers c ON c.id = o.customer_id"
)


def get_order(order_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute(_ORDER_SELECT + " WHERE o.id = ?", (order_id,)).fetchone()
    return dict(r) if r else None


def delete_order(order_id: int) -> bool:
    """Xóa đơn hàng — purges everything that belongs to the order (hạng mục,
    thanh toán, sửa chữa, digest entries) and marks the originating báo giá
    'Mất' (lost, unlinked) so it drops out of the active pipeline instead of
    re-surfacing in 'Đã gửi' with chase nudges. Drag the Mất card back to re-open
    if the job comes back. Keeps the customer's lịch sử chăm sóc (touches) and
    any công nợ ledger entries — only detaches their dangling order_id reference."""
    with _connect() as db:
        o = db.execute("SELECT quote_id FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not o:
            return False
        if o["quote_id"]:
            db.execute(
                "UPDATE quotes SET status='lost', order_id=NULL, updated_at=datetime('now') WHERE id = ?",
                (o["quote_id"],),
            )
        db.execute("UPDATE touches SET order_id = NULL WHERE order_id = ?", (order_id,))
        db.execute("UPDATE debt_entries SET order_id = NULL WHERE order_id = ?", (order_id,))
        db.execute("UPDATE reminders SET order_id = NULL WHERE order_id = ?", (order_id,))  # việc → Tính tiền again
        db.execute("DELETE FROM service_calls WHERE order_id = ?", (order_id,))
        db.execute("DELETE FROM order_payments WHERE order_id = ?", (order_id,))
        db.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
        cur = db.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    return cur.rowcount > 0


# Display/filter order for a đơn's loại cửa mix — matches the Sổ đơn hàng chips.
_PRODUCT_ORDER = ("cua_cuon", "cua_keo", "nhom_kinh", "xingfa", "khac")


def _with_products(orders: list) -> list:
    """Attach ``products`` — every loại cửa the đơn actually contains — so the Sổ
    đơn hàng chips can file a mixed job under each of its types. orders.product is
    a single column that becomes 'khac' for anything mixed, which hid a cửa kéo +
    nhôm kính đơn from both chips at once.

    Only spec'd door lines count: phụ kiện lines carry product='khac' with a
    description, so counting those would drop every đơn in the book into Khác. No
    door lines at all (legacy lump đơn) → fall back to orders.product, so nothing
    that files correctly today moves."""
    if not orders:
        return orders
    with _connect() as db:
        rows = db.execute(
            "SELECT order_id, product FROM order_items WHERE description IS NULL "
            "GROUP BY order_id, product"
        ).fetchall()
    by_order = {}
    for r in rows:
        by_order.setdefault(r["order_id"], []).append(r["product"])
    for o in orders:
        found = by_order.get(o["id"]) or [o["product"]]
        o["products"] = sorted(found, key=lambda p: (_PRODUCT_ORDER.index(p)
                                                     if p in _PRODUCT_ORDER else 99, p))
    return orders


def orders_active() -> list:
    """Tiến độ (production) — orders not yet hoàn thành. Urgent (gấp) pinned to
    the top, then oldest chốt first (FIFO). The /don-hang view regroups these by
    ngày chốt and relies on this created_at-ASC order for within-day sequencing —
    the make-by-deadline ordering lives in orders_for_digest() instead."""
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + " WHERE o.stage != 'dang_lap' "
            "ORDER BY o.urgent DESC, o.created_at ASC, o.id ASC"
        ).fetchall()
    return _with_products([dict(r) for r in rows])


def orders_completed() -> list:
    """Đã lắp đặt/đã giao — archived out of the default Đơn hàng view, still
    fully viewable on demand (newest first)."""
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + " WHERE o.stage = 'dang_lap' ORDER BY o.updated_at DESC, o.id DESC"
        ).fetchall()
    return _with_products([dict(r) for r in rows])


def orders_for_customer(customer_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + " WHERE o.customer_id = ? ORDER BY o.id DESC", (customer_id,)
        ).fetchall()
    return _with_products([dict(r) for r in rows])


def set_order_install(order_id: int, install_date: str) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE orders SET install_date = ?, updated_at = datetime('now') WHERE id = ?",
            (install_date or None, order_id),
        )
        return cur.rowcount > 0


def set_order_note(order_id: int, note: str) -> bool:
    """Ghi chú sản xuất/lắp đặt — free-text, editable any time (đ/c hẻm, gọi
    trước, yêu cầu riêng). Carried from the báo giá on chốt; shown on the đơn
    hàng page and in the Zalo group 'viec' work list."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE orders SET note = ?, updated_at = datetime('now') WHERE id = ?",
            ((note or "").strip() or None, order_id),
        )
        return cur.rowcount > 0


def set_order_address(order_id: int, dia_chi: str) -> bool:
    """Địa chỉ lắp đặt of one đơn — an address or a pasted Google Maps / Zalo
    location link. Blank = back to the khách's own address."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE orders SET dia_chi = ?, updated_at = datetime('now') WHERE id = ?",
            ((dia_chi or "").strip() or None, order_id),
        )
        return cur.rowcount > 0


def set_order_vat(order_id: int, apply_vat: bool) -> bool:
    """Flip có/không xuất VAT after chốt. value_vnd is re-derived from the invoice
    lines, so còn nợ (KH) moves with it automatically.

    Đại lý are the delicate case: their sổ nợ was already charged the old
    VAT-inclusive value at chốt. debt_entries is append-only (a paper ledger),
    so the difference is corrected with an offsetting entry rather than editing
    the original charge — dropping VAT posts a 'payment', adding it posts a
    'charge' (recompute_order_value). Returns False when the flag is already at
    the requested value."""
    o = get_order(order_id)
    if not o or bool(o.get("apply_vat", 1)) == bool(apply_vat):
        return False
    with _connect() as db:
        db.execute(
            "UPDATE orders SET apply_vat = ?, updated_at = datetime('now') WHERE id = ?",
            (1 if apply_vat else 0, order_id),
        )
        # Keep the originating báo giá in sync — its Xuất Excel re-export reads
        # quotes.apply_vat, so without this a chốt order toggled to không-VAT
        # still prints VAT on the báo giá xlsx (they'd disagree).
        if o.get("quote_id"):
            # Not updated_at: báo cáo reads a won quote's updated_at as its chốt date.
            db.execute("UPDATE quotes SET apply_vat = ? WHERE id = ?",
                       (1 if apply_vat else 0, o["quote_id"]))
    recompute_order_value(order_id, f"Điều chỉnh VAT đơn hàng #{order_id}")
    return True


def set_quote_lam_tron(quote_id: int, lam_tron: str) -> bool:
    """Làm tròn tổng tiền of a báo giá before chốt ('' = không làm tròn).
    Nothing to recompute — value_vnd stays the pre-VAT Cộng tiền hàng; the
    summary, xlsx, biên nhận and hợp đồng round through pricing.tong_tien."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE quotes SET lam_tron = ?, updated_at = datetime('now') WHERE id = ?",
            (pricing.lam_tron_hop_le(lam_tron) or None, quote_id),
        )
        return cur.rowcount > 0


def set_order_lam_tron(order_id: int, lam_tron: str) -> bool:
    """Làm tròn tổng tiền after chốt — same contract as set_order_vat: value_vnd
    (and so a khách lẻ's còn nợ) is re-derived, the báo giá follows so its
    re-exported xlsx agrees, and a đại lý's sổ nợ gets the difference as an
    offsetting entry (the ledger is append-only). False when nothing changed."""
    o = get_order(order_id)
    mode = pricing.lam_tron_hop_le(lam_tron) or None
    if not o or (o.get("lam_tron") or None) == mode:
        return False
    with _connect() as db:
        db.execute("UPDATE orders SET lam_tron = ?, updated_at = datetime('now') WHERE id = ?",
                   (mode, order_id))
        if o.get("quote_id"):
            # Not updated_at: báo cáo reads a won quote's updated_at as its chốt date.
            db.execute("UPDATE quotes SET lam_tron = ? WHERE id = ?", (mode, o["quote_id"]))
    recompute_order_value(order_id, f"Làm tròn đơn hàng #{order_id}")
    return True


# --------------------------------------------------- Zalo group bot digest

def orders_for_digest(today: str = "") -> list:
    """Every đơn hàng still chờ sản xuất — the numbered "viec" list the xưởng
    works off, and what "xong <N>" resolves against. Deliberately NOT gated on
    install_date: a job with no ngày lắp yet still has to be made, and the old
    "urgent or due within a day" filter meant those jobs never appeared in the
    group at all. Urgent (gấp) pinned to the top, then soonest ngày lắp first
    (undated last) so the make queue follows the deadline."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + " WHERE o.stage = 'cho_san_xuat' "
            "ORDER BY o.urgent DESC, o.install_date IS NULL, o.install_date ASC, o.id ASC"
        ).fetchall()
    return [dict(r) for r in rows]


def orders_install_due(today: str = "") -> list:
    """Hôm nay section H: jobs whose ngày lắp is today or already past and that
    aren't đã lắp đặt yet. The Hôm nay board was built entirely from care/debt
    follow-ups, so a đơn hàng scheduled to install today showed on /don-hang
    under "HÔM NAY" while Hôm nay itself reported "không có việc cần làm".
    Overdue first — a missed install is the most pressing thing on the page."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + " WHERE o.stage != 'dang_lap' "
            "AND o.install_date IS NOT NULL AND o.install_date <= ? "
            "ORDER BY o.install_date ASC, o.urgent DESC, o.id ASC",
            (today,),
        ).fetchall()
    return [dict(r) for r in rows]


def orders_install_upcoming(today: str = "", days: int = 7) -> list:
    """Hôm nay "Sắp lắp đặt · 7 ngày tới": đơn whose ngày lắp falls in the next ``days`` days
    (after today — today and overdue are orders_install_due), soonest first,
    each with made_n / items_n hạng mục so the board shows whether the xưởng
    will be ready in time."""
    today = today or today_vn()
    with _connect() as db:
        rows = [dict(r) for r in db.execute(
            _ORDER_SELECT + " WHERE o.stage != 'dang_lap' "
            "AND o.install_date > ? AND o.install_date <= date(?, '+' || ? || ' days') "
            "ORDER BY o.install_date ASC, o.urgent DESC, o.id ASC",
            (today, today, days),
        ).fetchall()]
    for o in rows:
        o["made_n"], o["items_n"] = item_make_counts(o["id"])
    return rows


def items_to_make(order_id: int) -> list:
    """Hạng mục of an order still to be produced, in the order they're printed.
    The group numbers hạng mục by their place in order_items_for (made ones too),
    so "138.2" stays the same cửa however many are ticked off before it."""
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM order_items WHERE order_id = ? AND made_at IS NULL "
            "ORDER BY sort_order, id",
            (order_id,),
        ).fetchall()
    return [_item(r) for r in rows]


def set_item_made(item_id: int, made: bool = True) -> bool:
    """Tick/untick one hạng mục. Stage transitions are the caller's business —
    marking a cửa produced is not the same event as the đơn moving to đang sản
    xuất, and un-ticking must never drag a stage backwards on its own."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE order_items SET made_at = ? WHERE id = ?",
            (datetime.now(_TZ).strftime("%Y-%m-%d %H:%M:%S") if made else None, item_id),
        )
        return cur.rowcount > 0


def set_all_items_made(order_id: int) -> None:
    """Bare "xong <N>" — the whole đơn was made in one go, so nothing is left
    outstanding on the tick list."""
    with _connect() as db:
        db.execute(
            "UPDATE order_items SET made_at = ? WHERE order_id = ? AND made_at IS NULL",
            (datetime.now(_TZ).strftime("%Y-%m-%d %H:%M:%S"), order_id),
        )


def item_make_counts(order_id: int) -> tuple:
    """(đã xong, tổng) hạng mục — drives the "đã xong 1/3" line in the group and
    the tick list on the đơn hàng page."""
    with _connect() as db:
        r = db.execute(
            "SELECT COUNT(*) AS total, COUNT(made_at) AS done FROM order_items WHERE order_id = ?",
            (order_id,),
        ).fetchone()
    return r["done"], r["total"]


_ORDER_FLAGS = {"checkin_done_at", "expiry_notified_at", "review_requested_at"}
# Only these two flags get a touch entry (SIMPLIFY-PLAN.md instrumentation
# list) — expiry_notified_at ("da-nhan-bh") isn't in scope.
_FLAG_TOUCH_KIND = {"checkin_done_at": "bao_tri", "review_requested_at": "danh_gia"}


def set_order_flag(order_id: int, flag: str) -> bool:
    """Dismiss a Today nudge (✔ buttons). ``flag`` must be a known column."""
    if flag not in _ORDER_FLAGS:
        raise ValueError(f"unknown order flag: {flag}")
    with _connect() as db:
        cur = db.execute(
            f"UPDATE orders SET {flag} = datetime('now'), updated_at = datetime('now') WHERE id = ?",
            (order_id,),
        )
        ok = cur.rowcount > 0
        row = None
        if ok and flag in _FLAG_TOUCH_KIND:
            row = db.execute("SELECT customer_id FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row:
        add_touch(row["customer_id"], _FLAG_TOUCH_KIND[flag], "", order_id=order_id)
    return ok


def orders_checkin_due(today: str = "") -> list:
    """Hôm nay section B: installed >= CHECKIN_MONTHS ago, warranty still live."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + """
            WHERE o.install_date IS NOT NULL AND o.checkin_done_at IS NULL
              AND date(o.install_date, '+' || ? || ' months') <= ?
              AND date(o.install_date, '+' || o.warranty_months || ' months') >= ?
            ORDER BY o.install_date
            """,
            (CHECKIN_MONTHS, today, today),
        ).fetchall()
    return [dict(r) for r in rows]


def orders_expiring(today: str = "") -> list:
    """Hôm nay section C: warranty expiry within the next EXPIRY_WARN_DAYS."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + """
            WHERE o.install_date IS NOT NULL AND o.expiry_notified_at IS NULL
              AND date(o.install_date, '+' || o.warranty_months || ' months')
                  BETWEEN ? AND date(?, '+' || ? || ' days')
            ORDER BY expiry_date
            """,
            (today, today, EXPIRY_WARN_DAYS),
        ).fetchall()
    return [dict(r) for r in rows]


def orders_review_due(today: str = "") -> list:
    """Hôm nay section F: KH order installed within the last REVIEW_ASK_DAYS.
    Gated on stage = 'dang_lap' (đã lắp đặt/đã giao) — asking for a review
    before the cửa is actually on the wall reads as tone-deaf, so the nudge
    only enters the queue once the job reaches the terminal stage. An
    install_date alone is just a plan; the stage is the confirmation."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + """
            WHERE o.install_date IS NOT NULL AND o.review_requested_at IS NULL
              AND c.type = 'KH' AND o.stage = 'dang_lap'
              AND julianday(?) - julianday(o.install_date) BETWEEN 0 AND ?
            ORDER BY o.install_date DESC
            """,
            (today, REVIEW_ASK_DAYS),
        ).fetchall()
    return [dict(r) for r in rows]


def orders_debt_due(today: str = "") -> list:
    """Hôm nay section G: KH orders installed >= KH_DEBT_DAYS ago that still
    carry a balance (value_vnd - payments > 0). Auto-clears once paid in full —
    no dismiss flag. Dealers (ĐL) are handled by the công nợ ledger, not here."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + """
            WHERE c.type = 'KH' AND o.install_date IS NOT NULL
              AND julianday(?) - julianday(o.install_date) >= ?
              AND COALESCE(o.value_vnd, 0) - (
                    SELECT COALESCE(SUM(amount_vnd), 0) FROM order_payments p WHERE p.order_id = o.id
                  ) > 0
            ORDER BY o.install_date
            """,
            (today, KH_DEBT_DAYS),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- service calls

def add_service_call(order_id: int, issue: str, resolution: str = "", call_date: str = "") -> int:
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO service_calls (order_id, call_date, issue, resolution) VALUES (?, ?, ?, ?)",
            (order_id, call_date or today_vn(), issue.strip(), resolution.strip() or None),
        )
        return cur.lastrowid


def service_calls_for_order(order_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM service_calls WHERE order_id = ? ORDER BY call_date DESC, id DESC",
            (order_id,),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- reminders

def create_reminder(customer_id: int, due_date: str, note: str,
                    due_time: str = "", dia_chi: str = "") -> int:
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO reminders (customer_id, due_date, note, due_time, dia_chi) "
            "VALUES (?, ?, ?, ?, ?)",
            (customer_id, due_date, note.strip(), due_time or None, dia_chi.strip() or None),
        )
        return cur.lastrowid


_PAID_MEDIUMS = {"cpc", "ppc", "paid", "paidsearch", "paid_social", "paid-social"}


def attribution_from_utm(utm_source: str = "", utm_medium: str = "",
                         utm_campaign: str = "") -> tuple[str, str]:
    """Map a web lead's utm tags to (source, source_detail).

    ``source`` stays the coarse channel the staff dropdown already uses, so the
    existing CHECK constraint and SOURCE_LABELS keep working untouched.
    ``source_detail`` is the precise machine attribution — it is the only thing
    that can tell a Google Ads click apart from an organic Google search, which
    is the whole question paid spend has to answer.

    Staff-entered customers never call this: a walk-in genuinely cannot say
    whether they saw the ad or the map pin, so asking them to guess would only
    manufacture false data. Web leads are the one path where the answer is known.
    """
    src = (utm_source or "").strip().lower()
    medium = (utm_medium or "").strip().lower()
    campaign = (utm_campaign or "").strip()[:60]
    paid = medium in _PAID_MEDIUMS

    if "google" in src:
        channel, detail = "google", "google_ads" if paid else "google_organic"
    elif src in {"facebook", "fb", "meta", "instagram", "ig"}:
        channel, detail = "facebook", "facebook_ads" if paid else "facebook_organic"
    elif "zalo" in src:
        channel, detail = "khac", "zalo"
    elif src:
        channel, detail = "khac", f"{src}_ads" if paid else src
    else:
        # No tags at all: the form was reached without a tagged link. We know it
        # came through the website and nothing more — don't invent a channel.
        channel, detail = "khac", "website"

    if campaign:
        detail = f"{detail}:{campaign}"
    return channel, detail


def add_web_lead(name: str, phone: str, area: str, need_label: str,
                 size: str = "", note: str = "", source: str = "khac",
                 source_detail: str = "website") -> int:
    """Public /yeu-cau form submission → lead customer + a due-today reminder,
    so the request surfaces in Hôm nay's Nhắc việc with no new UI. Reuses the
    existing customer when the phone is already known (a past customer asking
    again is exactly who we want to recognise, not duplicate).

    source/source_detail come from attribution_from_utm. On a repeat phone the
    original attribution is kept — first touch wins, and overwriting it would
    let a remarketing click steal credit from the campaign that found them."""
    existing = find_customer_by_phone(phone)
    if existing:
        cid = existing["id"]
    else:
        cid = create_customer(name, phone, type_="KH", source=source,
                              address=area, note="Từ form yêu cầu báo giá web",
                              stage="lead", source_detail=source_detail)
    detail = " · ".join(x for x in (need_label, size.strip(), note.strip()) if x)
    create_reminder(cid, today_vn(), f"📥 Form web: {detail}")
    start_lead_clock(cid)
    return cid


def rename_if_placeholder(customer_id: int, placeholder: str, new_name: str) -> bool:
    """The website's one-field "Ghi số Zalo" form sends no name, so the lead is
    created as `placeholder`. Once the Zalo bot finds the number, swap in the
    customer's Zalo display name — but never overwrite a name a person typed."""
    new_name = (new_name or "").strip()[:80]
    if not new_name:
        return False
    with _connect() as db:
        cur = db.execute(
            "UPDATE customers SET name = ? WHERE id = ? AND name = ?",
            (new_name, customer_id, placeholder),
        )
        return cur.rowcount > 0


def mark_reminder_done(reminder_id: int) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE reminders SET done_at = datetime('now') WHERE id = ? AND done_at IS NULL",
            (reminder_id,),
        )
        ok = cur.rowcount > 0
        row = db.execute(
            "SELECT customer_id, note FROM reminders WHERE id = ?", (reminder_id,)
        ).fetchone() if ok else None
    if ok and row:
        add_touch(row["customer_id"], "nhac_xong", row["note"] or "")
    return ok


def reminders_due(today: str = "") -> list:
    """Hôm nay section E: manual reminders due today or overdue. Timed ones are
    việc and live in their own column (viec_open)."""
    today = today or today_vn()
    with _connect() as db:
        rows = db.execute(
            "SELECT r.*, c.name AS customer_name, c.phone, c.zalo_phone "
            "FROM reminders r JOIN customers c ON c.id = r.customer_id "
            "WHERE r.done_at IS NULL AND r.due_time IS NULL AND r.due_date <= ? "
            "ORDER BY r.due_date",
            (today,),
        ).fetchall()
    return [dict(r) for r in rows]


# A việc is a reminders row with a giờ hẹn. address = where it is (its own
# dia_chi, else the khách's); don_vnd = its đơn's total once Tính tiền made one.
_VIEC_SELECT = (
    "SELECT r.*, c.name AS customer_name, c.phone, c.zalo_phone, "
    "COALESCE(r.dia_chi, c.address) AS address, c.address AS customer_address, "
    "o.value_vnd AS don_vnd "
    "FROM reminders r JOIN customers c ON c.id = r.customer_id "
    "LEFT JOIN orders o ON o.id = r.order_id "
    "WHERE r.due_time IS NOT NULL"
)


def viec_open() -> list:
    """Hôm nay's Việc đã hẹn: every open việc — quá hẹn, hôm nay and later — by
    ngày then giờ, so one booked for tomorrow is still in sight after saving."""
    with _connect() as db:
        rows = db.execute(
            _VIEC_SELECT + " AND r.done_at IS NULL ORDER BY r.due_date, r.due_time"
        ).fetchall()
    return [dict(r) for r in rows]


def get_viec(viec_id: int) -> Optional[dict]:
    with _connect() as db:
        r = db.execute(_VIEC_SELECT + " AND r.id = ?", (viec_id,)).fetchone()
    return dict(r) if r else None


def update_viec(viec_id: int, note: str, due_date: str, due_time: str, dia_chi: str) -> bool:
    """Sửa a booked việc (đổi ngày giờ, địa chỉ, nội dung). Its đơn, if Tính tiền
    made one, moves with it, so còn nợ counts from the visit that really happened."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE reminders SET note = ?, due_date = ?, due_time = ?, dia_chi = ? "
            "WHERE id = ? AND due_time IS NOT NULL",
            (note.strip(), due_date, due_time, dia_chi.strip() or None, viec_id),
        )
        row = db.execute("SELECT order_id FROM reminders WHERE id = ?", (viec_id,)).fetchone()
    if cur.rowcount and row["order_id"]:
        set_order_install(row["order_id"], due_date)
        set_order_address(row["order_id"], dia_chi)
    return cur.rowcount > 0


def viec_order(viec_id: int) -> Optional[int]:
    """The việc's đơn hàng: what the visit sold or charged (remote, motor, phụ
    kiện, công sửa), so it gets hạng mục, thanh toán, hóa đơn, còn nợ and the Sổ
    Thu Chi feed like any đơn. Made on the first Tính tiền, then reused. Born đã
    giao (dang_lap) on the việc's ngày: nothing is made in the xưởng, so it stays
    off Tiến độ, Lắp hôm nay and the Zalo group."""
    v = get_viec(viec_id)
    if not v:
        return None
    if v["order_id"]:
        return v["order_id"]
    oid = create_order(v["customer_id"], "khac", v["note"], install_date=v["due_date"],
                       stage="dang_lap")
    set_order_address(oid, v["dia_chi"] or "")
    with _connect() as db:
        if db.execute("UPDATE reminders SET order_id = ? WHERE id = ? AND order_id IS NULL",
                      (oid, viec_id)).rowcount:
            return oid
        won = db.execute("SELECT order_id FROM reminders WHERE id = ?", (viec_id,)).fetchone()
    delete_order(oid)  # a double tap linked its own đơn first: keep that one
    return won["order_id"]


def reminders_for_customer(customer_id: int) -> list:
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM reminders WHERE customer_id = ? AND done_at IS NULL ORDER BY due_date",
            (customer_id,),
        ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- dealer debts (công nợ)

def add_debt_entry(customer_id: int, entry_type: str, amount_vnd: int,
                   entry_date: str = "", note: str = "", order_id: Optional[int] = None,
                   method: str = "", ref: Optional[str] = None) -> int:
    """Append-only ledger. Corrections are offsetting entries, like a paper sổ nợ."""
    with _connect() as db:
        cur = db.execute(
            "INSERT INTO debt_entries (customer_id, entry_type, amount_vnd, entry_date, note, order_id, method, ref) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (customer_id, entry_type, amount_vnd, entry_date or today_vn(),
             note.strip() or None, order_id, (method or "").strip() or None, ref),
        )
        return cur.lastrowid


def ghi_so_no(order_id: int) -> None:
    """Every đại lý đơn counts in its sổ nợ (Hughie, 05/12/2026: "always count to sổ
    nợ, even if change status from khách lẻ to đại lý"). A đơn no sổ nợ line names
    yet is charged what it still owes: its value less what was thu on it while the
    khách was KH. One statement, so a double tap can't charge it twice."""
    with _connect() as db:
        db.execute(
            "INSERT INTO debt_entries (customer_id, entry_type, amount_vnd, entry_date, note, order_id) "
            "SELECT customer_id, 'charge', owed, ?, ?, id FROM (SELECT o.id, o.customer_id, "
            "COALESCE(o.value_vnd, 0) - (SELECT COALESCE(SUM(p.amount_vnd), 0) FROM order_payments p "
            "WHERE p.order_id = o.id) AS owed FROM orders o JOIN customers c ON c.id = o.customer_id "
            f"WHERE o.id = ? AND c.type = 'DL' AND NOT {_IN_SO_NO}) WHERE owed > 0",
            (today_vn(), f"Đơn hàng #{order_id}", order_id))


def settle_dl_order(order_id: int, method: str = "", note: str = "", entry_date: str = "") -> int:
    """Đã thu đủ on one đại lý đơn (Hughie, 05/12/2026: "tick it as thanh toán, don't
    mix with other đơn hàng"): the sổ nợ takes a payment naming this đơn for exactly
    what it still owes (doc_paid), so it reads paid and no other đơn moves. "Trả hết
    sổ nợ" on Công nợ stays the way to settle the whole sổ. Returns the amount."""
    ghi_so_no(order_id)
    o = get_order(order_id)
    bal = (o["value_vnd"] or 0) - doc_paid(o)
    if bal > 0:
        add_debt_entry(o["customer_id"], "payment", bal, entry_date,
                       note=note.strip() or "Thanh toán đủ", order_id=order_id, method=method)
    return max(bal, 0)


def settle_dealer(customer_id: int, method: str = "", note: str = "",
                  entry_date: str = "") -> int:
    """One-click "Đã thanh toán" for a đại lý: record a payment for the full
    outstanding balance so công nợ clears to 0 (server-computed, mirrors the KH
    order_settle_full). ``method`` (tiền mặt / chuyển khoản) + ``note`` are
    captured from the Nợ-tab form. Returns the amount settled (0 if nothing owed)."""
    bal = dealer_balance(customer_id)
    if bal > 0:
        add_debt_entry(customer_id, "payment", bal, entry_date,
                       note=note.strip() or "Thanh toán đủ", method=method)
    return bal if bal > 0 else 0


def update_debt_entry(entry_id: int, customer_id: int, amount_vnd: int, entry_date: str,
                      note: str = "", method: str = "") -> bool:
    """Sửa một dòng sổ nợ (số tiền, ngày, nội dung, hình thức) — same correction
    tool as delete_debt_entry, scoped to the dealer the same way. The loại (ghi nợ /
    trả) stays: a wrong loại is Xóa and ghi lại."""
    with _connect() as db:
        cur = db.execute(
            "UPDATE debt_entries SET amount_vnd = ?, entry_date = ?, note = ?, method = ? "
            "WHERE id = ? AND customer_id = ?",
            (amount_vnd, entry_date, (note or "").strip() or None,
             (method or "").strip() or None, entry_id, customer_id),
        )
        return cur.rowcount > 0


def delete_debt_entry(entry_id: int, customer_id: Optional[int] = None) -> bool:
    """Remove one sổ nợ line — the correction tool for a mis-entered charge or
    payment (the ledger is otherwise append-only). When customer_id is given the
    delete is scoped to that dealer so an id can't be deleted cross-account."""
    with _connect() as db:
        if customer_id is None:
            cur = db.execute("DELETE FROM debt_entries WHERE id = ?", (entry_id,))
        else:
            cur = db.execute("DELETE FROM debt_entries WHERE id = ? AND customer_id = ?",
                             (entry_id, customer_id))
        return cur.rowcount > 0


def dealer_balances() -> list:
    """All dealers with a positive balance, biggest first (the /cong-no list)."""
    with _connect() as db:
        rows = db.execute(
            f"""
            SELECT c.id, c.name, c.phone, c.zalo_phone,
                   SUM(CASE WHEN e.entry_type='charge' THEN e.amount_vnd ELSE -e.amount_vnd END) AS balance,
                   MAX(CASE WHEN {_TIEN_VAO} THEN e.entry_date END) AS last_payment,
                   MIN(CASE WHEN e.entry_type='charge' THEN e.entry_date END) AS first_charge
            FROM customers c JOIN debt_entries e ON e.customer_id = c.id
            WHERE c.type = 'DL'
            GROUP BY c.id HAVING balance > 0
            ORDER BY balance DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def customer_debts() -> list:
    """All KH (retail) orders still carrying a balance (value − payments > 0) —
    the khách-hàng side of /cong-no, mirroring dealer_balances() for ĐL. Unlike
    orders_debt_due() there is NO install-age gate: every unpaid KH order is
    queued so it can be marked Đã thanh toán from the Nợ tab."""
    with _connect() as db:
        rows = db.execute(
            _ORDER_SELECT + """
            WHERE c.type = 'KH'
              AND COALESCE(o.value_vnd, 0) - (
                    SELECT COALESCE(SUM(amount_vnd), 0) FROM order_payments p WHERE p.order_id = o.id
                  ) > 0
            ORDER BY o.install_date IS NULL, o.install_date
            """
        ).fetchall()
    return _with_products([dict(r) for r in rows])


def debt_outstanding_total() -> int:
    """The /cong-no grand total — every dealer balance plus every unpaid KH
    order, no install-date or grace-period gating. Powers the Hôm nay
    headline stat so it always matches the real ledger, even on days when
    nothing has crossed the daily nag threshold yet."""
    return (sum(d["balance"] for d in dealer_balances())
            + sum(o["balance_vnd"] for o in customer_debts()))


def settlements(day: str = "") -> list:
    """Đã thu — the record side of Công nợ. Every KH đơn hàng đã thu đủ (dated by
    its last payment) plus every ĐL công nợ payment (dated by entry_date), newest
    first. Pass a VN date to keep only what was settled that day (the same day
    lens as daily_report). Small shop → fetch all and filter in Python."""
    with _connect() as db:
        kh = db.execute(
            "SELECT o.id AS ref, c.name, 'KH' AS kind, o.value_vnd AS amount_vnd, "
            "(SELECT p.pay_date FROM order_payments p WHERE p.order_id = o.id "
            " ORDER BY p.pay_date DESC, p.id DESC LIMIT 1) AS pay_date, "
            "(SELECT p.method FROM order_payments p WHERE p.order_id = o.id "
            " ORDER BY p.pay_date DESC, p.id DESC LIMIT 1) AS method, "
            "NULL AS note "
            "FROM orders o JOIN customers c ON c.id = o.customer_id "
            "WHERE c.type = 'KH' AND COALESCE(o.value_vnd, 0) > 0 "
            "  AND COALESCE(o.value_vnd, 0) - (SELECT COALESCE(SUM(amount_vnd), 0) "
            "        FROM order_payments p WHERE p.order_id = o.id) <= 0"
        ).fetchall()
        dl = db.execute(  # order_id + product: which đơn a đại lý's money paid
            "SELECT e.customer_id AS ref, c.name, 'DL' AS kind, e.amount_vnd, "
            "e.entry_date AS pay_date, e.method, e.note, e.order_id, o.product "
            "FROM debt_entries e JOIN customers c ON c.id = e.customer_id "
            f"LEFT JOIN orders o ON o.id = e.order_id WHERE {_TIEN_VAO}"
        ).fetchall()
    rows = [dict(r) for r in kh] + [dict(r) for r in dl]
    if day:
        rows = [r for r in rows if (r["pay_date"] or "") == day]
    rows.sort(key=lambda r: ((r["pay_date"] or ""), r["kind"]), reverse=True)
    return rows


def debts_overdue(today: str = "") -> list:
    """Hôm nay section D: positive balance + no payment for DEBT_OVERDUE_DAYS."""
    today = today or today_vn()
    return [
        d for d in dealer_balances()
        if _days_between(d["last_payment"] or d["first_charge"], today) >= DEBT_OVERDUE_DAYS
    ]


def _days_between(earlier: str, later: str) -> int:
    a = datetime.strptime(earlier, "%Y-%m-%d")
    b = datetime.strptime(later, "%Y-%m-%d")
    return (b - a).days


def dealer_balance(customer_id: int) -> int:
    with _connect() as db:
        r = db.execute(
            "SELECT COALESCE(SUM(CASE WHEN entry_type='charge' THEN amount_vnd ELSE -amount_vnd END), 0) AS b "
            "FROM debt_entries WHERE customer_id = ?",
            (customer_id,),
        ).fetchone()
    return r["b"]


# A đại lý đơn is in sổ nợ when a ledger line names it (its chốt charge, a cọc, an
# adjustment). Money it took while the khách was still KH stays on the đơn (ghi_so_no).
_IN_SO_NO = "EXISTS (SELECT 1 FROM debt_entries e WHERE e.order_id = o.id)"


def doc_paid(o: dict) -> int:
    """Đã thu on a đơn's biên nhận / hóa đơn. A đại lý pays into sổ nợ, mostly in
    lump sums that name no đơn ("Thanh toán đủ"), so what sổ nợ still holds is
    laid on the newest đơn first (money clears the oldest first, as on the paper
    sổ nợ) and đã thu = value − that share. Newest = the last into the sổ (its
    first line), not the last made: Hughie, 05/12/2026, đơn #166's Trả hết sổ nợ
    showed up on #46, a đơn from August put in the sổ that day. Hughie, 26/11/2026: anh Cường's
    10.263.500đ đơn with 1.000.000đ left in sổ nợ prints đã thu 9.263.500đ.
    A đơn's share is first capped at what its own sổ nợ lines still owe, so money
    that names a đơn pays that đơn (Hughie, 02/12/2026: Quí Tân Quế's cửa kéo
    #149 paid 2.535.000đ on its page, yet its hóa đơn said chưa thanh toán).
    Every other đơn: its own cọc + thanh toán."""
    if o.get("customer_type") == "DL":
        with _connect() as db:
            rows = db.execute(
                "SELECT o.id, COALESCE(o.value_vnd, 0) AS v, (SELECT COALESCE(SUM(CASE "
                "WHEN e.entry_type = 'charge' THEN e.amount_vnd ELSE -e.amount_vnd END), 0) "
                "FROM debt_entries e WHERE e.order_id = o.id) AS owed, EXISTS (SELECT 1 FROM "
                "debt_entries e WHERE e.order_id = o.id AND e.entry_type = 'charge') AS charged "
                f"FROM orders o WHERE o.customer_id = ? AND {_IN_SO_NO} ORDER BY "
                "(SELECT MIN(e.id) FROM debt_entries e WHERE e.order_id = o.id) DESC",
                (o["customer_id"],)).fetchall()
        left = dealer_balance(o["customer_id"])
        share = dict.fromkeys([r["id"] for r in rows], 0)
        # Pass 2 lays what no đơn's lines explain (a ghi nợ typed without the đơn) on a đơn
        # whose own charge is missing, as anh Cường's was — never on one its charge explains,
        # so a đơn ticked Đã thu đủ stays paid (Hughie, 05/12/2026: "dont mix").
        for cap in ("owed", "v"):
            for r in rows:
                if cap == "v" and r["charged"]:
                    continue
                s = max(0, min(left, min(r["v"], r[cap]) - share[r["id"]]))
                share[r["id"]] += s
                left -= s
        for r in rows:
            if r["id"] == o["id"]:
                return r["v"] - share[r["id"]]
    return o.get("paid_vnd") or 0


def doc_payments(o: dict) -> list:
    """Each cọc / thanh toán on a đơn with its ngày, oldest first, for the dated list in
    Đã thanh toán on its documents (Hughie, 11/12/2026: A.Bé Sáu ô môn's cọc 14tr then
    40tr, each dated, so nobody can argue it later). Its own payments, plus a đại lý's
    sổ nợ money that names it; a price cut (DIEU_CHINH_NOTES) is no money. A sổ nợ line
    is a cọc when its nội dung says so. [{kind, amount_vnd, pay_date}]."""
    with _connect() as db:
        rows = [dict(r) for r in db.execute(
            "SELECT kind, amount_vnd, pay_date FROM order_payments WHERE order_id = ? "
            "ORDER BY pay_date, id", (o["id"],))]
        if o.get("customer_type") == "DL":
            rows += [{"kind": "coc" if strip_diacritics(r["note"]).startswith("coc") else "thanh_toan",
                      "amount_vnd": r["amount_vnd"], "pay_date": r["entry_date"]}
                     for r in db.execute(
                         "SELECT note, amount_vnd, entry_date FROM debt_entries e "
                         f"WHERE e.order_id = ? AND {_TIEN_VAO} ORDER BY entry_date, id", (o["id"],))]
    return sorted(rows, key=lambda p: p["pay_date"])


def with_dl_share(orders: list) -> list:
    """Sổ đơn hàng: a đại lý đơn in the sổ nợ gets its đã trả / còn the way the đơn
    page and the biên nhận show them (doc_paid) and ``in_so_no``, so its card can
    carry the same còn nợ chip and Điều chỉnh box as a khách lẻ's. One outside the
    sổ keeps neither: its money goes in from the đơn page ("Ghi vào sổ nợ")."""
    with _connect() as db:
        named = {r[0] for r in db.execute(
            "SELECT DISTINCT order_id FROM debt_entries WHERE order_id IS NOT NULL")}
    for o in orders:
        if o.get("customer_type") == "DL" and o["id"] in named:
            o["in_so_no"] = True
            o["paid_vnd"] = doc_paid(o)
            o["balance_vnd"] = (o.get("value_vnd") or 0) - o["paid_vnd"]
    return orders


def ledger_for_dealer(customer_id: int) -> list:
    """Entries oldest-first with a running balance column (like a paper ledger)."""
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM debt_entries WHERE customer_id = ? ORDER BY entry_date, id",
            (customer_id,),
        ).fetchall()
    out, running = [], 0
    for r in rows:
        d = dict(r)
        running += d["amount_vnd"] if d["entry_type"] == "charge" else -d["amount_vnd"]
        d["running"] = running
        out.append(d)
    return out


# ---------------------------------------------------------------- reports (báo cáo)

def monthly_report(month: str = "") -> dict:
    """Read-time metrics for /bao-cao. ``month`` is 'YYYY-MM' (VN calendar
    month; defaults to the current VN month). Chốt/mất dates aren't tracked
    separately from sent_date yet, so 'trong tháng' and the gửi→chốt average
    use quotes.updated_at as a stand-in — good enough until touch data
    accumulates enough to derive it from touches instead."""
    month = month or today_vn()[:7]
    with _connect() as db:
        gui = db.execute(
            "SELECT COUNT(*) AS n FROM quotes WHERE strftime('%Y-%m', sent_date) = ?", (month,)
        ).fetchone()["n"]
        won = db.execute(
            "SELECT COUNT(*) AS n, COALESCE(SUM(value_vnd), 0) AS total FROM quotes "
            "WHERE status = 'won' AND strftime('%Y-%m', updated_at) = ?", (month,)
        ).fetchone()
        lost = db.execute(
            "SELECT COUNT(*) AS n FROM quotes WHERE status = 'lost' AND strftime('%Y-%m', updated_at) = ?",
            (month,),
        ).fetchone()["n"]
        avg_days = db.execute(
            "SELECT AVG(julianday(updated_at) - julianday(sent_date)) AS d FROM quotes "
            "WHERE status = 'won' AND strftime('%Y-%m', updated_at) = ?", (month,)
        ).fetchone()["d"]
        lost_reasons = db.execute(
            "SELECT COALESCE(lost_reason, 'khac') AS reason, COUNT(*) AS n FROM quotes "
            "WHERE status = 'lost' AND strftime('%Y-%m', updated_at) = ? "
            "GROUP BY reason ORDER BY n DESC", (month,),
        ).fetchall()
        by_product = db.execute(
            "SELECT product, COALESCE(SUM(value_vnd), 0) AS total FROM quotes "
            "WHERE status = 'won' AND strftime('%Y-%m', updated_at) = ? "
            "GROUP BY product ORDER BY total DESC", (month,),
        ).fetchall()
        touch_counts = db.execute(
            "SELECT kind, COUNT(*) AS n FROM touches WHERE strftime('%Y-%m', created_at) = ? "
            "GROUP BY kind ORDER BY n DESC", (month,),
        ).fetchall()
    won_n, won_total = won["n"], won["total"]
    close_rate = (won_n / (won_n + lost)) if (won_n + lost) else None
    debt_total = sum(d["balance"] for d in dealer_balances())
    return {
        "mode": "month",
        "month": month,
        "gui": gui, "chot": won_n, "mat": lost,
        "ty_le_chot": close_rate, "gia_tri_chot": won_total,
        "avg_days_to_close": round(avg_days, 1) if avg_days is not None else None,
        "ly_do_mat": [dict(r) for r in lost_reasons],
        "doanh_thu_theo_sp": [dict(r) for r in by_product],
        "cong_no_total": debt_total, "cong_no_qua_han": len(debts_overdue()),
        "cham_soc": [dict(r) for r in touch_counts],
    }


def thu_between(start: str, end: str) -> list:
    """Every đồng received between two VN dates (inclusive) — the money-in feed
    consumed by Sổ Thu Chi over /api/thu. Same two sources and the same c.type
    gate as daily_report(): KH order_payments (cọc + thanh toán) plus ĐL công nợ
    payments, so a dealer cọc carried onto an order can't count twice."""
    with _connect() as db:
        kh = db.execute(
            "SELECT p.pay_date AS date, c.name, p.kind, p.method, p.amount_vnd "
            "FROM order_payments p JOIN orders o ON o.id = p.order_id "
            "JOIN customers c ON c.id = o.customer_id "
            "WHERE c.type = 'KH' AND p.pay_date BETWEEN ? AND ?", (start, end),
        ).fetchall()
        dl = db.execute(
            "SELECT e.entry_date AS date, c.name, 'thanh_toan' AS kind, e.method, e.amount_vnd "
            "FROM debt_entries e JOIN customers c ON c.id = e.customer_id "
            f"WHERE {_TIEN_VAO} AND e.entry_date BETWEEN ? AND ?", (start, end),
        ).fetchall()
    rows = [dict(r) for r in kh] + [dict(r) for r in dl]
    rows.sort(key=lambda r: (r["date"], -r["amount_vnd"]))
    return rows


def lam_tron_du(o: dict) -> dict:
    """Bớt lẻ (Hughie, 30/11/2026): a khách who sends 1.530.000đ for a 1.532.500đ
    đơn has paid in full. {payment: làm tròn rule} for each payment that settles
    this KH đơn once its tổng is rounded xuống to the nghìn / chục nghìn, less
    than 10.000đ short of what it owes. The money-in stays what really came; the
    đơn's tổng moves down, as when the family picks Làm tròn by hand. A đơn
    without hạng mục has no tổng to round (recompute_order_value)."""
    with _connect() as db:
        r = db.execute("SELECT COUNT(*) AS n, COALESCE(SUM(thanh_tien), 0) AS cong "
                       "FROM order_items WHERE order_id = ?", (o["id"],)).fetchone()
    out = {}
    for step in (1_000, 10_000) if r["n"] else ():
        rule = f"xuong:{step}"
        amount = pricing.tong_tien(r["cong"], bool(o["apply_vat"]), rule)[2] - o["paid_vnd"]
        if amount > 0 and 0 < o["balance_vnd"] - amount < 10_000:
            out.setdefault(amount, rule)
    return out


def open_debts() -> list:
    """Everyone who still owes, for Sổ Thu Chi's "trừ nợ" picker (GET /api/no):
    one row per KH đơn with a balance and one per ĐL with a balance, biggest
    first. Only the last 3 phone digits leave the CRM — enough to tell two
    "anh Tuấn" apart, not a contact list for the kế toán. ``du_vnd``: the
    payments a KH đơn takes as trả đủ by bớt lẻ (lam_tron_du)."""
    rows = [{"target": f"o{o['id']}", "type": "KH", "name": o["customer_name"],
             "address": o["address"] or "", "phone_tail": (o["phone"] or "")[-3:],
             "description": o["description"] or "", "chot_date": o["chot_date"],
             "value_vnd": o["value_vnd"] or 0, "paid_vnd": o["paid_vnd"],
             "balance_vnd": o["balance_vnd"], "du_vnd": sorted(lam_tron_du(o))}
            for o in customer_debts()]
    for d in dealer_balances():
        c = get_customer(d["id"]) or {}
        rows.append({"target": f"d{d['id']}", "type": "DL", "name": d["name"],
                     "address": c.get("address") or "", "phone_tail": (d["phone"] or "")[-3:],
                     "description": "", "chot_date": None, "value_vnd": None,
                     "paid_vnd": None, "balance_vnd": d["balance"]})
    rows.sort(key=lambda r: -r["balance_vnd"])
    return rows


def pay_from_thuchi(target: str, kind: str, amount_vnd: int, pay_date: str,
                    method: str, note: str, ref: str) -> Optional[dict]:
    """A khách's payment that Sổ Thu Chi matched to a đơn KH ('o12') or an đại lý
    ('d7'), written to the same rows the đơn and Nợ pages write, so it reads back
    through /api/thu like any other payment. ``ref`` is thu chi's key for this one
    payment: a double tap or a retry after a timeout finds the first row
    ({"duplicate": True}) instead of taking the money off twice. None when the
    target is gone, the wrong kind of customer, or owes nothing any more."""
    with _connect() as db:
        for table in ("order_payments", "debt_entries"):
            if db.execute(f"SELECT 1 FROM {table} WHERE ref = ?", (ref,)).fetchone():
                return {"duplicate": True}
    num = int(target[1:]) if target[1:].isdigit() else 0
    try:
        if target[:1] == "o":
            o = get_order(num)
            # ĐL orders stay out: dealer money lives in debt_entries (see thu_between)
            if not o or o["customer_type"] != "KH" or o["balance_vnd"] <= 0:
                return None
            rule = lam_tron_du(o).get(amount_vnd)
            add_order_payment(num, kind, amount_vnd, pay_date, method, note, ref=ref)
            if rule:  # khách bỏ số lẻ: the đơn's tổng rounds down to what was paid
                set_order_lam_tron(num, rule)
            return {"name": o["customer_name"],
                    "balance_vnd": 0 if rule else o["balance_vnd"] - amount_vnd}
        if target[:1] == "d":
            c = get_customer(num)
            if not c or c["type"] != "DL" or dealer_balance(num) <= 0:
                return None
            add_debt_entry(num, "payment", amount_vnd, pay_date, note, method=method, ref=ref)
            return {"name": c["name"], "balance_vnd": dealer_balance(num)}
    except sqlite3.IntegrityError:  # the same ref raced in from a double tap
        return {"duplicate": True}
    return None


def daily_report(day: str = "") -> dict:
    """Read-time metrics for a single VN calendar day — the end-of-day
    reconciliation view for /bao-cao. Tiền thu (money in) is dated by
    pay_date/entry_date, which are already VN dates, so the money side is exact
    and split by hình thức (tiền mặt / chuyển khoản). The gửi/chốt/mất activity
    reuses the same updated_at stand-in as monthly_report (see its note), shifted
    +7h so a chốt lands on the right VN day."""
    day = day or today_vn()
    with _connect() as db:
        # money collected today — KH order payments (cọc + thanh toán) only;
        # ĐL money lives in debt_entries (same c.type gate as settlements()),
        # otherwise a dealer cọc carried onto the order would count twice
        kh_pays = db.execute(
            "SELECT c.name, p.kind, p.method, p.amount_vnd "
            "FROM order_payments p JOIN orders o ON o.id = p.order_id "
            "JOIN customers c ON c.id = o.customer_id "
            "WHERE c.type = 'KH' AND p.pay_date = ? ORDER BY p.amount_vnd DESC", (day,),
        ).fetchall()
        # … plus ĐL công nợ settlements the same day
        dl_pays = db.execute(
            "SELECT c.name, 'thanh_toan' AS kind, e.method, e.amount_vnd "
            "FROM debt_entries e JOIN customers c ON c.id = e.customer_id "
            f"WHERE {_TIEN_VAO} AND e.entry_date = ? "
            "ORDER BY e.amount_vnd DESC", (day,),
        ).fetchall()
        gui = db.execute(
            "SELECT COUNT(*) AS n FROM quotes WHERE date(sent_date) = ?", (day,)
        ).fetchone()["n"]
        won = db.execute(
            "SELECT COUNT(*) AS n, COALESCE(SUM(value_vnd), 0) AS total FROM quotes "
            "WHERE status = 'won' AND date(updated_at, '+7 hours') = ?", (day,)
        ).fetchone()
        lost = db.execute(
            "SELECT COUNT(*) AS n FROM quotes "
            "WHERE status = 'lost' AND date(updated_at, '+7 hours') = ?", (day,)
        ).fetchone()["n"]
        by_product = db.execute(
            "SELECT product, COALESCE(SUM(value_vnd), 0) AS total FROM quotes "
            "WHERE status = 'won' AND date(updated_at, '+7 hours') = ? "
            "GROUP BY product ORDER BY total DESC", (day,),
        ).fetchall()
    pays = [dict(r) for r in kh_pays] + [dict(r) for r in dl_pays]
    pays.sort(key=lambda p: p["amount_vnd"], reverse=True)
    thu_total = sum(p["amount_vnd"] for p in pays)
    by_method: dict = {}
    for p in pays:
        m = (p["method"] or "").strip() or "Khác"
        by_method[m] = by_method.get(m, 0) + p["amount_vnd"]
    thu_theo_hinh_thuc = [
        {"method": m, "total": t}
        for m, t in sorted(by_method.items(), key=lambda kv: kv[1], reverse=True)
    ]
    won_n = won["n"]
    close_rate = (won_n / (won_n + lost)) if (won_n + lost) else None
    return {
        "mode": "day",
        "day": day,
        "thu_total": thu_total,
        "thu_theo_hinh_thuc": thu_theo_hinh_thuc,
        "thu_list": pays,
        "gui": gui, "chot": won_n, "mat": lost,
        "ty_le_chot": close_rate, "gia_tri_chot": won["total"],
        "doanh_thu_theo_sp": [dict(r) for r in by_product],
    }


# ---------------------------------------------------------------- Zalo OA linking

def log_zalo_event(zalo_user_id: str, event_name: str, text: str = "") -> None:
    with _connect() as db:
        db.execute(
            "INSERT INTO zalo_events (zalo_user_id, event_name, text) VALUES (?, ?, ?)",
            (zalo_user_id, event_name, text or None),
        )
        # Any customer already linked to this Zalo user gets their inbound
        # timestamp bumped — that's what gates whether the API can message them.
        db.execute(
            "UPDATE customers SET zalo_last_inbound_at = datetime('now') WHERE zalo_user_id = ?",
            (zalo_user_id,),
        )


def recent_unlinked_zalo_events(limit: int = 30) -> list:
    """Most recent event per zalo_user_id that isn't linked to any customer yet —
    what staff use to match an inbound Zalo message to a name in the CRM."""
    with _connect() as db:
        rows = db.execute(
            """
            SELECT e.zalo_user_id, e.event_name, e.text, MAX(e.received_at) AS received_at
            FROM zalo_events e
            WHERE e.zalo_user_id NOT IN (
                SELECT zalo_user_id FROM customers WHERE zalo_user_id IS NOT NULL
            )
            GROUP BY e.zalo_user_id
            ORDER BY received_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def set_customer_zalo_user_id(customer_id: int, zalo_user_id: str) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE customers SET zalo_user_id = ?, zalo_linked_at = datetime('now'), "
            "updated_at = datetime('now') WHERE id = ?",
            (zalo_user_id.strip(), customer_id),
        )
        return cur.rowcount > 0


def unlink_customer_zalo(customer_id: int) -> bool:
    with _connect() as db:
        cur = db.execute(
            "UPDATE customers SET zalo_user_id = NULL, zalo_linked_at = NULL, "
            "zalo_last_inbound_at = NULL, updated_at = datetime('now') WHERE id = ?",
            (customer_id,),
        )
        return cur.rowcount > 0



# -----------------------------------------------------------------------------
# Lead SLA, Copilot & Calibration Helpers (Phase 1–3)
# -----------------------------------------------------------------------------

def get_conn(db_path: str | None = None) -> sqlite3.Connection:
    """Return a standalone sqlite3 connection with WAL mode and row factory."""
    target = db_path or _db_path
    conn = sqlite3.connect(target, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def save_lead_media_bytes(media_dir, customer_id: int, msg_id: str, content: bytes, mime: str) -> Path:
    """Persist raw lead image bytes to disk and return relative path."""
    media_dir = Path(media_dir)
    ext = "jpg" if "jpeg" in mime or "jpg" in mime else ("png" if "png" in mime else "webp")
    folder = media_dir / str(customer_id)
    folder.mkdir(parents=True, exist_ok=True)
    file_path = folder / f"{msg_id}.{ext}"
    file_path.write_bytes(content)
    return Path(str(customer_id)) / f"{msg_id}.{ext}"


def ingest_inbound_lead(
    conn: sqlite3.Connection | None = None,
    *,
    phone: str,
    name: str,
    zalo_user_id: str | None = None,
    district: str | None = None,
    message_text: str = "",
    media_local_path: str | None = None,
    media_mime: str | None = None,
    received_at: str | None = None,
) -> int:
    """Ingest a new or returning inbound lead into customers and lead_events."""
    from datetime import datetime, timezone
    now_str = received_at or datetime.now(timezone.utc).isoformat()
    digits = normalize_phone(phone)
    name_clean = " ".join(name.split())
    name_search = strip_diacritics(name_clean)

    def _exec(db: sqlite3.Connection) -> int:
        existing = db.execute("SELECT id, lead_received_at FROM customers WHERE phone = ?", (digits,)).fetchone() if digits else None
        if existing:
            cid = existing["id"]
            db.execute(
                """
                UPDATE customers
                SET stage = 'lead',
                    lead_status = 'new',
                    lead_received_at = COALESCE(lead_received_at, ?),
                    district = COALESCE(district, ?),
                    zalo_user_id = COALESCE(zalo_user_id, ?),
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (now_str, district, zalo_user_id, cid),
            )
        else:
            cur = db.execute(
                """
                INSERT INTO customers (
                    name, name_search, phone, stage, lead_status,
                    district, lead_owner, lead_received_at, zalo_user_id
                ) VALUES (?, ?, ?, 'lead', 'new', ?, 'shop_owner', ?, ?)
                """,
                (name_clean, name_search, digits, district, now_str, zalo_user_id),
            )
            cid = cur.lastrowid

        ev_type = "photo_received" if media_local_path else "inbound_msg"
        db.execute(
            """
            INSERT INTO lead_events (
                customer_id, event_type, actor, summary, media_local_path, media_mime, created_at
            ) VALUES (?, ?, 'customer', ?, ?, ?, ?)
            """,
            (cid, ev_type, message_text or "[Ảnh]", media_local_path, media_mime, now_str),
        )
        db.commit()
        return cid

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def start_lead_clock(customer_id: int) -> None:
    """A lead just asked (web form, Messenger): (re)start the callback clock that
    evaluate_sla_tick watches. Leads only — a khách chính asking again isn't timed."""
    with _connect() as db:
        db.execute(
            "UPDATE customers SET lead_received_at = ?, lead_status = 'new', acknowledged_at = NULL, "
            "called_at = NULL, last_sla_alert_at = NULL, sla_alert_count = 0, escalated_tg_at = NULL "
            "WHERE id = ? AND stage = 'lead'",
            (datetime.now(timezone.utc).isoformat(), customer_id),
        )


def fb_lead(psid: str) -> Optional[dict]:
    """The card of a Messenger sender (Facebook's page-scoped id), if any."""
    with _connect() as db:
        r = db.execute("SELECT * FROM customers WHERE fb_psid = ? ORDER BY id LIMIT 1", (psid,)).fetchone()
    return dict(r) if r else None


def create_fb_lead(psid: str, name: str, source_detail: str) -> int:
    """First message to the Page → a lead card with the callback clock running.
    No phone yet: the bot asks for one, set_lead_phone fills it in."""
    cid = create_customer(name, "", source="facebook", note="Từ Facebook Messenger",
                          stage="lead", source_detail=source_detail)
    with _connect() as db:
        db.execute("UPDATE customers SET fb_psid = ? WHERE id = ?", (psid, cid))
    start_lead_clock(cid)
    return cid


def set_lead_phone(customer_id: int, phone: str) -> None:
    """Fill the number a Messenger lead typed — never overwrite one already there."""
    with _connect() as db:
        db.execute("UPDATE customers SET phone = ?, updated_at = datetime('now') WHERE id = ? AND phone = ''",
                   (normalize_phone(phone), customer_id))


def add_lead_event(customer_id: int, event_type: str, actor: str, summary: str = "",
                   payload: dict | None = None) -> None:
    with _connect() as db:
        db.execute(
            "INSERT INTO lead_events (customer_id, event_type, actor, summary, payload_json, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (customer_id, event_type, actor, summary,
             json.dumps(payload, ensure_ascii=False) if payload else None,
             datetime.now(timezone.utc).isoformat()),
        )


def lead_event_count(customer_id: int, event_type: str, since: datetime) -> int:
    """How many events of a type since a UTC time (ISO strings sort as times)."""
    with _connect() as db:
        return db.execute(
            "SELECT COUNT(*) FROM lead_events WHERE customer_id = ? AND event_type = ? AND created_at >= ?",
            (customer_id, event_type, since.isoformat()),
        ).fetchone()[0]


def fb_events(customer_id: int, since: datetime) -> list[dict]:
    """A Messenger card's chat since a UTC time, oldest first (fb_in, fb_bot, fb_follow,
    fb_human), each with its payload parsed."""
    with _connect() as db:
        rows = db.execute(
            "SELECT id, event_type, summary, payload_json, created_at FROM lead_events WHERE customer_id = ? "
            "AND event_type IN ('fb_in', 'fb_bot', 'fb_follow', 'fb_human') AND created_at >= ? ORDER BY id",
            (customer_id, since.isoformat()),
        ).fetchall()
    return [{**dict(r), "payload": json.loads(r["payload_json"] or "{}")} for r in rows]


def fb_quiet_leads(since: datetime) -> list[dict]:
    """Messenger cards with no phone number yet whose customer wrote since a UTC time:
    the ones a follow-up may go to (a number means a person calls instead)."""
    with _connect() as db:
        rows = db.execute(
            "SELECT id, name, fb_psid FROM customers WHERE COALESCE(fb_psid, '') != '' AND COALESCE(phone, '') = '' "
            "AND id IN (SELECT customer_id FROM lead_events WHERE event_type = 'fb_in' AND created_at >= ?)",
            (since.isoformat(),),
        ).fetchall()
    return [dict(r) for r in rows]


def list_open_leads(conn: sqlite3.Connection | None = None) -> list[dict]:
    """Return all active stage='lead' records ordered by uncalled first, oldest first."""
    query = """
        SELECT c.*,
               (SELECT id FROM lead_events WHERE customer_id = c.id AND media_local_path IS NOT NULL ORDER BY id DESC LIMIT 1) AS latest_photo_event_id,
               (SELECT media_local_path FROM lead_events WHERE customer_id = c.id AND media_local_path IS NOT NULL ORDER BY id DESC LIMIT 1) AS latest_photo_path,
               (SELECT id FROM quote_drafts WHERE customer_id = c.id ORDER BY id DESC LIMIT 1) AS latest_draft_id,
               (SELECT status FROM quote_drafts WHERE customer_id = c.id ORDER BY id DESC LIMIT 1) AS latest_draft_status
        FROM customers c
        WHERE c.stage = 'lead' AND c.lead_status NOT IN ('closed', 'lost')
        ORDER BY (c.called_at IS NOT NULL) ASC, c.lead_received_at ASC
    """
    if conn is not None:
        return [dict(r) for r in conn.execute(query).fetchall()]
    with _connect() as db:
        return [dict(r) for r in db.execute(query).fetchall()]


def acknowledge_lead(conn: sqlite3.Connection | None = None, customer_id: int = 0, actor: str = "shop_owner") -> bool:
    """Mark lead as acknowledged, stopping repeated 5-minute alerts."""
    from datetime import datetime, timezone
    now_str = datetime.now(timezone.utc).isoformat()

    def _exec(db: sqlite3.Connection) -> bool:
        db.execute(
            """
            UPDATE customers
            SET acknowledged_at = COALESCE(acknowledged_at, ?),
                lead_status = CASE WHEN lead_status = 'new' THEN 'ack' ELSE lead_status END,
                updated_at = datetime('now')
            WHERE id = ?
            """,
            (now_str, customer_id),
        )
        db.execute(
            "INSERT INTO lead_events (customer_id, event_type, actor, created_at) VALUES (?, 'ack', ?, ?)",
            (customer_id, actor, now_str),
        )
        db.commit()
        return True

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def mark_lead_called(
    conn: sqlite3.Connection | None = None,
    customer_id: int = 0,
    actor: str = "shop_owner",
    outcome: str = "answered",
    survey_booked: bool = False,
) -> bool:
    """Record that lead was called, stopping 15-minute Hughie Telegram escalation."""
    from datetime import datetime, timezone
    now_str = datetime.now(timezone.utc).isoformat()
    new_status = "survey_booked" if survey_booked else "called"

    def _exec(db: sqlite3.Connection) -> bool:
        db.execute(
            """
            UPDATE customers
            SET called_at = COALESCE(called_at, ?),
                acknowledged_at = COALESCE(acknowledged_at, ?),
                lead_status = ?,
                updated_at = datetime('now')
            WHERE id = ?
            """,
            (now_str, now_str, new_status, customer_id),
        )
        db.execute(
            "INSERT INTO lead_events (customer_id, event_type, actor, summary, created_at) VALUES (?, 'called', ?, ?, ?)",
            (customer_id, actor, outcome, now_str),
        )
        db.commit()
        return True

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def evaluate_sla_tick(conn: sqlite3.Connection | None = None, now_utc=None) -> list[dict]:
    """Open leads against the callback promise, 07:30–21:00 VN only: up to 3
    owner alerts 5 minutes apart until someone takes the lead (Nhận), and one
    Telegram to Hughie once 15 minutes pass with nobody in contact. A lead that
    came in overnight starts counting at 07:30, so mornings don't open with a
    burst of escalations. Pulled every minute by the bot sidecar (GET /bot/sla)."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)

    vn_hour = (now_utc.hour + 7) % 24
    vn_minute = now_utc.minute

    # Active window: 07:30 to 21:00 VN time
    is_active = (7 < vn_hour < 21) or (vn_hour == 7 and vn_minute >= 30)
    if not is_active:
        return []
    day_start = now_utc.replace(hour=0, minute=30, second=0, microsecond=0)  # 07:30 VN, same UTC day

    actions = []

    def _exec(db: sqlite3.Connection) -> list[dict]:
        rows = db.execute(
            """
            SELECT id, name, phone, fb_psid, lead_received_at, acknowledged_at,
                   called_at, last_sla_alert_at, sla_alert_count, escalated_tg_at
            FROM customers
            WHERE stage = 'lead'
              AND called_at IS NULL
              AND lead_received_at IS NOT NULL
            """
        ).fetchall()

        for r in rows:
            rec_dt = datetime.fromisoformat(r["lead_received_at"])
            if rec_dt.tzinfo is None:  # one naive row must not break every lead's alerts
                rec_dt = rec_dt.replace(tzinfo=timezone.utc)
            elapsed_min = (now_utc - max(rec_dt, day_start)).total_seconds() / 60.0
            base = {"customer_id": r["id"], "name": r["name"], "phone": r["phone"],
                    "facebook": bool(r["fb_psid"]), "wait_minutes": int(elapsed_min)}

            # 1. Owner alert every 5 min while nobody took the lead — 3 at most, so
            #    the group never learns to mute it.
            if elapsed_min >= 5.0 and not r["acknowledged_at"] and (r["sla_alert_count"] or 0) < 3:
                last_alert = datetime.fromisoformat(r["last_sla_alert_at"]) if r["last_sla_alert_at"] else None
                if last_alert is None or (now_utc - last_alert).total_seconds() >= 290:
                    actions.append({"type": "owner_alert", **base})
                    db.execute(
                        "UPDATE customers SET last_sla_alert_at = ?, sla_alert_count = COALESCE(sla_alert_count, 0) + 1 WHERE id = ?",
                        (now_utc.isoformat(), r["id"]),
                    )

            # 2. 15-min Hughie Telegram escalation if still uncalled
            if elapsed_min >= 15.0 and not r["escalated_tg_at"]:
                actions.append({"type": "hughie_telegram_escalation", **base,
                                "acked": bool(r["acknowledged_at"])})
                db.execute(
                    "UPDATE customers SET escalated_tg_at = ? WHERE id = ?",
                    (now_utc.isoformat(), r["id"]),
                )

        db.commit()
        return actions

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def save_quote_draft(
    conn: sqlite3.Connection | None = None,
    *,
    customer_id: int,
    intent_key: str = "quote_cuacuon",
    product_type: str = "cuacuon",
    extracted_specs: dict | None = None,
    pricing_engine_version: str = "v1",
    table_subtotal_vnd: int = 0,
    table_vat_vnd: int = 0,
    table_total_vnd: int = 0,
    ups_addon_vnd: int = 0,
    range_low_vnd: int = 0,
    range_high_vnd: int = 0,
    draft_text: str = "",
) -> int:
    """Save a generated copilot quote draft."""
    import json
    from datetime import datetime, timezone
    now_str = datetime.now(timezone.utc).isoformat()
    specs_json = json.dumps(extracted_specs or {}, ensure_ascii=False)

    def _exec(db: sqlite3.Connection) -> int:
        cur = db.execute(
            """
            INSERT INTO quote_drafts (
                customer_id, intent_key, product_type, extracted_specs_json,
                pricing_engine_version, table_subtotal_vnd, table_vat_vnd,
                table_total_vnd, ups_addon_vnd, range_low_vnd, range_high_vnd,
                draft_text, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?)
            """,
            (
                customer_id, intent_key, product_type, specs_json,
                pricing_engine_version, table_subtotal_vnd, table_vat_vnd,
                table_total_vnd, ups_addon_vnd, range_low_vnd, range_high_vnd,
                draft_text, now_str,
            ),
        )
        db.commit()
        return cur.lastrowid

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def log_actual_quote(
    conn: sqlite3.Connection | None = None,
    *,
    draft_id: int,
    actual_quoted_vnd: int,
    edited_before_send: bool = False,
    discount_reason: str = "exact_match",
    ba_notes: str = "",
) -> bool:
    """Log what Ba actually charged vs. the table price, computing the delta."""
    from datetime import datetime, timezone
    now_str = datetime.now(timezone.utc).isoformat()

    def _exec(db: sqlite3.Connection) -> bool:
        draft = db.execute("SELECT customer_id, table_total_vnd FROM quote_drafts WHERE id = ?", (draft_id,)).fetchone()
        if not draft:
            return False
        table_total = draft["table_total_vnd"] or 1
        delta_vnd = actual_quoted_vnd - table_total
        delta_pct = round((delta_vnd * 100.0) / table_total, 2)
        status = "sent_edited" if edited_before_send else "sent_unedited"

        db.execute(
            """
            UPDATE quote_drafts
            SET actual_quoted_vnd = ?,
                price_delta_vnd = ?,
                price_delta_pct = ?,
                edited_before_send = ?,
                status = ?,
                discount_reason = ?,
                ba_notes = ?,
                sent_at = ?
            WHERE id = ?
            """,
            (
                actual_quoted_vnd, delta_vnd, delta_pct,
                1 if edited_before_send else 0, status,
                discount_reason, ba_notes, now_str, draft_id,
            ),
        )
        db.execute(
            "UPDATE customers SET first_quoted_at = COALESCE(first_quoted_at, ?), updated_at = datetime('now') WHERE id = ?",
            (now_str, draft["customer_id"]),
        )
        db.commit()
        return True

    if conn is not None:
        return _exec(conn)
    with _connect() as db:
        return _exec(db)


def get_consecutive_unedited_streak(conn: sqlite3.Connection | None = None, intent_key: str = "quote_cuacuon") -> int:
    """Count consecutive sent drafts without edits for an intent."""
    query = """
        SELECT edited_before_send
        FROM quote_drafts
        WHERE intent_key = ? AND status IN ('sent_unedited', 'sent_edited')
        ORDER BY id DESC
        LIMIT 50
    """
    def _calc(rows) -> int:
        streak = 0
        for r in rows:
            if r["edited_before_send"] == 0:
                streak += 1
            else:
                break
        return streak

    if conn is not None:
        return _calc(conn.execute(query, (intent_key,)).fetchall())
    with _connect() as db:
        return _calc(db.execute(query, (intent_key,)).fetchall())


def get_lead_event(event_id: int, conn: sqlite3.Connection | None = None) -> dict | None:
    """Retrieve a single lead event by id."""
    query = "SELECT * FROM lead_events WHERE id = ?"
    if conn is not None:
        row = conn.execute(query, (event_id,)).fetchone()
        return dict(row) if row else None
    with _connect() as db:
        row = db.execute(query, (event_id,)).fetchone()
        return dict(row) if row else None


def get_latest_quote_draft(customer_id: int, conn: sqlite3.Connection | None = None) -> dict | None:
    """Retrieve the most recent quote draft for a customer."""
    query = "SELECT * FROM quote_drafts WHERE customer_id = ? ORDER BY id DESC LIMIT 1"
    if conn is not None:
        row = conn.execute(query, (customer_id,)).fetchone()
        return dict(row) if row else None
    with _connect() as db:
        row = db.execute(query, (customer_id,)).fetchone()
        return dict(row) if row else None


def list_calibrated_quotes(limit: int = 50, conn: sqlite3.Connection | None = None) -> list[dict]:
    """List recent quote drafts with Ba's recorded actual pricing for calibration."""
    query = """
        SELECT qd.*, c.name AS customer_name, c.phone AS customer_phone
        FROM quote_drafts qd
        JOIN customers c ON qd.customer_id = c.id
        WHERE qd.actual_quoted_vnd IS NOT NULL
        ORDER BY qd.id DESC
        LIMIT ?
    """
    if conn is not None:
        return [dict(r) for r in conn.execute(query, (limit,)).fetchall()]
    with _connect() as db:
        return [dict(r) for r in db.execute(query, (limit,)).fetchall()]


def get_calibration_stats(conn: sqlite3.Connection | None = None) -> dict:
    """Compute calibration statistics comparing table pricing against Ba's actual charged prices."""
    query = "SELECT * FROM quote_drafts WHERE actual_quoted_vnd IS NOT NULL"
    if conn is not None:
        rows = [dict(r) for r in conn.execute(query).fetchall()]
    else:
        with _connect() as db:
            rows = [dict(r) for r in db.execute(query).fetchall()]

    total = len(rows)
    streaks = {
        "quote_cuacuon": get_consecutive_unedited_streak(conn, "quote_cuacuon"),
        "quote_cuakeo": get_consecutive_unedited_streak(conn, "quote_cuakeo"),
    }
    if total == 0:
        return {
            "total": 0,
            "within_5_pct_rate": 0.0,
            "median_delta_pct_overall": 0.0,
            "by_product": {},
            "by_reason": {},
            "streaks": streaks,
        }

    within_5 = sum(1 for r in rows if abs(r["price_delta_pct"] or 0) <= 5.0)
    pct_within_5 = round((within_5 / total) * 100, 1)

    def _median(vals: list[float]) -> float:
        if not vals:
            return 0.0
        s = sorted(vals)
        n = len(s)
        mid = n // 2
        return s[mid] if n % 2 != 0 else round((s[mid - 1] + s[mid]) / 2.0, 2)

    deltas_overall = [float(r["price_delta_pct"]) for r in rows if r["price_delta_pct"] is not None]
    median_overall = _median(deltas_overall)

    by_product = {}
    for ptype in ("cuacuon", "cuakeo", "nhomkinh"):
        p_deltas = [float(r["price_delta_pct"]) for r in rows if r.get("product_type") == ptype and r["price_delta_pct"] is not None]
        if p_deltas:
            by_product[ptype] = {
                "count": len(p_deltas),
                "median_delta_pct": _median(p_deltas),
            }

    by_reason = {}
    for r in rows:
        reason = r.get("discount_reason") or "unspecified"
        by_reason[reason] = by_reason.get(reason, 0) + 1

    return {
        "total": total,
        "within_5_pct_rate": pct_within_5,
        "median_delta_pct_overall": median_overall,
        "by_product": by_product,
        "by_reason": by_reason,
        "streaks": streaks,
    }

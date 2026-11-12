#!/usr/bin/env python3
"""Nhập đơn hàng + khách hàng từ SỔ CŨ (hand-written books) vào CRM, một lần.

Reads a spreadsheet (CSV) where each row is one finished job from the paper
books and writes it straight into the live schema, reusing the same store.py
contracts the app uses at chốt:

  • customer  -> store.create_customer  (deduped by phone)
  • order     -> store.create_order(apply_vat=False)   << total stored VERBATIM
  • paid (KH) -> store.add_order_payment('thanh_toan')  (balance = value - paid)
  • paid (ĐL) -> store.add_debt_entry 'charge' + 'payment' (sổ nợ đại lý)

Why apply_vat=False: the number written in the book is the final agreed price.
create_order with apply_vat=True would re-add VAT on top (value = total × 1.08)
and overstate every job + its công nợ. Historical jobs go in at face value.

Safe by default: this is a DRY RUN unless you pass --commit. --commit copies the
db file to <db>.bak-<timestamp> before writing and logs every created id.

    # 1) look first — validates every row, writes nothing
    python import_so_cu.py so-cu.csv --db data/htp.db

    # 2) once the report is clean — writes, after backing up the db
    python import_so_cu.py so-cu.csv --db data/htp.db --commit

Windows: run with  PYTHONIOENCODING=utf-8  or the Vietnamese output crashes.
"""
import argparse
import csv
import os
import shutil
import sqlite3
import sys
from datetime import datetime

import store

# ── column headers ──────────────────────────────────────────────────────────
# Matched by folded header text (diacritics/spacing/underscores ignored), so the
# sheet can use "Tổng tiền", "tong_tien", or "TONG TIEN" for the same column.
COLUMN_ALIASES = {
    "name":    ["ten khach", "ten", "khach", "khach hang", "ho ten", "name"],
    "phone":   ["sdt", "so dien thoai", "dien thoai", "phone", "so dt"],
    "type":    ["loai khach", "loai", "kh dl", "type"],
    "address": ["dia chi", "address", "diachi"],
    "product": ["san pham", "loai cua", "mat hang", "product"],
    "desc":    ["mo ta", "noi dung", "cong viec", "mota", "description"],
    "date":    ["ngay lap", "ngay lap dat", "ngay", "ngay giao", "date"],
    "total":   ["tong tien", "thanh tien", "gia tri", "tong", "total", "so tien"],
    "owing":   ["con no", "no", "conno", "owing", "con thieu"],
    "note":    ["ghi chu", "note", "ghichu"],
}
REQUIRED = ("name", "total")  # everything else has a sane default

# ── product / type mapping ──────────────────────────────────────────────────
PRODUCT_ALIASES = {
    "nhom_kinh": ["nhom kinh", "nhom", "cua nhom", "kinh", "xingfa", "cua xingfa"],
    "cua_cuon":  ["cua cuon", "cuon", "cua cuon khe thoang"],
    "cua_keo":   ["cua keo", "keo", "cua xep", "xep", "cua keo dai loan"],
}


def _fold(s: str) -> str:
    """Fold to ascii-lower with separators collapsed, for tolerant matching."""
    folded = store.strip_diacritics(s or "")
    return " ".join(folded.replace("_", " ").replace("-", " ").split())


def resolve_columns(fieldnames) -> dict:
    """Map each canonical column to the actual header in the sheet (or None)."""
    folded = {_fold(h): h for h in (fieldnames or [])}
    out = {}
    for canon, aliases in COLUMN_ALIASES.items():
        out[canon] = next((folded[a] for a in aliases if a in folded), None)
    return out


def map_product(s: str) -> str:
    f = _fold(s)
    if not f:
        return "khac"
    for code, aliases in PRODUCT_ALIASES.items():
        if any(a in f for a in aliases):
            return code
    return "khac"


def map_type(s: str) -> str:
    f = _fold(s)
    if f in ("dl", "dai ly", "daily", "dại lý") or "dai ly" in f:
        return "DL"
    return "KH"


# ── forgiving money parser ──────────────────────────────────────────────────
def _to_float(s: str):
    s = s.strip().replace(" ", "")
    if not s:
        return None
    if "," in s and "." in s:                # both present -> thousands sep
        s = s.replace(".", "").replace(",", "")
        return float(s) if s.isdigit() else None
    s = s.replace(",", ".")                   # lone sep -> decimal point
    try:
        return float(s)
    except ValueError:
        return None


def parse_money(raw: str):
    """'12.000.000', '12tr', '12tr5', '12,5tr', '850k', '1ty' -> int VND."""
    s = _fold(raw).replace("vnd", "").replace("dong", "").strip().rstrip("d").strip()
    if not s:
        return None
    for suf in ("trieu", "tr"):               # X triệu / Xtr / XtrY shorthand
        if suf in s:
            left, _, right = s.partition(suf)
            whole = _to_float(left)
            if whole is None:
                return None
            val = whole * 1_000_000
            frac = "".join(c for c in right if c.isdigit())
            if frac:                          # '12tr5' -> +500_000
                val += int(frac.ljust(6, "0")[:6])
            return int(round(val))
    for suf, mult in (("ty", 1_000_000_000), ("nghin", 1_000),
                      ("ngan", 1_000), ("k", 1_000)):
        if s.endswith(suf):
            whole = _to_float(s[: -len(suf)])
            return int(round(whole * mult)) if whole is not None else None
    digits = "".join(c for c in s if c.isdigit())   # plain grouped integer
    return int(digits) if digits else None


# ── forgiving date parser ───────────────────────────────────────────────────
def parse_date(raw: str):
    """Return (iso_or_None, leftover_note). Vietnamese day-first."""
    s = (raw or "").strip()
    if not s:
        return None, None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d"), None
        except ValueError:
            pass
    return None, s          # can't parse -> keep raw text in the note, lose nothing


# ── existing customers (dedupe by phone) ────────────────────────────────────
def load_existing_phones(db_path: str) -> dict:
    """{normalized_phone: customer_id} for every customer that has a phone."""
    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.OperationalError:
        return {}
    try:
        rows = con.execute("SELECT id, phone FROM customers WHERE phone <> ''").fetchall()
    except sqlite3.OperationalError:
        return {}                            # fresh db, no schema yet
    finally:
        con.close()
    return {store.normalize_phone(p): cid for cid, p in rows if store.normalize_phone(p)}


# ── plan one row ────────────────────────────────────────────────────────────
def plan_row(i, row, cols, dedup_name):
    """Turn a raw CSV row into a plan dict with status ok|error and messages."""
    g = lambda c: (row.get(cols[c]) or "").strip() if cols.get(c) else ""
    p = {"line": i, "warnings": [], "error": None}

    name = g("name")
    total = parse_money(g("total"))
    if not name:
        p["error"] = "thiếu tên khách"
        return p
    if total is None or total <= 0:
        p["error"] = f"tổng tiền không đọc được: {g('total')!r}"
        return p

    owing_raw = g("owing")
    owing = parse_money(owing_raw) if owing_raw else 0
    if owing is None:
        p["error"] = f"còn nợ không đọc được: {owing_raw!r}"
        return p
    if owing > total:
        p["error"] = f"còn nợ ({owing:,}) lớn hơn tổng tiền ({total:,})"
        return p

    iso, leftover = parse_date(g("date"))
    note_parts = [g("note")] if g("note") else []
    if leftover:
        note_parts.append(f"ngày: {leftover}")
        p["warnings"].append(f"ngày '{leftover}' không rõ định dạng → để trống, ghi vào chú thích")

    ptype = map_type(g("type"))
    product = map_product(g("product"))
    if g("product") and product == "khac" and _fold(g("product")) not in ("khac", "other"):
        p["warnings"].append(f"sản phẩm '{g('product')}' → 'khác'")

    phone = store.normalize_phone(g("phone"))
    p.update({
        "name": name, "phone": phone, "type": ptype, "address": g("address"),
        "product": product, "desc": g("desc"), "install_date": iso or "",
        "value": total, "paid": total - owing, "owing": owing,
        "note": " · ".join(note_parts),
        "dedup_key": phone or (f"name:{_fold(name)}" if dedup_name else None),
        "status": "ok",
    })
    return p


# ── report ──────────────────────────────────────────────────────────────────
def print_report(plans, phone_map, committed):
    ok = [p for p in plans if p["status"] == "ok"]
    bad = [p for p in plans if p["error"]]
    seen = dict(phone_map)               # phone -> existing id; grows as we walk
    new_cust = matched = 0
    for p in ok:
        key = p["dedup_key"]
        if key and key in seen:
            matched += 1
        else:
            new_cust += 1
            if key:
                seen[key] = "new"
    total_val = sum(p["value"] for p in ok)
    total_owe = sum(p["owing"] for p in ok)
    kh = sum(1 for p in ok if p["type"] == "KH")
    dl = sum(1 for p in ok if p["type"] == "DL")

    w = sys.stdout.write
    w("\n" + "=" * 60 + "\n")
    w(("ĐÃ NHẬP" if committed else "XEM TRƯỚC (chưa ghi gì)") + "\n")
    w("=" * 60 + "\n")
    for p in bad:
        w(f"  ✗ dòng {p['line']}: {p['error']}\n")
    for p in ok:
        for msg in p["warnings"]:
            w(f"  ! dòng {p['line']}: {msg}\n")
    w("-" * 60 + "\n")
    w(f"  Đơn hàng hợp lệ : {len(ok)}\n")
    if bad:
        w(f"  Dòng lỗi        : {len(bad)}  (bỏ qua)\n")
    w(f"  Khách mới        : {new_cust}\n")
    w(f"  Khách đã có      : {matched}\n")
    w(f"  KH lẻ / Đại lý   : {kh} / {dl}\n")
    w(f"  Tổng giá trị     : {total_val:,} đ\n")
    w(f"  Tổng còn nợ      : {total_owe:,} đ\n")
    w("=" * 60 + "\n")
    if not committed and ok:
        w("Chạy lại với  --commit  để ghi vào CRM.\n")


# ── commit ──────────────────────────────────────────────────────────────────
def commit(plans, db_path):
    ok = [p for p in plans if p["status"] == "ok"]
    backup = None
    if os.path.exists(db_path):              # nothing to back up on a fresh db
        backup = f"{db_path}.bak-{datetime.now():%Y%m%d-%H%M%S}"
        shutil.copy2(db_path, backup)
    store.configure(db_path)                 # sets path + ensures schema (idempotent)

    cache = load_existing_phones(db_path)    # phone -> existing customer id
    created_orders, created_customers = [], []
    for p in ok:
        key = p["dedup_key"]
        cid = cache.get(key) if key else None
        if not cid:
            cid = store.create_customer(p["name"], p["phone"], p["type"],
                                        source="khac", address=p["address"])
            created_customers.append(cid)
            if key:
                cache[key] = cid

        oid = store.create_order(cid, p["product"], p["desc"], p["value"],
                                 p["install_date"], warranty_months=24,
                                 note=p["note"], apply_vat=False)
        created_orders.append(oid)

        if p["paid"] > 0:
            if p["type"] == "DL":
                store.add_debt_entry(cid, "charge", p["value"], p["install_date"],
                                     note=f"Đơn hàng #{oid} (sổ cũ)", order_id=oid)
                store.add_debt_entry(cid, "payment", p["paid"], p["install_date"],
                                     note="Thanh toán (sổ cũ)", order_id=oid)
            else:
                store.add_order_payment(oid, "thanh_toan", p["paid"],
                                        pay_date=p["install_date"] or store.today_vn(),
                                        note="Thanh toán (sổ cũ)")
        elif p["type"] == "DL":
            # Dealer owes it all: charge the ledger, no offsetting payment.
            store.add_debt_entry(cid, "charge", p["value"], p["install_date"],
                                 note=f"Đơn hàng #{oid} (sổ cũ)", order_id=oid)

    log = f"import_so_cu.{datetime.now():%Y%m%d-%H%M%S}.log"
    with open(log, "w", encoding="utf-8") as f:
        f.write(f"db: {db_path}\nbackup: {backup}\n")
        f.write(f"customers created: {created_customers}\n")
        f.write(f"orders created: {created_orders}\n")
    return backup, log, len(created_customers), len(created_orders)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # Vietnamese-safe on Windows
    ap = argparse.ArgumentParser(description="Nhập đơn hàng sổ cũ vào CRM.")
    ap.add_argument("csv", help="đường dẫn file CSV (một dòng = một đơn hàng)")
    ap.add_argument("--db", default="data/htp.db", help="file SQLite (mặc định data/htp.db)")
    ap.add_argument("--commit", action="store_true", help="ghi vào CRM (mặc định chỉ xem trước)")
    ap.add_argument("--dedup-name", action="store_true",
                    help="gộp khách trùng TÊN khi không có SĐT (mặc định tắt — chỉ gộp theo SĐT)")
    args = ap.parse_args()

    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = resolve_columns(reader.fieldnames)
        missing = [c for c in REQUIRED if not cols.get(c)]
        if missing:
            sys.stderr.write(
                f"Thiếu cột bắt buộc: {missing}. Cột đọc được: {reader.fieldnames}\n")
            sys.exit(1)
        plans = [plan_row(i, row, cols, args.dedup_name)
                 for i, row in enumerate(reader, start=2)]   # start=2: header is line 1

    phone_map = load_existing_phones(args.db)
    if not args.commit:
        print_report(plans, phone_map, committed=False)
        return

    if not any(p["status"] == "ok" for p in plans):
        sys.stderr.write("Không có dòng hợp lệ nào để ghi.\n")
        sys.exit(1)
    backup, log, nc, no = commit(plans, args.db)
    print_report(plans, phone_map, committed=True)
    print(f"\nSao lưu: {backup}\nNhật ký: {log}\nĐã tạo {nc} khách, {no} đơn hàng.")


if __name__ == "__main__":
    main()

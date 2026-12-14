#!/usr/bin/env python3
"""
Đại lý prospects (Google Places API, New): shops that sell and install doors
but likely don't make cửa kéo -- nhôm kính shops, tiệm sắt, VLXD stores -- in
the towns around Cần Thơ. Same engine as collect_dealers_mekong.py (the
contractor territory map); only the searches, towns and ranking differ.

Drops current CRM đại lý and rows already on htp/dealer-targets.csv, flags
shops that already bought retail from HTP, and adds `zalo`: a Vietnamese
mobile number is usually also a Zalo account, a 02x landline is not.

Run: python tools/firecrawl/collect_dealer_shops.py   -> htp/dealer-shops.csv
"""

import csv
import glob
import re
import sqlite3
import sys

import collect_dealers_mekong as m

m.SEGMENTS = {
    "nhôm kính": "nhôm kính",
    "cửa sắt": "tiệm sắt",
    "vật liệu xây dựng": "VLXD",
}
m.ANCHORS = [
    # Around Ô Môn first (3 dealers already there), then the city, then further out.
    "Ô Môn, Cần Thơ", "Thốt Nốt, Cần Thơ", "Phong Điền, Cần Thơ",
    "Cờ Đỏ, Cần Thơ", "Thới Lai, Cần Thơ", "Vĩnh Thạnh, Cần Thơ",
    "Ninh Kiều, Cần Thơ", "Bình Thủy, Cần Thơ", "Cái Răng, Cần Thơ",
    "Vị Thanh, Hậu Giang", "Ngã Bảy, Hậu Giang", "Long Mỹ, Hậu Giang",
    "Sóc Trăng",
    "Bình Minh, Vĩnh Long", "Vĩnh Long",
    "Lấp Vò, Đồng Tháp", "Lai Vung, Đồng Tháp", "Sa Đéc, Đồng Tháp",
    "Long Xuyên, An Giang",
]
m.OUT_CSV = m.ROOT / "htp" / "dealer-shops.csv"
m.CSV_COLUMNS.insert(m.CSV_COLUMNS.index("sdt") + 1, "zalo")
m.EXCLUDE_NAME_MARKERS += ["mắt kính", "kính mắt", "optic", "kính thuốc"]

DOOR_WORDS = ("nhôm", "kính", "cửa", "sắt", "inox", "cơ khí")
MAKER_WORDS = ("cửa cuốn", "cửa kéo", "door")


def zalo_of(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    return "có thể" if re.fullmatch(r"0[35789]\d{8}", digits) else "không (máy bàn/tổng đài)"


assert zalo_of("090 123 45 67") == "có thể"
assert zalo_of("0292 3833 333").startswith("không") and zalo_of("1900 1234").startswith("không")


def crm_phones() -> dict[str, str]:
    """{phone_key: 'DL' | 'KH'} from the newest CRM snapshot; {} if there is none."""
    snaps = sorted(glob.glob(str(m.ROOT / "product/htp-crm/data/prod-snapshot-*.db")))
    if not snaps:
        return {}
    out = {}
    for phone, zalo, typ in sqlite3.connect(snaps[-1]).execute(
            "select phone, zalo_phone, type from customers"):
        for p in (phone, zalo):
            if m.phone_key(p):
                out[m.phone_key(p)] = typ
    return out


CRM = crm_phones()
_load_known = m.load_known


def load_known() -> tuple[set[str], set[str]]:
    phones, names = _load_known()
    return phones | {k for k, t in CRM.items() if t == "DL"}, names   # current đại lý aren't prospects


def score_of(name: str, website: str, review_count: int) -> tuple[int, str]:
    """Door shops first; for a shop that sells to homeowners, reviews do mean footfall."""
    low = name.lower()
    s = 2 * any(w in low for w in DOOR_WORDS) + (review_count >= 10) + (review_count >= 30) + bool(website)
    return s, "cao" if s >= 4 else "trung bình" if s >= 2 else "thấp"


m.load_known, m.score_of = load_known, score_of
m.main()
if "--test" in sys.argv:      # a test run writes territory-map-test.csv, not ours
    sys.exit()

with m.OUT_CSV.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    r["zalo"] = zalo_of(r["sdt"])
    notes = []
    if any(w in r["ten"].lower() for w in MAKER_WORDS):
        notes.append("tên có cửa cuốn/cửa kéo/door: hỏi xem có tự sản xuất không")
    if CRM.get(m.phone_key(r["sdt"])) == "KH":
        notes.append("đã mua lẻ của HTP")
    r["ghi_chu"] = "; ".join(notes)
with m.OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=m.CSV_COLUMNS)
    w.writeheader()
    w.writerows(rows)
print(f"zalo: {sum(r['zalo'] == 'có thể' for r in rows)} di động / {len(rows)}")

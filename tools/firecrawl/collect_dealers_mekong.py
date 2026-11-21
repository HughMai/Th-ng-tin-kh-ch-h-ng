#!/usr/bin/env python3
"""
Mekong Delta contractor/interior territory map (Google Places API, New).

Not a lead list to work cold -- a TERRITORY MAP for ba to work warm. Every row
is a business that specifies or buys doors: main contractors, interior fitout
companies, interior designers. Output is deliberately phone-first, because Zalo
and a phone call are the channel that converts here; an email is worth nothing.

Columns match htp/dealer-targets.csv (Vietnamese) so the two lists sit side by
side, plus blank outcome columns (ngay_goi / ket_qua / ghi_chu) for whoever
works the phone. Import straight into Google Sheets -- utf-8-sig keeps the
Vietnamese readable in Sheets and Excel.

Rows already on htp/dealer-targets.csv are dropped (ba has them already).

Run: python tools/firecrawl/collect_dealers_mekong.py            # full run
     python tools/firecrawl/collect_dealers_mekong.py --test     # 1 query
"""

import csv
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Vietnamese output dies on the Windows cp1252 console otherwise.
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ---- config ----------------------------------------------------------------
MAX_REQUESTS = 150       # hard cap on Places calls (cost guard; ~$6 worst case)
PAGE_SIZE = 20
MAX_PAGES = 2            # 40 results per query is plenty at this density
PAGE_TOKEN_DELAY = 2.0
REQUEST_DELAY = 0.3

# Who specifies or buys doors, in the words locals actually search.
SEGMENTS = {
    "nhà thầu xây dựng": "nhà thầu",
    "công ty nội thất": "nội thất",
    "thiết kế nội thất": "thiết kế nội thất",
    "xây dựng dân dụng": "xây dựng dân dụng",
}

# Spread across the six provinces, anchored on the towns that actually build.
ANCHORS = [
    "Ninh Kiều, Cần Thơ", "Cái Răng, Cần Thơ", "Bình Thủy, Cần Thơ",
    "Thốt Nốt, Cần Thơ",
    "Vĩnh Long", "Bình Minh, Vĩnh Long",
    "Long Xuyên, An Giang", "Châu Đốc, An Giang",
    "Vị Thanh, Hậu Giang",
    "Sóc Trăng",
    "Cao Lãnh, Đồng Tháp", "Sa Đéc, Đồng Tháp",
]

# Address must name one of the six target provinces.
PROVINCES = [
    "Cần Thơ", "Vĩnh Long", "An Giang", "Hậu Giang", "Sóc Trăng", "Đồng Tháp",
]

FIELD_MASK = ",".join([
    "places.id", "places.displayName", "places.nationalPhoneNumber",
    "places.formattedAddress", "places.rating", "places.userRatingCount",
    "places.websiteUri", "places.businessStatus", "places.googleMapsUri",
    "places.primaryType", "places.types",
    "nextPageToken",
])

# A text search for "nhà thầu xây dựng" drags in anything nearby with a big
# review count -- hotels, the provincial TV station, a heritage tourist house.
# Google's own type is a far better filter than guessing from the name.
EXCLUDE_TYPES = {
    "lodging", "hotel", "motel", "guest_house", "resort_hotel", "campground",
    "restaurant", "cafe", "coffee_shop", "bar", "meal_takeaway", "food",
    "tourist_attraction", "historical_landmark", "museum", "park",
    "supermarket", "department_store", "shopping_mall", "convenience_store",
    "grocery_store", "electronics_store", "clothing_store", "book_store",
    "real_estate_agency", "insurance_agency", "travel_agency", "bank", "atm",
    "school", "primary_school", "secondary_school", "university",
    "hospital", "doctor", "dentist", "pharmacy", "veterinary_care",
    "church", "place_of_worship", "gym", "beauty_salon", "hair_salon", "spa",
    "local_government_office", "city_hall", "post_office", "police",
    "night_club", "movie_theater", "stadium", "bus_station", "transit_station",
    "gas_station", "car_repair", "car_dealer", "funeral_home", "cemetery",
}

# Vietnamese giveaways for categories Google types miss or mislabels.
EXCLUDE_NAME_MARKERS = [
    "khách sạn", "nhà nghỉ", "homestay", "nhà hàng", "quán ", "cà phê",
    "coffee", "khu du lịch", "nhà cổ", "siêu thị", "điện máy", "nhà đất",
    "bất động sản", "ngân hàng", "bệnh viện", "trường ", "truyền hình",
    "phát thanh", "báo ", "ủy ban", "trung tâm y tế",
]

# Signals this is genuinely in-segment and a real operation.
SEGMENT_MARKERS = [
    "xây dựng", "nội thất", "thiết kế", "kiến trúc", "nhà thầu", "thi công",
    "xây nhà", "trang trí", "đồ gỗ", "kết cấu", "cơ khí",
]
COMPANY_MARKERS = ["công ty", "cty", "tnhh", "cổ phần", "dntn", "doanh nghiệp"]

ROOT = Path(__file__).resolve().parents[2]
OUT_CSV = ROOT / "htp" / "territory-map.csv"
KNOWN_CSV = ROOT / "htp" / "dealer-targets.csv"

CSV_COLUMNS = [
    "tinh", "khu_vuc", "ten", "loai", "sdt", "dia_chi",
    "so_danh_gia", "diem", "uu_tien", "google_type",
    "website", "maps_url", "nguon",
    "ngay_goi", "ket_qua", "ghi_chu",
]


def load_key() -> str:
    env = Path(__file__).resolve().parent / ".env"
    for line in env.read_text(encoding="utf-8").splitlines():
        if line.startswith("GOOGLE_PLACES_API_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("GOOGLE_PLACES_API_KEY not found in tools/firecrawl/.env")


def search_text(query: str, key: str, page_token: str | None) -> dict:
    body: dict = {
        "textQuery": query,
        "pageSize": PAGE_SIZE,
        "languageCode": "vi",
        "regionCode": "VN",
    }
    if page_token:
        body["pageToken"] = page_token
    req = urllib.request.Request(
        "https://places.googleapis.com/v1/places:searchText",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": key,
            "X-Goog-FieldMask": FIELD_MASK,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}: {e.read().decode()[:300]}"}
    except Exception as e:  # noqa: BLE001
        return {"_error": str(e)}


TRAILING_POSTCODE_RE = re.compile(r"\s+\d{5,6}$")


def tinh_khu_vuc_of(address: str) -> tuple[str, str]:
    """'..., Cái Răng, Cần Thơ 94909' -> ('Cần Thơ', 'Cái Răng').

    Province is reliable (always last). The locality Google gives back is not
    consistently a quận -- sometimes it's the phường inside one -- so it stays
    a separate column rather than being glued to the province: ba groups by
    tinh, then reads khu_vuc for the finer local detail.
    """
    addr = TRAILING_POSTCODE_RE.sub("", address).strip()
    parts = [p.strip() for p in addr.split(",") if p.strip()]
    if not parts:
        return "", ""
    province = next((p for p in PROVINCES if p in parts[-1]), parts[-1])
    district = parts[-2] if len(parts) >= 2 else ""
    # Drop noise fragments Google leaves behind, e.g. a bare 'P' for 'Phường'.
    if len(district) <= 2:
        district = parts[-3] if len(parts) >= 3 else ""
    return province, district


def phone_key(raw: str) -> str:
    """Last 9 digits -- survives +84 / 0 prefix differences."""
    digits = re.sub(r"\D", "", raw or "")
    return digits[-9:] if len(digits) >= 9 else ""


def name_key(raw: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (raw or "").lower())[:24]


def load_known() -> tuple[set[str], set[str]]:
    """Phones and names already on ba's hand-built dealer list."""
    phones: set[str] = set()
    names: set[str] = set()
    if not KNOWN_CSV.exists():
        return phones, names
    with KNOWN_CSV.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for chunk in re.split(r"[/,]", row.get("sdt", "") or ""):
                k = phone_key(chunk)
                if k:
                    phones.add(k)
            nk = name_key(row.get("ten", ""))
            if nk:
                names.add(nk)
    return phones, names


def is_excluded(name: str, types: list) -> bool:
    if len(name.strip(" .-")) < 3:      # Google returns the odd blank listing
        return True
    if set(types or []) & EXCLUDE_TYPES:
        return True
    low = name.lower()
    return any(mark in low for mark in EXCLUDE_NAME_MARKERS)


def score_of(name: str, website: str, review_count: int) -> tuple[int, str]:
    """Rank by 'is this a real firm that specifies doors', NOT by review count.

    Review count in this market measures consumer footfall, so it only breaks
    ties -- a registered company with a construction/interior name and zero
    reviews is a better call than a busy shop with 200.
    """
    low = name.lower()
    score = 0
    if any(m in low for m in COMPANY_MARKERS):
        score += 2
    if any(m in low for m in SEGMENT_MARKERS):
        score += 2
    if website:
        score += 1
    if review_count >= 5:
        score += 1
    tier = "cao" if score >= 4 else "trung bình" if score >= 2 else "thấp"
    return score, tier


def main() -> None:
    test = "--test" in sys.argv
    # A test run must never clobber the real territory map.
    out_csv = OUT_CSV.with_name("territory-map-test.csv") if test else OUT_CSV
    key = load_key()
    segments = list(SEGMENTS.items())[:1] if test else list(SEGMENTS.items())
    anchors = ANCHORS[:1] if test else ANCHORS
    max_req = 3 if test else MAX_REQUESTS

    known_phones, known_names = load_known()
    pool: dict[str, dict] = {}
    seen_phones: set[str] = set()
    requests_made = 0
    dropped_geo = dropped_nophone = dropped_known = dropped_closed = 0
    dropped_offsegment = 0

    for query_term, loai in segments:
        for anchor in anchors:
            if requests_made >= max_req:
                break
            query = f"{query_term} {anchor}"
            token = None
            for _page in range(MAX_PAGES):
                if requests_made >= max_req:
                    break
                if token:
                    time.sleep(PAGE_TOKEN_DELAY)
                else:
                    time.sleep(REQUEST_DELAY)
                res = search_text(query, key, token)
                requests_made += 1
                if res.get("_error"):
                    print(f"  ! {query}: {res['_error']}")
                    break
                for p in res.get("places", []):
                    pid = p.get("id")
                    if not pid or pid in pool:
                        continue
                    if p.get("businessStatus") == "CLOSED_PERMANENTLY":
                        dropped_closed += 1
                        continue
                    addr = p.get("formattedAddress", "")
                    tinh, khu_vuc = tinh_khu_vuc_of(addr)
                    if tinh not in PROVINCES:
                        dropped_geo += 1
                        continue
                    phone = p.get("nationalPhoneNumber", "")
                    pk = phone_key(phone)
                    if not pk:
                        dropped_nophone += 1
                        continue
                    if pk in seen_phones:
                        continue          # same business, second listing
                    name = (p.get("displayName") or {}).get("text", "")
                    if is_excluded(name, p.get("types", [])):
                        dropped_offsegment += 1
                        continue
                    if pk in known_phones or name_key(name) in known_names:
                        dropped_known += 1
                        continue
                    seen_phones.add(pk)
                    rc = int(p.get("userRatingCount") or 0)
                    website = p.get("websiteUri", "")
                    score, tier = score_of(name, website, rc)
                    pool[pid] = {
                        "tinh": tinh,
                        "khu_vuc": khu_vuc,
                        "ten": name,
                        "loai": loai,
                        "sdt": phone,
                        "dia_chi": addr,
                        "so_danh_gia": rc,
                        "diem": p.get("rating", ""),
                        "uu_tien": tier,
                        "_score": score,
                        "google_type": p.get("primaryType", ""),
                        "website": website,
                        "maps_url": p.get("googleMapsUri", ""),
                        "nguon": "Google Maps",
                        "ngay_goi": "",
                        "ket_qua": "",
                        "ghi_chu": "",
                    }
                token = res.get("nextPageToken")
                if not token:
                    break
            print(f"  {query!r}: pool={len(pool)} reqs={requests_made}")

    # Territory map, so geography first; best-fit firms at the top of each.
    rows = sorted(pool.values(),
                  key=lambda r: (r["tinh"], r["khu_vuc"],
                                 -r["_score"], -r["so_danh_gia"]))

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    print("\n--- DONE ---")
    print(f"requests: {requests_made}  |  dropped: {dropped_geo} ngoài vùng, "
          f"{dropped_nophone} không SĐT, {dropped_offsegment} sai ngành, "
          f"{dropped_known} đã có, {dropped_closed} đã đóng cửa")
    print(f"wrote {len(rows)} rows -> {out_csv.relative_to(ROOT)}")
    by_pri: dict[str, int] = {}
    for r in rows:
        by_pri[r["uu_tien"]] = by_pri.get(r["uu_tien"], 0) + 1
    print(f"  ưu tiên: {by_pri}")
    print(f"  khu vực: {len({r['khu_vuc'] for r in rows})}")


if __name__ == "__main__":
    main()

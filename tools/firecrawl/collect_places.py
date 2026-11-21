#!/usr/bin/env python3
"""
Wollongong/Illawarra trades prospect collector (Google Places API, New).

Why Places and not the Firecrawl website scraper: this pulls the four fields
Hughie actually asked for in ONE call per business --
  name, phone, ADDRESS, WORKING HOURS
-- plus the review count (a call-volume proxy) and the raw review text, which
is where the real "they miss calls" pain points are quoted by customers.

ICP: small, local, emergency-ish trades where a missed call = a lost job, that
look OVERWHELMED by phone volume (high review count + complaints about no
callback / no answer). National franchises and non-Illawarra addresses are
filtered out.

Run: python tools/firecrawl/collect_places.py            # full run -> ~200
     python tools/firecrawl/collect_places.py --test     # 1 query, validate key
"""

import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# ---- config ----------------------------------------------------------------
TARGET = 200             # rows we want in the final CSV
MAX_REQUESTS = 130       # hard cap on Places calls (cost guard; ~$5 worst case)
PAGE_SIZE = 20           # Places max per page
MAX_PAGES = 3            # Places allows up to 3 pages (60 results) per query
PAGE_TOKEN_DELAY = 2.0   # let nextPageToken settle before reusing
REQUEST_DELAY = 0.3

# Emergency / high-call-volume trades: a missed call is a lost job.
TRADES = [
    "electrician", "emergency electrician", "level 2 electrician",
    "plumber", "emergency plumber", "blocked drains plumber", "gas fitter",
    "hot water repair", "air conditioning installation", "locksmith",
    "garage door repair", "pest control", "roof repair", "handyman",
    "glazier glass repair", "appliance repair", "tree removal", "fencing",
    "auto electrician", "towing service", "tiler", "concreter",
]
# Geographic anchors across the Illawarra (spreads coverage beyond Wollongong CBD).
ANCHORS = ["Wollongong NSW", "Shellharbour NSW", "Dapto NSW", "Thirroul NSW"]

# Names that signal a national chain / franchise / non-"small team" -> drop.
FRANCHISE_MARKERS = [
    "service today", "flick", "steel-line", "steel line", "b&d", "jim's",
    "jims ", "laser plumbing", "metropolitan", "fantastic services",
    "hire a hubby", "snap ", "aussie ", "1300", "australia wide",
    "national", "pty ltd australia",
]

# Customer-quote patterns that prove dropped calls / poor responsiveness.
COMPLAINT_PATTERNS = [
    "call back", "called back", "callback", "call you back", "no answer",
    "never answer", "never called", "didn't call", "didnt call",
    "did not call", "no show", "didn't turn up", "didnt turn up",
    "didn't show", "unresponsive", "couldn't get", "couldnt get",
    "took days", "no response", "ignored", "waited days", "never returned",
    "never got back", "wouldn't answer", "rang twice", "rang three",
    "left a message", "left messages", "voicemail", "hard to get hold",
    "hard to reach", "ghosted", "no reply",
]

FIELD_MASK = ",".join([
    "places.id", "places.displayName", "places.nationalPhoneNumber",
    "places.internationalPhoneNumber", "places.formattedAddress",
    "places.regularOpeningHours", "places.rating", "places.userRatingCount",
    "places.websiteUri", "places.primaryTypeDisplayName",
    "places.businessStatus", "places.reviews", "places.googleMapsUri",
    "nextPageToken",
])

ROOT = Path(__file__).resolve().parents[2]
OUT_CSV = ROOT / "clients" / "wollongong-prospects-200.csv"

CSV_COLUMNS = [
    "business_name", "phone", "address", "working_hours",
    "google_rating", "review_count", "call_overwhelm_signal",
    "responsiveness_complaint_quote", "pain_point_pitch_angle",
    "website", "no_website", "primary_type", "suburb",
    "maps_url", "business_status",
]


def load_key() -> str:
    env = Path(__file__).resolve().parent / ".env"
    for line in env.read_text(encoding="utf-8").splitlines():
        if line.startswith("GOOGLE_PLACES_API_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("GOOGLE_PLACES_API_KEY not found in tools/firecrawl/.env")


def search_text(query: str, key: str, page_token: str | None) -> dict:
    body: dict = {"textQuery": query, "pageSize": PAGE_SIZE}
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


POSTCODE_RE = re.compile(r"\b(25\d\d)\b")
SUBURB_RE = re.compile(r",\s*([A-Za-z .'-]+?)\s+NSW")


def in_illawarra(address: str) -> bool:
    if "NSW" not in address:
        return False
    m = POSTCODE_RE.search(address)
    if m:
        pc = int(m.group(1))
        return 2500 <= pc <= 2535          # Illawarra postcode band
    return False


def suburb_of(address: str) -> str:
    m = SUBURB_RE.search(address)
    return m.group(1).strip() if m else ""


def is_franchise(name: str) -> bool:
    low = name.lower()
    return any(mark in low for mark in FRANCHISE_MARKERS)


def mine_reviews(reviews: list) -> tuple[str, bool]:
    """Return (worst responsiveness-complaint quote, any_complaint_found)."""
    best = ""
    for rv in reviews or []:
        if rv.get("rating", 5) > 3:
            continue
        text = (rv.get("text") or {}).get("text", "") or ""
        low = text.lower()
        if any(pat in low for pat in COMPLAINT_PATTERNS):
            quote = f'[{rv.get("rating", "?")}*] "{text.strip()[:180]}"'
            if len(quote) > len(best):
                best = quote
    return best, bool(best)


def overwhelm_signal(review_count: int, complaint: bool, hours: str) -> str:
    """Heuristic: who looks overwhelmed by phone volume?"""
    score = []
    if review_count >= 100:
        score.append("high-volume")
    elif review_count >= 40:
        score.append("steady-volume")
    if complaint:
        score.append("missed-call-complaints")
    if "24" in hours or "Open 24" in hours:
        score.append("claims-24/7")
    if not score:
        return "low-signal"
    return "; ".join(score)


def pitch_angle(name: str, review_count: int, complaint: bool,
                no_website: bool) -> str:
    bits = []
    if complaint:
        bits.append("customers already publicly report missed callbacks")
    if review_count >= 100:
        bits.append(f"{review_count} reviews = serious inbound volume to drop")
    elif review_count >= 40:
        bits.append(f"{review_count} reviews = real call flow")
    if no_website:
        bits.append("no website -> phone IS the funnel")
    if not bits:
        bits.append("local solo/small team, calls go to voicemail on the tools")
    return "; ".join(bits)


def main() -> None:
    test = "--test" in sys.argv
    key = load_key()
    anchors = ANCHORS[:1] if test else ANCHORS
    trades = TRADES[:1] if test else TRADES
    max_req = 3 if test else MAX_REQUESTS

    pool: dict[str, dict] = {}    # place_id -> row
    requests_made = 0
    dropped_franchise = dropped_geo = 0

    for trade in trades:
        for anchor in anchors:
            if requests_made >= max_req or len(pool) >= int(TARGET * 1.4):
                break
            query = f"{trade} {anchor}"
            token = None
            for _page in range(MAX_PAGES):
                if requests_made >= max_req:
                    break
                if token:
                    time.sleep(PAGE_TOKEN_DELAY)
                res = search_text(query, key, token)
                requests_made += 1
                if res.get("_error"):
                    print(f"  ! {query}: {res['_error']}")
                    break
                for p in res.get("places", []):
                    pid = p.get("id")
                    if not pid or pid in pool:
                        continue
                    name = (p.get("displayName") or {}).get("text", "")
                    addr = p.get("formattedAddress", "")
                    if is_franchise(name):
                        dropped_franchise += 1
                        continue
                    if not in_illawarra(addr):
                        dropped_geo += 1
                        continue
                    hours_list = (p.get("regularOpeningHours") or {}).get(
                        "weekdayDescriptions", [])
                    hours = " | ".join(hours_list)
                    rc = int(p.get("userRatingCount") or 0)
                    complaint_quote, has_complaint = mine_reviews(
                        p.get("reviews", []))
                    website = p.get("websiteUri", "")
                    no_website = not website
                    pool[pid] = {
                        "business_name": name,
                        "phone": p.get("nationalPhoneNumber")
                        or p.get("internationalPhoneNumber", ""),
                        "address": addr,
                        "working_hours": hours,
                        "google_rating": p.get("rating", ""),
                        "review_count": rc,
                        "call_overwhelm_signal": overwhelm_signal(
                            rc, has_complaint, hours),
                        "responsiveness_complaint_quote": complaint_quote,
                        "pain_point_pitch_angle": pitch_angle(
                            name, rc, has_complaint, no_website),
                        "website": website,
                        "no_website": "YES" if no_website else "",
                        "primary_type": p.get("primaryTypeDisplayName", {}).get(
                            "text", "") if isinstance(
                            p.get("primaryTypeDisplayName"), dict) else "",
                        "suburb": suburb_of(addr),
                        "maps_url": p.get("googleMapsUri", ""),
                        "business_status": p.get("businessStatus", ""),
                    }
                token = res.get("nextPageToken")
                if not token:
                    break
            print(f"  {query!r}: pool={len(pool)} reqs={requests_made}")

    rows = [r for r in pool.values()
            if r["business_status"] != "CLOSED_PERMANENTLY"]
    # Best prospects first: complaints + volume float to the top.
    rows.sort(key=lambda r: (
        bool(r["responsiveness_complaint_quote"]),
        r["review_count"] if isinstance(r["review_count"], int) else 0,
    ), reverse=True)
    rows = rows[:TARGET]

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(rows)

    with_complaints = sum(1 for r in rows if r["responsiveness_complaint_quote"])
    no_site = sum(1 for r in rows if r["no_website"])
    print(f"\n--- DONE ---")
    print(f"requests: {requests_made}  |  dropped franchise: {dropped_franchise}"
          f"  |  dropped non-Illawarra: {dropped_geo}")
    print(f"wrote {len(rows)} prospects -> {OUT_CSV.relative_to(ROOT)}")
    print(f"  with public missed-call complaints: {with_complaints}")
    print(f"  with NO website (phone is the funnel): {no_site}")


if __name__ == "__main__":
    main()

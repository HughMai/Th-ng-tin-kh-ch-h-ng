"""
clone_client.py — provision a new GHL client sub-account from the Speed-to-Lead snapshot.

Replaces the brittle Playwright-per-client idea. Flow (see references/ghl-speed-to-lead-snapshot.md):
  1. You build the template ONCE in the GHL UI and save it as a Snapshot.
  2. This script clones that snapshot into a fresh sub-account via the v2 API and
     swaps the §0 per-client variables (BusinessName, BusinessPhone, ...).
  3. You still do the manual bits the API can't: number provisioning, AU A2P, go-live approval.

Usage:
  python clone_client.py \
      --name "Coast Electrical" \
      --phone "0242000000" \
      --owner-mobile "04xxxxxxxx" \
      --trade "electrical" \
      --timezone "Australia/Sydney"

  python clone_client.py --dry-run ...    # print what would happen, hit no endpoints

Env (agents/onboarder/.env or agents/hermes/.env):
  GHL_PRIVATE_TOKEN   Agency-level Private Integration token (Settings -> Private Integrations)
  GHL_COMPANY_ID      Your agency/company id
  GHL_SNAPSHOT_ID     Id of the saved "Speed-to-Lead v1" snapshot
"""

import os
import sys
import argparse
import logging

import httpx
from dotenv import load_dotenv

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "hermes", ".env"))  # fall back to shared keys

logging.basicConfig(level=os.getenv("ONBOARDER_LOG_LEVEL", "INFO"), format="%(levelname)s %(message)s")
log = logging.getLogger("onboarder")

BASE_URL = "https://services.leadconnectorhq.com"
API_VERSION = "2021-07-28"

TOKEN = os.getenv("GHL_PRIVATE_TOKEN")          # AGENCY-level PIT: create/list sub-accounts
COMPANY_ID = os.getenv("GHL_COMPANY_ID")
SNAPSHOT_ID = os.getenv("GHL_SNAPSHOT_ID")
# Custom Values / Custom Fields are LOCATION-level scopes — an agency PIT cannot hold them.
# Set this to a Location-level PIT (created inside the sub-account, with Custom Values scope)
# to let the script set per-client values. If unset, custom values are skipped (set them in the UI).
LOCATION_TOKEN = os.getenv("GHL_LOCATION_TOKEN")


def headers(token: str | None = None) -> dict:
    return {
        "Authorization": f"Bearer {token or TOKEN}",
        "Version": API_VERSION,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def create_location(client: httpx.Client, v: dict) -> str:
    """Create a sub-account from the snapshot. Returns the new locationId."""
    body = {
        "name": v["name"],
        "companyId": COMPANY_ID,
        "phone": v["phone"],
        "timezone": v["timezone"],
        # VERIFIED 2026-06-21: top-level "snapshotId" works with an agency Private Integration
        # token and is NOT gated to SaaS-mode. POST /locations/ returns 201 and clones the snapshot.
        "snapshotId": SNAPSHOT_ID,
    }
    log.info("Creating sub-account '%s' from snapshot %s", v["name"], SNAPSHOT_ID)
    r = client.post(f"{BASE_URL}/locations/", headers=headers(), json=body)
    r.raise_for_status()
    data = r.json()
    location_id = data.get("id") or data.get("location", {}).get("id")
    if not location_id:
        raise RuntimeError(f"No locationId in create response: {data}")
    log.info("Created location %s", location_id)
    return location_id


def upsert_custom_values(client: httpx.Client, location_id: str, values: dict) -> None:
    """Set the §0 per-client variables. Updates existing custom values by name, creates if missing.

    Needs a LOCATION-level token (GHL_LOCATION_TOKEN) — the agency PIT can't hold Custom Values scope.
    """
    if not LOCATION_TOKEN:
        log.warning(
            "GHL_LOCATION_TOKEN not set — skipping custom values. The agency token can't set them "
            "(Custom Values is a location-level scope). Either set these in the UI for location %s, "
            "or create a Location-level Private Integration (with Custom Values scope) inside that "
            "sub-account and put its token in GHL_LOCATION_TOKEN. Values to set: %s",
            location_id, ", ".join(f"{k}={v}" for k, v in values.items()),
        )
        return

    h = headers(LOCATION_TOKEN)
    r = client.get(f"{BASE_URL}/locations/{location_id}/customValues", headers=h)
    if r.status_code in (401, 403):
        log.error(
            "Custom Values returned %s with GHL_LOCATION_TOKEN. Ensure it's a LOCATION-level PIT for "
            "location %s with 'View/Edit Custom Values' scope. (Location was still created.)",
            r.status_code, location_id,
        )
        return
    r.raise_for_status()
    existing = {cv["name"]: cv["id"] for cv in r.json().get("customValues", [])}

    for name, value in values.items():
        payload = {"name": name, "value": value}
        if name in existing:
            url = f"{BASE_URL}/locations/{location_id}/customValues/{existing[name]}"
            resp = client.put(url, headers=h, json=payload)
            action = "updated"
        else:
            url = f"{BASE_URL}/locations/{location_id}/customValues"
            resp = client.post(url, headers=h, json=payload)
            action = "created"
        resp.raise_for_status()
        log.info("Custom value %s: %s = %s", action, name, value)


def build_variables(args) -> dict:
    """The §0 tokens. Keys must match the custom-value names defined in the snapshot."""
    return {
        "BusinessName": args.name,
        "BusinessPhone": args.phone,
        "OwnerMobile": args.owner_mobile,
        "Trade": args.trade,
        "Timezone": args.timezone,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Clone the Speed-to-Lead snapshot into a new GHL sub-account.")
    p.add_argument("--name", help="Trading name (BusinessName)")
    p.add_argument("--phone", help="Line leads call (BusinessPhone)")
    p.add_argument("--owner-mobile", help="Where lead alerts go (OwnerMobile)")
    p.add_argument("--trade", default="electrical", help="Trade wording for copy")
    p.add_argument("--timezone", default="Australia/Sydney", help="GHL location timezone")
    p.add_argument("--dry-run", action="store_true", help="Print actions without calling the API")
    p.add_argument("--check", action="store_true", help="Print your companyId (and locations) from the token, then exit")
    p.add_argument("--location-id", help="Skip create; only set custom values on this existing location")
    args = p.parse_args()

    if args.check:
        if not TOKEN:
            log.error("Missing env var: GHL_PRIVATE_TOKEN")
            return 1
        with httpx.Client(timeout=30) as client:
            r = client.get(f"{BASE_URL}/locations/search", headers=headers())
            r.raise_for_status()
            locs = r.json().get("locations", [])
            if not locs:
                log.error("No locations found for this token.")
                return 1
            print(f"\nGHL_COMPANY_ID={locs[0].get('companyId')}\n")
            print("Locations on this token:")
            for loc in locs:
                print(f"  {loc.get('id')}  {loc.get('name')}")
        return 0

    for flag, val in (("--name", args.name), ("--phone", args.phone), ("--owner-mobile", args.owner_mobile)):
        if not val:
            p.error(f"{flag} is required (unless using --check)")

    variables = build_variables(args)

    if args.dry_run:
        log.info("[dry-run] Would create sub-account '%s' from snapshot %s", args.name, SNAPSHOT_ID)
        for k, val in variables.items():
            log.info("[dry-run]   %s = %s", k, val)
        log.info("[dry-run] Then: provision number + AU A2P + go-live approval (manual).")
        return 0

    missing = [n for n, val in (("GHL_PRIVATE_TOKEN", TOKEN), ("GHL_COMPANY_ID", COMPANY_ID), ("GHL_SNAPSHOT_ID", SNAPSHOT_ID)) if not val]
    if missing:
        log.error("Missing env vars: %s", ", ".join(missing))
        return 1

    with httpx.Client(timeout=30) as client:
        if args.location_id:
            location_id = args.location_id
            log.info("Skipping create; setting custom values on existing location %s", location_id)
        else:
            location_id = create_location(client, {"name": args.name, "phone": args.phone, "timezone": args.timezone})
        upsert_custom_values(client, location_id, variables)

    print(f"\nDone. Location {location_id} configured.")
    print("Manual next steps (API can't do these): provision/forward number, AU A2P registration, test, then approve go-live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

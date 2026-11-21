# Google Ads — import-ready assets

> **Live account (15/11/2026):** 2 campaigns. **Werich** covers installs across miền Tây on Manual CPC: cửa cuốn ₫10k, cửa kéo and nhôm kính ₫5k, ₫150k/day. **SUA-CT** covers repairs within 10 km of the shop, capped at ₫4k a click, ₫50k/day.
> Links to both campaigns in Google Ads, and every setting: [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md), the 2026-11-15 block at the top.
> The CSVs and the `launch/` pack below are the original import plan, not the live structure. Their Final URLs (`/cua-…-can-tho`, `/sua-chua-…`) predate the 12/11 move to `/lp/*`. **Don't re-import them.**
> **Where the live ads and sitelinks land:** the daily review's `🔗 Where ads land now` section reads every serving ad and sitelink from the account each morning and flags any that isn't on an `/lp` page ([`agent/README.md`](agent/README.md)).

**Written:** 2026-08-09 · Strategy and budgets live in
[`../paid-acquisition-plan.md`](../paid-acquisition-plan.md). This folder is just the
paste-able version, so launch day is an import rather than an afternoon of typing.

> **2026-11-07: set up from [`SETUP-RUNBOOK.md`](SETUP-RUNBOOK.md), not from this README.**
> The research in `reports/Effective Google Ads for HTP.md` found that several steps below
> don't work in Vietnam or no longer exist: forwarding numbers, the Language setting, the
> +20% mobile bid, and four campaigns on a 3–4tr₫ budget. Those sections are marked
> *superseded* and kept for history. The CSVs were current on 2026-11-07 (their changes that
> day are in runbook §10); since 10/11 the live account no longer matches them (see the top note). **Launch = C2 installs + C4 brand at 5tr₫/month; Dad answers 0913 574 077.**

| File | Rows | What it is |
|---|---|---|
| `google-ads-keywords.csv` | 48 | Keywords across 4 campaigns / 12 ad groups, with match type and a starting Max CPC (ignored under Maximize Clicks) |
| `google-ads-negatives.csv` | 80 | 73 for a shared list (blank Campaign column) + 7 campaign-level for C2 (the launch campaign). Apply **before** the first impression |
| `google-ads-rsa.csv` | 13 ads | Responsive search ads — 190 headlines, 51 descriptions, every Final URL utm-tagged, no phone numbers in ad text |

**Validated** against Google's limits: longest headline 29/30, longest description 82/90,
every ad has ≥3 headlines and ≥2 descriptions, no duplicate headline inside an ad, every
Final URL points at a real page on `hungthanhphat.vn` and carries `utm_source=google&utm_medium=cpc`.

## How to load

1. Create the Google Ads account. Set **currency VND** and **timezone Asia/Ho_Chi_Minh** —
   neither can be changed later without starting a new account.
2. Install **Google Ads Editor** (free desktop app). Bulk paste is far less error-prone
   than the web UI for this volume.
3. `Account → Import → From file`, one CSV at a time. Editor maps the columns by header.
4. Review everything in Editor, then **Post**.

## ~~Set by hand after import~~ (superseded: runbook §3–4)

| Setting | Value |
|---|---|
| Campaign type | Search only. **Uncheck Display Network** — it is on by default and will eat the budget |
| Locations | ~~Cần Thơ + 15km radius~~ Live 15/11: installs = 5 miền Tây provinces, repairs = 10 km (runbook) |
| Location option | **Presence: people in your targeted locations.** The default includes "people interested in", which spends on HCM researchers |
| Language | Vietnamese |
| Ad schedule | 07:00–19:00, Mon–Sat |
| Device bid adjust | Mobile +20% |
| Bid strategy | **Maximise Clicks, max CPC cap 8.000₫** until 15–20 conversions land. Then Maximise Conversions |
| Daily budgets | C1 100.000₫ · C2 50.000₫ · C3 50.000₫ · C4 10.000₫ |

## ~~Assets to attach~~ (superseded: runbook §3c; forwarding numbers aren't offered in Vietnam, and sitelinks can't point to zalo.me)

- **Call asset** → 0945 042 345, scheduled 07:00–19:00. Use Google's forwarding number so
  calls are tracked as conversions automatically.
- **Location asset** → link the Google Business Profile. ⭐ **This is what makes the ads
  eligible to appear on Google Maps** — the paid pin above the organic three, and the whole
  reason ads are the bypass around Wall 1.
- **Sitelinks** → Bảng giá · Công trình thật · Cửa nhôm kính · Liên hệ Zalo
- **Callouts** → Sửa xong mới thanh toán · Xưởng thật từ 2005 · Không phí đi lại · Có mặt trong ngày
- **Structured snippet** (Dịch vụ) → Sửa motor · Thay remote · Chỉnh ray · Thay lò xo · Bình lưu điện · Thay kính

## ~~Conversions to import from GA4~~ (superseded: runbook §2; all three events primary, with values)

Site tracking is already live behind env vars (`paid-acquisition-plan.md` §2.8). Once
`NEXT_PUBLIC_GA_MEASUREMENT_ID` and `NEXT_PUBLIC_GOOGLE_ADS_ID` are set in Vercel, import
these three from GA4 and mark **`form_submit` and `call_click` as primary**:

`form_submit` · `call_click` · `zalo_click`

## ⚠️ Before these go live

- **Claims removed 2026-11-07** (checked against the live site and the claims register):
  `Đại Lý Mitadoor Cần Thơ` (2 headlines + the 2-keyword "Dai ly Mitadoor" ad group; still
  zero mentions on the site), `báo giá trong 30 phút` (2 headlines + 2 descriptions; never
  published, and publishing it commits the family), `500+ Công Trình Cần Thơ` (no records proof,
  banned by the 2026-11-06 fact-check, though the site itself still shows it). Each was swapped
  for a claim that's already live. Re-add Mitadoor once it's on the site.
- **No warranty claim appears anywhere in these ads**, deliberately. HTP's 2–3 năm is
  unwritten (`competitor-pricing.md` §7). Once the tiers are written down, that becomes the
  strongest unused headline available.
- Every price in the ads (`300.000đ`, `1.500.000đ`) is copied from the live FAQ on
  `/sua-chua-cua-cuon-can-tho`. **If those page numbers change, change these too.**

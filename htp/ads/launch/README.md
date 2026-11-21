# Launch import pack: C1 repairs + C4 brand only

> **History, don't import this pack.** The live account is now `Werich` (installs, miền Tây) plus `SUA-CT` (repairs, 10 km). Its settings and links are in [`../SETUP-RUNBOOK.md`](../SETUP-RUNBOOK.md), 2026-11-15 block.

> **2026-11-09:** the launch switched from installs (C2) to **repairs (C1)**, Hughie's call: the goal is "see the ad, call Dad", and repair searchers call. C2 is parked in the master CSVs.

Built from the master CSVs one folder up, filtered to the two launch campaigns. **Import these files, not the master ones.** The master files also contain C2 (installs) and C3 (nhôm kính), and Google Ads Editor creates every campaign it finds in a file.

If you change the master CSVs, have this pack rebuilt (ask Claude), or the two will drift apart.

## Order (Google Ads Editor → Account → Import → From file)

| # | File | What it creates |
|---|---|---|
| 1 | `1-keywords.csv` | Campaigns C1 and C4, their 6 ad groups and 26 keywords (exact and phrase) |
| 2 | `2-ads.csv` | 6 responsive search ads (5 in C1, 1 in C4) |
| 3 | `3-negatives-campaign-C1.csv` | 7 campaign-level negatives on C1 (brand terms, `cửa tự động`, `cửa kính lùa`) |
| 4 | `4-shared-negatives-HTP-chung.txt` | **Not an Editor import.** In the web UI: Tools → Shared library → Negative keyword lists → `+` → name `HTP chung` → paste all 73 lines → Save → apply to C1 and C4. The quotes mean phrase match; lines without quotes are broad |

The files are UTF-8 with BOM, so the Vietnamese survives Excel and Editor. If Editor's preview shows `Cá»­a` instead of `Cửa`, stop and re-import with encoding set to UTF-8.

## Before you press Post in Editor

1. **Set both campaigns to Paused.** Nothing should serve before the website is deployed and the §5 pre-flight passes.
2. Set every value in runbook §3a and §4 (the settings are the same for C1, except the CPC cap comes from the repair keywords):
   - **Budget:** C1 135.000₫ (150.000₫ if there's no C4), C4 10.000₫.
   - **Networks:** Search only.
   - **Locations:** 15 km radius around 235–237 Võ Văn Kiệt, then exclude Vĩnh Long and Đồng Tháp. Location option: Presence.
   - **Bidding:** Maximize clicks with the CPC cap.
   - **Ad schedule:** Dad's hours.
   - **AI Max** and **automatically created assets:** both off.
3. Set the C1 pins and assets from runbook §12 (C1 import, C1 assets):
   - **Call:** 0913 574 077.
   - **Sitelinks:** 4.
   - **Callouts:** 5.
   - **Structured snippet:** 1.
   - **Location:** from the linked Google Business Profile.
4. Post, then check in the web UI that both campaigns show **Paused** and nothing shows Disapproved.

## Images and logo (`images/`)

Only clean photos are used. Most project photos carry stamped red text (name, slogan, date), and Google rejects images with text overlaid on them.

| File | Use as |
|---|---|
| `sq-1` … `sq-6` (960×960) | Square images (1:1). Cửa cuốn, cửa kéo, a fitter at work, the workshop |
| `land-1` … `land-3` (1200×628 / 960×503) | Landscape images (1.91:1) |
| `logo-1200.png` (1200×1200) | Business logo, the HTP seal on the site's navy (the cream "HTP" disappears on white) |

- **Business name:** `Hưng Thành Phát Door` (20 characters, as on the GBP and the site). Name and logo assets need advertiser verification first.
- `sq-6` / `land-1` show the shop sign, which has phone numbers and the Mitadoor banner on it. It's real signage, not overlaid text, but if Google rejects them, delete those two and keep the rest.

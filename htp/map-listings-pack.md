# HTP Map & Index Listings Pack — Apple, Bing, OpenStreetMap

**Written:** 2026-08-09. Companion to `htp/submission-pack.md` (§0 NAP is the source of truth — this file never overrides it).
**Total execution time:** ~35 phút. All three need Hughie's own logins — nothing here can be submitted by the agent.

> ⚠️ **Rule above all others:** paste the NAP from `submission-pack.md` §0 **verbatim**. Given the brand-confusion problem (Hưng Thịnh Phát, Huy Thành Phát, Thành Phát Door, Nam Thành Phát, and a *Thép Hưng Thành Phát* in HCMC), a citation with a shortened or wrong address is worse than no citation at all.

---

## 0. The exact values — same for all three

| Field | Value |
|---|---|
| Business name | `Hưng Thành Phát Door` |
| Legal name | `Công Ty TNHH SX – TM – DV Hưng Thành Phát` |
| Street | `235–237 (281 cũ) Võ Văn Kiệt` |
| Ward / District | `P. Bình Thủy, Q. Bình Thủy` |
| City / Country | `TP. Cần Thơ, Việt Nam` |
| Phone (primary) | `+84 945 042 345` |
| Phone (second) | `+84 913 574 077` |
| Email | `hungthanhphat6688@gmail.com` |
| Website | `https://hungthanhphat.vn` |
| Hours | `08:00–17:30, Thứ 2 – Thứ 7` (Mo–Sa) |
| Founded | `2005` |

**Never use** the old address `105 Đường 3/2`.

---

## 1. Apple Business Connect (~20 phút) — ✅ Vietnam confirmed supported

**URL:** https://businessconnect.apple.com
**Login:** an Apple ID. Use one the family will keep — this becomes the permanent owner of the listing. Not a throwaway.

### Steps

1. Sign in → **Add your business** → search for `Hưng Thành Phát` first. Apple Maps may already hold a scraped, unclaimed record. If it exists, **claim** it rather than creating a duplicate.
2. Enter the NAP from §0.
3. **Verify the pin location on the map manually.** Vietnamese street numbering is often badly geocoded in Apple Maps — do not trust the auto-placed pin. Drag it onto the actual xưởng frontage on Võ Văn Kiệt.
4. **Verification:** Apple will ask to confirm ownership — usually a phone call/SMS to the listed number, or a document upload. Have ready:
   - Giấy phép kinh doanh (GPKD) with the Võ Văn Kiệt address
   - CCCD of whoever is named on it
   - If the GPKD still carries the **old** address, stop and read §4 first — that's a bigger problem than this listing.
5. Fill the rest:

**Category:** Apple's taxonomy is not Google's. Pick the nearest available — likely under *Shopping → Home & Garden* or *Services → Home Services*. Do not force an exact match; category weight on Apple Maps is low.

**Hours:** Mon–Sat 08:00–17:30. Leave Sunday closed.

**Photos** (reuse the GBP set from `submission-pack.md` §5):
- 1 × mặt tiền xưởng (this becomes the place-card hero — pick the best one)
- 1 × đội thợ
- 6–8 × công trình

**Description (paste as-is):**

> Xưởng sản xuất và lắp đặt cửa cuốn, cửa kéo, cửa nhôm kính tại Cần Thơ từ năm 2005. Hơn 500 công trình tại Cần Thơ và Đồng Bằng Sông Cửu Long. Khảo sát và báo giá miễn phí trong 24 giờ. Nhận sửa chữa, bảo trì cửa cuốn tận nơi.

**Action links:** set the website to `https://hungthanhphat.vn` and the phone to `+84 945 042 345` so the place card gets a tappable Gọi button.

### Why this is worth 20 minutes

Apple Maps is a completely separate index from Google — nothing you've done for GBP or GSC touches it. Every iPhone user in Cần Thơ who asks Siri or opens Maps is searching an index HTP does not currently exist in, and no competitor in the `backlink-analysis.md` set has claimed a card.

---

## 2. Bing Places (~5 phút go/no-go) — ⚠️ Vietnam support unconfirmed

**URL:** https://www.bingplaces.com
**Login:** a Microsoft account (free).

### Do this first, before investing any time

Start the **Add a business** flow and open the **Country/Region** dropdown.

- **If Việt Nam / Vietnam is listed** → continue, paste §0, done in ~10 more minutes.
- **If it is not listed** → **stop.** Bing Places has historically covered a short list of markets that excluded Vietnam, and Microsoft publishes no current country list. Don't fight it.

### If it's unsupported — do this instead (better use of the 15 minutes anyway)

**Bing Webmaster Tools** — https://www.bing.com/webmasters — is global with no country gating, and it's arguably the higher-value target:

1. Add `hungthanhphat.vn`. **Import from Google Search Console** — one click, since GSC is already verified on `sc-domain:hungthanhphat.vn`. No new DNS record needed.
2. Submit the sitemap: `https://hungthanhphat.vn/sitemap.xml`
3. Use **URL Submission** on the pages still stuck in *Discovered – not indexed* (list in `search-domination-plan.md` §5). Bing's quota is far more generous than Google's ~10/day.

This matters in 2026 because Bing's index is what feeds Copilot and part of ChatGPT's search layer. Getting indexed there is how HTP becomes answerable to an AI assistant — a surface no competitor in this market is thinking about.

> Note: this is a **web-index** action, not a citation. It doesn't replace the NAP work — it's a better use of the same slot.

---

## 3. OpenStreetMap (~10 phút) — ✅ global

**URL:** https://www.openstreetmap.org → Sign Up (email only, free)

### Steps

1. Search `Võ Văn Kiệt Cần Thơ`, zoom to the xưởng.
2. Click **Edit** (the iD editor) → **Point** → click the exact building.
3. Search the preset for `Door` — pick **Door Shop** if offered; otherwise Building/Hardware Store.
4. Open **Add field → All tags** (the `{}` icon) and set these exactly:

```
name = Hưng Thành Phát Door
operator = Công Ty TNHH SX - TM - DV Hưng Thành Phát
shop = doors
craft = window_construction
addr:housenumber = 235-237
addr:street = Võ Văn Kiệt
addr:district = Bình Thủy
addr:city = Cần Thơ
addr:country = VN
phone = +84 945 042 345
website = https://hungthanhphat.vn
email = hungthanhphat6688@gmail.com
opening_hours = Mo-Sa 08:00-17:30
start_date = 2005
description = Xưởng sản xuất và lắp đặt cửa cuốn, cửa kéo, cửa nhôm kính
```

5. Changeset comment: `Add Hưng Thành Phát Door (door manufacturer), Bình Thủy, Cần Thơ` → **Upload**.

### OSM rules that will get your edit reverted if you break them

- **No marketing copy.** OSM is a map database, not a directory. Do **not** paste "đền 200%", "báo giá 24 giờ", or "lắp xong mới thanh toán" into `description`. Facts only.
- **No logos or photos.** Not a thing on OSM.
- **Only map what physically exists** at that point. One node for the xưởng, nothing else.
- Edits are public and attributed to your account forever. Use a real account, edit honestly.

### Why bother

OSM data flows downstream into a long tail of apps, GPS units, delivery/logistics tools and map SDKs that don't license Google. It's permanent, free, and nobody has to approve it.

---

## 4. ⚠️ Check this before doing any of the above

All three verifications may ask for the **giấy phép kinh doanh**. If the GPKD — or the national business registry — still shows the pre-2022 address (`105 Đường 3/2`), then:

- Apple/Bing verification may fail or lock in the wrong address, **and**
- the ~20 registry-scraper sites (`masothue.com`, `infodoanhnghiep.com`, `tratencongty.com`, …) are all publishing that wrong address automatically.

Check the MST on https://dangkykinhdoanh.gov.vn first. Fixing it at the source is the single highest-leverage citation action available, and it makes all three of the listings below correct on the first try instead of needing edits later.

---

## Thứ tự làm (1 buổi, ~35 phút)

| # | Việc | Thời gian |
|---|---|---|
| 0 | Kiểm tra địa chỉ trên GPKD / dangkykinhdoanh.gov.vn | 5 phút |
| 1 | OpenStreetMap (không cần duyệt, xong ngay) | 10 phút |
| 2 | Apple Business Connect (nộp → chờ duyệt) | 20 phút |
| 3 | Bing Places — mở dropdown quốc gia, có VN thì làm, không thì chuyển qua Bing Webmaster Tools | 5–15 phút |

**Verify sau 7 ngày:** tìm `Hưng Thành Phát` trên Apple Maps (iPhone) và openstreetmap.org. Ghi kết quả vào `search-domination-plan.md` §11 (bảng đo hàng tháng).

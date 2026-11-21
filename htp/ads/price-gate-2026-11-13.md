# Prices gated: one "từ" price on the page, the full list by Zalo

**Written:** 2026-11-13 · **Owner:** Hughie · **Status:** live (Website-HTP `9a70d8d`, then `74af0b9`)

> **Update, same evening (`74af0b9`), from Hughie:**
>
> - **Site:** each hidden price is a **"Liên hệ" button that calls the hotline**, not a lock with a blurred shape.
> - **Ad pages:** the **price section is gone entirely**: tables, gate box and notes. The hero's "từ" price is the only figure; the full list comes from the form.
>
> Sections 1–2 below describe the first version; read them with these two changes.

**Why:** Hughie wants visitors to call or leave a number instead of reading the whole price list and shopping elsewhere. In the Hormozi review the same day he chose option A out of these two:

- **A:** keep one starting price, gate the rest. Chosen.
- **B:** hide every price, which would also have meant rewriting the ad copy.

**Works with:** [`lp-hormozi-rebuild-2026-11-13.md`](lp-hormozi-rebuild-2026-11-13.md) (the Value Equation rebuild of the 14 `/lp` pages, same day).

---

## 1. The rule

- **Shown:** one starting price per product family, always written as "từ X". It sits in:
  - the hero teaser on the ad pages;
  - the "Giá khởi điểm" list on the bảng giá pages;
  - the product cards;
  - FAQ answers.
- **Hidden:** every row's own price (per model, per size, per thickness, per repair) and every upper bound of a range ("từ X **đến Y**"). Each hidden cell shows a lock and a blurred shape. The shape is drawn by CSS, so no figure is in the HTML.
- **Under every price table:** a gate.
  - Install products: "Ghi số Zalo, nhận bảng giá đầy đủ trong 1–2 phút", a one-field form and the call link. The CRM bot sends `catalog-htp.pdf`, which holds the full retail (KH) list.
  - Repairs: "Giá sửa tùy tình trạng cửa", with call and Zalo buttons, because there is no repair price list to send.

## 2. Where

| Surface | Change |
|---|---|
| 14 `/lp/*` ad pages | Table cells hidden; gate under the table (repair pages: call). FAQ answers trimmed to "từ" prices. **Sticky header** with an amber call button on every page and every width. |
| `/bao-gia-cua-cuon-can-tho` | Nan cards, tấm liền, song ngang hidden; one gate per section; the "Liên hệ" FAQ entry becomes "Sao web không ghi giá từng mẫu?" |
| `/bang-gia-cua-keo-can-tho`, `/bang-gia-cua-nhom-kinh-can-tho`, `/bang-gia-phu-kien-can-tho` | Rows hidden, gate under each table. Motor picker shows the tier but no price. Surcharges (kính mờ, kính hộp) say "tính thêm theo m²". |
| Product pages (cửa kéo, kéo thép, cuốn nhôm, nhôm kính, lan can) | Size → price tables hidden, gate under each. |
| `/sua-chua-cua-cuon-can-tho` | Repair table hidden, call gate. |
| `/phu-kien-cua-cuon-can-tho` | Motor and phụ kiện tables hidden, gate. |
| District and product FAQs, 2 blog posts, `llms.txt` | Ranges cut to "từ X". `llms.txt` now says the full list is sent by Zalo. Its "thay motor mới" line was corrected to the CRM's "từ 3.300.000 ₫ (kèm remote)"; it used to say 1.5–4tr. |

Checked in the build:
- No row price appears in visible text, JSON-LD or client payloads. The nan catalogue and the motor picker are client components, so their prices are stripped before they become props.
- The only figure left that isn't a "từ" price is one illustrative sentence in the motor blog post ("cửa 30 triệu lắp motor 600.000đ là lãng phí").

## 3. What to watch

- **Leads per page** (`price_gate` is the new `data-track`; the CRM source names the section, e.g. "Báo giá cửa cuốn · tấm liền"). Compare 14 days before and after 13/11, alongside the Hormozi rebuild numbers.
- **Organic rank** for "bảng giá / báo giá cửa cuốn Cần Thơ". These pages ranked partly on having the full list. If they drop, the easy fix is to show the cheapest row of each table again.
- **Ad message match.** The ads still say "Bảng Giá Cửa Kéo Theo m²". The pages keep every row and "từ" prices and put the full list one field away. If Google lowers landing-page experience on the bảng giá sitelinks, revisit the ad wording (option B).
- **Bot capacity.** Every gate sends the catalog, and the bot caps sends per day (`CATALOG_DAILY_MAX`). If gate leads spike, check the CRM's "Chưa gửi được catalog" touches.

## 4. To undo

The rendering is in `components/PriceGate.tsx` (`HiddenPrice`) and `RowPrice` in `components/bang-gia/parts.tsx`. The data in `lib/bang-gia-data.ts` is untouched. Reverting `9a70d8d` brings every number back.

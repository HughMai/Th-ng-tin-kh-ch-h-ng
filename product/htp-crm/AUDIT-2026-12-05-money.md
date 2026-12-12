# HTP CRM money-path audit, 2026-12-05

Scope: làm tròn (S107), đại lý payments (S103), báo giá ↔ đơn sync + chốt lock (S105), totals, pricing.
Baseline: `tests_smoke*.py` 54/54 pass (venv python, PYTHONIOENCODING=utf-8), 09:49.
Repros: `product/htp-crm/audit_repro_2026_12_05.py` (temp DB; each check asserts the correct behaviour, so FAIL = bug present).
Run: `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe audit_repro_2026_12_05.py`

No production code was changed.

## Findings (ranked)

### 1. HIGH: a hand-typed tổng's difference stays on the đơn after it shrinks (R3, CONFIRMED)
- **Where:** `pricing.py:276-278` (`tong_tien`, `tay:` branch), stored by `app.py:265-276` `_lam_tron_tay`, re-applied by `store.py:1649` on every recompute.
- **What's wrong:** "Tự điền" saves the *difference* (`tay:-500000`), not the tổng typed. Delete or shrink a cửa and that difference still comes off the smaller đơn. The only guard is "difference under half the tổng", so a discount sized for a 10tr đơn lands on a 1.2tr đơn without anyone seeing it. For a đại lý the same drop also goes into sổ nợ as a payment line (`recompute_order_value` → `add_debt_entry`).
- **Scenario:** cửa 8.800.000 + Lắp đặt 1.200.000 = 10.000.000, tự điền 9.500.000 (tay:-500.000). Delete the cửa: value_vnd = **700.000**. Right: **1.200.000**. The rest of the cửa total (8.800.000) is gone correctly, but the khách also gets 500.000 (42%) off the remaining line.
- **Minimal fix:** a `tay:` rounding should not outlive a hạng mục change. In `recompute_order_value`, when `ledger_note` is set (any post-chốt edit) and `lam_tron` starts with `tay:`, clear it (`UPDATE orders SET lam_tron=NULL`) before computing `value`, and let the đơn page show "làm tròn tay đã bỏ, điền lại". Or store the typed tổng itself and drop it when `abs(typed - tổng) > 10%`. S107 listed "difference kept after an edit" as open. The size of the error is the new part.

### 2. MEDIUM: the phiếu tính tiền and biên nhận don't add up on a VAT đơn with làm tròn (R2, R2b, CONFIRMED)
- **Where:** `views.py` `invoice_page` (~3575) and `bien_nhan_page` (~3726): S107 removed the "Làm tròn" row but kept Cộng tiền hàng and VAT when `apply_vat` is on.
- **What's wrong:** the customer document prints three numbers where the first two don't sum to the third, with nothing to explain the gap. A khách or their kế toán checking the sum sees an error on HTP's paper.
- **Scenario:** cửa 10.123.000, VAT on, làm tròn xuống trăm nghìn. Phiếu prints Cộng tiền hàng 10.123.000 + VAT 1.012.300 and TỔNG CỘNG **11.100.000** (10.123.000 + 1.012.300 = 11.135.300). The biên nhận also prints VAT 1.012.300 above the rounded TỔNG.
- **Minimal fix:** on VAT đơn only, keep the "Làm tròn" row (S107 dropped it to hide rounding on non-VAT đơn, where it removes Cộng tiền hàng too). Or, on VAT đơn, put the rounding into the VAT-inclusive line as "Giảm" so the rows sum. S107 lists this as open. It is reported here because the paper is customer-facing.

### 3. LOW: báo giá Tổng drifts from the đơn after an inline phụ kiện edit (R1, CONFIRMED)
- **Where:** `store.py:1710-1712` (`sync_quote_from_order`, phụ kiện rows): `gia = don_gia if not None else thanh_tien // so_luong`. The đơn page's inline row form (`views.py:3201-3205`) posts `thanh_tien` as the line total and has no `don_gia`, so `update_order_item` stores `don_gia=NULL`.
- **What's wrong:** S105 says the báo giá Tổng equals the đơn after any edit. With a line total that doesn't divide by SL, the synced phụ kiện rounds down and the báo giá xlsx prints less than the đơn. The đơn also loses those đồng the next time the cửa's phụ kiện are re-saved from Sửa cửa: `order_item_phu_kien` prefills the same floor value.
- **Scenario:** Khóa SL 1 × 350.000, edited inline to SL 3, thành tiền 1.000.000. Đơn 6.000.000, báo giá Tổng **5.999.999**. Right: 6.000.000.
- **Variant (SUSPECTED, not run):** clear the name on an inline phụ kiện row and `clean_phu_kien` drops the nameless line from the báo giá completely (`pricing.py:469`). The báo giá then misses that line's whole thành tiền.
- **Minimal fix:** in the sync, handle a phụ kiện row the way extras already are (`store.py:1699-1702`): if `don_gia * sl != thanh_tien`, write `sl=1, gia=thanh_tien`, and fall back to "Phụ kiện" when the name is empty.

## Repro output (09:52)
```
FAIL R1 sync phụ kiện SL3 x 1.000.000: báo giá Tổng 5,999,999 vs đơn 6,000,000
FAIL R2 phiếu VAT+làm tròn adds up: prints Cộng 10.123.000 + VAT 1.012.300 (=11.135.300) but TỔNG 11,100,000, no Làm tròn row
FAIL R2b biên nhận VAT+làm tròn adds up: VAT row printed next to a rounded TỔNG with no Làm tròn row
FAIL R3 typed tổng after deleting the cửa: đơn now 1.200.000 of lines but value 700,000 (the -500.000 typed for a 10tr đơn still applies)
```

## Checked, no bug found
- `store.doc_paid` (S103): walked named payment, lump payment with no đơn, the 10tr overpay on one đơn, price cut after chốt, and dealer credit. Each one clears the đơn the paper sổ nợ would.
- Chốt lock: every `/bao-gia/{id}/…` route that changes money (hạng mục, phụ kiện, đặt cọc, VAT, làm tròn, ghi chú) calls `_reject_if_ordered`, keyed on `order_id`. A double-tap chốt returns early, and `create_order_from_quote` won't charge a đại lý twice.
- Chốt mid-flight: `create_order`'s placeholder line triggers a recompute with a ledger note, but the đơn isn't in sổ nợ yet and the sync guard skips the unlinked báo giá. Nothing leaks.
- `_lam_tron_tay`: the quote side uses pre-VAT `value_vnd` and the đơn side the sum of lines, so both match `tong_tien`'s input. `tay:0` clears the rounding.

## Not checked (time box)
pricing.py price lookup by size / KH vs ĐL tables (focus 5), báo giá xlsx + hợp đồng totals, `/api/no/tra` (Sổ Thu Chi), KH→ĐL type switch with existing payments, `customer_invoice_page` for a đại lý with a đơn outside sổ nợ.

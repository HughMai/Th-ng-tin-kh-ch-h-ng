# Thuế & hóa đơn — HTP quarterly check runbook

How to read HTP's issued VAT invoices (đầu ra), what the last check found, and the tax dates and rules to keep in mind. Decision: [`decisions/log.md`](../decisions/log.md) "2026-11-27 — Track issued VAT invoices by reading the vInvoice web portal". First run: Session 83.

The rules below come from secondary sources (MISA, Thư viện Pháp luật, KPMG, LuatVietnam), not from the decree texts. The kế toán confirms before anyone acts on them.

## Company facts

- **CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI DỊCH VỤ HƯNG THÀNH PHÁT**, MST `1800711124`.
- E-invoices go through Viettel S-Invoice (vInvoice). Template (mẫu) `1/001`, series (ký hiệu) `C26TTP` for 2026. Numbers restart each year; #C26TTP28 was the first invoice of Q4/2026.
- VAT is filed quarterly (Hughie, 25/11/2026). The khấu trừ method is assumed, not confirmed.
- The CRM charges 10% (`product/htp-crm/pricing.py` `VAT_RATE`). Its "Xuất hóa đơn VAT" box is unticked by default (`views.py` `_vat_toggle`).

## Reading issued invoices (read-only)

1. Open Edge: `playwright-cli -s=vinvoice open https://vinvoice.viettel.vn/ --browser=msedge --headed --persistent`
2. Hughie logs in himself (username + password; no captcha on 27/11/2026). No credentials are stored anywhere, so never type them. Wait until `playwright-cli -s=vinvoice eval "location.href"` no longer contains `/account/login`.
3. Go to `https://vinvoice.viettel.vn/invoice-management/invoice` ("Quản lý hóa đơn đã phát hành"). Leave "Tìm kiếm theo" on "Ngày phát hành", set the first `dd/MM/yyyy` box (Từ ngày) to the quarter start, and click "Tìm kiếm".
4. The URL then holds the filters: `?page=1&size=10&createdDate.greaterThanOrEqual=2026-09-30T17:00:00.000Z&createdDate.lessThanOrEqual=2026-11-27T16:59:59.000Z&supplierId.equals=12107&dateType.equals=0&invoiceStatus.equals=1&invoiceTypeId.notEquals=52&sort=issueDate,desc`. Dates are midnight in Vietnam (UTC+7), written in UTC.
5. The page ignores `size` and shows 10 rows a page. Page through by clicking `.pagination a[aria-label=Next]` with `eval`; clicking the page-number `li` does nothing.
6. Read the rows with `eval` over `table tbody tr` → `td` innerText. Column order: checkbox, STT, Hành động, Mẫu, Số hóa đơn + ngày giờ, Tên người mua, Tổng trước thuế, Tiền thuế, Tổng tiền, Loại tiền, …, Trạng thái (last). Amounts use `.` for thousands.
7. Add up every row except Trạng thái **"Bị thay thế"**; its "Hóa đơn thay thế" row counts instead. Divide tax by pre-tax on each row to check the rate.

Never click Lập hóa đơn, Gửi CQ Thuế, or anything under Hành động: those act on real invoices. The Tiện ích menu hasn't been explored; check what an item does before clicking it. Page snapshots land in `.playwright-cli/`, which is gitignored and contains customer names.

## Check log

| Checked | Period (by issue date) | Invoices | Trước thuế | Thuế GTGT | Tổng tiền |
|---|---|---|---|---|---|
| 27/11/2026 | Tháng 10/2026 | 7 | 149.697.536 | 14.913.754 | 164.611.290 |
| 27/11/2026 | 1/11–27/11/2026 | 8 | 129.450.997 | 12.945.100 | 142.396.097 |
| 27/11/2026 | **Q4 to date** | **15** | **279.148.533** | **27.858.854** | **307.007.387** |
| 10/12/2026 | Tháng 10/2026 | 7 | 149.697.536 | 14.913.754 | 164.611.290 |
| 10/12/2026 | Tháng 11/2026 | 9 | 131.644.747 | 13.164.475 | 144.809.222 |
| 10/12/2026 | 1/12–10/12/2026 | 4 | 42.624.218 | 4.262.422 | 46.886.640 |
| 10/12/2026 | **Q4 to date** | **20** | **323.966.501** | **32.340.651** | **356.307.152** |

10/12/2026 (Orca browser, same URL filter, 3 pages, #C26TTP28–#48): October unchanged; #44 (28/11) is the only new November invoice; #45–#48 in December. #39 still excluded. All 20 at 10% except #32 (8%).

Notes from 27/11/2026:
- #C26TTP39 (10/11) is "Bị thay thế" and was left out. #40 replaced it with the same amount, 1.001.000.
- #C26TTP32 (23/10, 2.800.000 + 224.000) is at **8%**; the other 14 are at 10%. #32 is a "Hóa đơn thay thế" for an invoice issued before 1/10.
- All 15 buyers are companies. The 3 largest invoices are 58% of the quarter's value.
- Input invoices (đầu vào) were not checked.

## Input invoices (đầu vào)

Source: hoadondientu.gdt.gov.vn, logged in with the company MST → Tra cứu hóa đơn → tab "mua vào" → export to Excel. The "bán ra" tab on the same site can cross-check the Viettel totals.

Input VAT is deductible only when:
- it is a hóa đơn GTGT (a hộ kinh doanh's hóa đơn bán hàng doesn't count);
- a purchase of ≥ 5 triệu including VAT is paid by bank transfer from the company account (Luật Thuế GTGT 48/2024, from 1/7/2025; the old threshold was 20 triệu);
- the supplier's MST is still active (check on tracuunnt.gdt.gov.vn before large orders).

A missed input invoice goes into the next period if it only raises the credit carried forward. If it changes the tax payable, the kế toán files a supplementary return (khai bổ sung) for the original period (NĐ 252/2026).

## Calendar

| Date | What |
|---|---|
| ~20/12/2026 | Internal Q4 check: rerun the steps above and check đầu vào |
| 30/12/2026 | Q3 VAT + TNDN tạm nộp due, **only if** the kế toán filed the NĐ 245/2026 extension request (small and micro firms qualify) |
| 31/12/2026 | 8% VAT ends. No extension as of mid-Nov 2026; on 6/11 the Government asked the Ministry of Finance to study one (NQ 353/NQ-CP) |
| 1/2/2027 | Q4 VAT return and payment, Q4 TNDN tạm nộp (31/1 is a Sunday) |
| 31/3/2027 | Quyết toán TNDN 2026 and the 2026 báo cáo tài chính |

Quarterly returns are due on the last day of the first month of the next quarter (30/4, 31/7, 31/10, 31/1). The 20th is the deadline for monthly filers.

## Rules to remember (2026)

- New regime from 1/7/2026: Luật Quản lý thuế 108/2025, NĐ 252/2026 (filing and payment), NĐ 254/2026 (invoices; replaces NĐ 123/2020 and NĐ 70/2025). New return forms from Q3/2026.
- The law sets the invoice date: delivery or finished installation (nghiệm thu, bàn giao). Not at đặt cọc, and not when the customer pays. Wrong timing is fined up to 70 triệu (NĐ 310/2025, from 16/1/2026).
- Every sale needs an invoice, including khách lẻ who don't ask for one (buyer details left blank).
- TNDN: 15% if the prior year's revenue is ≤ 3 tỷ, 17% if ≤ 50 tỷ, otherwise 20% (Luật 67/2025, from tax year 2025). The four quarterly prepayments must reach 80% of the final figure (NĐ 252/2026 Điều 24).
- 3-year TNDN exemption for small and medium firms, counted from their first GCN ĐKDN (NQ 198/2025, NĐ 20/2026).
- Lệ phí môn bài abolished from 1/1/2026.
- Thợ thuê ngoài (no labour contract, or under 3 months): withhold 10% TNCN on each payment ≥ 5 triệu (NĐ 253/2026 raised it from 2 triệu; effective date unconfirmed), unless the worker signs cam kết 08/CK-TNCN.
- Undeclared revenue: back tax plus a fine of 1–3× the tax evaded; from 100 triệu evaded it is a crime (BLHS Điều 200). Buying invoices without real goods: BLHS Điều 203.

## Open questions for the kế toán

1. 8% or 10% for HTP's doors (NĐ 174/2025, Phụ lục I/II)? Q4 invoices are mixed (#32 at 8%).
2. Which quarter is #32 declared in, given it replaces a pre-Q4 invoice?
3. Was the NĐ 245/2026 extension request filed? If so, Q3 payment is due 30/12/2026.
4. TNCN threshold for thợ ngoài: 2 or 5 triệu, and from when?
5. Company registration date (3-year exemption?) and 2025 revenue (15% or 17%)?
6. How are "không VAT" orders invoiced and declared?

## Not built yet

- **Drafts are live** (Session 158, 11/12/2026, Telegram @HoaDonHTPBot): `product/htp-crm/hoadon.py` saves hóa đơn nháp through `createOrUpdateInvoiceDraft` and gets their PDF from `createInvoiceDraftPreview`, as the draft-only vInvoice user `1800711124_1800711124_bot` (group "Bot hóa đơn nháp", IP 187.77.133.39 only; Viettel prefixes the MST to the name typed in the form). A Thường user also needs series access: the cog on its row in Quản lý người dùng (Phân quyền ký hiệu hóa đơn) → mẫu 1/001 → tick C22TTP, the only series (registered 18/04/2022; Viettel rolls the year digits, so 2026 drafts show C26TTP). Without it the save returns `400 INVOICE_SERIAL_ACCESS_DENIED` while the preview still works. Base URL `https://api-vinvoice.viettel.vn/services/einvoiceapplication/api/InvoiceAPI/`, Basic auth. API access is per user: the portal's "Địa chỉ IP" field (admin 1800711124 has `0.0.0.0/0`). HSM signing and the test account turned out not to matter for drafts. Issuing through the API stays unbuilt on purpose.
- **S-Invoice API** (Viettel webservice spec, 11/2024). Login is `POST /auth/login` → send `Cookie: access_token=…`. Sections: issue §7.2, draft §7.9, lookup by `transactionUuid` §7.21, list by date §7.13. Base URL per Viindoo: `https://api-vinvoice.viettel.vn/services/einvoiceapplication/api/`. Needs: API enabled on the account with VPS IP `187.77.133.39` allowed, HSM signing, and the test account `0100109106-509` (password from Viettel's integration contact).
- **"Thuế quý" page in Sổ Thu Chi** built from the two hoadondientu Excel exports; needs one sample file of each.

## Sources

- [Thư Viện Pháp Luật – quarterly filing from 1/7/2026](https://thuvienphapluat.vn/hoi-dap-phap-luat/tu-0172026-ke-khai-thue-theo-quy-vao-ngay-nao-138098495.html)
- [Thư Viện Pháp Luật – 2% VAT cut in 2027?](https://thuvienphapluat.vn/ma-so-thue/phap-luat-thue/nam-2027-con-duoc-giam-2-thue-gia-tri-gia-tang-khong-290351-231939.html)
- [Thư Viện Pháp Luật – invoice timing under NĐ 254/2026](https://thuvienphapluat.vn/banan/tin-tuc/thoi-diem-lap-hoa-don-dien-tu-moi-nhat-tu-0172026-theo-nghi-dinh-2542026ndcp-51143.html)
- [LuatVietnam – NĐ 310/2025 invoice-timing fines](https://luatvietnam.vn/thue-phi-le-phi/xuat-hoa-don-sai-thoi-diem-bi-phat-nhu-the-nao-theo-nghi-dinh-310-2025-nd-cp-565-105769-article.html)
- [LuatVietnam – 5 triệu bank-transfer rule](https://luatvietnam.vn/tin-van-ban-moi/chinh-thuc-hang-hoa-mua-vao-tu-05-trieu-dong-phai-co-chung-tu-thanh-toan-khong-dung-tien-mat-186-102781-article.html)
- [LuatVietnam – TNDN rates, Luật 67/2025](https://luatvietnam.vn/thue-phi-le-phi/thue-suat-thue-tndn-moi-nhat-theo-luat-so-67-2025-qh15-565-104201-article.html)
- [KPMG – NĐ 252/2026](https://kpmg.com/vn/vi/insights/2026/07/decree-252-on-tax-administration.html)
- [Thư Viện Pháp Luật – NĐ 245/2026 extensions](https://thuvienphapluat.vn/ma-so-thue/phap-luat-thue/han-nop-thue-moi-nam-2026-theo-nghi-dinh-2452026ndcp-227240.html)
- [VCCI – TNCN withholding above 5 triệu](https://vcci.com.vn/en/news/thu-nhap-vang-lai-tren-5-trieu-dong-moi-phai-khau-tru-thue-tncn)
- [Viettel S-Invoice webservice spec (PDF)](https://docs.google.com/document/d/1pnLbebmPQBmIuEo0iOhbXgrISllt_i2K/export?format=pdf)

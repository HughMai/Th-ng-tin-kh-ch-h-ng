# Hồ sơ thanh toán — biên bản nghiệm thu + phiếu thu + phiếu chi

Business customers (banks, companies, offices) usually ask for these two papers before they pay or file a payment:

| File | What it is |
|---|---|
| Biên bản nghiệm thu khối lượng hoàn thành (A4) | Bên A (khách) and Bên B (HTP, Giám đốc Mai Văn Trung) agree the work is done: list of hạng mục, khối lượng theo hợp đồng / thực tế, total amount, kết luận, signatures. |
| Phiếu thu, Mẫu 01-TT (A5 landscape) | HTP's receipt under Thông tư 133/2016/TT-BTC. Signed by Giám đốc, Người lập phiếu and Người nộp tiền (no kế toán trưởng or thủ quỹ, same as HTP's existing phiếu thu). |
| Phiếu chi, Mẫu 02-TT (A5 landscape) | The other direction: HTP paying a supplier. Same layout, plus a Hình thức line (tiền mặt / chuyển khoản, vào TK) and a Ngày chuyển / Mã giao dịch line. For a chuyển khoản it is the in-tay paper behind the bank record: sign it, staple the bank's chứng từ (UNC / giấy báo Nợ) to it, and photograph it as the Chi's biên nhận in Sổ Thu Chi. |

## Blank forms (fill by hand)

`mau/bien-ban-nghiem-thu-mau.docx|pdf`, `mau/phieu-thu-mau-01TT.docx|pdf` and `mau/phieu-chi-mau-02TT.docx|pdf`. Print the PDF and fill it in by hand, or open the DOCX in Word and type over the dots.

## A filled set for a new job

1. Copy a job folder, for example `jobs/2026-10-23-shb-hd31/` → `jobs/<yyyy-mm-dd>-<khach>-<hd>/`.
2. Edit `job.json` (fields below).
3. Run from the Enki root:
   ```
   python htp/ho-so-thanh-toan/make_ho_so.py htp/ho-so-thanh-toan/jobs/<folder>/job.json
   ```
   It writes `bien-ban-nghiem-thu.docx/.pdf` and `phieu-thu.docx/.pdf` next to `job.json`. The PDFs need Microsoft Word; without Word you get DOCX only. If a PDF is open in a viewer, close it and run again.
4. Print, sign and stamp. Put the signed scans back in the job folder (e.g. `phieu-thu-da-ky-scan.pdf`) so the set is on file if the customer asks again.

To rebuild the blank forms after changing the layout: `python htp/ho-so-thanh-toan/make_ho_so.py --blank`.

## job.json

| Field | Meaning | Empty / left out |
|---|---|---|
| `ngay` | Ngày nghiệm thu, also the date line "Cần Thơ, ngày …" (`dd/mm/yyyy`) | dots |
| `so_bbnt` | Số biên bản, e.g. `02/2026/BBNT-HTP` (count up per year) | dots |
| `cong_trinh`, `goi_thau` | What and where | dots |
| `tu_ngay`, `den_ngay` | Khối lượng thực hiện từ … đến … | dots |
| `khach.ten` | Customer name in normal case (the biên bản prints it in capitals) | dots |
| `khach.mst` | Customer's MST; also added after the name on the phiếu thu | line left out |
| `khach.dia_chi` | Customer's address, written exactly as on the hóa đơn | dots |
| `khach.dai_dien` | `[{"ten": "...", "chuc_vu": "..."}]`, Bên A's signers | two dotted lines |
| `hang_muc` | `[{"ten", "dvt", "kl_hd", "kl_tt", "ghi_chu"}]` | 4 empty rows |
| `so_tien` | Total in đồng, a plain number (`1400000`). Words are written automatically. | dots |
| `hoa_don` | `{"so", "ky_hieu", "ngay"}` of the HĐ GTGT; fills "Kèm theo" and the end of "Lý do nộp" | dots / left out |
| `noi_dung` | Lý do nộp on the phiếu thu, e.g. "Thanh toán tiền …" | dots |
| `ket_luan` | Lines under III. KẾT LUẬN | generic 3 lines |
| `phieu_thu` | `quyen`, `so`, `no`, `co`, `ngay` of the phiếu thu | dots (HTP usually dates it by hand) |

Company details (name, MST 1800711124, 300D Nguyễn Văn Linh, phone, Giám đốc) are constants at the top of `make_ho_so.py`.

### Phiếu chi job

A job.json with a `phieu_chi` key builds `phieu-chi.docx/.pdf` only (no biên bản). It uses `so_tien`, `hoa_don` and `noi_dung` as above, plus:

| Field | Meaning | Empty / left out |
|---|---|---|
| `nguoi_nhan` | `{"ten", "mst", "dia_chi"}` of the supplier being paid | dots |
| `chuyen_khoan` | `{"tk_nhan", "ngay", "ma_gd"}`. Present = paid by transfer (prints "Chuyển khoản" and "Kèm theo: HĐ + chứng từ chuyển khoản"). Left out = tick boxes for tiền mặt / chuyển khoản. | dots |
| `phieu_chi` | `quyen`, `so`, `no`, `co`, `ngay`. Paying a supplier by bank is Nợ 331 / Có 112. | dots |

Keep `noi_dung` short: lý do chi + the HĐ reference must fit one line or the phiếu runs to 2 pages (the script prints the page count).

## Jobs on file

| Folder | Khách | Việc | Số tiền | Hóa đơn |
|---|---|---|---|---|
| `jobs/2026-11-03-thep-binh-minh-hd564/` | Phiếu chi to Công ty TNHH Thép Bình Minh, MST 0304238205 | Thép mạ màu 0.60, 7.103 kg, chuyển khoản | 150.015.360 đ | HĐ GTGT 564, 1C26TBM, 03/11/2026 |
| `jobs/2026-10-23-shb-hd31/` | Ngân hàng TMCP Sài Gòn - Hà Nội (SHB), MST 1800278630 | Thay 02 kẹp dưới + sửa chữa cửa kính | 1.400.000 đ | HĐ GTGT 31, 1C26TTP, 23/10/2026 |

In the SHB folder, `phieu-thu-da-ky-scan.pdf` is the signed and stamped original. Its address has no "Việt Nam", which was added to the biên bản on 18/11.

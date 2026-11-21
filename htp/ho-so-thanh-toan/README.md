# Hồ sơ thanh toán — biên bản nghiệm thu + phiếu thu

Business customers (banks, companies, offices) usually ask for these two papers before they pay or file a payment:

| File | What it is |
|---|---|
| Biên bản nghiệm thu khối lượng hoàn thành (A4) | Bên A (khách) and Bên B (HTP, Giám đốc Mai Văn Trung) agree the work is done: list of hạng mục, khối lượng theo hợp đồng / thực tế, total amount, kết luận, signatures. |
| Phiếu thu, Mẫu 01-TT (A5 landscape) | HTP's receipt under Thông tư 133/2016/TT-BTC. Signed by Giám đốc, Người lập phiếu and Người nộp tiền (no kế toán trưởng or thủ quỹ, same as HTP's existing phiếu thu). |

## Blank forms (fill by hand)

`mau/bien-ban-nghiem-thu-mau.docx|pdf` and `mau/phieu-thu-mau-01TT.docx|pdf`. Print the PDF and fill it in by hand, or open the DOCX in Word and type over the dots.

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

## Jobs on file

| Folder | Khách | Việc | Số tiền | Hóa đơn |
|---|---|---|---|---|
| `jobs/2026-10-23-shb-hd31/` | Ngân hàng TMCP Sài Gòn - Hà Nội (SHB), MST 1800278630 | Thay 02 kẹp dưới + sửa chữa cửa kính | 1.400.000 đ | HĐ GTGT 31, 1C26TTP, 23/10/2026 |

In the SHB folder, `phieu-thu-da-ky-scan.pdf` is the signed and stamped original. Its address has no "Việt Nam", which was added to the biên bản on 18/11.

# Tờ rơi HTP — lắp cửa mới (A5, hai mặt)

**Written:** 2026-08-10 · **Updated:** 2026-08-11 (redesign, generator, **bảng giá ở mặt sau**).
Offer and proof points sourced from
[`.agents/product-marketing.md`](../../.agents/product-marketing.md) (v6).
Companions: [`../bang-gia/`](../bang-gia) (bảng giá KH + ĐL) ·
[`../review-qr/`](../review-qr) (thẻ xin đánh giá Google, phát *sau* khi lắp xong).

| File | What it is |
|---|---|
| `generate.py` | Sinh file HTML. **Sửa nội dung ở đây**, không sửa file HTML |
| `to-roi-khach-le.pdf` · `.html` | **Bản giá khách lẻ.** 2 trang, 297×210mm |
| `to-roi-dai-ly.pdf` · `.html` | **Bản giá đại lý.** Giống hệt bản trên, chỉ khác con số |
| `qr-zalo-khach.svg` / `qr-zalo-khach-print.png` | QR → `https://zalo.me/0974387181` — tờ khách lẻ, `to-roi-cua-a5`, `to-dan-cua-a4` (13/12/2026) |
| `qr-zalo.svg` / `qr-zalo-print.png` | QR → `https://zalo.me/0913574077` — chỉ tờ đại lý (đường dây đại lý) |
| `qr-web.svg` / `qr-web-print.png` | QR → `hungthanhphat.vn/?utm_source=toroi` — xem công trình thật |

## Bản mới (05/11/2026): `to_roi_cua.py` — kiểu tờ rơi ngành cửa VN, dùng ở khu nào cũng được

| File | In thế nào |
|---|---|
| `to-roi-cua-a5.pdf` | Tờ phát tay. A4 ngang, màu, **in 2 mặt, cắt đôi** → 2 tờ A5. Couche 150gsm |
| `to-dan-cua-a4.pdf` | Tờ dán rào công trình / bảng tin. A4 dọc (phóng A3 được), 1 mặt, giấy dày; cắt sẵn các vạch dải xé ở dưới |

Chạy `PYTHONIOENCODING=utf-8 python to_roi_cua.py` — tự lấy ảnh công trình vào `anh/`, tự xuất PDF,
báo lỗi nếu tràn trang. Chữ nằm ở đầu file (`OFFER`, `NUMBERS`, `PRODUCTS`, `CAM_KET`…). Giá (cả nhãn
"Giá từ" lẫn bảng mặt sau) đọc từ CRM, không gõ tay. Chữ tiêu đề: Barlow Condensed (OFL, trong `fonts/`).

**⚠️ `OFFER`** (tặng 1 lần bảo dưỡng, đặt trước 31/12, lắp kịp trước Tết) — **ba chưa duyệt**. Ba không
đồng ý thì đặt `OFFER = None` rồi chạy lại: ô ưu đãi biến mất.

### Vì sao bản này trông như vậy (nghiên cứu 05/11/2026)

Hai bản trước (tối giản kiểu web) không dùng được: khách công trình VN quen tờ rơi kiểu khác. Bản này
chép những gì thị trường đang chạy và còn trả tiền chạy:

| Lấy từ | Đưa vào tờ |
|---|---|
| Austdoor (~58 quảng cáo FB đang chạy), Á Châu Door | Đầu tờ navy có logo + **hotline ngay trên cùng**; dải vàng ghi rõ bán gì; chữ in hoa đậm; xanh–vàng |
| Austdoor *"HƠN 4000 BỘ CỬA CUỐN"* | Dải số liệu lớn: **21 năm · 500+ công trình · 100%** (số kiểm được thay cho "uy tín số 1") |
| 18/24 web đối thủ in giá; 27/340 quảng cáo mở bằng "chỉ từ" | Ô sản phẩm ảnh thật + nhãn **"Giá từ"** — giá thấp nhất có thật, bảng đủ ở mặt sau |
| Austdoor *"Hè rực rỡ — 20.6–20.9"*; hướng dẫn tờ rơi phát tận nhà | **Ưu đãi có hạn** — lý do gọi ngay |
| 208/340 quảng cáo để số điện thoại trong thân bài | Số điện thoại in **3 lần** (đầu, dải gọi, dải xé) + QR Zalo |
| Bảng giá Á Châu Door | Mặt sau: đầu bảng màu, dòng nhóm tô vàng, điều kiện chữ đỏ, dải liên hệ cuối |
| `../competitor-copy-teardown.md` | Tiêu đề là điều **0/24 đối thủ dám hứa**: *Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại* |

Ảnh đều là công trình thật của HTP (`../cong-trinh/projects/` p38, p62, p23, nk38 — không ảnh mạng,
không ảnh AI). Đánh giá Google ở mặt sau là thật (`.agents/product-marketing.md`).
⚠️ Chỉ dán chỗ được phép (rào công trình hỏi cai/chủ nhà, quán hỏi chủ quán) — dán cột điện,
tường công cộng là rao vặt trái phép, có thể bị phạt và bị khóa số điện thoại in trên tờ.

## Tờ cũ (08/2026): `generate.py`

**Mặt trước** = chào hàng (cam kết, 3 dòng sản phẩm, số điện thoại, QR Zalo).
**Mặt sau** = bảng giá đầy đủ: cửa cuốn, cửa kéo, nhôm kính.

**Hai bản giống hệt nhau, chỉ khác con số.** Không đóng dấu "khách lẻ" / "đại lý" lên giấy —
nhìn giá là biết bản nào (Hughie, 2026-08-11). Trên máy thì phân biệt bằng tên file.

## Sửa nội dung tờ rơi

Nội dung viết **một lần** trong `generate.py` (`front()` / `back()`) rồi nhân đôi ra hai tờ.
**Giá ở mặt sau không gõ tay** — lấy thẳng từ `product/htp-crm/pricing.py`. Sửa giá trong CRM
rồi chạy lại, tờ rơi tự khớp. Sửa xong chạy:

```bash
cd htp/flyers
PYTHONIOENCODING=utf-8 python generate.py
```

Trước đây file HTML chép tay hai bản giống hệt nhau — sửa một bản quên bản kia là in ra
hai tờ lệch nhau. Giờ không còn rủi ro đó.

## In như thế nào

**Đưa `to-roi-khach-le.pdf` (và `to-roi-dai-ly.pdf` nếu cần) cho tiệm in.** Khổ **A4 ngang, in màu, IN 2 MẶT, cắt đôi theo
chiều dọc** → mỗi tờ A4 ra 2 tờ rơi A5 hai mặt. Giấy đề xuất: **couche 150gsm**.

✅ **Không sợ in lệch mặt.** Hai tờ trên mỗi khổ giống hệt nhau, nên tiệm in lật cạnh dài hay
cạnh ngắn đều ra đúng: mặt trước luôn khớp mặt sau. (Nếu sau này sửa cho hai tờ khác nhau thì
mất tính chất này — lúc đó phải dặn tiệm lật đúng chiều.)

Nếu in lại từ file HTML: mở file `.html` → Ctrl+P → **Khổ A4, hướng Ngang (Landscape),
Lề: Không (None), bật "Đồ họa nền" (Background graphics)** → Lưu thành PDF.

⚠️ Bật **Background graphics** — không bật thì mất khung vàng của phần cam kết.

Lệnh xuất PDF không cần mở trình duyệt (chạy ở thư mục `htp/flyers`):

```bash
python -m http.server 8779 --bind 127.0.0.1 &
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu \
  --no-first-run --no-pdf-header-footer \
  --user-data-dir="C:/Users/mth97/AppData/Local/Temp/claude/edge-pdf" \
  --print-to-pdf="C:/Users/mth97/Enki/htp/flyers/to-roi-khach-le.pdf" \
  "http://127.0.0.1:8779/to-roi-khach-le.html"
```

Dùng đường dẫn **gạch chéo xuôi** (`/`) — gạch ngược trong bash sẽ nuốt mất biến.
Và phải **đóng hết cửa sổ Edge đang mở** (hoặc dùng `--user-data-dir` riêng như trên),
không thì Edge thoát ngay, không ghi ra file nào cả.

## Đã kiểm tra

- PDF ra đúng **2 trang, 297×210mm** (A4 ngang). Không có trang trắng thừa.
- Cả 2 mã QR **quét thử bằng máy đọc, ra đúng link**.
- **Cả hai mặt** vừa khít A5 (đo đúng 209,6mm = chiều cao tờ), không tràn, không cắt chữ.
- **40 dòng giá của CẢ HAI bản đối chiếu từng dòng với `pricing.py`** — khớp 100%.
- Hai bản **chỉ khác nhau ở con số** — đối chiếu bằng máy, che hết số thì hai file trùng khít.
- **Không có giá phụ kiện** trên tờ rơi.

**Vẫn nên làm trước khi in số lượng lớn:** in thử **1 tờ**, lấy điện thoại quét cả 2 mã QR
trên bản in giấy (không phải trên màn hình). Mã nhỏ ở góc dưới chỉ 19mm — in mờ hoặc giấy
xấu là quét không ra.

## Vì sao viết như vậy

Ba câu chốt trên tờ rơi là ba thứ **không đối thủ nào ở Cần Thơ dám in ra giấy**:

1. **Bồi thường 100% nếu sai vật tư** — cam kết công khai duy nhất trên thị trường này.
2. **Chỉ cọc 30%, lắp xong chạy thử mới trả phần còn lại** — khách giữ 70% tới phút cuối.
3. **Báo giá trước, không phát sinh** — đánh thẳng vào vết thương "báo giá rẻ rồi đội giá".

Những thứ **cố tình không đưa lên tờ rơi**, và lý do:

| Không đưa | Vì sao |
|---|---|
| Giá mồi kiểu "cửa cuốn từ 1.500.000đ" | `repair-offer.md` §What NOT to do — cả thị trường này đang bait-price. Mặt sau in **bảng giá thật, đầy đủ**, không in giá mồi. |
| **Giá phụ kiện** (moto, khóa, bình lưu điện) | Hughie yêu cầu gỡ, 2026-08-11. Đổi lại mặt sau ghi rõ *"cửa cuốn chưa gồm moto và phụ kiện — báo giá riêng"*, để khách không tính 9,5tr rồi bị báo 13tr. |
| Dấu phân loại "khách lẻ" / "đại lý" | Hughie yêu cầu bỏ, 2026-08-11 — phân biệt bằng giá, không bằng nhãn. ⚠️ Xem cảnh báo bên dưới. |
| "Khảo sát miễn phí" làm câu chốt chính | `product-marketing.md` v5 — **10/24 đối thủ cũng miễn phí khảo sát.** Không phải lợi thế. Vẫn ghi, nhưng để nhỏ ở dòng quy trình. |
| "Giảm giá" / "khuyến mãi" | Words-to-avoid. Chiết khấu ĐL thật là 3,4–21,4% (trung bình 9,8%) mà biên lợi nhuận gộp chỉ ~15% — HTP **không có cửa** thắng cuộc chiến giá. |
| Số năm bảo hành | Chưa chốt bằng số. `repair-offer.md` §2 đề xuất **6 tháng công / 12 tháng linh kiện / 24 tháng vật tư xưởng**. Chốt với ba xong thì đây là dòng mạnh nhất còn chưa dùng — thêm vào ngay. |
| "24/24", "có mặt sau 15 phút" | Đội 6–7 người không giữ được lời hứa đó. Hứa sai một lần là mất đúng cái duy nhất đối thủ không đánh được: uy tín. |

## ⚠️ Hai bản nhìn y hệt nhau

Bỏ nhãn phân loại nghĩa là **hai tờ chỉ khác nhau ở con số**. Cầm nhầm là khách lẻ được giá
đại lý — chiết khấu trung bình 9,8%, có dòng tới 21,4%, trong khi biên lợi nhuận gộp chỉ ~15%.
Một lần nhầm là lỗ nguyên đơn.

Ba cách giữ an toàn mà không cần in nhãn:

1. **Đi phát tờ rơi thì chỉ cầm bản khách lẻ.** Bản đại lý để ở xưởng, gửi Zalo cho từng đại lý.
2. **In hai bản trên giấy khác màu** (ví dụ khách lẻ giấy trắng, đại lý giấy kem) — người cầm
   phân biệt được ngay mà trên giấy vẫn không có chữ nào.
3. **Số dễ nhớ nhất để kiểm tra:** cửa cuốn Đức **KV 380** — khách lẻ **1.450.000**,
   đại lý **1.300.000**. Nhìn dòng đầu tiên của bảng là biết đang cầm bản nào.

Mẹ cầm tờ rơi thì không nhớ hết giá được — cách 1 hoặc 2 là cách chắc.

## Phát ở đâu cho đúng

Tờ này bán **cửa lắp mới**, nên người đọc phải đang xây / sửa nhà, hoặc có cửa cũ sắp phải thay:

- **Nhà đang xây, đang hoàn thiện** — ưu tiên số 1. Đi ngang thấy giàn giáo là ghé.
- **Dãy nhà phố mới, khu dân cư mới mở** — nhiều nhà cùng giai đoạn lắp cửa.
- **Mặt tiền kinh doanh có cửa cũ, rỉ, kêu, sập xệ** — cửa hỏng là mất doanh thu, họ tính nhanh lắm.
- **Nhà trọ, kho xưởng** — một chủ, nhiều cửa, một đơn lớn.

Cửa hàng nhôm kính / vật liệu xây dựng thì **đừng phát tờ này** — họ là đại lý tiềm năng,
không phải khách lẻ. Đưa nhầm tờ rơi khách lẻ là tự hạ mình xuống thành đối thủ của họ.
Dùng [`../dealer-kit.md`](../dealer-kit.md) cho nhóm đó.

## Đo hiệu quả

Mã QR nhỏ có gắn `utm_source=toroi`, nên **ai quét mã đó vào web sẽ hiện trong GA4** dưới nguồn
`toroi`. Còn người **gọi điện hoặc nhắn Zalo thẳng thì không đo được** — cách duy nhất là khi
khách gọi tới, hỏi một câu: *"Dạ anh/chị biết bên em qua đâu ạ?"* rồi ghi vào CRM.

Từ khi bảng giá nằm ngay mặt sau, khách **không cần quét mã mới xem được giá** — nên lượng quét
QR sẽ giảm, và con số GA4 càng không phản ánh hiệu quả tờ rơi. Câu hỏi khi nghe máy giờ là
cách đo chính, không phải cách đo phụ.

Phát 200 tờ, đếm số cuộc gọi trong 2 tuần sau đó. 200 tờ ra dưới 2 cuộc thì kênh này không
đáng đi tiếp — biết sớm, mất một buổi sáng, còn hơn in 5.000 tờ rồi mới biết.

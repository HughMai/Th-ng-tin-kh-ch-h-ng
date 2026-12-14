# htp/cong-trinh — thư viện công trình (portfolio)

Kho ảnh công trình đã lắp của Hưng Thành Phát, gom theo **từng công trình** (không phải
đống ảnh rời). Đây là nguồn sự thật để đưa lên:

- Tab **Công trình** của website hungthanhphat.vn
- Ảnh cho **Google Business Profile** (Maps)
- Bài đăng mạng xã hội (qua `/content-machine`)

## Cấu trúc

```
cong-trinh/
  projects.md         # catalog — đọc file này trước
  groups.csv          # folder → label → id (bản đồ gộp)
  manifest.csv        # id → giờ gửi Zalo → tên file gốc
  projects/           # 69 công trình best-guess  (pXX-…/  mỗi cái có _label.txt)
  screenshots/        # 48 ảnh chụp màn hình (có ngày)  m147..m194
  _sheets/            # 10 contact sheet để xem nhanh toàn bộ
  _inbox/             # bỏ ảnh mới vào đây rồi nói "ingest cong trinh"
  project-01… / 02…   # 2 công trình đã gộp từ đợt trước (HaiDoor)
```

Mỗi công trình sau khi xác nhận = 1 thư mục `project-…/` = 1 địa chỉ. Ảnh **không watermark**
là ảnh gốc đẹp nhất để đăng; ảnh có watermark/dấu GPS đã đóng sẵn.

## Quy tắc

- Địa chỉ phải **xác nhận** trước khi công khai (đừng đoán số nhà từ ảnh).
- Ảnh công trình đại lý (ĐL) thì không đăng công khai — hỏi trước.
- Ảnh và video nằm ngoài Git (xem `.gitignore`). Phần mô tả và danh sách ảnh đăng được
  lưu cùng công trình trong repo.

Để chọn ảnh đăng, ghi mỗi tên tệp ảnh trên một dòng trong `_anh-dang.txt` ở thư mục công
trình. Dòng đầu là ảnh bìa. Website dùng đúng danh sách này và chép nguyên tệp ảnh. Các
thư mục cũ chưa có danh sách vẫn dùng thứ tự tên tệp. Với bài trước/sau, dùng cùng thứ tự
như dòng `media:` của bản nháp. [Quyết định về ảnh công trình](../../decisions/log.md#2026-12-10--before-and-after-photos-for-htp-installations)

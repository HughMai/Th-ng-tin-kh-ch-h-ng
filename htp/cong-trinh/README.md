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
- Media không commit vào git (xem `.gitignore`) — chỉ `.md` được theo dõi. Đổi được nếu
  website kéo ảnh trực tiếp từ repo này.

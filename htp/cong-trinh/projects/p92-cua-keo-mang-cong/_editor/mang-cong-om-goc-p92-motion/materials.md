# Máng cong ôm góc · HTP Door

**Nguồn công trình:** htp/cong-trinh/projects/p92-cua-keo-mang-cong/. Xác nhận từ _label.txt và yêu cầu của Hughie: cửa kéo không lá, máng cong, 02/07/2026. Không có số đo, giá, thông tin chủ nhà hoặc địa chỉ công trình trên hình. Địa chỉ cuối phim là địa chỉ HTP.

## Hình và nhận diện

| Khung hình (30 fps) | Nguồn | Xử lý |
|---|---|---|
| 0–71 | Minh họa hình học dựng trực tiếp trong index.html bằng Three.js | Máng trên uốn góc, thanh đứng màu kem, nan chéo trắng, chuyển động gấp mở. Gắn nhãn MINH HỌA 3D từ khung đầu đến hết mô hình. Không theo tỉ lệ, không phải cảnh công trình. |
| 72–129 | 03.jpg → assets/03.jpg | Thợ lắp máng. Cắt ảnh gốc 720 × 1280 theo [161, 0, 720, 855) trước mọi chuyển động: bỏ hoàn toàn dòng chữ đỏ và biển nhà bên. Làm mờ cả hai đầu người, kể cả phần sát cạnh trên. |
| 130–201 | 01.jpg → assets/01.jpg | Toàn cảnh từ trong, thấy hai đầu máng và nan kéo. Cắt [44, 185, 1055, 1226). Làm mờ người bên phải, cả mặt và chữ trên áo. |
| 202–273 | 02.jpg → assets/02.jpg | Mặt ngoài, hai bên cửa đang xếp. Cắt [194, 182, 998, 947) để bỏ người cúi phía trước và nhãn bên phải; làm mờ thợ đứng giữa cửa. |
| 274–345 | htp/brand/logo-htp-door-gold.png → assets/logo.png | Bản gốc HTP, giữ đúng màu và tỉ lệ, cùng dấu hiệu trên ảnh mặt ngoài. 0974 387 181 · 0963 021 639 · hungthanhphat.vn · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ. |

HTP editor.py: kiểm kê, cân chỉnh từ ảnh gốc, cắt khung và tạo dự án motion. Mặt nạ mềm và Gaussian blur bằng FFmpeg trước khi đưa vào bố cục. Chỉ di chuyển khung hình trên ba ảnh thật, không diễn lại hoạt động của cửa. Không có cảnh quay hay giọng nói tổng hợp. Nền, đường cong và nhịp đồ họa được vẽ trực tiếp trong dự án.

## Nhạc

**Sleepy Cat** · Alejandro Magaña (A. M.) · htp/video/music/mixkit-sleepy-cat.mp3, từ 34.33923 s. Bản nhạc trong assets/mang-cong-125.wav: 25/27 tốc độ để đổi từ 135 sang 125 BPM, xử lý trầm, đuôi 570 ms; stereo 48 kHz, mức phát 1. Không lời đọc, không chèn hiệu ứng âm thanh. Đối chiếu htp/video/music/LICENSE.txt · [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) cho phim thương mại trên mạng xã hội và tiếp thị trực tuyến; không phát hành nhạc riêng lẻ. [Nguồn bản gốc](https://assets.mixkit.co/music/135/135.mp3).

## Thành phần dự án

- index.html: bố cục 1080 × 1920; đoạn 3D và camera là mã đồ họa riêng cho máng cong. treatment.md ghi nhịp và các điểm cắt. index-*.png là các khung kiểm duyệt do om still kết xuất.
- assets/fonts/Inter-*.ttf và Inter-LICENSE.txt: từ bộ chữ HTP do editor.py motion chép vào dự án.
- vendor/gsap.min.js, vendor/om.js và giấy phép GSAP: mẫu motion cục bộ. vendor/three.min.js, vendor/om-three.js, vendor/THREE-LICENSE.txt: bộ dựng 3D cục bộ.
- verify_cue.py: kiểm tra tệp WAV và mã băm trước khi dựng. 346 khung ở 30 fps. om check: 0 errors, 0 warnings. OM_WORKERS=3; om render --workers 3: signature off.

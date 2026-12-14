"""Ảnh trước và sau đặt cạnh nhau (trái: trước, phải: sau), một ảnh cho mỗi loại cửa, gửi thợ qua Zalo.

Chạy:  python make.py
Đọc:   anh/<loai>-truoc.jpg, anh/<loai>-sau.jpg (ảnh mẫu AI, tạo trên Google Flow, xem README.md)
Ghi:   truoc-sau-<loai>.jpg
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
GAP = 12  # vạch trắng giữa hai ảnh

for loai in ("cua-cuon", "cua-keo", "nhom-kinh"):
    truoc, sau = (Image.open(HERE / "anh" / f"{loai}-{when}.jpg").convert("RGB") for when in ("truoc", "sau"))
    assert truoc.size == sau.size, (loai, truoc.size, sau.size)  # cùng khung mới đặt cạnh nhau được
    w, h = truoc.size
    out = Image.new("RGB", (2 * w + GAP, h), "white")
    out.paste(truoc, (0, 0))
    out.paste(sau, (w + GAP, 0))
    out.save(HERE / f"truoc-sau-{loai}.jpg", quality=92)
    print("wrote", HERE / f"truoc-sau-{loai}.jpg", out.size)

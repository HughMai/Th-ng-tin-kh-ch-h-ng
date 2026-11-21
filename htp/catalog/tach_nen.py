"""Tách nền ảnh chụp mẫu nan cửa cuốn → ảnh nền trắng, cắt sát sản phẩm (dùng cho catalog).

Chạy:  python tach_nen.py "C:/Users/mth97/Pictures/HEIC Conversions/Express"
Ra:    anh-mau/<mã>_mat.jpg   (ảnh chụp thẳng mặt nan — thấy chữ in + lỗ thoáng)
       anh-mau/<mã>_goc.jpg   (ảnh chụp nghiêng — thấy biên dạng nan)

Mô hình BiRefNet (onnx, ~930MB) ở ~/.u2net/ — tự tải lần đầu.
Tên file ảnh gốc → mã mẫu: bỏ "-1", bỏ tên hãng, bỏ dấu (vd "mitadoor- X205R-1" → x205r).
Ảnh chụp thẳng mặt đặt tên có đuôi "-1" (vd KV412-1) → cắt chữ nhật sát dải nan.
Ảnh chụp nghiêng (không đuôi) → tách nền trắng bằng BiRefNet.
"""
import re
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
OUT = HERE / "anh-mau"
MODEL = Path.home() / ".u2net" / "BiRefNet-general-epoch_244.onnx"   # ~930MB, nét hơn ISNet nhiều
MODEL_URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/BiRefNet-general-epoch_244.onnx"
ALIAS = {"kv468": "kv468r"}          # cùng một mẫu, chụp 2 lần đặt tên khác nhau
MAX_SIDE = 1800                      # đủ nét cho in A4 300dpi ở cỡ thẻ catalog


def code_of(stem: str) -> str:
    s = re.sub(r"-1$", "", stem.strip(), flags=re.I).lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    s = re.sub(r"^(alumdoor|mitadoor)", "", s)
    return ALIAS.get(s, s)


def mask_of(sess: ort.InferenceSession, im: Image.Image) -> np.ndarray:
    """Xác suất 'là sản phẩm' 0..1 cho từng điểm ảnh, đúng kích thước ảnh gốc."""
    x = np.asarray(im.resize((1024, 1024), Image.BILINEAR), dtype=np.float32) / 255.0
    birefnet = "BiRefNet" in sess._model_path
    if birefnet:
        x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    else:
        x = x - 0.5
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    pred = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    if birefnet:
        pred = 1 / (1 + np.exp(-pred))
    pred = (pred - pred.min()) / max(1e-6, pred.max() - pred.min())
    return cv2.resize(pred, im.size, interpolation=cv2.INTER_LINEAR)


def _enhance(rgb: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """Tăng tương phản nhẹ, cùng một hệ số cho 3 kênh (giữ đúng màu sơn thật)."""
    prod = rgb[sel]
    lo, hi = np.percentile(prod, 0.5), np.percentile(prod, 99.7)
    return np.clip((rgb - lo) * (250.0 / max(1.0, hi - lo)), 0, 255)


def _odd(v: float) -> int:
    return max(3, int(v) | 1)


def angled(sess: ort.InferenceSession, im: Image.Image) -> Image.Image:
    """Ảnh chụp nghiêng: tách nền bằng BiRefNet → nền trắng, cắt sát.

    - bỏ vệt mảnh dính vào nan (mép laptop, dây, phím) bằng phép mở hình thái;
    - lấy lại phần mặt nan mô hình bỏ sót: điểm nào trong đường bao của nan mà cùng màu sơn
      với nan thì tính là nan; khoang rỗng đầu nan / lỗ thoáng giữ nguyên ảnh chụp.
    """
    from scipy.ndimage import binary_fill_holes
    a = mask_of(sess, im)
    k = _odd(0.015 * max(im.size))
    core = cv2.morphologyEx((a > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(core, 8)
    region = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))) if n > 1 else core.astype(bool)
    region = binary_fill_holes(region)
    hull = np.zeros(region.shape, np.uint8)
    cnts, _ = cv2.findContours(region.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnts))], 1)
    rgb = np.asarray(im, dtype=np.float32)
    paint = np.median(rgb[region & (a > 0.9)], axis=0)
    like = (hull > 0) & (np.linalg.norm(rgb - paint, axis=2) < 55)
    like = cv2.morphologyEx(like.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(bool)
    region = binary_fill_holes(region | like).astype(np.uint8)
    e = _odd(k / 4)
    inner = cv2.erode(region, np.ones((e, e), np.uint8)).astype(bool)
    near = cv2.dilate(region, np.ones((e, e), np.uint8)).astype(bool)
    a = np.clip((a - 0.08) / 0.84, 0, 1) * near
    a[inner] = 1.0
    ys, xs = np.where(a > 0.05)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = int(0.03 * max(x1 - x0, y1 - y0))
    box = (max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad))
    rgb = _enhance(rgb, a > 0.9)
    out = rgb * a[..., None] + 255.0 * (1 - a[..., None])
    return Image.fromarray(out.astype(np.uint8)).crop(box)


# Khung cắt ảnh chụp thẳng mặt, theo tỉ lệ khung ảnh (trái, trên, phải, dưới) — đọc từ lưới khi
# xem ảnh. Nền màn hình laptop bóng nên tự dò hay bắt nhầm; mẫu mới chưa có ở đây thì tự dò.
CROP_MAT = {
    "al503": (0, .45, .985, .93), "al70": (0, .38, 1, .97), "al75": (0, .415, 1, .975),
    "alvip50": (0, .36, .985, .95), "b5": (0, .29, 1, .915), "b7": (0, .26, .975, .86),
    "kv380r": (0, .34, 1, .845), "kv412": (0, .50, .985, .925), "kv422r": (0, .41, 1, .95),
    "kv432r": (0, .43, 1, .935), "kv468r": (0, .39, 1, .935), "ot70": (0, .41, 1, .93),
    "x205r": (0, .43, .98, .93), "ct5122": (0, .50, .99, .925), "mt502r": (0, .33, 1, .895),
    "mt5222r": (0, .42, 1, .93), "sd5231": (0, .475, 1, .925), "vis46r": (0, .36, 1, .885),
    "vis50r": (0, .38, .99, .93),
}


def front(im: Image.Image, code: str) -> Image.Image:
    """Ảnh chụp thẳng mặt → cắt chữ nhật sát nan (gồm dải chổi), bỏ màn hình + thân laptop."""
    if code in CROP_MAT:
        fx0, fy0, fx1, fy1 = CROP_MAT[code]
        box = (int(fx0 * im.width), int(fy0 * im.height), int(fx1 * im.width), int(fy1 * im.height))
    else:  # tự dò: hàng nào > 60% điểm ảnh sáng là nan
        L = np.asarray(im.convert("L"), dtype=np.float32)
        rows = np.where(((L > 0.4 * np.percentile(L, 99)).mean(axis=1)) > 0.6)[0]
        box = (0, int(rows.min()), im.width, int(rows.max()) + 1)
    crop = np.asarray(im.crop(box), dtype=np.float32)
    return Image.fromarray(_enhance(crop, np.ones(crop.shape[:2], bool)).astype(np.uint8))


# Ảnh chụp thẳng mặt: tên có đuôi "-1", cộng mấy ảnh đặt tên khác lệ dưới đây
FRONT_EXTRA = {"ALVIP50", "SD5231", "mitadoor- OT70"}
# Mẫu chỉ có ảnh thẳng mặt, chưa chụp nghiêng: tách nền chính ảnh đó làm luôn _goc
# (thẻ catalog thấy trọn cái nan, thay vì phóng to mặt sơn).
GOC_FROM_FRONT = {"ot70"}


def process(sess: ort.InferenceSession, src: Path, force_goc: bool = False) -> tuple[Image.Image, str]:
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.thumbnail((2600, 2600), Image.LANCZOS)   # ảnh 12MP → 2600px: đủ nét, đỡ tốn RAM
    is_front = not force_goc and (src.stem.lower().endswith("-1") or src.stem in FRONT_EXTRA)
    if is_front and im.height > im.width:      # mặt nan chụp dọc → xoay ngang, chổi lên trên
        im = im.transpose(Image.Transpose.ROTATE_270)
    res = front(im, code_of(src.stem)) if is_front else angled(sess, im)
    res.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    res = res.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    return res, "mat" if is_front else "goc"


def main() -> None:
    src_dir = Path(sys.argv[1])
    if not MODEL.exists():
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL, MODEL)
    so = ort.SessionOptions()
    so.enable_cpu_mem_arena = False   # BiRefNet ~nhiều GB lúc chạy; không giữ lại sau mỗi ảnh
    so.enable_mem_pattern = False
    sess = ort.InferenceSession(str(MODEL), so, providers=["CPUExecutionProvider"])
    OUT.mkdir(exist_ok=True)
    for src in sorted(src_dir.glob("*.jp*g")):
        views = [process(sess, src)]
        if code_of(src.stem) in GOC_FROM_FRONT:
            views.append(process(sess, src, force_goc=True))
        for img, view in views:
            dst = OUT / f"{code_of(src.stem)}_{view}.jpg"
            img.save(dst, quality=92, optimize=True)
            print(f"{src.name} -> {dst.name} {img.size}")


if __name__ == "__main__":
    main()

"""Encode downloaded Flow Veo 16:9 videos into zero-jump 16:10 MP4 + WebM clips for HTP Door Studio,
and verify Frame-0 alignment against the published still JPEG.

Usage: python encode_veo.py [clip_id ...]
"""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
VEO_RAW = os.path.join(HERE, "veo-raw")
SITE = "C:/Users/mth97/Website-HTP-nhom-kinh"
CANH = os.path.join(SITE, "public", "tu-chon-nhom-kinh", "canh")
MOTION = os.path.join(SITE, "public", "tu-chon-nhom-kinh", "motion")

BASE_STILLS = {
    "di-quay-4": "di-quay-4.xam-ghi.trong",
    "di-truot": "di-truot.xam-ghi.trong",
    "di-xep": "di-xep.xam-ghi.trong",
    "di-truot-quay": "di-truot-quay.xam-ghi.trong",
    "di-slim": "di-slim.xam-ghi.trong",
    "kinh-ban-le-san": "kinh-ban-le-san.inox.trong",
    "kinh-truot": "kinh-truot.inox.trong",
    "so-hat-2": "so-hat-2.xam-ghi.trong",
}


def encode_one(clip_id):
    src = os.path.join(VEO_RAW, f"{clip_id}.mp4")
    if not os.path.exists(src):
        print(f"{clip_id}: missing {src}")
        return False
    os.makedirs(MOTION, exist_ok=True)
    mp4 = os.path.join(MOTION, f"{clip_id}.mp4")
    webm = os.path.join(MOTION, f"{clip_id}.webm")
    vf = "crop=ih*16/10:ih:(iw-ih*16/10)/2:0,scale=1200:750:flags=lanczos,fps=24"

    subprocess.run([
        "ffmpeg", "-y", "-i", src, "-vf", vf,
        "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", mp4
    ], check=True, capture_output=True)

    subprocess.run([
        "ffmpeg", "-y", "-i", src, "-vf", vf,
        "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "33", "-row-mt", "1",
        "-pix_fmt", "yuv420p", "-an", webm
    ], check=True, capture_output=True)

    # Extract Frame 0 and compare against still JPEG
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
        f0_path = tf.name
    try:
        subprocess.run(["ffmpeg", "-y", "-i", mp4, "-frames:v", "1", f0_path], check=True, capture_output=True)
        # Blur both first: Veo's 720p frame is softer than the 1200px still, and only alignment matters here
        # (a 1-2px shift or a different scene still scores high; sharpness alone gave ~8 unblurred, ~3.6 blurred).
        soft = lambda im: np.asarray(im.convert("RGB").filter(ImageFilter.GaussianBlur(3)), dtype=np.float32)
        f0 = soft(Image.open(f0_path))
        still = soft(Image.open(os.path.join(CANH, BASE_STILLS[clip_id] + ".jpg")))
        diff = float(np.abs(f0 - still).mean())
    finally:
        if os.path.exists(f0_path):
            os.unlink(f0_path)

    mp4_kb = os.path.getsize(mp4) // 1024
    webm_kb = os.path.getsize(webm) // 1024
    flag = "OK" if (diff < 5.0 and mp4_kb < 1536) else "WARN"
    print(f"{clip_id}: {flag} | mp4={mp4_kb}KB webm={webm_kb}KB | frame0_diff={diff:.2f}")
    return True


def main():
    targets = sys.argv[1:] or list(BASE_STILLS)
    for t in targets:
        encode_one(t)


if __name__ == "__main__":
    main()

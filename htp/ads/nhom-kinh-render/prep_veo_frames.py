"""Prepare zero-jump 16:9 start frames for Google Flow Veo "Mở thử cửa" animations.

Each start frame crops the exact TOP=109/895 16:10 region matching finish_scene.py (1920x1200),
then pads 107px of horizontally mirrored garden foliage on left and right to produce an exact
2134x1200 (16:9) PNG. After Flow Veo generates a 16:9 MP4, encode_veo.py crops the exact center
16:10 back out, giving 0.0px camera shift and 1.000x scale alignment on toggle.
"""
import os
import numpy as np
from PIL import Image, ImageOps
from finish_scene import crop_16_10

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "gen-raw")
OUT = os.path.join(HERE, "veo-raw")

CLIPS = {
    "di-quay-4": "canh-nen",
    "di-truot": "di-truot.xam-ghi.trong",
    "di-xep": "di-xep.xam-ghi.trong",
    "di-truot-quay": "di-truot-quay.xam-ghi.trong",
    "di-slim": "di-slim.xam-ghi.trong",
    "kinh-ban-le-san": "kinh-ban-le-san.inox.trong",
    "kinh-truot": "kinh-truot.inox.trong",
    "so-hat-2": "so-hat-2.xam-ghi.trong",
}

def main():
    os.makedirs(OUT, exist_ok=True)
    for clip_id, raw_name in CLIPS.items():
        src_path = os.path.join(RAW, raw_name + ".png")
        im = Image.open(src_path).convert("RGB")
        # Exact 16:10 crop at TOP=109/895 resized to 1920x1200
        band = crop_16_10(im).resize((1920, 1200), Image.LANCZOS)
        # Pad 107px left + 107px right -> 2134x1200 (exact 16:9 aspect 1.7783)
        pad = 107
        left_strip = ImageOps.mirror(band.crop((0, 0, pad, 1200)))
        right_strip = ImageOps.mirror(band.crop((1920 - pad, 0, 1920, 1200)))
        canvas = Image.new("RGB", (1920 + 2 * pad, 1200))
        canvas.paste(left_strip, (0, 0))
        canvas.paste(band, (pad, 0))
        canvas.paste(right_strip, (pad + 1920, 0))
        out_path = os.path.join(OUT, f"start-{clip_id}.png")
        canvas.save(out_path, "PNG")
        print(f"start-{clip_id}.png: {canvas.size}")

if __name__ == "__main__":
    main()

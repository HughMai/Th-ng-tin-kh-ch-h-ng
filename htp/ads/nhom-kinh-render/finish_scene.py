"""Finish the scene renders for the site (HTP Door Studio: clean unwatermarked photography).

Each render (gen-raw/<type>.<colour>.<glass>.png, and canh-nen, which is di-quay-4.xam-ghi.trong) is
cropped proportionally to 16:10 at TOP=109/895 directly from the native raw resolution (preserving full
Nano Banana 3 detail) so a crossfade between two renders never shifts the scene, then saved 1200x750
and 720x450 under public/tu-chon-nhom-kinh/canh/. Each type's default render also gives its clean 480px
square tile around the door or window (bbox.py) under .../kieu/. Writes lib/nhom-kinh-anh.ts,
bbox-scene.json (normalized percentages inside the 16:10 stage for interactive hotspot pins), and
origins-scene.json (one provenance line per file, for `impeccable embed-prompt`).
"""
import glob, json, os, re, time
from PIL import Image
import finish_nk
from bbox import frame_box

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "gen-raw")
SITE = finish_nk.SITE
CANH = os.path.join(SITE, "public", "tu-chon-nhom-kinh", "canh")
KIEU = os.path.join(SITE, "public", "tu-chon-nhom-kinh", "kieu")
TOP = 109  # 16:10 crop of the 1200x895 geometry: the canopy's edge to the terrace
KEY = re.compile(r"^[a-z0-9-]+\.[a-z-]+\.[a-z-]+$")
FRAMELESS_BOX = (254, 226, 945, 732)  # the opening the frameless doors fill; no dark frame to find


def save(im, path, quality=85):
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)


def crop_16_10(src):
    """Crop the exact TOP=109/895 16:10 band directly from native raw resolution before resizing."""
    w, h = src.size
    top = round(h * TOP / 895)
    crop_h = round(h * 750 / 895)
    if top + crop_h > h:
        crop_h = h - top
    return src.crop((0, top, w, top + crop_h))


def main():
    os.makedirs(CANH, exist_ok=True)
    os.makedirs(KIEU, exist_ok=True)
    prompts = json.load(open(os.path.join(RAW, "prompts.json"), encoding="utf-8"))
    origins, keys, bboxes = {}, [], {}
    raws = {"di-quay-4.xam-ghi.trong": "canh-nen"}
    for p in glob.glob(os.path.join(RAW, "*.png")):
        n = os.path.basename(p)[:-4]
        if KEY.match(n):
            raws[n] = n
    for key, raw in sorted(raws.items()):
        raw_path = os.path.join(RAW, raw + ".png")
        src_full = Image.open(raw_path).convert("RGB")
        band = crop_16_10(src_full)
        big = band.resize((1200, 750), Image.LANCZOS)
        small = band.resize((720, 450), Image.LANCZOS)
        p = prompts[raw]
        made = time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(raw_path)))
        why = (f"Generated with {p['model']} on {made} for HTP Door's nhôm kính configurator"
               + (f", edited from {p['edited_from']}" if p.get("edited_from") else "")
               + f". Prompt: {p['prompt']}")
        for path, im, q, sz in (
            (os.path.join(CANH, key + ".jpg"), big, 85, "1200x750"),
            (os.path.join(CANH, key + "-720.jpg"), small, 83, "720x450"),
        ):
            save(im, path, quality=q)
            origins[path] = why + f" | Afterwards: cropped to 16:10 from native resolution, resized to {sz} with PIL."
        keys.append(key)
        t, colour, glass = key.split(".")
        if glass == "trong" and colour in ("xam-ghi", "inox"):
            ref_1200 = src_full if src_full.size == (1200, 895) else src_full.resize((1200, 895), Image.LANCZOS)
            x0, y0, x1, y1 = frame_box(ref_1200) or FRAMELESS_BOX
            # Map bbox coordinates into normalized 0..100 percentages of the 1200x750 (TOP=109) stage
            bx0 = round(max(0.0, min(100.0, x0 / 1200 * 100)), 1)
            bx1 = round(max(0.0, min(100.0, x1 / 1200 * 100)), 1)
            by0 = round(max(0.0, min(100.0, (y0 - TOP) / 750 * 100)), 1)
            by1 = round(max(0.0, min(100.0, (y1 - TOP) / 750 * 100)), 1)
            bboxes[t] = {"x0": bx0, "y0": by0, "x1": bx1, "y1": by1}
            # Cut the square tile directly from high-res raw using scaled bbox coordinates
            sx, sy = src_full.width / 1200, src_full.height / 895
            fx0, fy0, fx1, fy1 = x0 * sx, y0 * sy, x1 * sx, y1 * sy
            side = min(src_full.height, max(round(300 * sy), round(max(fx1 - fx0, fy1 - fy0) * 1.12)))
            cx, cy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
            left = int(min(max(cx - side / 2, 0), src_full.width - side))
            top_t = int(min(max(cy - side / 2, 0), src_full.height - side))
            tile = src_full.crop((left, top_t, left + side, top_t + side)).resize((480, 480), Image.LANCZOS)
            path = os.path.join(KIEU, t + ".jpg")
            save(tile, path, quality=85)
            origins[path] = why + f" | Afterwards: square crop around the {'door' if t.startswith(('di', 'kinh', 'vach')) else 'window'}, resized to 480px with PIL."
    with open(os.path.join(SITE, "lib", "nhom-kinh-anh.ts"), "w", encoding="utf-8", newline="\n") as f:
        f.write("/*\n * The photo-real renders that exist in public/tu-chon-nhom-kinh/canh/, as \"type.colour.glass\".\n"
                " * Written by the image pipeline (Enki htp/ads/nhom-kinh-configurator-2026-12-03.md); a pick that\n"
                " * isn't listed shows the drawing.\n */\nexport const NK_ANH = new Set<string>([\n")
        for k in keys:
            f.write(f'  "{k}",\n')
        f.write("]);\n")
    json.dump(bboxes, open(os.path.join(HERE, "bbox-scene.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(origins, open(os.path.join(HERE, "origins-scene.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(keys), "renders,", len(bboxes), "tiles + bboxes")


if __name__ == "__main__":
    main()

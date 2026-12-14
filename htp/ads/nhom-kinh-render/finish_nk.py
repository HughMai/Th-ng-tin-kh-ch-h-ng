"""Finish the generated configurator close-ups and 16:10 Studio macro shots for the site
(HTP Door Studio: clean unwatermarked photography; disclosure sits in the UI and provenance is
embedded in every JPEG via `impeccable embed-prompt`).
"""
import json, os, sys, time
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "gen-raw")
SITE = "C:/Users/mth97/Website-HTP-nhom-kinh"
OUT = os.path.join(SITE, "public", "tu-chon-nhom-kinh")
DETAIL_OUT = os.path.join(OUT, "detail")

# Square close-up tiles: site name -> (raw name, size)
FILES = {
    "mau-xam-ghi": ("base-mau", 600),
    **{n: (n, 600) for n in ["mau-den", "mau-trang-su", "mau-nau-cafe", "mau-van-go"]},
    "kinh-trong": ("base-kinh", 600),
    **{n: (n, 600) for n in ["kinh-mo", "kinh-xam-khoi", "kinh-tra", "kinh-phan-quang", "kinh-soc", "kinh-giot-nuoc", "kinh-caro"]},
    **{n: (n, 600) for n in ["pk-tay-gat", "pk-van-tay", "pk-lua-moc", "pk-lua-am", "pk-h-inox", "pk-tron-am", "pk-tay-so"]},
    **{n: (n, 600) for n in ["kinh-gon-song", "kinh-bong-hoa", "kinh-hoa-dong", "kinh-nan-dong",
                             "pk-ban-le-3d", "pk-ban-le-am", "pk-tay-co", "pk-luoi"]},
}

# Native 16:10 Studio detail macro cameras (1200x750 + 720x450 under public/tu-chon-nhom-kinh/detail/)
DETAIL_FILES = [
    # Glass build cutaways (5)
    "build-cl8", "build-cl10", "build-cl12", "build-dan", "build-hop",
    # Handle-free 45° profile miter corners (5)
    "profile-xam-ghi", "profile-den", "profile-trang-su", "profile-nau-cafe", "profile-van-go",
    # Handles & locks matched to colour/finish (22)
    "hw-tay-gat-den", "hw-tay-gat-bac", "hw-tay-gat-trang", "hw-tay-gat-vang",
    "hw-van-tay-den", "hw-van-tay-bac", "hw-van-tay-trang", "hw-van-tay-vang",
    "hw-lua-moc-den", "hw-lua-moc-bac", "hw-lua-moc-trang", "hw-lua-moc-vang",
    "hw-lua-am-den", "hw-lua-am-bac",
    "hw-tay-so-den", "hw-tay-so-trang",
    "hw-h-inox-inox", "hw-h-inox-den", "hw-h-inox-vang",
    "hw-tron-am-inox", "hw-tron-am-den", "hw-tron-am-vang",
    # Hinges & extras (4)
    "hinge-3d", "hinge-am", "extra-tay-co", "extra-luoi",
]


def center_crop_16_10(im):
    """Center-crop any landscape/square image to exact 16:10 aspect ratio without distortion."""
    w, h = im.size
    target = 16 / 10
    cur = w / h
    if cur > target:
        nw = round(h * target)
        x0 = (w - nw) // 2
        return im.crop((x0, 0, x0 + nw, h))
    nh = round(w / target)
    y0 = (h - nh) // 2
    return im.crop((0, y0, w, y0 + nh))


def main(only):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(DETAIL_OUT, exist_ok=True)
    prompts = json.load(open(os.path.join(RAW, "prompts.json"), encoding="utf-8"))
    origins = {}
    for name, (raw, size) in FILES.items():
        if only and name not in only:
            continue
        src = os.path.join(RAW, raw + ".png")
        if not os.path.exists(src):
            print(f"{name}: MISSING {raw}", file=sys.stderr)
            continue
        im = Image.open(src).convert("RGB")
        # Center-crop square if raw isn't 1:1
        w, h = im.size
        if w != h:
            side = min(w, h)
            im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        im = im.resize((size, size), Image.LANCZOS)
        out = os.path.join(OUT, name + ".jpg")
        im.save(out, "JPEG", quality=85, optimize=True, progressive=True)
        p = prompts[raw]
        made = time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(src)))
        origin = (f"Generated with {p['model']} on {made} for HTP Door's nhôm kính configurator"
                  + (f", edited from {p['edited_from']}" if p.get("edited_from") else "")
                  + f". Prompt: {p['prompt']} | Afterwards: clean square resize to {size}px with PIL.")
        origins[out] = origin
        print(f"{name}: {os.path.getsize(out) // 1024}KB")
    json.dump(origins, open(os.path.join(HERE, "origins.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    detail_origins = {}
    detail_count = 0
    for name in DETAIL_FILES:
        if only and name not in only:
            continue
        src = os.path.join(RAW, name + ".png")
        if not os.path.exists(src):
            continue
        im = center_crop_16_10(Image.open(src).convert("RGB"))
        big = im.resize((1200, 750), Image.LANCZOS)
        small = im.resize((720, 450), Image.LANCZOS)
        p = prompts[name]
        made = time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(src)))
        why = (f"Generated with {p['model']} on {made} for HTP Door Studio macro preview"
               + (f", edited from {p['edited_from']}" if p.get("edited_from") else "")
               + f". Prompt: {p['prompt']}")
        for path, img, q, sz in (
            (os.path.join(DETAIL_OUT, name + ".jpg"), big, 85, "1200x750"),
            (os.path.join(DETAIL_OUT, name + "-720.jpg"), small, 83, "720x450"),
        ):
            img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
            detail_origins[path] = why + f" | Afterwards: center-cropped to 16:10 and resized to {sz} with PIL."
        detail_count += 1
        print(f"detail/{name}: {os.path.getsize(os.path.join(DETAIL_OUT, name + '.jpg')) // 1024}KB")
    if detail_origins:
        json.dump(detail_origins, open(os.path.join(HERE, "origins-detail.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Finished {len(origins)} close-ups, {detail_count} detail macros")


if __name__ == "__main__":
    main(set(sys.argv[1:]))

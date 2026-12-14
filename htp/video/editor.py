"""HTP editor: before/after images, job reels and photo fixes from real job media.

  python htp/video/editor.py sheet <photos/videos/folders...>   numbered contact sheet, to see a whole dump at once
  python htp/video/editor.py sheet --frames <video>             a frame per second with timestamps, to pick a trim
  python htp/video/editor.py edit <photos...> [--rotate DEG] [--crop x0,y0,x1,y1] [--blur x0,y0,x1,y1]... [--size 4x5]
  python htp/video/editor.py compare <before> <after>           TRƯỚC | SAU image, both photos whole, HTP footer
  python htp/video/editor.py reel <spec.json>                   9:16 reel, plus <spec>-kit/ to finish it in Shotcut
  python htp/video/editor.py motion <spec.json> [--no-render]   the same reel as a huashu-motion film in <spec>-motion/,
                                                                every word and hold time editable in `om studio`

Boxes are fractions (0..1) of the original photo. Output goes to _editor/ beside the first input: a subfolder,
so the website gallery (the top-level photos of a cong-trinh project) never picks it up.
Reel spec, paths relative to the spec file; durations snap to the 0.5 s beat. Whatever the spec leaves out
comes from editor-style.json, Hughie's look (pace, music, music_start, clean):
  {"music": "auto" | "none" | "<a file HTP made or licensed>", "music_start": 0, "clean": false,
   "pace": {"pair": 4, "photo": 1.5, "video": 3, "end": 2.5},
   "shots": [{"pair": ["before.jpg", "after.jpg"], "dur": 5, "text": ["at most two", "short lines"]},
             {"photo": "detail.jpg", "dur": 2, "lines": [[0.1, 0.3, 0.9, 0.3, "11,65 m"]]},
             {"video": "door.mp4", "start": 1.5, "dur": 4, "sound": "original"}],
   "end": {"headline": ["optional extra line"]}}
"lines" are size lines on a photo or clip: x0, y0, x1, y1 as fractions of that photo or clip, then the label.
"clean": no words, badges, size lines or end card. The kit holds each shot without words, each text, badge and
line as a clear PNG, music.wav, and <spec>.mlt: a Shotcut project with all of it on the timeline.
motion writes the fixed photos and clips into <spec>-motion/assets/ and index.html from motion-template.html;
the words, size labels, hold times and end card are composition variables, the render lands in <spec>-motion/out/.
Job specs live in _editor/. Run cleanup.py select first. An operation shot uses the full take and camera sound.
When to use what: .claude/skills/htp-editor/SKILL.md
"""
import argparse, hashlib, io, json, math, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, UnidentifiedImageError

import cleanup
from build_ad import AMBER, ENC, FPS, MIST, NAVY, WHITE, blur_regions, duration, end_card, font, run

LOGO = Path(__file__).parent.parent / "brand" / "logo-htp-door-gold.png"
CTA_CARD = Path(__file__).parent / "cta-card.png"
STYLE = Path(__file__).with_name("editor-style.json")
END = {"products": "Cửa cuốn · Cửa kéo · Cửa nhôm kính", "phone": ["0974 387 181", "0963 021 639"],
       "address": "235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ", "web": "hungthanhphat.vn"}
SIZES = {"4x5": (1080, 1350), "1x1": (1080, 1080), "9x16": (1080, 1920), "4x3": (1600, 1200), "16x9": (1920, 1080)}
W, H = SIZES["9x16"]
VIDEO = {".mp4", ".mov", ".m4v", ".3gp", ".webm", ".mkv"}
MEDIA = VIDEO | {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
# every part converts to and is tagged as bt709, so photos and clips show the same colours after the join
BT709 = "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"


# ---------- media ----------
def outdir(path):
    """_editor/ beside the input, or the input's own folder when it already is one."""
    p = Path(path).resolve().parent
    d = p if p.name == "_editor" else p / "_editor"
    d.mkdir(exist_ok=True)
    return d


def frame(path, t=0.0):
    """One decoded frame. ffmpeg applies phone rotation, and it opens HEIC, which Pillow can't."""
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                          "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")


def load(path):
    try:
        return ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    except UnidentifiedImageError:
        return frame(path)


def hdr(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    return out in ("arib-std-b67", "smpte2084")


def enhance(im):
    """A phone's auto button, gently: levels, a little shadow lift, a touch of colour and crispness."""
    im = ImageOps.autocontrast(im, cutoff=0.5, preserve_tone=True)
    a = np.asarray(im, dtype=np.float32) / 255
    a = np.clip(a + 0.35 * a * (1 - a.mean(axis=2, keepdims=True)) ** 3, 0, 1)   # lifts shadows, leaves highlights
    im = ImageEnhance.Color(Image.fromarray((a * 255 + 0.5).astype(np.uint8))).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=50, threshold=3))


def fit(im, size, max_loss=0.12):
    """Fill the frame by cropping when that costs at most max_loss of the photo, else show it whole on a dim blur of itself."""
    w, h = size
    r, R = im.width / im.height, w / h
    if min(r, R) / max(r, R) >= 1 - max_loss:
        return ImageOps.fit(im, size, Image.LANCZOS)
    bg = ImageOps.fit(im, (w // 10, h // 10)).filter(ImageFilter.GaussianBlur(3)).resize(size, Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    fg = ImageOps.contain(im, size, Image.LANCZOS)
    bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
    return bg


# ---------- text ----------
def pill(d, xy, text, size, after=False, right=False):
    """TRƯỚC (navy) or SAU (amber) tag; xy is its top-left corner, or its top-right one with right=True."""
    f = font("ExtraBold", size)
    w, h = d.textlength(text, font=f) + size, size * 1.6
    x = xy[0] - w if right else xy[0]
    d.rounded_rectangle((x, xy[1], x + w, xy[1] + h), radius=h / 2, fill=AMBER if after else NAVY)
    d.text((x + w / 2, xy[1] + h / 2), text, font=f, fill=NAVY if after else WHITE, anchor="mm")


def caption(img, lines):
    """Up to two lines of text at the top of the Reels safe zone; returns the y just below them."""
    d, y = ImageDraw.Draw(img), 290                       # Reels' own header covers the top ~270 px
    for line in lines:
        f = font("ExtraBold", 60)
        while d.textlength(line, font=f) > W - 200:
            f = font("ExtraBold", f.size - 2)
        tw, h = d.textlength(line, font=f), f.size * 1.55
        d.rounded_rectangle(((W - tw) / 2 - 26, y, (W + tw) / 2 + 26, y + h), radius=18, fill=NAVY)
        d.text((W / 2, y + h / 2), line, font=f, fill=WHITE, anchor="mm")
        y += h + 14
    return y


def line_xy(src, ln):
    """Where a size line lands in the 9:16 frame. src is the photo's or clip's size, ln = [x0, y0, x1, y1, ...]
    in fractions of it; fit() and video_part() place a source the same way, so the line lands where it was measured."""
    w, h = src
    r, R = w / h, W / H
    s = (max if min(r, R) / max(r, R) >= 0.88 else min)(W / w, H / h)
    return [c for fx, fy in (ln[0:2], ln[2:4]) for c in ((W - w * s) / 2 + fx * w * s, (H - h * s) / 2 + fy * h * s)]


def size_line(src, ln):
    """A size line on a clear 9:16 layer, labelled ln[4] ("11,65 m")."""
    ax, ay, bx, by = line_xy(src, ln)
    L = math.hypot(bx - ax, by - ay) or 1
    tx, ty = (ay - by) / L * 24, (bx - ax) / L * 24       # end ticks, square to the line
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for color, width in ((NAVY, 14), (AMBER, 8)):         # a navy edge keeps it visible on a yellow wall
        d.line((ax, ay, bx, by), fill=color, width=width)
        for x, y in ((ax, ay), (bx, by)):
            d.line((x - tx, y - ty, x + tx, y + ty), fill=color, width=width)
    f, (mx, my) = font("ExtraBold", 44), ((ax + bx) / 2, (ay + by) / 2)
    tw = d.textlength(ln[4], font=f)
    d.rounded_rectangle((mx - tw / 2 - 22, my - 36, mx + tw / 2 + 22, my + 36), radius=36, fill=AMBER, outline=NAVY, width=4)
    d.text((mx, my), ln[4], font=f, fill=NAVY, anchor="mm")
    return img


# ---------- sheet ----------
def grid(items, out, cols=5, cell=300):
    sheet = Image.new("RGB", (cols * cell, math.ceil(len(items) / cols) * (cell + 36)), (24, 24, 24))
    d, f = ImageDraw.Draw(sheet), font("SemiBold", 19)
    for i, (im, label) in enumerate(items):
        x, y = i % cols * cell, i // cols * (cell + 36)
        t = ImageOps.contain(im, (cell - 10, cell - 10))
        sheet.paste(t, (x + (cell - t.width) // 2, y + (cell - t.height) // 2))
        d.text((x + 6, y + cell + 6), label[:30], font=f, fill=WHITE)
    sheet.save(out, quality=88)
    print(out)


def cmd_sheet(a):
    if a.frames:
        d = duration(a.frames)
        n = min(12, max(4, round(d)))                     # about one frame a second
        return grid([(frame(a.frames, d * (i + 0.5) / n), f"{d * (i + 0.5) / n:.1f}s") for i in range(n)],
                    outdir(a.frames) / f"{Path(a.frames).stem}-frames.jpg", cols=4)
    files = [f for p in map(Path, a.inputs) for f in (sorted(p.iterdir()) if p.is_dir() else [p])
             if f.is_file() and f.suffix.lower() in MEDIA]
    if not files:
        raise SystemExit("no photos or videos there")
    items = []
    for i, f in enumerate(files, 1):
        if f.suffix.lower() in VIDEO:
            d = duration(f)
            im, label = frame(f, d * 0.4), f"#{i} [{d:.0f}s] {f.name}"
        else:
            im, label = load(f), f"#{i} {f.name}"
        print(f"{label}  {im.width}x{im.height}")
        im.thumbnail((300, 300))                          # a big dump must not sit in memory at full size
        items.append((im, label))
    for k in range(0, len(items), 20):
        grid(items[k:k + 20], outdir(files[0]) / f"sheet-{k // 20 + 1}.jpg")


# ---------- edit / compare ----------
def box(s):
    v = [float(x) for x in s.split(",")]
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1):
        raise ValueError(s)
    return v


def cmd_edit(a):
    for src in map(Path, a.photos):
        if "_editor" in src.resolve().parts:
            raise SystemExit(f"{src}: edit the original, not an editor copy (it would be enhanced twice)")
        im = load(src)
        if a.blur:
            im = blur_regions(im, a.blur, radius=max(12, max(im.size) // 50))
        if a.crop:
            c = a.crop
            im = im.crop((round(c[0] * im.width), round(c[1] * im.height), round(c[2] * im.width), round(c[3] * im.height)))
        if a.rotate:
            t, (w, h) = math.radians(abs(a.rotate)), im.size
            k = min(w / (w * math.cos(t) + h * math.sin(t)), h / (w * math.sin(t) + h * math.cos(t)))  # no empty corners
            im = im.rotate(-a.rotate, Image.BICUBIC).crop(
                (round(w * (1 - k) / 2), round(h * (1 - k) / 2), round(w * (1 + k) / 2), round(h * (1 + k) / 2)))
        im = enhance(im)
        if a.size:
            im = fit(im, SIZES[a.size])
        out = outdir(src) / f"{src.stem}{'-' + a.size if a.size else ''}.jpg"
        im.save(out, quality=92, subsampling=0)           # saved without EXIF, so no GPS leaves the shop
        print(out, f"{im.width}x{im.height}")


def cmd_compare(a):
    b, f = load(a.before), load(a.after)
    side = b.width / b.height + f.width / f.height        # shape of the pair side by side at equal height
    stack = 1 / (b.height / b.width + f.height / f.width) # shape of the pair stacked at equal width
    off = lambda r: max(0.8 / r, r / 1.91)                # 1 = inside the feed window, 4:5 to 1.91:1
    across = off(side) <= off(stack)
    if across:
        ph = min(b.height, f.height, 1600)
        tiles = [im.resize((round(im.width * ph / im.height), ph), Image.LANCZOS) for im in (b, f)]
        u = (tiles[0].width + tiles[1].width) / 1080      # text scale: the image shows ~1080 px wide in a feed
    else:
        pw = min(b.width, f.width, 1600)
        tiles = [im.resize((pw, round(im.height * pw / im.width)), Image.LANCZOS) for im in (b, f)]
        u = pw / 1080
    gap, foot, m = round(10 * u), 0 if a.clean else round(104 * u), round(22 * u)
    cw = tiles[0].width + gap + tiles[1].width if across else tiles[0].width
    ch = tiles[0].height if across else tiles[0].height + gap + tiles[1].height
    cw2 = max(cw, round(0.8 * (ch + foot)))               # pad into the feed window so nothing gets cut off
    ch2 = max(ch + foot, round(cw2 / 1.91))
    img = Image.new("RGB", (cw2, ch2), WHITE if a.clean else NAVY)
    x0, y0 = (cw2 - cw) // 2, (ch2 - foot - ch) // 2
    pos = [(x0, y0), (x0 + tiles[0].width + gap, y0) if across else (x0, y0 + tiles[0].height + gap)]
    for t, p in zip(tiles, pos):
        img.paste(t, p)
    if not a.clean:
        d = ImageDraw.Draw(img)
        pill(d, (pos[0][0] + m, pos[0][1] + m), "TRƯỚC", round(34 * u))
        pill(d, (pos[1][0] + m, pos[1][1] + m), "SAU", round(34 * u), after=True)
        fy, pad = ch2 - foot, round(28 * u)
        lg = ImageOps.contain(Image.open(LOGO).convert("RGBA"), (round(foot * 2.0), round(foot * 0.74)), Image.LANCZOS)
        img.paste(lg, (pad, fy + (foot - lg.height) // 2), lg)
        tx = pad + lg.width + round(18 * u)
        d.text((tx, fy + foot * 0.32), "HƯNG THÀNH PHÁT", font=font("ExtraBold", round(30 * u)), fill=AMBER, anchor="lm")
        d.text((tx, fy + foot * 0.70), END["products"], font=font("Medium", round(22 * u)), fill=MIST, anchor="lm")
        d.text((cw2 - pad, fy + foot * 0.32), " · ".join(END["phone"]), font=font("Bold", round(29 * u)), fill=WHITE, anchor="rm")
        d.text((cw2 - pad, fy + foot * 0.70), END["web"], font=font("Medium", round(22 * u)), fill=MIST, anchor="rm")
    out = outdir(a.after) / f"truoc-sau-{Path(a.before).stem}-{Path(a.after).stem}.jpg"
    img.save(out, quality=92, subsampling=0)
    print(out, f"{cw2}x{ch2}", "side by side" if across else "stacked")


# ---------- reel ----------
def encode(frames, out):
    """Pipe RGB frames into x264 with build_ad's settings, so every part joins with -c copy."""
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-vf", BT709, *ENC, str(out)], stdin=subprocess.PIPE)
    try:
        for fr in frames:
            p.stdin.write(fr)
        p.stdin.close()
    except BrokenPipeError:                               # ffmpeg died; its own error is already on screen
        pass
    if p.wait():
        raise SystemExit(f"ffmpeg could not encode {out}")


def cta_overlay(img, e=None):
    """In-clip HTP call-to-action card inside the 9:16 Reels safe zone, no extra duration."""
    if CTA_CARD.exists() and not isinstance(e, dict):
        card = Image.open(CTA_CARD).convert("RGBA")
        cw = W - 130                                      # 950 px inside 65 px Reels side safe margins
        ch = round(card.height * cw / card.width)
        card = card.resize((cw, ch), Image.LANCZOS)
        x0, y0 = (W - cw) // 2, 1236 - ch                 # sits cleanly above the 670 px Reels bottom UI zone
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        shadow.paste((0, 0, 0, 150), (x0, y0 + 12), card.getchannel("A"))
        shadow = shadow.filter(ImageFilter.GaussianBlur(24))
        ov = Image.alpha_composite(ov, shadow)
        ov.alpha_composite(card, (x0, y0))
        return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    cfg = {**END, **(e if isinstance(e, dict) else {})}
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = 65, 870, W - 65, 1230
    d.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=NAVY + (232,), outline=AMBER + (210,), width=3)
    lg = ImageOps.contain(Image.open(LOGO).convert("RGBA"), (240, 110), Image.LANCZOS)
    ov.paste(lg, (x0 + 30, y0 + 28 + (136 - lg.height) // 2), lg)
    tx, max_w = x0 + 30 + lg.width + 24, x1 - (x0 + 30 + lg.width + 24) - 28
    d.text((tx, y0 + 68), "HƯNG THÀNH PHÁT", font=font("ExtraBold", 44), fill=AMBER, anchor="lm")
    prod = f"Chuyên {cfg['products'][0].lower()}{cfg['products'][1:]}"
    fp = font("SemiBold", 28)
    while d.textlength(prod, font=fp) > max_w:
        fp = font("SemiBold", fp.size - 1)
    d.text((tx, y0 + 124), prod, font=fp, fill=WHITE, anchor="lm")
    d.line([(x0 + 30, y0 + 188), (x1 - 30, y0 + 188)], fill=(255, 255, 255, 55), width=2)
    phones = " · ".join(cfg["phone"]) if isinstance(cfg["phone"], list) else cfg["phone"]
    hotline = f"Hotline: {phones}"
    fh = font("ExtraBold", 38)
    while d.textlength(hotline, font=fh) > (x1 - x0 - 60):
        fh = font("ExtraBold", fh.size - 1)
    d.text((W / 2, y0 + 244), hotline, font=fh, fill=WHITE, anchor="mm")
    d.text((W / 2, y0 + 306), cfg["web"], font=font("SemiBold", 32), fill=AMBER, anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def still_frames(img, n, fade=0, fade_from=None):
    data = img.tobytes()
    base = fade_from if fade_from is not None else Image.new("RGB", img.size, NAVY)
    for k in range(n):
        yield Image.blend(base, img, (k + 1) / (fade + 1)).tobytes() if k < fade else data


def pair_frames(before, after, n):
    """Hold the before, sweep the after in from the right (halfway it is the side-by-side), hold the after."""
    hold, sweep = round(n * 0.4), round(n * 0.2)
    A, B = before.tobytes(), after.tobytes()
    for k in range(n):
        if k < hold or k >= hold + sweep:
            yield A if k < hold else B
            continue
        p = (k - hold + 1) / (sweep + 1)
        x = round(W * (1 - p * p * (3 - 2 * p)))          # smoothstep: eases in and out
        fr = before.copy()
        fr.paste(after.crop((x, 0, W, H)), (x, 0))
        ImageDraw.Draw(fr).rectangle((x - 3, 0, x + 3, H), fill=WHITE)
        yield fr.tobytes()


def video_part(src, start, dur, out):
    """One clip as a 9:16 part without words; returns the clip's frame size, for size lines."""
    first = frame(src, start)
    r, R = first.width / first.height, W / H
    tm = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
          if hdr(src) else "")                            # iPhone HDR clips look washed out without a tone map
    if min(r, R) / max(r, R) >= 0.88:                     # same rule as fit(): crop a little, or show it whole
        g = f"[0:v]{tm}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}[b]"
    else:
        g = (f"[0:v]{tm}split[x][y];[x]scale={W // 10}:{H // 10}:force_original_aspect_ratio=increase,"
             f"crop={W // 10}:{H // 10},gblur=sigma=3,scale={W}:{H},colorlevels=romax=.55:gomax=.55:bomax=.55[bg];"
             f"[y]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[b]")
    run("ffmpeg", "-y", "-ss", start, "-t", f"{dur:.3f}", "-i", src,
        "-filter_complex", f"{g};[b]fps={FPS},{BT709},setsar=1[v]", "-map", "[v]", "-an", "-t", f"{dur:.3f}", *ENC, out)
    return first.size


def synth(total, accents, out, sr=44100):
    """An original calm instrumental, composed here so HTP owns it: D-A-Bm-G at 120 bpm, a chime on each reveal."""
    n = int(total * sr) + 1
    mix = np.zeros(n)

    def note(midi, start, amp, decay, length):
        i = int(start * sr)
        if i >= n:
            return
        tt = np.arange(min(n - i, int(length * sr))) / sr
        f = 440 * 2 ** ((midi - 69) / 12)
        env = np.minimum(1, tt / 0.015) * np.exp(-tt / decay) * np.clip((length - tt) / 0.15, 0, 1)
        mix[i:i + len(tt)] += amp * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
                                           + 0.1 * np.sin(6 * np.pi * f * tt))

    chords = [(50, 57, 62, 66), (45, 52, 57, 61), (47, 54, 59, 62), (43, 50, 55, 59)]   # D, A, Bm, G
    for bar in range(math.ceil(total / 2)):
        c, s = chords[bar % 4], bar * 2.0
        note(c[0] - 12, s, 0.35, 1.2, 2.0)                # bass
        for m in c:
            note(m, s, 0.08, 1.6, 2.0)                    # chord
        for k, j in enumerate((0, 1, 2, 3, 2, 1, 2, 3)):  # arpeggio in eighths
            note(c[j] + 12, s + k * 0.25, 0.06, 0.3, 0.6)
    for t in accents:
        for m in (74, 81, 86):
            note(m, t, 0.07, 1.0, 3.0)                    # chime
    ir_len = int(1.2 * sr)                                # a little room: decaying-noise reverb
    ir = np.random.default_rng(7).standard_normal(ir_len) * np.exp(-np.arange(ir_len) / (0.22 * sr))
    L = 1 << (n + ir_len).bit_length()
    wet = np.fft.irfft(np.fft.rfft(mix, L) * np.fft.rfft(ir, L), L)[:n]
    mix += 0.2 * wet * np.abs(mix).max() / np.abs(wet).max()
    pcm = (mix / np.abs(mix).max() * 0.8 * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def shotcut(path, parts, layers, music, n):
    """The reel as a Shotcut project: V1 the shots, V2 and up each text, badge and line, A1 the music.
    Built the way Shotcut builds its own (src/models/multitrackmodel.cpp); paths are relative, so the kit can move."""
    lanes = []                                            # layers that overlap in time need tracks of their own
    for lay in sorted(layers, key=lambda l: l[1]):
        lane = next((l for l in lanes if l[-1][2] <= lay[1]), None)
        lane.append(lay) if lane else lanes.append([lay])
    xml, tracks = [], []

    def clip(cid, file, length, service):
        xml.append(f'<producer id="{cid}" in="0" out="{length - 1}"><property name="length">{length}</property>'
                   f'<property name="eof">pause</property><property name="resource">{file.name}</property>'
                   f'<property name="mlt_service">{service}</property><property name="shotcut:caption">{file.name}</property>'
                   '</producer>')

    def track(kind, entries):                             # entries: (clip id, first frame, frames)
        body, at = "", 0
        for cid, f0, length in entries:
            body += (f'<blank length="{f0 - at}"/>' if f0 > at else "") + f'<entry producer="{cid}" in="0" out="{length - 1}"/>'
            at = f0 + length
        name = f"{kind[0].upper()}{sum(k == kind for _, k in tracks) + 1}"   # V1, V2, ... A1
        tracks.append((name, kind))
        xml.append(f'<playlist id="{name}"><property name="shotcut:{kind}">1</property>'
                   f'<property name="shotcut:name">{name}</property>{body}</playlist>')

    entries, at = [], 0
    for k, (p, length) in enumerate(parts):
        clip(f"shot{k}", p, length, "avformat")
        entries.append((f"shot{k}", at, length))
        at += length
    track("video", entries)
    for j, lane in enumerate(lanes):
        for k, (png, f0, f1) in enumerate(lane):
            clip(f"layer{j}-{k}", png, n, "qimage")       # as long as the reel, so a layer can be stretched
        track("video", [(f"layer{j}-{k}", f0, f1 - f0) for k, (png, f0, f1) in enumerate(lane)])
    if music:
        clip("music", music, n, "avformat")
        track("audio", [("music", 0, n)])
    tr, mix, blend = "", "", ""
    for i, (name, kind) in enumerate(tracks, 1):
        tr += f'<track producer="{name}"' + (' hide="video"/>' if kind == "audio" else "/>")
        mix += (f'<transition id="mix{i}"><property name="a_track">0</property><property name="b_track">{i}</property>'
                '<property name="mlt_service">mix</property><property name="always_active">1</property>'
                '<property name="sum">1</property></transition>')
        if kind == "video":                               # every upper video track blends onto V1; V1's own blend is off
            blend += (f'<transition id="blend{i}"><property name="a_track">{0 if i == 1 else 1}</property>'
                      f'<property name="b_track">{i}</property><property name="mlt_service">qtblend</property>'
                      '<property name="threads">0</property>'
                      + ('<property name="disable">1</property>' if i == 1 else "") + '</transition>')
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<mlt LC_NUMERIC="C" version="7.0.0">'
        f'<profile description="HTP reel 9:16" width="{W}" height="{H}" progressive="1" sample_aspect_num="1" '
        f'sample_aspect_den="1" display_aspect_num="9" display_aspect_den="16" frame_rate_num="{FPS}" frame_rate_den="1" '
        f'colorspace="709"/><producer id="black" in="0" out="{n - 1}"><property name="length">{n}</property>'
        '<property name="eof">pause</property><property name="resource">0</property><property name="mlt_service">color</property>'
        '<property name="mlt_image_format">rgba</property><property name="set.test_audio">0</property></producer>'
        f'<playlist id="background"><entry producer="black" in="0" out="{n - 1}"/></playlist>{"".join(xml)}'
        f'<tractor id="tractor0" in="0" out="{n - 1}"><property name="shotcut">1</property>'
        f'<property name="shotcut:projectAudioChannels">2</property><track producer="background"/>{tr}{mix}{blend}'
        '</tractor></mlt>\n', encoding="utf-8")


def reel_spec(path):
    """A reel spec with Hughie's style (editor-style.json) filling in whatever the spec leaves out."""
    spec_path = Path(path).resolve()
    root, spec = spec_path.parent, json.loads(spec_path.read_text(encoding="utf-8"))
    if root.name == "_editor" or (root / "_editor" / "selected.json").exists():
        job = root.parent if root.name == "_editor" else root
        try:
            shots = cleanup.selected(job)
            checked = {cleanup.inside(job, shot["result"]): shot for shot in shots}
            crew_started = False
            for scene in spec["shots"]:
                names = scene["pair"] if "pair" in scene else [scene.get("photo") or scene["video"]]
                for index, name in enumerate(names):
                    path = (root / name).resolve()
                    if path not in checked:
                        raise ValueError(f"Shot has not passed cleanup: {path}")
                    role = checked[path]["role"]
                    if "pair" in scene and role != ("before", "after")[index]:
                        raise ValueError("Use the inspected before and after shots in that order.")
                    if crew_started and role != "crew":
                        raise ValueError("Crew shots belong at the close.")
                    crew_started = role == "crew"
                    if role == "operation":
                        if "video" not in scene or scene.get("start", 0):
                            raise ValueError("Use the complete operation take from time zero.")
                        scene["sound"] = "original"
                        scene["dur"] = cleanup.probe(path)[1]
            spec["_sources"] = shots
        except (OSError, KeyError, ValueError) as error:
            raise SystemExit(str(error)) from error
    look = json.loads(STYLE.read_text(encoding="utf-8"))
    pace, clean = {**look["pace"], **spec.get("pace", {})}, spec.get("clean", look["clean"])
    music, mroot, ms = ((spec["music"], root, spec.get("music_start", 0)) if "music" in spec
                        else (look["music"], STYLE.parent, look.get("music_start", 0)))
    return spec_path, root, spec, pace, clean, music, mroot, ms


def beat(s):
    return max(0.5, round(s * 2) / 2)                     # cuts land on the music's 0.5 s beat


def clip_time(path, shot, pace, timeline_start, recorded):
    start = shot.get("start", 0)
    length = shot.get("dur", pace["video"])
    if shot.get("sound") == "original":
        _, seconds, audio = cleanup.probe(path)
        if not audio:
            raise SystemExit(f"{path}: missing camera sound")
        limit = round((seconds - start) * FPS) / FPS
        dur = min(round(length * FPS) / FPS, limit)
        recorded.append((path, start, timeline_start, dur))
    else:
        limit = math.floor((duration(path) - start) * 2) / 2
        dur = min(beat(length), limit)
    if dur < 0.5 or start < 0:
        raise SystemExit(f"{path}: need at least 0.5 s after start={start}")
    return start, dur, min(limit, dur + 2)


def camera_mix(output, recorded, total, bed=None, offset=0):
    """Replace music by recorded sound at the exact shot boundaries, without stretching the take."""
    rate = 48000
    track = np.zeros((round(total * rate), 2), dtype="<i2")

    def pcm(path, start, seconds, loop=False):
        data = subprocess.check_output([
            "ffmpeg", "-v", "error", *(["-stream_loop", "-1"] if loop else []),
            "-ss", str(start), "-i", str(path), "-t", str(seconds), "-vn", "-ac", "2",
            "-ar", str(rate), "-f", "s16le", "-"
        ])
        return np.frombuffer(data, dtype="<i2").reshape(-1, 2)

    if bed:
        music = pcm(bed, offset, total, loop=True)[:len(track)]
        track[:len(music)] = music
        fade = min(len(track), rate)
        track[-fade:] = track[-fade:] * np.linspace(1, 0, fade)[:, None]
    for path, start, at, seconds in recorded:
        begin, end = round(at * rate), round((at + seconds) * rate)
        sound = pcm(path, start, seconds)[:end - begin]
        track[begin:end] = 0
        track[begin:begin + len(sound)] = sound
    with wave.open(str(output), "wb") as audio:
        audio.setparams((2, 2, rate, 0, "NONE", ""))
        audio.writeframes(track.tobytes())


def cmd_reel(a):
    spec_path, root, spec, pace, clean, music, mroot, ms = reel_spec(a.spec)
    out, kit = spec_path.with_suffix(".mp4"), spec_path.with_name(spec_path.stem + "-kit")
    project = kit / f"{spec_path.stem}.mlt"
    if project.exists() and "Shotcut version" in project.read_text(encoding="utf-8", errors="ignore"):
        raise SystemExit(f"{project} holds edits saved in Shotcut: rename {kit.name} before making this reel again")
    kit.mkdir(exist_ok=True)
    parts, layers, f, accents, recorded = [], [], 0, [], []

    def layer(name, img, f0, f1):
        img.save(kit / name)
        layers.append((kit / name, f0, f1))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, sh in enumerate(spec["shots"], 1):
            part, text, src = kit / f"{i:02d}.mp4", [] if clean else sh.get("text", []), None
            if "pair" in sh:                              # whole frames, never cropped (Hughie, 10/12/2026)
                n = round(beat(sh.get("dur", pace["pair"])) * FPS)
                before, after = (fit(load(root / p), (W, H), max_loss=0) for p in sh["pair"])
                encode(pair_frames(before, after, n), part)
                hold, sweep = round(n * 0.4), round(n * 0.2)
                accents.append((f + hold) / FPS)
            elif "video" in sh:
                v = root / sh["video"]
                start, dur, _ = clip_time(v, sh, pace, f / FPS, recorded)
                n, src = round(dur * FPS), video_part(v, start, dur, part)
            else:
                n, im = round(beat(sh.get("dur", pace["photo"])) * FPS), load(root / sh["photo"])
                img, src = fit(im, (W, H)), im.size
                if sh.get("cta"):
                    encode(still_frames(cta_overlay(img, sh["cta"]), n, fade=9, fade_from=img), part)
                else:
                    encode(still_frames(img, n), part)
            y = 290
            if text:
                img = Image.new("RGBA", (W, H))
                y = caption(img, text)
                layer(f"{i:02d}-text.png", img, f, f + n)
            if "pair" in sh and not clean:                # each badge shows while its side of the sweep is on screen
                for tag, f0, f1 in (("TRƯỚC", f, f + hold + round(sweep * 0.64)), ("SAU", f + hold + round(sweep * 0.36), f + n)):
                    img, after = Image.new("RGBA", (W, H)), tag == "SAU"
                    pill(ImageDraw.Draw(img), (W - 70 if after else 70, y + 10), tag, 46, after=after, right=after)
                    layer(f"{i:02d}-{'sau' if after else 'truoc'}.png", img, f0, f1)
            for k, ln in enumerate([] if clean or src is None else sh.get("lines", []), 1):
                layer(f"{i:02d}-line-{k}.png", size_line(src, ln), f, f + n)
            parts.append((part, n))
            f += n
        end_cfg = spec.get("end", False if clean else {})
        if end_cfg is not False:
            end_card({**END, **(end_cfg if isinstance(end_cfg, dict) else {})}, LOGO, W, H, tmp / "end.png")
            n = round(beat(pace["end"]) * FPS)
            encode(still_frames(Image.open(tmp / "end.png").convert("RGB"), n, fade=9), kit / "end.mp4")
            accents.append(f / FPS)
            parts.append((kit / "end.mp4", n))
            f += n
        t = f / FPS
        if music != "none":                               # the reel's own track, faded and levelled, also for the kit
            if music == "auto":
                synth(t, accents, tmp / "synth.wav")
            run("ffmpeg", "-y", "-stream_loop", "-1", *(["-ss", f"{ms:.2f}"] if ms else []),
                "-i", tmp / "synth.wav" if music == "auto" else mroot / music,
                "-af", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st={t - 1.5:.2f}:d=1.5", "-t", f"{t:.3f}",
                "-ar", "48000", "-ac", "2", kit / "music.wav")
        soundtrack = kit / "music.wav" if music != "none" else None
        if recorded:
            camera_mix(kit / "soundtrack.wav", recorded, t, soundtrack)
            soundtrack = kit / "soundtrack.wav"
        (tmp / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p, _ in parts), encoding="utf-8")
        run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "list.txt", "-c", "copy", tmp / "joined.mp4")
        g, last = "", "0:v"
        for k, (_, f0, f1) in enumerate(layers, 1):       # half-frame margins: each layer is on exactly its frames
            g += f"[{last}][{k}:v]overlay=format=rgb:enable='between(t,{(f0 - .5) / FPS:.4f},{(f1 - .5) / FPS:.4f})'[o{k}];"
            last = f"o{k}"
        video = ["-filter_complex", f"{g}[{last}]{BT709},setsar=1[v]", "-map", "[v]", *ENC] if layers else ["-map", "0:v", "-c:v", "copy"]
        audio = ["-i", soundtrack] if soundtrack else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        run("ffmpeg", "-y", "-i", tmp / "joined.mp4", *[x for p, _, _ in layers for x in ("-i", p)], *audio, *video,
            "-map", f"{len(layers) + 1}:a", "-t", f"{t:.3f}", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", out)
    shotcut(project, parts, layers, soundtrack, f)
    print(out, f"{t:.1f}s")
    print(project, "(Shotcut project, to finish by hand)")


def cmd_motion(a):
    """The reel spec as a huashu-motion film: the same shots, with the words, size labels, hold times and end card as
    variables that Hughie edits in `om studio`. The pictures are the job's own, fixed here."""
    spec_path, root, spec, pace, clean, music, mroot, ms = reel_spec(a.spec)
    om = shutil.which("om")
    if not om:
        raise SystemExit("huashu-motion's `om` is not installed: see .claude/skills/htp-editor/SKILL.md")
    d = spec_path.with_name(spec_path.stem + "-motion")
    html, made = d / "index.html", d / ".htp-made"
    sha = lambda: hashlib.sha256(html.read_bytes()).hexdigest()
    if html.exists():                                     # never overwrite what was changed or commented in the studio
        if not made.exists() or made.read_text() != sha() or (d / ".om" / "inbox.jsonl").exists():
            raise SystemExit(f"{d} has edits or comments from om studio: rename it before making this film again")
        shutil.rmtree(d)
    run(om, "new", d, "--template", "blank")              # vendor/: GSAP and the om runtime of the installed om
    assets = d / "assets"
    for f in (assets / "fonts").iterdir():
        f.unlink()                                        # the blank template's Chinese fonts; HTP uses Inter
    for f in (Path(__file__).parent / "fonts").glob("Inter-*"):
        shutil.copy(f, assets / "fonts")
    shutil.copy(LOGO, assets / "logo.png")
    shots, var, t, accents, recorded = [], [], 0, [], []
    mat = ["# Materials", "", "HTP's own job photos and clips, fixed and fitted by editor.py. Anything added later gets a line, AI-made files with their tool.", "",
           f"- assets/logo.png: {LOGO}", "- assets/fonts/Inter-*.ttf: Inter, SIL Open Font License (htp/video/fonts/Inter-LICENSE.txt)"]
    for shot in spec.get("_sources", []):
        mat.append(f"- {shot['role']}: {shot['original']} → {shot['result']} ({shot['tool']}, "
                   f"removed: {shot['remove'] or 'none'}, SHA-256 {shot['resultSha256']})")

    def v(vid, label, default, group, **kw):
        var.append({"id": vid, "type": "string" if isinstance(default, str) else "number", "label": label,
                    "default": default, "group": group, **kw})

    for i, sh in enumerate(spec["shots"], 1):
        s, src, top, text = {"lines": []}, None, 30, [] if clean else sh.get("text", [])
        if "pair" in sh:                                  # whole frames, never cropped, like the reel
            s["pair"] = []
            for side, p in zip(("truoc", "sau"), sh["pair"]):
                fit(load(root / p), (W, H), max_loss=0).save(assets / f"{i:02d}-{side}.jpg", quality=92)
                s["pair"].append(f"assets/{i:02d}-{side}.jpg")
                mat.append(f"- assets/{i:02d}-{side}.jpg: {root / p}")
            dur = beat(sh.get("dur", pace["pair"]))
            accents.append(t + dur * 0.4)
        elif "video" in sh:
            vid = root / sh["video"]
            start, dur, top = clip_time(vid, sh, pace, t, recorded)
            src, s["video"] = video_part(vid, start, top, assets / f"{i:02d}.mp4"), f"assets/{i:02d}.mp4"
            mat.append(f"- assets/{i:02d}.mp4: {vid}, from {start} s")
        else:
            im = load(root / sh["photo"])
            fit(im, (W, H)).save(assets / f"{i:02d}.jpg", quality=92)
            s["photo"], src, dur = f"assets/{i:02d}.jpg", im.size, beat(sh.get("dur", pace["photo"]))
            mat.append(f"- assets/{i:02d}.jpg: {root / sh['photo']}")
            if sh.get("cta"):
                if isinstance(sh["cta"], dict) or not CTA_CARD.exists():
                    raise SystemExit("motion shows cta-card.png; a cta with its own fields needs editor.py reel")
                shutil.copy(CTA_CARD, assets / "cta-card.png")
                s["cta"] = True
                mat.append(f"- assets/cta-card.png: {CTA_CARD}")
        v(f"d{i}", "Giây", dur, f"Cảnh {i}", min=0.5, max=top, step=0.5)
        for k in (0, 1):
            v(f"t{i}{'ab'[k]}", f"Dòng {k + 1}", text[k] if k < len(text) else "", f"Cảnh {i}")
        for k, ln in enumerate([] if clean or src is None else sh.get("lines", []), 1):
            s["lines"].append([round(c) for c in line_xy(src, ln)])
            v(f"l{i}_{k}", f"Kích thước {k}", ln[4], f"Cảnh {i}")
        shots.append(s)
        t += dur
    if not clean:
        v("truoc", "Trước", "TRƯỚC", "Nhãn")
        v("sau", "Sau", "SAU", "Nhãn")
    end = spec.get("end", False if clean else {})
    if end is not False:
        e = {**END, **(end if isinstance(end, dict) else {})}
        head, phones = e.get("headline", []), [e["phone"]] if isinstance(e["phone"], str) else e["phone"]
        for k in (0, 1):
            v(f"head{k + 1}", f"Tiêu đề {k + 1}", head[k] if k < len(head) else "", "Khung cuối")
        v("products", "Sản phẩm", e["products"], "Khung cuối")
        for k in (0, 1):
            v(f"phone{k + 1}", f"Điện thoại {k + 1}", phones[k] if k < len(phones) else "", "Khung cuối")
        v("address", "Địa chỉ", e["address"], "Khung cuối")
        v("web", "Trang web", e["web"], "Khung cuối")
        v("endHold", "Giây", beat(pace["end"]), "Khung cuối", min=0.5, max=10, step=0.5)
        accents.append(t)
        t += beat(pace["end"])
    job = spec_path.parent.parent.name if spec_path.parent.name == "_editor" else spec_path.parent.name
    data = json.dumps({"shots": shots, "badges": not clean, "end": end is not False}, ensure_ascii=False)
    html.write_text((Path(__file__).parent / "motion-template.html").read_text(encoding="utf-8")
                    .replace("/*VARS*/", json.dumps(var, ensure_ascii=False).replace("&", "&amp;").replace("'", "&#39;"))
                    .replace("/*DATA*/", data.replace("</", "<\\/")).replace("/*TITLE*/", job), encoding="utf-8")
    if recorded:
        # Fixed shot times keep the camera audio in sync. Beat snapping belongs to music-only cuts.
        bed = None if music == "none" else mroot / music
        if music == "auto":
            bed = assets / "instrumental.wav"
            synth(t, accents, bed)
        camera_mix(assets / "soundtrack.wav", recorded, t, bed, ms)
        tag = (f'<audio id="camera" src="assets/soundtrack.wav" data-start="0" '
               f'data-duration="{t}" data-track-index="8" data-volume="1"></audio>')
        html.write_text(html.read_text(encoding="utf-8").replace("<body>", "<body>\n" + tag), encoding="utf-8")
        mat.append(f"- assets/soundtrack.wav: music {bed or 'none'}, camera sound replaces music during:")
        mat.extend(f"  - {at:.3f}s: {path} from {start}s for {seconds:.3f}s" for path, start, at, seconds in recorded)
    elif music != "none":
        with tempfile.TemporaryDirectory() as tmp:
            track = Path(tmp) / "htp-nhac.wav" if music == "auto" else mroot / music
            if music == "auto":
                synth(t, accents, track)
            run(om, "sound", d, "--music", track, *(["--start", ms] if ms else []))
        mat.append(f"- assets/music/{track.name}: " + ("an instrumental composed in code by editor.py synth(), HTP's own"
                   if music == "auto" else f"{track} (licence beside it: {track.parent / 'LICENSE.txt'})"))
    (d / "materials.md").write_text("\n".join(mat) + "\n", encoding="utf-8")
    if not a.no_render:
        log = subprocess.run([om, "render", d, "--workers", "3", *(["--silent"] if music == "none" and not recorded else [])],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        said = log.stdout + log.stderr
        if log.returncode:
            raise SystemExit(f"om render failed:\n{said[-2000:]}")
        film = max((d / "out").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if "signature off" not in said:                   # Hughie, 13/12: no huashu label anywhere
            film.unlink()
            raise SystemExit(f"om render did not confirm the signature is off, so the render was deleted:\n{said[-800:]}")
        print(film, f"{duration(film):.1f}s")
    made.write_text(sha())
    print(html, "(om studio project, to finish by hand)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet")
    s.add_argument("inputs", nargs="*")
    s.add_argument("--frames", help="one video: a frame per second with timestamps")
    s.set_defaults(func=cmd_sheet)
    e = sub.add_parser("edit")
    e.add_argument("photos", nargs="+")
    e.add_argument("--rotate", type=float, default=0, help="degrees clockwise, to stand leaning verticals up")
    e.add_argument("--crop", type=box, help="x0,y0,x1,y1 to keep")
    e.add_argument("--blur", type=box, action="append", default=[], help="x0,y0,x1,y1 to hide (repeatable)")
    e.add_argument("--size", choices=SIZES)
    e.set_defaults(func=cmd_edit)
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--clean", action="store_true", help="pure comparison without TRƯỚC/SAU badges or HTP footer")
    c.set_defaults(func=cmd_compare)
    r = sub.add_parser("reel")
    r.add_argument("spec")
    r.set_defaults(func=cmd_reel)
    m = sub.add_parser("motion")
    m.add_argument("spec")
    m.add_argument("--no-render", action="store_true", help="write the project only (om render it later)")
    m.set_defaults(func=cmd_motion)
    a = ap.parse_args(argv)
    if a.cmd == "sheet" and not (a.inputs or a.frames):
        ap.error("sheet needs files/folders or --frames <video>")
    try:
        a.func(a)
    except subprocess.CalledProcessError as err:          # build_ad.run captures output; show it
        said = (err.stderr or b"") + (err.stdout or b"")
        raise SystemExit(f"{Path(err.cmd[0]).stem} failed:\n{said.decode(errors='ignore')[-1500:]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")             # Vietnamese file names on a Windows pipe
    main()

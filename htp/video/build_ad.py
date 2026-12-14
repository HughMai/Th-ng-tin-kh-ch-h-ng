"""Build an ad-ready HTP video (9:16 or 4:5) from a JSON spec.

Usage: python htp/video/build_ad.py <spec.json> [--format 9x16|4x5] [--hook A|B|C] [--out name.mp4]

Spec (paths relative to the spec file):
{
  "brand_tag": "HƯNG THÀNH PHÁT · TỪ 2005",
  "logo": "...png",
  "hooks": {"A": {scene}, "B": {scene}, "C": {scene}},     # scene 0, picked by --hook
  "scenes": [{scene}, ...],
  "end": {"audio": "...", "headline": [..], "products": "..", "phone": "..", "address": "..", "web": ".."}
}
scene = {"audio": "vo.wav", "caption": ["line 1", "line 2"], "min": 2.5,
         one of: "photo": "x.jpg"  (+ "crop": [x0,y0,x1,y1] fractions, "fit": "cover"|"contain",
                                     "blur": [[x0,y0,x1,y1], ...], "motion": "in"|"out", "callout": [x0,y0,x1,y1])
                 "video": "clip.mp4" (+ "start": seconds, "mute": true)}
Reels safe zones (9:16): keep text out of the top 270px, bottom 670px and 65px sides.
"""
import argparse, json, subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).parent
FONT = {w: str(HERE / "fonts" / f"Inter-{w}.ttf") for w in ("Regular", "Medium", "SemiBold", "Bold", "ExtraBold")}
NAVY, NAVY_DEEP, AMBER, WHITE, MIST = (10, 37, 64), (8, 30, 54), (251, 191, 36), (255, 255, 255), (230, 235, 241)
FPS, PAD = 30, 0.35                               # PAD: breath after each VO line
FORMATS = {"9x16": (1080, 1920), "4x5": (1080, 1350)}


def run(*args):
    subprocess.run([str(a) for a in args], check=True, capture_output=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def font(weight, size):
    return ImageFont.truetype(FONT[weight], size)


def layout(W, H):
    """Caption block and tag positions per format."""
    if H == 1920:                                  # Reels: caption sits just above the bottom 35% UI zone
        return {"cap_bottom": 1235, "tag_y": 285, "grad_top": 900, "side": 65}
    return {"cap_bottom": H - 70, "tag_y": 50, "grad_top": int(H * 0.55), "side": 60}


# ---------- stills ----------
def blur_regions(im, boxes, radius=28):
    """Blur [x0,y0,x1,y1] boxes (fractions of the photo) with a feathered edge, no visible box."""
    w, h = im.size
    blurred = im.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    for b in boxes:
        md.rectangle((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)), fill=255)
    feather = mask.filter(ImageFilter.GaussianBlur(max(6, w // 60)))
    return Image.composite(blurred, im, ImageChops.lighter(mask, feather))   # fully hidden inside, soft only outside


def prep_still(src, sc, W, H, out):
    """Crop/blur the photo and render it at 2x so zoompan stays sharp."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if sc.get("blur"):                             # cover stamps / third-party signs before cropping
        im = blur_regions(im, sc["blur"])
    if "crop" in sc:
        c = sc["crop"]
        im = im.crop((int(c[0] * w), int(c[1] * h), int(c[2] * w), int(c[3] * h)))
    W2, H2 = W * 2, H * 2
    if sc.get("fit", "cover") == "cover":
        s = max(W2 / im.width, H2 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x, y = (im.width - W2) // 2, (im.height - H2) // 2
        canvas = im.crop((x, y, x + W2, y + H2))
    else:                                          # contain on a blurred, darkened fill
        bg = im.resize((W2, H2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        canvas = Image.blend(bg, Image.new("RGB", bg.size, NAVY_DEEP), 0.45)
        s = min(W2 / im.width, (H2 * 0.62) / im.height)
        fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        canvas.paste(fg, ((W2 - fg.width) // 2, int(H2 * 0.16)))
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    canvas.save(out, quality=95)


def overlay(sc, W, H, tag, out, src=None):
    """Transparent overlay: bottom gradient, brand tag, caption, optional callout of a photo region."""
    L = layout(W, H)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = Image.new("L", (1, H), 0)
    for y in range(L["grad_top"], H):              # navy gradient keeps captions legible and hides bottom stamps
        t = (y - L["grad_top"]) / (H - L["grad_top"])
        g.putpixel((0, y), int(235 * min(1, t * 1.25)))
    ov.paste(Image.new("RGBA", (W, H), NAVY + (255,)), (0, 0), g.resize((W, H)))
    d = ImageDraw.Draw(ov)

    f = font("SemiBold", 30)                       # brand tag pill (top-left, inside safe zone)
    tw = d.textlength(tag, font=f)
    x0, y0 = L["side"], L["tag_y"]
    d.rounded_rectangle((x0, y0, x0 + tw + 44, y0 + 56), radius=28, fill=NAVY + (225,))
    d.text((x0 + 22, y0 + 11), tag, font=f, fill=AMBER)

    if sc.get("label"):                            # e.g. "Minh họa AI" on generated b-roll (catalog rule)
        f = font("Medium", 26)
        lw = d.textlength(sc["label"], font=f)
        x1 = W - L["side"]
        d.rounded_rectangle((x1 - lw - 32, y0 + 6, x1, y0 + 50), radius=22, fill=(0, 0, 0, 150))
        d.text((x1 - lw - 16, y0 + 14), sc["label"], font=f, fill=MIST)

    if sc.get("callout") and src:                  # enlarge a region of the photo (e.g. the Timemark card)
        im = Image.open(src).convert("RGB")
        w, h = im.size
        c = sc["callout"]
        crop = im.crop((int(c[0] * w), int(c[1] * h), int(c[2] * w), int(c[3] * h)))
        cw = W - 2 * L["side"] - 40
        crop = crop.resize((cw, round(crop.height * cw / crop.width)), Image.LANCZOS)
        cy = int(H * 0.30)
        d.rounded_rectangle((L["side"] + 12, cy - 8, L["side"] + 28 + cw, cy + crop.height + 8), radius=18, fill=AMBER + (255,))
        ov.paste(crop, (L["side"] + 20, cy))

    lines = sc.get("caption", [])
    sizes = [64, 64]
    y = L["cap_bottom"] - sum(s + 18 for s in sizes[:len(lines)])
    for i, line in enumerate(lines):
        f = font("ExtraBold" if i == 0 else "Bold", sizes[i])
        while d.textlength(line, font=f) > W - 2 * L["side"]:
            f = font("ExtraBold" if i == 0 else "Bold", f.size - 2)
        lw = d.textlength(line, font=f)
        d.text(((W - lw) / 2, y), line, font=f, fill=WHITE if i == 0 else AMBER,
               stroke_width=2, stroke_fill=NAVY_DEEP + (255,))
        y += sizes[i] + 18
    ov.save(out)


def end_card(e, logo, W, H, out):
    L = layout(W, H)
    im = Image.new("RGB", (W, H), NAVY)
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(255 * y / H))
    im.paste(Image.new("RGB", (W, H), NAVY_DEEP), (0, 0), g.resize((W, H)))
    d = ImageDraw.Draw(im)
    top = 300 if H == 1920 else 70
    max_w = 640 if H == 1920 else 500
    max_h = 360 if H == 1920 else 280
    lg = ImageOps.contain(Image.open(logo).convert("RGBA"), (max_w, max_h), Image.LANCZOS)
    im.paste(lg, ((W - lg.width) // 2, top), lg)
    y = top + lg.height + 50

    def center(text, f, fill, gap):
        nonlocal y
        while d.textlength(text, font=f) > W - 2 * L["side"]:
            f = ImageFont.truetype(f.path, f.size - 2)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
        y += f.size + gap

    for line in e.get("headline", []):
        center(line, font("ExtraBold", 66), AMBER, 14)
    y += 18
    center(e["products"], font("Medium", 38), MIST, 30)
    if e.get("cta"):
        center(e["cta"], font("SemiBold", 40), WHITE, 22)
    pf = font("ExtraBold", 96)
    for phone in [e["phone"]] if isinstance(e["phone"], str) else e["phone"]:   # a list gives one pill each
        pw = d.textlength(phone, font=pf)
        d.rounded_rectangle(((W - pw) / 2 - 40, y - 8, (W + pw) / 2 + 40, y + 118), radius=60, fill=AMBER)
        d.text(((W - pw) / 2, y), phone, font=pf, fill=NAVY)
        y += 150
    center(e["address"], font("Regular", 32), MIST, 12)
    center(e["web"], font("SemiBold", 34), AMBER, 0)
    im.save(out)


# ---------- assembly ----------
ENC = ["-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p"]


def render_visual(v, dur, key, root, work, W, H, tag, fade_caption=True):
    """One photo or video shot with its overlay → silent clip of `dur` seconds."""
    frames = max(1, round(dur * FPS))
    out, ovp = work / f"v{key}.mp4", work / f"o{key}.png"
    src = root / v["photo"] if "photo" in v else None
    overlay(v, W, H, tag, ovp, src)
    fade = "fade=t=in:st=0.15:d=0.25:alpha=1," if fade_caption else ""
    if src:
        still = work / f"p{key}.jpg"
        prep_still(src, v, W, H, still)
        z = f"1+0.07*on/{frames}" if v.get("motion", "in") == "in" else f"1.07-0.07*on/{frames}"
        base = ["-i", still]
        b = f"[0:v]zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={W}x{H}:fps={FPS}[b]"
    else:
        base = ["-ss", str(v.get("start", 0)), "-t", f"{dur:.3f}", "-i", root / v["video"]]
        b = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
             f"fps={FPS},unsharp=5:5:0.6[b]")
    vf = f"{b};[1:v]format=rgba,{fade}null[o];[b][o]overlay=0:0:shortest=1[v]"
    run("ffmpeg", "-y", *base, "-loop", "1", "-t", f"{dur:.3f}", "-i", ovp, "-filter_complex", vf,
        "-map", "[v]", "-an", "-t", f"{dur:.3f}", *ENC, out)
    return out


def scene_clip(sc, i, root, work, W, H, tag, logo=None, tempo=1.0, hook="A"):
    audio = root / sc["audio"].format(hook=hook)   # per-version takes: "audio/{hook}/beat1.wav"
    dur = round(max(duration(audio) / tempo + PAD, sc.get("min", 0)), 2)
    clip = work / f"s{i}.mp4"
    afilter = f"atempo={tempo},apad=whole_dur={dur}"   # atempo speeds speech up without changing pitch

    if "shots" in sc:                               # several visuals under one VO line (e.g. AI clip ≤ 2.6s, then real photo)
        base = {k: v for k, v in sc.items() if k not in ("shots", "audio", "min")}
        fixed = sum(s.get("dur", 0) for s in sc["shots"])
        free = [s for s in sc["shots"] if "dur" not in s]
        parts = []
        for j, s in enumerate(sc["shots"]):
            d = s.get("dur", max(0.5, (dur - fixed) / max(1, len(free))))
            parts.append(render_visual({**base, **s}, d, f"{i}_{j}", root, work, W, H, tag, fade_caption=(j == 0)))
        lst = work / f"shots{i}.txt"
        lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
        video = work / f"v{i}.mp4"
        run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)
    elif "photo" in sc or "video" in sc:
        video = render_visual(sc, dur, str(i), root, work, W, H, tag)
    else:                                           # end card: rendered at 2x, slow 3% push-in
        card = work / "end.png"
        end_card(sc, logo, W, H, card)
        frames = round(dur * FPS)
        video = work / f"v{i}.mp4"
        run("ffmpeg", "-y", "-i", card, "-vf",
            f"scale={W*2}:{H*2}:flags=lanczos,zoompan=z='1+0.03*on/{frames}':x='iw/2-iw/zoom/2':"
            f"y='ih/2-ih/zoom/2':d={frames}:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.3",
            "-an", "-t", f"{dur:.3f}", *ENC, video)

    run("ffmpeg", "-y", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-af", afilter, "-t", f"{dur:.3f}", "-c:a", "aac", "-ar", "48000", "-ac", "2", clip)
    return clip, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--format", default="9x16", choices=FORMATS)
    ap.add_argument("--hook", default="A")
    ap.add_argument("--out")
    a = ap.parse_args()
    spec_path = Path(a.spec).resolve()
    spec, root = json.loads(spec_path.read_text(encoding="utf-8")), spec_path.parent
    W, H = FORMATS[a.format]
    work = root / "_work" / f"{a.format}-{a.hook}"
    work.mkdir(parents=True, exist_ok=True)

    scenes = ([spec["hooks"][a.hook]] if "hooks" in spec else []) + spec["scenes"] + [spec["end"]]
    clips, total = [], 0.0
    for i, sc in enumerate(scenes):
        c, d = scene_clip(sc, i, root, work, W, H, spec["brand_tag"], root / spec["logo"], spec.get("tempo", 1.0), a.hook)
        clips.append(c); total += d
        print(f"scene {i}: {d}s")

    lst = work / "list.txt"
    lst.write_text("".join(f"file '{c.resolve().as_posix()}'\n" for c in clips), encoding="utf-8")
    joined = work / "joined.mp4"
    run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined)
    out = root / (a.out or f"htp-ad-{a.format}-hook{a.hook}.mp4")
    # two-pass loudnorm: measure, then apply linearly so the result lands on -14 LUFS / -1.5 dBTP
    probe = subprocess.run(["ffmpeg", "-i", str(joined), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run("ffmpeg", "-y", "-i", joined, "-c:v", "copy", "-af", ln,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out)
    print(f"done: {out} ({duration(out):.1f}s)")


if __name__ == "__main__":
    main()

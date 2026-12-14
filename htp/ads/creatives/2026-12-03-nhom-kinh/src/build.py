"""HTP cửa nhôm kính Reel, 1080x1920, for the Facebook Page and Instagram: a day with nhôm kính, a copy of the cửa kéo reel's build (../../2026-11-27-cua-keo).

Format of Porsche Mission S on Instagram (DfltQ5rseQa): a label on the left of each shot, a verdict on the
right that pops on the spoken word, hard cuts about every 1.4 s, then a black end card.
Shots: Veo 3.1 Lite clips (clips/) animated in Google Flow from Nano Banana stills (img/); prompts in prompts/.
VO: one Gemini TTS take of the whole script (GEMINI_API_KEY in Enki/.env), cached as vo/take.wav; a new take is
requested only when the lines, voice, model or direction change. faster-whisper times each word of the take.
Usage: python -P build.py   ->  ../n1-nhom-kinh-mot-ngay-1080x1920.mp4
"""
import base64, difflib, functools, json, re, subprocess, sys, tempfile, urllib.error, urllib.request, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[4]  # Enki
OUT = SRC.parent / "n1-nhom-kinh-mot-ngay-1080x1920.mp4"
W, H, FPS, SR = 1080, 1920, 30, 48000
COND = str(ROOT / "htp/brand/dong-phuc/fonts/BarlowCondensed-Bold.ttf")
BVP = str(ROOT / "product/htp-crm/static/fonts/be-vietnam-pro-v12-latin_vietnamese-{}.woff2")
VOICE, MODEL = "Sulafat", "gemini-3.1-flash-tts-preview"  # picked in a bake-off of 7 Gemini takes, 26/11
STYLE = ("a warm, natural young woman from southern Vietnam (Saigon accent), like a premium TV commercial voice-over; "
         "confident and smooth, a little brisk; a short pause between lines")
TEMPO = 1.15  # speeds the take up on decode (rubberband keeps the pitch)
LEAD, TAIL, MIN_SHOT = 0.08, 0.15, 1.35  # VO starts LEAD s into a shot; the shot ends TAIL s after it

# source, label, verdict, VO line, first spoken word of the verdict, motion.
# clip: a Veo clip from start s, sped up by speed. push: a still, crop centre (fx, fy) and width fw as fractions, start -> end.
SHOTS = [
    # 0.5-2.5 s she opens the glass leaf, then walks in; cửa kính bản lề sàn is 10 or 12 ly cường lực (catalog)
    ("clips/1-sang-mo-tiem.mp4", "Sáng mở tiệm:", "KÍNH 12 LY", "Sáng mở tiệm, kính mười hai ly.", "kính",
     ("clip", 0.5, 1.2)),
    # he pours until ~4.5 s and sips from ~5.5 s; Maxpro is "cách âm, cách nhiệt" (catalog), so the caption names it
    ("clips/2-trua-nang.mp4", "Trưa nắng:", "BỚT NÓNG", "Trưa nắng, bớt nóng.", "bớt", ("clip", 4.6, 1.2)),
    ("clips/3-mat-duong.mp4", "Nhà mặt đường:", "BỚT ỒN", "Nhà mặt đường, bớt ồn.", "bớt", ("clip", 1.0, 1.0)),
    ("clips/4-toi-ve.mp4", "Tối về:", "ẤM CÚNG", "Tối về, ấm cúng.", "ấm", ("clip", 2.0, 1.2)),  # a feeling
    # still: a Veo clip of a slow push-in would look the same and cost 10 of the day's 50 credits
    ("img/5-lai-gan.jpg", "Lại gần:", "DÀY TỚI 2 LY", "Lại gần, dày tới hai ly.", "dày",
     ("push", (.5, .5, .96), (.6, .58, .72))),  # cửa đi 2.0ly, Nhôm Việt and Nhôm Nhập (catalog)
]
END1, END1_WORD = "Làm tại xưởng Bình Thủy.", "bình"
END2 = "Cửa nhôm kính Hưng Thành Phát."
LINES = [s[3] for s in SHOTS] + [END1, END2]


@functools.cache
def take():
    """The whole script in one Gemini TTS read, sped up by TEMPO: mono float32 at SR, and each word's (start s, end s)."""
    wav, meta = SRC / "vo" / "take.wav", SRC / "vo" / "take.json"
    key = {"lines": LINES, "voice": VOICE, "model": MODEL, "style": STYLE}
    if not (meta.exists() and key.items() <= json.loads(meta.read_text("utf-8")).items()):
        api = re.search(r'^GEMINI_API_KEY\s*=\s*"?([^"\s]+)', (ROOT / ".env").read_text("utf-8"), re.M)[1]
        body = {"contents": [{"parts": [{"text": f"Say in {STYLE}:\n" + "\n".join(LINES)}]}],  # no systemInstruction on TTS
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                     json.dumps(body).encode(), {"x-goog-api-key": api, "Content-Type": "application/json"})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=180).read())
        except urllib.error.HTTPError as e:  # 429: the free tier allows 10 takes per model per day
            raise SystemExit(f"Gemini TTS {e.code}: {e.read().decode()[:300]}")
        part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
        data = base64.b64decode(part["data"])
        wav.parent.mkdir(exist_ok=True)
        if part["mimeType"] == "audio/wav":
            wav.write_bytes(data)
        else:  # raw 16-bit PCM with the rate in the mime type
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1), w.setsampwidth(2), w.setframerate(int(re.search(r"rate=(\d+)", part["mimeType"])[1]))
                w.writeframes(data)
        meta.write_text(json.dumps({**key, "times": align(wav)}, ensure_ascii=False), "utf-8")
    times = json.loads(meta.read_text("utf-8"))["times"]
    assert None not in times, f"Whisper could not place every word of {wav}: {times}"
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-af", f"rubberband=tempo={TEMPO}", "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32), [(s / TEMPO, e / TEMPO) for s, e in times]


def align(wav):
    """Each script word's (start s, end s) in wav, from Whisper; None where it heard a different number of words."""
    from faster_whisper import WhisperModel  # only needed for a new take
    want = [w.strip(".,").lower() for w in " ".join(LINES).split()]
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        str(wav), language="vi", word_timestamps=True, initial_prompt=" ".join(LINES))
    heard = [w for s in segs for w in s.words]
    times = [None] * len(want)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(
            None, want, [w.word.strip(" .,").lower() for w in heard], autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):  # a misheard tone still times its word
            for k in range(a1 - a0):
                times[a0 + k] = (heard[b0 + k].start, heard[b0 + k].end)
    return times


def tts(i, text):
    """Line i cut from the take: mono float32 at SR trimmed to the speech, and its words as (offset s, duration s, word)."""
    assert text == LINES[i], (i, text)
    a, times = take()
    k, n = sum(len(line.split()) for line in LINES[:i]), len(text.split())
    gap = lambda j: (times[j - 1][1] + times[j][0]) / 2  # middle of the pause before word j
    lo, hi = gap(k) if k else 0, gap(k + n) if k + n < len(times) else len(a) / SR
    seg = a[int(lo * SR):int(hi * SR)]
    loud = np.flatnonzero(np.abs(seg) > 0.03 * np.abs(seg).max())  # cut to the sound: Whisper's word edges are loose
    s0 = max(loud[0] - int(0.05 * SR), 0)
    clip = seg[s0:loud[-1] + int(0.1 * SR)].copy()
    m = int(0.008 * SR)
    clip[:m] *= np.linspace(0, 1, m)
    clip[-m:] *= np.linspace(1, 0, m)
    t0 = lo + s0 / SR
    rms = np.sqrt(np.convolve(clip ** 2, np.ones(SR // 100) / (SR // 100), "same"))  # 10 ms windows
    quiet = rms < 0.05 * rms.max()
    words = []
    for (s, e), w in zip(times[k:k + n], text.split()):
        j0, j1 = int((s - t0) * SR), int((e - t0) * SR)
        if 0 <= j0 < len(quiet):  # Whisper often starts a word that follows a pause inside that pause
            q = np.flatnonzero(quiet[j0:(j0 + j1) // 2])
            if q.size:  # a pause in the first half of the word's span: the word starts after it
                j0 += int(q[-1]) + 1
            if j0 < len(quiet) and quiet[j0]:
                j0 += int(np.argmin(quiet[j0:max(j1, j0 + 1)]))
        words.append((j0 / SR, e - t0 - j0 / SR, w))
    return clip, words


def word_at(words, word):
    return next(o for o, _, w in words if w.lower().strip(".,") == word)


def hit(f0, tau, length, gain):
    """A soft kick: sine sliding down onto f0, plus a click so phone speakers hear it."""
    t = np.arange(int(length * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 1.5 * np.exp(-t / 0.025))) / SR
    s = np.sin(ph) * np.exp(-t / tau) + 0.35 * np.sin(2 * ph) * np.exp(-t / (tau / 2))
    s += np.random.default_rng(7).standard_normal(t.size) * np.exp(-t / 0.006) * 0.25
    s *= np.minimum(1, t / 0.002)
    return (gain * s / np.abs(s).max()).astype(np.float32)


def clip_frames(path, start, speed):
    """Frames of a clip from start s, sped up by speed, cover-cropped to W x H (Veo Lite is 720p, so sharpened)."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path), "-an", "-vf",
                          f"setpts=PTS/{speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                          f"crop={W}:{H},unsharp=5:5:0.6", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    try:
        while len(buf := p.stdout.read(W * H * 3)) == W * H * 3:
            yield Image.frombytes("RGB", (W, H), buf)
    finally:
        p.kill()


def box(im, fx, fy, fw):
    w = min(fw * im.width, im.height * 9 / 16)
    h = w * 16 / 9
    x0 = min(max(fx * im.width - w / 2, 0), im.width - w)
    y0 = min(max(fy * im.height - h / 2, 0), im.height - h)
    return (x0, y0, x0 + w, y0 + h)


def mask(s, f, xy, anchor):
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).text(xy, s, font=f, fill=255, anchor=anchor)
    l, t, r, b = m.getbbox()
    l, t, r, b = max(l - 24, 0), max(t - 24, 0), min(r + 24, W), min(b + 24, H)
    return m.crop((l, t, r, b)), (l, t)


def white(m, a=1.0):
    out = Image.new("RGBA", m.size, (255, 255, 255, 0))
    out.putalpha(m.point(lambda v: int(v * a)))
    return out


def text(s, f, xy, anchor, a=1.0, shadow=0.6):
    """White text with a soft drop shadow: (RGBA layer, top-left on the frame)."""
    m, pos = mask(s, f, xy, anchor)
    sh = Image.new("L", m.size)
    sh.paste(m, (0, 3))
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * shadow)))
    return Image.alpha_composite(out, white(m, a)), pos


def faded(layer, a):
    if a >= 1:
        return layer
    out = layer.copy()
    out.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    return out


def blur_in(m, a, r_max):
    return white(m.filter(ImageFilter.GaussianBlur(r_max * (1 - a))) if a < 1 else m, a)


def ramp(t, start, length):
    a = min(max((t - start) / length, 0), 1)
    return 1 - (1 - a) ** 3  # ease out


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console is cp1252
    f_label, f_verdict = ImageFont.truetype(COND, 58), ImageFont.truetype(COND, 68)
    # every scene is AI-made, so it keeps the illustration label (decisions/log.md, 2026-11-26)
    # under the label, not at y 1590: Reels draws the account name and caption over the bottom ~22% (look.py --safe reels)
    tag = text("Ảnh minh họa", ImageFont.truetype(BVP.format(500), 24), (64, 452), "ls", a=0.85, shadow=1.0)
    grad = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
    g = (np.clip(1 - (np.arange(760) - 200) / 560, 0, 1) * 0.55 * 255).astype(np.uint8)
    grad.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1)))
    sharpen = ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2)

    segs, vo, hits, t = [], [], [], 0.0
    for i, (src, label, verdict, line, word, motion) in enumerate(SHOTS):
        a, words = tts(i, line)
        dur = max(MIN_SHOT, LEAD + len(a) / SR + TAIL) + (0.4 if i == len(SHOTS) - 1 else 0)
        dur = round(dur * FPS) / FPS
        pop = LEAD + word_at(words, word) - 0.04
        assert LEAD + len(a) / SR <= dur and 0 < pop < dur, (line, dur, pop)
        segs.append(dict(kind="shot", t=t, dur=dur, pop=pop, src=SRC / src, motion=motion, last=i == len(SHOTS) - 1,
                         im=Image.open(SRC / src).convert("RGB") if motion[0] == "push" else None,
                         label=text(label, f_label, (64, 400), "ls", a=0.92),
                         verdict=text(verdict, f_verdict, (1016, 400), "rs")))
        vo.append((t + LEAD, a))
        hits.append((t + pop, hit(58, 0.28, 1.0, 0.28)))
        print(f"{t:6.2f}  {dur:4.2f}s  pop +{pop:4.2f}  {label} {verdict}")
        t += dur

    a, words = tts(len(SHOTS), END1)
    dur = round((LEAD + len(a) / SR + 0.35) * FPS) / FPS
    pop = LEAD + word_at(words, END1_WORD) - 0.04
    segs.append(dict(kind="end1", t=t, dur=dur, pop=pop,
                     lead=text("Làm tại xưởng", ImageFont.truetype(BVP.format(500), 50), (540, 880), "ms", a=0.85),
                     big=mask("BÌNH THỦY", ImageFont.truetype(COND, 176), (540, 1075), "ms")))
    vo.append((t + LEAD, a))
    hits.append((t + pop, hit(44, 0.7, 2.0, 0.5)))
    print(f"{t:6.2f}  {dur:4.2f}s  pop +{pop:4.2f}  Làm tại xưởng BÌNH THỦY")
    t += dur

    a, _ = tts(len(SHOTS) + 1, END2)
    dur = round((LEAD + len(a) / SR + 1.6) * FPS) / FPS
    logo = Image.open(SRC / "assets" / "logo-white.png").getchannel("A")
    logo = logo.resize((460, round(460 * logo.height / logo.width)), Image.LANCZOS)
    bvp5, bvp6 = ImageFont.truetype(BVP.format(500), 34), ImageFont.truetype(BVP.format(600), 42)  # 46 overran the safe zone
    lines = [text("Nhôm Việt, Nhôm Nhập, Maxpro", bvp6, (540, 905), "ms"),
             text("Làm và lắp tại Cần Thơ từ 2005", bvp5, (540, 965), "ms", a=0.72),
             text("0963 021 639", ImageFont.truetype(COND, 104), (540, 1135), "ms"),
             text("235-237 Võ Văn Kiệt, Bình Thủy", bvp5, (540, 1200), "ms", a=0.72)]
    segs.append(dict(kind="end2", t=t, dur=dur, logo=logo, lines=lines))
    vo.append((t + LEAD, a))
    hits.append((t, hit(50, 0.5, 1.5, 0.2)))
    print(f"{t:6.2f}  {dur:4.2f}s  logo + phone")
    total = t + dur

    n = round(total * FPS)
    mix = np.zeros(round(total * SR) + SR, np.float32)
    for start, clip in vo + hits:
        k = int(start * SR)
        mix[k:k + len(clip)] += clip[:len(mix) - k]
    mix = mix[:round(total * SR)]
    wav = Path(tempfile.gettempdir()) / "nhom-kinh-reel-audio.f32"
    wav.write_bytes(mix.tobytes())

    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(wav), "-map", "0:v", "-map", "1:a",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
         "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-shortest", str(OUT)], stdin=subprocess.PIPE)
    black = Image.new("RGB", (W, H))
    written = 0
    for s in segs:
        for k in range(round(s["dur"] * FPS)):
            t = k / FPS
            if s["kind"] == "shot":
                kind, p0, p1 = s["motion"]
                if kind == "clip":
                    if k == 0:
                        frames = clip_frames(s["src"], p0, p1)
                    fr = next(frames, None)
                    assert fr is not None, f"{s['src']} ran out of frames: start it earlier or slow it down"
                else:
                    u = t / s["dur"]
                    if s["last"]:
                        u = u * u * (3 - 2 * u)  # ease the long push-in
                    b = box(s["im"], *(a0 + (a1 - a0) * u for a0, a1 in zip(p0, p1)))
                    fr = s["im"].resize((W, H), Image.LANCZOS, box=b)
                    if W / (b[2] - b[0]) > 1.25:
                        fr = fr.filter(sharpen)
                fr.paste(grad, (0, 0), grad)
                for layer, pos in (tag, s["label"]):
                    fr.paste(layer, pos, layer)
                a = ramp(t, s["pop"], 0.16)
                if a > 0:
                    layer, (x, y) = s["verdict"]
                    layer = faded(layer, a)
                    fr.paste(layer, (x, y + round(14 * (1 - a))), layer)
            elif s["kind"] == "end1":
                fr = black.copy()
                layer, pos = s["lead"]
                layer = faded(layer, ramp(t, 0, 0.2))
                fr.paste(layer, pos, layer)
                a = ramp(t, s["pop"], 0.35)
                if a > 0:
                    m, pos = s["big"]
                    layer = blur_in(m, a, 14)
                    fr.paste(layer, pos, layer)
            else:
                fr = black.copy()
                a = ramp(t, 0, 0.6)
                if a > 0:
                    layer = blur_in(s["logo"], a, 16)
                    fr.paste(layer, ((W - layer.width) // 2, 690 - layer.height // 2), layer)
                for j, (layer, pos) in enumerate(s["lines"]):
                    a = ramp(t, 0.35 + 0.12 * j, 0.25)
                    if a > 0:
                        layer = faded(layer, a)
                        fr.paste(layer, pos, layer)
                if t >= 0.45:
                    ImageDraw.Draw(fr).rectangle((470, 1008, 610, 1010), fill=(201, 164, 92))
            enc.stdin.write(fr.tobytes())
            written += 1
    enc.stdin.close()
    assert enc.wait() == 0, "ffmpeg failed"
    wav.unlink()
    assert written == n, (written, n)
    print(f"total {total:.2f}s, {written} frames -> {OUT}")


if __name__ == "__main__":
    main()

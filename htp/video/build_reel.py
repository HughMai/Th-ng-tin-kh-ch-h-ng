"""Build a 9:16 Vietnamese reel from real HTP job photos.

Usage: python htp/video/build_reel.py htp/video/2026-11-06-o-mon/reel.json
The JSON lists scenes (photo + voiceover + caption) and an end card.
Voiceover: edge-tts (Microsoft neural vi-VN voice). Output: <folder>/reel.mp4
"""
import asyncio, hashlib, json, subprocess, sys
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

W, H, BAND = 1080, 1920, 480          # top band holds captions; photo fills 1080x1440 below
BLACK, GOLD, CREAM = (14, 14, 14), (201, 162, 74), (243, 235, 217)
FONT_B = "C:/Windows/Fonts/arialbd.ttf"
FONT_R = "C:/Windows/Fonts/arial.ttf"
FPS = 30


def run(*args):
    subprocess.run(args, check=True, capture_output=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def centered(draw, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text(((W - w) / 2, y), text, font=font, fill=fill)


def caption_band(lines, tag, out):
    img = Image.new("RGB", (W, BAND), BLACK)
    d = ImageDraw.Draw(img)
    centered(d, 250, tag, ImageFont.truetype(FONT_B, 30), GOLD)   # below Reels top UI (~240px)
    f = ImageFont.truetype(FONT_B, 54)
    for i, line in enumerate(lines):
        centered(d, 305 + i * 70, line, f, CREAM)
    d.line([(W / 2 - 60, BAND - 6), (W / 2 + 60, BAND - 6)], fill=GOLD, width=3)
    img.save(out)


def end_card(card, logo, out):
    img = Image.new("RGB", (W, H), BLACK)
    lg = Image.open(logo).convert("RGBA").resize((560, 560))
    img.paste(lg, ((W - 560) // 2, 330), lg)
    d = ImageDraw.Draw(img)
    centered(d, 960, card["products"], ImageFont.truetype(FONT_R, 44), CREAM)
    centered(d, 1060, card["phone"], ImageFont.truetype(FONT_B, 104), GOLD)
    centered(d, 1210, card["address"], ImageFont.truetype(FONT_R, 38), CREAM)
    centered(d, 1270, card["web"], ImageFont.truetype(FONT_B, 42), GOLD)
    img.save(out)


async def tts(text, voice, rate, out):
    for attempt in range(4):                                  # edge-tts drops requests intermittently
        try:
            return await edge_tts.Communicate(text, voice, rate=rate).save(str(out))
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == 3:
                raise
            await asyncio.sleep(2)


def main(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    root, work = spec_path.parent, spec_path.parent / "_work"
    work.mkdir(exist_ok=True)
    clips = []

    for i, sc in enumerate(spec["scenes"] + [spec["end"]]):
        key = hashlib.sha1(f'{spec["voice"]}|{spec.get("rate")}|{sc["voiceover"]}'.encode()).hexdigest()[:10]
        voice = work / f"v{i}_{key}.mp3"                      # cached: only re-request changed lines
        if not voice.exists() or voice.stat().st_size < 1000:
            asyncio.run(tts(sc["voiceover"], spec["voice"], spec.get("rate", "+0%"), voice))
        dur = round(duration(voice) + 0.5, 2)               # 0.5s breath after each line
        clip = work / f"c{i}.mp4"
        audio = ["-i", str(voice), "-af", f"apad=whole_dur={dur}"]

        if "photos" in sc:                                    # several shots per line, cut every ~2.5s
            band = work / f"b{i}.png"
            caption_band(sc["caption"], spec["tag"], band)
            n = len(sc["photos"])
            frames = int(dur * FPS / n) + 1
            inputs, chains = [], []
            for j, photo in enumerate(sc["photos"]):
                inputs += ["-i", str(root / photo)]       # single frame: zoompan emits d frames per input frame
                z = f"1+0.06*on/{frames}" if (i + j) % 2 == 0 else f"1.06-0.06*on/{frames}"  # alternate in/out
                chains.append(f"[{j + 1}:v]scale=2160:2880,zoompan=z='{z}':x='iw/2-iw/zoom/2':"
                              f"y='ih/2-ih/zoom/2':d={frames}:s=1080x1440:fps={FPS}[p{j}]")
            vf = (";".join(chains) + ";" + "".join(f"[p{j}]" for j in range(n)) +
                  f"concat=n={n}:v=1:a=0[p];[0:v][p]vstack,format=yuv420p[v]")
            run("ffmpeg", "-y", "-loop", "1", "-t", str(dur), "-i", str(band), *inputs, *audio,
                "-filter_complex", vf, "-map", "[v]", "-map", f"{n + 1}:a", "-t", str(dur),
                "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-ar", "48000", str(clip))
        else:
            card = work / "end.png"
            end_card(sc, root / spec["logo"], card)
            run("ffmpeg", "-y", "-loop", "1", "-t", str(dur), "-i", str(card), *audio,
                "-map", "0:v", "-map", "1:a", "-t", str(dur), "-r", str(FPS), "-vf", "format=yuv420p",
                "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-ar", "48000", str(clip))
        clips.append(clip)
        print(f"scene {i}: {dur}s")

    lst = work / "list.txt"
    lst.write_text("".join(f"file '{c.resolve().as_posix()}'\n" for c in clips), encoding="utf-8")
    out = root / "reel.mp4"
    run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
        "-movflags", "+faststart", str(out))
    print(f"done: {out} ({duration(out):.1f}s)")


if __name__ == "__main__":
    main(sys.argv[1])

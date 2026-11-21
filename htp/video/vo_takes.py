"""Record each ad version's voiceover as ONE continuous Gemini-TTS take, then split it into per-scene clips.

Usage: python htp/video/vo_takes.py <audio_dir> <take>=<seg1,seg2,...> [<take>=...]
  e.g. python htp/video/vo_takes.py htp/video/2026-11-06-ad/audio A=hookA,beat1,beat2,beat3,beat4,beat5,beat6,end
Texts come from <audio_dir>/txt/<seg>.txt. Output: <audio_dir>/<take>/<name>.wav where name is the segment
with any hook letter stripped (hookA -> hook, end_short -> end).
One take = one voice performance, so timbre/pace stay consistent across scenes (separate calls drift).
Free tier: 10 requests/day/model — on a daily-quota 429 it waits 10 min and retries (up to ~6 h).
"""
import base64, json, re, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

MODEL, VOICE = "gemini-3.8-flash-tts", "Charon"
ENV = Path(__file__).resolve().parents[2] / ".env"
STYLE = ("# AUDIO PROFILE: a warm, plain-spoken, trustworthy man around 40 who owns a family door workshop in Cần Thơ.\n"
         "### DIRECTOR'S NOTES\n"
         "Accent: natural Southern Vietnamese, Mekong Delta (miền Tây).\n"
         "Style: talking to neighbours; relaxed conversational pace; not a radio announcer; not salesy. "
         "Leave a clear short pause between paragraphs.\n"
         "Speak ONLY the Vietnamese transcript below. Never read these notes aloud.\n"
         "#### TRANSCRIPT")


def key():
    return [l.split("=", 1)[1].strip() for l in open(ENV, encoding="utf-8-sig") if l.startswith("GEMINI_API_KEY=")][0]


def tts(text):
    body = {"contents": [{"parts": [{"text": f"{STYLE}\n{text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key()}"
    for attempt in range(40):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(req, timeout=180))
            return base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "ignore")
            if e.code in (429, 500, 503):
                wait = 600 if "PerDay" in msg else 30
                print(f"  {e.code} — waiting {wait}s (attempt {attempt + 1})", flush=True)
                time.sleep(wait)
                continue
            raise SystemExit(f"HTTP {e.code}: {msg[:300]}")
    raise SystemExit("gave up waiting for quota")


def syllables(t):
    return len(re.sub(r"[^\w\s]", " ", t).split())


def silences(path):
    err = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def split_take(wav, texts, total):
    """Pick one pause per boundary: the silence nearest the boundary predicted by syllable share."""
    sil = [(s, e) for s, e in silences(wav) if s > 0.3 and e < total - 0.2]
    syl = [syllables(t) for t in texts]
    cuts, prev = [], 0.0
    for k in range(1, len(texts)):
        target = total * sum(syl[:k]) / sum(syl)
        cand = [(abs((s + e) / 2 - target) - 0.15 * (e - s), s, e) for s, e in sil if s > prev + 0.6]
        if not cand:
            raise SystemExit(f"no pause found near {target:.1f}s for boundary {k}")
        _, s, e = min(cand)
        cuts.append((s, e))
        prev = e
    return cuts


def main():
    audio = Path(sys.argv[1])
    for spec in sys.argv[2:]:
        take, segs = spec.split("=", 1)
        segs = segs.split(",")
        texts = [(audio / "txt" / f"{s}.txt").read_text(encoding="utf-8").strip() for s in segs]
        out = audio / take
        out.mkdir(parents=True, exist_ok=True)
        wav = out / "_take.wav"
        if not wav.exists():
            print(f"[{take}] recording {len(segs)} segments as one take…", flush=True)
            pcm = tts("\n\n".join(texts))
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            time.sleep(8)
        with wave.open(str(wav)) as w:
            total = w.getnframes() / w.getframerate()
        cuts = split_take(wav, texts, total)
        bounds = [0.0] + [(s + e) / 2 for s, e in cuts] + [total]
        for i, s in enumerate(segs):
            name = re.sub(r"hook[A-C]$", "hook", s).replace("end_short", "end")
            a, b = bounds[i], bounds[i + 1]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                                   "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse",
                            str(out / f"{name}.wav")], check=True)
            exp = syllables(texts[i]) / 4.3
            print(f"  {take}/{name:6} {b - a:5.2f}s (≈{exp:.1f}s by syllables)", flush=True)
        print(f"[{take}] total {total:.1f}s", flush=True)


if __name__ == "__main__":
    main()

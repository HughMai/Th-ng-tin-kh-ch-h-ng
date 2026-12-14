"""Voice for the 4-cánh reel: one Gemini TTS take of the script (GEMINI_API_KEY in Enki/.env), cached in vo/.

Writes vo/take.wav (raw take), and after ffmpeg-skill's audio.py has sped it up to vo/vo.wav, the caption cues
vo/cues.txt (one line per script line, timed by faster-whisper on vo.wav) for caption.py / render.py.
Usage: python -P vo.py take    -> vo/take.wav (skipped while vo/take.json matches the lines)
       python -P vo.py cues    -> vo/cues.txt + vo/cues.json, from vo/vo.wav
"""
import base64, difflib, json, re, sys, urllib.error, urllib.request, wave
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[4]  # Enki
VOICE, MODEL = "Sulafat", "gemini-3.1-flash-tts-preview"  # same voice as the 03/12 nhôm kính reel
STYLE = ("a warm, natural young woman from southern Vietnam (Saigon accent), talking plainly to a neighbour; "
         "confident, a little brisk; a short pause between lines")
# (spoken, shown): numbers spelled out for the voice, digits on screen (ig-reel: numbers over adjectives);
# | is caption.py's line break, so no caption line reaches the right 230 px the Reels buttons cover
LINES = [
    ("Mở thử bốn cánh, rồi mới trả tiền.", "Mở thử 4 cánh | rồi mới trả tiền."),
    ("Cọc ba mươi phần trăm thôi.", "Cọc 30% thôi."),
    ("Nhôm cửa đi dày tới hai ly.", "Nhôm cửa đi dày tới 2 ly."),
    ("Anh chị ký nghiệm thu xong, mới trả phần còn lại.", "Anh chị ký nghiệm thu xong | mới trả phần còn lại."),
    ("Nhắn bốn cánh, ba mươi phút có giá.", "Nhắn “4 cánh”, | 30 phút có giá."),
]
SPOKEN = [s for s, _ in LINES]


def take():
    wav, meta = SRC / "vo" / "take.wav", SRC / "vo" / "take.json"
    key = {"lines": SPOKEN, "voice": VOICE, "model": MODEL, "style": STYLE}
    if meta.exists() and json.loads(meta.read_text("utf-8")) == key:
        return print(f"cached {wav}")
    api = re.search(r'^GEMINI_API_KEY\s*=\s*"?([^"\s]+)', (ROOT / ".env").read_text("utf-8"), re.M)[1]
    body = {"contents": [{"parts": [{"text": f"Say in {STYLE}:\n" + "\n".join(SPOKEN)}]}],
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
    meta.write_text(json.dumps(key, ensure_ascii=False), "utf-8")
    print(f"wrote {wav}")


def words(text):
    return [w.strip(".,“”\"").lower() for w in text.split()]


def cues():
    """Each script line's (start, end) in vo/vo.wav from Whisper word times; the shown text goes in the cue."""
    from faster_whisper import WhisperModel
    wav = SRC / "vo" / "vo.wav"
    want = [w for s in SPOKEN for w in words(s)]
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        str(wav), language="vi", word_timestamps=True, initial_prompt=" ".join(SPOKEN))
    heard = [w for s in segs for w in s.words]
    times = [None] * len(want)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(
            None, want, [w.word.strip(" .,").lower() for w in heard], autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):  # a misheard tone still times its word
            for k in range(a1 - a0):
                times[a0 + k] = (heard[b0 + k].start, heard[b0 + k].end)
    assert None not in times, f"Whisper could not place every word: {list(zip(want, times))}"
    out, k = [], 0
    for spoken, shown in LINES:
        n = len(words(spoken))
        out.append({"start": round(times[k][0], 2), "end": round(times[k + n - 1][1], 2), "text": shown, "spoken": spoken})
        k += n
    (SRC / "vo" / "cues.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")
    fmt = lambda t: f"{int(t // 60)}:{t % 60:06.3f}"
    # each cue runs until the next line starts, so a caption never blinks off between lines
    lines = [f"{fmt(c['start'])}-{fmt(out[i + 1]['start'] if i + 1 < len(out) else c['end'] + 0.4)} {c['text']}"
             for i, c in enumerate(out)]
    (SRC / "vo" / "cues.txt").write_text("\n".join(lines) + "\n", "utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"take": take, "cues": cues}[sys.argv[1]]()

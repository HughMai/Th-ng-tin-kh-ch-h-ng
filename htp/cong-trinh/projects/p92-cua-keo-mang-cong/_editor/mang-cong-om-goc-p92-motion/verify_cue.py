"""Pre-render: refuse missing or substituted cue rather than silently falling back."""
import hashlib
import sys
import wave
from pathlib import Path

SHA256 = "1ddd14b42c77c5d16f4c63a5dd8d00b1f11b4bb5b8f7c42176f4adfbb89e706f"
DEFAULT = Path(__file__).resolve().parent / "assets" / "mang-cong-125.wav"

def verify(path):
    if not path.is_file():
        raise SystemExit("STOP: cue missing: " + str(path))
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("STOP: unexpected music SHA256: " + str(path))
    with wave.open(str(path), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) != (2, 2, 48000, 553600):
            raise SystemExit("STOP: unexpected PCM format or duration")
    print("Verified p92 licensed cue: " + SHA256)

if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT)

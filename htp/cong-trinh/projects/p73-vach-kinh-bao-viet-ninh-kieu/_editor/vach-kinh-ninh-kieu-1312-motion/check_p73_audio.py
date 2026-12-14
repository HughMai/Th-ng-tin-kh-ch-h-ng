"""Validate the approved P73 cue. Call before rendering and stop if exit code is nonzero."""
import argparse,hashlib,wave,sys
from pathlib import Path
args=argparse.ArgumentParser()
args.add_argument('cue',type=Path,help='Path to approved 11.700-second P73 WAV')
p=args.parse_args().cue
try:
    if not p.is_file(): raise ValueError("missing cue; abort render")
    sha=hashlib.sha256(p.read_bytes()).hexdigest()
    if sha != "2204434d397f91a6d838462602d0d814271da04c25c0bdfef04e0241fce8b16c": raise ValueError("wrong cue or changed master; abort render")
    with wave.open(str(p),'rb') as w:
        if (w.getframerate(),w.getnframes(),w.getnchannels(),w.getsampwidth()) != (48000,561600,2,2): raise ValueError("format mismatch; abort render")
except (OSError,ValueError,wave.Error,EOFError) as e:
    print("AUDIO FAIL:",e,file=sys.stderr)
    sys.exit(2)
print("AUDIO OK: House 02 / Lily J, 123 bpm; 11.700 s; 48 kHz stereo; SHA256",sha)

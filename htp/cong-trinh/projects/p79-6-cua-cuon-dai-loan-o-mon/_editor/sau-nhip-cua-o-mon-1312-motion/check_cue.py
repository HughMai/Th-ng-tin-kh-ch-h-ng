from pathlib import Path
from hashlib import sha256
from sys import argv
import wave
EXPECTED = '577ebca9c01f1e925a9505622ec6506a3bb4c1271a82878353fe9506b70f2acf'
if len(argv) != 2:
    raise SystemExit('STOP: specify exactly one piano master file, no default sound allowed.')
p = Path(argv[1])
if not p.is_file():
    raise SystemExit('STOP: missing piano master. No render or fallback.')
if sha256(p.read_bytes()).hexdigest() != EXPECTED:
    raise SystemExit('STOP: wrong piano master. No render or fallback.')
with wave.open(str(p), 'rb') as w:
    if (w.getframerate(), w.getnchannels(), w.getnframes(), w.getsampwidth()) != (48000, 2, 633600, 2):
        raise SystemExit('STOP: piano master format mismatch.')
print('READY', EXPECTED, p)


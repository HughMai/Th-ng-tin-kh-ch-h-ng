"""Check the delivered music file and stop on any mismatch before rendering."""
import hashlib,sys,wave
from pathlib import Path
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent / 'assets' / 'ca-toi.wav'
if not p.is_file():
    raise SystemExit('STOP: missing soundtrack '+str(p))
expected='439721e6c230ead991ad7dbf17a8200ba7a89b437093974ac50497717d4ed8e7'
if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
    raise SystemExit('STOP: wrong soundtrack '+str(p))
with wave.open(str(p),'rb') as w:
    if (w.getframerate(),w.getnframes(),w.getnchannels(),w.getsampwidth()) != (48000,595200,2,2):
        raise SystemExit('STOP: wrong duration or sample format')
print('Verified 12.40 seconds, 48 kHz stereo PCM, exact music edit '+expected)

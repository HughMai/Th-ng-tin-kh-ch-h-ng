"""Strict p107 soundtrack preflight. Usage: python cue_guard.py path/to/music.wav"""
from pathlib import Path
import hashlib,sys,wave
def reject(why):
    print('STOP p107: '+why,file=sys.stderr)
    raise SystemExit(2)
if len(sys.argv)!=2: reject('expected exactly one explicit path to the p107 music WAV')
p=Path(sys.argv[1])
if not p.is_file(): reject('no mastered music file: '+str(p))
if hashlib.sha256(p.read_bytes()).hexdigest()!='bbdd2a58342915080c1d312239be039ceb49549b7b870d1e1323d4cf5b222d86': reject("wrong cue or modified audio; no fallback allowed")
with wave.open(str(p),'rb') as w:
    if (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())!=(2,2,48000,552000): reject('wrong audio parameters')
print('CUE PASS: p107 Cat Walk / 135 BPM / stereo 48 kHz / 11.500 s / exact SHA256')

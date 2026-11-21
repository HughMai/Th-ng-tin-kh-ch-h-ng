#!/usr/bin/env python3
"""Content-machine ingest: inbox/ -> library/ with dedupe + manifest.

Run from anywhere:  python htp/content-machine/ingest.py
- Hashes every photo/video in inbox/ (recursive), skips exact duplicates
  (moved to inbox/_duplicates/, never deleted).
- New media gets a stable id (m0001...), moves to library/, and a manifest
  row with dimensions/duration from ffprobe.
- ASCII-only output (Windows console safe).
"""
import hashlib
import json
import shutil
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INBOX = ROOT / "inbox"
LIB = ROOT / "library"
DUPES = INBOX / "_duplicates"
MANIFEST = ROOT / "manifest.json"
PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".m4v", ".webm", ".3gp"}


def sha1_of(path):
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    """(width, height, duration_s) via ffprobe; zeros if it fails."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_streams", "-show_format", str(path)],
            capture_output=True, text=True, timeout=30,
        ).stdout
        data = json.loads(out or "{}")
        vs = next((s for s in data.get("streams", [])
                   if s.get("codec_type") == "video"), {})
        dur = float(data.get("format", {}).get("duration") or 0)
        return vs.get("width") or 0, vs.get("height") or 0, round(dur, 1)
    except Exception:
        return 0, 0, 0


def main():
    LIB.mkdir(exist_ok=True)
    INBOX.mkdir(exist_ok=True)
    manifest = (json.loads(MANIFEST.read_text(encoding="utf-8"))
                if MANIFEST.exists() else {"media": []})
    rows = manifest["media"]
    known = {m["sha1"] for m in rows}
    next_num = max((int(m["id"][1:]) for m in rows), default=0) + 1

    files = sorted(p for p in INBOX.rglob("*")
                   if p.is_file() and DUPES not in p.parents
                   and p.suffix.lower() in PHOTO_EXTS | VIDEO_EXTS)
    added = dupes = 0
    for p in files:
        sha = sha1_of(p)
        if sha in known:
            DUPES.mkdir(exist_ok=True)
            shutil.move(str(p), DUPES / (sha[:8] + "_" + p.name))
            dupes += 1
            continue
        kind = "video" if p.suffix.lower() in VIDEO_EXTS else "photo"
        w, h, dur = probe(p)
        mid = "m%04d" % next_num
        dest = LIB / (mid + p.suffix.lower())
        src_name = p.name
        shutil.move(str(p), dest)
        rows.append({
            "id": mid, "file": "library/" + dest.name, "src": src_name,
            "sha1": sha, "kind": kind, "w": w, "h": h, "dur": dur,
            "added": date.today().isoformat(),
            "category": None, "note": "", "used_in": [],
        })
        known.add(sha)
        next_num += 1
        added += 1

    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    photos = sum(1 for m in rows if m["kind"] == "photo")
    videos = sum(1 for m in rows if m["kind"] == "video")
    untagged = sum(1 for m in rows if not m["category"])
    print("ingest: +%d new, %d duplicates skipped" % (added, dupes))
    print("library: %d photos, %d videos (%d untagged)" % (photos, videos, untagged))


if __name__ == "__main__":
    main()

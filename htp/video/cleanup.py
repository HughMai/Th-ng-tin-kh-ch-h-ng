"""Prepare job media, receive removal edits, and select the shots that passed visual inspection."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


VIDEO = {".mp4", ".mov", ".m4v", ".3gp", ".webm", ".mkv", ".avi", ".wmv"}
ROLES = ("before", "after", "operation", "detail", "wide", "crew", "context")
TOOLS = ("flow-nano-banana", "gemini", "flow-veo", "flow-omni", "flow-agent")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_json(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        tmp = Path(f.name)
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inside(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Outside {root}: {name}")
    return path


def probe(path):
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ])
    info = json.loads(data)
    streams = info["streams"]
    image = next((s for s in streams if s["codec_type"] == "video"), None)
    if not image:
        raise ValueError(f"No picture in {path}")
    w, h = image["width"], image["height"]
    if any(s.get("rotation", 0) % 180 for s in image.get("side_data_list", [])):
        w, h = h, w
    seconds = float(image.get("duration") or info["format"].get("duration", 0))
    audio = next((s["codec_name"] for s in streams if s["codec_type"] == "audio"), None)
    return w / h, seconds, audio


def prepare(original, role, fixed=None, remove="", nano=False):
    original = original.resolve(strict=True)
    job = original.parent
    if "_editor" in original.parts:
        raise ValueError("Start from the original in the job folder. Pass its edited copy with --fixed.")
    src = inside(job / "_editor", fixed.resolve()) if fixed else original
    video = original.suffix.lower() in VIDEO
    if video != (src.suffix.lower() in VIDEO) or (role == "operation" and not video):
        raise ValueError("Expected a matching media type and a real clip for an operation shot.")
    if nano and (video or not remove.strip()):
        raise ValueError("--nano requires a still and --remove with the objects to erase.")
    if video and fixed:
        raise ValueError("Use a real clip as input. Sound and timing come from this file.")
    if role == "operation" and not probe(src)[2]:
        raise ValueError("The operation take needs its recorded sound.")
    base = job / "_editor" / "cleanup"
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=role + "-", dir=base))
    take = {"original": original.name, "originalSha256": sha256(original), "role": role,
            "input": src.relative_to(job).as_posix(), "inputSha256": sha256(src),
            "remove": remove.strip(), "tool": "local"}
    save_json(folder / "shot.json", take)
    if not take["remove"]:
        return folder
    prompt = (
        f"Edit the supplied {'clip throughout its full duration' if video else 'photograph'}. "
        f"Remove only {take['remove']}. Fill the affected background from adjacent real surfaces. "
        "Keep camera, framing, geometry, door, track, slats, motor, glass, reflections, lettering, "
        "damage, rust, colours, lighting and existing privacy masks intact. Preserve the before state. "
        "Do not redesign, repair or stage the installation, invent hidden hardware, or add text."
    )
    if video:
        prompt += " Keep all original motion, frame timing and duration. No retiming, flicker or invented movement."
    request = folder / "prompt.txt"
    request.write_text(prompt, encoding="utf-8")
    if nano:
        driver = Path(__file__).resolve().parents[2] / "tools" / "gemini_img.py"
        output = folder / "download.png"
        subprocess.run([sys.executable, str(driver), "gen", str(request), str(output), "--attach", str(src)],
                       check=True)
        receive(folder, output, "gemini")
    return folder


def receive(folder, download, tool):
    """Keep the edited picture and the camera soundtrack. Reject a reframe or a retimed clip."""
    folder = folder.resolve()
    job = folder.parents[2]
    take = read_json(folder / "shot.json")
    src = inside(job, take["input"])
    if not take["remove"] or take.get("result") or sha256(src) != take["inputSha256"]:
        raise ValueError("This shot is not awaiting a removal edit, or its input changed. Prepare a fresh copy.")
    video = src.suffix.lower() in VIDEO
    if video != (download.suffix.lower() in VIDEO) or video != tool.startswith(("flow-veo", "flow-omni", "flow-agent")):
        raise ValueError("Choose the tool and file type used for this shot.")
    ratio, seconds, audio = probe(src)
    edited_ratio, edited_seconds, _ = probe(download)
    if abs(edited_ratio / ratio - 1) > 0.01:
        raise ValueError("Framing changed. Check orientation and export at the original aspect ratio.")
    if sha256(download) == take["inputSha256"]:
        raise ValueError("Removal returned the unchanged input.")
    if video:
        if not seconds or abs(edited_seconds - seconds) > 0.05:
            raise ValueError("Duration changed. Use another take or a matching full-length edit.")
        target = folder / "clean.mp4"
        with tempfile.TemporaryDirectory(dir=folder) as workspace:
            tmp = Path(workspace) / "clean.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(download), "-i", str(src),
                            "-map", "0:v:0", "-map", "1:a:0?", "-map_metadata", "-1", "-c:v", "copy",
                            "-c:a", "copy" if audio == "aac" else "aac", str(tmp)], check=True)
            tmp.replace(target)
    else:
        if download.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError("Expected an edited PNG, JPEG or WebP.")
        target = folder / ("clean" + download.suffix.lower())
        if target != download.resolve():
            shutil.copyfile(download, target)
    take.update(tool=tool, result=target.relative_to(job).as_posix(), resultSha256=sha256(target))
    save_json(folder / "shot.json", take)
    return target


def verify(job, shots):
    if not shots:
        raise ValueError("Select at least one checked shot.")
    for shot in shots:
        for field in ("original", "input", "result"):
            path = inside(job, shot[field])
            if sha256(path) != shot[field + "Sha256"]:
                raise ValueError(f"{path} changed after inspection. Check and select again.")
        if shot["remove"] and shot["tool"] not in TOOLS:
            raise ValueError("An object removal is still pending.")
    return shots


def selected(job):
    manifest = job / "_editor" / "selected.json"
    if not manifest.is_file():
        raise ValueError(f"Run cleanup.py prepare and select the inspected shots first: {manifest}")
    return verify(job, read_json(manifest))


def select(folders):
    """The editor explicitly accepts the entire set after visual and audio comparison."""
    job = folders[0].resolve().parents[2]
    shots = []
    for folder in folders:
        if folder.resolve().parent != job / "_editor" / "cleanup":
            raise ValueError("All selections must be from the same job's _editor/cleanup folder.")
        shot = read_json(folder / "shot.json")
        if not shot["remove"]:
            shot.update(result=shot["input"], resultSha256=shot["inputSha256"])
        elif not shot.get("result"):
            raise ValueError(f"Receive and inspect the removal first: {folder}")
        shots.append(shot)
    if len({s["result"] for s in shots}) != len(shots):
        raise ValueError("Select each file once, with one role.")
    target = job / "_editor" / "selected.json"
    save_json(target, verify(job, shots))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    prep = stages.add_parser("prepare", help="Make a removal prompt or register an already clear shot.")
    prep.add_argument("original", type=Path)
    prep.add_argument("--role", choices=ROLES, required=True)
    prep.add_argument("--fixed", type=Path, help="Full frame, privacy-checked still from editor.py edit")
    prep.add_argument("--remove", default="", help="Specific people and clutter to erase, with positions")
    prep.add_argument("--nano", action="store_true", help="Send the still and prompt to Gemini through Orca")
    ingest = stages.add_parser("receive", help="Import a downloaded edit for inspection.")
    ingest.add_argument("folder", type=Path)
    ingest.add_argument("download", type=Path)
    ingest.add_argument("--tool", required=True, choices=TOOLS)
    accept = stages.add_parser("select", help="Approve the listed shots after comparing them with their originals.")
    accept.add_argument("folders", type=Path, nargs="+")
    args = parser.parse_args()
    if args.stage == "prepare":
        print(prepare(args.original, args.role, args.fixed, args.remove, args.nano))
    elif args.stage == "receive":
        print(receive(args.folder, args.download, args.tool))
    else:
        print(select(args.folders))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))

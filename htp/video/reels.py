"""Link a specific HTP reel to its review, posting record and measured results."""
import argparse
import json
import math
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import cleanup

HTP = Path(__file__).resolve().parents[1]
PROJECTS = HTP / "cong-trinh" / "projects"
CONTENT = HTP / "content-machine"
CHANNELS = ("zalo", "facebook+zalo")


def review_path(mp4):
    return mp4.with_suffix(".mp4.review.json")


def save_review(job, mp4, digest, verdict, channel, opening, shots):
    """A later fail replaces a pass. A render changed during review can't inherit the verdict."""
    if cleanup.sha256(mp4) != digest:
        raise ValueError("MP4 changed during review. Review the new export.")
    record = {key: verdict[key] for key in ("verdict", "score", "minScore", "passed", "fixes")}
    record.update(file=mp4.resolve().relative_to(job.resolve()).as_posix(), sha256=digest,
                  channel=channel, opening=" ".join(opening.split()), shots=shots,
                  reviewed=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    cleanup.save_json(review_path(mp4), record)
    return record


def checked_review(job, mp4):
    record = cleanup.read_json(review_path(mp4))
    if (cleanup.inside(job, record["file"]) != mp4.resolve()
            or record["sha256"] != cleanup.sha256(mp4)):
        raise ValueError("Export path or SHA-256 changed. Review the exact MP4 again.")
    if (record["passed"] is not True or record["verdict"] != "PASS"
            or not isinstance(record["score"], (float, int))
            or not max(7.5, record["minScore"]) <= record["score"] <= 10):
        raise ValueError("This export needs a passing review.")
    if record["channel"] not in CHANNELS or not record["opening"].strip():
        raise ValueError("Record the destination and opening shot with the review.")
    cleanup.verify(job, record["shots"])
    return record


def handoff(job, mp4):
    record = checked_review(job, mp4)
    key = "story" if record["channel"] == "zalo" else "media"
    return (f"{key}: {record['file']}\nreel-sha256: {record['sha256']}\n"
            f"reel-opening: {record['opening']}")


def media_ids(line):
    # Keep nested export paths intact. The parenthesized note is for the editor.
    return re.findall(r"\bm\d{4}\b(?!\.)|[\w./\\-]+\.(?:jpe?g|png|webp|mp4|mov)\b",
                      line.split("(")[0], re.I)


def draft_header(text):
    fields = {}
    for line in text.splitlines()[1:]:
        if line.startswith("## "):
            break
        match = re.match(r"^(project|crm|media|story|reel-sha256|reel-opening):\s*(.+)$", line.strip(), re.I)
        if match:
            fields[match[1].lower()] = match[2].strip()
    return fields


def video_ref(head):
    """Mirror Facebook's photo precedence and the Zalo-only story field."""
    media = media_ids(head.get("media", ""))
    videos = [name for name in media if Path(name).suffix.lower() in cleanup.VIDEO]
    story = head.get("story", "").split(" (")[0].strip()
    if story and Path(story).suffix.lower() not in {".mov", ".mp4"}:
        raise ValueError("Expected a project video in story.")
    if len(videos) + bool(story) > 1:
        raise ValueError("Use one reviewed reel per job draft.")
    if videos:
        return videos[0], "facebook+zalo" if len(media) == 1 else "zalo"
    return story, "zalo"


def check_draft(head):
    if not head.get("project"):
        return
    name, channel = video_ref(head)
    if not name:
        if "reel-sha256" in head:
            raise ValueError("Missing the MP4 named by this handoff.")
        return
    job = cleanup.inside(PROJECTS, head["project"])
    record = checked_review(job, cleanup.inside(job, name))
    if head.get("reel-sha256") != record["sha256"] or head.get("reel-opening") != record["opening"]:
        raise ValueError("Paste the exact reel handoff into the draft and review the changes.")
    if channel != record["channel"]:
        raise ValueError(f"Draft would send the reel to {channel}, reviewed for {record['channel']}.")


def post_info(path):
    text = path.read_text(encoding="utf-8")
    head = draft_header(text)
    if "project" not in head:
        return None
    name, channel = video_ref(head)
    if not name:
        return None
    job = cleanup.inside(PROJECTS, head["project"])
    digest = head.get("reel-sha256")
    if not digest:  # Legacy posts sometimes named a byte-identical copy in the job root.
        file = cleanup.inside(job, name)
        if file.is_file():
            digest = cleanup.sha256(file)
    fields = dict(re.findall(r"^([\w-]+):[ \t]*(.+)$", text.rsplit("\n---\n", 1)[-1], re.M))
    return dict(job=job.name, file=name, channel=channel, sha256=digest,
                opening=head.get("reel-opening", ""), fields=fields)


def posts(folder):
    for path in sorted((CONTENT / folder).glob("*.md"), reverse=True):
        try:
            info = post_info(path)
            if info:
                yield path, info
        except (ValueError, OSError) as error:
            print(f"{path.name}: {error}", file=sys.stderr)


def status():
    """Derive delivery from the queue and archive, never from an export's mtime."""
    exports = {}
    for folder in ("posted", "queue"):
        for path, info in posts(folder):
            label = "queued"
            if folder == "posted":
                fb = info["fields"].get("facebook", "check archive") if info["channel"] == "facebook+zalo" else "photos"
                zalo = info["fields"].get("zalo-published", "handoff only")
                label = f"Facebook {fb}, Zalo {zalo}"
            exports.setdefault((info["job"], info["sha256"]), f"{label} ({path.name})")
            print(f"{info['job']}/{info['file']} | {label}")
    films = set(PROJECTS.glob("*/_editor/*/out/*.mp4"))
    films.update(PROJECTS.glob("*/_editor/*.mp4"))
    for mp4 in sorted(films):
        job = mp4.relative_to(PROJECTS).parts[0]
        state = exports.get((job, cleanup.sha256(mp4)))
        if not state:
            if review_path(mp4).exists():
                try:
                    review = checked_review(PROJECTS / job, mp4)
                    state = f"PASS {review['score']}/10, {review['channel']}, needs draft"
                except (ValueError, KeyError, OSError, TypeError) as error:
                    state = f"held: {error}"
            else:
                state = "no recorded review for this file"
        print(f"{mp4.relative_to(PROJECTS).as_posix()} | {state}")


def record_results(path, channel, hold, watch, messages, zalo_date=None):
    """One observation per channel and archive. Missing measurements remain unknown."""
    path = cleanup.inside(CONTENT / "posted", path.resolve())
    info = post_info(path)
    if not info or not info["sha256"] or "posted" not in info["fields"]:
        raise ValueError("Choose a posted project reel with an identifiable MP4.")
    if channel == "facebook" and (info["channel"] == "zalo" or zalo_date):
        raise ValueError("This Facebook post does not carry the reel or has a Zalo date.")
    if channel == "zalo" and not (zalo_date or info["fields"].get("zalo-published")):
        raise ValueError("Confirm the actual Nhật ký date with --zalo-published YYYY-MM-DD.")
    if hold is not None and not 0 <= hold <= 100:
        raise ValueError("Three-second hold must be 0–100 percent.")
    if watch is not None and (not math.isfinite(watch) or watch < 0) or messages is not None and messages < 0:
        raise ValueError("Watch percentage and message count must be nonnegative.")
    key = "reel-results-" + channel
    metrics = {"hold3_pct": hold, "avg_watch_pct": watch, "messages": messages}
    report = {k: v for k, v in metrics.items() if v is not None}
    if not report and not zalo_date:
        raise ValueError("Provide observed metrics or a confirmed Zalo publication date.")
    with path.open("a", encoding="utf-8") as f:
        if zalo_date:
            f.write(f"\nzalo-published: {zalo_date}\n")
        if report:
            report.update(as_of=date.today().isoformat(), sha256=info["sha256"])
            f.write(f"\n{key}: {json.dumps(report)}\n")


def results(channel, limit):
    count = 0
    for path, info in posts("posted"):
        fields = info["fields"]
        if (channel == "facebook" and info["channel"] == "zalo"
                or channel == "zalo" and "zalo-published" not in fields):
            continue
        values = fields.get("reel-results-" + channel, "awaiting measurements")
        print(f"{path.name} | {info['opening'] or 'legacy opening unknown'} | {values}")
        count += 1
        if count >= limit:
            break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("status")
    emit = commands.add_parser("handoff", help="Print the verified lines for Page Keeper's draft")
    emit.add_argument("job", type=Path)
    emit.add_argument("mp4", type=Path)
    report = commands.add_parser("results", help="Show the last four published reels on a channel")
    report.add_argument("--channel", choices=("facebook", "zalo"), default="facebook")
    report.add_argument("--limit", type=int, default=4)
    record = commands.add_parser("record", help="Append a dated observation to an archived post")
    record.add_argument("post", type=Path)
    record.add_argument("--channel", required=True, choices=("facebook", "zalo"))
    record.add_argument("--hold3", type=float)
    record.add_argument("--watch", type=float)
    record.add_argument("--messages", type=int)
    record.add_argument("--zalo-published", type=date.fromisoformat)
    args = parser.parse_args()
    if args.cmd == "status":
        status()
    elif args.cmd == "handoff":
        print(handoff(args.job, args.mp4))
    elif args.cmd == "record":
        record_results(args.post, args.channel, args.hold3, args.watch, args.messages, args.zalo_published)
    else:
        results(args.channel, args.limit)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (KeyError, TypeError, ValueError, OSError) as error:
        sys.exit(str(error))

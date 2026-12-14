#!/usr/bin/env python3
"""Content-machine publish: one approved queue file -> Facebook Page + Zalo handoff.

Run from anywhere:  python htp/content-machine/publish.py queue/<file>.md

Facebook is posted for real via the Graph API (creds read from
product/htp-crm/.env). Zalo's half is a HANDOFF, not a post: Zalo exposes no
timeline/story write API -- neither the official OA API nor zca-js has one --
so the caption and the exact media land in zalo-ready/<slug>/ and that folder
opens, turning "post to Zalo" into select-all + drag.

Approval stays human. This refuses to publish unless the draft is marked
APPROVED (in the filename or the title line); --dry-run works on anything.

ASCII-only output (Windows console safe).
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import requests

from check_post import parse, problems_of, reels

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "library"
POSTED = ROOT / "posted"
STAGE = ROOT / "zalo-ready"
MANIFEST = ROOT / "manifest.json"
# FB creds live with the CRM (same .env the app and bot already read).
ENV_PATH = Path(os.environ.get("HTP_ENV") or ROOT.parents[1] / "product" / "htp-crm" / ".env")
GRAPH = "https://graph.facebook.com/v21.0"
PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".gif"}


def load_env():
    if not ENV_PATH.exists():
        sys.exit("khong tim thay .env: %s" % ENV_PATH)
    env = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def parse_draft(path):
    """Queue .md -> (title, [media ids], {channel: caption}).

    Channels are matched on the '## Facebook / ## Zalo / ## TikTok' heading
    prefix, so the drafting skill can keep its longer headings
    ('## Zalo (OA / story ba me)') without breaking this.
    """
    title, head, sections = parse(path.read_text(encoding="utf-8"))
    return title.lstrip("#").strip(), reels.media_ids(head.get("media", "")), sections


def resolve_media(media_ids, project=None):
    """Manifest ids (or a project's file names) -> [(id, Path, kind)], failing loudly on anything unusable."""
    if not media_ids:
        return []
    if project:
        folder = reels.cleanup.inside(ROOT.parent / "cong-trinh" / "projects", project)
        out = []
        for fn in media_ids:
            path = reels.cleanup.inside(folder, fn)
            if not path.is_file():
                sys.exit("thieu file: %s" % path)
            out.append((fn, path, "photo" if path.suffix.lower() in PHOTO_EXTS else "video"))
        return out
    if not MANIFEST.exists():
        sys.exit("chua co manifest.json -- chay ingest.py truoc")
    rows = {m["id"]: m for m in json.loads(MANIFEST.read_text(encoding="utf-8"))["media"]}
    out = []
    for mid in media_ids:
        row = rows.get(mid)
        if not row:
            sys.exit("media %s khong co trong manifest.json" % mid)
        # doi-thu-xau = supplier/competitor/blurry media the drafting step tagged
        # as never-postable. Objective flag, so this is a hard stop.
        if row.get("category") == "doi-thu-xau":
            sys.exit("media %s bi tag 'doi-thu-xau' -- khong duoc dang" % mid)
        path = ROOT / row["file"]
        if not path.exists():
            sys.exit("thieu file: %s" % path)
        out.append((mid, path, row["kind"]))
    return out


def _graph(path, data, files=None):
    resp = requests.post(GRAPH + path, data=data, files=files, timeout=180)
    body = resp.json()
    if "error" in body:
        raise RuntimeError("Graph API: %s" % body["error"].get("message"))
    return body


def fb_publish(page_id, token, caption, media):
    """Post to the Page. Returns the post id.

    Photos carry the post; a video in the set is left for TikTok (the drafting
    skill puts videos there) unless the set is video-only, in which case the
    video IS the post.
    """
    photos = [p for _, p, kind in media if kind == "photo"]
    videos = [p for _, p, kind in media if kind == "video"]

    if not photos and videos:
        with videos[0].open("rb") as f:
            r = _graph("/%s/videos" % page_id,
                       {"description": caption, "access_token": token},
                       {"source": f})
        return r.get("id", "")

    if len(photos) == 1:
        with photos[0].open("rb") as f:
            r = _graph("/%s/photos" % page_id,
                       {"message": caption, "access_token": token},
                       {"source": f})
        return r.get("post_id") or r.get("id", "")

    if photos:
        # Multi-photo needs each image uploaded unpublished first, then one
        # feed post that attaches them -- there is no single multi-file call.
        fbids = []
        for p in photos:
            with p.open("rb") as f:
                r = _graph("/%s/photos" % page_id,
                           {"published": "false", "access_token": token},
                           {"source": f})
            fbids.append(r["id"])
        data = {"message": caption, "access_token": token}
        for i, fbid in enumerate(fbids):
            data["attached_media[%d]" % i] = json.dumps({"media_fbid": fbid})
        return _graph("/%s/feed" % page_id, data).get("id", "")

    return _graph("/%s/feed" % page_id,
                  {"message": caption, "access_token": token}).get("id", "")


def stage_zalo(slug, caption, media):
    """Copy the media + caption into one folder Mom can drag straight into Zalo.

    library/ holds hundreds of files named m0231.jpg -- picking 4 of them by id
    is the actual friction, so the folder is the deliverable, not a nicety.
    """
    folder = STAGE / slug
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    for n, (_, path, _) in enumerate(media, 1):
        shutil.copy2(path, folder / ("%02d%s" % (n, path.suffix.lower())))
    (folder / "caption.txt").write_text(caption, encoding="utf-8")

    # Clipboard + opening Explorer are conveniences: never let either sink a
    # publish that already went out on Facebook.
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Set-Clipboard -Value (Get-Content -Raw -Encoding UTF8 '%s')"
             % (folder / "caption.txt")],
            check=False, capture_output=True, timeout=20)
    except Exception:
        pass
    try:
        os.startfile(folder)  # noqa: S606 -- Windows only, path is ours
    except Exception:
        pass
    return folder


# Runs inside the group bot's container: the bot's port is only on the VPS Docker network.
_BOT_SEND_JS = ('let b="";process.stdin.on("data",d=>b+=d).on("end",async()=>{'
                'const r=await fetch("http://localhost:"+(process.env.PORT||8100)+"/send",'
                '{method:"POST",headers:{"X-Bot-Token":process.env.BOT_TOKEN},body:b});'
                'console.log(r.status,await r.text());process.exit(r.ok?0:1)})')


def send_zalo_group(caption, media):
    """Post the caption + every file to the Khach Hang qua web group (Hughie's own
    Zalo), so he can save them on his phone and post them to Nhat ky."""
    from PIL import Image, ImageOps  # zca-js needs each photo's size; the bot has no image library
    files = []
    for n, (_, path, kind) in enumerate(media, 1):
        f = {"name": "%02d%s" % (n, path.suffix.lower()), "data": base64.b64encode(path.read_bytes()).decode()}
        if kind == "photo":
            with Image.open(path) as im:
                f["width"], f["height"] = ImageOps.exif_transpose(im).size
        files.append(f)
    payload = json.dumps({"group": "web", "text": caption, "files": files})
    r = subprocess.run(["ssh", "hermes", "docker exec -i htp-crm-bot node -e '%s'" % _BOT_SEND_JS],
                       input=payload.encode(), capture_output=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError((r.stdout + r.stderr).decode(errors="replace").strip()[-300:])


def archive(draft_path, fb_post_id):
    POSTED.mkdir(exist_ok=True)
    dest = POSTED / ("%s-%s" % (date.today().isoformat(), draft_path.name))
    text = draft_path.read_text(encoding="utf-8").rstrip()
    text += "\n\n---\nposted: %s\nfacebook: %s\n" % (
        date.today().isoformat(),
        "https://facebook.com/%s" % fb_post_id if fb_post_id else "(khong ro id)")
    dest.write_text(text, encoding="utf-8")
    draft_path.unlink()
    return dest


def main():
    ap = argparse.ArgumentParser(description="Dang 1 bai da duyet len Facebook + chuan bi Zalo")
    ap.add_argument("draft", help="duong dan file trong queue/")
    ap.add_argument("--dry-run", action="store_true", help="xem truoc, khong dang")
    ap.add_argument("--yes", action="store_true", help="bo qua buoc xac nhan")
    args = ap.parse_args()

    draft_path = Path(args.draft).resolve()
    if not draft_path.exists():
        sys.exit("khong thay file: %s" % draft_path)

    sys.stdout.reconfigure(errors="replace")
    title, media_ids, sections = parse_draft(draft_path)
    fb_caption = sections.get("facebook", "").strip()
    zalo_caption = sections.get("zalo", "").strip() or fb_caption
    if not fb_caption:
        sys.exit("thieu muc '## Facebook Page' trong draft")

    text = draft_path.read_text(encoding="utf-8")
    head = reels.draft_header(text)
    project = head.get("project")
    media = resolve_media(media_ids, project)
    story = head.get("story", "").split(" (")[0].strip()
    zalo_media = media + (resolve_media([story], project) if story else [])
    problems = problems_of(text)  # check_post.py: the same gate the draft passed before Hughie read it
    for p in problems:
        print("LOI: " + p)
    approved = "approved" in (draft_path.name + " " + title).lower()

    print("bai:    %s" % (title or draft_path.name))
    print("media:  %d file (%s)" % (len(media), ", ".join(m[0] for m in media) or "khong co"))
    if story:
        print("zalo story: %s" % story)
    print("duyet:  %s" % ("APPROVED" if approved else "CHUA DUYET"))
    print("-" * 60)
    print(fb_caption)
    print("-" * 60)

    if args.dry_run:
        print("dry-run: khong dang gi ca.")
        if problems:
            raise SystemExit(1)
        return
    if not approved:
        sys.exit("draft chua duyet -- chay /content-machine review truoc (hoac --dry-run).")
    if problems:
        sys.exit("draft chua qua check_post.py (%d loi) -- sua roi duyet lai." % len(problems))

    env = load_env()
    page_id, token = env.get("FB_PAGE_ID"), env.get("FB_PAGE_TOKEN")
    if not (page_id and token):
        sys.exit("thieu FB_PAGE_ID / FB_PAGE_TOKEN trong %s" % ENV_PATH)

    if not args.yes:
        if input("Dang len Facebook Page? [y/N] ").strip().lower() not in ("y", "yes"):
            sys.exit("da huy.")

    if draft_path.read_text(encoding="utf-8") != text:
        sys.exit("draft da thay doi, hay duyet lai.")
    reels.check_draft(head)
    post_id = fb_publish(page_id, token, fb_caption, media)
    print("facebook: da dang -> https://facebook.com/%s" % post_id)
    # Preserve the Facebook receipt first. A Zalo failure must not leave the post in the queue.
    dest = archive(draft_path, post_id)
    print("archive:  %s" % dest)

    slug = draft_path.stem
    reels.check_draft(head)
    folder = stage_zalo(slug, zalo_caption, zalo_media)
    print("zalo:     caption da copy, %d file san sang o %s" % (len(zalo_media), folder))
    try:  # Facebook is already out: a failed group send must not stop the archive
        send_zalo_group(zalo_caption, zalo_media)
        print("          da gui vao nhom 'Khach Hang qua web' -> luu ve dien thoai, dang Nhat ky")
    except Exception as e:
        print("LOI gui nhom Zalo: %s -- dang tay tu thu muc tren" % e)


if __name__ == "__main__":
    main()

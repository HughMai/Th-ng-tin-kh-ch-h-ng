#!/usr/bin/env python3
"""Scheduled posts on HTP's staff Facebook profile. Nothing posts until Hughie approves it.

    python htp-agency/tools/fb_posts.py list               # the queue: when, status, first line
    python htp-agency/tools/fb_posts.py approve 1 2 3|all  # approve posts for their scheduled time
    python htp-agency/tools/fb_posts.py unapprove 4        # take one back out

The queue lives in htp-agency/fb-posts/queue.json (gitignored). The approved copy and its review
are in the campaign folder (e.g. campaigns/2026-11-10-quick-fb-profile-posts/05-writer-v2.md).
lead_scout.py's bot calls post_due() every loop: at most one post per MIN_GAP, so if the PC was off
and several are overdue they go out spaced, never in a burst. PC only, like fb_browser.py.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fb_browser  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "htp-agency" / "fb-posts" / "queue.json"
MIN_GAP = 3 * 3600   # never two posts closer than this
MAX_TRIES = 3


def load() -> list[dict]:
    return json.loads(QUEUE.read_text(encoding="utf-8")) if QUEUE.exists() else []


def save(queue: list[dict]) -> None:
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=1), encoding="utf-8")


def post_due(say=print) -> None:
    """Post the earliest approved post whose time has come, if the last post was MIN_GAP ago."""
    queue = load()
    last = max((p.get("posted_ts", 0) for p in queue), default=0)
    due = [p for p in queue if p.get("approved") and p["status"] == "cho"
           and datetime.strptime(p["when"], "%Y-%m-%d %H:%M") <= datetime.now()]
    if not due or time.time() - last < MIN_GAP or not fb_browser.AVAILABLE:
        return
    p = min(due, key=lambda x: x["when"])
    ok, why = fb_browser.post_status(p["text"], [str(ROOT / f) for f in p["photos"]])
    p["tries"] = p.get("tries", 0) + 1
    if ok:
        p.update(status="da_dang", posted=f"{datetime.now():%Y-%m-%d %H:%M}", posted_ts=time.time())
    elif p["tries"] >= MAX_TRIES:
        p.update(status="loi", note=why)
    else:
        p["note"] = why
    save(queue)
    first = p["text"].strip().split("\n")[0][:70]
    say(f"📢 Đã đăng bài {p['id']} lên Facebook: {first}" if ok else
        f"⚠️ Bài {p['id']} chưa đăng được (lần {p['tries']}/{MAX_TRIES}): {why}")


def show() -> None:
    for p in load():
        mark = {"da_dang": "✅ đã đăng " + p.get("posted", ""), "loi": "❌ lỗi: " + p.get("note", "")}.get(
            p["status"], "🟢 duyệt rồi, chờ giờ" if p.get("approved") else "⏸ chờ Hughie duyệt")
        print(f"{p['id']:>2}  {p['when']}  {mark:28}  {p['text'].strip().split(chr(10))[0][:60]}")


def set_approved(ids: list[str], value: bool) -> None:
    queue = load()
    for p in queue:
        if "all" in ids or str(p["id"]) in ids:
            p["approved"] = value
    save(queue)
    show()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "list":
        show()
    elif cmd in ("approve", "unapprove") and args:
        set_approved(args, cmd == "approve")
    else:
        sys.exit(__doc__)

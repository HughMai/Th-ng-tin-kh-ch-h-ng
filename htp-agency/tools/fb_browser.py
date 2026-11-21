#!/usr/bin/env python3
"""Facebook in the installed Edge, logged in as HTP's staff account.

Runs ONLY on the Windows PC where that account normally logs in. Never on the
VPS: on 2026-11-09 a session copied to the VPS (Malaysian datacenter IP) got
the Page admin's whole Meta account locked as "possibly hacked" on its first
search. Off Windows, AVAILABLE is False and nothing here touches Facebook.

    python htp-agency/tools/fb_browser.py login   # once, in a visible window
    python htp-agency/tools/fb_browser.py check   # is the saved login still good?

The login lives in the Edge profile htp-agency/.fb-profile (gitignored). The
account must have joined a group to comment there.

Facebook's markup is obfuscated (decoy text, post links only filled in on
hover), so collect() reads the Story objects in the page's own JSON instead,
and comment() relies only on the comment box's ARIA role. Every call fails
soft: a change shows up as "0 posts" or "comment failed: <reason>", never a crash.
"""
import base64
import json
import random
import re
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

AVAILABLE = sys.platform == "win32"
PROFILE = Path(__file__).resolve().parents[1] / ".fb-profile"

# Facebook's own "Recent posts" filter for /search/posts.
RECENT = base64.b64encode(json.dumps(
    {"recent_posts:0": json.dumps({"name": "recent_posts", "args": ""}, separators=(",", ":"))},
    separators=(",", ":")).encode()).decode()

# Page data: JSON in <script type="application/json"> (first screen) and GraphQL responses (on scroll).
JSON_SCRIPT = re.compile(r'<script type="application/json"[^>]*>(.*?)</script>', re.S)


class NotLoggedIn(Exception):
    pass


@contextmanager
def _session(headless: bool = True):
    if not AVAILABLE:
        raise RuntimeError("Facebook runs only on the Windows PC, never on the VPS (account lock 2026-11-09)")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(PROFILE), channel="msedge", headless=headless, locale="vi-VN",
            viewport={"width": 1280, "height": 900})
        try:
            yield ctx
        finally:
            try:
                ctx.close()
            except Exception:
                pass


def _logged_in(ctx) -> bool:
    return any(c["name"] == "c_user" for c in ctx.cookies("https://www.facebook.com"))


def _pause(lo: float = 1.5, hi: float = 4.0) -> None:
    time.sleep(random.uniform(lo, hi))


def _guard(page) -> None:
    if any(k in page.url for k in ("/login", "checkpoint", "two_step")) or page.locator('input[name="pass"]').count():
        raise NotLoggedIn(page.url)


def search_url(query: str) -> str:
    return f"https://www.facebook.com/search/posts/?q={quote(query)}&filters={RECENT}"


def group_search_url(group: str, query: str) -> str:
    return f"https://www.facebook.com/groups/{group}/search/?q={quote(query)}"


def group_feed_url(group: str) -> str:
    """The group's newest posts first. Group search ranks by relevance, so it returned the same
    months-old seller posts every scan (2026-11-13 test); this feed is all new posts."""
    return f"https://www.facebook.com/groups/{group}/?sorting_setting=CHRONOLOGICAL"


def profile_url(user_id: str) -> str:
    """A person's own timeline. Group posts link the poster to a group-scoped page instead."""
    return f"https://www.facebook.com/profile.php?id={user_id}"


def _first(o, key: str, depth: int = 0):
    """First non-null value of `key` anywhere under o."""
    if depth > 40:
        return None
    if isinstance(o, dict):
        if o.get(key) is not None:
            return o[key]
        o = o.values()
    if isinstance(o, (list, type({}.values()))):
        for v in o:
            r = _first(v, key, depth + 1)
            if r is not None:
                return r
    return None


def _stories(o, found: dict) -> None:
    """Story objects in Facebook's page data -> found[post_id] = {url, title, description}."""
    if isinstance(o, list):
        for v in o:
            _stories(v, found)
    elif isinstance(o, dict):
        if o.get("__typename") == "Story" and isinstance(o.get("post_id"), str):
            msg, url = _first(o, "message"), _first(o, "permalink_url")
            text = msg.get("text") if isinstance(msg, dict) else None
            if url and text and o["post_id"] not in found:
                group, actors, ts = _first(o, "to"), _first(o, "actors"), _first(o, "creation_time")
                a = actors[0] if isinstance(actors, list) and actors and isinstance(actors[0], dict) else {}
                title = " · ".join(filter(None, [
                    (group or {}).get("name") if isinstance(group, dict) else None,
                    a.get("name"),
                    f"đăng {datetime.fromtimestamp(ts):%d/%m/%Y}" if isinstance(ts, int) else None]))
                # The poster, when a person: someone in the trade can be followed (lead_scout people cards).
                actor = ({"id": a["id"], "name": a.get("name", ""), "url": profile_url(a["id"])}
                         if a.get("__typename") == "User" and str(a.get("id", "")).isdigit() else None)
                found[o["post_id"]] = {"url": url, "title": title, "description": " ".join(text.split())[:700],
                                       "by_page": a.get("__typename") == "Page", "actor": actor}
            return  # a Story's own children (shared posts, comments) aren't separate leads
        for v in o.values():
            _stories(v, found)


def _group_in(o, depth: int = 0):
    """The first Group object (the one carrying viewer_join_state) under o."""
    if depth > 30:
        return None
    if isinstance(o, dict):
        if o.get("__typename") == "Group" and "viewer_join_state" in o:
            return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = _group_in(v, depth + 1)
            if r is not None:
                return r
    return None


def _groups(o, found: dict, query: str) -> None:
    """Group search results in Facebook's page data -> found[group id] = {name, url, members, ...}."""
    if isinstance(o, list):
        for v in o:
            _groups(v, found, query)
    elif isinstance(o, dict):
        snippet = (o.get("primary_snippet_text_with_entities") or {}).get("text")
        group = _group_in(o) if snippet else None
        if snippet and isinstance(group, dict) and group.get("__typename") == "Group" and group.get("id"):
            m = re.search(r"([\d.,]+)\s*([KM]?)\s*(?:members|thành viên)", snippet)
            members = int(float(m.group(1).replace(",", ".")) * {"K": 1e3, "M": 1e6}.get(m.group(2), 1)) if m else 0
            d = re.search(r"(\d+)\+?\s*(?:posts? a day|bài viết mỗi ngày)", snippet)
            w = re.search(r"(\d+)\+?\s*(?:posts? a week|bài viết mỗi tuần)", snippet)
            found.setdefault(group["id"], {
                "name": group.get("name", ""), "url": group.get("url", ""), "snippet": snippet,
                "private": not snippet.lower().startswith(("public", "công khai")),
                "members": members, "posts_day": int(d.group(1)) if d else round(int(w.group(1)) / 7, 1) if w else 0,
                "join_state": group.get("viewer_join_state", ""), "questions": bool(group.get("has_membership_questions")),
                "query": query})
            return
        for v in o.values():
            _groups(v, found, query)


def _scan_pages(urls: list[str], parse, scrolls: int = 3) -> None:
    """Open each page, scroll a little, hand every JSON object on it to parse(obj, url). Raises NotLoggedIn."""
    with _session() as ctx:
        page = ctx.new_page()
        responses = []
        page.on("response", lambda r: responses.append(r) if "/api/graphql" in r.url else None)
        for u in urls:
            responses.clear()
            try:
                page.goto(u, wait_until="domcontentloaded", timeout=45000)
                _pause(3, 5)
                _guard(page)
                for _ in range(scrolls):
                    page.evaluate("window.scrollBy(0, 2500)")
                    _pause()
                blobs = [m.group(1) for m in JSON_SCRIPT.finditer(page.content())]
                for r in responses:
                    try:
                        blobs += r.text().splitlines()  # GraphQL streams one JSON object per line
                    except Exception:
                        pass
                for b in blobs:
                    try:
                        parse(json.loads(b), u)
                    except ValueError:
                        pass
            except NotLoggedIn:
                raise
            except Exception as e:
                print(f"  fb page failed: {u[:80]} ({e.__class__.__name__})")


def collect(urls: list[str], scrolls: int = 3) -> list[dict]:
    """The posts on these search pages: [{url, title, description, by_page, from}]. Raises NotLoggedIn.
    `from` is the search page that found the post first, to measure each query."""
    found: dict[str, dict] = {}

    def parse(obj, page_url: str) -> None:
        before = set(found)
        _stories(obj, found)
        for k in set(found) - before:
            found[k]["from"] = page_url

    _scan_pages(urls, parse, scrolls)
    return list(found.values())


def _post_key(url: str) -> str:
    """A Facebook post URL's own id (numeric or pfbid…), '' if it has none."""
    m = re.search(r"(?:/posts/|/permalink/|story_fbid=)(pfbid\w+|\d+)", url)
    return m.group(1) if m else ""


def read_posts(urls: list[str]) -> dict[str, dict]:
    """Open each post's own page; {url: {url, title, description, by_page}} for the posts that could be read.
    Google's snippet of a Facebook page often carries text from OTHER posts on it, so a lead found
    through Google is only trusted once its own post has been read here. Raises NotLoggedIn."""
    per_url: dict[str, dict] = {u: {} for u in urls}
    _scan_pages(urls, lambda obj, u: _stories(obj, per_url[u]))
    out = {}
    for u, stories in per_url.items():
        key = _post_key(u)
        match = stories.get(key) or next((s for s in stories.values() if key and _post_key(s["url"]) == key), None)
        if match:
            out[u] = match
    return out


def notifications() -> list[dict]:
    """The account's notifications page: [{id, type, text, url, time}]. Raises NotLoggedIn.
    Meta has no API for a personal account's notifications (and the Groups API closed in 2024)."""
    found: dict[str, dict] = {}

    def parse(o, _url) -> None:
        if isinstance(o, list):
            for v in o:
                parse(v, _url)
        elif isinstance(o, dict):
            n = o.get("notif") if o.get("__typename") == "NotifPageNotificationRow" else None
            if isinstance(n, dict) and n.get("notif_id"):
                found.setdefault(n["notif_id"], {
                    "id": n["notif_id"], "type": n.get("notif_type") or "", "url": n.get("url") or "",
                    "text": (n.get("body") or {}).get("text", ""),
                    "time": (n.get("creation_time") or {}).get("timestamp", 0)})
                return
            for v in o.values():
                parse(v, _url)

    _scan_pages(["https://www.facebook.com/notifications"], parse)
    return list(found.values())


def find_groups(queries: list[str]) -> list[dict]:
    """Facebook group search for each query: [{id, name, url, members, posts_day, private, join_state, ...}]."""
    found: dict[str, dict] = {}
    urls = {f"https://www.facebook.com/search/groups/?q={quote(q)}": q for q in queries}
    _scan_pages(list(urls), lambda obj, u: _groups(obj, found, urls[u]))
    return [{"id": k, **v} for k, v in found.items()]


JOIN_BUTTON = re.compile(r"^(Join|Join group|Tham gia|Tham gia nhóm)$", re.I)  # a post page says just "Join"


def _join_button(page):
    return page.get_by_role("button", name=JOIN_BUTTON).or_(page.get_by_role("link", name=JOIN_BUTTON)).first


def _press_join(page) -> str:
    """Press Join on the open group or group-post page: joined | requested | questions | member | failed."""
    join = _join_button(page)
    if not join.count():
        return "member"
    join.click()
    _pause(4, 6)
    dialog = page.get_by_role("dialog")
    if dialog.count() and dialog.get_by_text(re.compile(r"question|câu hỏi|rules|quy định|nội quy", re.I)).count():
        page.keyboard.press("Escape")
        return "questions"
    if page.get_by_role("button", name=re.compile(r"Cancel request|Hủy yêu cầu", re.I)).count():
        return "requested"
    if page.get_by_role("button", name=re.compile(r"^(Joined|Đã tham gia)", re.I)).count():
        return "joined"
    return "failed"


JOIN_NOTES = {"member": "no Join button: already a member or already requested",
              "questions": "the group asks membership questions: answer them on the phone",
              "requested": "waiting for an admin to approve", "joined": "",
              "failed": "pressed Join but couldn't confirm it worked"}


def join_group(url: str) -> tuple[str, str]:
    """Press Join on one group. Returns (state, note); state is joined | requested | questions | member | failed."""
    if not AVAILABLE:
        return "failed", "Facebook only runs on the PC"
    try:
        with _session() as ctx:
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            _pause(3, 5)
            _guard(page)
            state = _press_join(page)
            return state, JOIN_NOTES[state]
    except NotLoggedIn:
        return "failed", "Facebook logged out / checkpoint"
    except Exception as e:
        return "failed", f"{e.__class__.__name__}: {e}"


FOLLOW_BUTTON = re.compile(r"^(Follow|Theo dõi)$", re.I)
FOLLOWING_BUTTON = re.compile(r"^(Following|Đang theo dõi)$", re.I)
MORE_OPTIONS = re.compile(r"see more options|xem thêm tùy chọn", re.I)


def follow(url: str) -> tuple[str, str]:
    """Press Follow on one person's profile. Returns (state, note); state is followed | already | no_button | failed.
    Reading their public posts doesn't need it, so a failure only means they won't show in the account's feed."""
    if not AVAILABLE:
        return "failed", "Facebook chỉ chạy trên máy tính"
    try:
        with _session() as ctx:
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            _pause(3, 5)
            _guard(page)
            if page.get_by_role("button", name=FOLLOWING_BUTTON).count():
                return "already", ""
            button = page.get_by_role("button", name=FOLLOW_BUTTON).first
            if not button.count():  # a header with Add Friend keeps Follow in its "…" menu (2026-11-16)
                more = page.get_by_role("button", name=MORE_OPTIONS).first
                if more.count():
                    more.click()
                    _pause(2, 3)
                button = page.get_by_role("menuitem").filter(has_text=FOLLOW_BUTTON).first
            if not button.count():
                page.keyboard.press("Escape")
                return "no_button", "trang này không có nút Theo dõi"
            button.click()
            _pause(3, 5)
            page.reload(wait_until="domcontentloaded", timeout=45000)
            _pause(3, 5)
            if page.get_by_role("button", name=FOLLOWING_BUTTON).count():  # the header now says Following
                return "followed", ""
            return "failed", "đã bấm Theo dõi nhưng không thấy chuyển sang Đang theo dõi"
    except NotLoggedIn:
        return "failed", "Facebook đã đăng xuất / bị checkpoint"
    except Exception as e:
        return "failed", f"{e.__class__.__name__}: {str(e)[:120]}"


def _comment_box(page):
    # A post asking a question ("Cho em hỏi…", i.e. most buyer posts) has "Write an answer…" instead of a comment box.
    box = 'div[role="textbox"][contenteditable="true"]'
    return page.locator(", ".join(f'{box}[aria-label*="{w}" i]'
                                  for w in ("comment", "answer", "bình luận", "trả lời", "câu trả lời"))).first


def comment(url: str, text: str, may_join: bool = False) -> tuple[bool, str, str]:
    """Post one comment under a post. Returns (ok, reason, join state or "" if no join was tried).
    With may_join, a post in a group the account isn't in gets the group joined first."""
    if not AVAILABLE:
        return False, "Facebook chỉ chạy trên máy tính, không chạy trên VPS — mở link, dán bình luận bằng tay", ""
    text = " ".join(text.split())  # Enter submits, so one line only
    joined = ""
    try:
        with _session() as ctx:
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            _pause(3, 5)
            _guard(page)
            box = _comment_box(page)
            if not box.count() and may_join and _join_button(page).count():
                joined = _press_join(page)
                if joined == "joined":
                    page.reload(wait_until="domcontentloaded", timeout=45000)
                    _pause(3, 5)
                    box = _comment_box(page)
            if not box.count():
                why = {"requested": "đã xin vào nhóm, chờ admin duyệt",
                       "questions": "nhóm bắt trả lời câu hỏi khi xin vào: vào nhóm bằng điện thoại"}.get(
                    joined, "không thấy ô bình luận (tài khoản chưa vào nhóm, hoặc bài đã khoá bình luận)")
                return False, why, joined
            box.click()
            _pause(1, 2)
            page.keyboard.type(text, delay=random.randint(40, 90))
            _pause(1, 2)
            page.keyboard.press("Enter")
            _pause(4, 6)
            if box.inner_text().strip():
                return False, "đã gõ nhưng Facebook không nhận (ô vẫn còn chữ)", joined
            return True, "ok", joined
    except NotLoggedIn:
        return False, "Facebook đã đăng xuất / bị checkpoint — mở Facebook trên điện thoại để xử lý trước", joined
    except Exception as e:
        return False, f"lỗi: {e.__class__.__name__}: {str(e)[:120]}", joined


def post_status(text: str, photos: list[str], dry_run: str = "") -> tuple[bool, str]:
    """Publish one Public post with photos on the account's own timeline. Returns (ok, reason).
    New accounts default to "Friends", so the audience is switched to Public every time.
    dry_run=<png path>: fill everything in, screenshot, then close without posting."""
    if not AVAILABLE:
        return False, "Facebook only runs on the PC"
    clicked = False
    try:
        with _session() as ctx:
            page = ctx.new_page()
            page.goto("https://www.facebook.com/me", wait_until="domcontentloaded", timeout=45000)
            _pause(4, 6)
            _guard(page)
            # Never post twice: a retry after an unclear result finds the post already on the timeline.
            if _on_timeline(page, text):
                return True, "already on the timeline"
            page.get_by_role("button", name=re.compile(r"What's on your mind|Bạn đang nghĩ gì", re.I)).first.click()
            # Facebook sometimes renders two "Create post" dialogs; the composer is the one holding the Post button.
            dlg = page.get_by_role("dialog", name=re.compile(r"Create post|Tạo bài viết", re.I)).filter(
                has=page.get_by_role("button", name=re.compile(r"^(Post|Đăng)$", re.I))).last
            dlg.wait_for(timeout=15000)
            _pause(2, 3)

            def audience():  # aria-label "Edit privacy. Sharing with Your friends." / "… with Public."
                return page.get_by_role("button", name=re.compile(r"Edit privacy|quyền riêng tư", re.I)).first

            if not re.search(r"Public|Công khai", audience().get_attribute("aria-label") or "", re.I):
                audience().click()
                _pause(2, 3)
                page.get_by_role("radio", name=re.compile(r"^(Public|Công khai)", re.I)).first.click()
                _pause(1, 2)
                done = page.get_by_role("button", name=re.compile(r"^(Done|Xong|Save|Lưu)$", re.I))
                if done.count():
                    done.last.click()
                _pause(2, 3)
            if not re.search(r"Public|Công khai", audience().get_attribute("aria-label") or "", re.I):
                return False, "couldn't switch the audience to Public"

            if photos:
                with page.expect_file_chooser(timeout=15000) as chooser:
                    dlg.get_by_role("button", name=re.compile(r"^(Photo\/video|Ảnh\/video)$", re.I)).first.click()
                chooser.value.set_files(photos)
                _pause(4, 6)

            box = dlg.locator('div[contenteditable="true"][role="textbox"]').first
            box.click()
            for i, line in enumerate(text.strip().split("\n")):
                if i:
                    page.keyboard.press("Enter")
                if line:
                    page.keyboard.insert_text(line)
                    _pause(0.3, 0.8)
            _pause(2, 3)

            if dry_run:
                page.screenshot(path=dry_run)
                page.keyboard.press("Escape")
                _pause(1, 2)
                leave = page.get_by_role("button", name=re.compile(r"^(Leave|Discard|Rời khỏi|Bỏ)", re.I))
                if leave.count():
                    leave.last.click()
                return True, f"dry run: {dry_run}"

            dlg.get_by_role("button", name=re.compile(r"^(Post|Đăng)$", re.I)).first.click()
            clicked = True
            # Photos upload before the composer closes. Count, don't wait on one locator: Facebook briefly
            # renders a second "Create post" dialog while posting (2026-11-10: that error made a duplicate).
            composer = page.get_by_role("dialog", name=re.compile(r"Create post|Tạo bài viết", re.I)).filter(
                has=page.get_by_role("button", name=re.compile(r"^(Post|Đăng)$", re.I)))
            for _ in range(90):
                if not composer.count():
                    break
                page.wait_for_timeout(1000)
            _pause(3, 5)
            return True, "ok"
    except NotLoggedIn:
        return False, "Facebook logged out / checkpoint"
    except Exception as e:
        if clicked:  # Post was pressed: report it as posted so nothing retries into a duplicate
            return True, f"posted; confirmation step failed ({e.__class__.__name__})"
        return False, f"{e.__class__.__name__}: {str(e)[:160]}"


def _on_timeline(page, text: str) -> bool:
    """Is a post with this text's first line already on the open profile timeline?"""
    first = text.strip().split("\n")[0][:50]
    return bool(first) and page.evaluate("t => document.body.innerText.includes(t)", first)


def login() -> None:
    with _session(headless=False) as ctx:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.facebook.com/")
        print("Log in to the HTP staff account, then close the whole window.", flush=True)
        ctx.wait_for_event("close", timeout=0)  # the whole window, not one tab: login can swap tabs
    with _session() as ctx:
        print(f"logged in: {'yes' if _logged_in(ctx) else 'NO'}")


def check() -> bool:
    with _session() as ctx:
        page = ctx.new_page()
        page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=45000)
        _pause(2, 3)
        try:
            _guard(page)
            return _logged_in(ctx)
        except NotLoggedIn:
            return False


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "login":
        login()
    elif cmd == "check":
        print("logged in" if check() else "NOT logged in")
    else:
        sys.exit(__doc__)

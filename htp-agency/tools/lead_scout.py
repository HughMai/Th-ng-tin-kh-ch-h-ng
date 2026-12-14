#!/usr/bin/env python3
"""HTP lead scout: find people in ĐBSCL asking for doors, reply with one tap.

Every 6 hours (the `bot` loop):
  1. Facebook search in Edge, logged in as HTP's staff account (fb_browser.py,
     Windows PC only), plus Google via Firecrawl. Google catches public posts in
     groups the account hasn't joined: join those next. Every scan posts a summary
     to Telegram, leads or not.
  2. Drop URLs already seen. Claude keeps only real buyer posts in ĐBSCL. The
     comment is always the same trust line + "gọi <HTP number>" (comment_text, Hughie, 2026-11-16).
  3. Each lead goes to the HTP Agency Telegram "Leads" topic with ✅ Đăng / ❌ Bỏ.
     ✅ makes the browser post that exact comment from the staff account. Nothing
     is posted without a tap (Dad's rule: nothing auto-sends).
     The same filter picks people in the trade (builders, designers, middlemen): the account
     follows them on its own and every scan then reads their timeline (people.json); each gets a
     👤 card whose ❌ stops the timeline reads.
  4. The same loop publishes the profile's scheduled posts that Hughie approved (fb_posts.py).
  5. Every 30 min it reads the account's Facebook notifications and sends each new reply to an
     HTP comment, or tag of the account, to the "Leads" topic. Mass tags (@followers, @everyone) are skipped.

Run:  python htp-agency/tools/lead_scout.py bot                       # the loop; keep it running
       python htp-agency/tools/lead_scout.py scan [--no-post] [--google] [--no-fb]  # one scan now
Setup: HTP_LEAD_PHONE in htp-agency/.env; fb_browser.py login on the PC. Only ONE machine may run `bot`.
Cost:  Firecrawl ~720 credits/month (Google once a day; free tier is 1,000) + Claude Sonnet via OpenRouter (CRM's key) per scan with new posts.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGENCY = ROOT / "htp-agency"
sys.path[:0] = [str(HERE), str(AGENCY)]
import fb_browser  # noqa: E402
import fb_groups as groups_tool  # noqa: E402
import fb_posts  # noqa: E402
import notify  # noqa: E402

OUT = AGENCY / "leads"
SEEN, PENDING, STATE = OUT / "seen.json", OUT / "pending.json", OUT / "state.json"
# People in the trade (builders, designers, middlemen) suggested by the filter; 👤 Theo dõi follows them
# and every scan reads their timeline (Hughie, 2026-11-16). {user id: {..., state: cho | theo_doi | bo}}
PEOPLE = OUT / "people.json"
WATCH_MAX = 20  # followed timelines read per scan, least recently read first: each is a page load
EVERY = 6 * 3600          # scan cadence
# Google once a day (Hughie, 2026-11-13): 12 queries x 2 Firecrawl credits = 24 a run, ~720/month,
# inside the free tier's 1,000 (every scan was 96 a day and ran out in ~10 days).
# A little under a day so a scan can't miss Google by the seconds between the two timestamps.
GOOGLE_EVERY = 24 * 3600 - 600

# Installs and quotes anywhere in ĐBSCL; repairs only near Cần Thơ (Hughie, 2026-11-10).
# Facebook's own search is off: the 2026-11-10 query audit found 0 buyer asks in 285 results
# from 17 keyword and 9 group-search wordings (it matches loosely and ranks ads), while Google
# found every confirmed lead. Back on every scan anyway (Hughie, 2026-11-10).
FB_SEARCH = True
FB_QUERIES = ["cho em hỏi cửa cuốn Cần Thơ", "ai biết chỗ làm cửa cuốn", "xin giá cửa cuốn", "nhà em cần làm cửa cuốn",
              "cho mình hỏi cửa nhôm kính", "cần tìm thợ làm cửa kéo", "sửa cửa cuốn Cần Thơ",
              "cửa cuốn Vĩnh Long", "cửa cuốn An Giang",
              # 2026-11-16: a 25 x 4 m kính cường lực ask never said "cửa" and was missed
              "cần làm kính cường lực", "tìm đơn vị làm kính cường lực"]
# Facebook posts that can't be a door or house-building ask: skip them before Claude reads anything.
# "cửa hàng" / "cửa tiệm" (shop) is in every ad, not a door.
MAYBE_LEAD = re.compile(r"cửa(?! hàng| tiệm)|nhôm|kính|xingfa|xây|nhà thầu|hoàn thiện|sửa nhà|thi công", re.I)
# Local groups that produced leads on 2026-11-08. The account must join a group to comment in it.
FB_GROUPS = ["honghotcantho123", "498837658586238", "xaydungcantho", "tldcantho",
             "HoiXayDungVinhLong", "2951555015114495", "3398744820387925"]
# Groups are read newest-first, not searched: group search for "cửa" ranked months-old seller
# posts first and matched "cửa hàng", so every scan re-read the same posts (2026-11-13 test).
# A busy group posts ~13 times in a few hours: scroll further to cover the 6 h between scans.
FEED_SCROLLS = 8

# Google syntax. Each query = 2 Firecrawl credits. Old and post-2025-merger province names
# both appear in posts. Buyer phrases only; sellers write "báo giá", "cần lắp…?" as hooks.
# No -"bên em" / -hotline exclusions: Google indexes the comments, and a real buyer's post fills
# up with sellers replying "bên em…", so excluding them halved the leads (2026-11-10 audit).
# Google reads only the first 32 words of a query, so each stays under that (checked below).
ASK = '("cho em hỏi" OR "ai biết" OR "chỗ nào" OR "xin giá" OR "cần mua")'
FIX = '("sửa" OR "thay" OR "kẹt" OR "lưu điện")'
QUERIES = [
    f'site:facebook.com "cửa cuốn" {ASK} ("Cần Thơ" OR "Hậu Giang" OR "Sóc Trăng")',
    f'site:facebook.com "cửa cuốn" {ASK} ("Vĩnh Long" OR "Trà Vinh" OR "Bến Tre")',
    f'site:facebook.com "cửa cuốn" {ASK} ("An Giang" OR "Long Xuyên" OR "Kiên Giang" OR "Rạch Giá")',
    f'site:facebook.com "cửa cuốn" {ASK} ("Đồng Tháp" OR "Cao Lãnh" OR "Tiền Giang" OR "Mỹ Tho")',
    f'site:facebook.com "cửa cuốn" {ASK} ("Cà Mau" OR "Bạc Liêu")',
    f'site:facebook.com ("cửa kéo" OR "cửa xếp") {ASK} ("Cần Thơ" OR "Hậu Giang" OR "Sóc Trăng")',
    f'site:facebook.com ("cửa kéo" OR "cửa xếp") {ASK} ("Vĩnh Long" OR "Trà Vinh" OR "An Giang" OR "Đồng Tháp")',
    f'site:facebook.com ("cửa kéo" OR "cửa xếp") {ASK} ("Bạc Liêu" OR "Cà Mau" OR "Kiên Giang" OR "Tiền Giang")',
    f'site:facebook.com ("cửa nhôm" OR "cửa kính") {ASK} ("Cần Thơ" OR "Vĩnh Long" OR "Sóc Trăng")',
    f'site:facebook.com ("cửa nhôm" OR "cửa kính") {ASK} ("An Giang" OR "Đồng Tháp" OR "Trà Vinh" OR "Bạc Liêu")',
    # repairs: near Cần Thơ only
    f'site:facebook.com ("cửa cuốn" OR "cửa kéo") {FIX} ("cho em hỏi" OR "ai biết" OR "chỗ nào") ("Cần Thơ" OR "Cái Răng" OR "Ninh Kiều")',
    f'site:facebook.com ("cửa cuốn" OR "cửa kéo") {FIX} ("cho em hỏi" OR "ai biết" OR "chỗ nào") ("Vĩnh Long" OR "Bình Minh" OR "Ngã Bảy")',
]

SYSTEM = """You screen social posts and web search results for Hưng Thành Phát (HTP), a family door workshop in Cần Thơ. HTP makes, installs and repairs cửa cuốn (roller shutters, incl. motor, remote, lưu điện, nan), cửa kéo / cửa xếp (folding gates), cửa nhôm kính (aluminium-glass doors, Xingfa etc.) and kính cường lực (tempered-glass shopfronts, vách kính, glass doors and partitions).

Every lead you keep becomes a public comment with the owner's phone number and a call he has to take, so precision matters more than volume: keep a post only if you would bet that a real person wants this job done and HTP could do it. Returning no leads is a normal outcome.

Keep, in this order of value:
1. loai "lắp mới" or "hỏi báo giá": a person wants a new cửa cuốn, cửa kéo / cửa xếp, cửa nhôm kính or kính cường lực made, installed or replaced, or asks for a price, quote or a good place to get one. Anywhere in ĐBSCL: Cần Thơ, Hậu Giang, Sóc Trăng, Vĩnh Long, Trà Vinh, Bến Tre, An Giang, Kiên Giang, Đồng Tháp, Tiền Giang, Bạc Liêu, Cà Mau (old and post-2025-merger names both count).
2. loai "sửa chữa": one of these doors needs repair (stuck, motor, remote, lưu điện, bent nan…), ONLY within about 40 km of Cần Thơ city: Cần Thơ's districts (Ninh Kiều, Cái Răng, Bình Thủy, Ô Môn, Thốt Nốt, Phong Điền, Thới Lai, Cờ Đỏ, Vĩnh Thạnh); Châu Thành, Châu Thành A, Ngã Bảy, Phụng Hiệp (old Hậu Giang); Vĩnh Long city, Long Hồ, Bình Minh, Bình Tân, Trà Ôn; Lấp Vò, Lai Vung. A post that only says "Cần Thơ" counts as near. A repair anywhere else, or with no location you can place, is left out.
3. loai "xây/sửa nhà": a homeowner in ĐBSCL asking for a builder, building costs or finishing work for their own house (they will need doors soon). Lowest value: keep only clear first-person asks.

Leave out: anyone selling or advertising (door companies, contractors and workers offering services, "nhận thi công", "bên em chuyên", "chốt đơn", competitor replies quoted in the text), people selling used doors (a person wanting to BUY a used door is a lead), job posts, rentals and real-estate listings, news, blogs and SEO pages, anything outside ĐBSCL, and posts older than 14 days. A place in the group name, the text or the poster's name (e.g. "PQ" = Phú Quốc) counts. An install or quote ask that names no place at all is kept with khu_vuc "không rõ" (Hughie, 2026-11-16: a 25 x 4 m glass-front ask had none; HTP's comment names Cần Thơ, so a buyer too far away won't call); one placed outside ĐBSCL is left out.

Facebook posts give "group · poster · đăng dd/mm/yyyy" as the title and the post text as the description. Results marked (google) are Google previews: the title is the post itself, but the snippet often carries OTHER posts and comments from the same page, and the date is usually missing. Judge a (google) result from its title, using the snippet only where it clearly continues the title, and keep it whenever it may be a lead: every (google) lead is re-read from the real post and judged again here before anyone sees it.

Posts whose title starts with "(người quen: …)" come from someone HTP follows because they bring building work. Their ask for a client counts like anyone's; when it names no place, use the area in the brackets for khu_vuc and uu_tien. Their own adverts are still left out.

uu_tien: "cao" = lắp mới / hỏi báo giá in Cần Thơ or within about 60 km (old Hậu Giang and Sóc Trăng, Vĩnh Long, Sa Đéc / Lai Vung / Lấp Vò, Long Xuyên); "vừa" = lắp mới / hỏi báo giá elsewhere in ĐBSCL, or a repair near Cần Thơ; "thấp" = xây/sửa nhà, or an ask with khu_vuc "không rõ".

trich_dan: the words in the post that show the ask, copied exactly, at most about 120 characters, so a person can check the lead at a glance.

nguoi (separate from leads, any post may count): Facebook posters worth following because they could keep sending HTP door and glass work: nhà thầu / cai thầu xây dựng, thợ xây / thợ hồ teams, kiến trúc sư, thiết kế / thi công nội thất, môi giới nhà đất, and people who find contractors for an owner ("nhờ mình tìm"). Only people working in ĐBSCL or naming no place (a place outside ĐBSCL rules them out), only posts that name a poster, never door, shutter, aluminium or glass sellers (competitors), never one-off homeowners, never posts marked "(người quen: …)". At most 5, the likeliest to send repeat work first; none is a normal outcome. vai_tro: their role in a few Vietnamese words; khu_vuc: where they work; ly_do: one Vietnamese line on why they could send HTP work."""

SCHEMA = {
    "type": "object",
    "properties": {"leads": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "loai": {"type": "string", "enum": ["lắp mới", "hỏi báo giá", "sửa chữa", "xây/sửa nhà"]},
            "san_pham": {"type": "string"},
            "khu_vuc": {"type": "string"},
            "dang_luc": {"type": "string", "description": "when it was posted, if visible; else 'không rõ'"},
            "uu_tien": {"type": "string", "enum": ["cao", "vừa", "thấp"]},
            "tom_tat": {"type": "string", "description": "one line in Vietnamese: what they want"},
            "trich_dan": {"type": "string"},
        },
        "required": ["id", "loai", "san_pham", "khu_vuc", "dang_luc", "uu_tien", "tom_tat", "trich_dan"],
        "additionalProperties": False,
    }}, "nguoi": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "integer"}, "vai_tro": {"type": "string"},
                       "khu_vuc": {"type": "string"}, "ly_do": {"type": "string"}},
        "required": ["id", "vai_tro", "khu_vuc", "ly_do"],
        "additionalProperties": False,
    }}},
    "required": ["leads", "nguoi"],
    "additionalProperties": False,
}

NOTIFS = OUT / "notifs.json"
NOTIF_EVERY = 30 * 60  # one notifications-page load: a reply from a buyer shouldn't wait for the 6 h scan
# Notifications worth a ping: someone answered or tagged the account. The 2026-11-11 probe saw
# group_comment ("X replied to your comment") and group_post_mention ("X tagged you"); the rest was
# 38 group_r2j_approved ("Welcome to …") plus account notices.
TALK = re.compile(r"comment|reply|mention|tag|answer", re.I)
# Mass tags aren't talking to HTP: "@followers" / "@everyone" in a page or group, and Facebook's own
# "highlighted a comment for you" nudge. All 9 pings on 2026-11-16 were these (Hughie: stop them).
BROADCAST = re.compile(r"những người theo dõi khác|other followers|gắn thẻ mọi người|tagged everyone"
                       r"|nêu bật một bình luận|highlighted a comment", re.I)

DOT = {"cao": "🔴", "vừa": "🟡", "thấp": "⚪"}
NO_PHONE = "<SỐ ĐIỆN THOẠI>"


def env(name: str, *files: str, required: bool = True) -> str:
    if os.environ.get(name):
        return os.environ[name]
    for f in files:
        p = ROOT / f
        if p.exists():
            for line in p.read_text(encoding="utf-8-sig").splitlines():
                if line.startswith(name + "="):
                    return line.split("=", 1)[1].strip()
    if required:
        raise RuntimeError(f"{name} not set (env or {', '.join(files)})")
    return ""


def load(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def tg(method: str, fields: dict):
    req = urllib.request.Request(f"https://api.telegram.org/bot{notify.token()}/{method}",
                                 json.dumps(fields).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=45))["result"]


def search(query: str, key: str) -> list[dict] | None:
    """None when the query failed (e.g. Firecrawl out of credits), so the summary can say so."""
    body = json.dumps({"query": query, "limit": 10, "tbs": "qdr:w", "country": "vn", "lang": "vi"}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/search", body,
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in (1, 2):
        try:
            return (json.load(urllib.request.urlopen(req, timeout=90)).get("data") or {}).get("web") or []
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 1:  # Firecrawl rate limit: wait it out once
                time.sleep(30)
                continue
            print(f"  search failed: {query[:60]}… ({e})")
        except Exception as e:  # one bad query shouldn't kill the run
            print(f"  search failed: {query[:60]}… ({e})")
        return None


def norm(url: str) -> str:
    u = urlsplit(url)
    return f"{u.netloc.removeprefix('www.').removeprefix('m.')}{u.path.rstrip('/')}"


def same_post(r: dict) -> str:
    """A key for the post's own text, so one ask cross-posted in several groups counts once
    (2026-11-10/11: a Bạc Liêu cửa xếp ask came 3 times, from 3 groups, after HTP had already
    commented on the first). '' for an unread Google preview (its snippet isn't the post's text)
    or a text too short to tell apart."""
    if r.get("src") == "google" and not r.get("verified"):
        return ""
    text = re.sub(r"\W+", "", (r.get("description") or "").lower())
    return "text:" + text[:80] if len(text) >= 30 else ""


def classify(results: list[dict]) -> tuple[list[dict], list[dict]]:
    """(leads, people in the trade worth following)."""
    lines = [f"[{i}] {'(google) ' if r.get('src') == 'google' and not r.get('verified') else ''}"
             f"{r.get('title', '')} | {r['url']} | {(r.get('description') or '')[:700]}"
             for i, r in enumerate(results)]
    # Sonnet through OpenRouter, on the CRM's key (Hughie, 13/12: the Anthropic API credits ran out under Opus).
    body = json.dumps({
        "model": "anthropic/claude-sonnet-5.5",
        "max_tokens": 16000,
        "reasoning": {"effort": "high"},
        "response_format": {"type": "json_schema", "json_schema": {"name": "leads", "strict": True, "schema": SCHEMA}},
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": f"Today is {date.today():%A %d %B %Y}.\n\n" + "\n".join(lines)}],
    }).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body, {
        "Authorization": f"Bearer {env('OPENROUTER_API_KEY', '.env', 'product/htp-crm/.env')}",
        "Content-Type": "application/json"})
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:  # the body says why (402 = out of OpenRouter credits)
        raise RuntimeError(f"OpenRouter {e.code}: {e.read().decode(errors='replace')[:300]}") from None
    choice = (resp.get("choices") or [{}])[0]
    if choice.get("finish_reason") != "stop":
        raise RuntimeError(f"Claude stopped early ({choice.get('finish_reason')} {resp.get('error', '')}); nothing marked seen")
    out = json.loads(choice["message"]["content"])
    leads = [{**lead, "url": results[lead["id"]]["url"], "src": results[lead["id"]].get("src", ""),
              "fp": same_post(results[lead["id"]])}
             for lead in out["leads"] if 0 <= lead["id"] < len(results)]
    people = [{**n, "actor": results[n["id"]]["actor"], "post": results[n["id"]]["url"]}
              for n in out["nguoi"] if 0 <= n["id"] < len(results) and results[n["id"]].get("actor")]
    return leads, people[:5]


def verify(leads: list[dict]) -> list[dict]:
    """Google leads on Facebook: read the real post and judge it again on its own text.
    Google's snippet of a Facebook page mixes in other posts from that page (2026-11-10: 8 of 9
    Google leads pointed at an unrelated post), so an unread one is never sent."""
    check = [x for x in leads if x.get("src") == "google" and "facebook.com" in x["url"]]
    if not check:
        return leads
    if not fb_browser.AVAILABLE:
        return [x for x in leads if x not in check]
    real = fb_browser.read_posts([x["url"] for x in check])
    redo = [{**real[x["url"]], "src": "google", "verified": True} for x in check if x["url"] in real]
    kept = classify(redo)[0] if redo else []
    print(f"google leads re-read on Facebook: {len(check)} -> {len(redo)} readable -> {len(kept)} real")
    return [x for x in leads if x not in check] + kept


def fb_groups() -> list[str]:
    """Groups to search inside: the original list plus the 10 best joined with fb_groups.py (a page load each)."""
    joined = [g for g in load(OUT / "groups.json", {}).values() if (g.get("join") or {}).get("state") in ("joined", "member")]
    joined.sort(key=lambda g: -g.get("score", 0))
    return list(dict.fromkeys(FB_GROUPS + [g["url"].rstrip("/").rsplit("/", 1)[-1] for g in joined[:10]]))


def comment_text(phone: str) -> str:
    """The whole comment, every time: proof + one call to action (Hughie, 2026-11-16)."""
    return (f"Dạ bên em Hưng Thành Phát, xưởng cửa gia đình ở Bình Thủy, Cần Thơ, làm từ 2005, hơn 500 công trình "
            f"khắp miền Tây. Anh/chị gọi {''.join(phone.split()) or NO_PHONE} để bên em tư vấn, báo giá ạ.")


def person_card(p: dict) -> str:
    note = f" (nút Theo dõi: {p['follow_note']})" if p.get("follow_note") else ""
    return (f"👤 Người trong ngành: {p['name']}\n{p['vai_tro']} · {p['khu_vuc']}\n{p['ly_do']}\n"
            f"Bài: {p['post']}\nTrang: {p['url']}\n\n"
            f"Đã tự theo dõi{note}: bot đọc bài mới của họ mỗi lần quét. Bấm ❌ nếu không đúng người.")


def card(x: dict) -> str:
    quote = f"«{x['trich_dan']}»\n" if x.get("trich_dan") else ""
    return (f"{DOT[x['uu_tien']]} {x['tom_tat']}\n{quote}{x['loai']} · {x['san_pham']} · {x['khu_vuc']} · {x['dang_luc']}\n"
            f"{x['url']}\n\n💬 Bình luận sẽ đăng:\n{x['reply']}")


def scan(post: bool = True, force_google: bool = False, facebook: bool = True) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    seen, state, pending, people = load(SEEN, {}), load(STATE, {}), load(PENDING, {}), load(PEOPLE, {})
    results, alerts = [], []
    fb_note, google_note = "Facebook bỏ qua", "Google chưa tới lượt"

    if facebook and FB_SEARCH and fb_browser.AVAILABLE:
        watch = sorted((p for p in people.values() if p["state"] == "theo_doi"),
                       key=lambda p: p.get("read_last", 0))[:WATCH_MAX]
        try:
            posts = (fb_browser.collect([fb_browser.search_url(q) for q in FB_QUERIES]) +
                     fb_browser.collect([fb_browser.group_feed_url(g) for g in fb_groups()], scrolls=FEED_SCROLLS) +
                     (fb_browser.collect([p["url"] for p in watch], scrolls=2) if watch else []))
            by_url = {p["url"]: p for p in watch}
            for p in posts:  # a followed person's own post: tell the filter who they are
                if w := by_url.get(p.get("from")):
                    p["title"] = f"(người quen: {w['vai_tro']}, {w['khu_vuc']}) {p['title']}"
            for p in watch:
                p["read_last"] = time.time()
            # Business Pages are sellers, not buyers; posts without a door/building word can't be leads.
            kept = [p for p in posts if not p.get("by_page") and MAYBE_LEAD.search(p["description"])]
            results += [{**p, "src": "facebook"} for p in kept]
            print(f"facebook: {len(posts)} posts ({len(watch)} followed people read), {len(kept)} worth reading")
            fb_note = f"Facebook {len(posts)} bài" + (f" ({len(watch)} người quen)" if watch else "")
        except fb_browser.NotLoggedIn:
            fb_note = "Facebook bị đăng xuất"
            alerts.append("⚠️ Lead scout: Facebook bị đăng xuất / checkpoint. Mở Facebook trên điện thoại "
                          "của tài khoản HTP để xử lý, rồi chạy lại fb_browser.py login trên máy tính.")
    else:
        print("facebook: skipped")

    google_due = force_google or time.time() - state.get("google_last", 0) > GOOGLE_EVERY
    if google_due:
        key = env("FIRECRAWL_API_KEY", "tools/firecrawl/.env")
        hits = [search(q, key) for q in QUERIES]
        found = [{**r, "src": "google"} for h in hits for r in h or []]
        failed = sum(h is None for h in hits)
        print(f"google: {len(found)} results, {failed} queries failed")
        google_note = f"Google {len(found)} kết quả" + (f" ({failed}/{len(QUERIES)} truy vấn lỗi)" if failed else "")
        results += found

    fresh, batch, copies = [], set(), 0
    for r in results:
        k, t = norm(r.get("url", "")), same_post(r)
        if not r.get("url") or k in seen or k in batch:
            continue
        batch.add(k)
        if t and (t in seen or t in batch):  # same text as a post already read: a cross-post
            copies += 1
            continue
        if t:
            batch.add(t)
        fresh.append(r)
    print(f"{len(fresh)} new, {copies} copies of posts already read")
    save(OUT / "last_batch.json", fresh)  # what Claude read, to audit what it turned down

    phone = env("HTP_LEAD_PHONE", "htp-agency/.env", required=False)
    leads, sent = [], {p.get("fp") for p in pending.values()} - {"", None}
    found_leads, found_people = classify(fresh) if fresh else ([], [])
    new_people = []
    for n in found_people:  # suggested once each: a person already followed or dropped never comes back
        a = n["actor"]
        if a["id"] not in people:
            people[a["id"]] = {**a, "vai_tro": n["vai_tro"], "khu_vuc": n["khu_vuc"], "ly_do": n["ly_do"],
                               "post": n["post"], "state": "cho", "found": f"{datetime.now():%Y-%m-%d %H:%M}"}
            new_people.append(people[a["id"]])
    for x in verify(found_leads):
        x.update(reply=comment_text(phone), status="cho", found=f"{datetime.now():%Y-%m-%d %H:%M}")
        x["lid"] = hashlib.sha1(norm(x["url"]).encode()).hexdigest()[:10]
        # Never send a lead twice: not the same URL, nor the same post text from another group
        # (a Google lead's text is only known once verify() has read it, so check it here too).
        if x["lid"] in pending or (x["fp"] and (x["fp"] in sent or x["fp"] in seen)):
            continue
        if x["fp"]:
            sent.add(x["fp"])
            batch.add(x["fp"])
        pending[x["lid"]] = x
        leads.append(x)

    seen.update({k: f"{date.today()}" for k in batch})
    state["scan_last"] = time.time()
    if google_due:
        state["google_last"] = time.time()
    save(SEEN, seen), save(STATE, state), save(PENDING, pending), save(PEOPLE, people)
    with (OUT / f"{date.today():%Y-%m-%d}.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.now():%H:%M} — {len(leads)} lead / {len(fresh)} bài mới\n\n"
                + "\n\n".join(card(x) for x in leads) + "\n")

    order = ["lắp mới", "hỏi báo giá", "sửa chữa", "xây/sửa nhà"]
    leads.sort(key=lambda x: (list(DOT).index(x["uu_tien"]), order.index(x["loai"]) if x["loai"] in order else 9))
    for x in leads:
        print("\n" + card(x))
    print(f"\n{len(leads)} leads: " + ", ".join(f"{t} {sum(x['loai'] == t for x in leads)}" for t in order)
          + " | from " + ", ".join(f"{s} {sum(x.get('src') == s for x in leads)}" for s in ("facebook", "google")))
    if not post:
        return
    # Followed straight away, no tap (Hughie, 2026-11-16); also anyone a --no-post test scan left waiting.
    for p in [p for p in people.values() if p["state"] == "cho"]:
        p["follow"], p["follow_note"] = fb_browser.follow(p["url"])
        p["state"], p["handled"] = "theo_doi", f"{datetime.now():%Y-%m-%d %H:%M} tự động"
        if p not in new_people:
            new_people.append(p)
    save(PEOPLE, people)
    cfg = json.loads(notify.CONFIG.read_text(encoding="utf-8"))
    where = {"chat_id": cfg["chat_id"], "message_thread_id": cfg["topics"]["leads"],
             "link_preview_options": {"is_disabled": True}}
    for text in alerts:
        tg("sendMessage", {**where, "text": text})
    # Every scan reports, even with no leads, so silence means the bot is down (Hughie, 2026-11-10).
    tg("sendMessage", {**where, "text": f"🔎 Quét {datetime.now():%H:%M}: {fb_note} · {google_note} · "
                                        f"{len(fresh)} bài mới → " + (
                                            f"🎯 {len(leads)} khách đang hỏi. Đọc kỹ rồi bấm ✅ để đăng bình luận, ❌ để bỏ."
                                            if leads else "chưa có khách mới.")
                                        + (f" 👤 Đã theo dõi {len(new_people)} người trong ngành." if new_people else "")})
    for x in leads:
        tg("sendMessage", {**where, "text": card(x), "reply_markup": {"inline_keyboard": [[
            {"text": "✅ Đăng", "callback_data": f"ok:{x['lid']}"},
            {"text": "❌ Bỏ", "callback_data": f"no:{x['lid']}"}]]}})
    for p in new_people:
        tg("sendMessage", {**where, "text": person_card(p), "reply_markup": {"inline_keyboard": [[
            {"text": "❌ Bỏ, thôi đọc bài", "callback_data": f"nf:{p['id']}"}]]}})


def check_notifications(send) -> None:
    """Telegram each new reply to, or tag of, the HTP account (Hughie, 2026-11-11). Every NOTIF_EVERY."""
    state = load(NOTIFS, {"last": 0, "seen": []})
    if time.time() - state["last"] < NOTIF_EVERY or not fb_browser.AVAILABLE:
        return
    state["last"] = time.time()
    save(NOTIFS, state)  # first: a failed page load waits for the next slot instead of retrying every loop
    new = [n for n in fb_browser.notifications() if n["id"] not in state["seen"] and TALK.search(n["type"])
           and not BROADCAST.search(n["text"]) and time.time() - n["time"] < 3 * 86400]
    print(f"{datetime.now():%H:%M} notifications: {len(new)} new replies/tags")
    for n in sorted(new, key=lambda n: n["time"]):
        send(f"💬 Có người trả lời / nhắc HTP trên Facebook ({datetime.fromtimestamp(n['time']):%H:%M %d/%m}):\n"
             f"{n['text']}\n{n['url']}")
        state["seen"].append(n["id"])
        save(NOTIFS, {**state, "seen": state["seen"][-500:]})


def handle(cq: dict, chat_id: int) -> None:
    msg = cq.get("message") or {}
    if msg.get("chat", {}).get("id") != chat_id:
        return
    action, _, lid = (cq.get("data") or "").partition(":")
    x = load(PENDING, {}).get(lid)

    def answer(text: str, alert: bool = False) -> None:
        # A tap that waited while the bot was busy can't be answered any more (400); the action still goes ahead.
        try:
            tg("answerCallbackQuery", {"callback_query_id": cq["id"], "text": text, "show_alert": alert})
        except Exception:
            pass

    if action in ("fo", "nf"):  # a person card: follow them and read their timeline every scan, or drop them
        people = load(PEOPLE, {})
        p = people.get(lid)
        # ❌ also works on someone already followed automatically: the bot stops reading their timeline.
        if not p or p["state"] == "bo" or (action == "fo" and p["state"] != "cho"):
            return answer("Người này đã xử lý rồi.")
        who = cq.get("from", {}).get("first_name", "?")
        if action == "nf":
            answer("Đã bỏ.")
            p["state"], tail = "bo", f"❌ Bỏ qua ({who})"
        else:
            answer("Đang theo dõi…")
            # Their public posts are read either way; a failed Follow only keeps them out of the account's feed.
            p["follow"], note = fb_browser.follow(p["url"])
            p["state"] = "theo_doi"
            tail = f"👤 Theo dõi {datetime.now():%H:%M} ({who}): bot đọc bài mới của họ mỗi lần quét" + (
                f". Nút Theo dõi: {note}" if note else "")
        p["handled"] = f"{datetime.now():%Y-%m-%d %H:%M} {who}"
        save(PEOPLE, people)
        tg("editMessageText", {"chat_id": chat_id, "message_id": msg["message_id"],
                               "text": msg.get("text", "") + "\n\n" + tail, "link_preview_options": {"is_disabled": True}})
        return
    if not x or x["status"] != "cho":
        return answer("Lead này đã xử lý rồi.")
    who = cq.get("from", {}).get("first_name", "?")
    text = msg.get("text", "").split("\n\n⚠️")[0]  # the card without an earlier failure note
    keep_buttons = False
    if action == "no":
        answer("Đã bỏ.")
        x["status"], tail = "bo", f"❌ Bỏ qua ({who})"
    elif not text.endswith("\n" + x["reply"]):  # the comment changed after this card was sent
        return answer("Tin này đã cũ, bình luận đã được sửa. Bấm ở tin mới nhất của lead này.", alert=True)
    elif NO_PHONE in x["reply"]:
        return answer("Chưa cài HTP_LEAD_PHONE.", alert=True)
    else:
        answer("Đang đăng…")
        # Join whatever group the post needs (Hughie, 2026-11-10): no daily cap here, each join is one approved lead.
        ok, why, joined = fb_browser.comment(x["url"], x["reply"], may_join=True)
        if joined and joined != "member":
            groups_tool.record(x["url"], joined, why)
        if ok:
            x["status"], tail = "da_dang", f"✅ Đã đăng {datetime.now():%H:%M} ({who})"
        else:  # stays "cho" with its buttons: fix the cause, then tap ✅ again
            x["note"], keep_buttons = why, True
            tail = f"⚠️ {datetime.now():%H:%M} chưa đăng được: {why}. Bấm ✅ lại sau, hoặc mở link đăng tay."
    x["handled"] = f"{datetime.now():%Y-%m-%d %H:%M} {who}"
    pending = load(PENDING, {})  # reload: a scan may have saved new leads while this tap was posting
    pending[lid] = x
    save(PENDING, pending)
    fields = {"chat_id": chat_id, "message_id": msg["message_id"], "text": text + "\n\n" + tail,
              "link_preview_options": {"is_disabled": True}}
    if keep_buttons:
        fields["reply_markup"] = msg.get("reply_markup")
    tg("editMessageText", fields)


def bot() -> None:
    env("HTP_LEAD_PHONE", "htp-agency/.env")  # refuse to start without the number
    cfg = json.loads(notify.CONFIG.read_text(encoding="utf-8"))
    chat_id = cfg["chat_id"]
    offset = None
    print(f"{datetime.now():%H:%M} lead bot up: scan every {EVERY // 3600}h, listening for taps")
    while True:
        if time.time() - load(STATE, {}).get("scan_last", 0) >= EVERY:
            try:
                scan()
            except Exception as e:
                print(f"scan failed: {e}")
                # Wait for the next slot instead of retrying: a retry would re-spend Google credits.
                save(STATE, {**load(STATE, {}), "scan_last": time.time()})
                try:
                    tg("sendMessage", {"chat_id": chat_id, "message_thread_id": cfg["topics"]["leads"],
                                       "text": f"⚠️ Lead scout lỗi, thử lại sau 6 tiếng: {e}"})
                except Exception:
                    pass
        try:  # approved profile posts whose time has come (fb_posts.py), reported to the Writer topic
            fb_posts.post_due(lambda text: tg("sendMessage", {"chat_id": chat_id, "text": text,
                                                              "message_thread_id": cfg["topics"]["writer"]}))
        except Exception as e:
            print(f"{datetime.now():%H:%M} scheduled post failed: {e}")
        try:  # replies to HTP's comments and tags, to the Leads topic
            check_notifications(lambda text: tg("sendMessage", {
                "chat_id": chat_id, "text": text, "message_thread_id": cfg["topics"]["leads"],
                "link_preview_options": {"is_disabled": True}}))
        except Exception as e:
            print(f"{datetime.now():%H:%M} notifications failed: {e}")
        try:
            updates = tg("getUpdates", {"offset": offset, "timeout": 30})
        except Exception as e:
            print(f"telegram: {e}")
            time.sleep(30)
            continue
        for u in updates:
            offset = u["update_id"] + 1
            if "callback_query" in u:
                try:
                    handle(u["callback_query"], chat_id)
                except Exception as e:
                    body = e.read().decode(errors="replace")[:200] if isinstance(e, urllib.error.HTTPError) else ""
                    print(f"{datetime.now():%H:%M} tap failed: {e} {body}")


if __name__ == "__main__":
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "bot":
        bot()
    elif cmd == "scan":
        scan(post="--no-post" not in sys.argv, force_google="--google" in sys.argv, facebook="--no-fb" not in sys.argv)
    else:
        sys.exit(__doc__)

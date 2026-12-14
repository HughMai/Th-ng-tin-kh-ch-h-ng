"""Facebook ads, followed every morning: Meta's numbers, the Page inbox and the CRM.
Plus a ping to Hughie's Telegram bot for every new Messenger message, so he can answer at once.

    python3 meta_daily.py [--dry-run] [meta.env]   # post to the "📘 Facebook Ads" topic (--dry-run: print it)
    python3 meta_daily.py --ping [meta.env]        # cron, every minute: ping @BaoBei09bot about new messages

1. Meta: every campaign that is on or spent in the last 7 days, on every ad account the token sees
   (FB_AD_ACCOUNT first; any other account is flagged): yesterday and 7 days of spend,
   Messenger chats started and cost per chat, per ad; and what stops one running (on with no
   live ad, an ad rejected or with issues, on but nothing spent yesterday, ending soon), or what
   wastes it (shown to the whole country).
2. Page inbox: every Messenger thread a customer wrote in over the last 7 days: how long they
   waited for a person, the number they left, and what the CRM has for them (báo giá, chốt).
   Read from the inbox because the CRM's /fb/webhook only hears people with a role on the
   HTP Automation app until it gets pages_messaging Advanced Access (Session 101).
Read-only: it changes nothing in Meta or the CRM. Stdlib only; runs on the VPS host from
/etc/cron.d/htp-meta-ads at 00:05 UTC (07:05 VN). Settings: meta.env beside this file (README).
"""
import json
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

GRAPH = "https://graph.facebook.com/v21.0/"  # same version as htp/ads/meta_launch_hunonic.py
VN = timezone(timedelta(hours=7))
CHAT = "onsite_conversion.messaging_conversation_started_7d"
PROMISE = timedelta(minutes=15)  # the reply time the Page promises (product/htp-crm/messenger.py handoff)
AUTO = timedelta(seconds=30)  # shortcut: a Page message this soon after the customer's is an auto-reply, not a person; revisit if a person ever answers that fast
PHONE = re.compile(r"(?<!\d)(\+?84|0)((?:[ .\-]?\d){9,10})(?!\d)")  # as product/htp-crm/messenger.py
RECENT = timedelta(hours=6)  # pings skip messages older than this (after a long outage the morning report still lists them)


def graph(path, tok, **params):
    url = GRAPH + path + "?" + urllib.parse.urlencode({**params, "access_token": tok})
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        err = json.load(e).get("error", {})
        hint = " → token dead: put a new FB_USER_TOKEN in /opt/ads-review/meta.env" if err.get("code") == 190 else ""
        raise RuntimeError(f"Meta {path.split('/')[-1]}: {err.get('message')} (code {err.get('code')}){hint}") from None
    # shortcut: first page only (the limit= on each call); page through if HTP runs 200+ ads or 50+ chats a week
    return out.get("data", out)


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def vnd(v):
    v = float(v or 0)
    if v >= 1e6:
        return "₫" + f"{v / 1e6:.2f}".rstrip("0").rstrip(".").replace(".", ",") + "tr"
    return f"₫{max(1, round(v / 1000))}k" if v else "₫0"


def dur(td):
    m = int(td.total_seconds() // 60)
    return f"{m}m" if m < 60 else f"{m // 60}h{m % 60:02d}m" if m < 1440 else f"{m // 1440}d{m % 1440 // 60}h"


def money_line(spend, n):
    return f"{vnd(spend)} · {n} chat{'' if n == 1 else 's'}" + (f" · {vnd(spend / n)}/chat" if n else "")


def norm(phone):
    d = re.sub(r"\D", "", phone or "")
    return "0" + d[2:] if d.startswith("84") and len(d) in (11, 12) else d


def find_phone(text):
    m = PHONE.search(text or "")
    return norm("0" + re.sub(r"\D", "", m.group(2))) if m else ""


def chats(row):
    return int(next((a["value"] for a in row.get("actions", []) if a["action_type"] == CHAT), 0))


def total(rows):
    return sum(float(r["spend"]) for r in rows), sum(map(chats, rows))


def meta_part(tok, acct, now):
    """Lines per campaign, and 7-day (spend, chats) for the funnel."""
    camps = graph(f"{acct}/campaigns", tok, fields="name,effective_status,start_time,stop_time,daily_budget", limit=100)
    sets = graph(f"{acct}/adsets", tok, fields="campaign_id,effective_status,daily_budget,end_time,targeting", limit=200)
    ads = graph(f"{acct}/ads", tok, fields="name,campaign_id,effective_status", limit=500)
    day, week = (graph(f"{acct}/insights", tok, level="ad", date_preset=p, fields="campaign_id,ad_name,spend,actions",
                       limit=500) for p in ("yesterday", "last_7d"))
    out, all_week = [], []
    for c in camps:
        on = c["effective_status"] == "ACTIVE"
        mine = [a for a in ads if a["campaign_id"] == c["id"]]
        w = sorted((r for r in week if r["campaign_id"] == c["id"]), key=lambda r: -float(r["spend"]))
        if not on and not w:
            continue
        y = [r for r in day if r["campaign_id"] == c["id"]]
        all_week += w
        on_sets = [s for s in sets if s["campaign_id"] == c["id"] and s["effective_status"] == "ACTIVE"]
        budget = int(c.get("daily_budget") or 0) or sum(int(s.get("daily_budget") or 0) for s in on_sets)
        ends = [ts(x) for x in [c.get("stop_time")] + [s.get("end_time") for s in on_sets] if x]
        out += ["", c["name"] + ("" if on else " (off)") + (f" · {vnd(budget)}/day" if on and budget else "")
                + (f" · ends {min(ends).astimezone(VN):%d/%m}" if on and ends else ""),
                "Yesterday: " + money_line(*total(y)), "7 days: " + money_line(*total(w))]
        out += [f"• {r['ad_name']}: " + money_line(*total([r])) for r in w]
        live = [a for a in mine if a["effective_status"] == "ACTIVE"]
        review = [a for a in mine if a["effective_status"] in ("PENDING_REVIEW", "IN_PROCESS")]
        if on and not live:
            out.append("⏳ Its ads are still in Meta's review." if review else
                       "🚩 On, but no ad in it is live, so it can't spend. Publish its ad or turn it off.")
        elif on and not total(y)[0] and ts(c["start_time"]) < now - timedelta(days=1):
            out.append("🚩 On, but nothing spent yesterday. If it was on all day, check delivery in Ads Manager.")
        out += [f"🚩 {a['name']}: {a['effective_status'].lower().replace('_', ' ')}"
                for a in mine if a["effective_status"] in ("DISAPPROVED", "WITH_ISSUES")]
        if on and any(s.get("targeting", {}).get("geo_locations", {}).get("countries") for s in on_sets):
            out.append("🚩 Shown to the whole country. Set the location to 20 km around the workshop.")  # the 5/12 boost
        if on and ends and min(ends) - now < timedelta(days=2):
            out.append(f"⏰ Ends {min(ends).astimezone(VN):%d/%m %H:%M}. Extend it, or let it stop?")
    return out, total(all_week)


def meta_all(tok, home, now):
    """meta_part for every ad account the token sees, HTP's own first. Another account's campaigns get a 🚩
    (a 5/12 boost ran from a personal account this report didn't read), and its failure only costs its own lines."""
    names = {a["id"]: a.get("name") or a["id"] for a in graph("me/adaccounts", tok, fields="name", limit=50)}
    me = names.get(home, home)
    out, spend, started = [], 0.0, 0
    for acct in [home] + sorted(a for a in names if a != home):
        try:
            lines, (s, c) = meta_part(tok, acct, now)
        except Exception as e:
            if acct == home:
                raise
            lines, s, c = ["", f"⚠️ Ad account “{names[acct]}” failed: {e}"], 0, 0
        if lines and acct != home:
            lines = ["", f"🚩 Ad account “{names[acct]}” (not {me}): boost only from {me}, 20 km around the workshop."] + lines[1:]
        out, spend, started = out + lines, spend + s, started + c
    return out, (spend, started)


def crm_card(db, psid, phone, since):
    """(customer id, (báo giá count, value), (chốt count, value)) since they wrote, or None."""
    row = db.execute("SELECT id FROM customers WHERE fb_psid = ?", (psid,)).fetchone()
    if not row and phone:
        row = next(((i,) for i, p, z in db.execute("SELECT id, phone, zalo_phone FROM customers")
                    if phone in (norm(p), norm(z))), None)
    if not row:
        return None
    day = (since - timedelta(days=1)).strftime("%Y-%m-%d")  # a day of slack: created_at is UTC text
    q = db.execute("SELECT count(*), coalesce(sum(value_vnd), 0) FROM quotes WHERE customer_id = ? AND created_at >= ?",
                   (row[0], day)).fetchone()
    o = db.execute("SELECT count(*), coalesce(sum(value_vnd), 0) FROM orders WHERE customer_id = ? AND created_at >= ?",
                   (row[0], day)).fetchone()
    return row[0], q, o


def page_token(env):
    return env.get("FB_PAGE_TOKEN") or graph(env["FB_PAGE_ID"], env["FB_USER_TOKEN"], fields="access_token")["access_token"]


def inbox_part(ptok, page, db, now):
    """One line per thread a customer wrote in over the last 7 days, newest first, and the counts."""
    threads = graph(f"{page}/conversations", ptok, platform="messenger", limit=50,
                    fields="participants,messages.limit(50){created_time,from,message}")
    since, out = now - timedelta(days=7), []
    n = dict(threads=0, answered=0, slow=0, waiting=0, phones=0, quoted=0, won=0, revenue=0)
    replies = []
    for t in threads:
        msgs = sorted(t.get("messages", {}).get("data", []), key=lambda m: m["created_time"])
        who = next((p for p in t["participants"]["data"] if p["id"] != page), None)
        theirs = [m for m in msgs if m["from"]["id"] != page]
        recent = [m for m in theirs if ts(m["created_time"]) >= since]
        if not who or not recent:
            continue
        first, last_in, people = ts(recent[0]["created_time"]), None, []
        for m in msgs:
            at = ts(m["created_time"])
            if m["from"]["id"] != page:
                last_in = at
            elif last_in and at - last_in >= AUTO:
                people.append(at)
        reply = next((p for p in people if p > first), None)
        waiting = [ts(m["created_time"]) for m in recent if not people or ts(m["created_time"]) > people[-1]]
        phone = next((p for p in map(find_phone, (m.get("message") for m in theirs)) if p), "")
        card = crm_card(db, who["id"], phone, first)
        said = (recent[0].get("message") or "[ảnh/sticker]").replace("\n", " ")
        said = said[:50] + ("…" if len(said) > 50 else "")
        bits = [f"• {who.get('name', 'Khách')} · {first.astimezone(VN):%d/%m %H:%M} \"{said}\""]
        if reply:
            replies.append(reply - first)
            bits.append(f"first reply {dur(reply - first)}" + (" 🐢" if reply - first > PROMISE else ""))
        if waiting:
            bits.append(f"⏳ no reply since {waiting[0].astimezone(VN):%d/%m %H:%M} ({dur(now - waiting[0])})")
        if card:
            cid, (nq, vq), (no, vo) = card
            bits.append(f"CRM #{cid}" + (f" · chốt {vnd(vo)} ✅" if no else f" · báo giá {vnd(vq)}" if nq else " · no báo giá yet"))
        else:
            bits.append(f"📞 {phone}, not in the CRM yet" if phone else "no phone yet")
        out.append(" · ".join(bits))
        n["threads"] += 1
        n["answered"] += bool(reply)
        n["slow"] += bool(reply and reply - first > PROMISE or waiting and now - waiting[0] > PROMISE)
        n["waiting"] += bool(waiting)
        n["phones"] += bool(phone or card)
        n["quoted"] += bool(card and (card[1][0] or card[2][0]))
        n["won"] += bool(card and card[2][0])
        n["revenue"] += card[2][1] if card else 0
    n["median"] = sorted(replies)[len(replies) // 2] if replies else None
    return out, n


def report(env, db, now):
    out = [f"📘 HTP Facebook Ads · {now.astimezone(VN):%a %d/%m}"]
    try:
        meta, (spend, started) = meta_all(env["FB_USER_TOKEN"], env["FB_AD_ACCOUNT"], now)
    except Exception as e:  # one half failing must not hide the other
        meta, spend, started = [f"⚠️ Meta numbers failed: {e}"], None, None
    try:
        inbox, n = inbox_part(page_token(env), env["FB_PAGE_ID"], db, now)
    except Exception as e:
        inbox, n = [f"⚠️ Page inbox failed: {e}"], None
    if n:
        if spend is not None:
            out.append(f"7 days: {vnd(spend)} → {started} chats (Meta) → {n['threads']} in the inbox → {n['phones']} phones"
                       f" → {n['quoted']} báo giá → {n['won']} chốt" + (f" ({vnd(n['revenue'])}, {vnd(spend / n['won'])} ads per chốt)"
                                                                         if n["won"] else ""))
        if n["threads"]:
            out.append(f"Replies: {n['answered']}/{n['threads']} answered"
                       + (f" · median first reply {dur(n['median'])}" if n["median"] else "")
                       + (f" · {n['slow']} waited over 15 min" if n["slow"] else "")
                       + (f" · ⏳ {n['waiting']} still waiting" if n["waiting"] else ""))
    out += meta + ["", "💬 Messenger, last 7 days"] + (inbox or ["No customer wrote in."])
    text = "\n".join(out)
    return text if len(text) <= 4000 else text[:3990] + "\n…"  # Telegram's cap is 4096


def tg(token, chat, text, thread=""):
    body = {"chat_id": chat, "text": text, "link_preview_options": {"is_disabled": True}}
    if thread:
        body["message_thread_id"] = int(thread)
    urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                                  json.dumps(body).encode(), {"Content-Type": "application/json"}),
                           timeout=30)


def reply_link(page, psid):
    """The thread in Meta Business Suite: the API can't answer strangers (Standard Access), a person can."""
    return (f"https://business.facebook.com/latest/inbox/all?asset_id={page}&mailbox_id={page}"
            f"&selected_item_id={psid}&thread_type=FB_MESSAGE")


def ping(env, state, now):
    """Ping Hughie's bot once about every customer message the inbox got since the last run.
    The first run only learns what is already there."""
    page, first_run = env["FB_PAGE_ID"], "seen" not in state
    threads = graph(f"{page}/conversations", page_token(env), platform="messenger", limit=10,
                    fields="participants,messages.limit(10){id,created_time,from,message}")
    seen = state.setdefault("seen", {})  # message id → created_time; only after a good read, so a failed first run stays first
    for t in threads:
        who = next((p for p in t["participants"]["data"] if p["id"] != page), None)
        theirs = sorted((m for m in t.get("messages", {}).get("data", []) if m["from"]["id"] != page),
                        key=lambda m: m["created_time"])
        new = [m for m in theirs if m["id"] not in seen and now - ts(m["created_time"]) < RECENT]
        if who and new and not first_run:
            phone = next((p for p in map(find_phone, (m.get("message") for m in new)) if p), "")
            tg(env["PING_BOT_TOKEN"], env["PING_CHAT_ID"], "\n".join(
                [f"💬 {who.get('name', 'Khách')}{' 🆕' if len(new) == len(theirs) else ''} · Messenger "
                 f"{ts(new[0]['created_time']).astimezone(VN):%H:%M}"]
                + [(m.get("message") or "[ảnh/sticker/file]")[:500] for m in new]
                + ([f"📞 {phone}"] if phone else []) + [f"↪ Trả lời: {reply_link(page, who['id'])}"]))
            print(f"{now:%Y-%m-%d %H:%M} pinged {who['id']}")
        seen.update((m["id"], m["created_time"]) for m in theirs)
    state["seen"] = {k: v for k, v in seen.items() if now - ts(v) < 2 * RECENT}


def run_ping(env, path, now):
    """One ping run; the bot hears once when pings stop working and once when they're back."""
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}  # no or broken state: start over (that run learns, pings resume the run after)
    try:
        ping(env, state, now)
        if state.pop("down", None):
            tg(env["PING_BOT_TOKEN"], env["PING_CHAT_ID"], "✅ Messenger pings work again.")
    except Exception as e:
        print(f"{now:%Y-%m-%d %H:%M} ping failed: {e}")
        if not state.get("down"):
            state["down"] = str(e)
            tg(env["PING_BOT_TOKEN"], env["PING_CHAT_ID"], f"⚠️ Messenger pings stopped: {e}\nNew messages "
               "won't reach you here until it's fixed. Log: /var/log/htp-meta-ping.log")
    finally:
        path.write_text(json.dumps(state), encoding="utf-8")


def main():
    path = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), Path(__file__).resolve().with_name("meta.env")))
    env = dict(re.findall(r'(?m)^\s*([A-Z_]+)\s*=\s*"?([^"\r\n]*)"?\s*$', path.read_text(encoding="utf-8")))
    now = datetime.now(timezone.utc)
    if "--ping" in sys.argv:
        return run_ping(env, path.with_name("meta_ping.json"), now)
    db = sqlite3.connect(f"file:{env['CRM_DB']}?mode=ro", uri=True)
    text = report(env, db, now)
    if "--dry-run" in sys.argv:
        print(text)
    else:
        tg(env["TELEGRAM_BOT_TOKEN"], env["TELEGRAM_CHAT_ID"], text, env["TELEGRAM_THREAD_ID"])


if __name__ == "__main__":
    main()

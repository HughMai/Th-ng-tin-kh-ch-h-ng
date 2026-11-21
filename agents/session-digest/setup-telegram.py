#!/usr/bin/env python3
"""One-shot Telegram wiring for the session digest.

You do the two things only you can do:
  1. Message @BotFather, send /newbot, copy the token it gives you.
  2. Open your new bot and send it any message (say "hi").

Then run:  python agents/session-digest/setup-telegram.py <TOKEN>

This validates the token, finds your chat id, writes both into
~/.enki/credentials.env, and sends a test message to prove delivery works.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

CREDENTIALS = Path.home() / ".enki" / "credentials.env"
TOKEN_SHAPE = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")


def api(token, method, payload=None):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = json.dumps(payload).encode() if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return json.loads(exc.read())


def upsert(path, values):
    """Replace these keys in place if present, else append. Never duplicate."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    out, seen = [], set()
    for line in lines:
        key = line.split("=", 1)[0].strip() if "=" in line and not line.startswith("#") else None
        if key in values:
            out.append(f"{key}={values[key]}")
            seen.add(key)
        else:
            out.append(line)
    missing = {k: v for k, v in values.items() if k not in seen}
    if missing:
        out += ["", "# ---- telegram (session digest) ----"]
        out += [f"{k}={v}" for k, v in missing.items()]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python setup-telegram.py <BOT_TOKEN>")
    token = sys.argv[1].strip()

    if not TOKEN_SHAPE.match(token):
        sys.exit("that does not look like a bot token (expected 123456789:AA...)")

    me = api(token, "getMe")
    if not me.get("ok"):
        sys.exit(f"token rejected by Telegram: {me.get('description')}")
    print(f"token valid — bot is @{me['result']['username']}")

    updates = api(token, "getUpdates")
    if not updates.get("ok"):
        sys.exit(f"getUpdates failed: {updates.get('description')}")

    chats = {}
    for upd in updates.get("result", []):
        msg = upd.get("message") or upd.get("channel_post") or {}
        chat = msg.get("chat")
        if chat:
            name = chat.get("username") or chat.get("title") or chat.get("first_name", "?")
            chats[chat["id"]] = f"{name} ({chat.get('type')})"

    if not chats:
        sys.exit(
            f"no messages yet. Open https://t.me/{me['result']['username']}, "
            "send it any message, then run this again."
        )

    if len(chats) > 1:
        print("\nseveral chats found:")
        for cid, label in chats.items():
            print(f"  {cid}  {label}")
        sys.exit("pass the one you want: python setup-telegram.py <TOKEN> <CHAT_ID>")

    chat_id = sys.argv[2] if len(sys.argv) > 2 else str(next(iter(chats)))
    print(f"chat id {chat_id} — {chats.get(int(chat_id), 'specified manually')}")

    upsert(CREDENTIALS, {
        "TELEGRAM_BOT_TOKEN": token,
        "SESSION_DIGEST_CHAT_ID": chat_id,
    })
    print(f"written to {CREDENTIALS}")

    sent = api(token, "sendMessage", {
        "chat_id": chat_id,
        "text": "Session digest is wired up. Your Claude work log will arrive here "
                "every 5 hours, right after the quota window rolls.",
    })
    if sent.get("ok"):
        print("test message sent — check Telegram.")
    else:
        sys.exit(f"send failed: {sent.get('description')}")


if __name__ == "__main__":
    main()

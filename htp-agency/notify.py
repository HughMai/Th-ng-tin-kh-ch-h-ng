"""Post HTP agency progress to Telegram — one forum topic per agent.

    python htp-agency/notify.py setup
        Finds the group the bot was added to, creates the topics, saves telegram.json.
    python htp-agency/notify.py post <board|researcher|strategist|writer> "<summary>" [file.md]
        Posts the summary to that agent's topic (with the file attached, if given).

Stdlib only. Token: TELEGRAM_AGENCY_BOT_TOKEN in htp-agency/.env (or the environment).
"""
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).parent
CONFIG = HERE / "telegram.json"
TOPICS = {  # role -> (topic name, icon colour)
    "board": ("📋 Board", 0x6FB9F0),
    "researcher": ("🔎 Researcher", 0xFFD67E),
    "checker": ("🧪 Fact-check", 0xFF93B2),
    "strategist": ("🧠 Strategist", 0xCB86DB),
    "writer": ("✍️ Writer", 0x8EEE98),
    "analyst": ("📈 Analyst", 0xFB6F5F),
    "leads": ("🎯 Leads", 0xFFD67E),
    "ads": ("📣 Google Ads", 0x6FB9F0),
    "fbads": ("📘 Facebook Ads", 0x6FB9F0),  # htp/ads/agent/meta_daily.py
}


def token() -> str:
    if os.environ.get("TELEGRAM_AGENCY_BOT_TOKEN"):
        return os.environ["TELEGRAM_AGENCY_BOT_TOKEN"]
    for line in (HERE / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("TELEGRAM_AGENCY_BOT_TOKEN="):
            return line.split("=", 1)[1].strip()
    sys.exit("TELEGRAM_AGENCY_BOT_TOKEN not set")


def api(method: str, fields: dict, file: Path | None = None) -> dict:
    url = f"https://api.telegram.org/bot{token()}/{method}"
    if file is None:
        req = urllib.request.Request(url, json.dumps(fields).encode(), {"Content-Type": "application/json"})
    else:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in fields.items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{file.name}"\r\n'
                 f"Content-Type: text/markdown\r\n\r\n").encode() + file.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))["result"]
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} failed: {e.read().decode()}")


def setup() -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
    if "chat_id" not in cfg:
        chats = [u[k]["chat"] for u in api("getUpdates", {}) for k in ("message", "my_chat_member") if k in u]
        groups = [c for c in chats if c["type"] == "supergroup"]
        if not groups:
            sys.exit("No group found. Add @HTPAgencyBot to the group, send any message there, then re-run.")
        if not groups[-1].get("is_forum"):
            sys.exit(f"Group '{groups[-1].get('title')}' has Topics off. Turn on Topics in group settings, then re-run.")
        cfg["chat_id"] = groups[-1]["id"]
    cfg.setdefault("topics", {})
    created = []
    for role, (name, colour) in TOPICS.items():
        if role not in cfg["topics"]:
            topic = api("createForumTopic", {"chat_id": cfg["chat_id"], "name": name, "icon_color": colour})
            cfg["topics"][role] = topic["message_thread_id"]
            created.append(name)
    CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    if created:
        post("board", "New topics: " + ", ".join(created) + ". Each agent reports in its own topic.")
    print(f"ok: chat {cfg['chat_id']}, topics {sorted(cfg['topics'])}")


def post(role: str, text: str, file: str | None = None) -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    fields = {"chat_id": cfg["chat_id"], "message_thread_id": cfg["topics"][role]}
    if file:
        api("sendDocument", {**fields, "caption": text[:1024]}, Path(file))
    else:
        api("sendMessage", {**fields, "text": text[:4096]})
    print(f"ok: posted to {role}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["setup"]:
        setup()
    elif len(sys.argv) >= 4 and sys.argv[1] == "post" and sys.argv[2] in TOPICS:
        post(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        sys.exit(__doc__)

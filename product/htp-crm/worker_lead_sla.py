"""Hermes SLA sidecar worker for HTP Door.

Stateless external polling loop for lead callback guarantees:
- Polls POST /api/internal/sla/tick every 30 seconds.
- Dispatches 15-minute escalation alerts to Hughie's Telegram (@BaoBei09bot).
- Forwards actual photos attached to leads instead of placeholder text.
"""
import os
import signal
import sys
import time
import requests
from datetime import datetime, timezone

CRM_URL = os.environ.get("CRM_URL", "http://127.0.0.1:8000")
SLA_TOKEN = os.environ.get("INTERNAL_SLA_TOKEN", "")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "8720641622")
TICK_INTERVAL_SEC = int(os.environ.get("TICK_INTERVAL_SEC", "30"))

_running = True


def _handle_signal(signum, frame):
    global _running
    print(f"[{datetime.now(timezone.utc).isoformat()}] Received signal {signum}, stopping gracefully...")
    _running = False


def send_telegram_alert(text: str, photo_path: str | None = None) -> bool:
    """Send text and optional photo to Hughie's Telegram via Bot API."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"[{datetime.now(timezone.utc).isoformat()}] Telegram bot credentials not set, logging alert:\n{text}")
        return False

    url_msg = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    url_photo = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"

    try:
        if photo_path and os.path.isfile(photo_path):
            with open(photo_path, "rb") as f:
                resp = requests.post(
                    url_photo,
                    data={"chat_id": TELEGRAM_CHAT_ID, "caption": text[:1024]},
                    files={"photo": f},
                    timeout=15,
                )
            if resp.status_code == 200:
                return True
            print(f"Telegram sendPhoto failed ({resp.status_code}): {resp.text}")

        # Fallback to sendMessage
        resp = requests.post(
            url_msg,
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text},
            timeout=10,
        )
        return resp.status_code == 200
    except Exception as e:
        print(f"Failed to dispatch Telegram escalation: {e}")
        return False


def run_tick():
    """Execute a single SLA evaluation tick against the CRM API."""
    headers = {"Content-Type": "application/json"}
    if SLA_TOKEN:
        headers["X-Internal-SLA-Token"] = SLA_TOKEN

    endpoint = f"{CRM_URL.rstrip('/')}/api/internal/sla/tick"
    try:
        resp = requests.post(endpoint, headers=headers, timeout=10)
        if resp.status_code != 200:
            print(f"[{datetime.now(timezone.utc).isoformat()}] Tick failed with HTTP {resp.status_code}: {resp.text}")
            return

        data = resp.json()
        actions = data.get("actions", [])
        if not actions:
            return

        print(f"[{datetime.now(timezone.utc).isoformat()}] Evaluated SLA: {len(actions)} action(s) triggered.")
        for act in actions:
            act_type = act.get("type")
            cid = act.get("customer_id")
            name = act.get("customer_name", "Khách")
            phone = act.get("phone", "—")
            owner = act.get("lead_owner", "Chưa gán")

            if act_type == "hughie_telegram_escalation":
                msg = (
                    f"🚨 KHẨN CẤP: Lead chưa gọi sau 15 phút!\n\n"
                    f"👤 Khách: {name}\n"
                    f"📞 SĐT: {phone}\n"
                    f"📍 Khu vực: {act.get('district') or 'Chưa rõ'}\n"
                    f"👔 Phụ trách: {owner}\n\n"
                    f"👉 Vào xử lý ngay: {CRM_URL}/leads"
                )
                photo_path = act.get("media_local_path")
                send_telegram_alert(msg, photo_path)

            elif act_type == "repeat_5m_alert":
                alert_count = act.get("alert_count", 1)
                print(f"⚠️ [5m RE-ALERT #{alert_count}] Lead #{cid} ({name} - {phone}) chưa nhận cuộc gọi. Owner: {owner}")

    except requests.exceptions.RequestException as e:
        print(f"[{datetime.now(timezone.utc).isoformat()}] Connection error calling CRM at {endpoint}: {e}")


def main():
    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    print(f"[{datetime.now(timezone.utc).isoformat()}] HTP Lead SLA Worker started.")
    print(f"CRM Target: {CRM_URL} | Poll Interval: {TICK_INTERVAL_SEC}s")

    while _running:
        run_tick()
        for _ in range(TICK_INTERVAL_SEC):
            if not _running:
                break
            time.sleep(1)

    print(f"[{datetime.now(timezone.utc).isoformat()}] HTP Lead SLA Worker stopped.")


if __name__ == "__main__":
    main()

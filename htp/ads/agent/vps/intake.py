"""HTP Ads review intake: receives the daily search-term payload from the Google Ads script.

    POST /intake   Authorization: Bearer $INTAKE_TOKEN, JSON body up to 256 KB
                   -> 202, payload written to $INBOX/<date>-<time>-<rand>.json
    GET  /health   -> 200
    anything else  -> 404

It only stores the payload. review.py (on the host) does the work. Stdlib only.
"""
import hmac
import json
import os
import re
import secrets
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

INBOX = os.environ.get("INBOX", "/data/inbox")
TMP = os.environ.get("TMP", "/data/tmp")  # same filesystem as INBOX, so the rename is atomic
TOKEN = os.environ.get("INTAKE_TOKEN", "")
MAX_BYTES = 256 * 1024
MAX_TERMS = 300


def problem(p):
    """Return why the payload is unacceptable, or None."""
    if not isinstance(p, dict):
        return "body must be a JSON object"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("date", ""))):
        return "date must be YYYY-MM-DD"
    terms = p.get("terms")
    if not isinstance(terms, list) or not 0 < len(terms) <= MAX_TERMS:
        return "terms must be a list of 1-%d items" % MAX_TERMS
    for t in terms:
        if not isinstance(t, dict) or not isinstance(t.get("term"), str) or not 0 < len(t["term"]) <= 200:
            return "every term needs a 'term' string of 1-200 characters"
    if not isinstance(p.get("business", ""), str) or len(p.get("business", "")) > 4000:
        return "business must be a string under 4000 characters"
    if not isinstance(p.get("ad_groups", {}), dict):
        return "ad_groups must be an object"
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "ads-intake"
    sys_version = ""

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.reply(200, {"ok": True})
        self.reply(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/intake":
            return self.reply(404, {"error": "not found"})
        auth = self.headers.get("Authorization", "")
        if not TOKEN or not hmac.compare_digest(auth.encode(), ("Bearer " + TOKEN).encode()):
            return self.reply(401, {"error": "unauthorized"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            n = -1
        if not 0 < n <= MAX_BYTES:
            return self.reply(413, {"error": "body must be 1-%d bytes" % MAX_BYTES})
        try:
            payload = json.loads(self.rfile.read(n).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return self.reply(400, {"error": "body is not JSON"})
        why = problem(payload)
        if why:
            return self.reply(400, {"error": why})
        name = "%s-%d-%s.json" % (payload["date"], int(time.time()), secrets.token_hex(3))
        tmp = os.path.join(TMP, name)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp, os.path.join(INBOX, name))
        self.reply(202, {"ok": True, "id": name, "terms": len(payload["terms"])})

    def log_message(self, fmt, *args):
        print("%s %s" % (self.address_string(), fmt % args), flush=True)


def serve(port):
    os.makedirs(INBOX, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("INTAKE_TOKEN is not set")
    serve(int(os.environ.get("PORT", "8080"))).serve_forever()

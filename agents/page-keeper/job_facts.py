"""Facts about finished HTP jobs (both KH and ĐL), for Page keeper's posts. Read-only.

Pulls installed orders from the CRM over `ssh hermes` (htp.db opened mode=ro) and prints
what a post may use: install date, area (ward/district, no house number), what was made
(product, công nghệ, mẫu, size, colour, quantity) and the notes. Never prints customer names,
phone numbers, house numbers or prices. Orders a queue/posted file already names
(`crm: <id>`) are marked, so the bot picks a job nobody has posted.

    python agents/page-keeper/job_facts.py              # installs in the last 30 days
    python agents/page-keeper/job_facts.py --days 90
    python agents/page-keeper/job_facts.py --order 212  # one order, any date
    python agents/page-keeper/job_facts.py --selftest

Exit 0, or 2 when the VPS can't be reached.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ENKI = Path(__file__).resolve().parents[2]
CM = ENKI / "htp" / "content-machine"
SSH = ["ssh", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "hermes", "python3", "-"]

REMOTE = r'''
import json, sqlite3, sys
days, order = int(sys.argv[1]), int(sys.argv[2])
db = sqlite3.connect("file:/opt/htp-crm/data/htp.db?mode=ro", uri=True)
db.row_factory = sqlite3.Row
where = "o.id = ?" if order else "o.install_date >= date('now', ?)"
arg = order if order else "-%d days" % days
rows = db.execute(
    "SELECT o.id, o.install_date, o.product, o.description, o.note, o.dia_chi, o.stage, "
    "c.address, c.district, c.source, c.note AS cnote, c.type "
    "FROM orders o JOIN customers c ON c.id = o.customer_id "
    "WHERE o.install_date IS NOT NULL AND " + where +
    " ORDER BY o.install_date DESC", (arg,)).fetchall()
out = []
for r in rows:
    items = db.execute(
        "SELECT product, cong_nghe, mau, ngang_mm, cao_mm, mau_sac, so_luong, ghi_chu, description "
        "FROM order_items WHERE order_id = ? ORDER BY sort_order, id", (r["id"],)).fetchall()
    out.append({**dict(r), "items": [dict(i) for i in items]})
print(json.dumps(out, ensure_ascii=False))
'''

PHONE = re.compile(r"(?:\+?84|0)(?:[\s.\-]?\d){8,10}")
MONEY = re.compile(r"\d[\d.,]*\s*(?:k|đ|đồng|vnđ|vnd|tr|triệu|nghìn|ngàn)\b", re.I)


def clean(text):
    """Notes are free text typed by the family: drop phone numbers and money amounts."""
    if not text:
        return ""
    text = PHONE.sub("[sđt]", str(text))
    return MONEY.sub("[số tiền]", text).strip()


def area(*addresses):
    """'15 Hẻm 220 CMT8, Bùi Hữu Nghĩa, Bình Thủy' -> 'Bùi Hữu Nghĩa, Bình Thủy'.

    Keeps the last two comma parts (ward, district) and drops any word with a digit, so a
    house or hẻm number can't reach a public post."""
    for a in addresses:
        if not a:
            continue
        parts = [" ".join(w for w in p.split() if not re.search(r"\d", w)).strip()
                 for p in str(a).split(",")]
        parts = [p for p in parts if p and p.lower() not in ("tp cần thơ", "cần thơ", "tp. cần thơ", "việt nam")]
        if parts:
            return ", ".join(parts[-2:])
    return "(không rõ khu vực)"


def size(i):
    if i.get("ngang_mm") and i.get("cao_mm"):
        m = lambda v: ("%.2f" % (v / 1000)).rstrip("0").rstrip(".")
        return "%sm x %sm" % (m(i["ngang_mm"]), m(i["cao_mm"]))
    return ""


def used_ids():
    """CRM order ids already named by a draft or a published post (`crm: 212`)."""
    ids = set()
    for d in ("queue", "posted"):
        for f in (CM / d).glob("*.md"):
            ids.update(int(x) for x in re.findall(r"^crm:\s*#?(\d+)", f.read_text(encoding="utf-8"), re.M))
    return ids


def render(rows, used):
    out = []
    for r in rows:
        mark = "  (đã có bài)" if r["id"] in used else ""
        out.append("#%d · lắp %s · %s · khách: %s · nguồn: %s%s" % (
            r["id"], r["install_date"], area(r.get("dia_chi"), r.get("address"), r.get("district")),
            r.get("type") or "?", r.get("source") or "?", mark))
        for i in r["items"]:
            bits = [i.get("product"), i.get("cong_nghe"), i.get("mau"), size(i),
                    ("màu " + i["mau_sac"]) if i.get("mau_sac") else "",
                    ("SL %s" % i["so_luong"]) if i.get("so_luong") else ""]
            line = "  - " + ", ".join(b for b in bits if b)
            note = clean(i.get("ghi_chu") or i.get("description"))
            out.append(line + (" · ghi chú: " + note if note else ""))
        if not r["items"]:
            out.append("  - " + clean(r.get("product") or r.get("description")))
        for label, key in (("ghi chú đơn", "note"), ("mô tả đơn", "description"), ("ghi chú khách", "cnote")):
            if clean(r.get(key)):
                out.append("  %s: %s" % (label, clean(r[key])))
    return "\n".join(out) or "Không có đơn nào đã lắp trong khoảng này."


def selftest():
    assert area("15 Hẻm 220 CMT8, Bùi Hữu Nghĩa, Bình Thủy") == "Bùi Hữu Nghĩa, Bình Thủy"
    assert area("66 Đường Số 10, P. Hưng Phú, Cần Thơ") == "Đường Số, P. Hưng Phú"
    assert area(None, "", "Ô Môn") == "Ô Môn"
    assert area(None) == "(không rõ khu vực)"
    assert clean("gọi 0974 387 181 hoặc 0963021639, cọc 2tr, còn 500k") == \
        "gọi [sđt] hoặc [sđt], cọc [số tiền], còn [số tiền]"
    assert clean("cửa cũ kẹt 3 năm") == "cửa cũ kẹt 3 năm"
    assert size({"ngang_mm": 3600, "cao_mm": 3200}) == "3.6m x 3.2m"
    assert size({"ngang_mm": 2850, "cao_mm": 720}) == "2.85m x 0.72m"
    assert area("Ô Môn, Việt Nam") == "Ô Môn"
    row = {"id": 7, "install_date": "2026-12-05", "dia_chi": "12 Lê Hồng Phong, Bình Thủy", "address": "",
           "district": "", "source": "google", "note": "khách sđt 0911222333", "description": "", "cnote": "",
           "product": "", "items": [{"product": "Cửa cuốn", "cong_nghe": "khe thoáng", "mau": "", "ngang_mm": 3600,
                                    "cao_mm": 3200, "mau_sac": "xám", "so_luong": 1, "ghi_chu": "", "description": ""}]}
    text = render([row], {7})
    assert "0911222333" not in text and "12 " not in text and "(đã có bài)" in text, text
    assert "khách: ?" in text and "khách: dai_ly" in render([{**row, "type": "dai_ly"}], set()), text
    print("job_facts selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--order", type=int, default=0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        p = subprocess.run(SSH + [str(a.days), str(a.order)], input=REMOTE.encode(),
                           capture_output=True, timeout=120)
        rows = json.loads(p.stdout) if p.returncode == 0 else None
    except (subprocess.TimeoutExpired, ValueError):
        rows = None
    if rows is None:
        print("Không đọc được CRM qua ssh hermes.", file=sys.stderr)
        sys.exit(2)
    sys.stdout.reconfigure(encoding="utf-8")
    print(render(rows, used_ids()))


if __name__ == "__main__":
    main()

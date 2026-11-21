"""Summarise one ai-mode-snapshot run: who Google's AI Mode named, per question.

Usage: python ai_mode_summary.py htp/research/ai-mode-raw/YYYY-MM-DD > ai-mode-YYYY-MM-DD.txt
Reads the q*-aimode.txt files written by ai-mode-snapshot.sh.
"""
import json
import re
import sys
from pathlib import Path

HTP = re.compile(r"Hưng Thành Phát|hungthanhphat|HTP Door", re.I)
# Names seen in the 2026-11-07 baseline answers and the canthoreview.vn lists.
# Add new ones as they show up, so month-on-month diffs stay readable.
RIVALS = [
    "Nam Thành Phát", "Quốc Hải", "Phát Minh Châu", "Phát Thành Đạt", "Cửu Long Door",
    "Cửa Cuốn Miền Tây", "Khải Minh", "MTDoor", "Xuân Tiến", "Thiên Ân", "Anh Thư", "Phước Sanh",
    "Minh Tân", "Hoàng Tú", "Trung Quang", "Tilawindow", "Toàn Hưng", "Dinh Cảnh",
    "Nhân Phát Thịnh", "Adoor", "Austdoor", "Alpha", "HTDOOR", "Huy Thành Phát",
    "Đại Phúc", "Năm Hên", "Sửa Cửa Cuốn 24", "Sửa Cửa Cuốn Nhanh 24h",
]
SOURCES = [
    "canthoreview", "Cần Thơ Review", "TopAZ", "toplistcantho", "Facebook",
    "cuacuoncuakeocantho", "Cửa cuốn cửa kéo CẦN THƠ", "suacuacuonnhanh24h", "adoor.com.vn",
    "Adoor.com.vn", "austdoor", "hungthanhphatdoor", "hungthanhphat.vn", "YouTube", "TikTok",
]


def answer_text(path: Path) -> tuple[str, str]:
    raw = path.read_text(encoding="utf-8")
    query = (re.search(r"QUERY: (.*)", raw) or [None, "?"])[1]
    m = re.search(r'### Result\s*\n("[\s\S]*?")\s*\n###', raw)
    if not m:
        return query, ""
    data = json.loads(json.loads(m.group(1)))
    text = data.get("text", "")
    start = text.find("Câu trả lời của Chế độ AI")
    if start >= 0:
        text = text[start:].split("\n", 1)[-1]
    return query, text


def main(folder: str) -> None:
    files = sorted(Path(folder).glob("q*-aimode.txt"), key=lambda p: int(re.findall(r"\d+", p.stem)[0]))
    rows, named, first = [], 0, 0
    for n, f in enumerate(files, 1):
        query, text = answer_text(f)
        htp = HTP.search(text)
        brand_check = n == 9
        # Whole-word match: "Adoor" must not fire inside "Alphadoor" or "Titadoor".
        hits = {}
        for r in RIVALS:
            m = re.search(rf"(?<!\w){re.escape(r)}(?!\w)", text, re.I)
            if m:
                hits[r] = m.start()
        rivals = sorted(hits, key=hits.get)
        # Rank = HTP's place in the order businesses are first mentioned; 1 = named first.
        rank = 1 + sum(pos < htp.start() for pos in hits.values()) if htp else None
        if htp and not brand_check:
            named += 1
            first += rank == 1
        sources = sorted({s for s in SOURCES if s.lower() in text.lower()})
        snippet = re.sub(r"\s+", " ", text)[:500]
        rows.append(
            f"## Q{n}{' (brand check — not scored)' if brand_check else ''}: {query}\n"
            f"HTP named: {f'YES, #{rank}' if htp else 'no'}\n"
            f"Others named (in order): {', '.join(rivals) or '-'}\n"
            f"Sources mentioned: {', '.join(sources) or '-'}\n"
            f"Answer start: {snippet}\n"
        )
    scored = min(len(files), 8)
    print(f"SCORE: HTP named in {named} of {scored} non-brand AI Mode answers, named first in {first}")
    print(f"Folder: {folder}")
    print("Goal: named in every answer; #1 when the answer is a list.\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main(sys.argv[1])

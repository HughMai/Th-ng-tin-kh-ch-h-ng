"""The content machine's mechanical gate: what a queue file must pass before Hughie sees it,
and again before publish.py posts it.

    python htp/content-machine/check_post.py queue/<file>.md     # exit 0 = pass, 1 = problems

It checks what code can check: sources for every fact, the phone, prices, banned phrases
(read from htp/copy-rubric.md §2, so the rubric stays the one list), an HTP-only lane, house
numbers, length and sentence length per channel, and Google's posting rules. It can't tell
whether a fact is true or a post is good: that is copy-rubric §0 and Hughie's read.

Sections: ## Facts, ## Facebook Page, ## Zalo, ## Google, ## Website (first line `title: ...`).
A job post (it has `project:` or `crm:`) needs Facts with 3+ sourced lines, one of them from
the khách's side. Google and Website are checked when present.
"""
import re
import sys
from pathlib import Path

HTP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HTP / "video"))
import reels

PHONE_OK = "0974387181"  # decisions/log.md 2026-12-07: every online customer calls Hughie
PHONES_OK = {PHONE_OK, "0963021639"}  # Hughie requested both hotlines on 2026-12-10
# copy-rubric §3: at least one thing only HTP says. Lowercase substrings.
LANES = ("trả phần còn lại", "mới trả tiền", "rồi trả tiền", "bồi thường 100%", "đền 100%",
         "co/cq", "co, cq", "30 phút", "khảo sát trong ngày", "xưởng", "21 năm")
WORDS = {"facebook": (1, 150), "zalo": (1, 90), "google": (1, 150), "website": (1, 400)}
MAX_SENTENCE, MAX_AVG, MAX_PARA = 28, 18, 70

PHONE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.\-]?\d){8,10}(?!\d)")
MONEY = re.compile(r"\d[\d.,]*\s*(?:k|đ|đồng|vnđ|vnd|tr|triệu|nghìn|ngàn)(?![^\W\d_])|giá chỉ|chỉ từ", re.I)
# "Hẻm 220", "số nhà 15", "66 Nguyễn Văn Cừ", "12/3 Đường ...": a number before a street name.
HOUSE = re.compile(r"(?i:số nhà|nhà số|hẻm|kiệt|ngõ)\s*\d+"
                   r"|(?<![\d.,/])\d{1,4}[A-Z]?(?:/\d+)*\s+(?:[Đđ]ường\b|[A-ZĐ][^\W\d_]*\s+[A-ZĐ])")
DASH = re.compile(r"(?<!\d)\s*[—–]\s*|\s*[—–]\s*(?!\d)")
AI_TELLS = (re.compile(r"không chỉ\b.{0,80}\bmà còn", re.I | re.S),
            re.compile(r"không phải\b.{0,60}\bmà là", re.I | re.S),
            re.compile(r"\bhãy cùng\b", re.I))


def banned_phrases():
    """Every phrase in the code blocks of copy-rubric §2 (and its superlatives), plus giá rẻ."""
    text = (HTP / "copy-rubric.md").read_text(encoding="utf-8")
    sec = text.split("## 2.", 1)[1].split("\n## 3.", 1)[0]
    blocks = re.findall(r"```\n(.*?)```", sec, re.S)
    out = {p.strip().lower() for b in blocks for p in re.split(r"[·\n]", b) if p.strip()}
    return sorted(out | {"giá rẻ"})


def parse(text):
    lines = text.splitlines()
    head = reels.draft_header(text)
    sections, cur = {}, None
    for line in lines:
        if line.startswith("## "):
            h = line[3:].strip().lower()
            cur = next((k for k in ("facts", "facebook", "zalo", "google", "website", "tiktok")
                        if h.startswith(k)), None)
            if cur:
                sections[cur] = []
        elif line.strip() == "---" and cur:  # publish.py appends the posting record after ---
            cur = None
        elif cur:
            sections[cur].append(line)
    return (lines[0] if lines else ""), head, {k: "\n".join(v).strip() for k, v in sections.items()}


def body_of(channel, text):
    """The prose a reader reads: no NAP footer, hashtags or the website's title line."""
    keep = []
    for line in text.splitlines():
        if channel == "website" and line.lower().startswith("title:"):
            continue
        if "Võ Văn Kiệt" in line or "📞" in line or line.strip().startswith("#"):
            continue
        keep.append(line)
    return "\n".join(keep).strip()


def phone_digits(p):
    d = re.sub(r"\D", "", p)
    return "0" + d[2:] if d.startswith("84") else d


def words(s):
    return [w for w in s.split() if re.search(r"[^\W\d_]|\d", w)]


def sentences(s):
    return [x for x in re.split(r"[.!?…\n]+", s) if words(x)]


def check_text(channel, text, problems):
    say = lambda msg: problems.append("%s: %s" % (channel, msg))
    low = text.lower()
    body = body_of(channel, text)
    for p in banned_phrases():
        if re.search(r"(?<![^\W\d_])" + re.escape(p) + r"(?![^\W\d_])", low):
            say("cụm bị cấm (copy-rubric §2): '%s'" % p)
    for rx in AI_TELLS:
        if rx.search(text):
            say("giọng máy (copy-rubric §5b): '%s'" % rx.search(text).group(0)[:40])
    if MONEY.search(text):
        say("có giá/tiền: '%s' (không ghi giá trong bài)" % MONEY.search(text).group(0))
    m = HOUSE.search(body)
    if m:
        say("có số nhà/hẻm: '%s' (chỉ ghi phường, quận)" % m.group(0))
    m = DASH.search(body)
    if m:
        say("có dấu gạch dài (—/–) trong câu (copy-rubric §5b)")
    phones = {phone_digits(p) for p in PHONE.findall(text)}
    if channel == "google":
        if phones:
            say("bài Google không được có số điện thoại (bị gỡ bài) — dùng nút Call now")
        if "võ văn kiệt" in low:
            say("bài Google không được có địa chỉ shop")
        if "#" in text:
            say("bài Google không dùng hashtag")
        if len(text) > 1500:
            say("dài %d ký tự, Google cho tối đa 1500" % len(text))
        if "hungthanhphat.vn" not in low:
            say("thiếu link hungthanhphat.vn")
    elif phones - PHONES_OK:
        say("số điện thoại sai: %s" % ", ".join(sorted(phones - PHONES_OK)))
    if channel in ("facebook", "zalo") and PHONE_OK not in phones:
        say("thiếu số 0974 387 181")
    if channel == "website":
        if not text.lower().startswith("title:"):
            say("dòng đầu phải là 'title: <tiêu đề trang>'")
        paras = [p for p in re.split(r"\n\s*\n", body) if words(p)]
        if len(paras) < 2:
            say("cần ít nhất 2 đoạn, cách nhau bằng 1 dòng trống")
        for p in paras:
            if len(words(p)) > MAX_PARA:
                say("đoạn dài %d chữ (tối đa %d): '%s…'" % (len(words(p)), MAX_PARA, p[:40]))
        if "#" in body:
            say("bài website không dùng hashtag")
    lo, hi = WORDS.get(channel, (0, 10 ** 6))
    n = len(words(body))
    if not lo <= n <= hi:
        say("dài %d chữ, cần %d–%d" % (n, lo, hi))
    ss = sentences(body)
    for s in ss:
        if len(words(s)) > MAX_SENTENCE:
            say("câu dài %d chữ (tối đa %d): '%s…'" % (len(words(s)), MAX_SENTENCE, s.strip()[:40]))
    if ss and sum(len(words(s)) for s in ss) / len(ss) > MAX_AVG:
        say("câu trung bình dài quá %d chữ, cắt ngắn lại" % MAX_AVG)


def problems_of(text):
    title, head, sec = parse(text)
    problems = []
    try:
        reels.check_draft(head)
    except (OSError, ValueError, KeyError, TypeError) as error:
        problems.append(f"reel: {error}")
    if not re.match(r"^#\s*(DRAFT|APPROVED)\b", title):
        problems.append("dòng đầu phải là '# DRAFT — ...' hoặc '# APPROVED — ...'")
    if "facebook" not in sec:
        problems.append("thiếu mục '## Facebook Page'")
    if "project" in head or "crm" in head:
        facts = [l for l in sec.get("facts", "").splitlines() if l.strip().startswith("-")]
        sourced = [l for l in facts if re.match(r"^\s*-\s*\[[^\]]+\]\s*\S", l)]
        if len(sourced) < 3:
            problems.append("facts: cần ít nhất 3 dòng '- [nguồn] sự thật' (copy-rubric §1), có %d" % len(sourced))
        if not any("khách" in re.match(r"^\s*-\s*\[([^\]]+)\]", l).group(1).lower() for l in sourced):
            problems.append("facts: cần 1 dòng từ phía khách, nguồn ghi '[khách · ai kể, ngày]'")
        if len(facts) != len(sourced):
            problems.append("facts: dòng nào cũng phải có [nguồn]")
    for ch in ("facebook", "zalo", "google", "website"):
        if sec.get(ch):
            check_text(ch, sec[ch], problems)
    if sec.get("zalo") and sec.get("facebook") and \
            len(words(body_of("zalo", sec["zalo"]))) > len(words(body_of("facebook", sec["facebook"]))):
        problems.append("zalo: phải ngắn hơn bài Facebook")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("dùng: python check_post.py <queue-file.md>")
    sys.stdout.reconfigure(encoding="utf-8")
    probs = problems_of(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for p in probs:
        print("✗ " + p)
    print("✓ đạt" if not probs else "%d lỗi" % len(probs))
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()

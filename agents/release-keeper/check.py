"""Release Keeper: is what's live on the VPS what's in git and in this working tree?

Hashes the code inside each running container (the images are built with
`COPY . .`, so /opt on the host can differ from what actually runs), compares
it with HEAD and the working tree, runs the smoke tests, and checks
containers, backups and disk. Read-only everywhere: it never deploys,
commits or writes.

    python agents/release-keeper/check.py             # full check
    python agents/release-keeper/check.py --no-tests  # code + VPS only

Prints a Markdown report. Exit 0 = all in step, 1 = findings, 2 = VPS unreachable.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SSH = ["ssh", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "hermes", "sh", "-s"]
# Running container -> the repo folder its /app is built from.
APPS = {
    "htp-crm-app": "product/htp-crm",
    "htp-crm-bot": "product/htp-crm/zalo-bot",
    "htp-crm-bot-dm": "product/htp-crm/zalo-bot",
    "thuchi-app": "product/htp-thuchi",
}
TEST_DIRS = ("product/htp-crm", "product/htp-thuchi")
BACKUPS = ("htp-crm", "htp-thuchi")  # /opt/backups/<name>-YYYY-MM-DD.db.gz, nightly 02:00 UTC
BACKUP_MAX_AGE_H = 26
DISK_MAX_PCT = 85
# Hand-made backups (app.py.bak-..., .bak/, *.pre-...) and npm's generated lockfile ride along in the images.
JUNK = re.compile(r"\.bak|\.pre-|(^|/)package-lock\.json$")

REMOTE = """
for c in CONTAINERS; do
  echo "@@files $c"
  docker exec "$c" sh -c 'cd /app && find . -type f -not -path "*/node_modules/*" -not -path "*/__pycache__/*" -not -path "./data/*" -not -path "./.bak/*" -print0 | xargs -0 -r sha256sum' 2>&1
done
echo "@@ps"; docker ps -a --format '{{.Names}}|{{.Status}}'
echo "@@backups"; stat -c '%Y %n' /opt/backups/*.db.gz 2>/dev/null
echo "@@disk"; df -P / | tail -1
echo "@@now"; date +%s
""".replace("CONTAINERS", " ".join(APPS))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(data):
    """Text with LF line endings; binary (has a NUL byte) as is."""
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def variants(data):
    """Hashes this content can have on the VPS: scp copies a CRLF or an LF checkout byte for byte.
    shortcut: a file with mixed line endings matches neither and shows as drift; normalise remotely if that bites."""
    n = lf(data)
    return {sha(n)} if b"\0" in n else {sha(n), sha(n.replace(b"\n", b"\r\n"))}


def parse_remote(text):
    """Split the VPS output into {section: [lines]}; a files section is keyed 'files <container>'."""
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("@@"):
            cur = line[2:].strip()
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return out


def live_files(lines):
    """sha256sum lines -> ({path: hash}, [error lines]), junk left out."""
    files, errors = {}, []
    for line in lines:
        m = re.match(r"([0-9a-f]{64})  \./(.+)$", line)
        if m:
            if not JUNK.search(m.group(2)):
                files[m.group(2)] = m.group(1)
        elif line.strip():
            errors.append(line.strip())
    return files, errors


def classify(live, head, wt):
    """What one live file's hash means next to its HEAD and working-tree bytes (None = in step)."""
    at_head = head is not None and live in variants(head)
    at_wt = wt is not None and live in variants(wt)
    if at_head and at_wt:
        return None
    if head is None and wt is None:
        return "live, not in the repo at all"
    if at_head:
        return "deleted locally" if wt is None else "edited locally, not deployed"
    if at_wt:
        return "live, never committed" if head is None else "live, not committed"
    if head is not None and wt is not None and lf(head) == lf(wt):
        return "committed, not deployed (or changed on the VPS)"
    return "live matches neither git nor the working tree"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def check_code(sections):
    out, bad = [], 0
    for c, folder in APPS.items():
        files, errors = live_files(sections.get(f"files {c}", []))
        if errors or not files:
            out.append(f"- **{c}**: couldn't read its files: {'; '.join(errors[:2]) or 'none found'}")
            bad += 1
            continue
        drift = []
        for path in sorted(files):
            rel = f"{folder}/{path}"
            head = git("show", f"HEAD:{rel}")
            wt = ROOT / rel
            meaning = classify(files[path], head.stdout if head.returncode == 0 else None,
                               wt.read_bytes() if wt.is_file() else None)
            if meaning:
                drift.append(f"| `{rel}` | {meaning} |")
        if drift:
            out += [f"- **{c}**: {len(drift)} of {len(files)} live files out of step", "",
                    "| file | state |", "|---|---|", *drift, ""]
            bad += len(drift)
        else:
            out.append(f"- **{c}**: all {len(files)} live files match HEAD and the working tree")
    return out, bad


def check_tests():
    out, failed, n, start = [], 0, 0, time.time()
    for folder in TEST_DIRS:
        d = ROOT / folder
        py = next((p for p in (d / ".venv/Scripts/python.exe", d / ".venv/bin/python") if p.exists()), Path(sys.executable))
        for t in sorted(d.glob("tests_*.py")):
            n += 1
            try:
                p = subprocess.run([str(py), t.name], cwd=d, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", timeout=300, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                if p.returncode == 0:
                    continue
                tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
            except subprocess.TimeoutExpired:
                tail = ["timed out after 300 s"]
            failed += 1
            out.append(f"- `{folder}/{t.name}`: " + " / ".join(s.strip() for s in tail))
    head = f"{n - failed} of {n} passed in {time.time() - start:.0f} s" + ("" if failed else ".")
    return [head + (":" if failed else ""), *out], failed


def check_vps(sections):
    out, bad = [], 0
    ps = [l.split("|", 1) for l in sections.get("ps", []) if "|" in l]
    down = [f"{n} ({s})" for n, s in ps if not s.startswith("Up") or "unhealthy" in s]
    out.append(f"- Containers: {'all ' + str(len(ps)) + ' up' if not down else 'NOT UP: ' + ', '.join(down)}")
    bad += len(down)
    now, newest = int(sections["now"][0]), {}
    for l in sections.get("backups", []):
        m = re.match(r"(\d+) \S*/([a-z-]+)-\d{4}-\d{2}-\d{2}\.db\.gz$", l)
        if m:
            newest[m[2]] = max(newest.get(m[2], 0), int(m[1]))
    ages = []
    for name in BACKUPS:
        age = (now - newest[name]) / 3600 if name in newest else None
        stale = age is None or age > BACKUP_MAX_AGE_H
        bad += stale
        ages.append(f"{name} {'MISSING' if age is None else f'{age:.0f} h old'}{' (STALE)' if stale and age else ''}")
    out.append("- Backups: " + ", ".join(ages))
    pct = int(re.search(r"(\d+)%", sections["disk"][0])[1])
    bad += pct > DISK_MAX_PCT
    out.append(f"- Disk: {pct}% used" + (" (OVER LIMIT)" if pct > DISK_MAX_PCT else ""))
    return out, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-tests", action="store_true", help="skip the smoke tests")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    report, bad = [f"# Release Keeper check, {time.strftime('%Y-%m-%d %H:%M')}", ""], 0

    try:
        # bytes, not text=True: on Windows text stdin turns \n into \r\n and the remote sh chokes on it
        p = subprocess.run(SSH, input=REMOTE.encode(), capture_output=True, timeout=180)
        sections = parse_remote(p.stdout.decode("utf-8", "replace")) if p.returncode == 0 else {}
        why = p.stderr.decode("utf-8", "replace").strip()[-200:]
    except subprocess.TimeoutExpired:
        sections, why = {}, "ssh timed out after 180 s"
    reachable = "now" in sections

    report.append("## Code: live vs HEAD vs working tree")
    if reachable:
        lines, n = check_code(sections)
        report += lines
        bad += n
    else:
        report.append(f"- VPS unreachable: {why or 'no output'}")
    porcelain = git("status", "--porcelain", "--", "product").stdout.decode("utf-8", "replace").splitlines()
    untracked = sum(l.startswith("??") for l in porcelain)
    report.append(f"- Uncommitted under product/: {len(porcelain) - untracked} changed, {untracked} untracked")

    if not args.no_tests:
        lines, n = check_tests()
        report += ["", "## Smoke tests", *lines]
        bad += n

    if reachable:
        lines, n = check_vps(sections)
        report += ["", "## VPS", *lines]
        bad += n

    print("\n".join(report))
    return 2 if not reachable else 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

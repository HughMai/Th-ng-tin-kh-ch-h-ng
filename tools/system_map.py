"""Keep htp/SYSTEM-MAP.md honest.

The map describes the STRUCTURE of HTP's systems: which files and folders exist, the
website's routes / components / env vars / crons, the CRM's files, API endpoints, env
vars and containers, the bot's endpoints, the HTP skills. This script fingerprints that
structure (names only, never file contents, so ordinary edits never trigger it) and
compares it with the fingerprint saved the last time the map was updated.

  python tools/system_map.py --check   Stop hook. Silent (exit 0) when nothing structural
                                       changed. When something did, prints Stop-hook JSON
                                       {"decision": "block", "reason": ...} listing what
                                       changed, so the map gets updated before the turn
                                       ends. Allows the stop when stop_hook_active is set
                                       (no loops) and on any internal error (a hook must
                                       never wedge a session).
  python tools/system_map.py --stamp   Save the current fingerprint. Run it right after
                                       updating the map (or after deciding it needs no
                                       change).
  python tools/system_map.py --show    Print the current fingerprint (debugging).

The VPS can't be fingerprinted from here (no SSH in a hook); the rule in CLAUDE.md and
the map's own header cover it: any VPS change gets a map update + changelog line.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import subprocess
import sys
from pathlib import Path

ENKI = Path(__file__).resolve().parents[1]
MAP = ENKI / "htp" / "SYSTEM-MAP.md"
STAMP = ENKI / "htp" / ".system-map.stamp.json"
WEBSITE_REPOS = [Path("C:/Users/mth97/Website-HTP"), Path("C:/Users/mth97/Website-HTP-lp")]

# htp/ sub-folders whose children are content (photos, dated snapshots), not structure.
HTP_CONTENT_DIRS = {"cong-trinh", "video", "research", "ai-images", "__pycache__"}
# Never structural: caches, data, backups, editor junk, the stamp itself.
SKIP_NAMES = {"__pycache__", ".venv", "data", "data-bot", "backups", ".playwright-cli",
              ".git", "node_modules", ".pytest_cache", STAMP.name}
SKIP_SUFFIXES = (".pyc", ".log")
SKIP_PATTERNS = (re.compile(r"\.bak"), re.compile(r"^tests_smoke.*\.py$"))


def _names(folder: Path) -> list[str]:
    """Immediate children of a folder, dirs suffixed with '/', minus noise."""
    if not folder.is_dir():
        return []
    out = []
    for p in folder.iterdir():
        n = p.name
        if n in SKIP_NAMES or n.endswith(SKIP_SUFFIXES) or any(r.search(n) for r in SKIP_PATTERNS):
            continue
        out.append(n + "/" if p.is_dir() else n)
    return sorted(out)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _git(repo: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def _website_parts() -> dict[str, list[str]]:
    repo = next((r for r in WEBSITE_REPOS if (r / ".git").exists()), None)
    if repo is None:
        return {}
    tree = _git(repo, "ls-tree", "-r", "--name-only", "origin/main")
    if tree is None:
        return {}
    paths = tree.splitlines()
    routes, comps, libs = set(), set(), set()
    for p in paths:
        m = re.match(r"^app/(.*?)/?(page|route)\.tsx?$", p)
        if m:
            routes.add("/" + m.group(1) + (" (api)" if m.group(2) == "route" else ""))
        elif p in ("app/page.tsx",):
            routes.add("/")
        m = re.match(r"^components/([^/]+)(/)?", p)
        if m:
            comps.add(m.group(1) + ("/" if m.group(2) else ""))
        m = re.match(r"^(lib|hooks)/([^/]+)$", p)
        if m:
            libs.add(f"{m.group(1)}/{m.group(2)}")
    env = _git(repo, "grep", "-h", "-o", "-E", r"process\.env\.[A-Z0-9_]+", "origin/main", "--",
               "app", "components", "hooks", "lib") or ""
    env_names = sorted({e.split(":")[-1].replace("process.env.", "") for e in env.splitlines() if e})
    crons: list[str] = []
    vercel = _git(repo, "show", "origin/main:vercel.json")
    if vercel:
        try:
            crons = sorted(f'{c.get("path")} {c.get("schedule")}' for c in json.loads(vercel).get("crons", []))
        except ValueError:
            pass
    return {
        "website routes": sorted(routes),
        "website components": sorted(comps),
        "website lib/hooks": sorted(libs),
        "website env vars": env_names,
        "website crons": crons,
    }


def _crm_parts() -> dict[str, list[str]]:
    crm = ENKI / "product" / "htp-crm"
    if not crm.is_dir():
        return {}
    code = "\n".join(_read(crm / f) for f in ("app.py", "store.py", "views.py", "hopdong.py", "baogia.py", "zalo_client.py"))
    bot = _read(crm / "zalo-bot" / "bot.js")
    env = set(re.findall(r'environ\.get\("([A-Z0-9_]+)"', code)) | set(re.findall(r"process\.env\.([A-Z0-9_]+)", bot))
    api = sorted(set(re.findall(r'@app\.(?:get|post|put|patch|delete)\("(/api/[^"]*)"', _read(crm / "app.py"))))
    bot_eps = sorted(set(re.findall(r'url\.pathname === "([^"]+)"', bot)))
    compose = _read(crm / "docker-compose.yml")
    containers = sorted(set(re.findall(r"container_name:\s*([\w.-]+)", compose)))
    return {
        "crm files": _names(crm),
        "crm zalo-bot files": _names(crm / "zalo-bot"),
        "crm env vars": sorted(env),
        "crm /api endpoints": api,
        "bot endpoints": bot_eps,
        "crm containers": containers,
        "thuchi files": _names(ENKI / "product" / "htp-thuchi"),
    }


def _enki_parts() -> dict[str, list[str]]:
    htp = ENKI / "htp"
    parts = {"htp/": _names(htp)}
    for child in sorted(htp.iterdir()) if htp.is_dir() else []:
        if child.is_dir() and child.name not in HTP_CONTENT_DIRS and child.name not in SKIP_NAMES:
            parts[f"htp/{child.name}/"] = _names(child)
    skills = ENKI / ".claude" / "skills"
    parts["htp skills"] = sorted(p.name for p in skills.glob("htp-*")) if skills.is_dir() else []
    return parts


def fingerprint() -> dict[str, list[str]]:
    parts: dict[str, list[str]] = {}
    for fn in (_enki_parts, _crm_parts, _website_parts):
        try:
            parts.update(fn())
        except Exception:  # one unreadable system must not hide the others
            continue
    return parts


def diff(old: dict, new: dict) -> list[str]:
    lines = []
    for key in sorted(set(old) & set(new)):  # a part missing on either side = unavailable, not changed
        a, b = set(old[key]), set(new[key])
        added, removed = sorted(b - a), sorted(a - b)
        for sign, items in (("+", added), ("-", removed)):
            if items:
                shown = ", ".join(items[:8]) + (f" … (+{len(items) - 8})" if len(items) > 8 else "")
                lines.append(f"  {sign} {key}: {shown}")
    for key in sorted(set(new) - set(old)):
        lines.append(f"  + new section tracked: {key}")
    return lines


def stamp() -> None:
    data = {"stamped_at": _dt.datetime.now().isoformat(timespec="seconds"), "parts": fingerprint()}
    STAMP.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Stamped {len(data['parts'])} sections of the HTP system map ({STAMP.relative_to(ENKI)}).")


def check() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        payload = {}
    if payload.get("stop_hook_active"):
        return 0  # already continuing because of this hook: let the turn end
    if not MAP.exists():
        return 0
    if not STAMP.exists():
        reason = ("htp/SYSTEM-MAP.md has no saved fingerprint yet. Check the map is current, "
                  "then run `python tools/system_map.py --stamp`.")
    else:
        saved = json.loads(STAMP.read_text(encoding="utf-8"))
        changes = diff(saved.get("parts", {}), fingerprint())
        if not changes:
            return 0
        reason = (
            f"The HTP system structure changed since htp/SYSTEM-MAP.md was last stamped "
            f"({saved.get('stamped_at', '?')}):\n" + "\n".join(changes[:30]) +
            "\nUpdate the affected sections of htp/SYSTEM-MAP.md and add a changelog line, then run "
            "`python tools/system_map.py --stamp`. If none of it belongs in the map, just run the stamp."
        )
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arg = sys.argv[1] if len(sys.argv) > 1 else "--check"
    if arg == "--stamp":
        stamp()
        return 0
    if arg == "--show":
        print(json.dumps(fingerprint(), ensure_ascii=False, indent=1))
        return 0
    try:
        return check()
    except Exception:
        return 0  # never block a session because the checker broke


if __name__ == "__main__":
    sys.exit(main())

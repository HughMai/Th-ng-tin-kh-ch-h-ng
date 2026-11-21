#!/usr/bin/env python3
"""Consolidate every credential scattered across .env files into one local file.

Writes to ~/.enki/credentials.env — deliberately OUTSIDE the git repo, so it
cannot be committed by accident.

Keys that appear in several files with the same value are written once. Keys
that appear with DIFFERENT values are written once per project with a prefix,
and listed as conflicts, because silently picking one would be a bug factory.

Templates (.env.example, .env.sample) are skipped: their values are fake.

Run:  python tools/collect-env.py
"""

import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parent.parent
OUT = Path.home() / ".enki" / "credentials.env"
SKIP_SUFFIXES = (".example", ".sample", ".template")


def slug(path):
    """agents/hermes/.env -> HERMES ; product/htp-crm/.env -> HTP_CRM"""
    rel = path.parent.relative_to(REPO)
    if str(rel) == ".":
        return "ROOT"
    return rel.name.upper().replace("-", "_")


def parse(path):
    for raw in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().replace(" ", "_")
        value = value.strip().strip('"').strip("'")
        if value:
            yield key, value


def main():
    if OUT.is_relative_to(REPO):
        sys.exit("refusing to write credentials inside the git repo")

    sources = sorted(
        p for p in REPO.rglob(".env*")
        if p.is_file()
        and not p.name.endswith(SKIP_SUFFIXES)
        and "node_modules" not in p.parts
    )

    # key -> {value -> [slug, ...]}
    seen = defaultdict(lambda: defaultdict(list))
    for path in sources:
        for key, value in parse(path):
            seen[key][value].append(slug(path))

    shared, conflicts = {}, {}
    for key, values in seen.items():
        if len(values) == 1:
            value, origins = next(iter(values.items()))
            shared[key] = (value, sorted(set(origins)))
        else:
            conflicts[key] = values

    lines = [
        "# Consolidated credentials for Enki.",
        f"# Generated {datetime.now():%Y-%m-%d %H:%M} by tools/collect-env.py — do not commit.",
        f"# Sources: {len(sources)} .env files under {REPO}",
        "",
        "# ---- unique across all projects ----",
    ]
    for key in sorted(shared):
        value, origins = shared[key]
        lines.append(f"# from: {', '.join(origins)}")
        lines.append(f"{key}={value}")

    if conflicts:
        lines += ["", "# ---- same key, different values per project ----"]
        for key in sorted(conflicts):
            for value, origins in sorted(conflicts[key].items(), key=lambda kv: kv[1]):
                for origin in sorted(set(origins)):
                    lines.append(f"{origin}_{key}={value}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Owner-only access; best effort, non-fatal on filesystems that ignore it.
    os.system(f'icacls "{OUT}" /inheritance:r /grant:r "%USERNAME%:F" >nul 2>&1')

    print(f"wrote {OUT}")
    print(f"  sources scanned : {len(sources)}")
    print(f"  unique keys     : {len(shared)}")
    print(f"  conflicting keys: {len(conflicts)}")
    if conflicts:
        print("\nsame key, different value in different projects (prefixed in output):")
        for key in sorted(conflicts):
            origins = sorted({o for v in conflicts[key].values() for o in v})
            print(f"  {key:24} -> {', '.join(origins)}")


if __name__ == "__main__":
    main()

"""Smoke test: Release Keeper's comparison logic (no SSH, no VPS).

    python agents/release-keeper/tests_smoke_check.py
"""
import check

LF, CRLF = b"a\nb\n", b"a\r\nb\r\n"
h = check.sha

# 1. Line endings: a CRLF checkout scp'd byte for byte is the same code as the LF blob in git.
assert check.classify(h(CRLF), LF, LF) is None
assert check.classify(h(LF), LF, CRLF) is None
# Binary files are compared as is.
png = b"\x89PNG\0\r\n"
assert check.classify(h(png), png, png) is None
assert check.classify(h(png.replace(b"\r\n", b"\n")), png, png) is not None

# 2. Every way the three copies can disagree.
assert check.classify(h(b"new\n"), b"old\n", b"new\n") == "live, not committed"
assert check.classify(h(b"old\n"), b"old\n", b"new\n") == "edited locally, not deployed"
assert check.classify(h(b"x\n"), None, b"x\n") == "live, never committed"
assert check.classify(h(b"x\n"), None, None) == "live, not in the repo at all"
assert check.classify(h(b"x\n"), b"x\n", None) == "deleted locally"
assert check.classify(h(b"v1\n"), b"v2\n", b"v2\r\n") == "committed, not deployed (or changed on the VPS)"
assert check.classify(h(b"v1\n"), b"v2\n", b"v3\n") == "live matches neither git nor the working tree"

# 3. VPS output: sections, sha256sum lines, junk and docker errors.
s = check.parse_remote("noise\n@@files htp-crm-app\nline\n@@now\n1700000000\n")
assert s == {"files htp-crm-app": ["line"], "now": ["1700000000"]}, s
files, errors = check.live_files([
    "a" * 64 + "  ./app.py",
    "b" * 64 + "  ./static/app.js",
    "c" * 64 + "  ./app.py.bak-2026-11-30-qr",
    "d" * 64 + "  ./app.py.pre-catalog-lines",
    "e" * 64 + "  ./package-lock.json",
    "Error response from daemon: container x is not running",
])
assert files == {"app.py": "a" * 64, "static/app.js": "b" * 64}, files
assert errors == ["Error response from daemon: container x is not running"], errors

# 4. VPS health: a stopped container, a stale and a missing backup, a full disk.
now = 1_800_000_000
lines, bad = check.check_vps({
    "ps": ["htp-crm-app|Up 2 hours", "thuchi-app|Exited (1) 3 minutes ago", "caddy|Up 3 weeks (unhealthy)"],
    "backups": [f"{now - 30 * 3600} /opt/backups/htp-crm-2026-12-08.db.gz"],
    "disk": ["/dev/sda1 50331648 45000000 5331648 90% /"],
    "now": [str(now)],
})
assert bad == 5, (bad, lines)  # 2 containers + stale crm + missing thuchi + disk
assert "thuchi-app" in lines[0] and "caddy" in lines[0] and "htp-crm-app" not in lines[0], lines
assert "htp-crm 30 h old (STALE)" in lines[1] and "htp-thuchi MISSING" in lines[1], lines
_, bad = check.check_vps({"ps": ["a|Up 1 hour"], "disk": ["x 1 1 1 53% /"], "now": [str(now)],
                          "backups": [f"{now - 3600} /opt/backups/htp-crm-2026-12-09.db.gz",
                                      f"{now - 3600} /opt/backups/htp-thuchi-2026-12-09.db.gz"]})
assert bad == 0

print("ALL RELEASE KEEPER SMOKE TESTS PASSED")

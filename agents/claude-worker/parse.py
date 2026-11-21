#!/usr/bin/env python3
"""Classify one `claude -p --output-format json` run.

Prints a single line to stdout:
  OK <tokens> <cost_usd>   - run succeeded
  LIMIT                    - quota exhausted, caller should wait and retry
  FAIL <reason>            - anything else, caller should count an attempt

Reads the raw captured output (stdout+stderr) on stdin. The CLI prints plain
text rather than JSON when it dies early, so a JSON parse failure is expected
and is classified on the raw text instead.
"""
import json
import re
import sys

LIMIT_RE = re.compile(
    r"(usage limit|limit reached|rate.?limit|quota exceeded|"
    r"resets at|upgrade to increase|too many requests|\b429\b)",
    re.I,
)


def emit(line: str) -> None:
    print(line)
    raise SystemExit(0)


raw = sys.stdin.read()

try:
    doc = json.loads(raw)
except Exception:
    # Not JSON: the CLI bailed before producing a result envelope.
    emit("LIMIT" if LIMIT_RE.search(raw) else "FAIL non-json-output")

if not isinstance(doc, dict):
    emit("FAIL unexpected-json-shape")

if doc.get("is_error"):
    blob = json.dumps(doc)
    if LIMIT_RE.search(blob):
        emit("LIMIT")
    emit("FAIL %s" % (doc.get("subtype") or "is_error"))

usage = doc.get("usage") or {}
tokens = sum(v for v in usage.values() if isinstance(v, int))
cost = doc.get("total_cost_usd")
emit("OK %d %s" % (tokens, "" if cost is None else cost))

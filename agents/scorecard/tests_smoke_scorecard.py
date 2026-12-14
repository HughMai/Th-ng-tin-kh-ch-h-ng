"""Smoke test: the Monday scorecard's week maths (no SSH, no VPS).

    python agents/scorecard/tests_smoke_scorecard.py
"""
import sys
from datetime import date

import scorecard as sc

sys.stdout.reconfigure(encoding="utf-8")
M = 1_000_000

# 1. Weeks and dates: Mon-Sun, newest first; a UTC timestamp late on Sunday is Monday in Vietnam.
weeks = sc.weeks_back(date(2026, 11, 30))
assert weeks[0] == (date(2026, 11, 30), date(2026, 12, 6)) and weeks[1] == (date(2026, 11, 23), date(2026, 11, 29)), weeks
assert len(weeks) == 5 and weeks[4][0] == date(2026, 11, 2)
assert sc.vn_day("2026-11-29 18:30:00") == date(2026, 11, 30)
assert sc.vn_day("2026-12-06") == date(2026, 12, 6)

data = {
    "customers": [
        [1, "KH", "gioi_thieu", "2026-12-01 03:00:00", None],
        [2, "DL", "gioi_thieu", "2026-10-01 03:00:00", "Nam Hữu"],
        [3, "KH", "facebook", "2026-11-29 18:30:00", None],  # Monday 30/11 in Vietnam
        [4, "KH", "google", "2026-11-10 02:00:00", None],
    ],
    "orders": [
        [1, 50 * M, "2026-12-02 02:00:00"],
        [2, 30 * M, "2026-12-05 23:30:00"],  # Sunday 06/12 in Vietnam
        [2, 20 * M, "2026-11-24 01:00:00"],
        [4, 10 * M, "2026-11-12 01:00:00"],
    ],
    "quotes": [[50 * M, "won", "2026-12-01 05:00:00"], [8 * M, "sent", "2026-12-03 01:00:00"],
               [3 * M, "chasing", "2026-11-20 01:00:00"]],
    "payments": [[20 * M, "2026-12-02"], [5 * M, "2026-11-25"], [1 * M, None]],
    "debt": [["charge", 30 * M, "2026-11-24"], ["charge", 30 * M, "2026-12-06"],
             ["payment", 5 * M, "2026-12-03"], ["payment", 10 * M, "2026-12-07"]],  # the last one is next week
    "thuchi": [["chi", 2 * M, "2026-12-04"], ["thu", 1 * M, "2026-12-01"]],
    "google": {"2026-12-06": {"day": 200_000, "d7": 1_400_000, "mtd": 1_500_000}},
    "meta": {"2026-12-01": 100_000.0, "2026-11-25": 50_000.0},
}

# 2. One week's numbers.
w = sc.compute(data, weeks)
cur, prev = w[0], w[1]
assert cur["orders"] == (2, 80 * M) and cur["dealer_orders"] == (1, 30 * M), cur
assert cur["dealers"] == ["Nam Hữu"]
assert cur["new_quotes"] == (2, 58 * M)
assert cur["new_customers"] == {"gioi_thieu": 1, "facebook": 1}, cur["new_customers"]
assert (cur["collected_khach"], cur["collected_dl"], cur["thu_other"], cur["chi"]) == (20 * M, 5 * M, 1 * M, 2 * M)
assert cur["cong_no"] == 55 * M and prev["cong_no"] == 30 * M, (cur["cong_no"], prev["cong_no"])
assert cur["meta"] == 100_000 and prev["meta"] == 50_000
assert cur["google"] == 1_400_000 and prev["google"] is None
assert prev["orders"] == (1, 20 * M)

# 3. Where customers came from: Google's spend is unknown for weeks without a payload, never a partial sum.
rows = {r[0]: r[1:] for r in sc.funnel(data, w[:4])}
assert rows["facebook"] == (150_000, 1, 0), rows
assert rows["google"] == (None, 1, 1), rows
assert rows["gioi_thieu"] == (None, 1, 1), rows

# 4. The rendered scorecard.
text = sc.render(data, weeks)
assert "| Orders | 2 · 80.0M ▲ | 0.5 · 7.5M |" in text, text  # 2 orders (30M) in the 4 weeks before
assert "| Collected | 25.0M ▲ (khách 20.0M, đại lý 5.0M, thu khác 1.0M) | 1.2M |" in text, text
assert "| Chi in Thu Chi | 2.0M ▲ | 0 |" in text, text
assert "| Công nợ đại lý, end of week | 55.0M (+25.0M charged minus paid in the week) |  |" in text, text
assert "| Google ad spend | 1.4M | n/a |" in text, text
assert "| facebook | 150k | 1 | 0 | no order yet |" in text, text
assert "| google | n/a | 1 | 1 | n/a |" in text, text
assert "- Dealers who ordered: Nam Hữu" in text and "- Open quotes now: 2 · 11.0M" in text, text
assert sc.m(850_000) == "850k" and sc.m(-2_500_000) == "-2.5M" and sc.m(None) == "n/a"

# 5. No Google payload on Sunday (no open search terms that day): Saturday's stands in, labelled with its date.
sat = {**data, "google": {"2026-12-05": {"day": 200_000, "d7": 1_300_000, "mtd": 1_400_000},
                          "2026-12-07": {"day": 1, "d7": 9_999_999, "mtd": 1}}}  # next week's: ignored
assert sc.compute(sat, weeks)[0]["google"] == 1_300_000
assert "| Google ad spend | 1.3M (7 days to 05/12) | n/a |" in sc.render(sat, weeks)

# 6. Meta down: its spend shows n/a and the reason, nothing else breaks.
text = sc.render({**data, "meta_error": "token dead"}, weeks)
assert "| Facebook ad spend | n/a | n/a |" in text and "Meta failed: token dead" in text, text

print("ALL SCORECARD SMOKE TESTS PASSED")

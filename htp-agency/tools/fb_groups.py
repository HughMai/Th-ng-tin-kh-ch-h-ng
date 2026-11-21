#!/usr/bin/env python3
"""Find and join the Facebook groups where ĐBSCL people ask for doors, as HTP's staff account.

    python htp-agency/tools/fb_groups.py find           # search Facebook for groups, rank them
    python htp-agency/tools/fb_groups.py show           # re-rank what's saved, no Facebook
    python htp-agency/tools/fb_groups.py join <id|slug> ...  # join these, a few minutes apart

Results live in htp-agency/leads/groups.json; lead_scout.py also searches inside
every group joined here. At most 5 joins a day: a brand-new account that joins
many groups at once gets "you can't join groups right now" or a checkpoint. (Joins made by ✅ on a lead
have no cap: each one is a lead Hughie approved.)
PC only, like fb_browser.py.
"""
import json
import random
import re
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fb_browser  # noqa: E402

FILE = Path(__file__).resolve().parents[1] / "leads" / "groups.json"
MAX_JOINS_A_DAY = 5

QUERIES = ["xây dựng Cần Thơ", "rao vặt Cần Thơ", "chợ Cần Thơ", "sửa nhà Cần Thơ",
           "xây dựng Vĩnh Long", "rao vặt Vĩnh Long", "xây dựng Hậu Giang", "rao vặt Hậu Giang",
           "xây dựng Sóc Trăng", "rao vặt Sóc Trăng", "xây dựng An Giang", "rao vặt Long Xuyên",
           "chợ Trà Vinh", "xây dựng Đồng Tháp", "xây dựng miền Tây"]
REGION = re.compile(r"cần thơ|\bct\b|ninh kiều|cái răng|bình thủy|ô môn|thốt nốt|phong điền|vĩnh long|trà vinh|"
                    r"hậu giang|vị thanh|ngã bảy|sóc trăng|an giang|long xuyên|châu đốc|đồng tháp|cao lãnh|"
                    r"sa đéc|kiên giang|rạch giá|bến tre|tiền giang|mỹ tho|bạc liêu|cà mau|miền tây|tây nam bộ", re.I)
# Renters, land brokers and food sellers don't buy doors; leads so far came from building and local market groups.
OFF_TOPIC = re.compile(r"việc làm|tuyển|trắc đạc|du lịch|tour|ăn uống|ăn vặt|ẩm thực|quán|học|xe |ô tô|điện thoại|"
                       r"game|thời trang|mỹ phẩm|thú cưng|cây cảnh|thuê|trọ|phòng|nhà đất|bất động sản|bđs|đất nền|"
                       r"mặt bằng|hẹn hò|kết bạn", re.I)
BUILD = re.compile(r"xây|nội thất|sửa nhà|thợ|thầu|vật liệu|cửa", re.I)


def load() -> dict:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}


def save(groups: dict) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(groups, ensure_ascii=False, indent=1), encoding="utf-8")


def score(g: dict) -> float:
    """0 = skip. Otherwise busier and building-related ranks higher; size only breaks ties."""
    if not REGION.search(g["name"]) or OFF_TOPIC.search(g["name"]):
        return 0
    return round(min(g["posts_day"], 100) * (1.5 if BUILD.search(g["name"]) else 1) + min(g["members"], 100_000) / 10_000, 1)


def find() -> None:
    groups = load()
    for g in fb_browser.find_groups(QUERIES):
        gid = g.pop("id")
        groups[gid] = {**groups.get(gid, {}), **g, "found": f"{date.today()}"}
    save(groups)
    show()


def show() -> None:
    groups = load()
    for g in groups.values():
        g["score"] = score(g)
    save(groups)
    ranked = sorted(((k, g) for k, g in groups.items() if g["score"]), key=lambda kg: -kg[1]["score"])
    print(f"{len(groups)} groups found, {len(ranked)} relevant to HTP:\n")
    for k, g in ranked[:40]:
        state = (g.get("join") or {}).get("state") or g["join_state"]
        print(f"{g['score']:6.1f}  {k:>17}  {state:10.10}  {'Q' if g['questions'] else ' '}  {g['name'][:55]}  ({g['snippet']})")


def joins_left(groups: dict | None = None) -> int:
    """Joins still allowed today (joins from `join` and from ✅ on a lead both count)."""
    today = f"{date.today()}"
    done = sum((g.get("join") or {}).get("at", "").startswith(today)
               and g["join"]["state"] in ("joined", "requested", "questions") for g in (groups or load()).values())
    return MAX_JOINS_A_DAY - done


def _entry(groups: dict, gid: str) -> dict:
    """The group's record; a group seen elsewhere (e.g. a lead's link) gets a bare one."""
    return groups.setdefault(gid, {"name": gid, "url": f"https://www.facebook.com/groups/{gid}/", "snippet": "",
                                   "private": False, "members": 0, "posts_day": 0, "join_state": "",
                                   "questions": False, "query": "lead", "found": f"{date.today()}"})


def record(post_url: str, state: str, note: str) -> None:
    """Note a join made while commenting on a lead (lead_scout ✅)."""
    m = re.search(r"/groups/([^/?#]+)", post_url)
    if m:
        groups = load()
        _entry(groups, m.group(1))["join"] = {"state": state, "note": note, "at": f"{date.today()} {time.strftime('%H:%M')}"}
        save(groups)


def join(ids: list[str]) -> None:
    groups = load()
    for n, gid in enumerate(ids):
        if joins_left(groups) <= 0:
            print(f"stop: {MAX_JOINS_A_DAY} joins already today, the rest tomorrow")
            break
        g = _entry(groups, gid)
        if n:
            time.sleep(random.uniform(90, 240))  # a person doesn't join groups back to back
        state, note = fb_browser.join_group(g["url"])
        g["join"] = {"state": state, "note": note, "at": f"{date.today()} {time.strftime('%H:%M')}"}
        save(groups)
        print(f"{state:9}  {g['name'][:60]}  {note}")
        if "checkpoint" in note:
            break


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:2] == ["find"]:
        find()
    elif sys.argv[1:2] == ["show"]:
        show()
    elif sys.argv[1:2] == ["join"] and len(sys.argv) > 2:
        join(sys.argv[2:])
    else:
        sys.exit(__doc__)

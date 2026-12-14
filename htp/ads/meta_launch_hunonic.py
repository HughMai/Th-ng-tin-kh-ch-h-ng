"""Launch the Hunonic switch ads (H1 to H3) as one Click-to-Messenger campaign on Meta.

  python htp/ads/meta_launch_hunonic.py --dry-run               # parse the copy, show what would be sent
  python htp/ads/meta_launch_hunonic.py                          # campaign + ad set + 3 ads, all PAUSED
  python htp/ads/meta_launch_hunonic.py --campaign <id>          # add the 3 ads to that campaign's ad set
  python htp/ads/meta_launch_hunonic.py --activate <campaign_id> # switch them on; the 7 days start then
  python htp/ads/meta_launch_hunonic.py --answers <campaign_id>  # show what each live ad's question buttons will answer
  python htp/ads/meta_launch_hunonic.py --answers <campaign_id> --send  # put ANSWERS on the live ads (Meta re-reviews)
  (--account act_2936657853382235 picks "HTP Door - Ads" when the login sees two accounts.)
The app that owns the token (HTP Automation) must be in Live mode, or Meta refuses the ads
(code 100/1885183).

Copy comes from meta-ads-hunonic-2026-11-26.md (each H section's "Primary text" block and its
Headline / Description line), images from creatives/2026-11-26/. Token: FB_USER_TOKEN in
product/htp-crm/.env with ads_management; a short-lived one is swapped for a 60-day one.
"""
import ast
import base64
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = HERE.parents[1] / "product/htp-crm/.env"
DOC = HERE / "meta-ads-hunonic-2026-11-26.md"
IMG = HERE / "creatives/2026-11-26"
GRAPH = "https://graph.facebook.com/v21.0/"
VN = timezone(timedelta(hours=7))

ADS = {"H1": "h1-hunonic-mo-bang-dien-thoai-1080x1350.png",
       "H2": "h2-hunonic-nha-5-nguoi-1080x1350.png",
       "H3": "h3-hunonic-cup-wifi-1080x1350.png"}
XUONG = (10.0477682, 105.7590847)  # 235-237 Võ Văn Kiệt, Bình Thủy
RADIUS_KM, DAILY_VND, DAYS = 20, 100_000, 7
GREETING = "Dạ Hưng Thành Phát ở Bình Thủy đây ạ. Anh/chị bấm câu hỏi bên dưới hoặc nhắn thẳng cho bên em nha."
# Meta sends the answer the moment someone taps the question: no app, no App Review.
# Each ends on one easy question, the AI's next step (messenger_ai.md), never a phone number: on 5–8/12
# 10 of 14 chats stopped at "cho em xin số điện thoại". Copied in product/htp-crm/messenger.py AD_ANSWERED.
ANSWERS = {
    "Cửa cuốn nhà mình lắp được không?":
        "Dạ cửa có motor, đang bấm remote là đa số lắp được ạ. Lắp xong anh/chị bấm thử, cửa chạy được rồi mới trả tiền. "
        "Cửa nhà mình đang bấm bằng remote phải không ạ?",
    "800k gồm những gì?":
        "Dạ 800k là gồm công tắc với công lắp, không phát sinh gì thêm ạ. Kỹ thuật tới nhà lắp khoảng 1 tiếng, anh/chị "
        "bấm thử thấy cửa chạy rồi mới trả tiền. Remote cũ vẫn xài bình thường. Trong 1 năm có lỗi do nhà sản xuất thì "
        "bên em qua tận nhà đổi cái mới. Cửa nhà mình đang bấm bằng remote phải không ạ?",
    "Khi nào qua lắp được?":
        "Dạ Chủ nhật bên em vẫn đi lắp ạ. Lắp khoảng 1 tiếng, cửa chạy được rồi anh/chị mới trả tiền. "
        "Nhà mình ở khu nào để em hẹn kỹ thuật qua ạ?",
}
WELCOME = {"type": "VISUAL_EDITOR", "version": 2, "landing_screen_type": "welcome_message", "media_type": "text",
           "text_format": {"customer_action_type": "ice_breakers",
                           "message": {"ice_breakers": [{"title": q, "response": a} for q, a in ANSWERS.items()],
                                       "quick_replies": [], "text": GREETING}},
           "user_edit": False, "surface": "visual_editor_new"}


class MetaError(Exception):
    pass


def call(method, path, tok, **params):
    data = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list, bool)) else str(v) for k, v in params.items()}
    if tok:
        data["access_token"] = tok
    body = urllib.parse.urlencode(data)
    req = (urllib.request.Request(GRAPH + path + "?" + body) if method == "GET"
           else urllib.request.Request(GRAPH + path, data=body.encode(), method="POST"))
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        err = json.load(e).get("error", {})
        raise MetaError(f"{method} {path}: {err.get('message')} (code {err.get('code')}/{err.get('error_subcode')}) "
                        f"{err.get('error_user_title', '')} {err.get('error_user_msg', '')}".strip())


def env():
    return dict(re.findall(r'(?m)^\s*([A-Z_]+)\s*=\s*"?([^"\r\n]*)"?\s*$', ENV.read_text(encoding="utf-8")))


def copy(ad):
    """(primary text, headline, description) for H1/H2/H3, straight from the ads doc."""
    sec = re.search(rf"(?ms)^### {ad}\. .*?(?=^### )", DOC.read_text(encoding="utf-8")).group(0)
    text = re.search(r"(?ms)^Primary text:\n```\n(.*?)\n```", sec).group(1).strip()
    head, desc = re.search(r"Headline: `([^`]+)` · Description: `([^`]+)`", sec).groups()
    return text, head, desc


def token(e):
    tok = e.get("FB_USER_TOKEN", "")
    info = call("GET", "debug_token", f"{e['FB_APP_ID']}|{e['FB_APP_SECRET']}", input_token=tok)["data"]
    if not info.get("is_valid"):
        sys.exit("FB_USER_TOKEN is not valid. Make one in Graph API Explorer (app HTP Automation, User Token, "
                 "permissions ads_management, ads_read, pages_manage_ads, pages_read_engagement, business_management) "
                 "and paste it into product/htp-crm/.env as FB_USER_TOKEN=...")
    if "ads_management" not in info.get("scopes", []):
        sys.exit("FB_USER_TOKEN has no ads_management permission")
    if info.get("expires_at") and info["expires_at"] - time.time() < 3 * 86400:  # short-lived: swap for 60 days
        tok = call("GET", "oauth/access_token", None, grant_type="fb_exchange_token", client_id=e["FB_APP_ID"],
                   client_secret=e["FB_APP_SECRET"], fb_exchange_token=tok)["access_token"]
        raw = ENV.read_bytes().decode("utf-8")
        ENV.write_bytes(re.sub(r"(?m)^FB_USER_TOKEN=[^\r\n]*", lambda _: "FB_USER_TOKEN=" + tok, raw).encode("utf-8"))
        print("FB_USER_TOKEN swapped for a 60-day token in product/htp-crm/.env")
    return tok


def account(tok, want):
    accts = call("GET", "me/adaccounts", tok, fields="id,name,account_status,currency,timezone_name")["data"]
    live = [a for a in accts if a["account_status"] == 1 and want in ("", a["id"])]
    if len(live) != 1:
        sys.exit("Pick the ad account with --account act_...: " + json.dumps(accts, ensure_ascii=False))
    if live[0]["currency"] != "VND":
        sys.exit(f"Ad account currency is {live[0]['currency']}; the budget here assumes VND")
    print("Ad account:", live[0]["id"], live[0]["name"])
    return live[0]["id"]


def create(tok, act, page, camp=None):
    hashes = {}
    for ad, f in ADS.items():
        r = call("POST", f"{act}/adimages", tok, bytes=base64.b64encode((IMG / f).read_bytes()).decode(), name=f)
        hashes[ad] = next(iter(r["images"].values()))["hash"]
    if camp:  # resume: add the ads to the ad set an earlier run made
        adset = call("GET", f"{camp}/adsets", tok, fields="id")["data"][0]["id"]
        print("Reusing campaign", camp, "and ad set", adset)
    else:
        camp = call("POST", f"{act}/campaigns", tok, name="HTP · Công tắc Hunonic · Messenger · 12/2026",
                    objective="OUTCOME_ENGAGEMENT", status="PAUSED", special_ad_categories=[],
                    is_adset_budget_sharing_enabled=False)["id"]  # Meta requires it without a campaign budget
        print("Campaign (paused):", camp)
        start = datetime.now(VN).replace(microsecond=0) + timedelta(minutes=10)
        adset = call("POST", f"{act}/adsets", tok, name=f"Cần Thơ {RADIUS_KM} km quanh xưởng · 25-60", campaign_id=camp,
                     daily_budget=DAILY_VND, billing_event="IMPRESSIONS", optimization_goal="CONVERSATIONS",
                     destination_type="MESSENGER", bid_strategy="LOWEST_COST_WITHOUT_CAP", promoted_object={"page_id": page},
                     targeting={"geo_locations": {"custom_locations": [{"latitude": XUONG[0], "longitude": XUONG[1],
                                                                        "radius": RADIUS_KM, "distance_unit": "kilometer"}]},
                                "age_min": 25, "age_max": 60, "targeting_automation": {"advantage_audience": 0}},
                     start_time=start.isoformat(), end_time=(start + timedelta(days=DAYS)).isoformat(), status="PAUSED")["id"]
        print("Ad set (paused):", adset)
    ads = {}
    for ad in ADS:
        text, head, desc = copy(ad)
        link = {"image_hash": hashes[ad], "message": text, "name": head, "description": desc,
                "link": "https://fb.com/messenger_doc/",
                "call_to_action": {"type": "MESSAGE_PAGE", "value": {"app_destination": "MESSENGER"}},
                "page_welcome_message": json.dumps(WELCOME, ensure_ascii=False)}
        try:
            cr = call("POST", f"{act}/adcreatives", tok, name=f"Hunonic {ad}", object_story_spec={"page_id": page, "link_data": link})
        except MetaError as e:  # the welcome-message JSON is the fussy part; Meta's default greeting still works
            print(f"{ad}: welcome message refused ({e}); using Meta's default greeting")
            link.pop("page_welcome_message")
            cr = call("POST", f"{act}/adcreatives", tok, name=f"Hunonic {ad}", object_story_spec={"page_id": page, "link_data": link})
        ads[ad] = call("POST", f"{act}/ads", tok, name=f"Hunonic {ad}", adset_id=adset,
                       creative={"creative_id": cr["id"]}, status="PAUSED")["id"]
    print(json.dumps({"campaign": camp, "adset": adset, "ads": ads}, indent=1))
    for ad, ad_id in ads.items():
        body = call("GET", f"{ad_id}/previews", tok, ad_format="MOBILE_FEED_STANDARD")["data"][0]["body"]
        print(f"{ad} preview:", re.search(r'src="([^"]+)"', body).group(1).replace("&amp;", "&"))
    print(f"Ads Manager: https://adsmanager.facebook.com/adsmanager/manage/campaigns?act={act[4:]}&selected_campaign_ids={camp}")


def activate(tok, camp):
    end = (datetime.now(VN).replace(microsecond=0) + timedelta(days=DAYS)).isoformat()  # the 7 days start now
    for o in call("GET", f"{camp}/ads", tok, fields="id")["data"]:
        call("POST", o["id"], tok, status="ACTIVE")
    for o in call("GET", f"{camp}/adsets", tok, fields="id")["data"]:
        call("POST", o["id"], tok, status="ACTIVE", end_time=end)
    call("POST", camp, tok, status="ACTIVE")
    print("ACTIVE:", camp, "until", end)


def answer(tok, camp, send):
    """Put ANSWERS on the question buttons of a live campaign's ads. Only the answers change: each ad keeps its own
    greeting, copy and images. The new creative goes on the same ad, so its numbers stay; Meta re-reviews the ad."""
    fields = "id,name,account_id,creative{object_story_spec,asset_feed_spec,degrees_of_freedom_spec}"
    for ad in call("GET", f"{camp}/ads", tok, fields=fields)["data"]:
        spec = {k: v for k, v in ad["creative"].items() if k != "id"}
        # Meta returns the retired standard_enhancements bundle but refuses it on write (100/3858504)
        (spec.get("degrees_of_freedom_spec") or {}).get("creative_features_spec", {}).pop("standard_enhancements", None)
        # H3 was edited into an Advantage+ asset feed, which keeps the template there instead of in link_data
        holder = (spec.get("asset_feed_spec") or {}).get("additional_data") or spec["object_story_spec"]["link_data"]
        w = json.loads(holder.get("page_welcome_message") or "{}")
        ibs = w.get("text_format", {}).get("message", {}).get("ice_breakers", [])
        if not ibs:
            print(f"{ad['name']}: no question buttons, skipped")
            continue
        for ib in ibs:
            ib["response"] = ANSWERS.get(ib["title"], ib.get("response") or "")
            print(f"{ad['name']} | {ib['title']} -> {ib['response'] or '(no answer)'}")
        if send:
            holder["page_welcome_message"] = json.dumps(w, ensure_ascii=False)
            cr = call("POST", f"act_{ad['account_id']}/adcreatives", tok, name=f"{ad['name']} · trả lời tự động", **spec)
            call("POST", ad["id"], tok, creative={"creative_id": cr["id"]})
            print(f"{ad['name']}: creative {cr['id']} is on the ad; Meta re-reviews it")


def dry_run():
    for ad, f in ADS.items():
        text, head, desc = copy(ad)
        assert (IMG / f).is_file(), f
        assert "đục tường" not in (text + head + desc).lower(), ad
        assert "mới trả tiền" in text and "800k" in text + head, f"{ad}: the offer left the copy"
        assert any(w in head.lower() for w in ("công tắc", "wi-fi", "hunonic")), f"{ad}: the bot can't route {head}"
        print(f"{ad} | {head} | {desc} | {len(text.split())} words | {text.splitlines()[0]}")
    for q, a in ANSWERS.items():
        assert a.endswith("ạ?") and "số điện thoại" not in a and "trọn gói" not in a, q
    # The CRM tells Meta's answers from a person's by exact text (messenger.AD_ANSWERED): a drifted copy
    # would count a button's answer as the family replying and silence the AI on that chat.
    bot = ast.parse((HERE.parents[1] / "product/htp-crm/messenger.py").read_text(encoding="utf-8"))
    bot = next(ast.literal_eval(n.value) for n in bot.body
               if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "AD_ANSWERED")
    assert all(bot.get(q) == a for q, a in ANSWERS.items()), "product/htp-crm/messenger.py AD_ANSWERED differs from ANSWERS"
    print(f"Targeting: pin {XUONG}, {RADIUS_KM} km, 25-60, {DAILY_VND:,}đ/day for {DAYS} days, Messenger conversations")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--dry-run" in args:
        dry_run()
        sys.exit()
    e = env()
    tok = token(e)
    try:
        if "--activate" in args:
            activate(tok, args[args.index("--activate") + 1])
        elif "--answers" in args:
            answer(tok, args[args.index("--answers") + 1], "--send" in args)
        else:
            want = args[args.index("--account") + 1] if "--account" in args else ""
            camp = args[args.index("--campaign") + 1] if "--campaign" in args else None
            create(tok, account(tok, want), e["FB_PAGE_ID"], camp)
    except MetaError as err:
        sys.exit(f"Meta API error: {err}")

"""Make the Studio's "Mở thử cửa" clips in Google Flow (/u/3) through Orca's browser, one at a time, from the
start frames already uploaded to the project (prep_veo_frames.py), and save each to veo-raw/<id>.mp4.
Then run encode_veo.py. shortcut: scrapes Flow's Vietnamese UI (12/12); if it changes, look with `orca screenshot`.

Usage: python flow_veo.py [--force] [clip_id ...]
"""
import json, os, sys, time, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
import gemini_orca as go  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
VEO_RAW = os.path.join(HERE, "veo-raw")
PROJECT = "https://flow.google.com/u/3/project/2266739b-e5ac-4a8d-a89c-318bd140f473"
LOCK = "Locked-off tripod shot: the camera does not move, zoom or pan at all. "
TAIL = " The door ends open and stays open to the last frame; it never closes again. Everything else (wall, plants, lighting, furniture) stays exactly still. Slow, calm, realistic motion. No people, no text."
PROMPTS = {
    "di-quay-4": "The two middle glass door leaves of the dark grey aluminium door unlatch and swing fully open outward toward the camera, "
                 "about 90 degrees, until they stand flat against the outer leaves, then hold open.",
    "di-truot": "The two middle sliding glass panels of the dark grey aluminium door glide sideways in opposite directions along the track, "
                "each sliding behind its fixed outer panel, opening the centre fully, then hold.",
    "di-xep": "The bi-fold glass door folds open: its aluminium leaves concertina smoothly toward the left jamb and stack flat there, "
              "opening almost the whole span, then hold.",
    "di-truot-quay": "The glass door leaves slide left along the top track one after another, then each swings 90 degrees to stand flat "
                     "against the left wall, opening the span, then hold.",
    "di-slim": "This is a two-panel sliding door. Only the right glass panel moves: it slides smoothly to the left once, passing behind "
               "the left panel, until the right half of the doorway is fully open. The frame keeps exactly two panels and one centre "
               "mullion at all times.",
    "kinh-ban-le-san": "The two frameless tempered glass doors swing open outward toward the camera on hidden floor springs, about 80 degrees, "
                       "and slow to a cushioned stop, then hold.",
    "kinh-truot": "The frameless glass sliding door leaf rolls smoothly to the left on its exposed stainless steel top rail and rollers, "
                  "opening the doorway, then holds.",
    "so-hat-2": "Both top-hung awning window sashes push smoothly outward from the bottom edge, hinged at the top, to about 30 degrees, "
                "then hold open.",
}
VIDEOS = "[...document.querySelectorAll('img[alt=\"Hình thu nhỏ của video đã tạo\"]')]"
USER_IMG = "img[alt='Ô hiển thị hình ảnh của người dùng']"
BUTTON = """(() => { const b=[...document.querySelectorAll('button')].filter(e=>e.offsetParent).find(e=>e.innerText.includes(%s));
  b&&b.click(); return !!b })()"""
BOX = "div[aria-label='Bạn muốn hình ảnh này chuyển động như thế nào?']"


def wait(page, expr, timeout, step=3):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = go.js(page, expr)
        if v:
            return v
        time.sleep(step)
    raise TimeoutError(expr[:80])


def make(page, clip):
    go.orca("goto", "--url", PROJECT, page=page)
    wait(page, f"!!document.querySelector(\"{USER_IMG}\")", 60)
    before = go.js(page, f"{VIDEOS}.length")
    # Open any upload, then pick the start frame by its filename in the viewer's strip (grid tiles carry no name).
    go.orca("click", "--selector", USER_IMG, page=page)
    name = f"start-{clip}.png"
    wait(page, f"!!document.querySelector(\"button[aria-label='{name}']\")", 30)
    go.orca("click", "--selector", f"button[aria-label='{name}']", page=page)
    wait(page, f"document.body.innerText.split('\\n').slice(0, 12).includes('{name}')", 30)
    wait(page, BUTTON % json.dumps("Tạo ảnh động"), 30)
    wait(page, f"!!document.querySelector(\"{BOX}\")", 30)
    settings = go.js(page, "[...document.querySelectorAll('button')].find(e=>e.getAttribute('aria-label')==='Điều kiện kích hoạt cài đặt')?.innerText||''")
    if "720p" not in settings or "8 giây" not in settings or "16_9" not in settings:
        raise RuntimeError(f"unexpected settings: {settings!r}")
    go.orca("click", "--selector", BOX, page=page)
    go.orca("inserttext", "--text", LOCK + PROMPTS[clip] + TAIL, page=page)
    time.sleep(1)
    go.orca("click", "--selector", "button[aria-label='Bắt đầu tạo']", page=page)
    time.sleep(5)
    # done when a new video thumbnail exists and no tile shows a progress percentage; reload, the grid can go stale
    t0 = time.time()
    while not go.js(page, f"{VIDEOS}.length > {before} && !/\\d+%/.test(document.body.innerText)"):
        if time.time() - t0 > 1500:
            raise TimeoutError("no new video after 25 min")
        time.sleep(30)
        go.orca("goto", "--url", PROJECT, page=page)
        time.sleep(5)
    go.js(page, f"(() => {{ {VIDEOS}[0].click(); return 1 }})()")
    src = wait(page, "document.querySelector('video')?.currentSrc || ''", 60)
    title = go.js(page, "document.title")
    out = os.path.join(VEO_RAW, f"{clip}.mp4")
    urllib.request.urlretrieve(src, out)
    return os.path.getsize(out) // 1024, title


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    force = "--force" in args
    clips = [a for a in args if a != "--force"] or list(PROMPTS)
    if not force:
        clips = [c for c in clips if not os.path.exists(os.path.join(VEO_RAW, f"{c}.mp4"))]
    page = go.orca("tab", "create", "--url", "about:blank", "--profile", go.PROFILE, "--worktree", go.WORKTREE)["browserPageId"]
    try:
        for clip in clips:
            t0 = time.time()
            try:
                kb, title = make(page, clip)
                print(f"{clip}: ok {time.time() - t0:.0f}s {kb}KB ({title})", flush=True)
            except Exception as e:
                print(f"{clip}: FAIL {str(e)[:200]}", flush=True)
    finally:
        go.close_tab(page)


if __name__ == "__main__":
    main()

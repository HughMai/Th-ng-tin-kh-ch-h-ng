"""Generate one image in the Gemini web app and save it.

`gen` runs in Orca's built-in browser (tools/gemini_orca.py, since 10/12; Orca must be running). `text`, `menu`,
`peek` and `last` still use tools/gemini_web.py's CDP session (Edge on port 9333, logged-in profile).
Usage:
  python gemini_img.py peek                      # screenshot the Gemini tab -> peek.png
  python gemini_img.py gen <prompt.txt> <out.png> [--attach ref.jpg ...]
shortcut: scrapes Gemini's DOM (no API); if the web UI changes, re-check selectors with `peek`.
"""
import base64, sys, time
from pathlib import Path

sys.path.insert(0, r"C:\Users\mth97\Enki\tools")
import gemini_web as gw  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = Path(__file__).parent


def attach_files(page, files):
    for f in files:
        page.locator(f"button[aria-label*='{gw.L_UPLOAD}']").first.click()
        page.wait_for_timeout(800)
        opt = page.locator(f"button:has-text('{gw.L_FILE}'), [role='menuitem']:has-text('{gw.L_FILE_ALT}')").first
        with page.expect_file_chooser() as fc:
            opt.click()
        fc.value.set_files(str(Path(f).resolve()))
        page.wait_for_timeout(3000)


def send(page, ctx, prompt, attach=(), timeout=300):
    """Fresh chat on the account's default model ('Tự động'; the named models are locked), send, wait."""
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://gemini.google.com")
    gw.dismiss_upsell(page)
    gw.start_fresh_chat(page)
    gw.dismiss_upsell(page)
    if attach:
        attach_files(page, attach)
    box = page.locator("[role='textbox']").first
    box.click()
    page.evaluate("t => navigator.clipboard.writeText(t)", prompt)
    page.keyboard.press("Control+V")
    page.wait_for_timeout(800)
    page.locator(f"button[aria-label*='{gw.L_SEND}']").first.click()
    page.wait_for_timeout(4000)
    stop = page.locator(f"button[aria-label*='{gw.L_STOP}']")
    deadline = time.time() + timeout
    while stop.count() and time.time() < deadline and not gw.cap_notice(page):  # a capped account never finishes
        page.wait_for_timeout(1500)
    page.wait_for_timeout(1500)
    return page.locator("model-response").last


def text(prompt_file, out):
    prompt = Path(prompt_file).read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser, ctx, page = gw.gemini_page(pw)
        resp = send(page, ctx, prompt, timeout=500)
        txt = ""
        try:
            resp.get_by_role("button", name=gw.L_COPY, exact=True).click(timeout=10000)
            page.wait_for_timeout(500)
            txt = page.evaluate("navigator.clipboard.readText()")
        except Exception:
            txt = resp.locator("message-content").inner_text()
        Path(out).write_text(f"<!-- gemini-web model=Tự động url={page.url} -->\n{txt}", encoding="utf-8")
        print(f"saved {out} ({len(txt)} chars)")


def gen(prompt_file, out, attach=()):
    import gemini_orca as go
    prompt = Path(prompt_file).read_text(encoding="utf-8")
    page = go.open_tab()
    try:
        spent = set()
        if (n := go.first_account(page, spent)) is None:  # /u/0 (the subscription) is banned since 07/12
            sys.exit("every signed-in Google account is restricted from Gemini")
        try:
            data, src, n = go.generate_any(page, n, prompt, attach, spent)  # moves on at an account's cap
        except go.CapReached as e:
            sys.exit(f"every signed-in Google account is capped: {e}")
    finally:
        go.close_tab(page)
    out = Path(out).with_suffix(".png")  # the canvas read-out is always PNG
    out.write_bytes(data)
    print(f"saved {out} ({len(data)} bytes) from /u/{n}")


def save_last_image(page, ctx, resp, out):
    # wait for a real generated image (not an avatar/icon) to load
    src = None
    for _ in range(60):
        srcs = resp.evaluate("""el => [...el.querySelectorAll('img')]
            .filter(i => i.naturalWidth >= 256)
            .map(i => i.currentSrc || i.src)""")
        if srcs:
            src = srcs[0]; break
        page.wait_for_timeout(1500)
    if not src:
        txt = resp.inner_text()[:600]
        page.screenshot(path=str(HERE / "gen-fail.png"))
        sys.exit(f"no image in response; text: {txt!r}")
    # full size: Gemini serves googleusercontent URLs with a size suffix
    full = src.split("=")[0] + "=s0" if "googleusercontent" in src else src
    data = None
    for url in (full, src):
        try:
            r = ctx.request.get(url, timeout=60000)  # shares the browser's cookies, no page CORS
            if r.ok and len(r.body()) > 10000:
                data = r.body(); break
            print(f"[fetch] {r.status} {len(r.body())}B for {url[:80]}")
        except Exception as e:
            print(f"[fetch] {e!s:.120} for {url[:80]}")
    if not data:  # blob: URL (revoked after load): copy the decoded <img> through a canvas
        url = "canvas"
        b64 = resp.evaluate("""el => {
            const i = [...el.querySelectorAll('img')].filter(i => i.naturalWidth >= 256)[0];
            const c = document.createElement('canvas');
            c.width = i.naturalWidth; c.height = i.naturalHeight;
            c.getContext('2d').drawImage(i, 0, 0);
            return c.toDataURL('image/png').split(',')[1];
        }""")
        data = base64.b64decode(b64) if b64 else None
    if not data:
        sys.exit(f"could not fetch image bytes from {src[:120]}")
    ext =".jpg" if data[:2] == b"\xff\xd8" else ".webp" if data[8:12] == b"WEBP" else ".png"
    out = Path(out).with_suffix(ext)
    out.write_bytes(data)
    print(f"saved {out} ({len(data)} bytes) from {url[:90]}")
    print("chat:", page.url)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "menu":
        with sync_playwright() as pw:
            browser, ctx, page = gw.gemini_page(pw)
            print("dismissed:", gw.dismiss_upsell(page))
            picker = gw.get_picker_button(page)
            picker.click()
            page.wait_for_timeout(1200)
            items = page.locator("[role='menuitem'], [role='menuitemradio']").all_inner_texts()
            print("menu:", [i.replace("\n", " | ") for i in items])
            page.screenshot(path=str(HERE / "peek.png"))
            page.keyboard.press("Escape")
    elif cmd == "peek":
        with sync_playwright() as pw:
            browser, ctx, page = gw.gemini_page(pw)
            page.screenshot(path=str(HERE / "peek.png"))
            print(page.url, "| model:", gw.get_current_model(page))
    elif cmd == "last":  # re-save the image in the chat that is open now (no new generation)
        with sync_playwright() as pw:
            browser, ctx, page = gw.gemini_page(pw)
            save_last_image(page, ctx, page.locator("model-response").last, sys.argv[2])
    elif cmd == "text":
        text(sys.argv[2], sys.argv[3])
    elif cmd == "gen":
        args = sys.argv[2:]
        att = args[args.index("--attach") + 1:] if "--attach" in args else []
        gen(args[0], args[1], att)

"""Drive Gemini 4 Argon through the gemini.google.com web app (the subscription only allows Argon there).

Runs a real Edge with its own profile + a CDP port, then attaches Playwright to it. Sign in once by hand.

  python tools/argon_web.py login                     # opens Edge; sign in with the subscribed Google account
  python tools/argon_web.py inspect                   # dumps the page's aria tree (for fixing selectors)
  python tools/argon_web.py ask x.brief.md -o x.out.md [--attach file ...] [--timeout 900]

Exit: 0 ok | 2 not signed in | 3 Argon not selectable | 4 timed out (partial written) | 1 other error
"""
import argparse, os, socket, subprocess, sys, time
from pathlib import Path

PORT = 9333
PROFILE = Path(os.environ["USERPROFILE"]) / ".argon-web-profile"
APP = "https://gemini.google.com/app"
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def port_open():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def ensure_edge():
    if port_open():
        return
    exe = next((p for p in EDGE if Path(p).exists()), None)
    if not exe:
        sys.exit("msedge.exe not found")
    subprocess.Popen([exe, f"--remote-debugging-port={PORT}", f"--user-data-dir={PROFILE}",
                      "--no-first-run", "--no-default-browser-check", APP])
    for _ in range(40):
        if port_open():
            return
        time.sleep(0.5)
    sys.exit("Edge did not open the debug port")


def gemini_page(pw):
    ensure_edge()
    browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
    ctx = browser.contexts[0]
    page = next((p for p in ctx.pages if "gemini.google.com" in p.url), None) or ctx.new_page()
    if "gemini.google.com" not in page.url:
        page.goto(APP)
    page.bring_to_front()
    return browser, ctx, page


# Gemini web UI labels (account language: Vietnamese). Fix here if Google renames them; use `inspect`.
L_PICKER = "Mở công cụ chọn chế độ"        # model picker button ("..., hiện tại là Argon Cao")
L_ARGON = "4 Argon"                         # menuitemradio "Lập trình & phân tích 4 Argon"
L_INPUT = "Nhập câu lệnh cho Gemini"        # prompt textbox
L_UPLOAD = "Nội dung tải lên và công cụ"    # + menu
L_FILE = "Tệp"                              # "Files" inside the + menu (one menu layout)
L_FILE_ALT = "Tải tệp lên"                  # "Upload files" menuitem (the other layout)
L_NEW_CHAT = "Cuộc trò chuyện mới"          # sidebar link to /app
L_YOU_SAID = "Bạn đã nói"                   # prefix of the heading on each sent prompt
L_SEND ="Gửi tin nhắn"                     # send button
L_STOP ="Ngừng tạo câu trả lời"            # shown while generating
L_COPY = "Sao chép"                         # copy-response button (exact match)


def log(page, msg):
    print(f"[argon-web] {msg}  ({page.url})", file=sys.stderr, flush=True)


def ask(ctx, page, prompt, attach, timeout):
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://gemini.google.com")
    # Leave an old chat via the app's own "new chat" control. A page.goto() away from /app/<id>
    # leaves stale state that wipes the next chat mid-reply (seen 2026-11-14, every other run).
    new_chat = page.get_by_role("link", name=L_NEW_CHAT).or_(page.get_by_role("button", name=L_NEW_CHAT))
    if "/app/" in page.url and new_chat.count():
        new_chat.first.click()
    elif not page.url.startswith(APP):
        page.goto(APP)
    page.wait_for_timeout(3000)  # the app re-renders after load and wipes anything typed earlier
    if "/app/" in page.url:
        print(f"Could not open a fresh chat (still on {page.url})", file=sys.stderr)
        return 1, None
    box = page.get_by_role("textbox", name=L_INPUT)
    try:
        box.wait_for(timeout=20000)
    except Exception:
        print("Prompt box not found: not signed in? Run: python tools/argon_web.py login", file=sys.stderr)
        return 2, None
    picker = page.get_by_role("button", name=L_PICKER)
    if "Argon" not in (picker.get_attribute("aria-label") or ""):
        picker.click()
        page.get_by_role("menuitemradio", name=L_ARGON).click()
        page.wait_for_timeout(800)
        if "Argon" not in (picker.get_attribute("aria-label") or ""):
            print("Could not select Argon", file=sys.stderr)
            return 3, None
    model = picker.get_attribute("aria-label").split(",")[-1].replace("hiện tại là", "").strip()
    log(page, f"fresh chat, {model}")

    for f in attach:
        file_btn = page.get_by_role("button", name=L_FILE, exact=True).or_(
            page.get_by_role("menuitem", name=L_FILE_ALT)).first
        for _ in range(3):  # the + menu sometimes ignores the first click
            page.get_by_role("button", name=L_UPLOAD).click()
            try:
                file_btn.wait_for(timeout=3000)
                break
            except Exception:
                page.keyboard.press("Escape")
        with page.expect_file_chooser() as fc:
            file_btn.click()
        fc.value.set_files(str(Path(f).resolve()))
        page.wait_for_timeout(4000)  # let the upload finish before sending
        log(page, f"attached {f}")

    # Paste, don't fill: fill() types "\n" as Enter, which sends half the prompt early.
    page.evaluate("t => navigator.clipboard.writeText(t)", prompt)
    box.click()
    page.keyboard.press("Control+V")
    page.wait_for_timeout(1500)  # long pastes turn into an attachment chip
    if not box.inner_text().strip() and len(prompt) < 2000:
        print("Prompt did not land in the input box", file=sys.stderr)
        return 1, None
    page.get_by_role("button", name=L_SEND).click()

    # Proof it was sent: our own prompt shows up as a "Bạn đã nói ..." heading in this chat.
    first_line = next(l for l in prompt.splitlines() if l.strip()).strip()[:40]
    sent = page.get_by_role("heading", name=f"{L_YOU_SAID} {first_line}")
    try:
        sent.first.wait_for(timeout=60000)
    except Exception:
        print("Message was not sent (prompt never appeared in the chat)", file=sys.stderr)
        return 1, None
    log(page, "sent")
    page.wait_for_timeout(3000)
    stop = page.get_by_role("button", name=L_STOP)
    log(page, f"generating={stop.count()>0} replies={page.locator('model-response').count()}")
    deadline = time.time() + timeout
    while stop.count() and time.time() < deadline:
        page.wait_for_timeout(2000)
    finished = stop.count() == 0
    log(page, f"finished={finished} replies={page.locator('model-response').count()} sent_visible={sent.count()}")

    if not sent.count() or not page.locator("model-response").count():
        print("Chat vanished before a reply was captured; check the Edge window and retry", file=sys.stderr)
        return 1, None
    last = page.locator("model-response").last
    text = None
    if finished:
        try:
            last.get_by_role("button", name=L_COPY, exact=True).click(timeout=15000)
            page.wait_for_timeout(500)
            text = page.evaluate("navigator.clipboard.readText()")
        except Exception:
            text = None
    if not text:
        text = last.locator("message-content").inner_text()
    header = f"<!-- argon-web model={model} url={page.url} finished={finished} -->\n"
    return (0 if finished else 4), header + text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["login", "inspect", "ask"])
    ap.add_argument("brief", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--attach", nargs="*", default=[])
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser, ctx, page = gemini_page(pw)
        if a.cmd == "login":
            print("Edge is open. Sign in to gemini.google.com with the subscribed account, then run: inspect")
            return 0
        if a.cmd == "inspect":
            page.wait_for_load_state("domcontentloaded")
            print(page.url)
            print(page.locator("body").aria_snapshot())
            return 0
        if not a.brief:
            ap.error("ask needs a brief file")
        code, text = ask(ctx, page, Path(a.brief).read_text(encoding="utf-8"), a.attach, a.timeout)
        if text is not None:
            out = Path(a.out) if a.out else Path(a.brief).with_suffix("").with_suffix(".out.md")
            out.write_text(text, encoding="utf-8")
            print(f"{'done' if code == 0 else 'TIMED OUT, partial'} -> {out}")
        return code


if __name__ == "__main__":
    sys.exit(main())

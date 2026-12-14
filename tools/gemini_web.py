"""Drive Gemini 4 Neon (Thinking) and Gemini 4 Hydrogen (Execute) through the browser subscription.

Connects to gemini.google.com via Edge CDP using the authenticated user profile.
Account: hitsu9703@gmail.com (Google One / Gemini subscription).

Usage:
  python tools/gemini_web.py status
  python tools/gemini_web.py accounts   # Google accounts signed in to the profile; image runs move to the next one at a cap
  python tools/gemini_web.py ask brief.md --model neon --thinking high -o plan.out.md
  python tools/gemini_web.py ask brief.md --model hydrogen -o code.out.md
  python tools/gemini_web.py ask -p "Quick query" --model hydrogen
  python tools/gemini_web.py pipeline brief.md -o final.out.md
"""
import argparse
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

PORT = 9333
PROFILE = Path(os.environ["USERPROFILE"]) / ".argon-web-profile"
APP = "https://gemini.google.com/app"
EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
]

# UI Labels (Vietnamese)
L_NEW_CHAT = "Cuộc trò chuyện mới"
L_STOP = "Ngừng tạo câu trả lời"
L_SEND = "Gửi tin nhắn"
L_COPY = "Sao chép"
L_UPLOAD = "Nội dung tải lên và công cụ"
L_FILE = "Tệp"
L_FILE_ALT = "Tải tệp lên"
L_PICKER_KEYWORD = "chọn chế độ"

THINKING_LEVEL_MAP = {
    "low": "Thấp",
    "medium": "Trung bình",
    "high": "Cao"
}


def port_open():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def ensure_edge():
    if port_open():
        return
    exe = next((p for p in EDGE_PATHS if Path(p).exists()), None)
    if not exe:
        sys.exit("msedge.exe not found on system")
    subprocess.Popen([
        exe,
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={PROFILE}",
        "--no-first-run",
        "--no-default-browser-check",
        APP
    ])
    for _ in range(40):
        if port_open():
            return
        time.sleep(0.5)
    sys.exit("Timed out waiting for Edge to open the remote debugging port")


def gemini_page(pw):
    ensure_edge()
    browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
    ctx = browser.contexts[0]
    page = next((p for p in ctx.pages if "gemini.google.com" in p.url), None) or ctx.new_page()
    if "gemini.google.com" not in page.url:
        page.goto(APP)
    page.bring_to_front()
    return browser, ctx, page


def ensure_input_ready(page):
    """Click into textbox to trigger input-UI elements (like model picker) to render."""
    box = page.locator("[role='textbox']").first
    try:
        box.wait_for(timeout=10000)
        box.click()
        page.wait_for_timeout(600)
    except Exception:
        pass


def get_picker_button(page):
    ensure_input_ready(page)
    picker = page.locator(f"button[aria-label*='{L_PICKER_KEYWORD}']").first
    if picker.count():
        return picker
    return page.locator("button:has-text('Neon'), button:has-text('Hydrogen'), button:has-text('Tự động')").last


def get_current_model(page):
    picker = get_picker_button(page)
    if picker.count():
        aria = picker.get_attribute("aria-label") or ""
        if "hiện tại là" in aria:
            return aria.split("hiện tại là")[-1].strip()
        txt = picker.inner_text().strip().replace("\n", " ")
        if txt:
            return txt
    return "Unknown"


def select_model(page, model="neon", thinking="high"):
    """Select between Gemini 4 Neon (thinking) and Gemini 4 Hydrogen (execution)."""
    model = model.lower()
    picker = get_picker_button(page)
    try:
        picker.wait_for(timeout=5000)
    except Exception:
        pass

    target_model_text = "4 Hydrogen" if model == "hydrogen" else "4 Neon"
    
    # Open model menu
    picker.click()
    page.wait_for_timeout(500)

    # Click model option
    item = page.locator("[role='menuitem'], [role='menuitemradio']").filter(has_text=target_model_text).first
    if item.count():
        item.click()
        page.wait_for_timeout(600)
    else:
        page.keyboard.press("Escape")
        print(f"[warning] Model option '{target_model_text}' not found in dropdown", file=sys.stderr)

    # If Neon, configure thinking level
    if model == "neon" and thinking:
        level_target = THINKING_LEVEL_MAP.get(thinking.lower(), "Cao")
        picker = get_picker_button(page)
        picker.click()
        page.wait_for_timeout(500)
        
        think_menu = page.locator("[role='menuitem']").filter(has_text="Cấp độ tư duy").first
        if think_menu.count():
            think_menu.hover()
            page.wait_for_timeout(500)
            lvl_item = page.locator("[role='menuitem'], [role='menuitemradio']").filter(has_text=level_target).first
            if lvl_item.count():
                lvl_item.click()
                page.wait_for_timeout(600)
            else:
                page.keyboard.press("Escape")
        else:
            page.keyboard.press("Escape")

    return get_current_model(page)


def app_url(url):
    """The Gemini app address of the account a tab is on: /app or /u/0/app for the first Google account signed in
    to this Edge profile, /u/N/app for the others."""
    m = re.match(r"https://gemini\.google\.com(?:/u/\d+)?/app", url)
    return m.group(0) if m else APP


def account_index(url):
    m = re.search(r"/u/(\d+)/", url)
    return int(m.group(1)) if m else 0


def start_fresh_chat(page):
    new_chat = page.get_by_role("link", name=L_NEW_CHAT).or_(page.get_by_role("button", name=L_NEW_CHAT))
    base = app_url(page.url)  # stay on the account the tab is on (see next_account)
    if "/app/" in page.url and new_chat.count():
        new_chat.first.click()
    elif not page.url.startswith(base):
        page.goto(base + "?hl=vi")  # the labels this file looks for are the Vietnamese UI's (see next_account)
    page.wait_for_timeout(2500)
    ensure_input_ready(page)


def dismiss_upsell(page):
    """Close Gemini's 'Nâng cấp' upsell dialog via 'Để sau' (never the upgrade button)."""
    later = page.get_by_role("button", name="Để sau")
    if later.count():
        later.first.click()
        page.wait_for_timeout(800)
        return True
    return False


def cap_notice(page, resp=None):
    """Gemini's notice that this account's image cap is spent, or None: a banner in the Vietnamese UI while it
    works, or a plain reply ("...as soon as your limit resets", "...hạn mức...")."""
    if page.get_by_text("Đã đạt đến hạn mức").count():
        reset = page.get_by_text("Đặt lại vào")
        return reset.first.inner_text()[:80] if reset.count() else "Đã đạt đến hạn mức"
    text = resp.inner_text() if resp is not None else ""
    return text[:120] if re.search(r"limit resets|hạn mức", text) else None


def account_email(page):
    """The Google account the Gemini tab is signed in as, from its account button; None when signed out."""
    btn = page.locator("a[aria-label*='@']").first
    m = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", (btn.get_attribute("aria-label") or "") if btn.count() else "")
    return m.group(0) if m else None


def restricted(page):
    """Google has banned this account from Gemini: its Gemini pages land on myaccount.google.com/.../restrictions/
    (hitsu9703 and mth914b since 07/12)."""
    return "/restrictions/" in page.url


def next_account(page, spent):
    """When one account's image cap is spent: move the tab to the next Google account signed in to this Edge
    profile (gemini.google.com/u/N/app), skipping any restricted() one. `spent` collects the used-up accounts.
    Returns the new account, or None once every account is spent: Google sends a /u/N/ past the last account back
    to the first."""
    while True:
        spent.add(account_email(page))
        # hl=vi: an account set to English shows "Upload & tools" etc., which the L_* labels above would not find
        page.goto(f"https://gemini.google.com/u/{account_index(page.url) + 1}/app?hl=vi")
        page.wait_for_timeout(4000)
        dismiss_upsell(page)  # a free account opens with an upgrade dialog
        who = account_email(page)
        if not who or who in spent:
            return None
        if not restricted(page):
            return who


def ask(ctx, page, prompt, attach=None, model="neon", thinking="high", timeout=300):
    """Send a prompt and retrieve the full response text."""
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://gemini.google.com")
    start_fresh_chat(page)

    # Configure model
    active_model = select_model(page, model=model, thinking=thinking)
    print(f"[gemini-web] Active model: {active_model}", file=sys.stderr)

    # Attach files if any
    if attach:
        for f in attach:
            file_path = Path(f).resolve()
            if not file_path.exists():
                print(f"[warning] Attachment not found: {f}", file=sys.stderr)
                continue
            upload_btn = page.locator(f"button[aria-label*='{L_UPLOAD}']").first
            upload_btn.click()
            page.wait_for_timeout(800)
            
            file_option = page.locator(f"button:has-text('{L_FILE}'), [role='menuitem']:has-text('{L_FILE_ALT}')").first
            with page.expect_file_chooser() as fc_info:
                file_option.click()
            file_chooser = fc_info.value
            file_chooser.set_files(str(file_path))
            page.wait_for_timeout(3000)
            print(f"[gemini-web] Attached: {f}", file=sys.stderr)

    # Input prompt via clipboard paste to prevent enter-key submit bugs
    box = page.locator("[role='textbox']").first
    box.click()
    page.evaluate("t => navigator.clipboard.writeText(t)", prompt)
    page.keyboard.press("Control+V")
    page.wait_for_timeout(1000)

    # Send message
    send_btn = page.locator(f"button[aria-label*='{L_SEND}']").first
    send_btn.click()
    print(f"[gemini-web] Prompt dispatched. Waiting for response...", file=sys.stderr)

    # Wait for response to begin and end
    page.wait_for_timeout(2500)
    stop_btn = page.locator(f"button[aria-label*='{L_STOP}']")
    deadline = time.time() + timeout
    while stop_btn.count() and time.time() < deadline:
        page.wait_for_timeout(1500)

    finished = (stop_btn.count() == 0)
    if not finished:
        print("[warning] Generation timed out before completing.", file=sys.stderr)

    page.wait_for_timeout(1500)

    # Extract text from the last response
    last_response = page.locator("model-response").last
    text = ""
    try:
        last_response.get_by_role("button", name=L_COPY, exact=True).click(timeout=10000)
        page.wait_for_timeout(500)
        text = page.evaluate("navigator.clipboard.readText()")
    except Exception:
        pass

    if not text:
        content_el = last_response.locator("message-content")
        if content_el.count():
            text = content_el.inner_text()

    header = f"<!-- gemini-web model={active_model} url={page.url} timestamp={time.strftime('%Y-%m-%d %H:%M:%S')} -->\n"
    return (0 if finished else 4), header + text


def run_pipeline(ctx, page, brief_text, attach=None, timeout=600):
    """Dual-model workflow: Neon thinks and plans, Hydrogen executes the plan."""
    print("=== STAGE 1: THINKING & ARCHITECTURAL PLANNING (Gemini 4 Neon High) ===", file=sys.stderr)
    plan_prompt = (
        "You are Gemini 4 Neon, the high-judgment architectural planner. "
        "Analyze the following task, repository context, and requirements. "
        "Do not write files. Provide a rigorous, step-by-step implementation plan:\n"
        "1. Architectural breakdown & core objective\n"
        "2. Exact files, functions, and logic to modify or create\n"
        "3. Edge cases, potential risks, and verification steps\n\n"
        f"TASK BRIEF:\n{brief_text}"
    )
    code, plan_text = ask(ctx, page, plan_prompt, attach=attach, model="neon", thinking="high", timeout=timeout)
    if code != 0 or not plan_text:
        return code, "Stage 1 (Neon planning) failed or timed out."

    print("\n=== STAGE 2: EXECUTION & CODE PRODUCTION (Gemini 4 Hydrogen) ===", file=sys.stderr)
    exec_prompt = (
        "You are Gemini 4 Hydrogen, the high-speed code execution engine. "
        "Execute the task following the architectural plan below from Gemini 4 Neon. "
        "Produce the exact, complete, production-ready code implementation without placeholders.\n\n"
        f"ORIGINAL BRIEF:\n{brief_text}\n\n"
        f"NEON'S ARCHITECTURAL PLAN:\n{plan_text}"
    )
    code2, exec_text = ask(ctx, page, exec_prompt, attach=attach, model="hydrogen", timeout=timeout)
    
    combined = (
        f"# Pipeline Output: Gemini 4 Neon (Planning) + Hydrogen (Execution)\n\n"
        f"## Part 1: Architectural Plan (Gemini 4 Neon)\n\n{plan_text}\n\n"
        f"## Part 2: Implementation & Execution (Gemini 4 Hydrogen)\n\n{exec_text}\n"
    )
    return (0 if code == 0 and code2 == 0 else 4), combined


def main():
    parser = argparse.ArgumentParser(description="Drive Gemini 4 Neon & Hydrogen via browser subscription.")
    subparsers = parser.add_subparsers(dest="cmd")

    # status
    subparsers.add_parser("status", help="Check active session and model state")

    # login
    subparsers.add_parser("login", help="Launch browser to verify account login")

    # accounts
    subparsers.add_parser("accounts", help="List the Google accounts image runs switch between when one is capped")

    # ask
    ask_p = subparsers.add_parser("ask", help="Send a prompt to Gemini")
    ask_p.add_argument("brief", nargs="?", help="Path to markdown brief file")
    ask_p.add_argument("-p", "--prompt", help="Direct prompt text string")
    ask_p.add_argument("--model", choices=["neon", "hydrogen"], default="neon", help="Model to use (default: neon)")
    ask_p.add_argument("--thinking", choices=["low", "medium", "high"], default="high", help="Thinking depth for Neon (default: high)")
    ask_p.add_argument("--attach", nargs="*", default=[], help="Paths of files to attach")
    ask_p.add_argument("-o", "--out", help="Output file path (default: stdout or <brief>.out.md)")
    ask_p.add_argument("--timeout", type=int, default=300, help="Generation timeout in seconds")

    # pipeline
    pipe_p = subparsers.add_parser("pipeline", help="Dual-model pipeline: Neon plans, Hydrogen executes")
    pipe_p.add_argument("brief", help="Path to markdown brief file")
    pipe_p.add_argument("--attach", nargs="*", default=[], help="Paths of files to attach")
    pipe_p.add_argument("-o", "--out", help="Output file path (default: <brief>.pipeline.md)")
    pipe_p.add_argument("--timeout", type=int, default=600, help="Timeout in seconds")

    args = parser.parse_args()

    if not args.cmd:
        parser.print_help()
        return 0

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser, ctx, page = gemini_page(pw)

        if args.cmd == "login":
            print(f"Edge is running on port {PORT}. Active URL: {page.url}")
            account = page.locator("a[aria-label*='Tài khoản Google'], a[href*='SignOutOptions']").first
            if account.count():
                print("Signed in as:", account.get_attribute("aria-label").replace("\n", " "))
            return 0

        if args.cmd == "accounts":
            tab, seen = ctx.new_page(), []  # a spare tab: the Gemini tab keeps its chat
            try:
                while True:
                    tab.goto(f"https://gemini.google.com/u/{len(seen)}/app")
                    tab.wait_for_timeout(4000)
                    who = account_email(tab)
                    if not who or who in seen:  # past the last account Google goes back to the first
                        break
                    print(f"/u/{len(seen)}: {who}")
                    seen.append(who)
            finally:
                tab.close()
            print(f"{len(seen)} account(s). To add one: in this Edge window, the avatar at the top right > add another account.")
            return 0

        if args.cmd == "status":
            print(f"URL: {page.url}")
            account = page.locator("a[aria-label*='Tài khoản Google'], a[href*='SignOutOptions']").first
            if account.count():
                print("Account:", account.get_attribute("aria-label").replace("\n", " "))
            current_model = get_current_model(page)
            print(f"Current Model: {current_model}")
            return 0

        if args.cmd == "ask":
            if args.prompt:
                prompt_text = args.prompt
            elif args.brief and Path(args.brief).exists():
                prompt_text = Path(args.brief).read_text(encoding="utf-8")
            else:
                sys.exit("Error: Provide either a valid brief file or -p 'prompt string'")

            code, text = ask(
                ctx, page, prompt_text,
                attach=args.attach,
                model=args.model,
                thinking=args.thinking,
                timeout=args.timeout
            )
            if args.out:
                Path(args.out).write_text(text, encoding="utf-8")
                print(f"Saved output to: {args.out}", file=sys.stderr)
            elif args.brief:
                out_path = Path(args.brief).with_suffix("").with_suffix(f".{args.model}.out.md")
                out_path.write_text(text, encoding="utf-8")
                print(f"Saved output to: {out_path}", file=sys.stderr)
            else:
                print(text)
            return code

        if args.cmd == "pipeline":
            if not Path(args.brief).exists():
                sys.exit(f"Error: Brief file not found: {args.brief}")
            brief_text = Path(args.brief).read_text(encoding="utf-8")
            code, combined = run_pipeline(ctx, page, brief_text, attach=args.attach, timeout=args.timeout)
            out_path = Path(args.out) if args.out else Path(args.brief).with_suffix("").with_suffix(".pipeline.md")
            out_path.write_text(combined, encoding="utf-8")
            print(f"Pipeline finished! Saved to: {out_path}", file=sys.stderr)
            return code


if __name__ == "__main__":
    sys.exit(main())

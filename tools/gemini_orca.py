"""Make images in the Gemini web app through Orca's built-in browser (the `orca` CLI), in one background tab of the
Orca profile that holds the Google accounts copied from Edge's ~/.argon-web-profile (10/12). Orca must be running.
Used by tools/gemini_img.py and htp/ads/nhom-kinh-render/gen_nk_web.py; tools/gemini_web.py (text, CDP 9333) is separate.
shortcut: scrapes Gemini's DOM (no API); if the web UI changes, look with `orca screenshot --page <id>`.
"""
import base64, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_web as gw  # noqa: E402  (only the Vietnamese UI labels)

# A scheduled task has no ORCA_CLI_COMMAND, so fall back to the installed CLI.
ORCA = os.environ.get("ORCA_CLI_COMMAND") or r"C:\Users\mth97\AppData\Local\Programs\orca\resources\bin\orca.exe"
# Orca browser profile "Gemini renders (Edge accounts)". /u/0 hitsu9703 and /u/2 mth914b are
# restricted from Gemini since 07/12; /u/3 hungthanhphat6688@gmail.com has Gemini Pro (12/12);
# /u/1 mth9703 is a free fallback; /u/4 has no upload button.
PROFILE = "0438d2d2-bc37-4644-a142-d97ddf300f6a"
PRO_ACCOUNTS = {"hungthanhphat6688@gmail.com"}
ACCOUNT_ORDER = (3, 1, 4, 0, 2)
WORKTREE = "path:C:/Users/mth97/Enki"
RETRY = {"browser_focus_guard_unavailable", "browser_user_composing", "runtime_unavailable"}

# The open upload menu's first visible item ("Tệp", or "Tải tệp lên" on a free account), tagged for `orca upload`;
# a hidden copy sits elsewhere in the DOM, and when the menu stayed shut there is none.
PICK = """(() => { document.querySelectorAll('[data-orca-pick]').forEach(e => e.removeAttribute('data-orca-pick'));
  const m = [...document.querySelectorAll("[role='menuitem']")].find(e => e.offsetParent !== null);
  if (m) m.setAttribute('data-orca-pick', '1'); return !!m; })()"""
UPSELL = """(() => { const b = [...document.querySelectorAll('button')].find(e => e.innerText.trim() === 'Để sau');
  if (b) b.click(); return !!b; })()"""
CAP = """(() => { const t = document.body.innerText; if (!t.includes('Đã đạt đến hạn mức')) return null;
  const m = t.match(/Đặt lại vào[^\\n]*/); return m ? m[0].slice(0, 80) : 'Đã đạt đến hạn mức'; })()"""
REPLY = "[...document.querySelectorAll('model-response')].at(-1)?.innerText || ''"
IMAGES = """[...([...document.querySelectorAll('model-response')].at(-1)?.querySelectorAll('img') || [])]
  .map(e => ({src: e.currentSrc || e.src, w: e.naturalWidth, h: e.naturalHeight})).filter(i => i.w >= 400)"""
# Every image so far (1,114 to 10/12) came as blob:, and fetch() of one fails from Orca's eval ("Failed to fetch"),
# so draw the <img> on a canvas (same origin, so not tainted).
READ = """(() => { const e = [...document.querySelectorAll('model-response img')].find(x => (x.currentSrc || x.src) === %s);
  const c = document.createElement('canvas'); c.width = e.naturalWidth; c.height = e.naturalHeight;
  c.getContext('2d').drawImage(e, 0, 0); return c.toDataURL('image/png'); })()"""


class CapReached(RuntimeError):
    pass


def orca(*args, page=None, timeout=180):
    """One Orca CLI call; returns its result, retrying the refusals Orca says to retry as is."""
    cmd = [ORCA, *args] + (["--page", page] if page else []) + ["--json"]
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        try:
            out = json.loads(r.stdout)
        except ValueError:
            raise RuntimeError(f"orca {args[0]}: {(r.stdout + r.stderr).strip()[:200]}") from None
        if out.get("ok"):
            return out.get("result") or {}
        err = out.get("error") or {}
        if err.get("code") not in RETRY or attempt == 2:
            raise RuntimeError(f"orca {args[0]}: {err.get('code')}: {str(err.get('message'))[:200]}")
        time.sleep(3)


def js(page, expr):
    """The value of a page expression (awaited when it's a promise). Orca's eval hands back every value as text
    (false -> "false", null -> "null"), so the page JSON-encodes it and Python decodes it."""
    out = orca("eval", "--expression", f"(async () => JSON.stringify(await ({expr})))()", page=page).get("result")
    return json.loads(out) if out else None  # undefined comes back as ""


def open_tab():
    """A background tab in PROFILE: the visible tab and any open Gemini chat are left alone. Close it with close_tab."""
    try:
        return orca("tab", "create", "--url", "about:blank", "--profile", PROFILE, "--worktree", WORKTREE)["browserPageId"]
    except Exception as e:
        raise SystemExit(f"Orca's browser is not available (is Orca running?): {e}") from None


def close_tab(page):
    try:
        orca("tab", "close", page=page)
    except Exception:
        pass


def open_account(page, n):
    """Load gemini.google.com/u/N; returns the URL it lands on (a restricted account lands on myaccount's
    /restrictions/). hl=vi: an account set to English shows "Upload & tools" where the gw.L_* labels expect Vietnamese."""
    orca("goto", "--url", f"https://gemini.google.com/u/{n}/app?hl=vi", page=page)
    time.sleep(4)
    js(page, UPSELL)  # a free account opens with an upgrade dialog; close it via "Để sau", never the upgrade button
    return js(page, "location.href")


def account_email(page):
    label = js(page, "document.querySelector(\"a[aria-label*='@']\")?.getAttribute('aria-label') || ''")
    m = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", label or "")
    return m.group(0) if m else None


def next_account(page, n, spent):
    """When account /u/N is spent: move to the next one in ACCOUNT_ORDER (then any higher /u/M signed in to
    the profile), skipping restricted ones. Returns the new N, or None once every account is spent."""
    spent.add(account_email(page))
    order = list(ACCOUNT_ORDER)
    idx = order.index(n) + 1 if n in order else len(order)
    candidates = order[idx:] + [m for m in range(max(order) + 1, max(order) + 6)]
    seen = set(spent)
    for m in candidates:
        url = open_account(page, m)
        who = account_email(page)
        if not who or who in seen:
            continue
        seen.add(who)
        if "/restrictions/" not in url:
            return m
        spent.add(who)
    return None


def first_account(page, spent, n=None):
    """Open /u/N (defaulting to ACCOUNT_ORDER[0], Pro first), or the next account Google hasn't restricted
    from Gemini; None when there is none."""
    start = ACCOUNT_ORDER[0] if n is None else n
    if "/restrictions/" not in open_account(page, start):
        return start
    return next_account(page, start, spent)


def attach(page, path):
    if not js(page, f"!!document.querySelector(\"button[aria-label*='{gw.L_UPLOAD}']\")"):
        raise CapReached("this account has no upload button")  # /u/4: like a cap, try the next account
    for _ in range(4):  # the menu sometimes doesn't open while a fresh chat is still loading
        orca("keypress", "--key", "Escape", page=page)  # a leftover popup can cover the button
        orca("click", "--selector", f"button[aria-label*='{gw.L_UPLOAD}']", page=page)
        time.sleep(1.5)
        if js(page, PICK):
            break
        time.sleep(1)
    else:
        raise RuntimeError("the upload menu did not open")
    orca("upload", "--selector", "[data-orca-pick='1']", "--files", os.path.abspath(path), page=page)  # Orca catches the picker
    time.sleep(3)


def generate(page, n, prompt, refs=(), timeout=300):
    """One image from a fresh chat on account /u/N, with `refs` attached. Returns (PNG bytes, image src)."""
    orca("goto", "--url", f"https://gemini.google.com/u/{n}/app?hl=vi", page=page)
    orca("wait", "--selector", "[role='textbox']", page=page)
    time.sleep(2)
    for ref in refs:
        attach(page, ref)
    orca("click", "--selector", "[role='textbox']", page=page)
    orca("inserttext", "--text", prompt, page=page)  # no clipboard: open chats and the user's clipboard stay alone
    time.sleep(0.8)
    orca("click", "--selector", f"button[aria-label*='{gw.L_SEND}']", page=page)
    time.sleep(4)
    end = time.time() + timeout
    while js(page, f"!!document.querySelector(\"button[aria-label*='{gw.L_STOP}']\")") and time.time() < end:
        if notice := js(page, CAP):  # the daily image cap: the reply would never come
            raise CapReached(notice)
        time.sleep(1.5)
    reply = js(page, REPLY) or ""
    if notice := js(page, CAP) or (reply[:120] if re.search(r"limit resets|hạn mức", reply) else None):
        raise CapReached(notice)  # the cap notice can also come as a normal reply
    if "can't edit images" in reply:  # an account Gemini won't let edit photos: like a cap, try the next
        raise CapReached("this account can't edit images")
    for _ in range(40):  # the generated image is the largest <img> in the reply; wait for it to finish loading
        big = js(page, IMAGES) or []
        if big:
            break
        time.sleep(1.5)
    else:
        raise RuntimeError("no image in reply: " + reply[:300])
    best = max(big, key=lambda i: i["w"] * i["h"])
    print("   src:", best["src"][:160], "natural:", best, file=sys.stderr)
    data_url = js(page, READ % json.dumps(best["src"]))
    return base64.b64decode(data_url.split(",", 1)[1]), best["src"]


def generate_any(page, n, prompt, refs, spent):
    """generate(), moving on to the next account in the profile when one hits its cap. Returns (image, src, N)."""
    while True:
        try:
            return (*generate(page, n, prompt, refs), n)
        except CapReached as e:
            if (n := next_account(page, n, spent)) is None:
                raise CapReached(f"{e} (every signed-in account is capped)") from None
            print(f"   cap reached ({e}); switched to /u/{n}", flush=True)

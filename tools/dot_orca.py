"""Drive ChatGPT Dot (https://chatgpt.com/dots) through Orca's built-in browser (`orca` CLI),
using Hughie's signed-in mth9703@gmail.com session in the "Google Ads" Orca browser profile.

Follows the same pattern as tools/gemini_orca.py: stdlib-only, reuses one background tab in Orca,
never touches the clipboard or steals window focus.

CLI examples:
    python tools/dot_orca.py status
    python tools/dot_orca.py read -n 5
    python tools/dot_orca.py activity
    python tools/dot_orca.py send "Check p71 reel size on Shebbu" --wait
    python tools/dot_orca.py send --attach photo.jpg "Review this shot" --wait
    python tools/dot_orca.py choose "C · Sáu nhịp cửa" --wait
    python tools/dot_orca.py wait --until "DOT_DONE:" --timeout 600
    python tools/dot_orca.py --json create path/to/job --mode cleanup
    python tools/dot_orca.py --json create path/to/job --mode plan --approach auto
    python tools/dot_orca.py --json create path/to/job --mode build --approach match
    python tools/dot_orca.py --json review path/to/reel.mp4 --job path/to/job --channel zalo
    python tools/dot_orca.py download nhat-ky-tho.png -o out.png
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "htp" / "video"))
import cleanup
import reels

ORCA = os.environ.get("ORCA_CLI_COMMAND") or r"C:\Users\mth97\AppData\Local\Programs\orca\resources\bin\orca.exe"
# "Google Ads" profile holds Hughie's mth9703@gmail.com Google & ChatGPT Plus login.
PROFILE = os.environ.get("DOT_ORCA_PROFILE") or "f5ff3f9e-a06b-4fa9-ad8c-22d3c4a5cf7a"
WORKTREE = os.environ.get("DOT_ORCA_WORKTREE") or "path:C:/Users/mth97/Enki"
DOTS_URL = "https://chatgpt.com/dots"
RETRY = {"browser_focus_guard_unavailable", "browser_user_composing", "runtime_unavailable"}

COMPOSER_SEL = '[data-role="composer"] [role="textbox"]'
SEND_SEL = '[data-role="composer"] button[aria-label="Send"]'
FILE_INPUT_SEL = 'input[data-role="file-input"]'

JS_STATE = r"""(() => {
  const composer = document.querySelector('[data-role="composer"] [role="textbox"]');
  const sendBtn = document.querySelector('[data-role="composer"] button[aria-label="Send"]');
  const stopBtn = document.querySelector('button[aria-label*="Stop"]');
  const loginLink = [...document.querySelectorAll('a, button')].find(e => /^Log in$/i.test(e.innerText?.trim() || ''));
  const googleLink = [...document.querySelectorAll('a, button')].find(e => /Continue with Google/i.test(e.innerText?.trim() || ''));
  const profileBtn = [...document.querySelectorAll('button, div')].find(e => {
    const t = (e.innerText || '').trim();
    return t.length > 0 && t.length < 60 && /\n(Plus|Pro|Free|Business|Enterprise|Team)$/i.test(t);
  });
  const account = profileBtn ? profileBtn.innerText.trim().split('\n').map(s => s.trim()).filter(Boolean).slice(-2).join(' · ') : null;
  const articles = [...document.querySelectorAll('article[data-message-id], article')];
  const last = articles.at(-1);
  return {
    url: location.href,
    title: document.title,
    ready: !!composer,
    loggedOut: !composer && !!(loginLink || googleLink),
    hasGoogleLogin: !!googleLink,
    sendDisabled: sendBtn ? !!sendBtn.disabled : null,
    generating: !!stopBtn,
    account,
    messageCount: articles.length,
    lastId: last?.getAttribute('data-message-id') || null,
  };
})()"""

JS_MESSAGES = r"""(() => {
  const articles = [...document.querySelectorAll('article[data-message-id], article')];
  return articles.map((a, index) => {
    const sender = a.querySelector('h4')?.innerText?.trim() || (a.classList.contains('self') ? 'You' : 'dot');
    const id = a.getAttribute('data-message-id') || `idx-${index}`;
    const raw = (a.innerText || '').trim();
    const text = raw.replace(new RegExp(`^${sender.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*\\n+`, 'i'), '').trim();
    const btns = [...a.querySelectorAll('button')];
    const files = [];
    const options = [];
    for (const b of btns) {
      const aria = b.getAttribute('aria-label') || '';
      const label = (b.innerText || '').trim();
      if (aria.startsWith('Download ')) {
        files.push(aria.slice('Download '.length));
      } else if (
        label &&
        !/^(Choose a reaction|Reply|Open |Expand |Download )/i.test(aria) &&
        !/^\d+\s+repl(y|ies)$/i.test(label)
      ) {
        options.push({label, disabled: !!b.disabled});
      }
    }
    const images = [...a.querySelectorAll('img')]
      .filter(im => (im.naturalWidth || 0) >= 64)
      .map(im => ({alt: im.alt || '', src: im.currentSrc || im.src || '', w: im.naturalWidth, h: im.naturalHeight}));
    return {id, sender, text, options, files, images};
  });
})()"""

JS_ACTIVITY = r"""(() => {
  const region = document.querySelector('[aria-label="Activity history"]');
  if (!region) return null;
  return [...region.querySelectorAll('button')]
    .filter(b => (b.getAttribute('aria-label') || '') !== 'Filter activity' && b.innerText.trim())
    .map(b => b.innerText.trim().split('\n').map(s => s.trim()).filter(Boolean));
})()"""

JS_IMG_DATA_URL = r"""((name) => {
  const imgs = [...document.querySelectorAll('article img')];
  const target = imgs.findLast(i => (i.alt || '').toLowerCase() === name.toLowerCase())
    || imgs.findLast(i => (i.alt || '').toLowerCase().includes(name.toLowerCase()));
  if (!target) return null;
  const c = document.createElement('canvas');
  c.width = target.naturalWidth;
  c.height = target.naturalHeight;
  c.getContext('2d').drawImage(target, 0, 0);
  return {alt: target.alt || name, w: c.width, h: c.height, dataUrl: c.toDataURL('image/png')};
})(%s)"""


class DotError(RuntimeError):
    pass


def orca(*args, page=None, timeout=180):
    """Run one `orca` CLI command and return its result dict, retrying transient Orca refusals."""
    cmd = [ORCA, *args] + (["--page", page] if page else []) + ["--json"]
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        try:
            out = json.loads(r.stdout)
        except ValueError:
            raise DotError(f"orca {args[0]}: {(r.stdout + r.stderr).strip()[:240]}") from None
        if out.get("ok"):
            return out.get("result") or {}
        err = out.get("error") or {}
        if err.get("code") not in RETRY or attempt == 2:
            raise DotError(f"orca {args[0]}: {err.get('code')}: {str(err.get('message'))[:240]}")
        time.sleep(3)


def js(page, expr):
    """Evaluate a JS expression in `page` and decode the JSON result."""
    out = orca("eval", "--expression", f"(async () => JSON.stringify(await ({expr})))()", page=page).get("result")
    return json.loads(out) if out else None


def find_dot_tab(profile=PROFILE):
    """Return browserPageId of an existing chatgpt.com/dots tab in `profile`, or None."""
    tabs = orca("tab", "list", "--worktree", "all").get("tabs") or []
    for t in tabs:
        if t.get("profileId") == profile and "chatgpt.com/dots" in (t.get("url") or ""):
            return t["browserPageId"]
    return None


def _wait_ready(page, timeout=30):
    end = time.time() + timeout
    last = {}
    while time.time() < end:
        last = js(page, JS_STATE) or {}
        if last.get("ready") or last.get("loggedOut"):
            return last
        time.sleep(1)
    return last


def _login_google(page, timeout=45):
    """Complete ChatGPT 'Continue with Google' using the profile's existing Google session."""
    st = js(page, JS_STATE) or {}
    if not st.get("hasGoogleLogin"):
        clicked = js(
            page,
            """(() => {
              const el = [...document.querySelectorAll('a, button')].find(e => /^Log in$/i.test(e.innerText?.trim() || ''));
              if (!el) return false;
              el.click();
              return true;
            })()""",
        )
        if not clicked:
            raise DotError("Dot page is not logged in and no 'Log in' button was found.")
        time.sleep(2)
    clicked_google = js(
        page,
        """(() => {
          const el = [...document.querySelectorAll('a, button')].find(e => /Continue with Google/i.test(e.innerText?.trim() || ''));
          if (!el) return false;
          el.click();
          return true;
        })()""",
    )
    if not clicked_google:
        raise DotError("Could not find 'Continue with Google' button; sign in manually in Orca browser.")
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(2)
        st = js(page, JS_STATE) or {}
        if st.get("ready"):
            return st
        url = st.get("url") or ""
        if "accounts.google.com" in url or "auth.openai.com" in url:
            # Let redirect settle; if it stalls on an account chooser or 2FA, timeout reports the URL.
            continue
    raise DotError(
        f"Auto-login did not reach Dot composer within {timeout}s (current URL: {st.get('url')}). "
        "Finish sign-in/verification in the Orca browser tab and retry."
    )


def ensure_page(page=None, profile=PROFILE, auto_login=True, focus=False):
    """Return `(browserPageId, created_bool)` with Dot open and ready."""
    created = False
    if not page:
        page = find_dot_tab(profile=profile)
    if not page:
        args = ["tab", "create", "--url", DOTS_URL, "--profile", profile, "--worktree", WORKTREE]
        if focus:
            args.append("--focus")
        try:
            page = orca(*args)["browserPageId"]
        except Exception as e:
            raise DotError(f"Orca browser is not available (is Orca running?): {e}") from None
        created = True
    else:
        url = (js(page, "location.href") or "")
        if "chatgpt.com/dots" not in url:
            orca("goto", "--url", DOTS_URL, page=page)

    st = _wait_ready(page, timeout=25)
    if st.get("ready"):
        return page, created
    if st.get("loggedOut") and auto_login:
        _login_google(page)
        return page, created
    raise DotError(f"Dot page is not ready (url={st.get('url')}, title={st.get('title')}).")


def close_tab(page):
    try:
        orca("tab", "close", page=page)
    except Exception:
        pass


def get_messages(page, limit=None):
    msgs = js(page, JS_MESSAGES) or []
    if limit is not None and limit > 0:
        return msgs[-limit:]
    return msgs


def get_activity(page):
    items = js(page, JS_ACTIVITY)
    if items is None:
        orca("click", "--selector", 'button[aria-label="Activity"]', page=page)
        time.sleep(0.8)
        items = js(page, JS_ACTIVITY) or []
    return items


def attach_files(page, paths):
    abs_paths = [os.path.abspath(p) for p in paths]
    for p in abs_paths:
        if not os.path.isfile(p):
            raise DotError(f"Attachment not found: {p}")
    orca("upload", "--selector", FILE_INPUT_SEL, "--files", ",".join(abs_paths), page=page)
    time.sleep(2)


def clear_composer(page):
    orca("click", "--selector", COMPOSER_SEL, page=page)
    orca("keypress", "--key", "Control+a", page=page)
    orca("keypress", "--key", "Backspace", page=page)


def send_message(page, text, attachments=(), wait=False, timeout=180, settle=5, until=None):
    """Send `text` (and optional `attachments`) to Dot. If `wait=True`, return new Dot messages."""
    before = get_messages(page)
    before_ids = {m["id"] for m in before}
    if attachments:
        attach_files(page, attachments)
    if text:
        orca("click", "--selector", COMPOSER_SEL, page=page)
        orca("inserttext", "--text", text, page=page)
        time.sleep(0.5)
    end = time.time() + 15
    while time.time() < end:
        st = js(page, JS_STATE) or {}
        if st.get("sendDisabled") is False:
            break
        time.sleep(0.4)
    else:
        raise DotError("Send button stayed disabled after filling the composer.")
    orca("click", "--selector", SEND_SEL, page=page)
    time.sleep(1.5)
    if not wait:
        after = get_messages(page)
        new_self = [m for m in after if m["id"] not in before_ids and m["sender"].lower() == "you"]
        return {"sent": True, "messageId": new_self[-1]["id"] if new_self else None}
    return wait_for_reply(page, after_ids=before_ids, timeout=timeout, settle=settle, until=until)


def wait_for_reply(page, after_id=None, after_ids=None, timeout=180, settle=5, poll=2.0, until=None, profile=PROFILE):
    """Wait until Dot posts new message(s) after `after_id`/`after_ids` and stays quiet for `settle`s.
    When `until` (regex) is set, keep waiting until at least one new Dot reply matches it.
    Automatically reopens the Dot tab if it is closed mid-wait (`browser_tab_not_found`)."""
    seen = set(after_ids or ())
    if not seen:
        existing = get_messages(page)
        if after_id:
            for m in existing:
                seen.add(m["id"])
                if m["id"] == after_id:
                    break
        else:
            seen = {m["id"] for m in existing}

    pattern = re.compile(until, re.I) if until else None
    deadline = time.time() + timeout
    last_snapshot = None
    last_change = None
    replies = []
    while time.time() < deadline:
        try:
            msgs = get_messages(page)
            st = js(page, JS_STATE) or {}
        except DotError as e:
            if "browser_tab_not_found" in str(e):
                page, _ = ensure_page(profile=profile)
                continue
            raise
        replies = [m for m in msgs if m["id"] not in seen and m["sender"].lower() != "you"]
        matched = (not pattern) or any(pattern.search(m.get("text") or "") for m in replies)
        if replies and matched:
            snap = json.dumps([(m["id"], m["text"], m["files"], len(m["images"])) for m in replies], ensure_ascii=False)
            if snap != last_snapshot:
                last_snapshot = snap
                last_change = time.time()
            elif not st.get("generating") and (time.time() - last_change) >= settle:
                return replies
        time.sleep(poll)
    if replies and not pattern:
        return replies
    hint = f" matching /{until}/" if until else ""
    raise DotError(f"Timed out after {timeout}s waiting for a Dot reply{hint}.")


def choose_option(page, label, wait=False, timeout=180, settle=5, until=None):
    """Click an enabled quick-reply option button matching `label` (exact first, then case-insensitive substring)."""
    before_ids = {m["id"] for m in get_messages(page)}
    picked = js(
        page,
        f"""(() => {{
          const q = {json.dumps(label)}.trim().toLowerCase();
          const btns = [...document.querySelectorAll('article button')].filter(b => !b.disabled && (b.innerText || '').trim());
          const exact = btns.findLast(b => b.innerText.trim().toLowerCase() === q);
          const partial = btns.findLast(b => b.innerText.trim().toLowerCase().includes(q));
          const target = exact || partial;
          if (!target) return null;
          target.click();
          return target.innerText.trim();
        }})()""",
    )
    if not picked:
        raise DotError(f"No enabled Dot option button matched {label!r}.")
    time.sleep(1.5)
    if not wait:
        return {"chosen": picked}
    return {
        "chosen": picked,
        "replies": wait_for_reply(page, after_ids=before_ids, timeout=timeout, settle=settle, until=until),
    }


def parse_review(text, min_score=7.5):
    """Parse Dot's structured DOT_VERDICT / DOT_SCORE / DOT_FIXES footer from a critic reply."""
    mv = re.search(r"DOT_VERDICT:\s*(PASS|FAIL)\b", text, re.I)
    ms = re.search(r"DOT_SCORE:\s*(\d+(?:\.\d+)?)\s*(?:/\s*10)?", text, re.I)
    mf = re.search(r"DOT_FIXES:\s*(.+)", text, re.I)
    verdict = mv.group(1).upper() if mv else "FAIL"
    score = float(ms.group(1)) if ms else None
    raw_fixes = mf.group(1).strip() if mf else ""
    fixes = [] if (not raw_fixes or raw_fixes.lower() in {"none", "n/a", "-"}) else [
        f.strip() for f in raw_fixes.split(";") if f.strip()
    ]
    passed = verdict == "PASS" and score is not None and min_score <= score <= 10
    return {"verdict": verdict, "score": score, "minScore": min_score, "passed": passed, "fixes": fixes, "raw": text}


def _posix_path(path):
    """Forward-slash path so ChatGPT's ProseMirror composer never eats `\\_` as a Markdown escape."""
    return Path(os.path.abspath(path)).as_posix()


def review_video(page, mp4_path, job_dir=None, min_score=7.5, timeout=300, settle=4,
                 channel="zalo", opening=None):
    """Ask Dot (GPT-6.3 Astra on Shebbu) to independently watch and listen to `mp4_path` and grade it."""
    abs_mp4 = os.path.abspath(mp4_path)
    if not os.path.isfile(abs_mp4):
        raise DotError(f"Video file not found: {abs_mp4}")
    mp4 = Path(abs_mp4).resolve()
    digest = cleanup.sha256(mp4)
    job = Path(job_dir).resolve() if job_dir else None
    if job and (not mp4.is_relative_to(job) or mp4.suffix.lower() != ".mp4"):
        raise DotError("Review the exported MP4 inside its own job folder.")
    shots = []
    if job and (job / "_editor" / "selected.json").is_file():
        shots = cleanup.selected(job)
    job_line = f"Job folder for fact/proof check: {_posix_path(job)}\n" if job else ""
    if shots:
        job_line += "Compare the footage to _editor/selected.json and its originals. Fail on unlisted proof shots.\n"
    ticket = "DOT_REVIEW_" + uuid.uuid4().hex[:12]
    prompt = (
        "Independent HTP Door video+audio critic check (do NOT rely on prior build logs — open and inspect the exported MP4 fresh on Shebbu with sound on).\n"
        f"MP4 on Shebbu: {_posix_path(abs_mp4)}\n"
        f"{job_line}Destination: {channel}. Check every transition for leftover installers or site clutter. "
        "Crew only at the close. Fail on altered door geometry, motion, damage, before condition, invented "
        "hardware, removal artifacts, or substituted operation audio.\n"
        "Score 6 axes (/10): 1) Hook (0-3s: motion in frame 1, no logo intro/black frame, point + product/place clear by 3s), "
        "2) Visual & text readability (Reels safe zones: clear of top 14%/270px, bottom 35%/670px, sides 6%/65px; <=2 lines of 6-8 words; Vietnamese accents intact; never blocking the door's moving part), "
        "3) Audio & beat sync (clean music/voice, real door sound clear & never sped up when footage has audio), 4) Pacing & retention, "
        "5) Proof authenticity & HTP rules (HARD FAIL if any: real HTP door proof only, NO 'AI'/'huashu'/'made with' text or watermark, "
        "NO banned superlatives like nhất/số 1/hàng đầu/duy nhất, NO prices or invented facts, "
        "no customer phone/name/house number visible (do NOT require blurring HTP employees/installers — only customers/bystanders without consent), official HTP logo only, both phones 0974 387 181 & 0963 021 639 if end card shown), 6) Overall (/10).\n"
        f"Pass threshold: >= {min_score:.1f}/10 AND zero hard-rule violations. Keep feedback crisp, timestamped, and under 12 lines.\n"
        "End your final message with these 5 lines, copying the review ID exactly:\n"
        f"{ticket}\n"
        "DOT_OPENING: <short description of the actual opening shot>\n"
        "DOT_VERDICT: PASS or FAIL\n"
        "DOT_SCORE: X.X/10\n"
        "DOT_FIXES: <up to 3 concrete timestamped fixes separated by '; ', or none>"
    )
    replies = send_message(page, prompt, wait=True, timeout=timeout, settle=settle, until=ticket)
    reply = next((m["text"] for m in reversed(replies) if ticket in (m.get("text") or "")), "")
    if not reply:
        raise DotError("No reply for this review ID.")
    footer = reply.rsplit(ticket, 1)[1]
    result = parse_review(footer, min_score=min_score)
    result["raw"] = reply
    result["mp4"] = abs_mp4
    if job:
        first = re.search(r"(?m)^DOT_OPENING:[ \t]*(.+)$", footer)
        opening = opening or (first.group(1) if first else "")
        result["review"] = reels.save_review(job, mp4, digest, result, channel, opening, shots)
        result["reviewPath"] = str(reels.review_path(mp4))
    return result


def parse_done(text):
    """Extract paths/summary after `DOT_DONE:` in a Dot creation reply."""
    m = re.search(r"DOT_DONE:\s*(.+)", text, re.I | re.S)
    tail = m.group(1).strip() if m else ""
    paths = re.findall(r"[A-Za-z]:[\\/][^\s\"'<>|]+", tail or text)
    return {"done": bool(m), "summary": tail, "paths": paths, "raw": text}


APPROACHES = {
    "auto": "Choose one approach from editing-methods.md based on the selected footage and goal. Explain why.",
    "take": "Anchor on one continuous real-speed operation take with camera sound. Keep the full motion.",
    "match": "Match the same jamb, lintel or track across full before and after frames. Preview the cut.",
    "radio": "Build a timecoded paper edit from the approved spoken lines. Lay proof shots over the voice.",
    "sequence": "Assemble a rough sequence of detail, mechanism and scale. Cut on matching action or form.",
    "hooks": "Compare two 2–3 s openings against the same body, audio bed and CTA. Render only the chosen full cut.",
    "animatic": "Test timing and legibility with a short moving storyboard and scratch audio before polish.",
    "pitch": "Present A fit, B bolder, C unexpected, each with a keyframe. Exactly one in 3D.",
}


def create_film(page, job_dir, mode="plan", direction=None, notes=None, timeout=600, settle=5,
                approach="auto"):
    """Delegate heavy HTP Editor film direction or huashu-motion build work to Dot on Shebbu."""
    abs_job = os.path.abspath(job_dir)
    if not os.path.isdir(abs_job):
        raise DotError(f"Job folder not found: {abs_job}")
    posix_job = _posix_path(abs_job)
    extra = f"\nExtra notes / fixes to apply:\n{notes}\n" if notes else ""
    if mode == "directions":
        approach = "pitch"
    if mode != "cleanup":
        try:
            shots = cleanup.selected(Path(abs_job))
        except (ValueError, OSError, KeyError) as error:
            raise DotError(str(error)) from error
        extra += ("\nUse only these inspected job shots. Check _editor/selected.json again before rendering. "
                  "Crew only at the close. Log original, tool and result in materials.md. "
                  "Follow htp/research/video-strategist-2026-12-13/editing-methods.md.\n")
        extra += "".join(f"{s['role']}: {posix_job}/{s['result']} ({s['tool']})\n" for s in shots)
        extra += f"Approach {approach}: {APPROACHES[approach]}\n"
    if mode == "cleanup":
        prompt = (
            f"HTP Editor on Shebbu. Prepare selected job shots in {posix_job} before any design or render. "
            "Read C:/Users/mth97/Enki/.claude/skills/htp-editor/SKILL.md sections 1–2. "
            "Use htp/video/cleanup.py prepare on the originals, edited copies for privacy. Remove installers "
            "and site clutter with Nano Banana on stills and Google Flow video editing on clips only where needed. "
            "Preserve real doors, site condition, actual movement and sound. No generated substitute. "
            "Receive edits, compare to originals at full size and play clips through, then select only passing shots. "
            "If blocked, report the blocked shot. Do not build, post, or run dot_orca.py recursively.\n"
            f"{extra}\nEnd with DOT_DONE: <selected.json path, selected roles and any excluded shots or blockers>"
        )
    elif mode in ("plan", "directions") and approach == "pitch":
        prompt = (
            "HTP Editor delegation on Shebbu — propose 3 creative film directions with 1 real keyframe PNG each (do NOT render full video yet).\n"
            f"Job folder: {posix_job}\n"
            "Follow C:/Users/mth97/Enki/.claude/skills/htp-editor/SKILL.md (§4-§4b), C:/Users/mth97/Enki/htp/video/editor-style.json, "
            "and the format menu (F1-F8) in C:/Users/mth97/Enki/htp/research/video-strategist-2026-12-13/SKILL.md (Hughie's overrides in htp-editor SKILL.md win).\n"
            "Rules: 3 genuinely different directions (A fits job, B bolder, C unexpected; exactly 1 in 3D; 3 distinct hook types), motion in frame 1 & point/product by 3s, "
            "real HTP proof only, NO huashu signature or 'AI'/'made with' text anywhere, NO superlatives (nhất/số 1/hàng đầu/duy nhất), "
            f"no customer phone/house number visible (do NOT blur HTP employees/installers — only blur customers/bystanders without consent). Save the 3 keyframe PNGs under {posix_job}/_editor/directions.\n"
            f"{extra}"
            "When finished, end your final message with:\n"
            "DOT_DONE: <one line per direction A/B/C with its exact PNG path on Shebbu>"
        )
    elif mode == "plan":
        prompt = (
            f"HTP Editor on Shebbu. Plan the cut for {posix_job}. Read "
            "C:/Users/mth97/Enki/.claude/skills/htp-editor/SKILL.md sections 4–4b. "
            "Save _editor/edit-plan.md with method, opening, timed shot list, actual sources, sound and payoff. "
            "Make only the preview that method calls for. No final render or post.\n"
            f"{extra}End with DOT_DONE: <method, plan and preview paths>"
        )
    elif mode == "build":
        dir_line = (f"Chosen direction: {direction}\n" if direction else
                    "Use the current job's matching edit-plan.md if present, otherwise follow the selected approach. "
                    "Choose A automatically only for an unattended pitch.\n")
        prompt = (
            "HTP Editor delegation on Shebbu — build and export the 9:16 huashu-motion MP4.\n"
            f"Job folder: {posix_job}\n"
            f"{dir_line}"
            "Follow C:/Users/mth97/Enki/.claude/skills/htp-editor/SKILL.md (§4-§5), C:/Users/mth97/Enki/htp/video/editor-style.json, "
            "and C:/Users/mth97/Enki/htp/research/video-strategist-2026-12-13/SKILL.md (Hughie's overrides in htp-editor SKILL.md win).\n"
            "Rules: real HTP proof only, motion in frame 1 & point/product by 3s, safe zones (clear of top 270px / bottom 670px / sides 65px), "
            "data-om-signature=\"off\" (confirm 'signature off'), NO 'AI'/'huashu'/'made with' text anywhere, NO superlatives (nhất/số 1/hàng đầu/duy nhất), "
            "both phones 0974 387 181 & 0963 021 639 on end card, do NOT blur HTP employees/installers (only blur customers/bystanders without consent), "
            f"om check 0 errors, render with OM_WORKERS=3, save project & MP4 under {posix_job}/_editor, and write materials.md. Do NOT post anything.\n"
            f"{extra}"
            "When finished, end your final message with:\n"
            "DOT_DONE: <exact MP4 path on Shebbu> | <project dir path>"
        )
    else:
        raise DotError(f"Unknown create mode: {mode!r}")
    replies = send_message(page, prompt, wait=True, timeout=timeout, settle=settle, until=r"DOT_DONE:")
    combined = "\n\n".join(m.get("text") or "" for m in replies)
    res = parse_done(combined)
    res["mode"] = mode
    res["jobDir"] = abs_job
    if mode == "cleanup":
        try:
            res["shots"] = cleanup.selected(Path(abs_job))
        except (ValueError, OSError, KeyError) as error:
            raise DotError(f"Cleanup incomplete: {error}\n{combined}") from error
    return res


def download_attachment(page, name, dest=None):
    """Download an image (via canvas) or file card (`Download <name>` button) from Dot's thread."""
    img = js(page, JS_IMG_DATA_URL % json.dumps(name))
    if img and img.get("dataUrl"):
        out_path = Path(dest) if dest else Path(img["alt"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(base64.b64decode(img["dataUrl"].split(",", 1)[1]))
        return {"kind": "image", "name": img["alt"], "path": str(out_path.resolve()), "w": img["w"], "h": img["h"]}

    matched = js(
        page,
        f"""(() => {{
          const q = {json.dumps(name)}.toLowerCase();
          const btns = [...document.querySelectorAll('article button[aria-label^="Download "]')];
          const b = btns.findLast(x => x.getAttribute('aria-label').slice(9).toLowerCase() === q)
            || btns.findLast(x => x.getAttribute('aria-label').slice(9).toLowerCase().includes(q));
          if (!b) return null;
          document.querySelectorAll('[data-dot-dl]').forEach(x => x.removeAttribute('data-dot-dl'));
          b.setAttribute('data-dot-dl', '1');
          return b.getAttribute('aria-label').slice(9);
        }})()""",
    )
    if not matched:
        raise DotError(f"No image or downloadable file matched {name!r} in the Dot thread.")
    res = orca("click", "--selector", '[data-dot-dl="1"]', page=page)
    downloads = (res.get("effects") or {}).get("downloads") or []
    src_path = None
    for d in downloads:
        if isinstance(d, dict):
            src_path = d.get("path") or d.get("savePath") or d.get("filePath")
        elif isinstance(d, str):
            src_path = d
    if not src_path:
        # Fallback: look in the user's Downloads folder for the matched filename.
        cand = Path.home() / "Downloads" / matched
        end = time.time() + 20
        while time.time() < end and not cand.exists():
            time.sleep(0.5)
        if cand.exists():
            src_path = str(cand)
    if dest and src_path and os.path.exists(src_path):
        out_path = Path(dest)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, out_path)
        return {"kind": "file", "name": matched, "path": str(out_path.resolve()), "source": src_path}
    return {"kind": "file", "name": matched, "path": src_path, "downloads": downloads}


def _print_messages(msgs):
    for m in msgs:
        print(f"[{m['sender']}] ({m['id'][-20:]})")
        if m["text"]:
            print(m["text"])
        if m["options"]:
            opts = ", ".join(f"{o['label']}{'' if not o['disabled'] else ' [disabled]'}" for o in m["options"])
            print(f"  Options: {opts}")
        if m["files"]:
            print(f"  Files: {', '.join(m['files'])}")
        if m["images"]:
            imgs = ", ".join(f"{i['alt']} ({i['w']}x{i['h']})" for i in m["images"])
            print(f"  Images: {imgs}")
        print()


def build_parser():
    p = argparse.ArgumentParser(description="Drive ChatGPT Dot through Orca's built-in browser.")
    p.add_argument("--page", help="Existing Orca browserPageId (auto-detected if omitted)")
    p.add_argument("--profile", default=PROFILE, help="Orca browser profile id")
    p.add_argument("--no-auto-login", action="store_true", help="Do not click Continue with Google if logged out")
    p.add_argument("--focus", action="store_true", help="Focus the Dot tab when creating it")
    p.add_argument("--close", action="store_true", help="Close the tab afterwards if this run created it")
    p.add_argument("--json", action="store_true", help="Emit JSON output")

    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show Dot connection, login, activity, and latest message")

    pr = sub.add_parser("read", help="Read recent messages from the Dot thread")
    pr.add_argument("-n", "--limit", type=int, default=10, help="Number of recent messages (default 10)")

    sub.add_parser("activity", help="List tasks in Dot's Activity panel")

    ps = sub.add_parser("send", help="Send a message (and optional attachments) to Dot")
    ps.add_argument("message", nargs="?", help="Message text, or '-' to read stdin")
    ps.add_argument("-f", "--file", help="Read message text from a file")
    ps.add_argument("-a", "--attach", action="append", default=[], help="File path to attach (repeatable)")
    ps.add_argument("--wait", action="store_true", help="Wait for Dot's reply")
    ps.add_argument("--until", help="Regex that a Dot reply must match before wait finishes")
    ps.add_argument("--timeout", type=int, default=180, help="Reply wait timeout in seconds (default 180)")
    ps.add_argument("--settle", type=int, default=5, help="Quiet seconds before reply is considered done")

    pw = sub.add_parser("wait", help="Wait for new reply messages from Dot")
    pw.add_argument("--after", help="Wait for replies after this data-message-id")
    pw.add_argument("--until", help="Regex that a Dot reply must match before wait finishes")
    pw.add_argument("--timeout", type=int, default=180, help="Timeout in seconds (default 180)")
    pw.add_argument("--settle", type=int, default=5, help="Quiet seconds before returning")

    pc = sub.add_parser("choose", help="Click an active quick-reply option button in Dot")
    pc.add_argument("label", help="Exact or partial option label")
    pc.add_argument("--wait", action="store_true", help="Wait for Dot's reply")
    pc.add_argument("--until", help="Regex that a Dot reply must match before wait finishes")
    pc.add_argument("--timeout", type=int, default=180, help="Reply wait timeout in seconds")
    pc.add_argument("--settle", type=int, default=5, help="Quiet seconds before returning")

    pv = sub.add_parser("review", help="Run independent Astra/Dot video+audio critic gate on an MP4")
    pv.add_argument("mp4", help="Local MP4 path on Shebbu")
    pv.add_argument("--job", help="Optional job folder for fact/proof verification")
    pv.add_argument("--channel", choices=reels.CHANNELS, default="zalo", help="Where the video will go")
    pv.add_argument("--opening", help="Opening shot label for analytics (otherwise taken from the critic)")
    pv.add_argument("--min-score", type=float, default=7.5, help="Minimum passing score /10 (default 7.5)")
    pv.add_argument("--timeout", type=int, default=300, help="Timeout in seconds (default 300)")
    pv.add_argument("--settle", type=int, default=4, help="Quiet seconds after verdict arrives")

    pcr = sub.add_parser("create", help="Delegate cleanup, edit planning or a huashu-motion build")
    pcr.add_argument("job_dir", help="Job folder path on Shebbu")
    pcr.add_argument("--mode", choices=["cleanup", "plan", "directions", "build"], default="plan")
    pcr.add_argument("--approach", choices=APPROACHES, default="auto")
    pcr.add_argument("--direction", help="Chosen direction (for --mode build)")
    pcr.add_argument("--notes", help="Extra notes or critic fixes to apply")
    pcr.add_argument("--timeout", type=int, default=600, help="Timeout in seconds (default 600)")
    pcr.add_argument("--settle", type=int, default=5, help="Quiet seconds after DOT_DONE arrives")

    pd = sub.add_parser("download", help="Download an image or file attachment from Dot")
    pd.add_argument("name", help="Filename (exact or partial match)")
    pd.add_argument("-o", "--output", help="Destination path")

    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    page, created = ensure_page(
        page=args.page,
        profile=args.profile,
        auto_login=not args.no_auto_login,
        focus=args.focus,
    )
    try:
        if args.cmd == "status":
            st = js(page, JS_STATE) or {}
            st["browserPageId"] = page
            st["profileId"] = args.profile
            msgs = get_messages(page, limit=1)
            st["latest"] = msgs[-1] if msgs else None
            if args.json:
                print(json.dumps(st, indent=2, ensure_ascii=False))
            else:
                print(f"Dot ready: {st.get('ready')} | Account: {st.get('account')} | Page: {page}")
                print(f"URL: {st.get('url')}")
                print(f"Messages: {st.get('messageCount')} | Generating: {st.get('generating')}")
                if st["latest"]:
                    print(f"Latest [{st['latest']['sender']}]: {st['latest']['text'][:180]}")

        elif args.cmd == "read":
            msgs = get_messages(page, limit=args.limit)
            if args.json:
                print(json.dumps(msgs, indent=2, ensure_ascii=False))
            else:
                _print_messages(msgs)

        elif args.cmd == "activity":
            items = get_activity(page)
            if args.json:
                print(json.dumps(items, indent=2, ensure_ascii=False))
            else:
                for it in items:
                    print(" - " + " | ".join(it))

        elif args.cmd == "send":
            if args.file:
                text = Path(args.file).read_text(encoding="utf-8")
            elif args.message == "-":
                text = sys.stdin.read()
            else:
                text = args.message or ""
            if not text.strip() and not args.attach:
                raise DotError("Provide a message, --file, stdin '-', or --attach.")
            res = send_message(
                page,
                text,
                attachments=args.attach,
                wait=args.wait,
                timeout=args.timeout,
                settle=args.settle,
                until=args.until,
            )
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            elif isinstance(res, list):
                _print_messages(res)
            else:
                print(f"Sent (messageId={res.get('messageId')})")

        elif args.cmd == "wait":
            replies = wait_for_reply(
                page,
                after_id=args.after,
                timeout=args.timeout,
                settle=args.settle,
                until=args.until,
            )
            if args.json:
                print(json.dumps(replies, indent=2, ensure_ascii=False))
            else:
                _print_messages(replies)

        elif args.cmd == "choose":
            res = choose_option(
                page,
                args.label,
                wait=args.wait,
                timeout=args.timeout,
                settle=args.settle,
                until=args.until,
            )
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(f"Chosen: {res['chosen']}")
                if res.get("replies"):
                    _print_messages(res["replies"])

        elif args.cmd == "review":
            res = review_video(
                page,
                args.mp4,
                job_dir=args.job,
                channel=args.channel,
                opening=args.opening,
                min_score=args.min_score,
                timeout=args.timeout,
                settle=args.settle,
            )
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(f"Verdict: {res['verdict']} ({res['score']}/10, min {res['minScore']}) | Passed: {res['passed']}")
                if res["fixes"]:
                    print("Fixes:")
                    for f in res["fixes"]:
                        print(f" - {f}")
                print("\n" + res["raw"])
            if not res["passed"]:
                raise SystemExit(2)

        elif args.cmd == "create":
            res = create_film(
                page,
                args.job_dir,
                mode=args.mode,
                approach=args.approach,
                direction=args.direction,
                notes=args.notes,
                timeout=args.timeout,
                settle=args.settle,
            )
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(f"Done ({res['mode']}): {res['summary']}")
                if res["paths"]:
                    print("Paths:")
                    for path in res["paths"]:
                        print(f" - {path}")

        elif args.cmd == "download":
            res = download_attachment(page, args.name, dest=args.output)
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(f"Downloaded {res['kind']} {res['name']} -> {res.get('path')}")
    finally:
        if created and args.close:
            close_tab(page)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (DotError, OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        raise SystemExit(1) from None

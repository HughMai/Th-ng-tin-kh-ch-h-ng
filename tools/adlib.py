"""Scrape public Meta Ad Library keyword searches (no login) and save each ad's main creative.

Usage: python -I adlib.py <outdir> <COUNTRY:query> [<COUNTRY:query> ...]
Writes <outdir>/<COUNTRY>-<slug>/ads.json + img/<libid>.jpg, then a contact sheet per query
(longest-running unique ads first) as <outdir>/sheet-<COUNTRY>-<slug>.jpg.
shortcut: parses the English Ad Library DOM text; if Meta changes the card layout, re-check with a screenshot.
"""
import io, json, re, sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

TODAY = datetime(2026, 11, 26)
CARDS_JS = r"""
() => [...document.querySelectorAll('span,div')]
  .filter(e => e.childElementCount === 0 && /^Library ID:/.test(e.textContent.trim()))
  .map(s => {
    let card = s;
    for (let i = 0; i < 20 && card.parentElement; i++) {
      const p = card.parentElement;
      if ((p.innerText.match(/Library ID:/g) || []).length > 1) break;
      card = p;
    }
    return {
      text: card.innerText,
      imgs: [...card.querySelectorAll('img')].filter(i => i.naturalWidth >= 150)
              .map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight})),
      posters: [...card.querySelectorAll('video')].map(v => v.poster).filter(Boolean),
    };
  })
"""


def parse(card):
    t = card["text"]
    lib = re.search(r"Library ID:\s*(\d+)", t)
    sm = re.search(r"Started running on (\d{1,2} \w{3} \d{4})", t)
    adv = re.search(r"See (?:ad|summary) details\n(.+?)\nSponsored\n", t)
    body = re.search(r"\nSponsored\n(.*)", t, re.S)
    started = datetime.strptime(sm.group(1), "%d %b %Y") if sm else None
    return {
        "id": lib.group(1) if lib else "",
        "adv": adv.group(1).strip() if adv else "?",
        "started": sm.group(1) if sm else "",
        "days": (TODAY - started).days if started else -1,
        "versions": "multiple versions" in t,
        "text": (body.group(1).strip() if body else "")[:1500],
        "img": (card["imgs"] and max(card["imgs"], key=lambda i: i["w"] * i["h"])["src"]) or
               (card["posters"] and card["posters"][0]) or "",
        "video": bool(card["posters"]),
    }


def scrape(page, country, q, outdir, want=45):
    slug = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
    d = outdir / f"{country}-{slug}"
    (d / "img").mkdir(parents=True, exist_ok=True)
    url = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all"
           f"&country={country}&q={quote(chr(34) + q + chr(34))}&search_type=keyword_exact_phrase&media_type=all")
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(6000)
    last = 0
    for _ in range(12):
        n = page.evaluate("() => (document.body.innerText.match(/Library ID:/g) || []).length")
        if n >= want or (n == last and n > 0):
            break
        last = n
        page.mouse.wheel(0, 6000)
        page.wait_for_timeout(2500)
    ads = [parse(c) for c in page.evaluate(CARDS_JS)]
    for a in ads:
        if not a["img"] or not a["id"]:
            continue
        try:
            r = page.request.get(a["img"], timeout=30000)
            if r.ok:
                Image.open(io.BytesIO(r.body())).convert("RGB").save(d / "img" / f"{a['id']}.jpg", quality=88)
                a["file"] = f"img/{a['id']}.jpg"
        except Exception as e:  # one broken image must not lose the rest
            a["err"] = str(e)[:100]
    (d / "ads.json").write_text(json.dumps({"country": country, "q": q, "url": url, "ads": ads},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
    sheet(d, outdir / f"sheet-{country}-{slug}.jpg", f"{country} \"{q}\"  {len(ads)} ads")
    return len(ads)


def sheet(d, out, title, cols=4, rows=3, tw=360, th=450):
    data = json.loads((d / "ads.json").read_text(encoding="utf-8"))
    seen, picks = set(), []
    for a in sorted(data["ads"], key=lambda a: -a["days"]):
        k = (a["adv"], a["text"][:50])
        if a.get("file") and k not in seen:
            seen.add(k); picks.append(a)
    picks = picks[: cols * rows]
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
    big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
    W, H = cols * tw, 40 + rows * (th + 46)
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    dr.text((10, 8), title, fill="black", font=big)
    for i, a in enumerate(picks):
        x, y = (i % cols) * tw, 40 + (i // cols) * (th + 46)
        im = Image.open(d / a["file"]); im.thumbnail((tw - 8, th - 8))
        img.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        cap = f"{a['adv'][:26]} · {a['days']}d{' ▶' if a['video'] else ''}"
        dr.text((x + 6, y + th + 2), cap, fill="black", font=font)
        dr.text((x + 6, y + th + 22), re.sub(r"\s+", " ", a["text"])[:40], fill="#555", font=font)
    img.save(out, quality=85)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    outdir = Path(sys.argv[1]); outdir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=False)
        page = browser.new_context(locale="en-US", viewport={"width": 1440, "height": 1000}).new_page()
        for arg in sys.argv[2:]:
            country, q = arg.split(":", 1)
            try:
                print(f"{country} {q!r}: {scrape(page, country, q, outdir)} ads", flush=True)
            except Exception as e:
                print(f"{country} {q!r}: FAILED {str(e)[:200]}", flush=True)
        browser.close()

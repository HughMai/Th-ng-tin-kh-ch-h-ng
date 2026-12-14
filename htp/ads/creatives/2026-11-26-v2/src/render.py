"""Screenshot each 1080x1350 <section id> of <dir>/ads.html to <dir>/out/<id>.png.
Usage: python -I render.py <dir> [ids...]   (serves <dir> on :8766 while it runs)
"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1])
ids = sys.argv[2:] or ["n1", "n2", "n3", "k1", "k2", "k3", "k4"]
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8766), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
(root / "out").mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge", headless=False)
    page = b.new_context(viewport={"width": 1200, "height": 1500}, device_scale_factor=1).new_page()
    page.goto("http://127.0.0.1:8766/ads.html", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(800)
    bad = page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
    fonts = page.evaluate("[document.fonts.check('800 40px \"Barlow Condensed\"'), document.fonts.check('500 20px \"Be Vietnam Pro\"')]")
    print("broken images:", bad or "none", "| fonts loaded:", fonts)
    for i in ids:
        page.locator(f"#{i}").screenshot(path=str(root / "out" / f"{i}.png"))
        print("saved", i)
    b.close()
srv.shutdown()

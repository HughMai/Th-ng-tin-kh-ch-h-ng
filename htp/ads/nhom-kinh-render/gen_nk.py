"""Generate the nhôm kính configurator images with Gemini (Nano Banana Pro), raw PNGs + prompts.

Phase 1: standalone shots (type photos, hardware close-ups) and the two bases.
Phase 2: edits of the bases (frame colours, glass types), so only one thing changes per set.
Usage: python gen_nk.py [only-name ...]
"""
import base64, concurrent.futures as cf, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "gen-raw")
os.makedirs(RAW, exist_ok=True)
MODEL = "gemini-3-pro-image"
KEY = re.search(r"^GEMINI_API_KEY=(.*)$", open("C:/Users/mth97/Enki/.env", encoding="utf-8").read(), re.M).group(1).strip().strip('"')

SCENE = ("Photorealistic architectural photo, natural daylight, true-to-life colours, sharp focus, eye level. "
         "The setting is a modern home in the Mekong Delta of Vietnam: light painted walls, large light-grey porcelain floor tiles. "
         "No people, no text, no letters, no numbers, no logos, no watermarks, no signage.")
CLOSE = ("Photorealistic close-up product photo, soft natural daylight, true-to-life colours, shallow depth of field. "
         "No people, no hands, no text, no letters, no logos, no watermarks.")

JOBS = {
    # Door types HTP has no photo of.
    "kieu-truot-quay": SCENE + " A 4-panel aluminium slide-and-turn glass door (Vietnamese: cua nhom truot quay) between a living room and a covered balcony with plants. "
        "Matte dark grey aluminium frame and sashes, clear glass. Show how it opens: the panels slide along a top and bottom track to the left jamb and then swing open 90 degrees; "
        "here three panels are already slid to the left and swung open, stacked neatly side by side perpendicular to the wall like pages of a book, and the fourth panel is still closed on the right. "
        "Straight-on view of the whole opening, about 3.6 m wide and 2.6 m tall, ceiling and floor visible.",
    "kieu-kinh-ban-le-san": SCENE + " A frameless tempered glass double entrance door (Vietnamese: cua kinh cuong luc ban le san) at the front of a shophouse ground floor, seen from inside. "
        "Two 10 mm clear tempered glass leaves with no aluminium frame around them, polished stainless steel patch fittings at the top and bottom corners of each leaf, hidden floor spring hinges, "
        "long vertical stainless steel H-shaped pull handles near the meeting edges. Fixed glass side panels and a glass transom above, joined with small stainless clamps. One leaf is slightly open. "
        "Straight-on view of the whole door.",
    "kieu-kinh-truot": SCENE + " A frameless tempered glass sliding door between a living room and a kitchen. "
        "One 10 mm clear tempered glass panel hangs from a brushed stainless steel top rail on two visible roller hangers and slides sideways in front of a fixed glass panel. "
        "There is no aluminium frame around the glass and no hinges at all; only a small guide on the floor. A long vertical stainless steel pull handle. The door is half open. "
        "Straight-on view of the whole door, ceiling and floor visible.",
    # Bases for the edit sets.
    "base-mau": CLOSE + " Close-up of a matte dark grey (graphite grey) powder-coated aluminium casement door at hand height, where the two door leaves meet. "
        "The chunky aluminium profiles of both leaves (about 55 mm wide) fill a large part of the picture so their colour and surface are easy to judge; rubber gaskets; "
        "a black lever handle with a narrow escutcheon plate; clear glass panes with a softly blurred bright room behind. Straight-on.",
    "base-kinh": CLOSE + " Close-up of a clear glass pane set in a matte dark grey aluminium window frame; the frame shows along the left and bottom edges. "
        "About one metre behind the glass, inside a bright room, stand a green potted fiddle-leaf fig and a light wooden chair, so the picture shows exactly how much the glass lets you see through. "
        "Straight-on, sharp focus on the glass plane.",
    # Hardware close-ups.
    "pk-tay-gat": CLOSE + " A black aluminium lever door handle with a long narrow escutcheon plate and a key cylinder below it, the handle of a multi-point lock, "
        "mounted on the stile of a matte dark grey aluminium casement door with clear glass. Straight-on.",
    "pk-van-tay": CLOSE + " A slim black smart door lock with a fingerprint sensor, a small touch keypad and a lever handle, made for narrow aluminium doors, "
        "mounted on the stile of a matte dark grey aluminium door with clear glass. Straight-on.",
    "pk-lua-moc": CLOSE + " A slim black vertical handle with a small thumb lever for the hook lock of an aluminium sliding door, "
        "mounted on the meeting stile of a matte dark grey aluminium sliding door with clear glass. Straight-on.",
    "pk-lua-am": CLOSE + " A black flush recessed pull set into the stile of a matte dark grey aluminium sliding door with clear glass; flat and minimal, nothing sticks out. Straight-on.",
    "pk-h-inox": CLOSE + " A long brushed stainless steel H-shaped pull handle through-bolted on a frameless clear tempered glass door, with a stainless patch fitting at the bottom corner of the glass. Straight-on.",
    "pk-tron-am": CLOSE + " A round recessed stainless steel finger pull set into a frameless clear tempered glass sliding door panel, a brushed stainless top rail visible above. Straight-on.",
    "pk-tay-so": CLOSE + " A small black window handle on the frame of a matte dark grey aluminium casement window with clear glass; the handle points down, locked. Straight-on.",
}

KEEP_MAU = " Keep the black handle, the glass, the room behind, the composition, the lighting and every other detail exactly the same."
EDITS = {  # name: (base, prompt)
    "mau-den": ("base-mau", "Edit this photo: change only the colour of the aluminium door profiles to matte black powder coat." + KEEP_MAU),
    "mau-trang-su": ("base-mau", "Edit this photo: change only the colour of the aluminium door profiles to glossy porcelain white powder coat." + KEEP_MAU),
    "mau-nau-cafe": ("base-mau", "Edit this photo: change only the colour of the aluminium door profiles to a dark coffee-brown powder coat." + KEEP_MAU),
    "mau-van-go": ("base-mau", "Edit this photo: change only the finish of the aluminium door profiles to a realistic wood-grain finish: warm medium-brown oak grain printed on the aluminium, the grain running along the length of each profile." + KEEP_MAU),
}
KEEP_KINH = " Keep the aluminium frame, the plant and chair behind, the composition and the lighting the same, so the only difference is the glass."
for name, glass in {
    "kinh-mo": "frosted sandblasted glass: an even milky-white translucent surface; the plant and chair behind become soft, blurred, barely recognisable shapes",
    "kinh-xam-khoi": "smoky grey tinted glass: still see-through but darker and grey; the plant and chair are visible but dimmer",
    "kinh-tra": "bronze tinted glass: still see-through with a warm tea-brown tint",
    "kinh-phan-quang": "mirror-coated reflective solar glass seen from outside on a bright day: the pane works almost like a mirror, showing a clear reflection of blue sky, white clouds and green trees across the whole pane; the plant and chair behind can only just be made out through the reflection",
    "kinh-soc": "reeded (fluted) patterned glass: narrow vertical ribs about 8 mm wide across the whole pane; the plant and chair behind break into soft vertical stripes of colour",
    "kinh-giot-nuoc": "patterned glass with a raindrop texture: small irregular droplet-shaped bumps across the whole pane that scatter the view; the plant and chair behind are distorted and blurred",
    "kinh-caro": "patterned glass with a small square grid texture: a regular grid of small raised squares about 10 mm across the whole pane; the plant and chair behind break into a soft mosaic",
}.items():
    EDITS[name] = ("base-kinh", f"Edit this photo: replace only the clear glass with {glass}." + KEEP_KINH)


def call(prompt, ref=None):
    parts = [{"text": prompt}]
    if ref:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(ref, "rb").read()).decode()}})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(), headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=240))
    for p in data["candidates"][0]["content"]["parts"]:
        blob = p.get("inlineData") or p.get("inline_data")
        if blob:
            return base64.b64decode(blob["data"])
    raise RuntimeError("no image in response: " + json.dumps(data)[:300])


def run(name, prompt, ref=None):
    out = os.path.join(RAW, name + ".png")
    for attempt in range(2):
        try:
            t = time.time()
            img = call(prompt, ref)  # before open(): a failed call must not leave an empty file
            open(out, "wb").write(img)
            return f"{name}: ok {time.time() - t:.0f}s"
        except Exception as e:  # one retry, then report
            err = f"{name}: FAIL {e}"
    return err


def main():
    only = set(sys.argv[1:])
    want = lambda n: not only or n in only
    manifest_path = os.path.join(RAW, "prompts.json")
    manifest = json.load(open(manifest_path, encoding="utf-8")) if os.path.exists(manifest_path) else {}
    ok = lambda n: os.path.exists(os.path.join(RAW, n + ".png"))
    with cf.ThreadPoolExecutor(6) as pool:
        futs = [pool.submit(run, n, p) for n, p in JOBS.items() if want(n)]
        for f in cf.as_completed(futs):
            print(f.result(), flush=True)
        manifest.update({n: {"model": MODEL, "prompt": p} for n, p in JOBS.items() if want(n) and ok(n)})
        futs = [pool.submit(run, n, p, os.path.join(RAW, b + ".png")) for n, (b, p) in EDITS.items() if want(n) and ok(b)]
        for f in cf.as_completed(futs):
            print(f.result(), flush=True)
        manifest.update({n: {"model": MODEL, "prompt": p, "edited_from": b} for n, (b, p) in EDITS.items() if want(n) and ok(n)})
    json.dump(manifest, open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

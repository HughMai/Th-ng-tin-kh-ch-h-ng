"""Generate the 36 native 16:10 HTP Door Studio macro camera renders (and optional showcase 2K upgrade)
via Google Gemini Pro on hungthanhphat6688@gmail.com (/u/3) through Enki/tools/gemini_orca.py.

Usage:
  python gen_studio_detail.py                 # generate every missing detail raw in base-first order
  python gen_studio_detail.py --account 3     # stay on /u/3 Pro
  python gen_studio_detail.py --bases-only    # generate only the 13 standalone base shots first
  python gen_studio_detail.py name1 name2 ... # specific jobs (overwrites if --force)
"""
import argparse, json, msvcrt, os, sys, time

sys.path.insert(0, "C:/Users/mth97/Enki/tools")
import gemini_orca as go  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "gen-raw")
MANIFEST = os.path.join(RAW, "prompts.json")

ASK_MACRO = (
    "Generate one LANDSCAPE 16:9 photorealistic architectural product macro photograph, "
    "shot with a 85mm architectural macro lens, soft natural daylight, warm calm living-room bokeh in background, "
    "main subject centred with generous breathing room top and bottom so a 16:10 center crop frames it cleanly. "
    "Ultra-crisp machined aluminium and hardware detail, museum showroom quality. "
    "No text, no numbers, no letters, no logos, no watermarks, no hands, no people. Description: "
)
EDIT_KEEP = (
    " Keep the exact camera angle, framing, lighting, background bokeh, gaskets, and all surrounding parts "
    "100% identical. No text, no logos, no watermarks, no hands."
)

# Standalone base shots (13) — run FIRST so every control group immediately gets a native 16:10 macro
BASE_JOBS = {
    "build-cl8": (
        "Three-quarter architectural macro cutaway of an 8mm clear tempered glass corner seated neatly inside "
        "a matte dark-grey (graphite) multi-chamber aluminium window sash channel with black EPDM rubber gaskets. "
        "The polished greenish safety-beveled edge of the single 8mm glass pane is crisp and clearly visible, showing "
        "clean residential 8mm monolithic thickness."
    ),
    "profile-xam-ghi": (
        "Three-quarter architectural macro close-up of a precision 45-degree mitered corner joint of a heavy "
        "multi-chamber matte dark-grey (graphite) powder-coated aluminium door frame, showing the crisp hairline miter seam, "
        "tight black double EPDM weatherseal gaskets, and clean clear glass corner. Strictly NO handle, NO lock, NO hardware."
    ),
    "hw-tay-gat-den": (
        "Straight-on architectural macro close-up of a sleek matte black aluminium-door multi-point lever handle "
        "with slim vertical backplate and euro key cylinder mounted on the meeting stile of a matte dark-grey aluminium "
        "glass door, closed, clear glass with soft living room bokeh behind."
    ),
    "hw-van-tay-den": (
        "Straight-on architectural macro close-up of a modern ultra-slim matte black smart fingerprint and touch-keypad "
        "lever lock engineered specifically for narrow-stile aluminium glass doors, mounted cleanly on a dark-grey "
        "aluminium door frame, subtle matte black glass sensor strip and black lever handle."
    ),
    "hw-lua-moc-den": (
        "Straight-on architectural macro close-up of a minimalist matte black vertical D-pull sliding door handle "
        "with integrated recessed hook-lock thumb latch mounted on the narrow meeting stile of a dark-grey aluminium "
        "sliding glass door, clear glass."
    ),
    "hw-lua-am-den": (
        "Straight-on architectural macro close-up of a minimalist matte black flush recessed sliding-door pocket pull "
        "handle set completely flat inside the narrow aluminium stile of a slim-frame sliding glass door, crisp machined slot."
    ),
    "hw-tay-so-den": (
        "Straight-on architectural macro close-up of a sleek matte black aluminium casement window espagnolette handle "
        "mounted neatly on a dark-grey aluminium window sash meeting stile, clear glass with garden bokeh behind."
    ),
    "hw-h-inox-inox": (
        "Three-quarter architectural macro close-up of a long cylindrical brushed stainless steel (inox) vertical H-shaped "
        "pull handle and crisp stainless corner patch fitting mounted on a frameless 10mm clear tempered glass double door, "
        "polished green glass edges catching soft daylight."
    ),
    "hw-tron-am-inox": (
        "Three-quarter architectural macro close-up of a circular brushed stainless steel (inox) flush recessed finger pull "
        "set into a frameless 10mm clear tempered glass sliding door, with an exposed brushed stainless top-rail roller "
        "hanger softly visible in the upper composition."
    ),
    "hinge-3d": (
        "Straight-on architectural macro close-up of a heavy-duty matte black 3D adjustable barrel hinge with three crisp "
        "machined knuckles mounted externally along the hinge seam of a closed matte dark-grey aluminium glass door and its frame."
    ),
    "hinge-am": (
        "Three-quarter architectural macro close-up of the hinge edge of a matte dark-grey aluminium glass door standing "
        "gently cracked open 25 degrees: a compact metallic concealed hinge (hidden hinge) sits cleanly recessed inside the "
        "frame rebate gap, while the outer faces of the door leaf and outer frame have ZERO visible hinge barrels — just an "
        "unbroken flush architectural line."
    ),
    "extra-tay-co": (
        "Three-quarter architectural macro close-up of a sleek matte black overhead hydraulic door closer body and crisp "
        "articulated folding arm mounted cleanly on the upper horizontal top rail of a matte dark-grey aluminium glass door "
        "and the head frame above it."
    ),
    "extra-luoi": (
        "Three-quarter architectural macro close-up of a fine charcoal-grey pleated accordion retractable mosquito mesh "
        "screen (insect screen) neatly mounted inside a matte dark-grey aluminium door frame, the pleated mesh drawn halfway "
        "across the opening with lush green tropical garden leaves softly blurred behind."
    ),
}

# Variant edits (23) — edit directly from their locked base so framing & lighting match 1:1 on crossfade
EDIT_JOBS = {
    # Glass builds (4 edits of build-cl8)
    "build-cl10": ("build-cl8",
        "Edit this photo: change only the glass pane to noticeably thicker 10mm clear tempered glass with a wider, "
        "heavier polished greenish beveled edge." + EDIT_KEEP),
    "build-cl12": ("build-cl8",
        "Edit this photo: replace the glass pane with a very thick heavy-duty 12mm monolithic tempered glass corner "
        "held in a sleek brushed stainless steel clamp channel, showing its substantial polished 12mm green glass edge." + EDIT_KEEP),
    "build-dan": ("build-cl8",
        "Edit this photo: change only the single glass pane into 2-ply laminated safety glass (two bonded panes with a "
        "distinct, crisp translucent milky PVB safety interlayer line running cleanly down the exact middle of the polished edge)." + EDIT_KEEP),
    "build-hop": ("build-cl8",
        "Edit this photo: change the single pane into a double-glazed insulated glass unit (two parallel clear glass panes "
        "separated by a 9mm perforated brushed-aluminium hollow spacer bar and neat black primary butyl edge seal seated "
        "inside a deeper dark-grey aluminium sash)." + EDIT_KEEP),

    # Handle-free profile colours (4 edits of profile-xam-ghi)
    "profile-den": ("profile-xam-ghi",
        "Edit this photo: change only the aluminium profile colour to deep matte black powder coat. Keep strictly no handle or lock." + EDIT_KEEP),
    "profile-trang-su": ("profile-xam-ghi",
        "Edit this photo: change only the aluminium profile colour to smooth glossy porcelain white powder coat. Keep strictly no handle or lock." + EDIT_KEEP),
    "profile-nau-cafe": ("profile-xam-ghi",
        "Edit this photo: change only the aluminium profile colour to rich dark coffee-brown metallic powder coat. Keep strictly no handle or lock." + EDIT_KEEP),
    "profile-van-go": ("profile-xam-ghi",
        "Edit this photo: change only the aluminium profile finish to a realistic warm medium-brown oak wood-grain finish "
        "printed on the aluminium, the fine wood grain running lengthwise along each bar and meeting cleanly at the 45-degree miter seam. "
        "Keep strictly no handle or lock." + EDIT_KEEP),

    # Handle colour variants — Tay gạt (3)
    "hw-tay-gat-bac": ("hw-tay-gat-den",
        "Edit this photo: change only the lever handle, backplate, and keyhole surround finish to brushed satin silver anodised metal." + EDIT_KEEP),
    "hw-tay-gat-trang": ("hw-tay-gat-den",
        "Edit this photo: change only the lever handle and backplate finish to smooth porcelain white powder coat." + EDIT_KEEP),
    "hw-tay-gat-vang": ("hw-tay-gat-den",
        "Edit this photo: change only the lever handle, backplate, and keyhole surround finish to warm brushed brass champagne gold PVD metal." + EDIT_KEEP),

    # Handle colour variants — Khóa vân tay (3)
    "hw-van-tay-bac": ("hw-van-tay-den",
        "Edit this photo: change only the smart lock metal body and lever handle finish to brushed satin silver metal, keeping the black touch keypad glass." + EDIT_KEEP),
    "hw-van-tay-trang": ("hw-van-tay-den",
        "Edit this photo: change only the smart lock metal body and lever handle finish to porcelain white, keeping the sleek black touch keypad glass." + EDIT_KEEP),
    "hw-van-tay-vang": ("hw-van-tay-den",
        "Edit this photo: change only the smart lock metal body and lever handle finish to warm champagne brass gold metal, keeping the black touch keypad glass." + EDIT_KEEP),

    # Handle colour variants — Tay nắm lùa khóa móc (3)
    "hw-lua-moc-bac": ("hw-lua-moc-den",
        "Edit this photo: change only the sliding D-pull handle and thumb latch finish to brushed satin silver metal." + EDIT_KEEP),
    "hw-lua-moc-trang": ("hw-lua-moc-den",
        "Edit this photo: change only the sliding D-pull handle and thumb latch finish to smooth porcelain white powder coat." + EDIT_KEEP),
    "hw-lua-moc-vang": ("hw-lua-moc-den",
        "Edit this photo: change only the sliding D-pull handle and thumb latch finish to warm brushed brass gold metal." + EDIT_KEEP),

    # Handle colour variants — Tay nắm âm & Tay nắm cửa sổ (2)
    "hw-lua-am-bac": ("hw-lua-am-den",
        "Edit this photo: change only the flush recessed pocket pull handle finish to brushed satin silver metal." + EDIT_KEEP),
    "hw-tay-so-trang": ("hw-tay-so-den",
        "Edit this photo: change only the casement window handle finish to smooth porcelain white powder coat." + EDIT_KEEP),

    # Frameless hardware finish variants (4)
    "hw-h-inox-den": ("hw-h-inox-inox",
        "Edit this photo: change only the long H-shaped pull handle and corner patch fitting finish to deep matte black anodised metal." + EDIT_KEEP),
    "hw-h-inox-vang": ("hw-h-inox-inox",
        "Edit this photo: change only the long H-shaped pull handle and corner patch fitting finish to polished mirror brass gold PVD stainless steel." + EDIT_KEEP),
    "hw-tron-am-den": ("hw-tron-am-inox",
        "Edit this photo: change only the round recessed finger pull and visible top-rail roller hardware finish to matte black." + EDIT_KEEP),
    "hw-tron-am-vang": ("hw-tron-am-inox",
        "Edit this photo: change only the round recessed finger pull and visible top-rail roller hardware finish to polished brass gold." + EDIT_KEEP),
}


def record(name, entry):
    lock = MANIFEST + ".lock"
    for _ in range(100):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            time.sleep(0.1)
    try:
        manifest = {}
        if os.path.exists(MANIFEST):
            with open(MANIFEST, encoding="utf-8") as f:
                manifest = json.load(f)
        manifest[name] = entry
        tmp = f"{MANIFEST}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=1)
        os.replace(tmp, MANIFEST)
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--account", type=int, help="pin to /u/N (default: ACCOUNT_ORDER starting on Pro /u/3)")
    ap.add_argument("--bases-only", action="store_true")
    ap.add_argument("--force", action="store_true", help="regenerate even if PNG already exists")
    opts = ap.parse_args()

    ordered = [(n, ASK_MACRO + p, None) for n, p in BASE_JOBS.items()]
    if not opts.bases_only:
        ordered += [(n, p, os.path.join(RAW, b + ".png")) for n, (b, p) in EDIT_JOBS.items()]

    if opts.names:
        by_name = {j[0]: j for j in ordered}
        jobs = [by_name[n] for n in opts.names if n in by_name]
    else:
        jobs = ordered

    if not opts.force:
        jobs = [j for j in jobs if not os.path.exists(os.path.join(RAW, j[0] + ".png"))]

    if not jobs:
        print("nothing to generate: all requested studio detail raws exist", flush=True)
        return

    lock = open(os.path.join(RAW, ".run.lock"), "a+")
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("another image generation run is active")

    page = go.open_tab()
    try:
        spent = set()
        if opts.account is not None:
            n = opts.account
            if "/restrictions/" in go.open_account(page, n):
                sys.exit(f"Google restricts /u/{n}")
        elif (n := go.first_account(page, spent)) is None:
            sys.exit("no usable Gemini account")
        print(f"on /u/{n} ({go.account_email(page)}) — {len(jobs)} job(s)", flush=True)
        fails = 0
        for name, prompt, ref in jobs:
            if ref and not os.path.exists(ref):
                print(f"{name}: skipped (base {os.path.basename(ref)} missing)", flush=True)
                continue
            t0 = time.time()
            refs = [ref] if ref else []
            try:
                if opts.account is not None:
                    img, src = go.generate(page, n, prompt, refs)
                else:
                    img, src, n = go.generate_any(page, n, prompt, refs, spent)
            except go.CapReached as e:
                print(f"{name}: CAP {e}; stopping", flush=True)
                break
            except Exception as e:
                print(f"{name}: FAIL {str(e)[:200]}", flush=True)
                fails += 1
                if fails == 5:
                    if opts.account is not None or (n := go.next_account(page, n, spent)) is None:
                        print("stopping: 5 failures in a row", flush=True)
                        break
                    fails = 0
                continue
            fails = 0
            png = os.path.join(RAW, name + ".png")
            with open(png, "wb") as f:
                f.write(img)
            who = go.account_email(page)
            plan = "subscription" if who in go.PRO_ACCOUNTS else "free account"
            entry = {"model": f"Gemini web app ({plan}), image generation", "prompt": prompt}
            if ref:
                entry["edited_from"] = os.path.basename(ref)[:-4]
            record(name, entry)
            print(f"{name}: ok {time.time()-t0:.0f}s {len(img)//1024}KB", flush=True)
    finally:
        go.close_tab(page)


if __name__ == "__main__":
    main()

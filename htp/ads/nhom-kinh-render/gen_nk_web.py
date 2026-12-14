"""Generate the configurator images through the Gemini web app in Orca's built-in browser (Enki/tools/gemini_orca.py;
10/12: moved off the Edge window on CDP 9333), because the API key's free-tier image quota is spent for the day.

Usage: python gen_nk_web.py [name ...]   (no names = every job still missing in gen-raw/)
       python gen_nk_web.py --account N [--minutes M]
           stay on the Google account at gemini.google.com/u/N and stop at that account's cap (or after M minutes)
Orca must be running: each run opens its own background tab and closes it at the end.
Prompts come from gen_nk.py (JOBS, EDITS); results land in gen-raw/<name>.png and gen-raw/prompts.json.
"""
import argparse, json, msvcrt, os, sys, time

sys.path.insert(0, "C:/Users/mth97/Enki/tools")
import gemini_orca as go  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import gen_nk  # noqa: E402  (module-level code only builds dicts; generation runs under __main__ guard below)

RAW = gen_nk.RAW
ASK = "Generate one square (1:1) photorealistic image, no text in the image. Description: "
MANIFEST = os.path.join(RAW, "prompts.json")
CLAIMS = os.path.join(RAW, ".claims")


def claim(name):
    """Take a job for this run, or False when another worker has it. A claim older than 15 minutes is left by a
    worker that died mid-job, and is taken over."""
    path = os.path.join(CLAIMS, name)
    os.makedirs(CLAIMS, exist_ok=True)
    try:
        if time.time() - os.path.getmtime(path) > 900:
            os.remove(path)
    except OSError:
        pass
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL))
        return True
    except FileExistsError:
        return False


def unclaim(name):
    try:
        os.remove(os.path.join(CLAIMS, name))
    except OSError:
        pass


def record(name, entry):
    """Add one image to prompts.json. Workers side by side take turns through a lock file and read the file fresh,
    so none overwrites another's entries."""
    lock = MANIFEST + ".lock"
    for _ in range(100):  # 10 s; past that the lock is one a killed worker left behind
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
    sys.stdout.reconfigure(encoding="utf-8")  # the cap notice is Vietnamese; a cp1252 console crashed on it
    import gen_scene  # the scene renders and the new close-ups (03/12, second round)
    jobs = [(n, p, None) for n, p in {**gen_nk.JOBS, **gen_scene.JOBS}.items()] + [
        (n, p, os.path.join(RAW, b + ".png")) for n, (b, p) in {**gen_nk.EDITS, **gen_scene.EDITS}.items()]
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--account", type=int, help="stay on gemini.google.com/u/N; no switching at the cap")
    ap.add_argument("--minutes", type=float, help="start no new job after this many minutes")
    opts = ap.parse_args(_args)
    # One run at a time: two programs driving the same Gemini session keep each other's upload menu from opening
    # (04/12). Windows drops the lock when a run's process ends, even by a crash.
    lock = open(os.path.join(RAW, ".run.lock"), "a+")
    lock.seek(0)  # every run locks the same byte
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("another run is going; runs side by side break each other's uploads")
    if opts.names:
        by_name = {j[0]: j for j in jobs}  # keep the order the names were given
        jobs = [by_name[n] for n in opts.names if n in by_name]
    else:
        jobs = [j for j in jobs if not os.path.exists(os.path.join(RAW, j[0] + ".png"))]
    if not jobs:
        print("nothing to make: every job has a raw in gen-raw/", flush=True)
        return
    end = time.time() + opts.minutes * 60 if opts.minutes else float("inf")
    page = go.open_tab()
    try:
        spent = set()  # accounts whose image cap ran out during this run
        if opts.account is not None:
            n = opts.account
            if "/restrictions/" in go.open_account(page, n):
                sys.exit(f"Google restricts /u/{n} from Gemini")
        elif (n := go.first_account(page, spent)) is None:  # /u/0 (the subscription) is banned since 07/12
            sys.exit("no account Google hasn't restricted from Gemini")
        print(f"   on /u/{n}", flush=True)
        fails = 0  # in a row, on the current account
        for name, prompt, ref in jobs:
            if time.time() > end:
                print(f"stopping: {opts.minutes:g} minutes are up", flush=True)
                break
            if ref and not os.path.exists(ref):
                print(f"{name}: skipped, base missing", flush=True)
                continue
            png = os.path.join(RAW, name + ".png")
            if os.path.exists(png) or not claim(name):  # made already, or another worker has it
                continue
            if os.path.exists(png):  # finished by another worker between the two checks
                unclaim(name)
                continue
            t = time.time()
            text, refs = (ASK if not ref else "") + prompt, [ref] if ref else []
            try:
                if opts.account is not None:
                    img, src = go.generate(page, n, text, refs)
                else:
                    img, src, n = go.generate_any(page, n, text, refs, spent)
            except go.CapReached as e:
                unclaim(name)  # another account can still make it
                print(f"{name}: CAP {e}; stopping", flush=True)
                break
            except Exception as e:
                print(f"{name}: FAIL {str(e)[:200]}", flush=True)  # the claim stays: no other worker retries it this run
                fails += 1
                if fails == 5:  # an account that fails every job would otherwise fail the whole remaining grid
                    if opts.account is not None or (n := go.next_account(page, n, spent)) is None:
                        print("stopping: 5 failures in a row", flush=True)
                        break
                    print(f"   5 failures in a row; switched to /u/{n}", flush=True)
                    fails = 0
                continue
            fails = 0
            with open(png, "wb") as f:
                f.write(img)
            # Record whether the active Google account is a Gemini Pro subscription or free account.
            who = go.account_email(page)
            plan = "subscription" if who in go.PRO_ACCOUNTS else "free account"
            entry = {"model": f"Gemini web app ({plan}), image generation", "prompt": text}
            if ref:
                entry["edited_from"] = os.path.basename(ref)[:-4]
            record(name, entry)
            unclaim(name)
            print(f"{name}: ok {time.time() - t:.0f}s {len(img)//1024}KB {src[:80]}", flush=True)
    finally:
        go.close_tab(page)


if __name__ == "__main__":
    main()

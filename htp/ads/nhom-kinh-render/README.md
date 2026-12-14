# Nhôm kính configurator renders

The photos behind the "Tự chọn mẫu cửa" configurator on `/cua-nhom-kinh-can-tho`
(Website-HTP, `components/NhomKinhConfigurator.tsx`). Background and decisions:
[`../nhom-kinh-configurator-2026-12-03.md`](../nhom-kinh-configurator-2026-12-03.md).

## Files

| File | What it does |
|---|---|
| `gen_nk.py` | First-round prompts (close-up bases, colour and glass close-ups, handles) and the API caller (`gemini-3-pro-image`, paid key) |
| `gen_scene.py` | Second-round prompts: the base scene, every door/window type as an edit of it, colour × glass variants, new close-ups, and a job for every other combination the picker offers |
| `gen_nk_web.py` | Runs those prompts through the Gemini web app in Orca's built-in browser (since 10/12; Edge on CDP 9333 before), in the Orca profile "Gemini renders (Edge accounts)", which holds the Google accounts copied from Edge's `~/.argon-web-profile`. Orca must be running. At an account's daily image cap it moves on to the next Google account signed in to that profile, and stops when every one is capped. With `--account N` it stays on one account (for a test) |
| `finish_nk.py` | Close-ups: 600 px square, HTP DOOR badge, "Ảnh minh họa", into `public/tu-chon-nhom-kinh/` |
| `finish_scene.py` | Scenes: 16:10 crop at a fixed line, badge, "Ảnh mô phỏng", 1200 + 720 px into `.../canh/`, square type tiles into `.../kieu/`, writes `lib/nhom-kinh-anh.ts` |
| `embed_prompts.py` | Writes each file's prompt into the JPEG (`impeccable embed-prompt`) from `origins*.json` |
| `bbox.py` | Finds the door or window in a render, for the tile crop |
| `sheet.py` | Review helper: contact sheet of raws (to see a run's Gemini tab: `orca tab list`, then `orca screenshot --page <id>`) |
| `gen-raw/` | Raw PNGs, not in git (about 90 MB; the base scene is kept in `htp/ai-images/2026-12-03-nhom-kinh/`), and `prompts.json`, which is in git |

## Rerun

```bash
cd htp/ads/nhom-kinh-render
python gen_nk_web.py                         # Orca open; every job missing from gen-raw/, or name the ones to (re)do
python sheet.py review.jpg 4 400 <names...>  # look at them before they go on the site
python finish_nk.py && python finish_scene.py
python embed_prompts.py
```

Every edit starts from a file in `gen-raw/`: the scene types from `canh-nen.png` (which is
`di-quay-4.xam-ghi.trong`), a type's colours from `<type>.xam-ghi.trong.png` (`inox` for the frameless doors), its
glass looks from `<type>.<colour>.trong.png`, close-ups from `base-kinh.png` / `base-mau.png`. A fresh checkout
needs `canh-nen.png` copied back from `htp/ai-images/2026-12-03-nhom-kinh/` first.

## Filling the whole grid

The picker has 1,140 combinations: 18 aluminium types × 5 colours × 12 glass looks, plus the 2 frameless doors ×
3 finishes × 10 glass looks. `gen_scene.py` holds a job for each, in the order a visitor meets them: the default
door's other glass looks, every type in every colour with clear glass, then every type's glass looks, the commonest
glass first. A combination without a render shows the drawing.

**Done 12/12:** all 1,140 scene renders are reviewed, published (`finish_scene.py`: 1,140 renders, 20 tiles, 2,280 files in `public/tu-chon-nhom-kinh/canh/`), and prompt-embedded (`embed_prompts.py`: 0 failed). The 112 unreviewed raws from 09/12–10/12 were checked on 12/12; 4 `kinh-truot` rejects moved to `gen-raw/rejected-2026-12-12/` and regenerated on `/u/3` (`hungthanhphat6688@gmail.com`, Gemini Pro). The hourly task "HTP nhom kinh renders" was deleted on 10/12. A Windows task, "HTP nhom kinh renders", ran `gen_nk_web.py` every hour (from 04/12 16:00; it ran nightly at 03:00
before that). It works in its own background tab in Orca (closed at the end; a run while Orca is closed exits at
once) and inserts the prompts rather than pasting them, so it leaves the clipboard and any open chat alone. It only writes raws to `gen-raw/` (log: `gen-raw/run.log`); nothing reaches the
site until they are looked at with `sheet.py` and finished with `finish_scene.py` and `embed_prompts.py`.
`finish_scene.py` publishes every raw at the top of `gen-raw/`, so pause the task while finishing and move rejects
into `gen-raw/rejected-<date>/`, where the next run makes them again. What fails (07/12: 13 of 681): the room behind
the glass changes (a bench, a staircase, a painting), a person shows through frosted glass, a fixed wall gets a
handle, a pattern lands on the wrong panes, or the frame colour drifts. A run with
every account capped stops within a couple of minutes. Stop it with `schtasks /Delete /TN "HTP nhom kinh renders" /F`,
and do so once the grid is done.

An account makes about 15 images before Gemini caps it ("Đã đạt đến hạn mức. Đặt lại vào HH:MM"). On 04/12 the free
accounts' caps reset 1.5 to 5 hours later, which is why the task runs hourly rather than once a night. To get more in one run, sign extra Google accounts
(free ones work) in to the Orca profile: `orca tab create --url https://gemini.google.com --profile
0438d2d2-bc37-4644-a142-d97ddf300f6a --focus`, then the avatar at the top right > add another account. A run uses them
in order, `/u/3` (`hungthanhphat6688@gmail.com`, Gemini Pro since 12/12) first, then `/u/1` (`mth9703`, free).
When one is capped the run moves to the next; when all are, it stops and prints the reset time. `prompts.json`
records "subscription" or "free account" for each image. Five are signed in since 04/12 (`/u/0` to `/u/4`).
Since 07/12 Google restricts `/u/0` (hitsu9703) and `/u/2` (mth914b) from Gemini: their pages land on
myaccount.google.com/.../restrictions/, and a run skips any account that does (`restricted()` in `tools/gemini_web.py`).
`/u/4` answers "Sorry, I can't edit images for you yet", so a run treats it like a capped account and moves on.

The scripts look for the button names of Gemini's Vietnamese interface, and a free account set to English shows
"Upload & tools" where they expect "Nội dung tải lên và công cụ". So every account is opened with `?hl=vi`.

`python gen_nk_web.py --account N` stays on `/u/N` and stops at its cap (`--minutes M`: no new image after M
minutes); use it to test one account. Only one run goes at a time: a run takes `gen-raw/.run.lock`, and a second one
exits at once. On 04/12 one worker per account ran side by side, and the programs driving the same Edge kept each
other's upload menu from opening; every account failed within minutes. After 5 failures in a row on one account, a
run moves to the next account (an `--account` run stops). Each image is claimed in `gen-raw/.claims/` before it starts (a claim left by
a run that died is taken over after 15 minutes), and `prompts.json` is written under a lock.

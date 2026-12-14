# HTP Video Pipeline & Built Reels Index

Central map for HTP Door's short-form vertical video workflow (9:16 Reels, Stories, TikTok, YouTube Shorts, Zalo Video).

## Where Everything Lives

| Thing | Location | Notes |
|---|---|---|
| **Editor skill & workflow** | [`.claude/skills/htp-editor/SKILL.md`](../../.claude/skills/htp-editor/SKILL.md) | Master runbook (pre-edit cleanup gate, 7 editing approaches, Dot-first + Astra critic gate, §4b proof-first strategy, photo fixing, TRƯỚC/SAU) |
| **Hughie's style & preferences** | [`editor-style.json`](editor-style.json) | Pace, music default, dated style notes |
| **Pre-edit cleanup & shot lock** | [`cleanup.py`](cleanup.py) | `prepare` / `receive` / `select` -> `_editor/selected.json` (SHA-256 locked). Supports Nano Banana / `--nano` (`tools/gemini_img.py`) for stills and Google Flow (`flow-omni`, `flow-agent`, `flow-veo`) for clips, preserving camera audio and rejecting aspect/duration drift |
| **Video strategy & editing approaches** | [`../research/video-strategist-2026-12-13/`](../research/video-strategist-2026-12-13/) | `SKILL.md` (F1–F8 formats & hooks), `research-notes.md` (sources), `examples.md` (40 viral examples `#1`–`#40`), and **`editing-methods.md`** (7 approaches: `take`, `match`, `radio`, `sequence`, `hooks`, `animatic`, `pitch` + pre-edit cleanup routing). Hughie's overrides in `htp-editor/SKILL.md` win |
| **Copy & legal rules** | [`../copy-rubric.md`](../copy-rubric.md) | Anti-slop gate, banned superlatives (Thông tư 12/2026), consent (§8), hotlines (`0974 387 181` & `0963 021 639`), copywriter research in [`../research/copywriter-2026-12-13/`](../research/copywriter-2026-12-13/) |
| **Dot driver (primary film + critic engine)** | [`../../tools/dot_orca.py`](../../tools/dot_orca.py) · [`../../tools/tests_dot_orca.py`](../../tools/tests_dot_orca.py) | Drives ChatGPT Dot (GPT-6.3 Astra on `Shebbu`) via Orca browser: `create` (`--mode cleanup|plan|directions|build`, `--approach auto|take|match|radio|sequence|hooks|animatic|pitch`) & `review` (`--channel zalo|facebook+zalo`, `--opening`, writes `.mp4.review.json` tied to SHA-256, `>= 7.5/10 PASS`) |
| **Local video/photo engine** | [`editor.py`](editor.py) · [`motion-template.html`](motion-template.html) · [`tests_editor.py`](tests_editor.py) | Contact sheets, photo edit/blur, TRƯỚC/SAU, local `huashu-motion` (`om`) + Shotcut fallback; enforces `_editor/selected.json` and preserves real camera audio (`camera_mix`) on `operation` takes |
| **Review handoff, status & results** | [`reels.py`](reels.py) · [`tests_reels.py`](tests_reels.py) | `status` (live export vs queue/posted), `handoff` (exact `media:`/`story:`, `reel-sha256:`, `reel-opening:` verified by `check_post.py` & `publish.py`), `record` & `results` (observed hold/watch/messages per channel) |
| **Capture reminder (field proof)** | [`../../product/htp-crm/views.py`](../../product/htp-crm/views.py) · [`../../product/htp-crm/app.py`](../../product/htp-crm/app.py) | On-site photo/video capture reminder shown on CRM install cards/screens and the morning crew Zalo message |
| **Licensed music library** | [`music/`](music/) (`LICENSE.txt`) | `mixkit-cat-walk.mp3`, `mixkit-hip-hop-02.mp3`, `mixkit-house-02.mp3`, `mixkit-sleepy-cat.mp3` |
| **Veo b-roll & Flow notes** | [`veo-prompts.md`](veo-prompts.md) | Mood b-roll prompts for Google Flow (never as job proof) + link to `cleanup.py` for real-clip object removal |
| **Official HTP logos** | [`../brand/`](../brand/) | `logo-htp-door.png` (light) · `logo-htp-door-gold.png` / `-white.png` / `-ink.png` (dark/transparent). `logo-tron.png` is banished |
| **Per-job outputs** | `../cong-trinh/projects/<job>/_editor/` | Edited photos, `cleanup/` & `selected.json`, `edit-plan.md`, TRƯỚC/SAU images, directions, huashu-motion projects (`<name>-motion/out/*.mp4` + `.mp4.review.json`), and `materials.md` stay beside their source job |

## Live Delivery Status & Historical Reels Index

Run `python htp/video/reels.py status` for live ground truth derived from `queue/`, `posted/`, and each MP4's `.mp4.review.json` SHA-256. The table below preserves historical Dot/Astra review scores from prior sessions (exports built before the `.mp4.review.json` gate need a fresh `dot_orca.py review --job <job> --channel ...` before `reels.py handoff` / `check_post.py` will pass them).

### Unposted / Ready for Re-Gate & Draft

| Project | Category | MP4 Path (under `htp/cong-trinh/projects/`) | Historical Dot/Astra Score(s) | AI Material | Notes |
|---|---|---|---|---|---|
| `p107-cua-cuon-uc-7m10-an-khanh` | Cửa cuốn Úc 7,10m × 3,8m (An Khánh) | `p107-cua-cuon-uc-7m10-an-khanh/_editor/cuon-thep-710-an-khanh-motion/out/cuon-thep-710-an-khanh-motion-v1.mp4` | **8.1/10 PASS** (session log) | None | Needs `.mp4.review.json` + Page Keeper post draft |
| `p73-vach-kinh-bao-viet-ninh-kieu` | Vách kính văn phòng (Ninh Kiều) | `p73-vach-kinh-bao-viet-ninh-kieu/_editor/vach-kinh-ninh-kieu-1312-motion/out/vach-kinh-ninh-kieu-1312-motion-v1.mp4` | **8.1/10 PASS** (session log) | None | Needs `.mp4.review.json` + Page Keeper post draft |
| `p79-6-cua-cuon-dai-loan-o-mon` | 6 cửa cuốn Đài Loan (Ô Môn) | `p79-6-cua-cuon-dai-loan-o-mon/_editor/sau-nhip-cua-o-mon-1312-motion/out/sau-nhip-cua-o-mon-1312-motion-v1.mp4` | **8.0/10 PASS** (session log) | None | Needs `.mp4.review.json` + Page Keeper draft (alt: `tung-nan-cua-o-mon-1312-motion-v1.mp4`) |
| `p72-cua-cuon-duc-ngang-7m33` | Cửa cuốn Đức KV 432R, 7,33m × 4m | `p72-cua-cuon-duc-ngang-7m33/_editor/lap-cua-toi-toi-p72-motion/out/lap-cua-toi-toi-p72-motion-v2.mp4` (and `v1.mp4`) | **v2: 7.7/10 PASS** · **v1: 7.8/10 PASS** (session log) | None | Both versions kept on disk; run fresh `dot_orca.py review` on chosen export before drafting |
| `nk10-369-nguyen-van-cu-thang-kinh` | Cầu thang kính (Ninh Kiều) | `nk10-369-nguyen-van-cu-thang-kinh/_editor/nhip-bac-thang-nk10-131226-motion/out/nhip-bac-thang-nk10-131226-motion-v1.mp4` | Not formally gated yet | None | Needs Dot review + Page Keeper draft (alt: `ninh-kieu-nhin-tu-tren-xuong-motion-v2.mp4`) |

### Already Posted / Archived Job Reels

| Project | MP4 Path (under `htp/cong-trinh/projects/`) | Status |
|---|---|---|
| `p92-cua-keo-mang-cong` | `p92-cua-keo-mang-cong/04-reel.mp4` (byte-identical to `_editor/mang-cong-om-goc-p92-motion/out/mang-cong-om-goc-p92-motion-v1.mp4`, **9.0/10 PASS**) | Posted [`../content-machine/posted/2026-12-13-2026-12-13-p92-cua-keo-mang-cong.md`](../content-machine/posted/2026-12-13-2026-12-13-p92-cua-keo-mang-cong.md) (`facebook.com/29843272618618895`, Zalo handoff) |
| `p71-cua-keo-o-mon` | `p71-cua-keo-o-mon/03-reel.mp4` (classical v3 posted 12/12); `_editor/HTP-OMon-1165m-Dot.mp4` (Dot cut); `_editor/classical-reel-2026-12-12/` (treatment, credits, worker-removed stills) | Posted [`../content-machine/posted/2026-12-12-2026-12-11-p71-cua-keo-o-mon.md`](../content-machine/posted/2026-12-12-2026-12-11-p71-cua-keo-o-mon.md) |
| `p70-cua-cuon-uc-truong-long` | `p70-cua-cuon-uc-truong-long/truoc-sau-nhac.mp4` (Zalo handoff); `_editor/reel-motion/out/reel-motion-v2.mp4` (+ `directions/` A/B/C, `a-cuon/`) | Posted [`../content-machine/posted/2026-12-10-2026-12-10-p70-cua-cuon-uc-truong-long.md`](../content-machine/posted/2026-12-10-2026-12-10-p70-cua-cuon-uc-truong-long.md) |
| `p68-toa-nha-m-mai-vom` | `p68-toa-nha-m-mai-vom/_editor/reel-p68-mai-vom.mp4` (early Shotcut kit) | Early test build |

*(Ad creatives built earlier from Veo/Flow live under [`../ads/creatives/`](../ads/creatives/) and are tracked in [`../SYSTEM-MAP.md`](../SYSTEM-MAP.md) `ads/` row.)*

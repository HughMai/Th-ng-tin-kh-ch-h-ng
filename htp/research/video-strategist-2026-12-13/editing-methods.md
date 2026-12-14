# Video Editing Approaches & Pre-Edit Cleanup — HTP Door

> **Companion to** `SKILL.md` (formats F1–F8), `examples.md` (#1–#40), and `.claude/skills/htp-editor/SKILL.md`.
> **Wired into:** `tools/dot_orca.py` (`--mode cleanup|plan|directions|build`, `--approach auto|take|match|radio|sequence|hooks|animatic|pitch`), `htp/video/cleanup.py`, `htp/video/editor.py`, and `htp/video/reels.py`.
> **Rule:** Hughie's rules in `.claude/skills/htp-editor/SKILL.md` ("The rules over everything") and `htp/copy-rubric.md` always win on any conflict.

---

## Why "3 Directions + 3 Keyframes" Is Not the Default

Proposing 3 full directions with 3 rendered keyframe PNGs (`pitch`) works for a flagship or bespoke ad, or when a job only has plain still photos and needs a fresh motion concept. Running it on every job wastes 20–30 minutes designing visual gimmicks around footage that already proves the sale, and encourages over-designed templates when a real 6-second continuous door take or tight match cut would convert better.

Instead, **match the editing method to the footage and goal**. Run cleanup first, then pick **one** of the 7 approaches below (or let `--approach auto` choose and state why in `_editor/edit-plan.md`).

---

## Stage 0 — Pre-Edit Cleanup (Required Before Planning or Building)

All door shots must be free of installers and site clutter (ladders, buckets, tools, plastic sheeting, debris) before any edit plan or render. Blurring and cropping do **not** count as removal. Installers may appear only in an optional closing `crew` shot (with site clutter around the door still cleared).

**Tool routing (via `htp/video/cleanup.py`):**

| Media | Tool | When to use | Hard rules |
|---|---|---|---|
| **Already clean photo / clip** | `local` (`cleanup.py prepare` with no `--remove`) | Shot already has clear door and clean site | Prefer naturally clean real shots first (capture reminder is live in CRM & morning crew msg). |
| **Still photo needing removal** | `flow-nano-banana` (Google Flow, Nano Banana 3 / Pro) or `gemini` (`--nano` via `tools/gemini_img.py`) | Remove ladders, buckets, tools, debris, installers standing in front of door | Run `editor.py edit` first (upright, privacy blur, EXIF stripped, **full uncropped frame** for pairs). Pass `--fixed`. Compare cleaned result side by side against original. Reject if door slats, track, glass, rust/before-state, or framing changed. |
| **Video clip needing removal** | `flow-omni` (Google Flow Gemini Omni Flash), `flow-agent` (Flow Agent), or `flow-veo` (Flow video edit) | Remove clutter or a person from a real phone clip | Pass the **original** clip (never an already-edited copy). `cleanup.py receive` rejects aspect-ratio drift (>1%) and duration drift (>0.05 s), and **remuxes the original camera soundtrack** (`-map 0:v:0 -map 1:a:0?`) so Flow never replaces or alters real door sound. Play the full clip through; reject flicker, warped slats, or invented motion — fall back to another clean real shot if removal degrades proof. |

Every accepted shot is locked into `<job>/_editor/selected.json` with SHA-256 hashes of `original`, `input`, and `result`. Both `editor.py` and `dot_orca.py` refuse to plan or build if `selected.json` is missing or any file changed after inspection.

---

## The 7 Editing Approaches (`--approach`)

### Decision Table (`--approach auto`)

| Footage & Goal | Default Approach | Preview in `--mode plan` | Typical Runtime | Best Formats (`SKILL.md`) |
|---|---|---|---|---|
| Clean unbroken video of the door opening/closing with clear real sound | **`take`** | Timecoded beat sheet + opening/mid/close stills (`_editor/edit-plan.md`) | 8–18 s | F2, F1+F2 |
| Matching full-frame before + after pair (same spot/angle) | **`match`** | Aligned jamb/lintel/track cut preview or side-by-side contact frame | 10–15 s | F1, F1+F2 |
| Approved spoken voiceover, customer Q&A, tip, or comment reply | **`radio`** | Timecoded paper edit (script lines → exact proof shots) before visuals | 15–35 s | F3, F4, F7, F8 |
| 3–6 varied clean shots (detail, hardware, wide facade, optional clip) with no hero take | **`sequence`** | Rough-cut shot order with match-on-action/form transitions | 11–18 s | F5, F6, F1+F2 |
| Paid ad, hero job, or testing why 3-second hold is weak (check `reels.py results`) | **`hooks`** | 2 distinct 2–3 s opening variants sharing 1 locked body + CTA | 12–20 s | Any (ads / high-reach) |
| Complex graphic explainer, 3D mechanism, or multi-scene ad with tight timing/text | **`animatic`** | Low-cost moving storyboard / block-out + scratch audio timing test | 12–25 s | F2 mechanism, F3, ads |
| Flagship job, stale visual look, or Hughie explicitly asks for fresh creative options | **`pitch`** | 3 genuinely different directions (`A` fit, `B` bolder, `C` unexpected; 1 in 3D) + 1 keyframe PNG each | 11–15 s | Any flagship / custom |

---

### 1. `take` — Single-Take Real-Sound Anchor (Observational / Cinema-Vérité Cut)

- **Origin in editing craft:** Documentary / commercial "hero take" editing — build the cut around one unbroken, honest piece of motion rather than chopping it into a montage.
- **When to use:** You have a steady vertical clip of the door running smoothly from start to finish with clean camera audio (roller shutter rolling up/down, sliding gate gliding on track, slide-and-swing panels folding).
- **How it works:**
  1. Never speed up, reverse-loop, or sweeten the operation take. `editor.py` enforces full take from `start=0` with `"sound": "original"`.
  2. Open on motion in frame 1 (or 1 s of closed door + sharp hook question), then let the unbroken take run at 1× speed with **music muted/dropped completely** during the operation shot (`camera_mix()` replaces music cleanly at exact shot boundaries).
  3. Follow with 1–2 quick proof details (lock, track, wide scale) + CTA end card.
- **Why it beats 3 keyframes:** Real speed + real sound is the strongest anti-AI proof signal available to a local Cần Thơ installer.

---

### 2. `match` — Structural Match-Cut (Before/After Geometry Lock)

- **Origin in editing craft:** Graphic & spatial match cutting — aligning identical architectural anchors across two shots so the eye tracks the transformation effortlessly.
- **When to use:** A real `before` and `after` pair taken from the same side/spot (or a real door opening that reveals the finished space).
- **How it works:**
  1. Keep **both frames whole** (never crop before/after pairs — Hughie's 10/12 rule).
  2. Anchor the transition on the shared physical geometry: door jamb, lintel (`đà`), hanging track (`máng`), or floor line. Time the reveal on a crisp sweep or a real physical trigger (hand pulling, shutter rolling) right on a musical beat.
  3. Preview the aligned before/after frames in `_editor/edit-plan.md` to confirm the viewer recognizes the exact same building in <1 second.
  4. Follow with 2–3 proof close-ups (slats, motor, lock) + optional closing crew shot + end card.
- **Why it beats 3 keyframes:** The transformation *is* the visual concept; heavy motion-graphics framing only distracts from the proof.

---

### 3. `radio` — Paper Edit / Radio Cut (Voice-First Assembly)

- **Origin in editing craft:** Documentary and commercial post-production standard — lock the spoken track (paper edit → radio cut) before cutting a single frame of picture. If the audio alone holds attention with your eyes closed, the video will never drag.
- **When to use:** Hughie's own voiceover, installer explanation, safety/care tip (`F3`), common faulty-install breakdown (`F4`), comment Q&A (`F7`), or multi-day diary (`F8`).
- **How it works:**
  1. **Paper edit:** Write or trim the approved Vietnamese script (plain southern installer voice, `em`/`anh chị`/`nhà mình`, zero filler/greetings, rubric-checked & humanized) into timed lines in `_editor/edit-plan.md`.
  2. **Radio cut:** Assemble the voice track + light ducked music bed first. Check rhythm and total runtime (typically 15–35 s).
  3. **Picture over audio:** Lay each proof shot (detail, before, after, real clip) directly onto the spoken line it proves. Drop music entirely whenever a real door-operation sound clip plays.
  4. Burn clean 2-line captions in the safe middle zone synced to the voice.
- **Why it beats 3 keyframes:** Talking/explainer videos fail from bloated scripts and mismatched visuals, not from lack of poster art.

---

### 4. `sequence` — Proof Sequence / Rough-Cut Assembly (Detail → Mechanism → Scale)

- **Origin in editing craft:** Classic montage / 5-shot documentary sequence (hands/detail → mechanism/action → wide context → alternative angle → payoff), cutting on matching movement or visual shape.
- **When to use:** Standard finished-job dumps with 3–6 clean photos/clips (hardware close-up, track/slats, wide facade, optional short clip) where there is no single hero operation take and no identical-angle before/after pair.
- **How it works:**
  1. Select 4–6 inspected shots from `selected.json` with zero repetition (each shot adds new information: material thickness → track/rollers → lock/motor → full frontage scale → optional crew close).
  2. Open on the highest-energy visual (frame 1 motion: a tight hardware/slat push, curved rail reveal, or moving clip) with product + place + honest number by 3 s.
  3. Sequence cuts on visual continuity (left-to-right track flow, close-to-wide scale pull, matching line direction) snapped to the music's beat (`~1.5 s` per still, ~11–15 s total).
- **Why it beats 3 keyframes:** Fast, disciplined, repeatable for twice-weekly Page Keeper jobs without turning every job into a mini-agency pitch.

---

### 5. `hooks` — Modular Hook-Variant Testing (Same Body, 2 Openings)

- **Origin in editing craft:** Direct-response performance creative (Meta/TikTok modular editing: `Hook [0–3 s] + Body [3–12 s] + CTA [last 2.5 s]`). Meta and TikTok data consistently show the first 2–3 seconds drive the majority of retention and cost-per-lead variance.
- **When to use:** Paid Meta/TikTok ads, high-value jobs (large roller shutters, curved-rail gates, big nhôm kính fronts), or when `python htp/video/reels.py results` shows weak 3-second hold on recent reels.
- **How it works:**
  1. Lock **one** proven body + audio bed + CTA end card first.
  2. Build **two genuinely different 2–3 s opening variants** (different hook types — e.g., real-sound close-up vs. honest dimension/problem line vs. before-to-after snap; never two rewordings of the same opener).
  3. Preview both 2–3 s hooks (or their opening stills + timing) in `--mode plan`, pick the winner, and render **only the chosen full cut** (or render both explicitly when running an A/B ad test).
  4. Log the actual opening shot in `dot_orca.py review --opening "<short description>"` so `reels.py results` tracks which opening type holds viewers and generates Zalo messages.
- **Why it beats 3 keyframes:** Focuses creative energy on the 3 seconds that actually determine thumb-stop rate, instead of redesigning the entire 15-second film three times.

---

### 6. `animatic` — Moving Storyboard / Block-Out Before Polish

- **Origin in editing craft:** Animation, motion-design, and commercial agencies (boardomatic / animatic) — prove pacing, camera cadence, and text legibility with rough blocks + scratch audio before spending time on shaders, 3D models, or polish.
- **When to use:** Custom motion graphics, Three.js 3D mechanism explainers (e.g., curved hanging rail `máng cong`, slide-and-swing kinematics), multi-scene Veo mood-b-roll hybrids, or text-heavy tips where timing and safe-zone readability are risky.
- **How it works:**
  1. Build a fast timing block-out in `_editor/edit-plan.md` (and a lightweight draft HTML/motion timing check with placeholder cards/frames + scratch audio).
  2. Verify at 1× speed: Can a muted viewer read every 2-line caption effortlessly inside the safe zone? Does the payoff land before boredom hits?
  3. Only after timing and legibility pass, invest in final typography, 3D geometry, Veo mood inserts, and high-res render.
- **Why it beats 3 keyframes:** Static keyframes hide pacing bugs and unreadable text speeds; a quick animatic catches them before polish.

---

### 7. `pitch` — 3 Creative Directions + 1 Keyframe PNG Each

- **Origin in editing craft:** Agency creative treatment / huashu-motion `director.md` §4–6 (`A` fit, `B` amplify, `C` unexpected; exactly 1 in 3D).
- **When to use:** Flagship showcase jobs, brand-level campaigns, thin still-only jobs that need a standout visual metaphor, or whenever Hughie explicitly asks for fresh creative directions (`--mode directions` or `--mode plan --approach pitch`).
- **How it works:**
  1. Propose 3 genuinely different visual/structural languages (not 3 colour swaps): `A` fits the job cleanly, `B` pushes a bolder device/pace, `C` brings an unexpected angle/material (e.g., 3D rail schematic or Veo mood opener + real proof). Exactly one uses 3D.
  2. Render 1 real keyframe PNG per direction under `<job>/_editor/directions/`.
  3. Hughie picks or mixes; then `--mode build --direction "<chosen>"`.
- **When NOT to use:** Routine twice-weekly job reels with solid footage — use `take`, `match`, `sequence`, or `radio` instead.

---

## Feedback Loop: Letting Real Results Pick the Next Approach

Every exported reel is tied to its exact SHA-256 hash, opening label, destination (`zalo` or `facebook+zalo`), and critic score via `htp/video/reels.py`:
1. Before choosing an approach for a new job, check `python htp/video/reels.py results --channel facebook` (and `zalo`).
2. Look at the last 4 posted reels' `opening`, `hold3_pct`, `avg_watch_pct`, and `messages`.
3. Double down on approaches and opening shots that drove real Zalo messages and strong 3-second hold; use `hooks` when 3-second hold lags.

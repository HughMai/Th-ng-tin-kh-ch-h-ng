---
name: content-machine
description: HTP content machine — turns raw photo/video dumps into a queue of ready-to-post Vietnamese social content (Facebook Page, Zalo, TikTok) for Hưng Thành Phát. Ingest dedupes and inventories media; drafting classifies it visually and fills the proven social-pack templates; everything lands in a draft queue Hughie approves before anything goes public. Trigger on "/content-machine", "content machine", "ingest the dump", "I dumped media", "make posts from these", "draft posts".
bike-method-phase: 1
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.
  The Three Ms of AI™ is a trademark of Nate Herk.
---

# /content-machine — media dump → post queue (HTP)

Pipeline: `htp/content-machine/` — `inbox/` (dump) → `ingest` → `library/` + `manifest.json`
→ `draft` → `queue/*.md` → Hughie approves → `publish` → file moves to `posted/`.

**Autonomy: L1 — approval is the gate, and it is human.** Never draft-and-send in one
motion, never schedule, never publish anything Hughie hasn't read. Customer-facing content
in the family's name requires his eyes first (CLAUDE.md voice rule). What `publish` removes
is the *paste-into-two-apps* drudgery **after** the yes — not the yes itself. `publish.py`
enforces this in code: it refuses any draft not marked APPROVED.

## Commands

### `ingest`
Run `python htp/content-machine/ingest.py`. Report its two summary lines. If inbox had
non-media files, list them briefly. Duplicates land in `inbox/_duplicates/` — never deleted.

### `draft [n]` (default 3 posts)
1. **Classify what's needed:** pick untagged media from `manifest.json` (prefer clusters
   added the same day — likely the same công trình). View photos with Read; for videos,
   extract frames first: `ffmpeg -ss 2 -i <file> -frames:v 1 -q:v 3 <library/_thumbs/id.jpg>`.
   Write `category` + one-line `note` (what's visible, quality) back to the manifest.
   Categories: `cua-cuon` | `cua-keo` | `nhom-kinh` | `motor-phukien` | `truoc-sau` |
   `xuong-thi-cong` | `review` | `doi-thu-xau` (unusable: blurry, other brands, screenshots
   of chats — never post these).
2. **Group into posts:** one post = one story. Installs want 3–5 shots of the SAME job
   (toàn cảnh đóng, mở, cận lá cửa, motor). Before/after wants the pair. Vertical video
   ≥ 15s → TikTok candidate.
3. **Write captions** — read `htp/copy-rubric.md` FIRST, every time, before writing a word.
   It is the anti-slop gate and it fails closed.

   **The facts gate blocks this step.** You need ≥3 concrete facts about the specific job,
   at least one from the customer's side. Photos are not facts — they show what a door
   looks like, not what happened. **If the facts aren't in the manifest note or supplied by
   Hughie, stop and ask for them. Do not write from photos alone, do not pad with
   adjectives, do not invent a customer story.** A blocked draft is the correct outcome;
   a fluent empty one is not.

   With facts in hand: use the 8 templates in `htp/social-pack.md` (rotate: công trình →
   trước/sau → review → giáo dục mùa mưa → lưu điện → nhôm kính → đại lý → chuyện nghề).
   Nhôm kính is revenue #1 — don't let cửa cuốn crowd it out. Hooks follow
   `references/hormozi/playbook-hooks.md` (call out the WHO or the pain in line 1);
   overall content is proof-first per Proof Checklist — real installs, real reviews,
   give-give-give-ask ($100M Leads, Free Content).

   Then grade your own draft against the rubric's table before it enters `queue/`: could a
   competitor post this unchanged? how many facts? banned phrases? which HTP-only lane?
   Put the grade in the queue file. Filling a template correctly is not passing —
   the 2026-08-07 Ô Môn post obeyed every formatting rule in `social-pack.md` and was
   still slop.
4. **Write one file per post** to `queue/` (format below) and update each media row's
   `used_in` with the queue filename.

### `review`
Walk the queue with Hughie newest-first. On his OK: change the title line to
`# APPROVED — ...` (that string is what `publish` checks for). On rejection: revise or
delete, and free the media (`used_in`).

### `publish <queue-file>`
Run `python htp/content-machine/publish.py queue/<file>.md`. Add `--dry-run` to preview
without posting. It posts the `## Facebook Page` caption + media to the Page via the Graph
API, stages the Zalo half, and moves the draft to `posted/` with the FB permalink appended.
It refuses a draft that fails `check_post.py` (run that yourself before Hughie reads a draft:
sourced facts, phone 0974 387 181, no prices or house numbers, rubric §2 phrases, a §3 lane,
sentence length; `tests_check_post.py` is its test and holds a full example post).

A post with a `## Website` section and a `project:` line also goes to its job page on
hungthanhphat.vn via `python htp/cong-trinh/publish_web.py <file>`; the `## Google` section
is posted by hand or by the Page keeper bot in Orca's browser (`agents/page-keeper/README.md`,
which runs this whole loop twice a week).

**Zalo is a handoff, not a post — this is a platform limit, not a gap to fix later.** Zalo
exposes no timeline/story write API: not the official OA API, and not zca-js (all 139 of its
methods were checked — `getListBoard`/`getFriendBoardList` read feeds, `createNote` is a
group note, nothing writes Nhật ký). So `publish` copies the Zalo caption to the clipboard,
drops the exact media into `zalo-ready/<slug>/` as `01.jpg, 02.jpg…`, and opens that folder.
Mom posts the story in ~20 seconds: select all → drag → paste. Don't "improve" this into
fake automation.

**Every push to live also sends the Zalo kit to the "Khách Hàng qua web" group** (Hughie's
rule, 10/12/2026): the Zalo caption, the photos in post order, and the `story:` video.
Hughie saves them from the group on his phone and posts Nhật ký himself. `publish.py`
does it through the group bot's `/send` (`send_zalo_group`); when a post goes live by any
other route (browser, by hand), call `send_zalo_group(caption, media)` yourself. With
several files the bot posts the caption first, then the files, so don't resend the caption
after a partial failure.

Automated: the Facebook Page (`publish.py`), the website job page (`publish_web.py`) and,
through Orca's browser, the Google post. Zalo stays the handoff above (zca-js 2.4.0 rechecked
10/12/2026: still no Nhật ký write). An OA broadcast **could** be (official API, real
endpoint) but the OA has ~0 followers and isn't OAuth-connected — revisit if that changes.

### `status`
One glance: inbox count, library totals by category, untagged count, queue depth,
days since last file in `posted/` (cadence floor is 1 post/week — flag if breached).

## Queue file format (`queue/<template>-<slug>.md`)

```markdown
# DRAFT — tuần 1 công trình — cửa cuốn Bình Thủy
media: m0012 m0013 m0017   (đóng, mở, cận motor)
post-when: tối T5–T7, 19h–21h
(a job from htp/cong-trinh instead: `project: <folder>`, `crm: <order id>`, `media: <file names in that folder>`)

## Facts
- [CRM #167] <what was made, size, colour>   ← every line has its source in [ ]
- [khách · Hughie kể, 10/12] <what was wrong before they called>   ← one from the khách's side

## Facebook Page
<caption đầy đủ — template + chi tiết thật từ ảnh>

## Zalo (story ba mẹ)
<same caption, trimmed if needed — this is what `publish` puts on the clipboard>

## TikTok (only if the post has video)
hook overlay: <dòng chữ 5–8 từ đè lên giây đầu>
caption: <1–2 câu + hashtags>

## Google (optional: Business Profile post, no phone, no shop address, link to the job page)

## Website (optional: the job page; first line `title: ...`, then paragraphs)
```

## Hard rules (from copy-rubric + decisions/log.md — locked)

- **`htp/copy-rubric.md` (§0–§12) gates every caption.** Read it every run; backing research & 40 examples live in `htp/research/copywriter-2026-12-13/` (rubric wins where they differ). No facts → no draft. Zero banned phrases, engagement bait (`cmt`, `ib giá`, `like nếu`, `share để`), or superlatives (`nhất`, `số 1`, `hàng đầu`, `duy nhất` — Thông tư 12/2026/TT-BVHTTDL). Sett style is retired (13/12/2026). If a competitor could post it unchanged, it does not ship.
- **Vietnamese only**, plain local installer voice ("bên em", "anh/chị") — succinct, crisp, punchy (Hughie 10/12). Lead with the job or result.
- **No specific prices in public posts or comment replies.** Giá theo kích thước → nhắn Zalo.
- **All real HTP installs (khách lẻ & đại lý) are eligible** (Hughie 12/12/2026). Never publish dealer names, house/hẻm numbers, or personal phones. A customer's name, face, chat or review goes in only after their yes on Zalo (`copy-rubric.md` §8).
- **Hotlines:** when phone numbers appear in FB/Zalo posts, include both `0974 387 181` and `0963 021 639` (Google posts stay phone-free and use Call now). Footer/address/hashtags are optional per Hughie's 10/12 preference; when used, use `235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn`.
- **Video/Reels:** visual strategy & built-reels index live in `htp/video/README.md`, `.claude/skills/htp-editor/SKILL.md` §4b, and `htp/research/video-strategist-2026-12-13/`. Only write "ảnh chụp tại công trình" / "quay nguyên tiếng" when every shot in the post is real (`copy-rubric.md` §12).
- Media from suppliers/other shops (watermarks, logos): tag `doi-thu-xau`, never queue it.
- No paid ads, no buying likes (ads wait for 20+ Google reviews).

## Weekly rhythm once library is full

`draft 3` fills the queue Monday; Hughie approves in one sitting; posts go out T5–T7
evenings (FB → share về Zalo), TikTok 2–3 clips/week whenever approved. When the queue
runs dry or cadence slips, `status` says so — that's the trigger to draft again.

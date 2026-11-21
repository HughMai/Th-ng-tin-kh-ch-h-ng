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

**Zalo is a handoff, not a post — this is a platform limit, not a gap to fix later.** Zalo
exposes no timeline/story write API: not the official OA API, and not zca-js (all 139 of its
methods were checked — `getListBoard`/`getFriendBoardList` read feeds, `createNote` is a
group note, nothing writes Nhật ký). So `publish` copies the Zalo caption to the clipboard,
drops the exact media into `zalo-ready/<slug>/` as `01.jpg, 02.jpg…`, and opens that folder.
Mom posts the story in ~20 seconds: select all → drag → paste. Don't "improve" this into
fake automation.

Only the Facebook Page is automated. An OA broadcast **could** be (official API, real
endpoint) but the OA has ~0 followers and isn't OAuth-connected — revisit if that changes.

### `status`
One glance: inbox count, library totals by category, untagged count, queue depth,
days since last file in `posted/` (cadence floor is 1 post/week — flag if breached).

## Queue file format (`queue/<template>-<slug>.md`)

```markdown
# DRAFT — tuần 1 công trình — cửa cuốn Bình Thủy
media: m0012 m0013 m0017   (đóng, mở, cận motor)
post-when: tối T5–T7, 19h–21h

## Facebook Page
<caption đầy đủ — template + chi tiết thật từ ảnh>

## Zalo (story ba mẹ)
<same caption, trimmed if needed — this is what `publish` puts on the clipboard>

## TikTok (only if the post has video)
hook overlay: <dòng chữ 5–8 từ đè lên giây đầu>
caption: <1–2 câu + hashtags>
```

## Hard rules (from social-pack + growth plan — locked)

- **`htp/copy-rubric.md` gates every caption.** No facts → no draft. Zero banned phrases.
  At least one HTP-only lane (200% đền · 24h/30-phút · lắp xong mới trả tiền · xưởng thật)
  in every post. If a competitor could post it unchanged, it does not ship.
- **Vietnamese only**, family-shop register ("bên em", "anh/chị") — match the social-pack
  samples, not corporate VN.
- **No specific prices in public posts.** Giá theo kích thước → kéo vào inbox/gọi.
- **No dealer-job photos** (kênh lẻ là của khách lẻ).
- Every FB/Zalo post ends with: 📞 0945 042 345 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ
  · hungthanhphat.vn — hashtags `#cuacuoncantho #nhomkinhcantho #hungthanhphatdoor`.
- Media from suppliers/other shops (watermarks, logos): tag `doi-thu-xau`, never queue it.
- No paid ads, no buying likes (ads wait for 20+ Google reviews).

## Weekly rhythm once library is full

`draft 3` fills the queue Monday; Hughie approves in one sitting; posts go out T5–T7
evenings (FB → share về Zalo), TikTok 2–3 clips/week whenever approved. When the queue
runs dry or cadence slips, `status` says so — that's the trigger to draft again.

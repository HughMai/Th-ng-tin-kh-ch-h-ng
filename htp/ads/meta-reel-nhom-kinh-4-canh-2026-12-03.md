# Meta Reel: cửa 4 cánh, "mở thử rồi mới trả tiền" (03/12/2026)

**Written:** 2026-12-03 · **Owner:** Hughie · **Built by:** Claude Opus 5.5 with the two skill packs Hughie named, both now installed in Enki (§6); shots from Google Flow (Nano Banana 2.1 stills, Veo 3.1 Lite clips)
**Status:** Rendered and captioned, not posted. Queued as a DRAFT in [`../content-machine/queue/2026-12-03-nhom-kinh-4-canh-reel.md`](../content-machine/queue/2026-12-03-nhom-kinh-4-canh-reel.md) (both captions, how to post). Replaces the "một ngày" reel (m0017, [`meta-reel-nhom-kinh-2026-12-03.md`](meta-reel-nhom-kinh-2026-12-03.md)), which Hughie said made no sense.
**Files:** [`creatives/2026-12-03-nhom-kinh-4-canh/n2-nhom-kinh-4-canh-1080x1920.mp4`](creatives/2026-12-03-nhom-kinh-4-canh/n2-nhom-kinh-4-canh-1080x1920.mp4) (15.0 s, 9:16; also `content-machine/library/m0018.mp4`) and its `.srt` · source in [`creatives/2026-12-03-nhom-kinh-4-canh/src/`](creatives/2026-12-03-nhom-kinh-4-canh/src/): `project.json` (the whole edit), `brand.json`, `vo.py` (voice and cue times), `clips/`, `img/`, `prompts/`, `vo/`, `assets/`, `work/` (the reversed clip and the still turned into a clip)
**Review page:** artifact [`YX3ZL6eWFbjab6YGgKzeHw`](https://claude.ai/artifact/YX3ZL6eWFbjab6YGgKzeHw) (private): the reel, both captions with copy buttons, the research line and the checklist. The first reel's page (`YBxt6u3cvwcUN1pu5wpey3`) was made under another sign-in and could not be updated.

## TL;DR

- The first reel was a montage ("Sáng mở tiệm: KÍNH 12 LY", "Trưa nắng: BỚT NÓNG"...) with no story. This one comes out of research: `/ig-viral` read 50 Vietnamese door Shorts across 10 accounts, and the format that beat its own accounts most often was the door opening on camera with its type named on screen (§1).
- Hook: "Mở thử 4 cánh, rồi mới trả tiền". The picture is a four-leaf door opening, and the line is HTP's own pay-after-it-works term (rubric lane #1), which no competitor in the sample said.
- Five beats in 15 s: the door opens, cọc 30%, the 2 ly profile, signing the nghiệm thu, then "Nhắn “4 cánh”, 30 phút có giá" over the door closing back to the first frame, so the replay loops.
- Edited entirely with ffmpeg-skill: one `render.py project.json` (cut, speed, join, 9:16 fit, burned captions, text cards, voice, −14 LUFS, Reels export, check). Reels, Instagram and Facebook checks pass 19 of 20 rows; the one WARN is the missing subtitle track, because the captions are burned into the picture.

## 1. What the research found

`/ig-viral` ranks reels by views over the account's own median, not raw views. Instagram shows no counts without a login, so the corpus was YouTube Shorts read with yt-dlp, which the skill allows. 50 rows: the top 3 and bottom 2 of each account's last 40 Shorts. The full file is `~/.claude/instagram/swipe.md`.

| Finding | Evidence | Confidence |
|---|---|---|
| Door moving on screen, type named, no talking (hook formula #18) | 6 of the top 16 rows, from 4 door accounts; @cdoor.official "Mẫu cửa lùa 4 cánh nhôm kính" did 183× its median | moderate |
| Short wins | door accounts' top Shorts run 16 to 22 s, their bottom ones 55 to 98 s | moderate |
| Job logs, greetings and "một ngày" sit at the bottom | "Bàn giao lắp đặt tại Xã X", "Xin kính chào quý khách"; "Một ngày cải tạo..." did 0.1× | moderate |
| The price question (#16) | 2 rows, 2 accounts | weak |

HTP's Google Ads search terms point the same way: "4 cánh", "cửa đi 2 cánh", "kích thước cửa chính 4 cánh" ([`lp-nhom-kinh-2026-12-03.md`](lp-nhom-kinh-2026-12-03.md)). People are choosing a door type, so the reel names one.

## 2. Script

`/ig-reel` wrote three hooks from three formulas and scored them with `hookscore.py`. The scorer only reads English, so each Vietnamese line was scored through an English gloss as well.

| Hook | Formula | Score (vi / en gloss) |
|---|---|---|
| **Mở thử đủ bốn cánh, rồi mới trả tiền.** | #18 + lane #1 | 30.0 / **81.4 STRONG** |
| Cửa nhôm kính bao nhiêu một mét? | #16 | 27.2 / 40.8 |
| Anh chị sắp làm mặt tiền kính: coi cái này trước khi cọc. | #14 | 24.6 / 42.2 |

The voice says numbers in words and the screen shows digits:

| Starts | Shot | Card (≤ 6 words) | Voice and caption |
|---|---|---|---|
| 0.00 | Veo: the woman opens all four leaves (0.3 to 4.7 s at 1.4×) | MỞ THỬ 4 CÁNH, then RỒI MỚI TRẢ TIỀN | Mở thử 4 cánh rồi mới trả tiền. |
| 3.16 | the same clip: she walks out through the open door | CỌC 30% | Cọc 30% thôi. |
| 5.52 | still: the mitred 2 ly profile corner, slow push-in | NHÔM DÀY 2 LY | Nhôm cửa đi dày tới 2 ly. |
| 8.22 | Veo: she signs the installer's clipboard, they shake hands (1.0 to 5.6 s at 1.19×) | KÝ NGHIỆM THU, then MỚI TRẢ PHẦN CÒN LẠI | Anh chị ký nghiệm thu xong mới trả phần còn lại. |
| 12.10 to 15.0 | the first clip backwards: the leaves close and the last frame is the first frame | NHẮN “4 CÁNH”, then 30 PHÚT CÓ GIÁ and "Hưng Thành Phát · 0963 021 639" | Nhắn “4 cánh”, 30 phút có giá. |

Every fact comes from the nhôm kính catalog or the rubric: "Đặt cọc 30%, lắp đặt xong mới thanh toán"; cửa đi 2.0ly under Nhôm Việt and Nhôm Nhập; lane #1 (lắp xong, chạy thử, ký nghiệm thu rồi mới trả tiền); lane #4 (30 phút có giá qua Zalo). `beats.py --wpm 170` raises no flag: hook 2.8 s estimated (2.3 s in the take), longest beat 3.9 s, and "4 cánh" in the last line echoes the hook so the replay loops.

"Ảnh minh họa" sits top left for the whole reel. The two stills and both clips were made for this reel; the close-up is the 2 ly still from the first reel.

## 3. Captions

Both open on the same 104-character line, inside Instagram's 125-character preview: *Làm cửa 4 cánh nhôm kính ở Cần Thơ: cọc 30%, lắp xong anh chị mở thử đủ 4 cánh rồi mới trả phần còn lại.* Facebook adds nhôm Việt and nhôm nhập, free measuring in nội thành and the site link; Instagram keeps five hashtags and no link. `caption.py` (ig-caption) rates both READY. `detect.py` (ig-human) gives 51.8 REVIEW: specificity, slop and fingerprint score 100, and VOICE is low because its pronoun list is English. Then the rubric's §5b pass by hand: no dashes, no triads, no "không chỉ... mà còn".

## 4. Before it posts

1. **Listen to it**, especially "ba mươi phần trăm" and "nghiệm thu". The voice is Gemini TTS (Sulafat), and whisper heard every word.
2. **Tell whoever answers the inbox** that "4 cánh" means a 4-cánh door quote: ask the width and height, price it within 30 minutes.
3. **Turn on Meta's AI label** and keep "Ảnh minh họa". Never caption the scenes as a real HTP job.
4. **Post from Meta Business Suite as a Reel**, one caption per platform. Instagram needs a business account linked to the Page; Enki documents none, so the Facebook half may go first.
5. Optional: quiet music from the Reels library under the voice.

## 5. Rebuild

From `src/`, with ffmpeg-skill's scripts (`S=~/.claude/plugins/cache/ffmpeg-skill/ffmpeg-skill/4.39.0/scripts`, run with `python -E -s -X utf8`):

1. `python -P vo.py take`: the Gemini TTS take (cached while `vo/take.json` matches the lines).
2. `audio.py vo/take.wav --tempo 1.15 -o vo/vo.wav`, then `python -P vo.py cues`: whisper times each line into `vo/cues.txt`.
3. `reverse.py clips/1-mo-4-canh.mp4 -o work/1-mo-4-canh-rev.mp4` and `insert.py img/3-lai-gan.jpg --duration 2.7 --width 1080 --height 1920 --fps 30 --zoom in --zoom-amount 1.25 -o work/3-lai-gan.mp4`.
4. `render.py project.json --overwrite`: everything else, ending in the Reels check. `look.py ../n2-...mp4 --at T --safe reels` shows the Reels UI zones.

Two things in ffmpeg-skill that look right but are not:

- Caption `size`, `outline` and `margin` are ASS units on a 288-line scale, multiplied by 6.67 on a 1920-high frame. The first render asked for 56 and got a 373 px font, so every caption fell off the frame and the render still passed. Use size 9 (60 px), outline 0.6, margin 72 (480 px from the bottom).
- A render project's text overlays take no colour keys, and `brand.json` colours did not reach their box, so the cards are white on the default dark box, not HTP red. `overlay.py` run alone has `--box-color`; a red version means one overlay pass per card or a graphics template.

Flow: project "Nhôm kính 03/12". Two Veo clips at 10 credits each; stills cost nothing. Prompts are in `src/prompts/`.

## 6. The two skill packs, now installed

- **instagram-agent-skill** (upstream d03c56b): 13 skills in `.claude/skills/ig-*`. Patched for Vietnamese: the word counter in `ig-reel/beats.py`, `ig-reel/hookscore.py` and `ig-viral/swipe.py` counts accented words (`\w` instead of `A-Za-z`), and `ig-caption/caption.py` knows "nhắn / gọi / zalo" as a call to action. The hook classifier and scorer are still English. HTP's voice profile is `~/.claude/instagram/voice.md`; the swipe file is `~/.claude/instagram/swipe.md`.
- **ffmpeg-skill** 4.39.0: a Claude Code plugin enabled for this project in `.claude/settings.json`, files in `~/.claude/plugins/cache/ffmpeg-skill/`. It shows up as the `ffmpeg-skill:ffmpeg-skill` skill.

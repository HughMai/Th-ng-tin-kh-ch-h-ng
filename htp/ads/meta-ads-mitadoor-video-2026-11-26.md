# Meta video ad: Mitadoor's new cửa nhôm line, "góc nào cũng đẹp" (26/11/2026)

**Written:** 2026-11-26 · **Owner:** Hughie · **Built by:** Claude Opus 5.5
**Status:** Second cut rendered 26/11 with Hughie's notes: a new voice (Gemini TTS "Sulafat"), end line "Cửa nhôm nguyên khối", no AI label (his call), faster cuts (15.3 s, was 18.0 s). Not launched; the checks in §4 come first.
**Files:** [`creatives/2026-11-26-mitadoor/m1-mitadoor-goc-nao-cung-dep-1080x1920.mp4`](creatives/2026-11-26-mitadoor/m1-mitadoor-goc-nao-cung-dep-1080x1920.mp4) (15.3 s, 9:16, H.264 + AAC, 5.5 MB) · source in [`creatives/2026-11-26-mitadoor/src/`](creatives/2026-11-26-mitadoor/src/): `build.py`, the 7 Mitadoor renders used (`img/`), the HTP logo, the voice take (`vo/take.wav`, word timings in `vo/take.json`), the voice bake-off samples (`vo/bakeoff/`)
**Works with:** [`scroll-stopping-ads-2026-11-26.md`](scroll-stopping-ads-2026-11-26.md) (video rules, AI labels) · [`../copy-rubric.md`](../copy-rubric.md)

## TL;DR

- Hughie's brief: remake the Porsche Mission S reel (Porsche Centrum Amsterdam, [Instagram DfltQ5rseQa](https://www.instagram.com/p/DfltQ5rseQa/), 10/11/2026) for Mitadoor's new cửa nhôm line, which isn't on the market yet. HTP is Mitadoor's authorised dealer in Cần Thơ.
- The Porsche reel tours one car in seven 1.5-second shots. Each shot has a label on the left ("The front:"), and the verdict pops on the right as a deadpan male voice says it ("STUNNING"). It ends on "Close up: EVEN BETTER" and a black logo card.
- Ours keeps that structure and tours the new line instead of one car: arch door, main door, room door, its colours, gate, the gate from afar, a close-up. It ends "Lại gần: CÒN ĐẸP HƠN", then one fact on black, "Cửa nhôm / NGUYÊN KHỐI", then the HTP card with the phone number.
- The verdicts are adjectives because the format is. Every fact sits on the end cards: cửa nhôm nguyên khối, new Mitadoor line, HTP is the Cần Thơ dealer, phone, address. None of the rubric's banned words are used.
- The file has no music; Porsche's track is licensed. Add a track in Ads Manager (Meta's library) or from CapCut's commercial library.

## 1. The reference, measured

| | Porsche Mission S reel |
|---|---|
| Length, frame | 18.2 s, 16:9 |
| Cuts | 1.77, 3.30, 4.80, 6.37, 7.90, 9.17, 11.33 s; black logo card from 11.33 s |
| Voice | "The front is stunning, the back gorgeous, the side beautiful, the top amazing, the bottom perfect, from far away glorious, close up even better." One male read (median pitch 94 Hz), music under it, music swell on the logo |
| Text | White condensed sans at the top. Label in sentence case with a colon, verdict in caps, popping about 0.7 s into the shot |

## 2. Our cut: 15.3 s, 1080×1920, 30 fps

| Starts | Shot (Mitadoor render) | On screen | Voice |
|---|---|---|---|
| 0.00 | Arched glass door, black frame, push-in | Cửa vòm: MÃN NHÃN | Cửa vòm mãn nhãn. |
| 1.47 | Main door, black fluted + wood panel, smart lock | Cửa chính: XỊN | Cửa chính thì xịn. |
| 2.80 | Room door MD-K01, cream, bedroom | Cửa phòng: TINH TẾ | Cửa phòng tinh tế. |
| 4.13 | MD-K01 in its 4 colours, letterboxed | Đổi màu: VẪN ĐẸP | Đổi màu vẫn đẹp. |
| 5.47 | Bronze fluted gate, close | Cổng: BỀ THẾ | Cổng thì bề thế. |
| 6.80 | The same gate in a villa, letterboxed small | Nhìn từ xa: NỔI BẬT | Nhìn từ xa nổi bật. |
| 8.13 | Cream door with gold trim, slow push-in to the handle | Lại gần: CÒN ĐẸP HƠN | Lại gần còn đẹp hơn. |
| 10.03 | Black | Cửa nhôm / NGUYÊN KHỐI | Cửa nhôm nguyên khối. |
| 11.60 | Black: HTP logo, "Cửa nhôm Mitadoor mẫu mới", "Đại lý ủy quyền tại Cần Thơ", 0963 021 639, 235-237 Võ Văn Kiệt, Bình Thủy | | Mẫu mới, có tại Hưng Thành Phát. |

- The arch opens the video because it reads as a door from the first frame. The main-door render crops so tight at 9:16 that it shows a panel and a handle before it shows a door.
- Pace: shots run 1.33 s (the arch 1.47 s, the close-up 1.90 s), against about 1.57 s in the first cut, and the voice is sped up 1.15×. The nine lines take 12.0 s of speech, against 13.2 s before.
- Voice: Gemini TTS "Sulafat" (`gemini-3.1-flash-tts-preview`), one take of the whole script, directed as a warm young woman from the South (bake-off below). Transcribing the final file blind, Gemini says it hears a southern accent: nhãn, vẫn and mẫu come out with the hỏi-like tone the South uses for ngã.
- Sync: each verdict pops 0.04 s before its word, checked on the voice's loudness (re-timed 27/11). Whisper puts a word that follows a pause inside the pause, so TINH TẾ, VẪN ĐẸP and CÒN ĐẸP HƠN had popped 0.13 to 0.21 s early; `build.py` now moves those starts to where the sound begins.
- Audio: −14.6 LUFS, true peak −4.4 dBFS. A soft kick sits under each verdict and a deeper one under NGUYÊN KHỐI.
- Text sits between y 320 and 400 px, inside the Reels safe area (the top 250 px is interface) and inside the 4:5 feed crop. The HTP card fills 3.7 s of 15.3 s (24%), under the 25% limit in scroll-stopping §1.
- No AI label on screen: Hughie removed it on 26/11 (`decisions/log.md`). Scroll-stopping §9 reads Vietnam's AI Law 134/2025/QH15 as requiring a visible label where AI content could be taken for real.
- Renders left out: the two-door split, the arch with Mitadoor's text panel, the black double door.

### Voice bake-off, 26/11

Hughie's pick, ElevenLabs "Mc Hà My", is out of reach on the free plan: the API refuses library voices (HTTP 402), and the free plan doesn't cover commercial use. Instead, seven Gemini TTS takes of the full script, plus the first cut's voice for reference, were scored three ways: Whisper's count of words heard exactly with tones (out of 41), and two Gemini models judging blind with shuffled labels. Nobody has listened yet.

| Take | Whisper /41 | Judge A | Judge B |
|---|---|---|---|
| 3.1 Flash TTS, Sulafat (used) | 38 | 8 | 9 |
| 2.5 Flash TTS, Despina | 37 | 9 | 7, "muffled" |
| 3.1 Flash TTS, Erinome | 36 | 8 | 7, "excessive pauses" |
| 3.1 Flash TTS, Vindemiatrix | 36 | 7 | 8 |
| 2.5 Flash TTS, Sulafat | 35 | 9 | 8, "breathy" |
| 3.8 Flash TTS, Despina | 35 | 6, "metallic" | 9 |
| 3.1 Flash TTS, Despina | 34 | 8 | 8 |
| edge-tts NamMinh (first cut) | 31 | 7 | 8 |

Judge A is `gemini-3.1-flash-lite` and judge B `gemini-3-flash-preview`, scoring naturalness out of 10; the stronger models were out of quota or overloaded. The judges disagree with each other and called every sample Southern, so the one signal is that Sulafat sits near the top on all three. The samples are in `creatives/2026-11-26-mitadoor/src/vo/bakeoff/`.

Brand name: on its own, Gemini heard "Hưng Thịnh Phát", a common business name. Given two edge-tts controls alongside, one saying Thành and one Thịnh, it labelled both controls right and heard Sulafat say "Hưng Thành Phát", as Whisper did.

## 3. Ads Manager copy

**Primary text**

> Cửa nhôm mẫu mới giờ có ở Cần Thơ, gồm cửa chính, cổng, cửa vòm kính và cửa phòng. Cửa phòng MD-K01 có 4 màu: kem, trắng ngà, ghi champagne và nâu gỗ. Hưng Thành Phát là đại lý ủy quyền Mitadoor tại Cần Thơ, anh chị nhắn kích thước cửa để bên em báo giá.
> 📞 0963 021 639
> 📍 235-237 Võ Văn Kiệt, Bình Thủy, Cần Thơ

**Headline:** Cửa nhôm Mitadoor mẫu mới tại Cần Thơ
**Description:** Hưng Thành Phát, 235-237 Võ Văn Kiệt

The caption opens on Cần Thơ, not Mitadoor, because the rubric treats the dealer badge as trust, not demand. Run it like ad sets C and D: objective Messages, Cần Thơ +10 km, ages 25 to 60, Advantage+ placements. After about 1,000 impressions, judge it by hook rate (3-second plays ÷ impressions, aim for 30%), then by cost per Messenger conversation.

## 4. Before it runs

1. **Every door shown is cửa nhôm nguyên khối.** The end card now says so (Hughie's wording), but the room-door renders only say "Cửa phòng cao cấp". If any door isn't, change `END1` in `build.py` or drop that shot.
2. **Mitadoor allows dealers to use these renders.** They carry Mitadoor's logo.
3. **HTP can quote and order the line** on the day the ad starts, since the caption says "giờ có ở Cần Thơ".
4. **Listen to the voice**, especially "Hưng Thành Phát" and "xịn" (the small Whisper models hear "xịt"). If Sulafat isn't right, the other takes are in `src/vo/bakeoff/`.
5. **Add music**, quiet under the voice, louder on the black cards.

## 5. Rebuild

`python -P htp/ads/creatives/2026-11-26-mitadoor/src/build.py` takes about a minute. Shots, lines and crops are in `SHOTS`, `END1` and `END2` at the top of the file; `TEMPO`, `MIN_SHOT` and `TAIL` set the pace.

- Voice: one Gemini TTS take of all nine lines (`GEMINI_API_KEY` in `Enki/.env`), cached as `vo/take.wav`. Changing a line, `VOICE`, `MODEL` or `STYLE` requests a new take, which will sound different, so listen again. `TEMPO` (1.15) only changes the decode, through ffmpeg's rubberband filter, which keeps the pitch.
- The direction goes inline as "Say in …:", because the TTS models reject `systemInstruction`. A longer inline direction was read aloud by `gemini-3.8-flash-tts` in 4 of 6 takes.
- faster-whisper (small) times every word of a new take; a misheard tone still times its word. Each line is cut from the take at the middle of the pauses around it, then trimmed to its sound.
- The key is on the free tier: 10 takes per TTS model per day (`gemini-3.8-flash-tts` was used up on 26/11).

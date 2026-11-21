# Veo b-roll prompts for HTP (paste into Flow — labs.google/flow)

**Rules — read before generating**
- Veo clips are **mood b-roll only**: rain, light, motion, a family at home. Never present one as an HTP job ("công trình của bên em"). Proof shots must stay real Timemark photos or phone video.
- When posting a reel that contains Veo footage, turn on TikTok's **AI-generated content** label; Meta adds its own "AI info" label.
- No text, logos or speech in the prompt — captions and voice are added by `build_reel.py`. Veo's Vietnamese speech is untested.
- Settings: **9:16**, 8 s, highest quality. Download the MP4 into `htp/video/veo/` with the shot name.

## 1. `veo-shutter-up` — hook / transition
> Vertical 9:16 cinematic shot, morning in a Mekong Delta town, Vietnam. A modern three-storey townhouse shopfront; a matte grey aluminium roller shutter with even horizontal slats rolls smoothly upward from fully closed to open, revealing a bright tiled shop interior. Soft tropical sunlight, palm leaves, a parked scooter. Static tripod camera at eye level. Realistic, natural colours, no people in focus, no text, no logos. Sound: quiet motor hum, birds, distant street.

## 2. `veo-rain-glass` — "kín nước" feeling without saying it
> Vertical 9:16 close-up, heavy monsoon rain hitting the outside of a dark grey aluminium-framed glass door, interior stays perfectly dry, warm indoor light, tiled floor, raindrops streaking down the glass. Slow push-in. Photorealistic, shallow depth of field, no text. Sound: rain on glass, muffled thunder.

## 3. `veo-family-door` — the outcome
> Vertical 9:16 shot inside a modern Vietnamese home in the Mekong Delta, late afternoon. A mother slides open a large dark-framed aluminium-glass sliding door onto a small tropical garden; a child walks out. Seen from behind, faces not visible. Warm natural light, calm, realistic, no text. Sound: door sliding smoothly, birds.

## 4. `veo-night-secure` — security
> Vertical 9:16 night shot of a Vietnamese townhouse street after rain; a closed matte grey roller shutter on a shopfront, warm downlights, wet road reflections, a scooter passes with motion blur. Slow dolly sideways. Realistic, calm and safe mood, no text, no logos. Sound: light rain, distant traffic.

## Using a clip in a reel
Add it as a scene in the reel's JSON, as `"video": "../veo/veo-shutter-up.mp4"` — *not wired up in `build_reel.py` yet; ask Claude to add video-scene support when the first clip lands.*

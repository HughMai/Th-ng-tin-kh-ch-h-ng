---
name: htp-review
description: Draft a Vietnamese reply to a Google Business Profile review for Hưng Thành Phát (HTP, the family door business). Hughie pastes in a review (stars + text + reviewer name); the skill drafts a voice-matched Vietnamese reply — warm for positives, careful damage-control for negatives — ready to paste into Google. Trigger on "htp review", "/htp-review", "reply to this review", "draft a review reply", or when Hughie pastes a Google review for HTP.
bike-method-phase: 1
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk. All rights reserved.
  The Three Ms of AI™ is a trademark of Nate Herk.
---

# /htp-review — Google review reply drafter (HTP)

Drafts Vietnamese replies to Google Business Profile reviews for **Hưng Thành Phát**.
**Draft only — Hughie pastes the final reply into Google himself.** No API, no posting.

## The workflow this fits

1. New review → Google emails Hughie's Gmail (review notifications enabled in Business Profile)
2. Hughie brings the review here (pastes stars + text + reviewer name)
3. **This skill drafts the reply** — voice-matched Vietnamese
4. Hughie reviews, tweaks if needed, pastes into Google Business Profile

No Google API access needed — the email is the trigger, the paste is the post.

**Autonomy: L1 — Suggested.** The skill drafts; Hughie approves and posts. Customer-facing,
public, in the family's name — never auto-post.

## Files it reads

- `references/htp-review-style.md` — tone, register, structure (positive vs negative). Source of truth for voice.
- `context/about-business.md` — HTP product lines (Cửa Cuốn, Cửa Kéo, Cửa Nhôm Kính) and customer tiers, so the reply can reference the right product.

## What to ask for (if Hughie didn't paste it)

- **Star rating** (1–5) — decides positive-style vs damage-control-style.
- **Review text** — the actual words, in whatever language the reviewer wrote.
- **Reviewer name** — to address them (Anh/Chị + name).

If any is missing, ask once, briefly. Don't interrogate.

## How to draft

1. Read `references/htp-review-style.md`. Follow the right branch:
   - **4–5★** → positive 4-beat structure (thank → echo what they valued → reaffirm → invite back)
   - **1–3★** → negative 5-beat structure (apologise → acknowledge issue → own it → move offline → sign off)
2. Reply in **Vietnamese only**, 2–4 sentences, wording varied every time.
3. Echo one specific detail from their review so it never reads as a template.
4. Negative reviews: include the offline contact channel from the style file's `{{contact}}`.
   If `{{contact}}` is still a placeholder, draft with a `[SĐT/Zalo]` marker and tell Hughie to fill it.
5. Output the draft in a copy-ready block, then a one-line English note flagging anything
   that needs a real decision (refund ask, warranty claim, suspected fake, legal tone).

## Bike Method — Phase 1

Training wheels: Hughie reads and pastes every reply by hand. Suggested first-week
discipline — draft positives too (don't treat any reply as fire-and-forget) until the
Vietnamese tone is trusted. Advance phases only by editing `bike-method-phase` above.

## Out of scope (deferred)

- Reading Gmail / Google Business Profile directly (no MCP wired; Hughie brings the review).
- Auto-posting replies (needs Google Business Profile API — weeks of access approval; skipped on purpose).
- Polling for new reviews, analytics, per-review logging.

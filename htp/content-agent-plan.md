# HTP Content Agent — always-on marketing across Zalo OA / Facebook / TikTok

**Written:** 2026-08-05. **Status:** plan, not built.
**Supersedes nothing** — this is the automation layer *under* `htp/social-pack.md` (content
strategy, locked) and `.claude/skills/content-machine/SKILL.md` (manual draft queue, built).

---

## 0. The honest reframe

"100% automated" is achievable for the *machine*, not the *material*. The bottleneck in
HTP's content is not writing captions — an LLM writes a week of captions in nine seconds.
The bottleneck is **photos of real jobs**, and today there is no pipeline producing them.

Verified 2026-08-05: `product/htp-crm` has **zero media capture** — no `UploadFile`, no
`<input type="file">`, no media table in `store.py`. The claim in `social-pack.md:22`
("ảnh lấy từ checklist nghiệm thu — đã có trong quy trình bot") is aspirational.

So the build order is forced: **capture first, agent second.** An agent with no photos is a
caption generator, and a caption generator with nothing real to point at is exactly the
definition of AI slop. Everything below assumes Phase 0 ships or nothing else matters.

**What "100% automated" honestly resolves to:**

| Step | Automatable? |
|---|---|
| Photo capture at nghiệm thu | **No** — thợ taps a button. Irreducible ~15s/job. |
| Ingest, dedupe, thumbnail, classify | Yes, fully |
| Draft caption + hook + hashtags | Yes, fully |
| Approval | Yes, but **keep it** — see §4.6. One tap in Zalo. |
| Publish to Facebook Page | Yes, fully (after Meta app review) |
| Publish to Zalo OA | Yes, fully (may need paid tier) |
| Publish to TikTok | **Partial** — API caps unaudited apps at SELF_ONLY. One tap. |
| Reply to comments/DMs → create lead | Yes, fully |
| Weekly report | Yes, fully |

Net: two human touches per post — a thợ tapping "chụp ảnh" and Hughie/ba tapping "ok".
Both under 30 seconds, both inside apps they already use. Call that what it is: 95%.

---

## 1. Architecture — cron pipeline + webhook responder, not a thinking loop

An "agent that runs forever and decides what to do" is the wrong shape. It burns tokens
idling, drifts, and is undebuggable. Right shape: **deterministic pipeline, LLM only at the
two steps that need judgment** (classify a photo, write a caption), plus an event-driven
responder for inbound messages.

```
  ┌─ CRM: đơn hàng → "hoàn thành" + thợ uploads nghiệm thu photos  [PHASE 0]
  │
  ▼
[1] harvest.py       cron hourly — new completed jobs + photos + job facts
  │                  → content-machine/inbox/ + facts.json (district, loại cửa, ngày)
  ▼
[2] ingest.py        EXISTS — sha256 dedupe, thumbs, manifest.json
  │
  ▼
[3] classify         LLM vision — category, quality score, reject blurry/watermark/đối thủ
  │                  writes category + note back to manifest
  ▼
[4] draft            LLM — pick template by rotation, fill slots FROM facts.json only
  │                  → queue/<template>-<slug>.md  (FB / Zalo / TikTok variants)
  ▼
[5] approve          Zalo group bot (EXISTS: bot.js, GROUP_THREAD_ID)
  │                  posts draft + photos to family group → reply "ok" / "sửa: ..."
  ▼
[6] publish          scheduler — T5–T7, 19h–21h per social-pack
  │                  FB Graph API → Zalo OA API → TikTok (draft/private upload)
  ▼
[7] listen           webhooks — FB comments/DMs + Zalo OA messages
  │                  auto-reply (social-pack §1) → create lead in CRM → 30-min báo giá
  ▼
[8] digest           weekly to Zalo group — posted, engagement, queue depth, cadence flag
```

**Where it runs:** the existing Hermes VPS. New `content` service in
`product/htp-crm/docker-compose.yml` (same pattern as the `bot` sidecar), `restart:
unless-stopped`, internal cron. No new infrastructure, no new bill.

**Cost:** ~3 posts/week × (1 vision classify + 1 caption) ≈ single-digit dollars/month.

**Why steps 1–2 and 5–8 are plain Python:** every one of them is a deterministic rule
(has this hash been seen, is it Thursday, has 7 days elapsed). Handing those to an LLM adds
latency, cost, and nondeterminism to buy nothing.

---

## 2. Platform reality — what each channel actually permits

Verified 2026-08-05. **Re-check before building each phase**; all three shift.

### Facebook Page — fully automatable, slowest to unlock
- Publish via `POST /{page-id}/photos` and `/{page-id}/feed`.
- Permissions: `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`, plus
  `pages_manage_metadata` for photo uploads.
- **Requires Meta App Review + business verification** (legal docs via Business Suite,
  screen recordings, privacy policy on a real domain — hungthanhphat.vn covers this).
  Typically 2–5 business days, sometimes much longer.
- Long-lived Page token derived from a long-lived user token does not expire.
- **Start business verification the day this plan is approved** — it is the long pole and
  it blocks nothing else while it runs.

### Zalo OA — mostly automatable, HTP is already half-wired
- OA Open API v3 has article + broadcast endpoints.
- **Already built:** `ZALO_APP_ID`, `ZALO_APP_SECRET`, `ZALO_WEBHOOK_TOKEN` in `.env`, and
  a working `zalo_webhook` handler at `product/htp-crm/app.py:1024` with the shared-secret
  auth pattern. The inbound half of §7 is close to free.
- From 01/06/2026 Zalo replaced the old packages with four tiers (Cơ bản / Tiêu chuẩn /
  Tăng trưởng / Toàn diện). Free "Cơ bản" caps monthly article count — **verify the current
  cap against 1 post/week before assuming free works**; upgrade to Tiêu chuẩn if it bites.
- Messaging followers is consent- and time-window-bound. Replies inside the user's
  interaction window are free; proactive push is ZNS and costs per message. **Design the
  responder to reply inside the window only** — never build a broadcast-blast habit.

### TikTok — cannot be fully hands-free without an audit
- Content Posting API requires a **separate audit** beyond developer signup.
- Unaudited clients: posts forced to `SELF_ONLY`, max 5 authorizing users per 24h, and
  accounts must be private at post time. Enforced server-side — `privacy_level` must match
  what `/v2/post/publish/creator_info/query/` returns, and public options simply are not
  returned to an unaudited client. There is no workaround.
- **Therefore:** automate to draft/private upload, ba or Hughie taps post. Pursue the audit
  later once the account has a posting history worth auditing.

---

## 3. What to post

Content strategy is already locked in `htp/social-pack.md` — 8 rotating templates, proof-first,
no prices, no dealer jobs, fixed footer + hashtags. The agent **fills** those templates; it does
not invent new ones. Two additions:

### 3.1 Rotation weighting (fixes a real revenue leak)
Nhôm kính is revenue #1 but cửa cuốn generates more photogenic install shots, so an
unweighted rotation will drift to cửa cuốn. Enforce a floor: **≥1 nhôm kính post per 3
posts**, deterministically checked at step [4], not left to the model's taste.

### 3.2 TikTok needs different raw material than FB/Zalo
Static install photos are a Facebook format. TikTok needs vertical motion. The trade-content
that actually travels, in rough priority:

1. **Satisfying mechanism** — cửa cuốn closing in one smooth take, motor spin-up, lá cửa
   slotting home. Trades win on process, not on talking heads.
2. **Cúp điện + bình lưu điện demo** — kill the power on camera, door still opens. This is
   the rare pain that is literally demonstrable, and it sells a real accessory (social-pack
   Tuần 5). Highest conversion clip HTP can make.
3. **"Nghe tiếng này là cửa sắp hư"** — diagnostic audio, 15s. Education content that makes
   the viewer check their own door tonight. Feeds the mùa mưa maintenance campaign.
4. **Trước/sau whip** — 3 seconds, hard cut.
5. **Xưởng** — nhôm kính cutting, welding sparks, ba's hands. Also the Tuần 8 uy tín angle.

No founder-on-camera required, no editing skill required, consistent with social-pack's
original constraint. Hook overlay in the first second, per the queue file format.

### 3.3 The response side is worth more than the posting side
A FB comment saying "giá bao nhiêu" auto-replied within seconds, pulled to inbox, converted
into a CRM lead, and quoted inside 30 minutes is worth more than another post. Step [7] is
not a nice-to-have — it is where content becomes revenue, and it reuses the speed-to-lead
machinery that already exists. Prioritize it over TikTok.

---

## 4. The anti-slop system

Slop is not a style problem to be prompted away. It is a *structural* consequence of
generating text with nothing real underneath. Seven locks, five of them deterministic code
rather than prompt instructions — because prompt instructions decay and code does not.

**4.1 Fact-anchoring — the core rule.**
Every variable slot in a caption is filled from `facts.json` pulled out of the CRM: district,
loại cửa, công nghệ, mẫu, install date, customer first name (only with consent), review text.
**If a fact is missing, the slot is deleted, not guessed.** The model is explicitly denied
license to invent specifics. Invented-but-plausible detail is the single loudest slop tell,
and it is also a business risk — wrong district or wrong customer name in a town this size
is a real embarrassment.

**4.2 Templates are structure; the LLM is a slot-filler.**
The 8 social-pack templates are locked. The model never chooses the post's shape, length, or
CTA. It writes the specific line about *this* job and nothing else.

**4.3 Real-photo gate.**
No post ships without ≥1 photo that passed the vision classifier from a real completed job.
**Zero AI-generated images. Zero stock.** This one rule eliminates most of what people
actually mean when they say AI slop.

**4.4 Voice lock via few-shot.**
15–20 real Zalo messages from ba/mẹ/Hughie as few-shot examples — Cần Thơ Southern register,
"bên em / anh chị", not Hanoi corporate Vietnamese. Hard ban list checked in code before
queueing: 🚀, "đột phá", "giải pháp toàn diện", "chúng tôi tự hào", "tối ưu hoá", emoji
spam beyond the fixed footer set. Existing samples in `references/voice.md` are uni-era
formal and **must not** be used for this — wrong register entirely.

**4.5 Repetition guard — the thing everyone forgets.**
Automated content dies around week 6 when every post starts sounding identical. Before
queueing, trigram-overlap the new caption's hook and opening line against the last 12 files
in `posted/`. Over threshold → regenerate with the used hooks supplied as negative examples.
Deterministic, cheap, and it is what keeps month 3 readable.

**4.6 Keep the 30-second human gate.**
Not because the model can't write — because the family's name is on it. One wrong claim
costs more than every post the gate ever slowed down. Approval lands in the Zalo group they
already read all day; the machine's job is to make it a one-tap yes, per the existing L1
autonomy rule in the content-machine skill.
**Graduation path:** promote *individual templates* to auto-publish after 10 consecutive
clean approvals. Tuần 1 công trình will graduate first; Tuần 3 đánh giá thật (real customer
names) should probably never graduate.

**4.7 Rate ceiling.**
Max 1 FB post/day, 3 TikToks/week. High volume is itself a slop signal — to the audience and
to the platforms' spam heuristics. The existing cadence *floor* of 1/week stays; this adds
the ceiling.

---

## 5. Build order

**Phase 0 — photo capture in the CRM.** *Blocks everything. Do this first.*
Media table + upload endpoint + `<input type="file" capture="environment">` on the đơn hàng
detail page, so a thợ shoots trước/sau from the phone at nghiệm thu. Store under
`data/media/`, already on the backup path. Nudge via the existing group bot when a job flips
to hoàn thành with no photos.
**Go/no-go gate:** if the thợ won't actually tap it, stop — no downstream phase can work.
Run it manually for two weeks before writing a single line of agent code.

**Phase 1 — harvest + approval in Zalo group.**
`harvest.py` + reuse `ingest.py` + classify + draft, delivered into the family group by the
existing bot. Still copy-paste to publish. Value: cadence never slips again, and the whole
anti-slop system gets validated before anything is public.
*Start Meta business verification now, in parallel — it's the long pole.*

**Phase 2 — Facebook Page auto-publish.**
Graph API once app review clears. Scheduler fires T5–T7 19h–21h.

**Phase 3 — Zalo OA publish + inbound responder.**
Article publish, then the webhook responder → auto-reply → CRM lead → 30-minute báo giá.
Cheapest phase, since `app.py:1024` already has the auth pattern. **Highest revenue impact
of any phase here.**

**Phase 4 — TikTok draft push + weekly digest.**
Vertical clips uploaded as private drafts, one tap to publish. Weekly digest into the group;
feed engagement back into rotation weighting.

---

## 6. Open questions for Hughie

1. Will the thợ actually take photos at nghiệm thu? Everything rests on this.
2. Who owns the FB Page and TikTok account — is there admin access, and is the Page tied to
   a Business Manager that can pass verification?
3. Current Zalo OA tier, and does the free article cap clear 4 posts/month?
4. Consent norm for using customer first names + review screenshots publicly (Tuần 3
   template already does this — is it agreed with ba/mẹ?).

---

*Content frameworks © Alex Hormozi (Acquisition.com): Proof Checklist, Marketing Machine,
Lead Nurture. Pipeline shape adapted from The Three Ms of AI™ © 2026 Nate Herk.*

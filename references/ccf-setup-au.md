---
status: active
type: client-setup-sop
market: Australia (Telstra / Optus / Vodafone + all MVNOs — GSM standard)
product: Missed Call Text Back (speed-to-lead v1)
stack: GHL (LeadConnector) + AU mobile number
owner: Hughie
last-updated: 2026-06-21
related: agents/onboarder/clone_client.py (snapshot clone), decisions/log.md
---

# SOP — Missed Call Text Back via Conditional Call Forwarding (Australia)

How to wire a client's existing business number into our GHL missed-call→AI-text-back
flow **without porting their number**. The client keeps their number; their phone rings
normally first; GHL only steps in when they don't answer.

> Sourced from a US agency playbook (Gemini-generated) and **localized for Australia**.
> The US carrier codes (`*71`, `004`, Verizon/AT&T/T-Mobile) DO NOT work here — AU is
> all GSM, so one set of standard codes covers every carrier.

---

## The strategy: Conditional Call Forwarding (CCF)

We don't take over their phone line — we change their *backup plan*. Instead of an
unanswered call dying in carrier voicemail, it forwards to our GHL (Twilio) number,
which fires the text-back and captures the lead.

**Call flow:**
1. Customer calls the client's existing business number.
2. Client's phone rings normally (~4–5 rings).
3. If unanswered / busy / unreachable → carrier forwards to the GHL number.
4. GHL detects the inbound call → plays the voicemail greeting → fires the instant
   text-back SMS → Conversation AI takes over the reply.

---

## AU advantage: one code set for every carrier

The US needs carrier-specific codes (CDMA legacy). **Australia is all GSM** — Telstra,
Optus, Vodafone, Boost, Belong, Aldi Mobile, Kogan, etc. all use the **same standard
codes**. No "what carrier are you on?" branching.

### Conditional Call Forwarding codes

Dial each on the client's mobile and press **Call**. `[N]` = the GHL number in national
format (e.g. `0480123456`).

| Scenario | Activate | Deactivate |
|---|---|---|
| **No answer** (rings, no pickup) | `*61*[N]#` | `#61#` |
| **Busy** (already on a call) | `*67*[N]#` | `#67#` |
| **Unreachable** (phone off / no signal) | `*62*[N]#` | `#62#` |
| **Turn EVERYTHING off** (one code) | — | `##002#` |

Activate **all three** to catch every miss scenario.

**Set the ring timer** (seconds before divert, 5–30): `*61*[N]**20#`
→ diverts after ~20s / 4–5 rings. Use this to beat carrier voicemail (see gotcha #1).

---

## Phase 1 — GHL setup (do BEFORE touching the client's phone)

1. **Buy an AU number in GHL** — an SMS- *and* voice-enabled **mobile (04)** number.
   (AU two-way SMS needs a real number, not an alphanumeric sender ID.)
2. **Record the voicemail greeting** (Settings → Phone Numbers → edit → upload MP3):
   *"Hi, you've reached [Business] — we can't grab the phone right now, but look for a
   text from us in a moment."*
3. **Build the workflow:**
   - **Trigger** = Call Status → Direction: Incoming, Status: No Answer / Busy / Voicemail.
   - **Action 1 = Send SMS (STATIC, not AI):** *"Sorry we missed you! What do you need a
     hand with?"* — must be instant and guaranteed; never put a generation step in the
     first message's path.
   - **Action 2 = Conversation AI** (stable, non-BETA) — handles the reply: qualify
     (job type / urgency / suburb), answer FAQs, push booking link. *This is the edge
     over LeadSaver's dead-end static-only text.*

---

## Phase 2 — Client phone setup (the "magic" step)

Have the client dial the three activation codes above (with the timer on `*61`). They'll
hear a confirmation tone after each. See the onboarding email template below.

---

## Gotchas (the parts that actually break)

1. **Voicemail / MessageBank timing (AU #1 killer).** Telstra MessageBank / Optus /
   Vodafone voicemail competes with the divert. If carrier voicemail picks up *before*
   the no-answer divert fires, the call never forwards and no text goes out.
   **Fix:** set the divert timer short (`*61*[N]**20#`) so it beats voicemail, OR have
   the client disable carrier voicemail. **Test this on every client.**

2. **The call-loop risk.** The GHL number must **NOT** forward calls back to the
   client's mobile. It accepts, greets, captures — full stop. Forwarding back = infinite
   loop.

3. **Voicemail trade-off.** Once CCF is on, voicemails from *unanswered* calls land in
   the GHL inbox, not the client's phone. Fine on a dedicated work phone. On a personal
   cell, warn them: "Grandma's voicemail will also land in the business inbox." Most
   accept the trade for the business value.

4. **AU SMS compliance (Spam Act 2003).** The text-back is a *reply to a call the
   customer made to us* → solicited / transactional → low risk (no legal STOP/opt-out
   required on a conversational reply). Still identify the business in the first message.
   Keep any marketing-style follow-ups separate and consented.

---

## Selling it to the client

Don't say "we're taking over your phone system." Say:
> *"We're installing a smart safety net. Your phone works exactly the same as today —
> it still rings you first. But when you're busy or on a job, instead of a dead-end
> voicemail, our system catches the lead and instantly texts them to start a
> conversation."*

---

## Onboarding email template (AU)

> **Subject: Quick setup — turning on your Missed Call Text Back**
>
> Hi [Client Name],
>
> I'm getting your Missed Call Text Back ready to go live. This is a big one — it stops
> leads going to another sparky when you're up a ladder or on a job.
>
> **How it works:**
> - Your phone works exactly the same — it still rings your mobile first.
> - If you answer, nothing changes.
> - If you can't get to it, our system steps in: takes the message and instantly texts
>   the caller back to start a conversation.
>
> **What I need you to do (2 minutes):** We use a built-in feature called Conditional
> Call Forwarding so you keep your existing number. On your mobile, dial each code below
> and press Call — you'll hear a confirmation tone each time.
>
> *Your system number: **0480 XXX XXX*** *(replace with the real number)*
>
> 1. **If you don't answer:** `*61*0480XXXXXX**20#` → Call
> 2. **If you're on another call:** `*67*0480XXXXXX#` → Call
> 3. **If your phone's off / no signal:** `*62*0480XXXXXX#` → Call
>
> These work on Telstra, Optus, Vodafone and all the smaller networks — same codes for
> everyone.
>
> **Heads up:** once this is on, voicemails from unanswered calls land in our system
> inbox (so we can act on them) instead of your normal voicemail. If your voicemail
> still kicks in first, flick me a message and I'll sort the timing.
>
> **To turn it all off anytime:** dial `##002#` and press Call.
>
> Reply once you've dialled them and I'll run a test call to confirm it's live.
>
> Cheers,
> [Your name]

---

## Go-live test (do before telling the client it's done)

1. From a separate phone, call the client's business number and let it ring out.
2. Confirm: call diverts → GHL greeting plays → static text-back arrives within seconds.
3. Reply to the text → confirm Conversation AI responds and can reach a booking.
4. Confirm the divert fired *before* carrier voicemail (gotcha #1).

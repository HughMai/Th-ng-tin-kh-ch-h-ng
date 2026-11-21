# Voice Shadow-FSM — Pockets of Determinism for the Speed-to-Lead Voice Agent

**Status:** Spec (not yet implemented) · **Owner:** Hughie · **Date:** 2026-06-27
**Scope:** `product/speed-to-lead-demo/` voice path only (the Deepgram-hosted live agent on `+61468089224`). The SMS path and the dormant `stream_voice_turn` self-hosted loop are out of scope.

---

## 0. One-line summary

Add a **pure, unit-testable state machine** (`call_state.py`) that runs alongside Deepgram's hosted LLM, derives call state from the only signals the server can see (the tool-call stream + `ConversationText` transcript), and **gates** the four existing tools at the `_run_function` seam. This is the moat layer — own it hard. It is *not* commodity plumbing (transport/VAD/STT/TTS stay on Deepgram).

---

## 1. Problem — what the code does today, and the bugs it causes

**Today there is no state machine.** All conversation state (captured issue/suburb, current step, triage) lives **in the LLM's context window, inside Deepgram's hosted agent** (`_agent_settings` builds one `think.prompt` string — `voice_server.py:582-610`; there is no `context`/`messages` array on Settings). The server is a thin event router over Deepgram event types. The only deterministic pockets are `check_service_area`, the post-call action queue, idle-reprompt timers, and the barge-in flush.

This produces four real, demonstrable bugs:

| Bug | Root cause (verified) | Symptom |
|---|---|---|
| **Silent lead loss** | `_format_owner_summary` falls back to `"Voice call finished. No extra details captured."` (`voice_server.py:695-698`) when no alert fired | A missed call — the exact thing the product exists to capture — is silently lost if the LLM forgets `alert_owner` |
| **Agreed-but-never-booked** | `end_call` (`_run_function`, `voice_server.py:744-755`) can fire with an empty `actions` queue; nothing ties caller agreement to `book_job` | Caller agrees to a window, agent hangs up, no booking |
| **Emergency = prompt-only** | Emergency handling is prose in `VOICE_MODE` (`voice_engine.py:63-68`), nothing in code | Liability: a missed escalation on a recorded call |
| **No structured voice capture** | Voice path never persists issue/suburb/triage as fields (only freeform alert text) | Voice leads are invisible in the pipeline view; can't eval or mine |

---

## 2. Architecture — the Shadow FSM (observer + enforcer)

A **shadow** state machine in *our* code that observes the Deepgram-hosted conversation and enforces deterministic transitions. It is **not** the textbook "LLM is stateless, code rebuilds the prompt" FSM (Pipecat/Brightlume) — because Deepgram owns the LLM and the history, we can't rebuild the prompt. Instead the FSM:

1. **Observes** every `ConversationText` and every tool call.
2. **Derives** state from transcript + tool stream (regex / fuzzy match — *not* from what the LLM *claims*).
3. **Gates** the existing tools at `_run_function` — `book_job` / `end_call` are rejected unless their gate passed; `report_state` (new) returns a steering instruction.
4. **Force-fires** side-effects the LLM might forget (turn-1 lead alert, emergency owner alert).
5. **Logs** every transition + every gate decision for eval.

### ⚠️ The honest architectural caveat (load-bearing)

> **On Deepgram's managed streaming path, `ConversationText` streams straight to Aura TTS as it is generated. So every gate that "returns an instruction to the LLM" is DETECTIVE, not PREVENTIVE — the caller hears the wrong price/booking/suburb *before* the gate can retract it. You cannot un-speak a hallucinated figure.**

Consequences baked into this spec:
- Gates **steer the next turn + log the miss**, they do not block the current utterance. Do not market them internally as "guardrails that prevent bad output."
- **`report_state` is logging + tie-breaker only, never the sole trigger for a transition.** Haiku-on-Deepgram drops tool calls on some turns; if the FSM waited on `report_state` the call would stall. Every gate fires on **transcript observation alone**; `report_state` enriches the log and provides a hint.
- **There is no mid-call "speak this exact text now" primitive.** The greeting is the only deterministic utterance and it only fires at call start (`_greeting` → `agent.greeting`). `InjectAgentMessage` (`voice_server.py:272-285`) routes *through* the LLM, it does not bypass it. Therefore **true deterministic safety for emergencies must be code-side**, not a spoken line — see §7 (G3) and §11.

---

## 3. Turn semantics

Deepgram emits `ConversationText` and `FunctionCallRequest` as **independent, interleaved** WebSocket events with no guaranteed pairing. Therefore:

- **A "turn" = the window between two consecutive user `ConversationText` events.** The FSM reconciles state at that boundary, not on every event.
- Never assume a `report_state` call is paired with the assistant speech that preceded or followed it.
- The `observe()` seam lives in the `ConversationText` branch of `_deepgram_to_twilio` (`voice_server.py:1006-1025`), which already branches on `role`.

---

## 4. The mechanic — one new tool + the `_run_function` gate seam

### 4a. New tool: `report_state`
Add to `voice_engine.TOOLS` (after `end_call`, `voice_engine.py:169-254`). The LLM calls it every turn with what it captured + its proposed next state. **It is never spoken to the caller** (same as `check_service_area`). Format matches the existing Anthropic `input_schema` style; `_tools_for_deepgram()` (`voice_server.py:504-514`) maps it to Deepgram `parameters` automatically.

```jsonc
{
  "name": "report_state",
  "description": "Call this EVERY turn, alongside any spoken reply, to report what you have captured and what you intend to do next. The server validates it and may steer your next step. It is not spoken to the caller. Call it once per turn, before any other action.",
  "input_schema": {
    "type": "object",
    "properties": {
      "triage":            { "type": "string", "enum": ["emergency", "bookable", "quote_first", "callback", "not_a_job", null] },
      "urgency":           { "type": "string", "enum": ["emergency", "this_week", "flexible", null] },
      "job_type":          { "type": ["string", "null"] },
      "suburb_raw":        { "type": ["string", "null"], "description": "Exact suburb words heard, before normalization." },
      "area_status":       { "type": "string", "enum": ["in_area", "confirm", "out_of_area", "unknown", null] },
      "offered_two_windows": { "type": "boolean" },
      "agreement":         { "type": "string", "enum": ["yes", "no", "unsure", null], "description": "Did the caller agree to a window this turn?" },
      "proposed_next":     { "type": "string", "enum": ["gather", "confirm_area", "offer", "confirm_book", "book", "close", "escalate", "fallback"] },
      "confidence":        { "type": "number", "minimum": 0, "maximum": 1 },
      "ask_clarification": { "type": ["string", "null"], "description": "One short thing you still need, or null." }
    },
    "required": ["triage", "proposed_next", "confidence"]
  }
}
```

### 4b. The `_run_function` gate seam (the whole design hinges here)
`_run_function` is currently a flat if-chain (`voice_server.py:744-755`). It becomes the gate seam. The existing 4 tools are **unchanged in behavior**; the FSM just decides whether each is allowed to proceed, and adds one branch for `report_state`. Every branch returns a **JSON string with an `instruction` field** — exactly the pattern `_service_area_result` already uses (`voice_server.py:447-469`).

```python
def _run_function(t, caller, call_sid, name, args, actions, fsm) -> str:   # +fsm param
    if name == "report_state":
        return fsm.on_report_state(args)            # -> json {approved, current_state, next_state, reason, instruction}
    if name == "alert_owner":
        return _queue_alert(actions, args)           # unchanged
    if name == "check_service_area":
        return _check_service_area(t, args.get("raw_suburb", ""))   # unchanged
    if name == "book_job":
        if not fsm.can_book():
            return json.dumps({"approved": False, "reason": "booking not confirmed",
                               "instruction": "Confirm the window with the caller first, then call book_job."})
        return _queue_booking(actions, args)         # unchanged; fsm.commit_book() called by observe on the next user turn
    if name == "end_call":
        if not fsm.can_close():
            return json.dumps({"approved": False, "reason": fsm.close_block_reason(),
                               "instruction": fsm.close_instruction()})
        return _end_call(t, caller, call_sid, actions)   # unchanged
    return ""
```

---

## 5. States

```
GREET → INTENT → GATHER → SERVICE_AREA → OFFER → CONFIRM_BOOK → BOOK → CLOSE
                                         │            │
                                    (out_of_area)  (no agreement / budget)
                                         ↓            ↓
                                      FALLBACK ←──────┘
ESCALATE   ← forced by G3 (emergency), bypasses OFFER/CONFIRM_BOOK/BOOK → CLOSE
ABANDONED  ← caller hung up / socket died (finally block)
```

| State | LLM role (expression/understanding) | Deterministic pocket (code) |
|---|---|---|
| **GREET** | None on turn 0 — greeting is Deepgram's deterministic `agent.greeting`. LLM takes over on first caller utterance. | FSM = GREET on Settings-sent. Capture caller E.164 from Twilio `start.from` (**G1**). |
| **INTENT** | Understand the opening: what's the job, is it emergency? Ask ONE question, naturally. Report triage via `report_state`. | **G3** emergency scan on first user turn → force ESCALATE. **G2** first-lead guarantee. **G10** turn budget (INTENT=3). |
| **GATHER** | Surface the issue + suburb in plain words, one question at a time. | **G4/G5** area gate: FSM scans user transcript for a place token; if `check_service_area` wasn't called within 1 turn, code calls `_check_service_area` itself and injects the result. |
| **SERVICE_AREA** | Speak the in-area / confirm / out-of-area line naturally. | `check_service_area` result (**already exists**, `voice_server.py:447-469`). Canonical suburb persisted to `LeadCapture.suburb_canonical` (**G5**). `out_of_area` → FALLBACK. |
| **OFFER** | Offer **exactly two** arrival windows in spoken words ("Tuesday between 8 and 11, or Wednesday arvo 1 to 4"). Keep it human. | **G6** two-windows-offered scan. **Availability** (G8, §7): only offer windows that are free in gcal. |
| **CONFIRM_BOOK** | Read back the chosen window **including the suburb** ("So that's Wollongong, Tuesday 8 to 11 — locking that in?"). Detect agreement. | **G7** agreement parse (negation-aware + must match an offered window). **Suburb echo** (red-team fix #11) turns G5 from presence-check into correctness-check. |
| **BOOK** | Say the booking confirmation line; call `book_job`. | `can_book()` gate at `_run_function`. `_roll_to_future` (`voice_server.py:166-177`) + `_create_booking` at flush. |
| **CLOSE** | Ask "Anything else?" **once**. On no → short goodbye + `end_call` in the same turn. | **G9** anything-else-once flag. **G11** no-hangup-before-booking gate at `end_call`. |
| **ESCALATE** | Deliver the emergency handoff line. No repair/DIY steps. | Forced by G3, not LLM judgement. Code force-fires `alert_owner('emergency')` + deterministic safety SMS (§11). → CLOSE. |
| **FALLBACK** | Out-of-area: state the service area honestly, close. Retry-exhausted / wants-human: offer a callback. | Reached on `out_of_area`, **G10** budget exhaustion, or explicit human request. Queues `alert_owner('callback')`. → CLOSE. |
| **ABANDONED** | None — caller hung up. | `finally` block (`voice_server.py:910-918`). Force-flush `LeadCapture` so a dropped call still pings the owner with whatever was captured (fixes silent lead loss). Persist `drop_point`. |

---

## 6. Deterministic gates

| Gate | Fires on | Action |
|---|---|---|
| **G1** valid_phone | Twilio `start.from` non-empty | Fail → log, no lead row. |
| **G2** first_lead_alert | first assistant `ConversationText` lands with no `alert_owner` yet | **Code force-queues `alert_owner('new_lead')`.** Owner never silently un-pinged. *(Fixes silent lead loss.)* |
| **G3** emergency_detected | user transcript matches the **two-tier** keyword matcher (§7) | Force ESCALATE + force-fire `alert_owner('emergency')` + deterministic safety SMS (§11). |
| **G4** area_confirmed | `check_service_area` status==in_area, OR confirm AND caller affirmed | Required before OFFER→CONFIRM_BOOK and before `book_job`. `out_of_area` → FALLBACK. |
| **G5** suburb_canonical_set | canonical suburb non-empty AND persisted | Bookings/alerts use the canonical string, not the misheard raw token. Suburb echo at CONFIRM_BOOK makes it a correctness check. |
| **G6** two_windows_offered | assistant transcript has ≥2 distinct day/time tokens, OR `report_state.offered_two_windows==true` | Required before CONFIRM_BOOK. |
| **G7** agreement_parsed | affirmative intent regex on the caller turn, **negation-aware** ("yeah nah"=NO, "but/however/instead/actually"=re-open), AND agreed window matches a G6-offered window | Required before BOOK. *(Fixes agreed-but-never-booked.)* |
| **G8** slot_valid | `_roll_to_future` applied, start<end, 1h≤window≤4h, within business hours, **no gcal conflict** | Invalid → reject `book_job` with re-offer instruction. |
| **G9** anything_else_asked_once | first detection of the phrase in assistant text | Second attempt suppressed via `InjectAgentMessage`. Required before `end_call`. |
| **G10** turn_budget | per-state max turns (INTENT=3, GATHER=2, OFFER=2, CONFIRM_BOOK=3) exceeded | Force → FALLBACK(callback). Caps chatty loops the silence-only `MAX_IDLE_REPROMPTS` can't catch. |
| **G11** booking_before_hangup | `end_call` requested while (caller agreed but no `book_job`) OR ("anything else?" not asked) | `end_call` returns an instruction, not a hangup. |

**G0 (not_a_job)** — add for wrong-number/spam hygiene (red-team): regex on user text `{"wrong number","is this (telstra|optus|centrelink|police|bank|medicare|ato)","sorry","who is this"}` OR `report_state.triage==not_a_job` → **CLOSE with NO owner alert.** Don't wake Hughie for a wrong number.

---

## 7. Gate details that came out of the red-team (do not skip)

**G3 must be two-tier and accent-robust.** The current electric-only list (`voice_engine.py:63-68`) misses gas leak / medical / no-power-life-critical / downed line / CO — exactly the wrong-number danger calls an electrician's line attracts. A missed gas-leak escalation on a recorded call is the scenario that ends the business.

- **Tier 1 (electrical):** sparks, smoke/smoking, burning smell, electric shock, electrocuted, fire, arcing, live wire, water near wiring/switchboard/powerpoint, mains, switchboard hot.
- **Tier 2 (non-electrical danger):** gas leak / smell gas, carbon monoxide, no power (+life-critical cues: medical equipment, oxygen, stairs), not breathing / chest pain / collapsed / unconscious / bleeding, fallen/downed power line, flooded switchboard.
- **Accent-robust matching:** stemming + Levenshtein ≤1 against the keyword set — NOT exact regex. "burning smell"→"boning smell" under accent must still fire.
- **STT biasing:** append the full emergency keyword set to `_listen_keyterms` (`voice_server.py:517-532`), capped at 100, so flux biases toward hearing them on noisy/accented calls. (This closes the hole where the safety backstop is weakest exactly where it most needs to be strong.)
- **Two ESCALATE scripts** (Tier 1 vs Tier 2) because Tier 2 needs "call 000 now + don't switch anything on," not "the owner will ring you back."

**G6/G8 availability:** gcal is currently write-only (`_create_booking`, called from `_flush_post_call_actions` at `voice_server.py:713`). Before OFFER, query gcal free/busy for the next N business-day windows and offer only free ones; re-validate at `book_job`. Otherwise G6 can offer two windows that both double-book.

**G7 hardening:** agreement requires (a) affirmative intent, (b) the window matches a G6-offered one, (c) no "but/however/instead/actually" amendment token. Kills "yeah nah" and amendment false-positives.

**Budget de-coupling (red-team gap #5):** `_inject_agent_message` increments `idle["reprompt_count"]` (`voice_server.py:276`) — the shared idle+unclear budget. Gate-nudges must use a **separate** `gate_nudge_count` so two independent systems don't exhaust one counter and mute the agent.

**Private-number + booking (red-team fix #12):** if G1 phone is empty/withheld AND `book_job` is attempted, override the "don't ask for a number" rule and require a callback number — otherwise the booking is unreachable. Flag the booking `no_verified_callback_number`.

**Robocall/abusive (red-team gaps):** add a spam screen at G1 (Twilio Lookup spam-score, or a denylist, or robocall-signature detection = identical repeated user audio within 2 turns → `end_call`, no alert). Add an abusive/disengage gate (profanity + hostility, 2-strike → polite close). Suspected intoxication (unintelligible + silence-dominant) → callback, not booking.

---

## 8. Guardrails (never-rules, enforced in code where possible)

1. **NEVER quote a price** unless `tenant.quoting_policy != 'never'`. Regex on assistant text `/\$\s?\d|\d+\s?(dollars|bucks)|around\s\d|between\s\d+\s?and\s\d+|(couple hundred|under a grand|roughly five hundred)/i`. **Honest note:** this only DETECTS (post-speech) — the real prevention is the `VOICE_MODE` instruction; the regex is an eval flag. Label it as detection.
2. **ALWAYS escalate emergencies** (G3) — code force-fires, does not wait for the LLM. No repair/DIY steps spoken (same regex family → inject correction).
3. **NEVER book out-of-area** (G4 blocks `book_job` at the seam).
4. **NEVER hang up** without the first-lead alert having fired (G2) and "Anything else?" asked (G9/G11).
5. **NEVER promise** a specific tradie, exact on-site time (only windows), or same-day guarantee. Regex → inject correction.
6. **NEVER end mid-booking** (G11).
7. **NEVER exceed turn budget silently** (G10 → FALLBACK).
8. **Single goodbye / single "anything else?"** (G9; idempotent close flag in FSM).

---

## 9. Data layer — the eval + conversation-intelligence moat

Today `voice_calls` (`store.py:89-102`) stores only call_sid/phone/close_reason and `voice_transcripts` (`store.py:103-117`) is transcript-only — no structured lead fields, no state path. Add **two tables** inside `configure()` (`store.py:25-117`), using the existing additive `ALTER TABLE` migration pattern (`store.py:56-64`).

### 9a. `voice_call_states` — one row per call, written incrementally by the FSM

```sql
CREATE TABLE IF NOT EXISTS voice_call_states (
    call_sid              TEXT PRIMARY KEY REFERENCES voice_calls(call_sid),
    tenant_id             TEXT NOT NULL,
    phone                 TEXT NOT NULL,
    state_path            TEXT NOT NULL,        -- JSON array of {ts, from, to, trigger}
    current_state         TEXT NOT NULL,
    drop_point            TEXT,                 -- state at hangup
    triage                TEXT,                 -- emergency|bookable|quote_first|callback|not_a_job
    urgency               TEXT,
    job_type              TEXT,
    suburb_raw            TEXT,
    suburb_canonical      TEXT,                 -- from check_service_area (G5)
    area_status           TEXT,                 -- in_area|confirm|out_of_area|unknown
    area_confirmed        INTEGER DEFAULT 0,    -- G4
    offered_two_windows   INTEGER DEFAULT 0,    -- G6
    agreement             TEXT,                 -- yes|no|unsure (G7)
    booked                INTEGER DEFAULT 0,
    booking_window        TEXT,
    booking_start_iso     TEXT,
    booking_end_iso       TEXT,
    first_lead_alert_fired INTEGER DEFAULT 0,   -- G2 evidence
    emergency_force_fired INTEGER DEFAULT 0,    -- G3 evidence
    guardrail_flags       TEXT,                 -- JSON array of violation tags
    turns                 INTEGER DEFAULT 0,
    close_reason          TEXT,
    created_at            TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at            TEXT NOT NULL DEFAULT (datetime('now'))
);
```

Also add additive columns to `voice_calls` (`suburb_canonical, triage, booked, drop_point`) so the dashboard / `list_leads` surfaces voice-captured fields next to SMS ones.

### 9b. `voice_gate_log` — the eval corpus (ship on day 1)

```sql
CREATE TABLE IF NOT EXISTS voice_gate_log (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    call_sid            TEXT NOT NULL,
    ts                  TEXT NOT NULL DEFAULT (datetime('now')),
    gate                TEXT NOT NULL,            -- G1..G11, G0, guardrail tag
    input_summary       TEXT,                     -- what was observed
    decision            TEXT NOT NULL,            -- pass|fail|force_fire|reject|suppress
    fsm_state_before    TEXT,
    fsm_state_after     TEXT,
    report_state_claim  TEXT,                     -- what the LLM claimed via report_state
    divergence_flag     INTEGER DEFAULT 0         -- 1 if FSM decision != LLM claim  <-- THE moat signal
);
```

**The `divergence_flag` is the whole point.** It's the dataset that (a) proves the FSM earns its keep vs prompt-only, and (b) is the conversation-intelligence asset competitors can't rent. `goal_loop.py`'s eval harness already reads a JSON scorecard — point it at these tables.

Add `save_voice_state(call_sid, fsm_snapshot)` and `log_gate(call_sid, gate, decision, **fields)` to `store.py` (same style as `append_voice_transcript`, `store.py:310-312`).

---

## 10. Code anchors — exactly what changes (verified line numbers)

| File | Change | Lines |
|---|---|---|
| **NEW `call_state.py`** (~250 lines) | `CallState` enum, `LeadCapture` dataclass, `CallFSM` (pure, no I/O), regex banks. Mirror `goal_loop.decide()` purity (`goal_loop.py:87-96`, tested in `tests/test_goal_loop.py`). | new |
| **`voice_server.py`** (~40 lines) | Instantiate `fsm` in `voice_stream` next to `actions = _new_call_actions()` (line **861**). Add `fsm` param to `_deepgram_to_twilio` (sig at **939**) and `_run_function` (sig at **744**). Call `fsm.observe(role, content)` in the `ConversationText` branch (**1006-1025**). Gate at `_run_function` (**744-755**). Force-flush `LeadCapture` + set `drop_point` in `finally` (**910-918**), substituting a richer line for the `"No extra details captured"` fallback in `_format_owner_summary` (**695-698**). | see left |
| **`voice_server.py`** | Append emergency keywords in `_listen_keyterms` (**517-532**). Add a `gate_nudge_count` so gate-nudges don't burn `idle["reprompt_count"]` (**276**). | 517-532, 276 |
| **`voice_engine.py`** (~20 lines) | Add `report_state` tool to `TOOLS` (after **254**). Add one line to the "Taking actions" block (**118-133**): *"Call `report_state` every turn, before any other action, with what you've captured and what you intend next. The server approves or corrects your next step."* Update the emergency prose (**63-68**) to the two-tier wording. | 63-68, 118-133, 254 |
| **`store.py`** (~30 lines) | Two new tables + additive `voice_calls` columns inside `configure()` (**25-117**), same pattern as **56-64**. Add `save_voice_state`, `log_gate`. | 25-117 |
| **`gcal.py`** | Add a `free_busy(...)` read (currently write-only). | new method |
| **`goal_loop.py`** | Add `report_state` + `CallFSM`/`CallState`/`LeadCapture` to the FROZEN INTERFACE note (**221-225**) so the auto-fixer can't rename them. | 221-225 |

**Preserved (do not rewrite):** the Deepgram bridge, `_flush_post_call_actions`, `check_service_area`, `_roll_to_future`, the lean `VOICE_MODE` prompt, the 4 existing tools' behavior, the post-call queue.

---

## 11. Deterministic emergency handling (the part that must actually be safe)

Because there is **no mid-call force-speak primitive** (§2 caveat), the *guaranteed-deterministic* emergency actions are **code-side**, not spoken:

1. **Force-fire `alert_owner('emergency')`** into the `actions` queue (code-side, guaranteed) — the owner is ALWAYS paged and can call 000 / call the caller back. This is the real backstop.
2. **Send a deterministic safety SMS to the caller** via `twilio_io.send_sms` (`voice_server.py:716`) — guaranteed delivery, doesn't depend on the LLM phrasing it or the caller staying on the line:
   - Tier 2 (gas/medical): *"If this is a gas or medical emergency, call 000 now. For a gas leak, don't switch anything on or off and leave it to the fire brigade. {owner} from {business} has been alerted and is calling you back."*
   - Tier 1 (electrical): *"{owner} from {business} has been alerted and is calling you straight away. If there's any fire or smoke, call 000 now and get well clear."*
3. **Best-effort spoken line** via `_inject_agent_message` (`voice_server.py:272-285`) with the hard scripted instruction — the LLM usually honors it, but it is NOT guaranteed. Treat it as belt-and-braces, not the safety mechanism.

This is honest and strictly stronger than "bypass the LLM to speak" (which isn't possible here). The spoken line can still go wrong; the owner alert + SMS cannot.

---

## 12. `call_state.py` — module shape (pseudocode)

Mirror `goal_loop.decide()` — **pure functions, no I/O, unit-tested with canned event streams** (`tests/test_goal_loop.py` is the template). The FSM returns *directives*; `voice_server` performs the actual side-effects (keeps the FSM pure).

```python
class CallState(str, Enum):
    GREET = "greet"; INTENT = "intent"; GATHER = "gather"; SERVICE_AREA = "service_area"
    OFFER = "offer"; CONFIRM_BOOK = "confirm_book"; BOOK = "book"; CLOSE = "close"
    ESCALATE = "escalate"; FALLBACK = "fallback"; ABANDONED = "abandoned"

@dataclass
class LeadCapture:
    triage: str|None = None; urgency: str|None = None; job_type: str|None = None
    suburb_raw: str|None = None; suburb_canonical: str|None = None
    area_status: str|None = None; area_confirmed: bool = False
    offered_two_windows: bool = False; offered_windows: list = field(default_factory=list)
    agreement: str|None = None; turns_per_state: dict = field(default_factory=dict)
    first_lead_alert_fired: bool = False; emergency_force_fired: bool = False
    guardrail_flags: list = field(default_factory=list)

@dataclass
class Directive:                 # returned by observe(); executed by voice_server
    op: str                      # "alert" | "inject" | "sms" | "log_gate"
    payload: dict

class CallFSM:
    def __init__(self, tenant: dict, caller: str): ...
    def observe(self, role: str, content: str) -> list[Directive]:
        """Called for every ConversationText. Runs G3 scan, G6/G7/G9 regexes,
        G2 first-lead check, G10 budget. Returns side-effect directives.
        This is where emergency force-fire + safety SMS directives originate."""
    def on_report_state(self, args: dict) -> str:
        """Returns the JSON instruction string (mirror _service_area_result shape).
        Reconciles the LLM's claim against observed truth; logs divergence_flag."""
    def on_tool_result(self, name: str, args: dict) -> str:
        """Called from _run_function for book_job/end_call gating."""
    def can_book(self) -> bool: ...        # G4 & G5 & G7 & G8
    def can_close(self) -> bool: ...       # G2 & G9 & G11
    def close_block_reason(self) -> str: ...
    def close_instruction(self) -> str: ...
    def commit_book(self, window): ...
    def snapshot(self) -> dict:            # -> save_voice_state()
    @property
    def drop_point(self) -> CallState: ...
```

Regex banks (module-level): `EMERGENCY_TIER1`, `EMERGENCY_TIER2`, `AGREEMENT_AFFIRMATIVE`, `AGREEMENT_NEGATION`, `AGREEMENT_AMENDMENT`, `PRICING`, `NOT_A_JOB`, `PLACE_HINT`, plus an accent-robust matcher (stemming + Levenshtein) for emergencies.

---

## 13. `report_state` response shape (mirror `_service_area_result`)

The tool result returned to the LLM is a JSON string with an `instruction` field — exactly the proven pattern (`voice_server.py:447-469`):

```jsonc
{"approved": true,  "current_state": "service_area", "next_state": "offer",     "reason": "area confirmed", "instruction": ""}
{"approved": false, "current_state": "service_area", "next_state": "service_area","reason": "area not confirmed", "instruction": "Ask: Is that around Wollongong and the Illawarra?"}
{"approved": false, "current_state": "confirm_book", "next_state": "book",       "reason": "booking pending", "instruction": "Call book_job for the agreed window, then close."}
```

---

## 14. Build order (ship the log first — you can't improve what you can't measure)

1. **Day 1 — observability:** `voice_call_states` + `voice_gate_log` tables, `save_voice_state` / `log_gate`, and a thin `observe()` that just logs (no gating yet). Run it shadow-mode on live calls for a week. **The `divergence_flag` corpus starts accumulating immediately.**
2. **Safety tier:** G3 two-tier matcher + accent robustness + `_listen_keyterms` keywords + force-fire owner alert + deterministic SMS (§11).
3. **Revenue gates:** G2 (first-lead), G7 (agreement-before-book), G11 (no-hangup-before-booking) — these directly fix silent-lead-loss and lost-booking.
4. **Hygiene:** G0 (not_a_job), spam screen, abusive/disengage, budget de-coupling.
5. **Polish:** availability modeling (gcal free/busy for G6/G8), suburb echo, private-number handling.

Each tier is independently shippable and independently evaluable against the gate log.

---

## 15. Non-goals & residual risk (what this CANNOT guarantee — be honest with clients)

- **Cannot prevent on-air hallucination.** Streaming-to-TTS means price/capability/ETA errors are spoken before any gate can retract (§2). Best-effort detection + eval logging only. True prevention would need a non-streaming confirm step before TTS — a future, larger change.
- **Emergency safety rests on code-side actions** (owner alert + SMS), not a guaranteed spoken line. The spoken emergency line is best-effort.
- **`report_state` will be dropped on some turns.** Every gate fires on transcript observation; `report_state` is logging/hint only.
- **The FSM object doesn't exist yet.** Threading it through the asyncio WebSocket bridge (`voice_stream` / `_deepgram_to_twilio`, `voice_server.py:843-940`) with correct turn-boundary semantics is the real implementation risk and is the bulk of the ~250 lines.
- **Out of scope:** the SMS path, the dormant self-hosted `stream_voice_turn`, multi-tenancy plumbing (that's the Vapi-trigger discussion, separate).

---

## 16. Testing

Mirror `tests/test_goal_loop.py`: pure functions, canned event streams, no network.
- Feed recorded call transcripts (you have `voice_transcripts`) through `CallFSM.observe()` and assert state paths + that G2/G3/G7/G11 fire correctly.
- Assert `can_book()`/`can_close()` on canned sequences.
- Assert the accent-robust matcher fires on "boning smell", "smell gas", "live wire" variants.
- Assert `divergence_flag` flips when a canned `report_state` claim disagrees with observed truth.
- Red-team scenarios as tests: gas leak, wrong number, robocaller "yes", "yeah nah", hangup mid-booking, out-of-area.

---

## 17. Decision log

Log the build-vs-stay decision and this spec in `decisions/log.md` once implementation starts.

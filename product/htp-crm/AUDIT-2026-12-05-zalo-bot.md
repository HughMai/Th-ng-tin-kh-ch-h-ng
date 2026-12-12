# Zalo work bot: reliability audit (2026-12-05)

Scope: `zalo-bot/bot.js`, the bot-facing routes in `app.py` (`/bot/inbound`, `/bot/digest`, `/bot/sla`, `_bot_send*`, `_bot_health`), `messenger.py`, `docker-compose.yml`, `ZALO-BOT-PLAN.md`, and the bot/zalo smoke tests. The review was read-only. Nothing touched Zalo or the VPS.

The question: what makes the bot stop or misbehave without anyone noticing?

## Top fixes (smallest change, biggest silent-failure risk removed)

1. **Stop deleting `creds.json` on any login error** (`bot.js:315-317`). A DNS or network blip at container start throws, the code treats it as "session rejected", deletes the saved session and waits for a QR scan nobody knows about. Fix: on a failed `zalo.login(credentials)`, keep the file and `scheduleReconnect()`. Clear the creds only after N consecutive failures, or only when Hughie presses a "đăng nhập lại" button.
2. **Alert when the bot is logged out.** No process watches `/health`. `loggedIn:false, awaitingQR:true` shows up only if someone opens `/zalo`. Fix: the bot already loads `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` from the shared `.env`, so one `fetch` to Telegram where `connect()` sets `awaitingQR = true` (once per outage) tells Hughie to scan. For a dead container, add a CRM-side check that alerts when the bot's every-minute `/bot/sla` poll stops (see H2).
3. **`_bot_send` drops messages without a trace** (`app.py:2603-2609`). It ignores the HTTP status (503 "bot not ready", 500 "Zalo send failed") and swallows every exception. That includes `_new_order_ping` (`app.py:2952`), the instant "new đơn to xưởng" push. Fix: check `r.ok`. On failure, `print(...)` (so it lands in `docker logs`) and call `_telegram(f"Zalo bot không gửi được: {text[:200]}")`. Telegram works when Zalo is down.
4. **Morning digest can spam or duplicate** (`bot.js:250-280`). There is no in-flight guard, and `lastDigestDate` is saved only after every message has gone out. Message k fails → the next minute resends messages 1..k-1, every minute, all day. A slow CRM → overlapping ticks → the whole digest goes out 2-5 times. Fix: a module-level `digestBusy` flag, and save `lastDigestDate` right after `crmGet` succeeds (at-most-once; "viec" and the /zalo "Gửi" button are the manual fallback).
5. **`xong N` can close the wrong order** (`store.py:2156-2178`, `app.py:2873-2881`). Every "viec" renumbers today's board. Someone reading the pinned morning message types `xong 3` after a renumber, and a different order gets marked SẢN XUẤT XONG. Fix: make `save_digest` keep existing numbers for the day and append new orders at the end. Never renumber within a day.
6. **No timeout on the bot's CRM calls** (`bot.js:138-154`). They inherit undici's 300 s defaults. Fix: add `signal: AbortSignal.timeout(10_000)` to both `fetch` calls (Node 20 has it).
7. **Normalize inbound text to NFC** (`app.py:2967`). `text = unicodedata.normalize("NFC", ...)`. Without it, "việc" typed in NFD (some phone keyboards and old Unikey/VNI tổ-hợp setups) gets no reply at all.

## Findings by severity

Format: location, failure scenario, minimal fix, status. CONFIRMED means proven by code reading plus a probe or test. SUSPECTED means it depends on zca-js/Zalo behaviour that can't be checked offline.

### HIGH

**H1. One network blip at login wipes the Zalo session.** `zalo-bot/bot.js:313-320`
- Scenario: the VPS reboots, or Docker DNS isn't up yet, or Zalo returns a 5xx. `zalo.login(credentials)` throws, and the catch-all treats every error as "session rejected": `clearCredentials()` deletes `creds.json` and `loginQR()` starts. The bot now loops through fresh QR codes until Hughie happens to open `/zalo` and scan one. Until then the group gets no new-order pings, no digest and no replies to `viec`/`xong`. F11 makes it worse: a crash plus a restart during the same outage takes the same path.
- Fix: in the inner catch, log and `scheduleReconnect(); return;` while keeping the file. Fall back to QR only after something like 5 consecutive failures, or let a button on `/zalo` trigger it.
- Status: **CONFIRMED** (code path. Whether zca-js login throws on a fetch/DNS failure was not run offline, but it makes HTTP calls with no internal catch-and-retry visible here).

**H2. Nobody is told when the bot is down or waiting for a QR.** `bot.js:374-378`, `app.py:2485-2487, 2748-2756`, `views.py:4351`, `docker-compose.yml:36-65`
- Scenario: logged out, banned, kicked, or the container crash-looping. `/health` returns HTTP 200 with `loggedIn:false`, compose has no `healthcheck:`, and the only consumer of `/health` is the `/zalo` admin page render. ZALO-BOT-PLAN.md:271 says as much ("/zalo shows the warning"). The family only notices when the group goes quiet.
- Fix (smallest): the bot loads the same `.env` as the CRM (`env_file: .env`), and that file defines `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` (`.env.example:62-63`). Where `connect()` sets `state.awaitingQR = true` and in `onClosed`, send one Telegram per outage straight from bot.js ("Zalo bot nhóm mất đăng nhập, quét QR ở crm…/zalo"). To also catch a dead or crash-looping container: the bot calls `/bot/sla` every minute even while logged out, so the CRM can record the last poll time and send `_telegram()` when it is more than 5 minutes old (needs one background loop in the CRM). A compose `healthcheck:` that fails on `loggedIn:false` only shows in `docker ps`, which nobody watches.
- Status: **CONFIRMED** (grep: `_bot_health` is used only in the `/zalo` page handler).

**H3. CRM→group pushes vanish when the bot can't send.** `app.py:2597-2609` (callers: `2952` `_new_order_ping`, the instant "đơn mới cho xưởng"; `466`, `627`, `629`, `652`, `2745` lead pings; `3155` manual digest button)
- Scenario: the bot is logged out, so `/send` returns 503. Zalo rejects the message, so it returns 500. Either way `_bot_send` never looks at the response, and `except Exception: pass` hides connection errors as well. The order is chốt in the CRM and the xưởng never hears about it. There's nothing in the CRM logs either.
- Fix: `r = requests.post(...); if not r.ok: raise RuntimeError(r.status_code)` inside the try, and in the except: `print("bot send failed", group, text[:80], e, flush=True); _telegram(f"⚠️ Zalo bot không gửi được tin vào nhóm:\n{text[:300]}")`. Telegram survives a Zalo outage. Keep the 3 s timeout. A timeout usually means the bot is still sending, so skip the Telegram alert on `requests.Timeout` to avoid false alarms.
- Status: **CONFIRMED** (code. `tests_smoke_bot_split.py` stubs `requests` and checks routing only, not failure handling).

**H4. A partial digest failure resends the start of the digest every minute; a slow CRM duplicates the whole digest.** `bot.js:250-280`, `351`
- Scenario A: message k of the morning digest fails (rate limit, a message too long, a Zalo hiccup). The catch logs, `lastDigestDate` is not saved, and one minute later `digestTick` refetches and resends messages 1..k-1. If k keeps failing, that repeats every minute until midnight. That spams the group and pushes Hughie's own account toward a Zalo rate-limit or ban.
- Scenario B: `setInterval(digestTick, 60_000)` has no in-flight guard. If `crmGet("/bot/digest")` takes more than 60 s (no timeout, see H6) or the sends take more than 60 s, the next tick starts with `lastDigestDate` still unset, and the full digest goes out twice or more.
- Fix: `let digestBusy = false;` then at the top `if (digestBusy) return; digestBusy = true;` and `finally { digestBusy = false; }`. Set `lastDigestDate = todayStr; saveLastDigestDate(todayStr);` right after `crmGet` succeeds, before sending (at-most-once). On a send failure, log it. The family can type `viec`.
- Status: **CONFIRMED** (code reading. Not executed: zca-js can't run offline).

**H5. A stale board number closes the wrong order.** `store.py:2156-2178` (`save_digest` deletes and renumbers), `app.py:2873-2881` (every `viec`/digest re-saves), `app.py:2981-3000`
- Scenario: the 07:30 board (pinned, one message per job) says #3 = order X. Someone finishes #1 and types `viec`. The bot's own reply tells them to ("Còn N hạng mục — gõ: viec để xem bảng mới"), so this happens every day. The board renumbers, and #3 is now order Z. Another thợ, still reading the pinned morning message, types `xong 3`, and order Z is marked SẢN XUẤT XONG and moved to `dang_san_xuat`. Order X stays pending. The stage guard only stops double-closing. The reply names the customer, which is the only clue. There's no undo from Zalo.
- Fix: don't renumber within a day. In `save_digest`, keep today's existing `(item_no → order_id)` rows and append only new order ids with `max(item_no)+1`, and do the same for sub-items. Finished jobs keep their number and get "đã xong rồi" on a repeat.
- Status: **CONFIRMED** (probe on a throwaway temp DB, `scratchpad/zalobot/probe_renumber.py`: board `[101,102,103,104]`, then `[102,103,104]` after #1 is done, and `get_digest_order(d, 3)` goes 103 → 104).

**H6. No timeout on the bot's CRM calls.** `bot.js:138-154` (also the `BOT_URL/send` forward at `198-203`)
- Scenario: the CRM hangs (SQLite lock, a slow PDF build, the container restarting). Node's fetch (undici) waits up to its 300 s header/body defaults. Inbound replies come minutes late or not at all, digest ticks overlap (H4-B), and SLA ticks pile up.
- Fix: add `signal: AbortSignal.timeout(10_000)` to each `fetch` (built into Node 20).
- Status: **CONFIRMED** (code. Undici defaults per Node 20 docs).

**H7. A thợ's message is dropped when the CRM fails or the bot is reconnecting.** `bot.js:230-247`, `336-342`
- Scenario: `crmPost("/bot/inbound")` throws (CRM down, 500, timeout). The bot logs `inbound forward failed: CRM /bot/inbound -> 500` and the thợ gets no reply. The log line has no text, uid or threadId, so the message can't be reconstructed later. Messages sent during the 60 s reconnect gap or a QR wait are never replayed (no history catch-up in bot.js).
- Fix: in the catch, `log("inbound failed", message.threadId, message.data.uidFrom, JSON.stringify(message.data.content).slice(0,120), e.message)` and `sendGroup("⚠️ CRM đang lỗi, chưa ghi được. Nhắn lại sau ít phút nha.", message.threadId).catch(() => {})`. The thợ then knows to retry. `xong` is idempotent server-side, so a retry is safe.
- Status: **CONFIRMED** (code).

### MEDIUM

**M1. Vietnamese NFD input and trailing punctuation get silence.** `app.py:2967-2975, 3016, 3020`
- Scenario: the literal `"việc"` in the source is NFC (U+1EC7). Some keyboards and old Unikey/VNI "tổ hợp" setups send decomposed text. `low in ("viec","việc")` fails, `/bot/inbound` returns `{}`, and there's no reply at all. Same for `"viec."`, `"viec 👍"`, and a leading zero-width space. `xong` commands with junk (`"xong 3."`, `"xong 3 ✅"`) at least fall through to the help text, so they aren't silent.
- Probe (scratchpad): NFC→match, NFD→**no match**, `"viec."`→no match, `"xong ３"` (fullwidth)→match, `"xong 3."`→help text.
- Fix: `text = unicodedata.normalize("NFC", payload.get("text") or "").strip().rstrip(".!?… ")` (store.py already imports `unicodedata`).
- Status: **CONFIRMED** (probe).

**M2. A listener `error` without `closed` leaves a deaf bot that reports loggedIn.** `bot.js:343-345`
- Scenario: ZALO-BOT-PLAN.md:119-120 specifies a retry on listener `error`/`closed`, but the code only logs on `error`. If zca-js emits error without close (websocket ping failure, half-open TCP), `/health` shows loggedIn and nothing arrives. `lastEventAt` can't serve as a watchdog alone, because the group can go quiet for hours.
- Fix: in `onError`, `try { listener.stop(); } catch {}` then `scheduleReconnect()`. Stop first, or two listeners will double-process every message.
- Status: **SUSPECTED** (depends on zca-js listener semantics).

**M3. Hughie's own Zalo now hosts the listener (since 30/11), and Zalo allows one web listener per account.** `docker-compose.yml:34-42`, `bot.js:339-342`
- Scenario: by zca-js's account (I didn't re-check the README offline, since there is no `node_modules` here), opening Zalo Web on the same account stops the bot's listener. The bot reconnects 60 s later and may kick his browser session back, so the two flap and messages are missed in the gaps. `onClosed` doesn't log the close code or reason, so this can't be told apart from a network drop.
- Fix: `listener.onClosed((code, reason) => log("listener closed", code, reason))`. Tell Hughie to use the phone app, or Zalo PC if it doesn't conflict, instead of chat.zalo.me.
- Status: **SUSPECTED** (upstream behaviour, not checkable offline).

**M4. No `unhandledRejection` handler. Node 20 crashes on one.** `bot.js` (whole file), e.g. `291` (`saveToFile(...).then(...)` with no `.catch`), `334` (`saveCredentials` throwing after login inside the un-caught `connect()` promise)
- Scenario: a stray rejection from zca-js internals or a failed QR save kills the process. `restart: unless-stopped` brings it back, but each restart is a fresh login, and with H1 a restart during a network blip wipes the session.
- Fix: fix H1 first. Then `process.on("unhandledRejection", (e) => log("unhandled rejection:", e?.stack || e));` keeps it logged and alive, since the reconnect state machine already handles recovery. Add `.catch(log)` at `291`.
- Status: **CONFIRMED** (no handler. Node ≥15 default is throw).

**M5. Unpinned zca-js, no lockfile.** `zalo-bot/package.json` (`"zca-js": "^2.0.0"`), `zalo-bot/Dockerfile` (`npm install`, no `package-lock.json` in `zalo-bot/`)
- Scenario: zca-js is an unofficial reverse-engineered client that changes often. Any `docker compose build` (even one for an unrelated CRM change, if someone runs `--build` on all services) can pull a new 2.x with different login or listener behaviour, and the bot breaks after a deploy that never touched it.
- Fix: commit `package-lock.json` and switch to `npm ci`, or pin an exact version.
- Status: **CONFIRMED**.

**M6. Logs can't answer "did the bot see this message?"** `bot.js:230-247`, `app.py:2597-2609`, `docker-compose.yml`
- Successful inbound and outbound are never logged. Failures log without text, uid or thread. The Python side logs nothing. There's no `logging:` rotation in compose, and `sla tick failed` logs every minute during a CRM outage, so the default json-file driver grows without bound.
- Fix: one `log("in", threadId, uid, text.slice(0,80))` per group message and one `log("out", threadId, text.slice(0,40))` per send. Add `logging: {driver: json-file, options: {max-size: "10m", max-file: "3"}}` to the services.
- Status: **CONFIRMED**.

**M7. SLA group alerts are used up while the bot is logged out.** `bot.js:356-366`, `app.py:3053-3070`, `store.py:3283+`
- Scenario: `/bot/sla` increments `sla_alert_count`/`last_sla_alert_at` on every poll. The bot polls even while logged out, then drops the texts at line 359. The same happens if `sendGroup` throws. All three owner alerts can be lost. The 15-minute Telegram escalation still fires, by design.
- Fix: skip the poll while `!state.loggedIn` (the Telegram escalation then waits for the bot, which is worse), or accept it and rely on H2's alert. Recommend leaving the code and doing H2.
- Status: **CONFIRMED** (by design. Listed so it isn't a surprise).

### LOW

- **L1. Non-atomic `creds.json` write.** `bot.js:90-97`. A crash mid-write corrupts the JSON, `loadCredentials` returns null, and the bot asks for a QR. Credentials are also saved only at login, so if Zalo rotates cookies mid-session the file goes stale. Fix: write to `creds.json.tmp` and `fs.renameSync` it. SUSPECTED (rotation).
- **L2. Long digest blocks.** One job with many hạng mục could exceed Zalo's per-message limit, and the failure then feeds the H4 loop. SUSPECTED (limit not verified).
- **L3. `/bot/inbound` is `async def` running sync SQLite plus digest building on the event loop.** `app.py:2961`. It blocks other CRM requests for its duration. Low with a small DB.
- **L4. Bot token comparison uses `!==`.** `bot.js:397, 431, 468, 514`. Not constant-time, but internal network only. Python uses `compare_digest` (good). `GET /qr` on the bot has no token (`bot.js:380`). Any container on the shared `caddy_shared` network could fetch the login QR while `awaitingQR` and scan it into Hughie's Zalo. Fix: same token check as `/send`. The CRM proxy at `app.py:3144` would need to send the header.
- **L5. Zalo session dirs aren't git-ignored.** `data-bot/` and `data-bot-group/` hold Hughie's Zalo session cookies. They're in `.dockerignore` but not in `product/htp-crm/.gitignore` (`git check-ignore` reports "not ignored"). Harmless while they exist only on the VPS. Add both lines before a backup pull ever lands them locally.
- **L6. Python-side HTTP timeouts are fine.** Every `requests` call has one: `app.py` 2607 (3 s), 2629 (10 s), 2678 (90 s), 2752 (1.5 s), 3080 (5 s), 3144 (3 s); `messenger.py` 127 (5 s), 148 (30 s); `zalo_client.py` 52/68/100 (15 s). `messenger.py` (Facebook, not Zalo) returns False on error, and the caller posts a group warning (`app.py:652`). No issue.

### Tests run
- I ran every `tests_smoke*.py` that matches `bot|zalo` (35 files) as plain scripts with `product/htp-crm/.venv`, since the global Python has no fastapi/pytest: **35/35 PASS**.
- Coverage gap: `bot.js` has no tests at all. The Python tests stub `requests` and check routing and the `/zalo` page only. None cover a 503/500 from the bot, a CRM timeout, NFD text, renumbering, or the digest retry, so the problems above all pass today. Cheapest additions: a store test for H5 (a version of the probe above), and a `/bot/inbound` test posting `unicodedata.normalize("NFD","việc")` for M1.

### Already handled well (don't break these)
- The digest date persists across restarts (`bot.js:107-126`), so there's no double digest per redeploy.
- `xong N` / `xong N.M` are idempotent server-side (stage and `made_at` guards).
- Non-text group messages (images, stickers) are ignored at `bot.js:215`. Replies/quotes still carry string `content`, so `xong 3` sent as a reply works.
- `ownPosts` stops the self-listening group role from reading its own posts back.
- The Telegram escalation sits on the CRM side, so it works with Zalo down.


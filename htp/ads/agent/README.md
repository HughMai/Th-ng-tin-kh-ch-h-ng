# HTP Google Ads: daily review agent

A free replacement for a paid "Google Ads agent". Every evening (20:00–21:00) it reads the HTP account
(`214-275-7239`) and posts one report on that day to the **📣 Google Ads** topic of the HTP agency
Telegram group:

- **🛑 Stop paying for:** search terms that can't become customers (jobs, DIY, second-hand,
  other cities, other products, competitors), with a paste-ready negative list.
- **⭐ Add as keywords:** search terms that brought a lead but aren't keywords yet, plus
  high-intent terms the AI spots. **🎯** flags any term with 3+ leads as worth its own page.
- **🤔 Your call:** brands, dealer enquiries, and relevant terms that cost a lead's worth
  with no lead. A person decides these; they are never blocked automatically.
- **💰 Budget:** pace against the 6,6tr₫/month cap (VAT incl.; was 5tr₫ until 15/11), scale / hold / pause per campaign, any
  ad group taking over half the spend.
- **📞 Taps by page:** for each landing page, its clicks and cost, and its call, Zalo and form
  taps on separate counts. A last line gives taps on the call button in the ad itself. A page
  outside `/lp` shows its last click date, with a 🚩 if it got clicks after the 12/11 switch.
- **🔗 Where ads land now:** every serving ad and sitelink (ad group, campaign and account level),
  read live from the account. Any that doesn't open an `/lp` page is named with its campaign and
  ad group. This is the live answer; the CSVs in `htp/ads/` are the old import plan.
- **🔧 Keywords:** spend with no lead, policy review status, weak Quality Score parts.

The ads stop at 19:00, so the evening report covers the same day (since 09/12; before that it ran at
07:00 on the day before). Google's numbers can lag up to 3 hours, so the day's last clicks or leads may
only show up in the next evening's 7- and 28-day totals.

Claude's read (the second message) opens with the **word rollup**:

- **🧱 Block words:** a word that only ever appears in junk terms (e.g. a competitor's name).
  Paste it once as a phrase negative instead of one exact negative per term.
- **🤔 One answer each:** a word behind many "your call" terms (e.g. `xingfa` in 50 terms),
  with what one answer settles and the negative to add if the answer is no.
- **⭐ Words buyers use:** a word in 2+ buyer terms that none of your keywords has yet.

**It changes nothing** unless you set `APPLY_NEGATIVES: true`. Even then it only adds
exact-match campaign negatives, at most 10 a day. Budgets, bids, keywords and ads are never
touched.

**Cost: ₫0 extra.** Google Ads Scripts are free. The AI check runs on the Claude
subscription already on the VPS (see below).

| File | What it is |
|---|---|
| `daily-review.js` | The script. Source of truth: edit here, test, then re-paste into Google Ads |
| `test_daily_review.mjs` | 26 tests on fake account data. `node htp/ads/agent/test_daily_review.mjs` (add `--show` to print a sample report) |
| `vps/` | The Claude check on the VPS: `intake.py` (container), `review.py` + systemd units (host). Tests: `python -I htp/ads/agent/vps/test_vps.py` |

## The AI check: Claude on the subscription

```
Google Ads script ──20:00─► Telegram: rules report
        │
        └─ open search terms ──► https://ads.187-77-133-39.sslip.io/intake  (Bearer token)
                                   └─ ads-intake container writes /opt/ads-review/spool/inbox/*.json
                                        └─ ads-review.path → review.py → claude -p (Sonnet, no tools)
                                             └─ Telegram: "🤖 Claude's read", about a minute later
```

- **Spend for the scorecard:** the payload also carries `spend` (`day` = the payload's date, `d7`,
  `mtd`, before VAT) from the account totals. `intake.py` stores it as is; `agents/scorecard/scorecard.py`
  reads `d7` from the newest payload dated in each week (Sunday's, or the last earlier one when Sunday
  had no open terms). Live once this script is pasted into Google Ads (09/12/2026).
- **Subscription, not API:** `review.py` calls the Claude Code CLI with the long-lived
  `setup-token` in `/root/.claude-roll.env`, the same one `claude-roll` and `claude-worker` use.
- **Quota:** each search term is judged once and cached in `/opt/ads-review/cache.json`, so a
  normal day is one short Sonnet call, or none. The cache resets when `BUSINESS` or
  `AD_GROUPS` in the script change.
- **Words:** each verdict carries a `key`, the 1–2 words from the term that decide it. The
  rollup groups terms by key. Before a block word or a "words buyers use" line is shown, it is
  checked against the `keywords` the script sends (enabled keywords plus terms that brought a
  lead). Verdicts cached before keys existed got theirs in one small call on 17/11, and were not re-judged.
- **Safe with strangers' text:** search terms are typed by the public, so Claude runs with
  `--tools ""` and a system prompt that treats them as data. Tested with a fake
  "ignore previous instructions" term: it was flagged as junk and changed nothing else.
- **Failure:** if the VPS or Claude is down, the rules report still arrives, followed by a
  "⚠️ Claude's read skipped" line. Files land in `/opt/ads-review/failed/`; the log is
  `/opt/ads-review/review.log`.
- **Secrets:** `INTAKE_TOKEN` in `/opt/ads-review/intake.env`; the Telegram bot token in
  `/opt/ads-review/review.env` (both mode 600). The same intake token goes in
  `CLAUDE_INTAKE_TOKEN` in the Google Ads copy only.

Redeploy after editing `vps/`: copy the changed files to `/opt/ads-review/`, then
`docker compose up -d --build` for `intake.py`; `review.py` is picked up on the next run.

## Install (10 minutes, once)

1. Open the copy with both tokens filled in (Telegram bot and Claude intake). Claude writes it
   outside the repo, so the tokens are never committed. If it's gone: `TELEGRAM_BOT_TOKEN` is
   `TELEGRAM_AGENCY_BOT_TOKEN` in `htp-agency/.env`, and `CLAUDE_INTAKE_TOKEN` is
   `INTAKE_TOKEN` in `/opt/ads-review/intake.env` on the VPS.
2. Google Ads → **Tools** (wrench) → **Bulk actions** → **Scripts** → **+** → **New script**.
3. Name it `HTP daily review`. Delete the sample code and paste the whole file.
4. **Authorize** with the Google account that owns the Ads account. Google asks for two
   things: "manage your campaigns" (every Ads script asks for this; this one only reads
   unless you turn on auto-apply) and "connect to an external service" (Telegram and Gemini).
5. **Preview.** The report lands in the 📣 Google Ads topic and in the log below the editor.
   Preview never changes the account.
6. **Save**, then in the scripts list set **Frequency → Daily, 8:00 PM – 9:00 PM** (Google picks a minute in that hour). The account time
   zone is GMT+7.

### Fallback: Gemini instead of Claude

Used only when `CLAUDE_INTAKE_TOKEN` is blank. Get a free key at
<https://aistudio.google.com/apikey> and paste it into `GEMINI_API_KEY`. The verdicts then
appear inside the main report instead of in a second message. On the free tier Google may
use what's sent to improve its products. `GEMINI_MODEL` is `gemini-flash-latest`; if the
footer says HTTP 404, set a current model from <https://ai.google.dev/gemini-api/docs/models>.

With neither set, the phrase list in `BLOCK_PHRASES` still catches the obvious junk.

### Optional: let it add negatives itself

Set `APPLY_NEGATIVES: true`. Each morning it adds up to `MAX_NEGATIVES_PER_RUN` (10) of the
🛑 terms from the main report as **exact** campaign negatives, most expensive first, and the
report says which. Claude's blocks arrive after the script has finished, so they stay
paste-by-hand. Leave auto-apply off for the first 2 weeks, so you see what gets called junk
before trusting it.

## The rules, and where they come from

| Report line | Rule | Source |
|---|---|---|
| Skipped | Term an existing negative already blocks (campaign, ad group, or a negative list linked to the campaign; exact / phrase / broad, matched literally like Google does) | — |
| 🛑 phrase match | Term contains a `BLOCK_PHRASES` phrase, with or without accents, as whole words | Shared negatives `launch/4-shared-negatives-HTP-chung.txt` + 11-10 log |
| 🛑 AI | Claude (second message) or Gemini says "block", and the term has no lead | — |
| ⭐ | Term brought ≥1 lead and isn't a keyword in that ad group | Runbook §6: promote converting terms to exact |
| 🎯 | Term brought ≥3 leads | Plan §5: build the page (ads → SEO loop) |
| 🤔 spend | Term cost ≥ the target cost per lead with no lead | Runbook §7: diagnose before pausing |
| 🚩 keyword / ad group | Spent 3× the target cost per lead with no lead | Runbook §7 |
| Scale +20–30% | 28-day CPL ≤ target on ≥10 leads and >10% of impressions lost to budget | Runbook §7 |
| Pause | CPL > 2× target on ≥10 leads, or 5× target spent for <2 leads | Runbook §7 |
| Hold | Anything else, with leads counted toward the 10 needed for a first read | Runbook §7 |
| Monthly pace | Month-to-date spend + daily budget × days left vs 5tr₫ ÷ 1.08 VAT = ₫4,63tr | 11-07 log |
| Ad-group share | One ad group took >50% of last week's spend | 11-10 log trade-off |
| 📞 Taps by page | `all_conversions` per landing page since tracking went live. Only website actions count (types `WEBPAGE`, `WEBPAGE_CODELESS`, `GOOGLE_ANALYTICS_4_CUSTOM`); Google also credits Maps "Local actions" and call-from-ad actions to the ad's page, and those are left out. Sorted by action name: `zalo` → Zalo, `call`/`gọi` → call, `form`/`submit` → form. When two actions count the same kind on one page (GA4 import plus a native tag), the larger count is used, not the sum. Fractions ("1.5 forms") are Google splitting one tap across two ad clicks. If conversion actions can't be read, the page lines are left out | Runbook §2a |
| 📞 Call button on the ad | `CALLS` and `MOBILE_CALL_TRACKING` click types. Shown only when Google records one: on 17/11 it recorded 0 since 11/11, while the call asset showed 9 "clicks" and 0 phone calls for 10–16/11 | Runbook §5 |
| 🧱 Block word | Claude's key in 2+ block terms, no other open term has it, and it is in no keyword or lead term | — |
| 🤔 One answer each | Claude's key in 2+ "unsure" terms. "nhôm xingfa" counts under "xingfa" | — |
| ⭐ Words buyers use | Claude's key in 2+ promote terms, no block term has it, and it is in no keyword | — |

Targets live in `CONFIG`: `DEFAULT_TARGET_CPL` 500.000₫ (installs, runbook §7). `Sua chua`
has none until Dad gives the repair ticket size, margin and close rate.
`CONVERSIONS_LIVE_FROM` is 2026-11-11, the GA4 import day, so lead rules ignore spend from
before Google could see leads.

## Limits

- **"Leads" are taps** (call, Zalo, form) that Google counted. The verdict is still cost per
  won job from the CRM (runbook §6).
- **Taps by page** count for the page the ad click landed on, even when the visitor tapped
  on a later page. A tap is not a call: compare with Dad's call log (runbook §5).
- It can't see the **prepaid balance**. Keep auto-reload on, or top up by hand.
- It can't tell whether a lead was **answered**. The scale rule assumes you've checked.
- Google hides low-volume search terms for privacy, so the report covers most of the spend
  but not all of it.
- If the bot token changes, re-paste it into the Google Ads copy.

# Facebook ads: `meta_daily.py`

Every morning at 07:05 it posts one report to the **📘 Facebook Ads** topic (thread 395) of
the same group:

- **Funnel, 7 days:** ad spend → Messenger chats Meta counted → threads in the Page inbox →
  phones → báo giá → chốt, and ad cost per chốt. **Replies:** how many got a person's answer,
  the median wait, how many waited over 15 min and how many are still waiting.
- **Per campaign:** yesterday and 7 days of spend, chats and cost per chat, then each ad. 🚩 when it
  is on but has no live ad, an ad is rejected or has issues, nothing was spent yesterday, or it is
  shown to the whole country. ⏰ two days before it ends. Every ad account the token sees is read,
  `FB_AD_ACCOUNT` first; another account's campaigns sit under a 🚩 (a 5/12 boost ran unseen from a
  personal account), and the funnel counts them all.
- **💬 Messenger, last 7 days:** one line per customer: when they wrote, how long until a
  person answered (🐢 over 15 min, ⏳ still waiting), the number they typed, and what the CRM
  has for them (`CRM #id`, báo giá, chốt) or "not in the CRM yet".

It reads the Page inbox through the Graph API because the CRM's `/fb/webhook` hears only people
with a role on the HTP Automation app until `pages_messaging` gets Advanced Access (App Review).
A Messenger customer reaches the CRM only when someone adds them. The report matches them by the
number they typed in the chat, or by Messenger id once the webhook works. **Read-only:** it
changes nothing in Meta or the CRM.

| Where | What |
|---|---|
| `meta_daily.py` | The script (stdlib). Source of truth: edit here, test, then `scp` to `/opt/ads-review/` |
| `test_meta_daily.py` | 29 checks on fake Meta data and a throwaway CRM. `python -I -X utf8 htp/ads/agent/test_meta_daily.py --show` |
| `/etc/cron.d/htp-meta-ads` | Report `5 0 * * *` UTC = 07:05 VN, log `/var/log/htp-meta-ads.log`. Pings `* * * * *` under `flock`, log `/var/log/htp-meta-ping.log` |
| `/opt/ads-review/meta.env` (600) | `FB_USER_TOKEN` (ads_read), `FB_PAGE_TOKEN` (the CRM's, never expires), `FB_AD_ACCOUNT`, `FB_PAGE_ID`, `CRM_DB`, `TELEGRAM_*` (agency group), `PING_BOT_TOKEN` + `PING_CHAT_ID` (@BaoBei09bot → Hughie, the CRM's `TELEGRAM_*`) |
| `/opt/ads-review/meta_ping.json` | Message ids already pinged (last 12 h), and `down` while pings fail |

**Pings (`--ping`, every minute):** each new customer message on the Page goes to Hughie's
@BaoBei09bot within a minute: name (🆕 on a first message), what they wrote, a typed number, and
a "↪ Trả lời" link that opens the chat in Meta Business Suite. Replying to the bot does not reach
the customer; the API can't message strangers until Advanced Access. Each message pings once.
The first run after a lost state file only learns what's there. Messages older than 6 h never
ping; after a long outage, the morning report still lists them. When reading the inbox fails,
the bot gets one "⚠️ Messenger pings stopped" and later one "✅ … work again", not one a minute.

Try it by hand: `ssh hermes python3 /opt/ads-review/meta_daily.py --dry-run`. If Meta refuses the
token, the report still posts with a "⚠️ … (code 190)" line. Put a new `FB_USER_TOKEN` in
`meta.env` (how to make one: the docstring of `htp/ads/meta_launch_hunonic.py`). The token
there today never expires; its data access runs to 03/2027.

Limits: "chats" are Meta's count of conversations started. The inbox lists every Messenger
thread, including people who didn't come from an ad. A Page message within 30 s of the
customer's counts as an auto-reply, not a person. Only a number typed in the chat can be
matched to the CRM; a number given on a call or on Zalo can't.

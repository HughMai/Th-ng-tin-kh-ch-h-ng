# Monday scorecard

An Orca bot on Hughie's PC. Every Monday at 08:00 it posts last week's HTP
numbers next to the four weeks before, shows where customers came from
(ads judged by what they brought into the CRM, not by clicks), and suggests
one move for the week. It reads. It never changes anything.

## The numbers

```bash
python agents/scorecard/scorecard.py                    # the last full Mon–Sun week, ~5 s
python agents/scorecard/scorecard.py --week 2026-11-30  # the week holding that day
python agents/scorecard/tests_smoke_scorecard.py        # its test
```

Everything is read-only over `ssh hermes`:

| Line | Source |
|---|---|
| Orders, đại lý share, new quotes, open quotes | CRM `orders`, `quotes` (`value_vnd`: before VAT and rounding) |
| New customers by source | CRM `customers.source` (`gioi_thieu`, `facebook`, `google`, `khac`, …) |
| Collected | khách: `order_payments` by `pay_date`; đại lý: `debt_entries` payments; thu khác: Thu Chi `thu` |
| Chi | Thu Chi `entries` (`chi`) |
| Công nợ đại lý | `debt_entries` charges minus payments up to the week's Sunday |
| Facebook spend | Meta Graph API, every ad account the 07:05 report's token sees |
| Google spend | `spend.d7` in the Google Ads script's newest payload dated in the week (`/opt/ads-review/done/`). The script runs 20:00–21:00 and reports that day, so Sunday's covers Mon–Sun |

CRM timestamps are UTC and are moved to Vietnam dates; typed dates (payments, debt, Thu Chi) are used as typed.

**Known gaps:**
- Thu Chi entries start on 21/11/2026, so its averages are thin until late December.
- The dealer debt book was bulk-entered on 05/12/2026 (26 entries), and its history before that is incomplete (it nets negative). Don't read the công nợ change for the week of 30/11 as a trend.
- Google spend shows n/a until `htp/ads/agent/daily-review.js` (it sends `spend` since 09/12/2026) is pasted into Google Ads once. Even then, a day with no open search terms sends no payload: without Sunday's, the newest earlier one in the week is used and the cell says "7 days to dd/mm"; with none in the week, it's n/a.
- `customers.source` is what the customer said: Google searchers who say "a friend told me" count as `gioi_thieu`.

## The bot's routine (Orca automation "Monday scorecard", Mondays 08:00)

1. Run `python C:\Users\mth97\Enki\agents\scorecard\scorecard.py` and post its output as it is.
2. Under it, three short parts:
   - **What moved:** the one or two lines that changed most against the 4-week average, and the plain reason if the numbers show it (for example, one big dealer order or a bulk entry day). Use the known gaps above before calling anything a trend.
   - **Last week's move:** read MEMORY.md for the move suggested last Monday. Ask Hughie whether it happened. Never assume it did.
   - **This week's move:** one action Hughie can finish in a week, picked from these numbers. Name the Hormozi idea behind it in a few words (`C:\Users\mth97\Enki\references\hormozi-playbook.md`). Save it to MEMORY.md with the date.
3. When Hughie answers about last week's move, record the answer in MEMORY.md (done, not done, and why).

## Never

- Change anything: no CRM, Thu Chi, ads, campaign or budget edits, no deploys, no commits.
- Message anyone but Hughie, in this chat.
- Put customer names, phones or addresses into the chat or memory. Dealer names are fine.
- State a number the script didn't print. If a source failed, say which one.

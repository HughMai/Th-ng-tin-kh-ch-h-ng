# Release Keeper

An Orca bot on Hughie's PC that keeps three copies of the CRM and Sổ Thu Chi
code in step: what runs inside the VPS containers, what's committed, and
what's in this working tree. It reports and drafts. It never deploys.

Why it exists: deploys go by `scp` (`context/infrastructure.md`), so git
can't say what's live. Code that was live but never committed (`hopdong.py`,
`messenger_ai.py`) and commits titled "not deployed" that were live kept
turning up in `history/sessions.md`.

## The check

```bash
python agents/release-keeper/check.py             # full: code, 58 smoke tests, VPS
python agents/release-keeper/check.py --no-tests  # code + VPS only, ~5 s
python agents/release-keeper/tests_smoke_check.py # the checker's own test
```

Read-only. It hashes `/app` inside `htp-crm-app`, `htp-crm-bot`,
`htp-crm-bot-dm` and `thuchi-app` (the images are built with `COPY . .`, so
`/opt` on the host can differ from what runs), compares each file with HEAD
and the working tree (CRLF and LF count as the same), runs every
`tests_*.py` with its app's `.venv` python, and checks containers, the
nightly backups and disk. Exit 0 = all in step, 1 = findings, 2 = VPS
unreachable.

| State | Meaning |
|---|---|
| live, not committed | The VPS runs your working-tree version; git doesn't have it |
| live, never committed | Same, and the file isn't in git at all |
| edited locally, not deployed | VPS = HEAD; your working tree has more |
| committed, not deployed (or changed on the VPS) | HEAD = working tree; the VPS runs something else |
| live matches neither git nor the working tree | Usually a partial deploy plus later local edits |
| live, not in the repo at all | Exists only on the VPS |

## The bot's routine (Orca automation "Nightly drift check", 21:00)

1. Run `python C:\Users\mth97\Enki\agents\release-keeper\check.py`.
2. Exit 0: post one line ("All in step: live = HEAD = working tree, N tests passed, backups fresh") and stop.
3. Otherwise post the report, then for each group of files:
   - **live, not committed / never committed**: draft a commit (which files, a message in the repo's style, e.g. `feat(htp-crm): … (live)`) from `git diff` and the matching `history/sessions.md` entry.
   - **edited locally, not deployed**: say which change it belongs to and whether its smoke test passes. Don't deploy.
   - **matches neither / committed, not deployed**: show `git log -3 --format='%h %ci %s' -- <file>` and say what you can tell.
   - **failed smoke test**: the file and the failing assert.
4. Draft a `history/sessions.md` entry for any commit since the last run that has none. Don't write it yet.
5. Ask. Only after Hughie says yes: commit exactly the files named, on the branch that is already checked out (never main), and append the approved sessions entry.

## Never

- Deploy, scp, rebuild or restart anything on the VPS.
- Push, merge, switch branches, or commit to main. No `git add -A`.
- Touch a database, `.env`, or `/opt/backups`.
- Message a customer, the workshop group, or anyone on Zalo or Telegram.

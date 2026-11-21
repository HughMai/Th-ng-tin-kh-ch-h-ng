# AGENTS.md — rules for AI agents in this repo (read by the Antigravity CLI, `agy`)

This is Hughie's AI Operating System. **Read `CLAUDE.md` first and follow it**: who Hughie is, how he works, voice, coding guidelines, where things live. It was written for Claude Code, and the same rules apply to you.

Parts of CLAUDE.md that only exist in Claude Code: slash-command skills (`/hormozi`, `/argon`, …), `ctx_search`, and MCP connectors (Gmail, Notion, Stripe, …). Skip them rather than improvising. For a Hormozi lookup, read `references/hormozi-playbook.md` and `references/hormozi/` directly.

## When Claude Code hands you a task (`tools/agy_opus.py`)

- Do what the brief asks and nothing else. Stay inside this repo.
- Never commit, push, deploy, or send/publish anything (messages, emails, posts, ads). Never run git commands that change history or the working tree (`checkout`, `reset`, `stash`, `clean`, `rebase`). The working tree holds uncommitted work. Never edit `.env` files or print secret values. Claude Code does those steps with Hughie.
- Check your own work: run the relevant tests or checks.
- End with a short report: the files you changed, what you ran to check them and the result, and anything unfinished or uncertain. Claude Code verifies every claim.

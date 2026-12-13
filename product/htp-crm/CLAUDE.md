# HTP CRM — Claude Code Context

**Project**: Sổ khách hàng Hưng Thành Phát — server-rendered Vietnamese CRM for the family door business
**Live**: https://crm.hungthanhphat.vn (fallback: https://crm.187-77-133-39.sslip.io)
**Stack**: FastAPI · Uvicorn · SQLite · server-rendered HTML (`views.py`) · **no JS framework**
**Repo**: this is a subdirectory of the Enki repo, not its own repo. Working branch: `htp-crm/zalo-work-bot`.

Full access map — VPS, secrets locations, Zalo bot, webhook tokens: [`htp/ACCESS.md`](../../htp/ACCESS.md) in the repo root.

---

## Commands

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt
uvicorn app:app --reload --port 8010    # local dev → http://localhost:8010
python seed_demo.py                     # DELETES the db and reseeds — LOCAL ONLY
```

Log in with `FAMILY_PASSWORD` (from `.env`). Review pages at a **390×844** viewport — the parents use phones.

### Tests

Smoke tests are `tests_smoke*.py` (39 files, one per phase/feature). Run with the venv Python and UTF-8 forced, or Vietnamese output crashes on Windows:

```bash
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke.py
```

### Deploy

Not a git push. Copy changed files to the VPS, then rebuild:

```bash
scp app.py store.py views.py root@187.77.133.39:/opt/htp-crm/
ssh root@187.77.133.39 'cd /opt/htp-crm && docker compose up -d --build'
```

Copy every changed file, not just those three — a change that adds a module
(`hopdong.py`) or a dependency (`requirements.txt`) needs those copied too, or
the rebuilt container starts and then 500s on the first request that imports it.

Non-interactive SSH from this Windows box: see [`references/vps-access.md`](../../references/vps-access.md). Full runbook: [`README.md`](README.md).

---

## Files

| File | Role |
|---|---|
| `app.py` | FastAPI routes, auth (HMAC-SHA256 session cookie, one shared family password), per-IP login throttle |
| `views.py` | All server-rendered Vietnamese HTML (132KB — the UI lives here) |
| `store.py` | SQLite data layer (89KB) |
| `baogia.py` / `pricing.py` | Multi-item quote calculator — door-model config, KH/ĐL price tables, phụ kiện theo cửa (`quote_items.phu_kien`; on orders, rows with `parent_id`); `baogia.py` also builds the báo giá .xlsx |
| `doc_draw.py` | Hình minh họa on the customer documents: one elevation per cửa (cuốn, kéo, nhôm kính cửa đi / sổ / vách / bản lề sàn / lan can) as SVG for the hóa đơn / biên nhận and PNG for the báo giá xlsx |
| `hopdong.py` | Hợp đồng kinh tế (.docx) for công ty customers — boilerplate is verbatim from the family's signed template, except one sentence in Điều 8 the paper template doesn't have: bồi thường 100% nếu sai vật tư (added on Hughie's say-so, 13/12/2026); only parties, table and money vary |
| `templates_vi.py` | Vietnamese message templates |
| `zalo_client.py` | Posts to the Zalo group bot |
| `zalo-bot/` | zca-js sidecar (container `htp-crm-bot`) — morning digest, `viec`/`xong N`, web-lead pings |
| `hoadon.py` | Hóa đơn nháp bot (service `hoadon`, own Telegram bot, long-polling): Claude Haiku reads Hughie's message or báo giá PDF → draft VAT invoice on Viettel vInvoice → its PDF back. Calls only Viettel's two draft endpoints, never issues (`tests_smoke_hoadon.py`) |

Pricing logic is documented in [`BAOGIA-PRICING-LOGIC.md`](BAOGIA-PRICING-LOGIC.md). Zalo bot locked decisions in [`ZALO-BOT-PLAN.md`](ZALO-BOT-PLAN.md).

---

## Design system

Read [`DESIGN.md`](DESIGN.md) before any visual or UI change. It is the source of truth for
*why*; `static/app.css` is the source of truth for *what* — every token lives in `:root` and
**no hex belongs outside it**. If the two disagree, `app.css` is the bug.

Hard rules: minimum 4.5:1 contrast for text on both `--paper` and `--surface`; 48px primary
tap targets (44px secondary, 42px in board cards); `tabular-nums` on every money/quantity/date
field; self-hosted fonts only, never a CDN; light mode only. Flag any code that deviates.

## Locked decisions (do not change without asking)

1. **No VND in Zalo group messages, ever.** Prices never go to the group chat — only names, phones, and job descriptions. See `ZALO-BOT-PLAN.md`.
2. **One shared family password.** No per-user accounts, no roles. 30-day sessions so the parents don't retype it. Do not "improve" this into a real auth system.
3. **No JS framework.** Server-rendered HTML by design — the parents' phones are slow and the network is worse.
4. Public routes are exactly `/yeu-cau`, `/yeu-cau/cam-on`, `/login`, `/health`. Everything else requires the family session. Adding a public route is a security decision, not a refactor.
   Server-to-server routes check a header instead: `/api/yeu-cau` (`X-Web-Token`); `/api/thu`, `/api/no`, `/api/no/tra` (`X-Thuchi-Token`, for Sổ Thu Chi). The two `/api/no` routes also refuse anything that came through Caddy (`X-Forwarded-For`), so only the Docker network reaches them — `/api/no/tra` takes money off a khách's nợ. Payments it writes carry a unique `ref` (`tests_smoke_api_no.py`).
   `/fb/webhook` is Meta's (Messenger bot, `messenger.py`): GET answers only with `FB_VERIFY_TOKEN`, every POST must carry `X-Hub-Signature-256` = HMAC-SHA256 of the raw body with `FB_APP_SECRET`, checked before parsing; unset config = 503 (`tests_smoke_messenger.py`). `/bot/*` routes (incl. `/bot/sla`, the lead callback check) take `X-Bot-Token` from the Zalo sidecar.

---

## Skill routing

When the user's request matches an available skill, invoke it via the Skill tool. When in doubt, invoke the skill.

Key routing rules:
- Product ideas/brainstorming → invoke /office-hours
- Strategy/scope → invoke /plan-ceo-review
- Architecture → invoke /plan-eng-review
- Design system/plan review → invoke /design-consultation or /plan-design-review
- Full review pipeline → invoke /autoplan
- Bugs/errors → invoke /investigate
- QA/testing site behavior → invoke /qa or /qa-only
- Code review/diff check → invoke /review
- Visual polish → invoke /design-review
- Ship/deploy/PR → invoke /ship or /land-and-deploy
- Save progress → invoke /context-save
- Resume context → invoke /context-restore
- Author a backlog-ready spec/issue → invoke /spec

### Browser targets

| Target | URL | Auth |
|---|---|---|
| Local dev | http://localhost:8010 | `FAMILY_PASSWORD` at `/login` |
| Production | https://crm.hungthanhphat.vn | same — **live family data** |

Browser skills must log in at `/login` before anything except `/yeu-cau`, `/yeu-cau/cam-on`, and `/health`. Review at **390×844** first, desktop second.

### Skill guardrails for this project

- **Point browser skills at localhost, not production.** Production is the family's live customer book — `/qa` and `/design-review` click things, submit forms, and change state. Spin up `uvicorn app:app --port 8010` and test there. Only read from production, never interact.
- **Never run `seed_demo.py` against anything but a local db.** It deletes the database.
- **`/ship` does not deploy this.** It would open a PR against the Enki repo (which also holds unrelated projects). Deployment is the scp + `docker compose up -d --build` sequence above. Use `/ship` for the commit/PR hygiene, then deploy manually.
- **`/qa` will misdetect the runtime.** It looks for `package.json` and will find `zalo-bot/package.json` — that's the Zalo sidecar, not the app. The app is Python/FastAPI; tests are the `tests_smoke*.py` scripts, not a test-runner config.
- **Vietnamese output needs `PYTHONIOENCODING=utf-8`** on Windows for any skill that shells out to Python here.
- **`/cso` and security skills**: the webhook `POST /api/yeu-cau` authenticates via the `X-Web-Token` header matching `WEB_LEAD_TOKEN`, which must equal Vercel's `CRM_WEBHOOK_TOKEN`. Rotating one without the other silently breaks website lead capture.

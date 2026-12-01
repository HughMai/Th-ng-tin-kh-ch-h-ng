# Sổ Thu Chi — Claude Code Context

**Project**: Sổ thu chi hằng ngày Hưng Thành Phát — what the family spends and takes in each day
**Live**: https://thuchi.hungthanhphat.vn (fallback: https://thuchi.187-77-133-39.sslip.io)
**Stack**: FastAPI · Uvicorn · SQLite · server-rendered HTML (`views.py`) · **no JS framework**
**Repo**: a subdirectory of the Enki repo, not its own repo.

Sibling app: [`../htp-crm`](../htp-crm/CLAUDE.md). This app reads money-in from it and writes
exactly one thing back: a khách's payment, after a person picks whose nợ it comes off (see
"Thu tiền khách" below). Full access map — VPS, secrets: [`htp/ACCESS.md`](../../htp/ACCESS.md).

---

## Commands

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt httpx
uvicorn app:app --reload --port 8011    # local dev → http://localhost:8011
```

Log in with any password from `USERS` in `.env`. Review pages at a **390×844** viewport.

### Tests

```bash
PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe tests_smoke.py
```

`tests_smoke.py` stubs the CRM feed, so it needs no live CRM. The CRM endpoints have their own
tests on the other side: `../htp-crm/tests_smoke_api_thu.py` and `tests_smoke_api_no.py`.

### Deploy

Not a git push. Same shape as the CRM — copy files to the VPS, then rebuild:

```bash
scp app.py store.py views.py root@187.77.133.39:/opt/htp-thuchi/
ssh root@187.77.133.39 'cd /opt/htp-thuchi && docker compose up -d --build'
```

Full runbook, including the CRM-side token and the Caddy block: [`README.md`](README.md).

---

## Files

| File | Role |
|---|---|
| `app.py` | FastAPI routes, per-person auth (HMAC-SHA256 session cookie), CRM money-in fetch |
| `views.py` | All server-rendered Vietnamese HTML |
| `store.py` | SQLite data layer — `entries`, plus day/month aggregation; `workers` / `attendance` / `payroll` for chấm công; `photos` for ảnh biên nhận (files in `data/anh/`) |
| `static/app.css` | "Quiet Ledger" tokens, teal variant (see [`DESIGN.md`](DESIGN.md)) |

## How the CRM link works

Money customers pay is **never stored here**. On every page render the app calls
`GET /api/thu?tu=&den=` on the CRM (`X-Thuchi-Token` header) and shows the rows badged **CRM**.

- **Read-only by design.** A wrong amount is fixed in the CRM (đơn hàng / công nợ), not here.
  Because the read is live, the fix appears on the next refresh. Never add an edit path for
  these rows, and never copy them into `entries` — that's how two books start disagreeing.
- **The CRM being down must never take the sổ down.** `crm_thu()` swallows every failure and
  returns a message the page shows inline; manual entry keeps working.
- The CRM side (`store.thu_between`) gates on `c.type = 'KH'` for order payments. That gate is
  the dealer double-count guard — a ĐL's money is counted once, from `debt_entries`. There's a
  test for it; don't "simplify" it away.

## Thu tiền khách → công nợ CRM

A khách's money is written to the CRM, **never to `entries`**, so it shows here once, as a CRM
row read back through `/api/thu`.

- Saving a Thu (`/them`) opens `/tru-no` instead of saving: the CRM's open debts
  (`GET /api/no`: KH đơn still owing + ĐL with a balance), ranked by the nội dung's words
  against name + address (`_rank_no`; same dấu beats same letters). Each card shows name, khu
  vực, SĐT's last 3 digits, the đơn, còn nợ and what's left after. The person taps "Trừ nợ" on
  the exact one and confirms; `POST /api/no/tra` writes an `order_payments` (KH, cọc or thanh
  toán) or `debt_entries` (ĐL) row. "Không phải khách nợ" saves a plain manual Thu.
- **One `ref` per payment**, made in `/them` and kept in the picker URL. The CRM's unique index
  on it turns a double tap, Back + tap, or a retry after a timeout into a no-op.
- `/api/no*` refuse anything that came through Caddy (X-Forwarded-For), so they only work over
  the Docker network: `CRM_URL` must stay `http://htp-crm-app:8000`.
- **Bớt lẻ.** A khách who sends 1.530.000đ for a 1.532.500đ đơn has paid in full. `GET /api/no`
  gives each KH đơn `du_vnd`: the payments that settle it once its tổng is rounded xuống to the
  nghìn / chục nghìn, under 10.000đ short (CRM `store.lam_tron_du`). The card then says "trả đủ
  (bớt lẻ 2.500đ)"; on "Trừ nợ" the CRM records the real 1.530.000đ and sets that đơn's Làm tròn.
  Any other short amount still shows "còn …".
- Chi never goes near the CRM. With `CRM_URL` blank (local dev, tests) Thu saves directly.

## Nói để nhập (voice)

Mic beside the amount → the phone's own speech recognition (`vi-VN`, Web Speech API) →
`GET /ngay?noi=<what was heard>` → `app._parse_noi` fills the quick form (thu/chi, số tiền,
"tiền mặt"/"chuyển khoản", nội dung) → the person taps Lưu.

The phone's engine garbles the short opening word: the live log (`docker logs thuchi-app | grep noi=`;
every voice attempt is a GET, so what the phone heard is in the access log) showed "Chi" coming back
as `Chị chỉ` and `Thi`. So the mic asks for 5 alternative readings and `_best_noi` takes the first with
a sure thu/chi and an amount; `_lead_kind` reads sound-alikes (chị, chỉ, thủ, thư) only with a number
right after, and `thi`/`tri` leave Thu/Chi **unchosen** (warning + a JS guard on submit) instead of
guessing a direction. When it still mishears, read that log before changing anything.

**With `DEEPGRAM_API_KEY` set (production), the phone's recognizer isn't used.** The mic button
carries `data-stt`; the page records (MediaRecorder; stops 1.5 s after you stop talking, on a
second tap, or at 20 s), POSTs the audio to `/nghe`, and `deepgram_listen` sends it to Deepgram
nova-3, `language=vi` (one reading: nova-3 refuses `alternatives`). Its answer goes to
`/ngay?noi=` like before. Deepgram writes amounts as words ("hai mươi lăm triệu"), which
`_say_digits` turns into digits first. Blank key → the phone's own recognizer, as above.
The key was copied from the decommissioned speed-to-lead `.env`, so Deepgram bills that account.
**It never saves by itself**: a misheard amount in a money book needs a human glance. The parser
cases live in `tests_smoke.py`; when a real phrase parses wrong, add it there first.

## Chấm công + bảng lương thợ

Tabs **Chấm công** (`/cong`) and **Lương** (`/luong`); thợ list at `/tho`. "In bảng lương"
downloads `/luong/excel?thang=` (.xlsx, A4 ngang, Thành tiền / Còn lại / Tổng as formulas so
Hughie can edit before printing); `/luong/in` is the same sheet as a browser print page.

- Three tables in `store.py`: `workers` (never deleted; `left_work` hides from chấm công),
  `attendance` (one công per thợ per day: 0, ½, 1, 1½, 2; above 1 is tăng ca), `payroll` (one
  row per thợ per month, written on Lưu bảng lương).
- **Còn lại = công × lương/ngày − ứng + tiền ăn.** **Chủ nhật is chấm 1 công** (paid, Hughie
  30/11; October's paper had 31 công for a 31-day month) but no tiền ăn. Ngày ăn = Mon–Sat
  days with công > 0 (½ counts); a thợ at every ngày làm gets **26** (`FULL_MEAL_DAYS`) in
  any month. "Tiền ăn cả tháng" (`payroll.meals_override_vnd`, blank = tự tính) replaces it.
  The test uses two rows of the October paper sheet.
- **Rates are a snapshot per month.** An unsaved month takes the thợ's latest earlier saved
  month, else the rates typed when they were added. A raise is made on the bảng lương and
  carries forward; it never rewrites a month already saved. `/tho` only edits name + nghỉ.
- An unchấm day shows everyone at 1 công; a day already chấm shows a thợ with no row at 0.
- **Lương reaches the sổ by itself** (`store.payroll_chi`): one read-only Chi "Trả lương thợ
  tháng M" on the month's last day, once that day comes, = công + tiền ăn (Tổng Cộng + ứng).
  Read live from the bảng lương like the CRM rows, **never copied into `entries`**. Ứng lives
  only on the bảng lương, so nobody types "ứng lương" into the sổ (it would count twice).

## Ảnh biên nhận

A photo of the supplier's biên nhận on its Chi, so hàng nhập can be checked against what was
paid. Optional on any manual row; CRM rows never take one.

- **Added from** the quick form ("Chụp ảnh biên nhận", Chi only: CSS `:has()` hides it for Thu,
  whose money goes to the CRM with no row here) or the Sửa page (`POST /anh/them/{entry_id}`,
  sent the moment a photo is picked). No `capture` attribute, so the phone offers the camera or
  the thư viện; `multiple` is on for a lump payment covering several biên nhận.
- **The flag:** a Chi ≥ `store.ANH_TU_VND` (500.000đ) dated from `ANH_TU_NGAY` (01/12/2026)
  with no photo shows **Thiếu biên nhận** on its row, and the month view lists every such Chi
  for the kế toán. 500k, not 1tr: the sổ already had a 900k ray nhôm purchase. It's an amount
  threshold, not a category, so locked decision #2 stands.
- **Storage:** `photos` (entry_id, file, created_by, created_at) plus the file in `data/anh/`
  (host `/opt/htp-thuchi/data/anh`). Files, not BLOBs: the nightly DB snapshot has to stay
  under Telegram's 50 MB bot cap. The file name is ours (`{entry_id}-{16 hex}.jpg`), never the
  upload's. Xoá dòng deletes its photos (rows and files); Xoá ảnh deletes one.
- **Checks:** the type comes from the first bytes (JPEG / PNG / WebP; HEIC is refused), max
  15 MB (`ANH_MAX_BYTES`). `GET /anh/{id}` sits behind the session like every route. A refused
  photo on the quick form still saves the Chi and says so (`?loi=anh`).
- **Shrunk on the phone:** `static/app.js` redraws each photo at ≤ 2000 px as a JPEG (~200 KB)
  and swaps it into the input before sending; if that fails, the original goes up.
- **FastAPI gotcha:** a file box left empty arrives as `""`, and `list[UploadFile]` 422s on it,
  which breaks every quick-form save without a photo. The routes take `list[UploadFile | str]`
  and `_save_photos` skips the strings. The test sends that empty part.
- **Backup:** `/opt/backup-local.sh` sends the photos added since its last good push to
  Telegram each night as one tar. The marker `/opt/backups/.anh-sent` only moves once Telegram
  has them, so a failed night is resent the next.

## Locked decisions (do not change without asking)

1. **One password per person** (`USERS` env), and every entry is stamped `created_by` /
   `updated_by`. This is deliberately **different** from the CRM's one-shared-family-password
   rule: the kế toán is an outsider who must not hold the CRM password, and a money book needs
   to say who wrote each line. Do not "align" this with the CRM.
2. **No categories.** Date, nội dung, số tiền, hình thức — that's the whole entry. Chosen for
   speed of entry; the month view reports totals, not a breakdown. Adding categories is a
   product decision, not a refactor.
3. **No running balance / opening balance.** Views show Thu, Chi, and Còn lại for a day or a
   month. A cumulative số dư would need perfect entry discipline from day one to stay honest.
4. **`START_DATE` hides older CRM money.** Months before the sổ started have Thu but no Chi, so
   showing them would read as profit that never existed.
5. **No JS framework**, and no Zalo integration (the CRM's "no VND in the group" rule applies
   to this data too — it's all VND).
6. Public routes are exactly `/login` and `/health`. Everything else requires a session.

## Design system

Read [`DESIGN.md`](DESIGN.md) before any visual change. It inherits htp-crm's "Quiet Ledger"
wholesale and changes exactly one thing: the brand ramp is teal, so the two apps are tellable
apart on a phone home screen. Every token lives in `:root`; **no hex belongs outside it**.

North star: **"nhập 10 giây"** — the quick-entry form is the top of the day view, opens focused
on the amount, and saves in one tap. Anything that adds a step to entry needs a real reason.

## Skill guardrails

- **Point browser skills at localhost, not production.** Production is the family's real money
  book. Run `uvicorn app:app --port 8011` and test there.
- **Vietnamese output needs `PYTHONIOENCODING=utf-8`** on Windows for anything shelling to Python.
- **`/ship` does not deploy this** — it would open a PR against the Enki repo. Deploy is the
  scp + `docker compose up -d --build` sequence above.
- `/qa` will find no `package.json`; this is Python/FastAPI and the tests are `tests_smoke.py`.

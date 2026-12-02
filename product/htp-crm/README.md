# HTP CRM — Sổ khách hàng Hưng Thành Phát

Phone-first Vietnamese CRM for the family door business (cửa cuốn / cửa kéo /
cửa nhôm kính). Digitizes the paper notebook and kills the two named leaks from
`clients/htp/discovery.md`: quotes that never get followed up, and customer
info trapped in a sổ tay.

**Stack:** FastAPI + SQLite + server-rendered Vietnamese HTML (no JS framework).
Same house pattern as `product/speed-to-lead-demo` and `product/qr-menu`.

## What it does

Home screen is **Hôm nay** — the morning to-do list, computed at read time
(no cron):

| Section | Rule |
|---|---|
| 🛠️ Việc đã hẹn | Jobs booked with **+ Thêm việc** on Hôm nay (tên, SĐT, địa chỉ, việc — sửa cửa / kiểm tra remote / sửa motor — ngày + giờ). Every open việc by ngày then giờ (Quá hẹn / Hôm nay / Ngày mai / thứ + ngày); only today's and overdue count as today's work. Stored as a `reminders` row with `due_time` and its own `dia_chi`. **Sửa · Tính tiền** opens `/viec/{id}`: edit ngày / giờ / địa chỉ / việc (tên / SĐT via the khách form), and Tính tiền makes the việc's own đơn hàng (đã giao, off Tiến độ and the Zalo group) for the remote / motor / phụ kiện / công lines and thanh toán. Xong closes it |
| 📨 Cần nhắc báo giá | Quote sent 2+ days ago with no contact; re-surfaces every 3 days after a nudge until Chốt/Mất. 5+ days old → "Lần 2" stronger template |
| ⏰ Nhắc hôm nay | Manual reminders ("gọi lại sau Tết") due today |
| ⭐ Xin đánh giá | KH order at stage **đã lắp đặt/đã giao** and installed within 14 days → ask for a Google review. The stage gate matters: an install date alone is only a plan, so a job still in the xưởng never queues a review ask |
| 🔧 Bảo trì 6 tháng | Installed 6+ months ago, warranty still live, no check-in yet |
| 🛡️ Bảo hành sắp hết | Warranty expires within 30 days |
| 💰 Công nợ cần thu | Dealer balance > 0 and no payment for 30+ days |

Hôm nay renders as a **Trello-style board**: one column per kind of work, in the
order above. Nothing is dragged here — each card carries the button that closes
its own loop and then removes itself.

Every card has **Zalo** (zalo.me deep link) and **Gọi** (tel:). Sending stays
human — the app decides *who and what*, a person taps send. Customers linked to the HTP **Zalo
OA** (see `/zalo`) also get a **📨 Gửi qua API** button that sends the same
message straight through Zalo's OA Message API instead of opening the app —
still a manual tap, just no app-switch. See `zalo_client.py`.

Tabs: Hôm nay · Khách (search folds diacritics — "hung" finds "Hùng") · Báo giá
(pipeline with value total) · Đơn hàng (warranty math) · Công nợ (append-only
dealer ledger, running balance).

Follow-up rules are constants at the top of `store.py`. Message wording lives in
`templates_vi.py` — **draft text; polish against `references/htp-review-style.md`
and set the real `GOOGLE_REVIEW_LINK` before the parents use it.**

## Báo giá calculator (multi-item quotes)

"+ Nhiều hạng mục" on the Báo giá tab starts the real price calculator, ported
from the original `customer_form/index.html` tool: pick a customer → capture
accessories/deposit/install date → add door-unit line items (Cửa Cuốn / Cửa
Kéo / Cửa Nhôm Kính) with cascading công nghệ/mẫu dropdowns and ngang×cao
dimensions. The server (`pricing.py`) authoritatively computes the price from
the same KH/ĐL dual-tier table the original tool used — the in-browser
preview is UX only, never trusted. Every mẫu in the dropdowns has a matching
table price; the manual VND fallback only kicks in for a combo the table
truly has no entry for. Line items sum into the quote's total automatically.
The old single-item "+ Thêm báo giá" (hand-typed price) still works unchanged
for quick verbal quotes to repeat customers. Full pricing logic (in
Vietnamese, for the family to reference/edit) lives in
`BAOGIA-PRICING-LOGIC.md`.

## Boards

Hôm nay and Báo giá both render as Trello-style boards at **every** width — on a
phone the columns are ~84vw and scroll-snap, so one swipe lands one list. Báo giá
is a 3-column pipeline (Đã gửi/Chốt/Mất); on desktop you can drag a card between
columns, and on touch the Đã gửi/Chốt/Mất buttons on the card do the same moves
through the same routes. The board is the only rendering of the list, so there's
no parallel mobile view to drift out of sync.

## Desktop shell (GHL-style)

On screens ≥900px wide the same pages grow a left sidebar nav (bottom nav
hides) and a stat-card row appears at the top of every viewport (open-pipeline
value, overdue công nợ, today's task count). Below 900px: bottom nav and the
phone-first card layout, exactly as before.

## Cài như app (PWA — iPhone / Android / máy tính)

The CRM is an installable Progressive Web App: no App Store, no download — the
live site adds itself as a full-screen app with its own icon. `manifest.webmanifest`
+ `static/sw.js` (root-scope service worker) + `static/icons/*` supply the install
criteria; the head tags live in `views.PWA_HEAD`. **Requires HTTPS** (already true
on `crm.hungthanhphat.vn`) — it will not offer to install over plain http.

Hand the family these steps once:

- **iPhone (Safari):** mở `crm.hungthanhphat.vn` → nút Chia sẻ → **Thêm vào MH chính**.
- **Android (Chrome):** mở trang → menu ⋮ → **Cài đặt ứng dụng / Thêm vào MH chính**.
- **Máy tính (Chrome/Edge):** biểu tượng cài đặt ⊕ ở thanh địa chỉ → **Cài đặt**.

After install it opens standalone (no browser bar) and every deploy updates it
automatically. The service worker caches only shell assets (CSS/JS/fonts/icons) —
never CRM pages or data — so the family always sees fresh info; offline it shows a
"mất mạng" card (`static/offline.html`). Test install on the real HTTPS domain,
not localhost.

**Cache busting is automatic — don't hand-bump anything.** `views.ASSET_V` is a
hash of `app.css` + `app.js` computed at startup; pages link
`/static/app.css?v=<hash>` and the `/sw.js` route substitutes the same hash into
the worker's cache name and precache list. New bytes ship under a new URL, so
neither the HTTP cache nor the service worker can serve a stale copy, and the
page self-heals on first load rather than waiting for the worker to update.

This replaced a manual "bump `CACHE` in `sw.js`" step, which could not actually
work: the new worker re-fetched the bare `/static/app.css` and the browser
answered from its own still-fresh HTTP cache (`max-age=86400`), repopulating the
new cache with the old file. That shipped the board redesign against pre-board
CSS on every phone but the one that happened to have a cold cache.

## Run locally

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt
cp .env.example .env        # set FAMILY_PASSWORD, SESSION_SECRET, COOKIE_INSECURE=1
python seed_demo.py          # demo data (DELETES the db — dev only!)
uvicorn app:app --reload --port 8010
```

Log in with `FAMILY_PASSWORD`. Check pages at a 390×844 viewport.

## Bulk import (paper notebook → CRM)

`/nhap` — paste one customer per line: `Tên, SĐT, KH hoặc ĐL, địa chỉ`.
Preview shows green (will add) / yellow (duplicate phone, skipped) / red
(unparseable) before anything is written. Dedupe is by normalized phone.

## Deploy (Hermes VPS — shared Caddy)

The STL Caddy owns ports 80/443 on the VPS, so this compose file has **no Caddy
of its own** — the app joins the external `caddy_shared` network.

```bash
# once, on the VPS
docker network create caddy_shared
# add `caddy_shared` to the caddy service networks in /opt/speed-to-lead/docker-compose.yml

# deploy
scp app.py store.py views.py templates_vi.py pricing.py baogia.py zalo_client.py \
    requirements.txt Dockerfile docker-compose.yml root@187.77.133.39:/opt/htp-crm/
scp -r static root@187.77.133.39:/opt/htp-crm/
# then create .env on the box
ssh root@187.77.133.39 'cd /opt/htp-crm && docker compose up -d --build'
```

Live at **`https://crm.hungthanhphat.vn`** (memorable domain added 2026-07-18,
DNS managed at tenten.vn — A record `crm -> 187.77.133.39`). Old
`https://crm.187-77-133-39.sslip.io` still works as a fallback.

Append to `/opt/caddy/Caddyfile` (back it up first):

```
crm.hungthanhphat.vn {
    reverse_proxy htp-crm-app:8000
}

crm.187-77-133-39.sslip.io {
    reverse_proxy htp-crm-app:8000
}
```

Reload Caddy with `docker exec caddy caddy reload --config
/etc/caddy/Caddyfile` (a plain `docker compose up -d` does NOT reload it — the
Caddyfile is bind-mounted so compose sees no config change), then
`curl https://crm.hungthanhphat.vn/health`.

## Messenger bot (Facebook ads → CRM)

`POST /fb/webhook` (`messenger.py`) answers people who message the Facebook Page,
e.g. from a Click-to-Messenger ad. Fixed Vietnamese replies, no LLM: a greeting with
that line's catalog page (nhôm kính / cửa cuốn / cửa kéo, picked from the ad title or
their words; the Hunonic lock and the Hunonic Wi-Fi switch get their own greetings), one more ask for a phone number,
and a thank-you when it arrives. Once anyone replies from the Page inbox, the bot stops
for that chat. Every sender becomes a `stage='lead'` card (`source=facebook`,
`customers.fb_psid`), pinged to the Khách hàng qua web group without VND, and enters
the callback loop below.

**Callback loop** (also for website leads): the bot sidecar pulls `GET /bot/sla` every
minute. From 07:30 to 21:00, a lead nobody has taken (`/leads` → Nhận lead) gets a group
alert at 5, 10 and 15 minutes. If nobody has contacted it by 15 minutes, Hughie gets
a Telegram. A reply in Messenger counts as contact.

Meta setup (once, in app "HTP Automation", which belongs to Phan Hồng's account; you
need an admin role on it):

1. Add the use case **Engage with customers on Messenger from Meta** and connect the
   Page Hưng Thành Phát Door.
2. Generate a Page token with `pages_messaging` + `pages_manage_metadata`. Use a System
   User token (Business Settings → System users, expiry Never). Add
   `pages_manage_posts` + `pages_read_engagement` so the same token also works for
   `htp/content-machine/publish.py`.
3. Webhooks: **done 24/11 through the Graph API with the app token**
   (`POST /{app-id}/subscriptions`, no login). The callback is
   `https://crm.187-77-133-39.sslip.io/fb/webhook`: Meta's verifier failed on
   `crm.hungthanhphat.vn` (DNS timeout, then a 502 during a restart). Fields: `messages`,
   `messaging_postbacks`, `messaging_referrals`, `message_echoes`. Verify token =
   `FB_VERIFY_TOKEN`. The Page itself is subscribed with a valid Page token:
   `POST /{page-id}/subscribed_apps?subscribed_fields=<same four>`.
4. Publish the app (Live mode): app icon, plus Privacy Policy and Data deletion URL
   both set to `https://hungthanhphat.vn/chinh-sach-bao-mat`. Meta's docs say App Review
   isn't needed when the app only messages for your own Page. If strangers' messages
   still don't arrive after publishing, request Advanced Access for `pages_messaging`.
5. Leave Conversation Routing without a default app, and turn off Business Suite's
   Instant reply / Away message. Their auto-replies come back as Page messages, which
   the bot reads as a person taking over, so it would never answer.

Server: in `/opt/htp-crm/.env` set `FB_APP_SECRET`, `FB_PAGE_TOKEN`,
`FB_VERIFY_TOKEN`, `LEAD_OWNER_NAME`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`. Then
copy the catalog pages: `scp htp/catalog/trang/catalog-htp-*-trang-*.jpg
hermes:/opt/htp-crm/data/catalog/`. No Caddy change: `crm.hungthanhphat.vn` already
proxies every path. Off switch: blank `FB_PAGE_TOKEN` and restart (the webhook
answers 503).

**Backup** (SQLite, safest via .backup):

```bash
ssh root@187.77.133.39 'docker exec htp-crm-app python -c "import sqlite3; sqlite3.connect(\"data/htp.db\").execute(\"VACUUM INTO \x27data/htp-backup.db\x27\")"'
scp root@187.77.133.39:/opt/htp-crm/data/htp-backup.db backups/
```

## Files

- `app.py` — routes + shared-password auth (HMAC session cookie, per-IP login throttle)
- `store.py` — schema (customers/quotes/quote_items/orders/service_calls/reminders/debt_entries), follow-up rule constants, all queries
- `pricing.py` — ported báo giá calculator: door-model config, KH/ĐL price tables, `get_price()`/`line_total()`
- `views.py` — server-rendered Vietnamese HTML, phone-first shell + GHL-style desktop shell (sidebar/stat-cards) + the shared `_board_html()` board used by Hôm nay and Báo giá
- `templates_vi.py` — Zalo message templates, stage labels + `zalo_link()`
- `seed_demo.py` — dev demo data (never run in prod)
- `static/manifest.webmanifest`, `static/sw.js`, `static/offline.html`, `static/icons/` — PWA install plumbing (served via `/manifest.webmanifest` + `/sw.js` routes in `app.py`)

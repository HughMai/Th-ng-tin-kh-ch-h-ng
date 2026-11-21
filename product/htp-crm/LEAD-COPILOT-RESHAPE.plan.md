<!-- gemini-web model=Neon Cao url=https://gemini.google.com/app/f2d8a4183b299354 timestamp=2026-11-21 10:56:37 -->
## 1. Architecture & Schema Design

### System Topology (Human-in-the-Loop First)

The reshaped architecture decouples **lead-response reliability** (Phase 1) from **AI quote assistance and calibration** (Phase 2–3), keeping Python as the sole calculator and humans as the sole sender.

```text
Inbound Lead (Zalo OA / Web Form / Manual Entry)
        │
        ▼
[FastAPI HTP CRM: app.py] ──► [SQLite WAL: ./data/htp.db]
        │                             ▲
        ├─ Media Downloader           │ (polled every 30s via authenticated localhost API)
        │  └─ ./data/media/leads/     │
        │                     [Hermes Sidecar Worker: worker_lead_sla.py (systemd)]
        │                             │
        │                             ├─ t = 0m, 5m, 10m (Un-acked) ──► Lead Owner 1:1 Alert (+ actual photo)
        │                             └─ t >= 15m (Uncalled)        ──► Telegram @BaoBei09bot (Hughie escalation)
        │
        ▼ (On-demand or async on inbound spec message)
[Copilot Pipeline: copilot_quote.py]
  1. LLM Extractor (JSON specs only — zero math)
  2. pricing.py (VAT ON default + range + UPS option)
  3. guardrails.py (Blocks "trọn gói", warranty dumps, VietQR, group VND)
        │
        ▼
[CRM Lead Detail Page & Owner 1:1 View]
  └─ Mẹ / Ba copies draft → sends from Shop's own Zalo → logs Actual Price Sent + Reason
        │
        ▼
[Calibration View: /admin/calibration]
  └─ Tracks Table vs. Ba delta & 30-consecutive-unedited gate per intent

```

### Database Schema Additions (`store.py`)

Keep all migrations idempotent inside `init_db()` using `CREATE TABLE IF NOT EXISTS` and safe column checks via `PRAGMA table_info(customers)`. Ensure SQLite runs with `PRAGMA journal_mode=WAL;`, `PRAGMA busy_timeout=5000;`, and `PRAGMA foreign_keys=ON;`.

#### A. Alterations to Existing `customers` Table

Add SLA tracking and simplified location fields (replacing any Haversine radius/coordinate fields):

| Column | Type | Default / Constraint | Purpose |
| --- | --- | --- | --- |
| `lead_owner` | `TEXT` | `'shop_owner'` | Single designated owner accountable for the callback |
| `lead_status` | `TEXT` | `'new'` | `'new'`, `'ack'`, `'called'`, `'quoted'`, `'survey_booked'`, `'closed'`, `'lost'` |
| `district` | `TEXT` | `NULL` | Captured from *"Anh/chị ở quận nào?"* (replaces Haversine) |
| `lead_received_at` | `TEXT` | `NULL` | ISO-8601 UTC timestamp when lead entered the funnel |
| `acknowledged_at` | `TEXT` | `NULL` | Stops 5-minute repeat alerts |
| `called_at` | `TEXT` | `NULL` | Stops 15-minute Hughie Telegram escalation |
| `first_quoted_at` | `TEXT` | `NULL` | Marks lead as quoted on `/leads` dashboard |
| `last_sla_alert_at` | `TEXT` | `NULL` | Prevents duplicate pings within the 5-minute window |
| `sla_alert_count` | `INTEGER` | `0` | Tracks how many owner reminders have fired |
| `escalated_tg_at` | `TEXT` | `NULL` | Records when `@BaoBei09bot` pinged Hughie |
| `zalo_user_id` | `TEXT` | `NULL` | Official Zalo OA user ID for verified identity matching |

#### B. New Tables (`lead_events` and `quote_drafts`)

```sql
-- Append-only timeline for SLA auditing, photo persistence, and 48-hour test metrics
CREATE TABLE IF NOT EXISTS lead_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL, -- 'inbound_msg', 'photo_received', 'sla_alert', 'ack', 'called', 'escalated_tg', 'draft_created', 'quote_logged'
    actor TEXT NOT NULL,      -- 'customer', 'system', 'me', 'ba', 'hughie'
    summary TEXT,             -- Short human-readable description or question asked
    media_local_path TEXT,    -- Relative path under ./data/media/leads/...
    media_mime TEXT,          -- 'image/jpeg', 'image/png', 'image/webp'
    payload_json TEXT,        -- Raw structured metadata
    created_at TEXT NOT NULL  -- ISO-8601 UTC
);

CREATE INDEX IF NOT EXISTS idx_lead_events_customer_created
    ON lead_events(customer_id, created_at DESC);

-- Copilot drafts + Ba's actual quoted price for pricing.py calibration
CREATE TABLE IF NOT EXISTS quote_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    source_event_id INTEGER REFERENCES lead_events(id),
    intent_key TEXT NOT NULL,          -- 'quote_cuacuon', 'quote_cuakeo', 'ask_district', 'after_hours_handoff'
    product_type TEXT,                 -- 'cuacuon', 'cuakeo', 'other'
    extracted_specs_json TEXT NOT NULL,-- {"width_m": 3.5, "height_m": 3.0, "model": "...", "ups": true, "district": "Ninh Kiều"}
    pricing_engine_version TEXT NOT NULL, -- Git short SHA or catalog version hash
    table_subtotal_vnd INTEGER,        -- Pre-VAT total from pricing.py
    table_vat_vnd INTEGER,             -- 10% VAT (ON by default)
    table_total_vnd INTEGER,           -- Authoritative table total incl. VAT
    ups_addon_vnd INTEGER DEFAULT 0,   -- Optional lưu điện price
    range_low_vnd INTEGER,             -- Reference range lower bound
    range_high_vnd INTEGER,            -- Reference range upper bound
    draft_text TEXT NOT NULL,          -- Compliant Vietnamese reply ready to copy
    status TEXT NOT NULL DEFAULT 'draft', -- 'draft', 'sent_unedited', 'sent_edited', 'discarded'
    edited_before_send INTEGER,        -- 0 = unedited (counts toward 30-row gate), 1 = edited
    actual_quoted_vnd INTEGER,         -- What Ba actually sent the customer
    price_delta_vnd INTEGER,           -- actual_quoted_vnd - table_total_vnd
    price_delta_pct REAL,              -- ROUND((actual - table) * 100.0 / table, 2)
    discount_reason TEXT,              -- 'builder_contractor', 'homeowner_haggle', 'rounding', 'site_difficulty', 'promo', 'exact_match', 'other'
    ba_notes TEXT,
    created_at TEXT NOT NULL,
    sent_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_quote_drafts_calibration
    ON quote_drafts(product_type, status, sent_at DESC);

```

### Escalation Alert Sidecar Design (Honoring "No Cron in CRM")

Running APScheduler or `asyncio.create_task` loops inside `app.py` breaks under multi-worker Uvicorn restarts and violates the "no cron in CRM" rule. Instead, run a **40-line stateless sidecar worker on Hermes (`187.77.133.39`) managed by `systemd**`, polling an authenticated localhost CRM endpoint every 30 seconds:

1. **CRM Side (`POST /api/internal/sla/tick`):**
* Protected by a shared secret header (`X-Internal-SLA-Token` read from env).
* Acquires a short SQLite `BEGIN IMMEDIATE` transaction so concurrent ticks can never double-fire alerts.
* Evaluates open leads against Vietnam local time (`Asia/Ho_Chi_Minh`):
* **Active SLA Window (07:30 – 21:00 VN time):** Clock runs normally from `lead_received_at`.
* **Quiet Hours (21:00 – 07:30 VN time):** Do **not** spam 5-minute pings overnight. Set `effective_sla_start` to `07:30` the next morning so the owner gets a fresh morning callback queue without false overnight escalations.


* Returns JSON list of dispatch actions (`owner_alert`, `hughie_telegram_escalation`) with attached `media_local_path` if present, then the worker executes outbound HTTP calls to Telegram (`@BaoBei09bot`) and/or Zalo OA 1:1.


2. **Hermes Sidecar (`product/htp-crm/worker_lead_sla.py`):**
* Single `while True` loop with `httpx.post("[http://127.0.0.1:8000/api/internal/sla/tick](http://127.0.0.1:8000/api/internal/sla/tick)")` and `time.sleep(30)`.
* Supervised via `/etc/systemd/system/htp-lead-sla.service` with `Restart=always`, `RestartSec=5`.



---

## 2. Step-by-Step Implementation Plan

### Phase 1: Open Leads Dashboard & Escalation Alerts (Days 1–2)

#### 1.1 Store Functions (`store.py`)

Implement these deterministic helpers:

* `ingest_inbound_lead(conn, *, phone, name, zalo_user_id, district, message_text, media_local_path, media_mime)`: Creates or re-opens a `customers` row with `stage='lead'`, sets `lead_received_at` (if new/reopened), clears stale SLA counters if reopened, and appends a `lead_events` row.
* `list_open_leads(conn)`: Returns all `stage='lead'` rows where `lead_status NOT IN ('closed', 'lost')`, ordered by `called_at IS NOT NULL ASC, lead_received_at ASC` (oldest uncalled leads pinned to the very top), joined with latest `lead_events` photo path and latest `quote_drafts` status.
* `acknowledge_lead(conn, customer_id, actor)`: Sets `acknowledged_at = utcnow()`, `lead_status = 'ack'` (if currently `'new'`), and logs `event_type='ack'`.
* `mark_lead_called(conn, customer_id, actor, outcome, survey_booked=False)`: Sets `called_at = utcnow()`, `acknowledged_at = COALESCE(acknowledged_at, utcnow())`, updates `lead_status` to `'survey_booked'` or `'called'`, and logs `event_type='called'`.
* `evaluate_sla_tick(conn, now_utc)`: Atomically finds due leads and updates `last_sla_alert_at` / `sla_alert_count` / `escalated_tg_at` inside one transaction.

#### 1.2 Routes (`app.py`)

| Method & Route | Auth | Responsibility |
| --- | --- | --- |
| `GET /leads` | Session cookie | Dedicated Open Leads Queue (also linked as top nav tab with red uncalled counter badge on `/khach`) |
| `POST /api/leads/{customer_id}/ack` | Session cookie | 1-click "Đã nhận (Ack)" — stops 5-min repeat alert |
| `POST /api/leads/{customer_id}/called` | Session cookie | 1-click "Đã gọi" (optional modal/inline toggle for *"Đã hẹn khảo sát"*) — stops 15-min Telegram escalation |
| `GET /api/leads/media/{event_id}` | Session cookie | Streams saved photo from `./data/media/leads/` with path-traversal protection |
| `POST /api/internal/sla/tick` | `X-Internal-SLA-Token` | Triggered every 30s by Hermes sidecar worker |

#### 1.3 Open Leads UI Additions (`views.py`)

Keep zero npm/build steps — server-rendered HTML + Tailwind classes + a 25-line vanilla JS `<script>` block:

* **Top Banner (also visible on `/khach`):** High-contrast alert bar showing `"Đang chờ gọi: X khách"` (pulses red if 1 or more leads are uncalled), oldest wait time, and a direct button to `/leads`.
* **Lead Row Visual Badges:**
* **Live Age Badge:** Computes `Date.now() - Date.parse(lead_received_at)` every 30s in browser:
* Under 5 min: `bg-emerald-100 text-emerald-800`
* 5 to 14 min: `bg-amber-100 text-amber-800`
* 15+ min uncalled: `bg-red-600 text-white animate-pulse` (`"QUÁ 15 PHÚT"`)


* **Quote Status Pill:** `"Chưa báo giá"` (gray), `"Có nháp AI"` (indigo), `"Đã báo giá"` (green).
* **Inline Photo Thumbnail:** Renders actual customer photo via `/api/leads/media/{event_id}` (clickable to open full size).
* **1-Click Action Buttons:** `"Nhận lead"` (`POST /api/leads/{id}/ack`) and `"Đã gọi"` (`POST /api/leads/{id}/called`) with immediate optimistic DOM update.



#### 1.4 Escalation State Machine

| Elapsed Time (Active Hours 07:30–21:00) | Condition | Action | Channel |
| --- | --- | --- | --- |
| **0 min** | New inbound lead | Immediate alert with name, phone, district, message, and actual photo | Lead Owner 1:1 (Telegram / Zalo 1:1 — never group) |
| **5 min, 10 min** | `acknowledged_at IS NULL` AND `called_at IS NULL` | Repeating reminder every 5 min (`sla_alert_count` incremented) | Lead Owner 1:1 |
| **15 min** | `called_at IS NULL` (fires even if Ack'd but still uncalled) | Escalation ping to Hughie: lead name, owner, wait minutes, Ack status, 1-tap CRM link | Telegram `@BaoBei09bot` (Hughie DM) |
| **After 21:00 VN** | New lead arrives in quiet hours | Queue for 07:30 next morning; generate after-hours draft *"7h30 sáng mai [tên] gọi anh/chị"* | CRM Queue (silent until 07:30) |

#### 1.5 Photo Forwarding Fix (Eliminating `"[ảnh, tệp hoặc sticker]"`)

1. In `zalo_client.py` (webhook parser for `user_send_image` / `user_send_file`):
* Inspect `payload["message"]["attachments"]`. For `type == "image"`, extract `attachment["payload"]["url"]`.
* Download bytes immediately using `httpx.AsyncClient(timeout=10.0)` (Zalo CDN URLs expire). Enforce a 10 MB size cap and verify MIME magic bytes (`image/jpeg`, `image/png`, `image/webp`).
* Write to `./data/media/leads/{customer_id}/{msg_id}.{ext}` and store the relative path in `lead_events.media_local_path`.
* Only fall back to text description for actual stickers or unsupported binary files (e.g., `"[Khách gửi sticker]"`), never for photos.


2. In the Hermes Telegram notifier (`notify_telegram_photo`):
* When `media_local_path` exists, call Telegram Bot API `sendPhoto` (`multipart/form-data` uploading the saved image file directly with the lead summary in `caption`) instead of `sendMessage`.


3. Remove any Vision pre-tagging or Instagram webhook handlers completely.

---

### Phase 2: Copilot Quote Drafting & Price Gap Tracker (Days 3–4)

#### 2.1 LLM Spec Extractor + `pricing.py` Pipeline (`copilot_quote.py`)

Enforce a strict wall between language understanding and math:

1. **Step 1 — Structured Extraction (LLM):** Pass the lead's recent messages to the LLM with JSON-schema output mode requesting **only** structured fields:
* `product_type`: `"cuacuon" | "cuakeo" | "unknown"`
* `width_m`, `height_m`: floats or `null`
* `model_hint`: string or `null`
* `ups_requested`: boolean or `null`
* `district`: string or `null`
* `customer_name`: string or `null`
* `missing_fields`: list (e.g., `["dimensions", "district"]`)


2. **Step 2 — Authoritative Pricing (`pricing.py`):**
* Call `cuacuon_price(...)` or `cuakeo_price(...)` or `door_retail_price(...)` + `phu_kien_nhanh(...)` + `manual_line_total(...)`.
* **VAT Default ON:** Always compute `table_vat_vnd = round(table_subtotal_vnd * 0.10)` and `table_total_vnd = table_subtotal_vnd + table_vat_vnd` (fixing the 16,58M vs. 18,23M gap caused by 91/110 quotes carrying VAT).
* **UPS (*Lưu điện*) Option:** For `cuacuon`, compute `ups_addon_vnd` as a separate optional line item from `phu_kien_nhanh`.
* **Reference Range:** Compute `range_low_vnd` and `range_high_vnd` (e.g., `-5%` to `+5%` around `table_total_vnd`, rounded to nearest 100,000 VND) so the customer sees a realistic bracket before site measurement.


3. **Step 3 — Deterministic Template Assembly (Python, not free-form LLM):**
* Assemble the Vietnamese draft in Python so mandatory disclaimers and banned phrases are guaranteed structurally:
* If `district` is missing: include *"Anh/chị cho em xin thông tin mình ở quận nào để kỹ thuật sắp lịch khảo sát tiện nhất ạ?"*
* Quote block: Show dimensions, reference range (explicitly stating *"đã gồm VAT"*), optional UPS line (*"Bộ lưu điện (tùy chọn): khoảng X triệu"*), and mandatory footer: *"Đây là giá tham khảo, chốt chính xác sau khi kỹ thuật khảo sát thực tế — giá chốt không phát sinh."*
* Callback handoff: During business hours → *"Trong ít phút nữa [Tên] sẽ gọi trực tiếp tư vấn anh/chị ạ."* After 21:00 VN → *"7h30 sáng mai [Tên] sẽ gọi trực tiếp tư vấn anh/chị ạ."*


* Pass final string through `guardrails.validate_draft_text()` before saving to `quote_drafts`.



#### 2.2 1:1 Copilot Draft Display & Price Gap Logger UI

On `/khach/{customer_id}` (and expandable drawer on `/leads`):

* **Draft Card (Private CRM / Owner 1:1 Only):**
* Displays extracted specs, `pricing.py` breakdown (`Tạm tính`, `VAT 10%`, `Tổng bảng giá`, `Lưu điện`), and the editable Vietnamese draft textarea.
* **"Copy tin nhắn để gửi từ Zalo cửa hàng"** button: copies text to clipboard so Mẹ or Ba sends it directly from the shop's real Zalo account (zero burner accounts).


* **Price Gap Logger Form (directly below the draft):**
* Input: **Giá thực tế Ba gửi khách (VND)** (numeric input with live delta preview, e.g., `"-950.000đ (-5,2%)"`).
* Toggle: **Bản nháp có chỉnh sửa trước khi gửi không?** (`Giữ nguyên 100%` vs `Có chỉnh sửa`).
* Dropdown: **Lý do chênh lệch giá** (`Khớp bảng giá`, `Khách thợ / nhà thầu`, `Khách trả giá`, `Làm tròn số`, `Mặt bằng thi công khó`, `Khác`).
* Submit route: `POST /api/leads/{customer_id}/quote-drafts/{draft_id}/log-actual` saves `actual_quoted_vnd`, computes `price_delta_vnd` and `price_delta_pct`, sets `first_quoted_at` on `customers`, and marks the draft as `sent_unedited` or `sent_edited`.



---

### Phase 3: Table Calibration Tooling (Day 5)

Add an admin-only route `GET /admin/calibration` (plus CSV export `GET /admin/calibration/export.csv`) to turn Ba's daily pricing judgment into actionable updates for `pricing.py`:

#### Core Analytical Query (`store.py`)

```sql
SELECT
    product_type,
    COUNT(*) AS sample_count,
    ROUND(AVG(price_delta_pct), 2) AS avg_delta_pct,
    ROUND(
        100.0 * SUM(CASE WHEN ABS(price_delta_pct) <= 5.0 THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS pct_within_5pct_band,
    SUM(CASE WHEN discount_reason = 'builder_contractor' THEN 1 ELSE 0 END) AS builder_count,
    SUM(CASE WHEN discount_reason = 'homeowner_haggle' THEN 1 ELSE 0 END) AS haggle_count,
    SUM(CASE WHEN discount_reason = 'rounding' THEN 1 ELSE 0 END) AS rounding_count
FROM quote_drafts
WHERE actual_quoted_vnd IS NOT NULL
  AND table_total_vnd > 0
GROUP BY product_type;

```

Compute the exact median `price_delta_pct` per `product_type` in Python (`statistics.median`) since SQLite lacks a native `MEDIAN()` aggregate.

#### Dashboard Panels on `/admin/calibration`

1. **Calibration Health Scorecard:** Shows current median delta vs. baseline (`-5%` cửa cuốn, `-11%` cửa kéo) and % within ±5% (baseline `35%`, target `85%+`).
2. **48-Hour Retrospective Tagger:** Quick table view to load the 20 existing historical price comparisons so Ba can click one of the reason chips (`Nhà thầu`, `Trả giá`, `Làm tròn`) in under 5 minutes.
3. **Auto-Send Readiness Gate (Locked by Default):** Queries the trailing streak of `edited_before_send = 0` per `intent_key`. Displays a progress bar `X / 30 bản nháp liên tiếp không sửa`. Any edited draft resets the streak for that intent to `0`.

---

## 3. Safety, Security & Rule Enforcement

Never rely on prompt instructions alone. Enforce every locked business rule in a dedicated module (`product/htp-crm/guardrails.py`) wired into both draft generation and outbound messaging clients.

```python
import re

BANNED_DRAFT_PATTERNS = {
    "tron_goi": re.compile(r"trọn\s*gói", re.IGNORECASE),
    "vietqr": re.compile(r"viet\s*qr", re.IGNORECASE),
    "public_warranty": re.compile(
        r"(bảo\s*hành\s*\d+\s*(năm|tháng)|chính\s*sách\s*bảo\s*hành|điều\s*kiện\s*bảo\s*hành)",
        re.IGNORECASE,
    ),
}

VND_GROUP_PATTERN = re.compile(
    r"(\d[\d.,]*\s*(tr|triệu|trieu|vnd|vnđ|đồng|dong|đ\b|k\b|củ))",
    re.IGNORECASE,
)

def validate_draft_text(text: str) -> list[str]:
    """Returns list of rule violations; empty list means compliant."""
    violations = []
    for name, pattern in BANNED_DRAFT_PATTERNS.items():
        if pattern.search(text):
            violations.append(f"banned_phrase:{name}")
    if "giá tham khảo" not in text.lower():
        violations.append("missing_required:gia_tham_khao")
    if "giá chốt không phát sinh" not in text.lower():
        violations.append("missing_required:gia_chot_khong_phat_sinh")
    return violations

def assert_safe_for_channel(text: str, *, is_group: bool) -> None:
    """Hard outbound gate inside zalo_client.py and telegram notifier."""
    if is_group and VND_GROUP_PATTERN.search(text):
        raise ValueError("POLICY_BLOCK: VND amounts are strictly forbidden in group chats.")
    if BANNED_DRAFT_PATTERNS["vietqr"].search(text):
        raise ValueError("POLICY_BLOCK: VietQR references are permanently removed.")

```

### Compliance Verification Checklist

| Rule | Enforcement Mechanism |
| --- | --- |
| **No VND in Zalo Groups** | Copilot has zero group-send code path; `zalo_client.send_message()` runs `assert_safe_for_channel(..., is_group=True)` and raises `ValueError` if any currency token matches. |
| **No VietQR References** | Blocked at runtime by `guardrails.py` + verified by automated repo grep test (`fa86fb9` regression guard). |
| **No Public Warranty Dumps** | Blocked by `public_warranty` regex in `validate_draft_text()`; warranty terms stay verbal/post-survey only. |
| **No `"trọn gói"` + `"3 ĐÚNG"**` | `validate_draft_text()` rejects `"trọn gói"` and enforces `"giá tham khảo"` + `"giá chốt không phát sinh"`. |
| **Secure Order-Status Lookup** | **Delete or disable** any unauthenticated endpoint or Zalo command that queries orders by a user-typed phone number (prevents arbitrary IDOR snooping). If order lookup is ever re-enabled later, bind strictly to verified `customers.zalo_user_id` from the signed Zalo OA webhook payload — never typed phone strings. |
| **Official Channels Only & No Auto-Send** | Hard config constant `AUTO_SEND_ENABLED = False`; zero burner account bindings; only official Zalo OA (`zalo_client.py`) and future funded Meta webhook. |

---

## 4. Verification & Smoke Tests (`tests_smoke_leads_copilot.py`)

Place `tests_smoke_leads_copilot.py` in `product/htp-crm/tests/` and run via `pytest -v product/htp-crm/tests/tests_smoke_leads_copilot.py` against an isolated temporary SQLite database.

```python
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Adjust imports to match product/htp-crm package layout
import app as crm_app
import store
import guardrails
import copilot_quote


@pytest.fixture()
def test_env(tmp_path, monkeypatch):
    db_path = tmp_path / "htp_test.db"
    media_dir = tmp_path / "media"
    media_dir.mkdir()
    monkeypatch.setenv("HTP_DB_PATH", str(db_path))
    monkeypatch.setenv("HTP_MEDIA_DIR", str(media_dir))
    monkeypatch.setenv("INTERNAL_SLA_TOKEN", "test-sla-secret")
    monkeypatch.setenv("AUTO_SEND_ENABLED", "false")
    store.init_db(str(db_path))
    client = TestClient(crm_app.app)
    return client, str(db_path), media_dir


def test_schema_migrations_and_wal_mode(test_env):
    """Verify WAL mode, required columns on customers, and new tables exist."""
    _, db_path, _ = test_env
    conn = store.get_conn(db_path)
    mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
    assert mode.lower() == "wal"

    cols = {r[1] for r in conn.execute("PRAGMA table_info(customers);").fetchall()}
    for required in {
        "lead_owner", "lead_status", "district", "lead_received_at",
        "acknowledged_at", "called_at", "first_quoted_at", "escalated_tg_at",
    }:
        assert required in cols

    tables = {
        r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table';"
        ).fetchall()
    }
    assert {"lead_events", "quote_drafts"}.issubset(tables)


def test_lead_lifecycle_ack_and_called(test_env):
    """Verify inbound lead enters open queue, Ack stops repeat pings, Called clears escalation."""
    _, db_path, _ = test_env
    conn = store.get_conn(db_path)
    cid = store.ingest_inbound_lead(
        conn, phone="0909123456", name="Chị Lan", zalo_user_id="z_001",
        district="Ninh Kiều", message_text="Cần làm cửa cuốn 3.5x3m",
        media_local_path=None, media_mime=None,
    )
    open_leads = store.list_open_leads(conn)
    assert any(l["id"] == cid and l["lead_status"] == "new" for l in open_leads)

    store.acknowledge_lead(conn, cid, actor="me")
    row = conn.execute(
        "SELECT lead_status, acknowledged_at, called_at FROM customers WHERE id=?", (cid,)
    ).fetchone()
    assert row["lead_status"] == "ack"
    assert row["acknowledged_at"] is not None
    assert row["called_at"] is None

    store.mark_lead_called(conn, cid, actor="me", outcome="answered", survey_booked=True)
    row = conn.execute(
        "SELECT lead_status, called_at FROM customers WHERE id=?", (cid,)
    ).fetchone()
    assert row["lead_status"] == "survey_booked"
    assert row["called_at"] is not None


def test_sla_escalation_5m_15m_and_quiet_hours(test_env):
    """Verify 5m repeat owner alert, 15m Hughie Telegram escalation, and post-21:00 quiet hours."""
    _, db_path, _ = test_env
    conn = store.get_conn(db_path)

    # 10:00 VN = 03:00 UTC (Active window)
    t0 = datetime(2026, 11, 21, 3, 0, tzinfo=timezone.utc)
    cid = store.ingest_inbound_lead(
        conn, phone="0909000111", name="Anh Minh", zalo_user_id="z_002",
        district="Cái Răng", message_text="Hỏi giá cửa kéo",
        media_local_path=None, media_mime=None, received_at=t0.isoformat(),
    )

    # At +5 min: owner reminder fires, no Telegram escalation yet
    actions_5m = store.evaluate_sla_tick(conn, now_utc=t0 + timedelta(minutes=5))
    assert any(a["type"] == "owner_alert" and a["customer_id"] == cid for a in actions_5m)
    assert not any(a["type"] == "hughie_telegram_escalation" for a in actions_5m)

    # Even if Ack'd at +6m, if still NOT called at +15m, Telegram @BaoBei09bot escalates
    store.acknowledge_lead(conn, cid, actor="me")
    actions_15m = store.evaluate_sla_tick(conn, now_utc=t0 + timedelta(minutes=15))
    assert any(
        a["type"] == "hughie_telegram_escalation" and a["customer_id"] == cid
        for a in actions_15m
    )

    # Quiet hours check: 21:52 VN = 14:52 UTC -> must NOT escalate overnight
    t_night = datetime(2026, 11, 21, 14, 52, tzinfo=timezone.utc)
    cid_night = store.ingest_inbound_lead(
        conn, phone="0909000222", name="Chị Hoa", zalo_user_id="z_003",
        district="Bình Thủy", message_text="Báo giá giúp em",
        media_local_path=None, media_mime=None, received_at=t_night.isoformat(),
    )
    actions_night = store.evaluate_sla_tick(conn, now_utc=t_night + timedelta(minutes=20))
    assert not any(a["customer_id"] == cid_night for a in actions_night)


def test_photo_ingestion_and_forwarding_no_placeholder(test_env):
    """Verify real image bytes are persisted and forwarded instead of '[ảnh, tệp hoặc sticker]'."""
    _, db_path, media_dir = test_env
    conn = store.get_conn(db_path)

    fake_jpeg = b"\xff\xd8\xff\xe0" + b"0" * 128
    saved_rel = store.save_lead_media_bytes(
        media_dir=media_dir, customer_id=99, msg_id="msg_img_1",
        content=fake_jpeg, mime="image/jpeg",
    )
    assert (media_dir / saved_rel).exists()

    cid = store.ingest_inbound_lead(
        conn, phone="0909000333", name="Anh Tuấn", zalo_user_id="z_004",
        district=None, message_text="", media_local_path=str(saved_rel),
        media_mime="image/jpeg",
    )
    ev = conn.execute(
        "SELECT summary, media_local_path FROM lead_events WHERE customer_id=? ORDER BY id DESC LIMIT 1",
        (cid,),
    ).fetchone()
    assert ev["media_local_path"] == str(saved_rel)
    assert "[ảnh, tệp hoặc sticker]" not in (ev["summary"] or "")


def test_copilot_draft_pricing_vat_ups_and_copy_rules(test_env):
    """Verify VAT ON default, UPS option, compliant Vietnamese copy, and after-hours handoff."""
    specs = {
        "product_type": "cuacuon",
        "width_m": 3.5,
        "height_m": 3.0,
        "model_hint": "standard",
        "ups_requested": True,
        "district": None,
    }
    # Daytime draft
    day_utc = datetime(2026, 11, 21, 3, 0, tzinfo=timezone.utc)  # 10:00 VN
    draft = copilot_quote.build_quote_draft(specs, now_utc=day_utc, owner_name="Hùng")

    assert draft["table_vat_vnd"] > 0
    assert draft["table_total_vnd"] == draft["table_subtotal_vnd"] + draft["table_vat_vnd"]
    assert draft["ups_addon_vnd"] > 0
    assert draft["range_low_vnd"] <= draft["table_total_vnd"] <= draft["range_high_vnd"]
    assert guardrails.validate_draft_text(draft["draft_text"]) == []
    assert "quận nào" in draft["draft_text"].lower()
    assert "trọn gói" not in draft["draft_text"].lower()

    # Nighttime draft (21:52 VN -> must promise 7h30 sáng mai, NOT "ít phút nữa")
    night_utc = datetime(2026, 11, 21, 14, 52, tzinfo=timezone.utc)
    night_draft = copilot_quote.build_quote_draft(specs, now_utc=night_utc, owner_name="Hùng")
    assert "7h30 sáng mai" in night_draft["draft_text"]
    assert "ít phút" not in night_draft["draft_text"].lower()


def test_price_gap_logging_and_calibration_metrics(test_env):
    """Verify price delta calculation and 30-consecutive-unedited gate reset on edit."""
    _, db_path, _ = test_env
    conn = store.get_conn(db_path)
    cid = store.ingest_inbound_lead(
        conn, phone="0909000444", name="Anh Khoa", zalo_user_id="z_005",
        district="Ninh Kiều", message_text="Cửa cuốn 10m2",
        media_local_path=None, media_mime=None,
    )
    draft_id = store.save_quote_draft(
        conn, customer_id=cid, intent_key="quote_cuacuon", product_type="cuacuon",
        extracted_specs={"width_m": 4.0, "height_m": 2.5},
        pricing_engine_version="test-sha",
        table_subtotal_vnd=16_580_000, table_vat_vnd=1_658_000, table_total_vnd=18_238_000,
        ups_addon_vnd=3_200_000, range_low_vnd=17_300_000, range_high_vnd=19_100_000,
        draft_text="Giá tham khảo (đã gồm VAT), chốt sau khảo sát — giá chốt không phát sinh.",
    )
    # Ba charges 17,300,000 (~ -5.14%) due to homeowner haggling and edited the text
    store.log_actual_quote(
        conn, draft_id=draft_id, actual_quoted_vnd=17_300_000,
        edited_before_send=True, discount_reason="homeowner_haggle", ba_notes="Khách quen",
    )
    row = conn.execute(
        "SELECT price_delta_vnd, price_delta_pct, status FROM quote_drafts WHERE id=?",
        (draft_id,),
    ).fetchone()
    assert row["price_delta_vnd"] == -938_000
    assert abs(row["price_delta_pct"] - (-5.14)) < 0.05
    assert row["status"] == "sent_edited"
    assert store.get_consecutive_unedited_streak(conn, "quote_cuacuon") == 0


def test_guardrails_no_group_vnd_vietqr_warranty_and_phone_lookup_blocked(test_env):
    """Verify hard policy blocks and removal of unauthenticated typed-phone order lookup."""
    client, _, _ = test_env

    # 1. Group VND hard block
    with pytest.raises(ValueError, match="POLICY_BLOCK"):
        guardrails.assert_safe_for_channel("Tổng báo giá 18,2 triệu anh nhé", is_group=True)

    # 2. VietQR hard block
    with pytest.raises(ValueError, match="POLICY_BLOCK"):
        guardrails.assert_safe_for_channel("Quét mã VietQR để cọc", is_group=False)

    # 3. Public warranty & 'trọn gói' blocked in drafts
    bad_text = "Báo giá trọn gói 16,58 triệu, bảo hành 5 năm."
    violations = guardrails.validate_draft_text(bad_text)
    assert "banned_phrase:tron_goi" in violations
    assert "banned_phrase:public_warranty" in violations
    assert "missing_required:gia_chot_khong_phat_sinh" in violations

    # 4. Unauthenticated typed-phone order lookup must be removed (404/403/410)
    resp = client.get("/api/order-status", params={"phone": "0909123456"})
    assert resp.status_code in {401, 403, 404, 410}

```

### Suggested Execution Order (3–5 Days)

1. **Day 1:** Run the 48-hour manual lead-response test simultaneously while shipping `store.py` migrations, `POST /api/leads/{id}/ack`, `POST /api/leads/{id}/called`, and the `/leads` dashboard.
2. **Day 2:** Deploy `worker_lead_sla.py` via `systemd` on Hermes (`187.77.133.39`), wire `@BaoBei09bot` 15-minute escalation, and ship the photo download + `sendPhoto` fix.
3. **Day 3:** Build `guardrails.py` + `copilot_quote.py` (LLM JSON extractor → `pricing.py` with VAT default ON + UPS option) and mount the 1:1 draft card on `/khach/{id}`.
4. **Day 4:** Ship the Price Gap Logger UI and disable/remove typed-phone order lookup endpoints.
5. **Day 5:** Ship `/admin/calibration`, load the 20 historical comparisons for Ba to tag, and run `pytest` on `tests_smoke_leads_copilot.py` before deploying to production.
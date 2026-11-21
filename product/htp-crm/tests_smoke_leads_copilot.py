"""Smoke test for Lead SLA escalation, Copilot quoting, and table calibration.

Runs against an isolated temporary SQLite DB.
Run with: python tests_smoke_leads_copilot.py
"""
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

_tmp_dir = tempfile.mkdtemp(prefix="htp_leads_test_")
db_path = Path(_tmp_dir) / "test.db"
media_dir = Path(_tmp_dir) / "media"
media_dir.mkdir()

os.environ["DB_PATH"] = str(db_path)
os.environ["FAMILY_PASSWORD"] = "test-pass-123"
os.environ["SESSION_SECRET"] = "test-session-secret"
os.environ["COOKIE_INSECURE"] = "1"
os.environ["INTERNAL_SLA_TOKEN"] = "test-sla-secret"
os.environ["AUTO_SEND_ENABLED"] = "false"

CRM_DIR = Path(__file__).resolve().parent
if str(CRM_DIR) not in sys.path:
    sys.path.insert(0, str(CRM_DIR))

from fastapi.testclient import TestClient

import app as crm_app
import store
import guardrails
import copilot_quote

store.configure(str(db_path))
client = TestClient(crm_app.app)


def test_schema_migrations_and_wal_mode():
    """Verify WAL mode, required columns on customers, and new tables exist."""
    conn = store.get_conn(str(db_path))
    mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
    assert mode.lower() == "wal", f"expected wal mode, got {mode}"

    cols = {r[1] for r in conn.execute("PRAGMA table_info(customers);").fetchall()}
    for required in (
        "lead_owner", "lead_status", "district", "lead_received_at",
        "acknowledged_at", "called_at", "first_quoted_at", "escalated_tg_at",
    ):
        assert required in cols, f"missing column {required} in customers"

    tables = {
        r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table';"
        ).fetchall()
    }
    assert {"lead_events", "quote_drafts"}.issubset(tables), f"missing tables: {tables}"
    conn.close()
    print("PASS: schema migrations and WAL mode")


def test_lead_lifecycle_ack_and_called():
    """Verify inbound lead enters open queue, Ack stops repeat pings, Called clears escalation."""
    conn = store.get_conn(str(db_path))
    cid = store.ingest_inbound_lead(
        conn, phone="0909123456", name="Chị Lan", zalo_user_id="z_001",
        district="Ninh Kiều", message_text="Cần làm cửa cuốn 3.5x3m",
        media_local_path=None, media_mime=None,
    )
    open_leads = store.list_open_leads(conn)
    assert any(l["id"] == cid and l["lead_status"] == "new" for l in open_leads), "lead not found in open queue"

    store.acknowledge_lead(conn, cid, actor="me")
    row = conn.execute(
        "SELECT lead_status, acknowledged_at, called_at FROM customers WHERE id=?", (cid,)
    ).fetchone()
    assert row["lead_status"] == "ack", f"expected status ack, got {row['lead_status']}"
    assert row["acknowledged_at"] is not None
    assert row["called_at"] is None

    store.mark_lead_called(conn, cid, actor="me", outcome="answered", survey_booked=True)
    row = conn.execute(
        "SELECT lead_status, called_at FROM customers WHERE id=?", (cid,)
    ).fetchone()
    assert row["lead_status"] == "survey_booked"
    assert row["called_at"] is not None
    conn.close()
    print("PASS: lead lifecycle (ack & called)")


def test_sla_escalation_5m_15m_and_quiet_hours():
    """Verify 5m repeat owner alert, 15m Hughie Telegram escalation, and post-21:00 quiet hours."""
    conn = store.get_conn(str(db_path))

    # 10:00 VN = 03:00 UTC (Active SLA window)
    t0 = datetime(2026, 11, 21, 3, 0, tzinfo=timezone.utc)
    cid = store.ingest_inbound_lead(
        conn, phone="0909000111", name="Anh Minh", zalo_user_id="z_002",
        district="Cái Răng", message_text="Hỏi giá cửa kéo",
        media_local_path=None, media_mime=None, received_at=t0.isoformat(),
    )

    # At +5 min: owner reminder fires, no Telegram escalation yet
    actions_5m = store.evaluate_sla_tick(conn, now_utc=t0 + timedelta(minutes=5))
    assert any(a["type"] == "owner_alert" and a["customer_id"] == cid for a in actions_5m), "expected owner_alert at 5m"
    assert not any(a["type"] == "hughie_telegram_escalation" for a in actions_5m), "did not expect telegram escalation at 5m"

    # Even if Ack'd at +6m, if still NOT called at +15m, Telegram @BaoBei09bot escalates
    store.acknowledge_lead(conn, cid, actor="me")
    actions_15m = store.evaluate_sla_tick(conn, now_utc=t0 + timedelta(minutes=15))
    assert any(
        a["type"] == "hughie_telegram_escalation" and a["customer_id"] == cid
        for a in actions_15m
    ), "expected hughie_telegram_escalation at 15m"

    # Quiet hours check: 21:52 VN = 14:52 UTC -> must NOT escalate overnight
    t_night = datetime(2026, 11, 21, 14, 52, tzinfo=timezone.utc)
    cid_night = store.ingest_inbound_lead(
        conn, phone="0909000222", name="Chị Hoa", zalo_user_id="z_003",
        district="Bình Thủy", message_text="Báo giá giúp em",
        media_local_path=None, media_mime=None, received_at=t_night.isoformat(),
    )
    actions_night = store.evaluate_sla_tick(conn, now_utc=t_night + timedelta(minutes=20))
    assert not any(a["customer_id"] == cid_night for a in actions_night), "quiet hours should not fire SLA alerts"
    conn.close()
    print("PASS: SLA escalation (5m, 15m, and quiet hours)")


def test_photo_ingestion_and_forwarding_no_placeholder():
    """Verify real image bytes are persisted and forwarded instead of '[ảnh, tệp hoặc sticker]'."""
    conn = store.get_conn(str(db_path))

    fake_jpeg = b"\xff\xd8\xff\xe0" + b"0" * 128
    saved_rel = store.save_lead_media_bytes(
        media_dir=media_dir, customer_id=99, msg_id="msg_img_1",
        content=fake_jpeg, mime="image/jpeg",
    )
    assert (media_dir / saved_rel).exists(), "saved image file does not exist"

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
    conn.close()
    print("PASS: photo ingestion without placeholder string")


def test_copilot_draft_pricing_vat_ups_and_copy_rules():
    """Verify VAT ON default, UPS option, compliant Vietnamese copy, and after-hours handoff."""
    specs = {
        "product_type": "cuacuon",
        "width_m": 3.5,
        "height_m": 3.0,
        "model_hint": "standard",
        "ups_requested": True,
        "district": None,
    }
    # Daytime draft (10:00 VN = 03:00 UTC)
    day_utc = datetime(2026, 11, 21, 3, 0, tzinfo=timezone.utc)
    draft = copilot_quote.build_quote_draft(specs, now_utc=day_utc, owner_name="Hùng")

    assert draft["table_vat_vnd"] > 0, "VAT should be greater than 0"
    assert draft["table_total_vnd"] == draft["table_subtotal_vnd"] + draft["table_vat_vnd"]
    assert draft["ups_addon_vnd"] > 0, "UPS addon should be priced"
    assert draft["range_low_vnd"] <= draft["table_total_vnd"] <= draft["range_high_vnd"]
    assert guardrails.validate_draft_text(draft["draft_text"]) == [], f"draft text violations: {guardrails.validate_draft_text(draft['draft_text'])}"
    assert "quận nào" in draft["draft_text"].lower(), "missing district prompt"
    assert "trọn gói" not in draft["draft_text"].lower(), "'trọn gói' must not appear"

    # Nighttime draft (21:52 VN = 14:52 UTC -> must promise 7h30 sáng mai, NOT "ít phút nữa")
    night_utc = datetime(2026, 11, 21, 14, 52, tzinfo=timezone.utc)
    night_draft = copilot_quote.build_quote_draft(specs, now_utc=night_utc, owner_name="Hùng")
    assert "7h30 sáng mai" in night_draft["draft_text"], "nighttime draft should promise 7h30 sáng mai"
    assert "ít phút" not in night_draft["draft_text"].lower(), "nighttime draft should not promise 'ít phút'"
    print("PASS: copilot quote drafting (VAT, UPS, copy guardrails, after-hours)")


def test_price_gap_logging_and_calibration_metrics():
    """Verify price delta calculation and 30-consecutive-unedited gate reset on edit."""
    conn = store.get_conn(str(db_path))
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
    conn.close()
    print("PASS: price gap logging & calibration delta")


def test_guardrails_no_group_vnd_vietqr_warranty_and_phone_lookup_blocked():
    """Verify hard policy blocks and removal of unauthenticated typed-phone order lookup."""
    # 1. Group VND hard block
    try:
        guardrails.assert_safe_for_channel("Tổng báo giá 18,2 triệu anh nhé", is_group=True)
        assert False, "should have raised ValueError for VND in group"
    except ValueError as e:
        assert "POLICY_BLOCK" in str(e)

    # 2. VietQR hard block
    try:
        guardrails.assert_safe_for_channel("Quét mã VietQR để cọc", is_group=False)
        assert False, "should have raised ValueError for VietQR"
    except ValueError as e:
        assert "POLICY_BLOCK" in str(e)

    # 3. Public warranty & 'trọn gói' blocked in drafts
    bad_text = "Báo giá trọn gói 16,58 triệu, bảo hành 5 năm."
    violations = guardrails.validate_draft_text(bad_text)
    assert "banned_phrase:tron_goi" in violations
    assert "banned_phrase:public_warranty" in violations
    assert "missing_required:gia_chot_khong_phat_sinh" in violations

    # 4. Unauthenticated typed-phone order lookup must be removed (404/403/410)
    resp = client.get("/api/order-status", params={"phone": "0909123456"})
    assert resp.status_code in {401, 403, 404, 410}, f"unexpected status {resp.status_code}"
    print("PASS: guardrails & policy enforcement")


def test_leads_queue_ui_media_and_calibration_dashboard():
    """Verify HTML UI rendering for Leads Queue, media serving, and calibration dashboard."""
    # Authenticate client session
    login_resp = client.post("/login", data={"password": "test-pass-123"}, follow_redirects=False)
    assert login_resp.status_code == 303, f"login failed: {login_resp.status_code}"
    assert "session" in client.cookies, "no session cookie set after login"

    # 1. Ingest inbound lead with photo
    img_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\xff\xd9"
    saved_rel = store.save_lead_media_bytes(media_dir=media_dir, customer_id=99, msg_id="img_ui_test", content=img_bytes, mime="image/jpeg")
    photo_path = str(media_dir / saved_rel)
    conn = store.get_conn(str(db_path))
    cid = store.ingest_inbound_lead(
        conn, phone="0988776655", name="Anh Vũ Quận 7", zalo_user_id="z_ui_01",
        district="Quận 7", message_text="Cần cửa khe thoáng 4x3m",
        media_local_path=photo_path, media_mime="image/jpeg",
    )
    ev_row = conn.execute("SELECT id FROM lead_events WHERE customer_id=? AND media_local_path IS NOT NULL", (cid,)).fetchone()
    ev_id = ev_row["id"]

    draft_id = store.save_quote_draft(
        conn, customer_id=cid, intent_key="quote_cuacuon", product_type="cuacuon",
        extracted_specs={"width_m": 4.0, "height_m": 3.0},
        pricing_engine_version="test-v1",
        table_subtotal_vnd=20_000_000, table_vat_vnd=2_000_000, table_total_vnd=22_000_000,
        ups_addon_vnd=2_800_000, range_low_vnd=20_900_000, range_high_vnd=23_100_000,
        draft_text="Báo giá tham khảo (đã gồm VAT) — giá chốt không phát sinh.",
    )
    conn.close()

    # 2. Check /leads dashboard renders cards, badges, and photo links
    resp = client.get("/leads")
    assert resp.status_code == 200
    assert "Anh Vũ Quận 7" in resp.text
    assert "0988776655" in resp.text
    assert f"/api/leads/media/{ev_id}" in resp.text
    assert "Quá 5m" in resp.text or "Trong hạn" in resp.text or "LEO THANG" in resp.text

    # 3. Check /api/leads/media/{event_id} serves photo bytes
    media_resp = client.get(f"/api/leads/media/{ev_id}")
    assert media_resp.status_code == 200
    assert media_resp.headers["content-type"] == "image/jpeg"
    assert media_resp.content == img_bytes

    # 4. Check /khach shows alert banner for uncalled lead
    khach_resp = client.get("/khach")
    assert khach_resp.status_code == 200
    assert "khách mới chờ gọi ngay" in khach_resp.text
    assert "/leads" in khach_resp.text

    # 5. Check customer detail page renders Copilot draft & Price gap form
    detail_resp = client.get(f"/khach/{cid}")
    assert detail_resp.status_code == 200
    assert "Trợ lý Copilot Báo giá" in detail_resp.text
    assert "22.000.000đ" in detail_resp.text
    assert "Sao chép tin nhắn" in detail_resp.text

    # 6. Submit actual price via form (Price Gap Logger)
    log_resp = client.post(
        f"/api/leads/{cid}/quote-drafts/{draft_id}/log-actual",
        data={
            "actual_quoted_vnd": "21000000",
            "edited_before_send": "1",
            "discount_reason": "builder_tier",
            "ba_notes": "Bớt cho thợ 1 triệu",
        },
        follow_redirects=False,
    )
    assert log_resp.status_code in {200, 303}

    # 7. Check /admin/calibration dashboard renders metrics & streak
    calib_resp = client.get("/admin/calibration")
    assert calib_resp.status_code == 200
    assert "Hiệu chuẩn bảng giá" in calib_resp.text
    assert "Cổng Kích Hoạt Tự Động Gửi" in calib_resp.text
    assert "builder_tier" in calib_resp.text

    # 8. Mark called via form
    called_resp = client.post(
        f"/api/leads/{cid}/called",
        data={"call_outcome": "survey_booked", "note": "Hẹn sáng mai 8h"},
        headers={"accept": "text/html"},
        follow_redirects=False,
    )
    assert called_resp.status_code in {200, 303}
    print("PASS: leads queue UI, photo media, customer detail copilot, and calibration dashboard")


if __name__ == "__main__":
    print("Running Lead SLA & Copilot Smoke Tests...")
    test_schema_migrations_and_wal_mode()
    test_lead_lifecycle_ack_and_called()
    test_sla_escalation_5m_15m_and_quiet_hours()
    test_photo_ingestion_and_forwarding_no_placeholder()
    test_copilot_draft_pricing_vat_ups_and_copy_rules()
    test_price_gap_logging_and_calibration_metrics()
    test_guardrails_no_group_vnd_vietqr_warranty_and_phone_lookup_blocked()
    test_leads_queue_ui_media_and_calibration_dashboard()
    print("\nALL 8 LEAD COPILOT SMOKE TESTS PASSED!")

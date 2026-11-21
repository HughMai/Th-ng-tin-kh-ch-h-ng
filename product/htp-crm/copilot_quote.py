"""Copilot quote drafting engine using pricing.py and guardrails."""
from datetime import datetime, timezone
import pricing
import guardrails


def build_quote_draft(
    specs: dict,
    now_utc: datetime | None = None,
    owner_name: str = "HTP Door"
) -> dict:
    """Build a compliant quote draft using pricing.py table numbers."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    
    # Vietnam is UTC+7
    vn_hour = (now_utc.hour + 7) % 24

    product_type = specs.get("product_type", "cuacuon")
    width_m = float(specs.get("width_m") or 3.0)
    height_m = float(specs.get("height_m") or 3.0)
    district = specs.get("district")

    width_mm = int(width_m * 1000)
    height_mm = int(height_m * 1000)
    area = pricing.area_m2(width_mm, height_mm)

    # Base pricing from pricing.py
    if product_type == "cuakeo":
        unit_price = pricing.get_price("cua_keo", "Có lá", "6zem", "KH") or 640
        per_sqm, flat = pricing.get_surcharges("cua_keo", "Có lá", area)
        door_total = pricing.line_total(unit_price, width_mm, height_mm, per_sqm, flat)
        motor_price = 0
        ups_addon_vnd = 0
    else:  # cuacuon
        unit_price = pricing.get_price("cua_cuon", "Cửa cuốn công nghệ Đức", "KV 380", "KH") or 1450
        per_sqm, flat = pricing.get_surcharges("cua_cuon", "Cửa cuốn công nghệ Đức", area)
        door_total = pricing.line_total(unit_price, width_mm, height_mm, per_sqm, flat)
        # Motor
        motor_label = pricing.resolve_motor_label("Moto + rmoc", area) or "Moto + rmoc 300kg"
        motor_price = pricing.motor_cost(motor_label, "KH") or 3_300_000
        # UPS (Bình tích điện)
        ups_addon_vnd = pricing.accessory_cost("Bình Tích Điện", "KH") or 2_200_000

    subtotal = door_total + motor_price
    vat = pricing.vat_amount(subtotal, apply_vat=True)
    table_total = subtotal + vat

    # Range: -5% to +5%, rounded to nearest 100k
    range_low = int(round((table_total * 0.95) / 100_000) * 100_000)
    range_high = int(round((table_total * 1.05) / 100_000) * 100_000)

    # Text formatting (VND in millions)
    range_low_m = f"{range_low / 1_000_000:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    range_high_m = f"{range_high / 1_000_000:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    ups_m = f"{ups_addon_vnd / 1_000_000:.2f}".rstrip("0").rstrip(".").replace(".", ",")

    lines = [
        f"Dạ chào anh/chị, HTP Door xin gửi báo giá tham khảo (kích thước ~{width_m:.1f}m x {height_m:.1f}m):",
        f"- Dự kiến hoàn thiện: khoảng {range_low_m} - {range_high_m} triệu (giá tham khảo, đã gồm VAT).",
    ]
    if ups_addon_vnd > 0:
        lines.append(f"- Bộ lưu điện / bình tích điện (tùy chọn): khoảng {ups_m} triệu.")

    if not district:
        lines.append("- Anh/chị cho em xin thông tin mình ở quận nào để kỹ thuật sắp lịch khảo sát tiện nhất ạ?")

    lines.append("Đây là giá tham khảo, chốt sau khảo sát — giá chốt không phát sinh.")

    # Time handoff
    if 7 <= vn_hour < 21:
        lines.append(f"Trong ít phút nữa {owner_name} sẽ gọi trực tiếp tư vấn anh/chị ạ.")
    else:
        lines.append(f"7h30 sáng mai {owner_name} sẽ gọi trực tiếp tư vấn anh/chị ạ.")

    draft_text = "\n".join(lines)

    return {
        "product_type": product_type,
        "extracted_specs": specs,
        "table_subtotal_vnd": subtotal,
        "table_vat_vnd": vat,
        "table_total_vnd": table_total,
        "ups_addon_vnd": ups_addon_vnd,
        "range_low_vnd": range_low,
        "range_high_vnd": range_high,
        "draft_text": draft_text,
    }

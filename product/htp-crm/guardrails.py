"""Business and channel guardrails for HTP lead response and messaging.

Enforces locked business decisions:
- NO VND amounts in group chats (digest and pings only).
- NO VietQR references (removed in commit fa86fb9).
- NO public warranty statements in drafts or automated replies.
- NO "trọn gói" claims; must include "giá tham khảo" and "giá chốt không phát sinh".
"""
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
    """Returns a list of rule violations. An empty list means the text is fully compliant."""
    violations = []
    text_lower = text.lower()
    for name, pattern in BANNED_DRAFT_PATTERNS.items():
        if pattern.search(text):
            violations.append(f"banned_phrase:{name}")

    if "giá tham khảo" not in text_lower:
        violations.append("missing_required:gia_tham_khao")

    if "giá chốt không phát sinh" not in text_lower:
        violations.append("missing_required:gia_chot_khong_phat_sinh")

    return violations


def assert_safe_for_channel(text: str, *, is_group: bool = False) -> None:
    """Hard gate before sending outbound messages to Zalo or Telegram.
    
    Raises ValueError on policy violation.
    """
    if is_group and VND_GROUP_PATTERN.search(text):
        raise ValueError("POLICY_BLOCK: VND amounts are strictly forbidden in group chats.")

    if BANNED_DRAFT_PATTERNS["vietqr"].search(text):
        raise ValueError("POLICY_BLOCK: VietQR references are permanently removed.")

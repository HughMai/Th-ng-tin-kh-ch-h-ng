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

# A money amount inside a customer's own words: a bare 16.580.000, or a number
# with a unit that isn't the start of another word ("16tr", "500k", but not
# "3 trục" or "7 khung").
_VND_AMOUNT = re.compile(
    r"\d[\d.,]*\s*(?:triệu|trieu|tr|nghìn|nghin|ngàn|ngan|củ|k|vnđ|vnd|đồng|đ|₫)(?![^\W\d_])"
    r"|(?<!\d)\d{1,3}(?:[.,]\d{3}){2,}(?!\d)",
    re.IGNORECASE,
)


def mask_vnd(text: str) -> str:
    """Customer text quoted into a Zalo group loses its amounts (no VND in groups)."""
    return _VND_AMOUNT.sub("[số tiền]", text or "")


def vnd_amounts(text: str) -> list[str]:
    """Every money amount in a text, as written ("800k", "2,1 triệu", "16.580.000")."""
    return _VND_AMOUNT.findall(text or "")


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

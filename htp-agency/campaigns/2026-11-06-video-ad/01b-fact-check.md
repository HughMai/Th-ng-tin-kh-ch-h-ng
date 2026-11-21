# 01b — Fact-check of 01-researcher.md (Claude, 2026-11-06)

**Verdict: FIX** — research is usable for direction, but 4 recommended claims/offers must NOT reach the script. Strategist treats everything below as binding.

Checked against: claims register `htp/paid-acquisition-plan.md:561-573`, `htp/copy-rubric.md`, `.agents/product-marketing.md`, `htp-agency/memory.md`, GOAL.md.

## Claims — what the script may and may not say
| Claim in 01 | Status | Reason | Script rule |
|---|---|---|---|
| "Lắp xong, chạy thử, nghiệm thu mới thanh toán" | ✅ | On the site; register ✅ ("…mới thanh toán"); 0/24 competitors claim it (`copy-rubric.md:82,89`) | **Lead risk-reversal** |
| "Gia công & lắp đặt tại Cần Thơ từ 2005" / "hơn 20 năm" | ✅ | Register ✅ "21 năm / từ 2005" | Use "từ 2005" (exact, no rounding drift) |
| "Đền 200% nếu sai vật tư" | 🔴 | Register: needs Dad's sign-off; 01 §5 itself says it must be written into the customer contract to be lawful | **Banned** until Dad signs + contract clause exists |
| "Đầu tiên tại Cần Thơ" | 🔴 | 01 §5: "first"-type claims need a certificate (Circular 10/2013 Art. 2) | **Banned** — use "từ 2005" |
| "500+ công trình" | 🟠 | Not in the claims register; CRM only covers Jul 2026→ (95 orders); no records proof on file | **Not used** |
| "Giữ giá gốc tại xưởng, cam kết lắp xong trước 23 tháng Chạp" | 🔴 | Invented offer; capacity/lead time unconfirmed (15–20 days is a 3rd-party figure) | **Banned.** Soft timing line allowed only if Dad confirms capacity: "Muốn có cửa mới trước Tết, nhắn bên em khảo sát sớm." (🟠 pending) |
| CO/CQ papers, Xingfa/Mitadoor slat QR close-ups | 🟠 | True per product-marketing (CO/CQ), but **no such photos exist** in the asset inventory; "Đại lý Mitadoor" is register 🟠 | Only if Hughie shoots a real CO/CQ photo; no Mitadoor mention |
| Showroom 235–237 Võ Văn Kiệt footage | 🟠 | Address ✅ (NAP), but **no showroom photo/video exists** | End card text only, unless Hughie shoots one |
| Warranty years ("bảo hành 5–10 năm" seen at competitors) | 🔴 | Only "Bảo hành theo kỳ hạn tiêu chuẩn của nhà sản xuất" allowed (`ANIMATION-BRIEF.md:36-38`) | Don't mention warranty |
| Banned words (uy tín, chắc chắn, bền đẹp, kín nước kín gió, chuyên nghiệp, số 1, giá rẻ…) | — | `copy-rubric.md:44-58` | Grep gate on script + ad copy |

## Structure/format — reconciled
- **Length:** 01 says 30–45s; M1 plan says 10–20s (`paid-acquisition-plan.md:360`); earlier Argon run said 20–30s. → **28s master + 15s cut-down**; test both.
- **Safe zones (1080×1920):** top ~270px, bottom ~670px, sides ~65px free of text/logo. Current `build_reel.py` puts captions at y=250–470 → move caption block to ~y 300–560 and end-card text into the middle band.
- **CTA:** Click-to-Messenger "Gửi tin nhắn" + hotline 0945 042 345 on end card (matches M1/M2). No raw zalo.me ad destination.
- **AI footage:** ≤2–3s, mood/problem only (rain, night street), never an HTP door presented as a job; AI label on TikTok; Meta auto-labels.

## Voice — consistent with 01 §4
Male, 32–45, warm southern / miền Tây. Real human best for a flagship ad → **Dad (owner) recording is the ideal final**; AI bake-off shortlist (ElevenLabs southern male: Hai Ly, Tran Thanh; female control: Thanh Ngọc) for the draft.

## Privacy / asset rules found during asset review
- Timemark cards on nk01 show a customer's **exact house number** → cover/crop all Timemark cards except ward-level ones (nk07 Ô Môn) used deliberately as "ảnh thật" proof.
- p42 m092/m093 show another business's signage → don't use; p42 m095 (no stamp) is the hero.
- Workers visible (nk04, p46) are HTP crew → Hughie confirms they're OK to appear.
- **Retail status unconfirmed** for every chosen job (dealer jobs banned) → Hughie confirms before build.

## Open items (flag on Board)
1. Dad: 200% clause in contract? capacity before Tết?
2. Hughie: retail status of p42, nk01, nk06, nk07, p45, p46; crew-on-camera OK; optional CO/CQ + showroom photo.

## Notes for memory
- "Đầu tiên tại Cần Thơ" carries legal risk (Circular 10/2013 superlatives) — use "từ 2005" instead. (2026-11-06-video-ad)
- Timemark cards can expose customers' house numbers — cover them in public media. (2026-11-06-video-ad)

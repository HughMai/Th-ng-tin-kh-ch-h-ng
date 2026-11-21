---
name: quote-followup
description: Deterministic L2 follow-up engine that finds stale quotes and post-install review candidates and delivers drafted Zalo messages via the group bot.
bike-method-phase: 2
three-ms-attribution: |
  Adapted from The Three Ms of AI™ © 2026 Nate Herk.
---

## Quote Follow-up + Review-Ask Engine (L2 Drafted)

The CRM finds báo giá sitting in "Đã gửi"/"Đang nhắc" past the chase window
(`store.py` CHASE_* constants) and KH orders installed within the last 14 days
that haven't been asked for a Google review, then drafts the messages from
`templates_vi.py`. Humans always do the actual send — L2 by design.

### How to use (Phase 2 — live in the Zalo group)

Two delivery paths, both L2 (a human always authorises the send):

**A. Group forward (works for any customer).**
- The 7:30 morning digest includes a 💬 CHĂM SÓC KHÁCH section whenever
  anything is due (names/product/days only — never VND).
- Type `nhac` (or `nhắc`) in the family group: the bot replies with the
  summary plus one forward-ready draft message per khách. Long-press a draft
  → Chuyển tiếp → pick the customer chat. No editing needed.

**B. One-tap direct message (customers the bot is friends with).**
- Add the customer's Zalo number as a friend from the burner bot account.
- On the Hôm nay page, the báo giá / review card shows a **Gửi Zalo** button.
  One tap DMs that customer the draft straight to their chat, then closes the
  loop automatically. If the number isn't reachable (not friends yet / bot
  down), it fails loudly — fall back to path A.

Either way, close the loop in the CRM: "Đã nhắn" on the báo giá card, "Đã xin"
on the review card (the Gửi Zalo button does this for you on success). Items
re-surface daily until marked.

Google review short link is live in `templates_vi.py` (`GOOGLE_REVIEW_LINK`).

### CLI fallback (Phase 1)

```bash
cd product/htp-crm
python chase_quotes.py
```

### Next Steps (Phase 3+)

Fully automatic send (L3) — bot DMs friended customers when a follow-up comes
due with no tap — is deliberately NOT built: it removes the tone gate and, more
importantly, batch-DMing from the burner account is the highest ban risk for
the whole group bot. Revisit only if the one-tap flow proves too slow, and gate
any auto-send on confirmed-friend status + human-paced throttling.

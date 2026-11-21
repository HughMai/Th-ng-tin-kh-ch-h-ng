# HTP Referral Program — systemize the engine that already works

**Written:** 2026-07-18. **Updated:** 2026-08-11 — **reward amounts now priced** against measured margins ([`acquisition-proof.md`](acquisition-proof.md) §2.1). **Status:** READY — needs one yes/no from Dad, not a pricing exercise.
**Fits:** Growth plan Lever 3b (proof engine) + 3a (dealer army). Referrals are already HTP's #1 channel — this makes the ask systematic instead of occasional.
**Framework:** *$100M Leads* — customers are one of the four lead-getters; referrals compound because referred customers refer at 2–3× the rate. The play is not a new channel — it's **More** on the channel that already produces.

**Mix reality (2026-07-18): ~30% KH / 70% ĐL by revenue.** Two consequences:
1. **This program is the retail-side play.** The #1 volume lever at 70% ĐL is dealer **share-of-wallet** (growth plan §3a — dealer kit, quote speed, delivery reliability), not referrals. Dealers don't refer dealers. Run this program to grow and defend the 30% retail side — the side that carries margin, reviews, accessories, and bảo trì continuity.
2. **The 30% may be a leak, not a ceiling.** Retail share is possibly depressed by the no-follow-up quote hole (Lever 1a). Fix follow-up first; judge retail's true size after.

---

## Two programs, not one

| | Program 1: KH referral | Program 2: Trades finder fee |
|---|---|---|
| Who refers | Past customers (500+ installs = the asset) | Thợ hồ, thầu xây dựng, electricians, painters — on job sites weekly, NOT dealers |
| Reward | **1 free bảo trì visit** — cost 250k, perceived 400k | **Flat tier by job size:** <10tr → **500k** · 10–25tr → **1.000k** · >25tr → **1.500k** |
| Referred gets | Priority same-day khảo sát + **1 extra remote** on install (cost ~150k) | Standard offer (their client, no double-dip) |
| Paid when | Referred job **installed and paid** — never on inquiry | Same — cash/transfer right after final payment |
| Graduates to | — | 3+ jobs/quarter → invite to ĐL wholesale terms |

**Why free bảo trì as the KH reward:** costs one technician hour, re-enters a past customer's home, and seeds the maintenance-contract continuity offer — one reward feeds two levers. Cash works too but buys nothing downstream.

### The economics — why these numbers are safe (measured, 2026-08-11)

Referred job = retail. Measured retail GP **1.645.317₫**; LTGP with re-referral **2.221.178₫**. Target CAC at 3× is **740.393₫** — every reward below sits far under it.

| Reward option | Cost to HTP | Perceived value | LTGP : cost |
|---|---|---|---|
| **Free bảo trì visit** ✅ | 250.000₫ | 400.000₫ | **8,9×** |
| Cash 300k | 300.000₫ | 300.000₫ | 7,4× |
| Cash 500k | 500.000₫ | 500.000₫ | 4,4× |

**Program 2 — why a flat tier beats a percentage.** A tradesperson needs a number they can repeat to a mate on a job site. A percentage is unmemorable and invites negotiation. At an 8tr₫ job the 500k fee leaves **70% of the gross profit** with HTP and still runs at **4,4× LTGP:fee** — and the tier holds safely across the whole 5–30tr₫ range.

**Break-even sanity check:**
- Program 1 breaks even if **1 in 9** rewards produces a job.
- Program 2 breaks even if **1 in 4** fees produces a job.
- Both pay **only on installed-and-paid** work — so the real failure rate is **zero by construction.** You never pay for a referral that didn't close. *This is what makes the program un-loseable rather than merely cheap.*

**The "expensive success" case** — what it costs if it works well:

| Referred jobs/yr | Rewards paid | GP produced | Net |
|---|---|---|---|
| 12 | 3.000.000₫ | 19.743.804₫ | **+16.743.804₫** |
| 24 | 6.000.000₫ | 39.487.608₫ | **+33.487.608₫** |
| 48 | 12.000.000₫ | 78.975.216₫ | **+66.975.216₫** |

> **Dad's decision is now a yes/no, not a calculation.** Approve the bảo trì visit as the KH reward and the three-tier finder fee, and the program launches the same day.

**Why no referral SaaS / links / codes:** the share action in this market is a Zalo forward and "nói tên anh/chị X giới thiệu." Name-based attribution is enough — the CRM already tracks it (`source='gioi_thieu'`, store.py). Record the referrer's name in the customer note at intake. Day 1 needs nothing built.

---

## Trigger moments (when to ask)

1. **Nghiệm thu** — door just test-ran, customer just signed, goodwill is at peak. The install team's existing end-of-job checklist (photo → review ask) gets a third line: **referral ask**. Same conversation, 20 extra seconds.
2. **After a 5★ review** — they already went public for you; the reply thanks them AND hands them the forwardable message.
3. **Bảo trì / repair visits** — every future maintenance touch is a fresh ask to a proven customer.

Never ask on: complaint visits, unresolved warranty claims.

---

## Zalo scripts (Vietnamese, ready to use)

**The ask at nghiệm thu (spoken, by install team):**
> "Nhà mình có người quen nào sắp làm cửa không anh/chị? Giới thiệu giúp bên em — khi họ lắp xong, bên em tặng anh/chị một lần bảo trì cửa miễn phí."

**The forwardable message (customer sends to their friend):**
> "Bên Hưng Thành Phát Door làm cửa cuốn/nhôm kính uy tín lắm — nhà mình vừa lắp xong. Khảo sát miễn phí trong ngày, lắp xong mới thanh toán. Gọi 0945 042 345, nói [TÊN] giới thiệu nha."

**Reward notification (after referred job completes):**
> "Anh/chị [TÊN] ơi, người quen anh/chị giới thiệu đã lắp cửa xong bên em rồi ạ. Bên em gửi anh/chị một lần bảo trì miễn phí — khi nào tiện anh/chị nhắn em đặt lịch nha. Cảm ơn anh/chị nhiều!"

**Trades finder pitch (in person / Zalo, for Program 2):**
> "Anh em làm công trình thấy chỗ nào cần cửa cuốn, cửa nhôm kính — giới thiệu qua bên em. Lắp xong bên em gửi anh em **500 ngàn một công trình, công trình lớn trên 10 triệu thì 1 triệu, trên 25 triệu thì 1 triệu rưỡi**. Trả liền trong tuần, không hẹn tới hẹn lui. Báo giá trong 30 phút, lắp đúng hẹn, không làm anh em mất mặt với chủ nhà."

---

## Attribution & measurement (plugs into existing systems)

- **Intake:** every new inquiry gets asked "Ai giới thiệu anh/chị vậy ạ?" → CRM `source=gioi_thieu` + referrer name in note.
- **Weekly scoreboard** (growth plan) already has a "New reviews + referrals" row — now it gets real numbers:
  - Referred inquiries this week
  - Referral → order conversion %
  - Rewards owed / paid (a reward promised and forgotten is worse than no program)
- **Monthly:** revenue by source from the CRM — watch `gioi_thieu` share climb.

## Rules (fraud-proofing, kept boring)

1. Reward only after the referred customer's install is **completed and paid**.
2. One reward per referred job, no self-referral, no stacking with other promos.
3. Trades finder fees paid same-week — speed of payout is the whole reputation of Program 2.
4. Reward amounts are set once (priced above); **nobody negotiates them per-case.** A finder fee that moves per conversation stops being repeatable, and repeatability is the whole asset.

## Launch sequence (folds into the 90-day plan, no new weeks)

- **Week 1–2** (already scheduled: review-ask at every install): add the referral ask + forwardable message to the same checklist. Print the ask script for the install team.
- ~~**Week 3–4:** reward amounts priced ⚠️~~ → **done 2026-08-11.** Remaining: Dad's yes/no, then add the reward-tracking column to the scoreboard.
- **Month 2** (dealer outreach visits): pitch Program 2 to every non-dealer trade contact met along the way; reactivation campaign message carries the referral offer as a P.S.
- **Month 3:** read the scoreboard — if `gioi_thieu` inquiries didn't move, the ask isn't happening at installs (audit the checklist), not "the program failed."

## What NOT to do

- No referral software, links, QR codes, or tiers — Zalo + a name + the CRM field is the whole machine.
- No reward on inquiry — only on installed-and-paid.
- Don't let Program 2 cannibalize ĐL margins — finder fee is for occasional referrers; regulars get moved to dealer terms.
- **No finder fee on any job routed through a dealer** — at 70% ĐL volume, paying twice for the same door is the fastest way to bleed the thin wholesale margin.

---

*Frameworks © Alex Hormozi (Acquisition.com): $100M Leads (lead getters, referrals), Lead Nurture playbook.*

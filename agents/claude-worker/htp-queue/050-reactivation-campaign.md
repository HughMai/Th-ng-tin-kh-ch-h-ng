# Fast cash: the past-customer reactivation campaign

Read `BRIEF.md` first. Output to `output/campaigns/reactivation/`.

`context/growth-plan.md` Lever 3c is a Fast Cash play: a 7-day window with real
scarcity, selling pre-rainy-season maintenance to past customers —
*"Bảo trì cửa cuốn trước mùa mưa — chỉ nhận 20 suất trong tháng"*. It reactivates
the list AND sells the continuity offer from task 020 in one move.
`context/reactivation-campaign.md` is a draft; this task turns it into something
runnable.

## Do

Read `context/reactivation-campaign.md`, `context/growth-plan.md` (Lever 3c),
`context/repair-offer.md`, `context/copy-rubric.md`, and — if task 020 has already
produced it — `output/money-model/bao-tri/` so the campaign sells the real offer
rather than a different one.

Produce:

1. **The 7-day message schedule** — every Zalo message, day by day, with the
   countdown escalating honestly. Scarcity must be real: 20 slots means 20 slots,
   because these are past customers who will notice a fake deadline and this
   business runs on trust.
2. **Segment variants** — the message differs for a customer from last year versus
   five years ago, and for KH retail versus ĐL. Write each variant.
3. **The booking flow** — what happens when someone says yes: what staff ask, what
   gets recorded, how the visit is scheduled. Include how it lands in the CRM
   (`crm/` shows the current data model — read `crm/store.py` and `crm/views.py`).
4. **A tracking sheet spec** — the columns needed to run this campaign and know
   whether it worked: sent, replied, booked, completed, revenue, and the conversion
   rate at each step.
5. **A go/no-go checklist** — what must be true before sending day 1 (the customer
   list consolidated, the offer priced, capacity to service 20 bookings). The growth
   plan warns the list may not exist in one place yet; say plainly what blocks
   launch if so.

## Done when

- All five exist in `output/campaigns/reactivation/` with a `README.md` runbook.
- Every message is paste-ready Vietnamese.
- The scarcity number and the offer match task 020, or the README explains the gap.
- Committed in `output/`.

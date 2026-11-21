# Money model: the Báo Giá add-on menu

Read `BRIEF.md` first. Output to `output/money-model/upsell/`.

`context/growth-plan.md` Lever 2 specifies that every Báo Giá should ship with a
pre-priced add-on menu — motor upgrade, bình lưu điện (backup battery), extra
remotes, phone control, better lock, extended warranty — offered **every time**
rather than when staff remember. Right now nothing exists, so attach rate is
whatever a given person thinks to mention.

## Do

Read `context/growth-plan.md`, `context/bang-gia README`, `context/competitor-pricing.md`,
`context/product-marketing.md`, `context/copy-rubric.md`, and the CRM's quote code in
`crm/baogia.py` + `crm/pricing.py` to see how a báo giá is actually structured today.

Produce:

1. **The menu** — each add-on with a one-line Vietnamese benefit written for a
   homeowner, not a spec sheet. The bình lưu điện line should sell itself to anyone
   who has sat behind a dead roller door in a power cut.
2. **Pricing and margin notes** — price per add-on, plus a private note for the
   family on which items carry the best margin so they know what to lead with.
   `[GIÁ: cần xác nhận]` where you do not have a real number.
3. **A paste-ready block** to append to any báo giá, in the format the CRM already
   produces. Match the existing formatting conventions in `crm/baogia.py`.
4. **The staff script** — one or two sentences per add-on, in spoken Southern
   Vietnamese, for offering it on the phone or on site. Include how to offer without
   sounding pushy, since this family sells on trust and repeat business.
5. **A short implementation note** for wiring the menu into the CRM's quote output —
   which function in `crm/baogia.py` would change and roughly how. Describe it; do
   not modify the CRM in this task.

## Done when

- All of the above exist in `output/money-model/upsell/` with a `README.md` index.
- Every add-on has a benefit line, a price or a marked blank, and a staff script.
- Committed in `output/`.

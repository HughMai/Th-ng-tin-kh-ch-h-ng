# CRM: test coverage for the quote and pricing engine

Read `BRIEF.md` first. Work in `crm/`.

`context/growth-plan.md` Lever 1a is the known conversion leak: quotes that die
silently. The CRM is where báo giá are produced, and its pricing logic is the part
of the business where a bug costs real money on a real quote — but it is the least
tested. Before anyone automates follow-up on top of it, the arithmetic underneath
should be pinned down.

## Do

1. Read `crm/pricing.py`, `crm/baogia.py`, `crm/store.py` and `crm/views.py` to
   understand the quote path end to end. Note that `crm/` is a copy — the live CRM
   is elsewhere and you cannot reach it. That is intentional.
2. Set up a minimal pytest environment in `crm/` (a venv is fine; the box has
   Python 3.12 and network access).
3. Write tests that pin the **current** behaviour of the pricing and quote logic:
   - every branch of the price calculation, including area/size thresholds,
   - each loại cửa and each colour option the code supports, including the
     recently-added "xám thường" path in the Lá palette,
   - VAT on and off,
   - KH retail versus ĐL dealer pricing tiers,
   - mixed orders containing more than one loại cửa,
   - boundary and invalid inputs — zero, negative, absurdly large dimensions.
4. Where the code does something that looks wrong rather than merely surprising,
   **do not fix it.** Write the test to capture actual current behaviour, and record
   the suspicion in `output/crm-findings.md` with the file, line, input, actual
   result and expected result. A silent "fix" to pricing on an unattended run is
   exactly the kind of change that reaches a customer quote unreviewed.

## Done when

- `pytest` passes in `crm/` with every test green against current behaviour.
- Coverage of `pricing.py` and `baogia.py` is meaningfully complete — report the
  actual coverage percentage in the commit message.
- `output/crm-findings.md` lists any suspected bugs, or states plainly that none
  were found.
- Committed in `output/` (findings) and in `crm/` (tests).

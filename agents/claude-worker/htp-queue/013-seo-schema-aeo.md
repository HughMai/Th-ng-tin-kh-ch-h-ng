# Website: structured data and answer-engine visibility

Read `BRIEF.md` first. Work in `site-schema/` only.

`context/seomator-audit-2026-08-09.md` Tier 2 covers AI/answer-engine visibility,
and section 1.5 flags missing social profile links in the page body. Increasingly
customers ask an assistant "thợ sửa cửa cuốn uy tín ở Cần Thơ" rather than
searching — HTP should be answerable.

## Do

1. Read audit Tier 2 and section 1.5 for the specific gaps.
2. Add JSON-LD structured data:
   - `LocalBusiness`, with real NAP (name/address/phone) taken from `context/` and
     the existing site — never invented, and consistent with what
     `context/map-listings-pack.md` or `context/gbp-copy.md` shows on Google.
   - `Service` for each main service page (cửa cuốn, cửa kéo, nhôm kính, sửa chữa).
   - `FAQPage` on pages that already have Q&A content. **Do not invent FAQs to
     justify the schema** — if a page has no real Q&A, skip it or write questions
     HTP genuinely answers daily, sourced from `context/`.
   - `BreadcrumbList` where the site has breadcrumbs.
   - **No `AggregateRating` or `Review` schema.** Fabricating those is exactly the
     rule-2 violation, and Google penalises it.
3. Add the social profile links to the page body/footer per section 1.5.
4. Create `llms.txt` per the audit's answer-engine guidance if it calls for one.

## Done when

- `npm run build` succeeds in `site-schema/`.
- Every JSON-LD block parses as valid JSON — verify with a script that extracts and
  parses each one, do not eyeball it.
- `output/patches/013-schema-aeo.md` lists each schema added, the page it is on, and
  the source of every factual claim in it.
- Committed on branch `worker/schema`.

Do not push. Do not touch any other `site-*` directory.

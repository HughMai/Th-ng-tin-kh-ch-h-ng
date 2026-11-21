# Website: rewrite over-long titles and meta descriptions

Read `BRIEF.md` first. Work in `site-meta/` only.

`context/seomator-audit-2026-08-09.md` Tier 1 sections 1.2 and 1.3 list **12 pages
with titles that are too long** and **16 with failing meta descriptions** (plus 11
more that warn). These are the pages competing for Cần Thơ door searches.

## Do

1. Read the audit for the exact page list and length limits.
2. Read `context/search-domination-plan.md` and `context/serp-measurement-2026-08-09.md`
   for the keywords that actually matter, and `context/competitor-copy-teardown.md`
   plus `context/copy-rubric.md` for how HTP should sound against competitors.
3. Rewrite each failing title and meta description in Vietnamese. Every one must:
   - fit the audit's length limit,
   - lead with the search intent it targets (e.g. `sửa chữa cửa cuốn Cần Thơ`),
   - be specific to that page — no template copy-paste across pages,
   - read like a Cần Thơ family shop, not a translated corporate tagline.
4. Update them in the Next.js metadata for each page.

## Done when

- `npm run build` succeeds in `site-meta/`.
- No title or meta description on the audited pages exceeds the limit. Verify by
  writing a short script that walks the metadata and prints each length — do not
  eyeball it.
- `output/patches/011-titles-meta.md` has a before/after table with lengths.
- Committed on branch `worker/meta`.

Do not push. Do not touch any other `site-*` directory.

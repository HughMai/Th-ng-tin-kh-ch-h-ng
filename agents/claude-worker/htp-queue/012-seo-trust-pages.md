# Website: build the missing trust pages

Read `BRIEF.md` first. Work in `site-trust/` only.

`context/seomator-audit-2026-08-09.md` section 1.4 reports **89 E-E-A-T failures**
from missing trust pages. For a local trade where customers are handing over a
deposit and letting strangers into their house, these pages are not SEO decoration —
they are the objection handlers.

## Do

1. Read audit section 1.4 for exactly which pages are expected.
2. Read `context/product-marketing.md`, `context/about-business.md`,
   `context/growth-plan.md` and `context/copy-rubric.md` for real positioning.
3. Build the missing pages in Vietnamese, matching the site's existing components
   and layout conventions. Expect roughly: giới thiệu (about, including the family
   history and years of operation), chính sách bảo hành (warranty), chính sách bảo
   mật (privacy), điều khoản (terms), liên hệ (contact), and hướng dẫn thanh toán
   if the audit asks for it.
4. **Warranty page: read the site's `CLAUDE.md` HARD RULE on warranty phrasing and
   follow it exactly.** Getting this wrong creates a legal promise the business
   cannot keep.
5. Wire the new pages into the site navigation/footer and the sitemap.

## Done when

- `npm run build` succeeds in `site-trust/`.
- Every page the audit names exists, is reachable from the footer, and is in the
  sitemap.
- No invented facts. Anything you do not know from `context/` — registration
  number, exact founding year, staff count, address details — is a
  `[CẦN: ...]` placeholder, listed together at the top of
  `output/patches/012-trust-pages.md` so Hughie can fill them in one pass.
- Committed on branch `worker/trust`.

Do not push. Do not touch any other `site-*` directory.

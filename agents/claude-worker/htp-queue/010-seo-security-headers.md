# Website: fix the security-header failures

Read `BRIEF.md` first. Work in `site-headers/` only.

`context/seomator-audit-2026-08-09.md` section "Tier 1 — 1.1 Security headers"
reports **42 of the 81 critical failures** come from missing security headers.
That single fix clears more than half the audit.

## Do

1. Read the audit section carefully and note exactly which headers it flags.
2. Read the site's `CLAUDE.md` and existing `next.config.*` before changing anything.
3. Add the missing headers via the Next.js `headers()` config.
4. Build a Content-Security-Policy that does not break the live site. The site uses
   Google Fonts, Google Analytics/Tag Manager, and embedded maps — check the actual
   source for every external origin before writing the policy, and allow exactly
   those. A CSP that blocks a real asset is worse than no CSP.
5. Also apply Tier 3 hygiene from the audit **only where it is a config change** in
   the same file (compression, caching headers). Do not start a performance refactor.

## Done when

- `npm run build` succeeds in `site-headers/`.
- Every header the audit flags is present in the config.
- `output/patches/010-security-headers.md` explains what you added, why each
  CSP directive is there, and what Hughie should click through to smoke-test
  before deploying (fonts, analytics, maps, the contact form).
- Committed on branch `worker/headers`.

Do not push. Do not touch any other `site-*` directory.

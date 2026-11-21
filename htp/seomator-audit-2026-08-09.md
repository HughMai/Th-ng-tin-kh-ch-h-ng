# HTP — Technical SEO Audit, hungthanhphat.vn

**Run:** 2026-08-09 · Tool: [SEOmator CLI v3](https://github.com/seo-skills/seo-audit-skill) (251 rules / 20 categories) · 21 pages crawled, `--no-cwv`
**Companions:** `gbp-seo-audit.md` · `search-domination-plan.md` · `onpage-vs-competitors.md`
**Raw report:** scratchpad `seo/audit-llm.xml` (405 KB)

---

## TL;DR

**Score 96/100 (grade A).** 4,523 passes · 667 warnings · 81 failures. Perfect 100 on technical SEO, crawlability-adjacent URL structure, mobile, i18n, JS rendering, redirects and HTML validation.

This **confirms the diagnosis in `search-domination-plan.md` §2**: nothing on this site is technically broken. The site is not invisible because of on-page defects. It is invisible because it has no external authority. A third-party crawler running 251 rules found zero broken links, zero redirect chains, zero indexability blocks, zero 404s in the internal link graph.

**So treat everything below as cheap hygiene, not as the fix.** It is roughly a half-day of work in one PR. The real lever remains §6 citations.

**The one genuinely expensive finding is not in the report:** `/cua-cuon-can-tho` returns **404 in production**. The hub page built 07-31 (branch `seo/cua-cuon-can-tho-hub`, commit `496d182`) was never pushed. Your own plan calls it *"the single highest-value on-page fix available"* and it has been sitting unmerged for nine days.

---

## Category scoreboard

| Category | Score | | Category | Score |
|---|---|---|---|---|
| Technical SEO | 100 | | Structured Data | 95 |
| URL Structure | 100 | | Content | 94 |
| Mobile | 100 | | Social | 94 |
| Internationalization | 100 | | AI/GEO Readiness | 93 |
| JavaScript Rendering | 100 | | Security | 92 |
| Redirects | 100 | | **E-E-A-T** | **89** |
| HTML Validation | 100 | | **Performance** | **87** |
| Legal Compliance | 100 | | | |
| Core SEO | 99 | | | |
| Links | 99 | | | |
| Crawlability | 99 | | | |
| Images | 100 | | | |
| Accessibility | 96 | | | |

Weakest two — E-E-A-T (89) and Performance (87) — are also the two with the most legitimate findings. Everything else is noise or already excellent.

---

## Tier 0 — Deploy the hub page

| | |
|---|---|
| **Finding** | `https://hungthanhphat.vn/cua-cuon-can-tho` → **404**. Absent from `sitemap.xml` (20 URLs, no hub). The crawler never saw it. |
| **Status** | Built, lint-clean, unpushed on `seo/cua-cuon-can-tho-hub` (`496d182`) in `Website-HTP` |
| **Why it matters** | `search-domination-plan.md` §12.2 — the biggest money term in the business is currently handled by a homepage whose title targets three head terms at once. Every cửa cuốn page on the site is a *modifier* page (`lap-dat-`, `bao-gia-`, `sua-chua-`, ward pages). None targets the bare head term. |
| **Blocker** | §12.5 item 3 — the homepage H1 is a Locked Decision in `Website-HTP/CLAUDE.md`. Hub + homepage would both target `cửa cuốn Cần Thơ`. **This needs your call, not more analysis.** |

Ship the hub, add it to `sitemap.xml` at priority 0.9, request indexing, and decide the homepage H1 question. Nothing else in this document is worth more.

---

## Tier 1 — One PR, ~2 hours, clears every "critical"

### 1.1 Security headers — 42 of the 81 failures

Every page on the site is missing `X-Frame-Options` and `X-Content-Type-Options`. `Content-Security-Policy`, `Referrer-Policy` and `Permissions-Policy` are also absent (warnings). `Strict-Transport-Security` is present but as bare `max-age=63072000` — no `includeSubDomains`, no `preload`.

Not a ranking factor. But it is 42 of your 81 failures, it is one config block, and clickjacking protection on a site whose only conversion path is a phone number and a Zalo link is worth the ten minutes.

```js
// next.config.mjs
async headers() {
  return [{
    source: '/:path*',
    headers: [
      { key: 'X-Frame-Options', value: 'SAMEORIGIN' },
      { key: 'X-Content-Type-Options', value: 'nosniff' },
      { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
      { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
      { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains; preload' },
    ],
  }];
}
```

⚠️ Add CSP separately and test it — a bad `Content-Security-Policy` will break the Zalo widget, Google Maps embed and any Facebook pixel. Don't bundle it with the above.

### 1.2 Titles too long — 12 pages

Real CTR cost, and the truncation eats the part that converts. Worst offenders:

| Page | Chars | Truncated at |
|---|---|---|
| `/cua-cuon-cai-rang` | **99** | 697px vs ~580px budget |
| `/cua-cuon-o-mon` | **96** | 672px |
| `/cua-cuon-thot-not` | 87 | 613px |
| `/lan-can-nhom-kinh-can-tho` | 82 | — |
| `/cua-cuon-nha-xuong-can-tho` | 77 | — |
| `/blog` | 69 | — |
| `/cua-nhom-kinh-can-tho` | 66 | — |
| `/bao-gia-cua-cuon-can-tho` | 62 | — |
| `/bang-gia-cua-keo-can-tho` | 61 | — |

Pattern: `Cửa Cuốn Cái Răng Cần Thơ — Lắp Đặt Nhà Phố & Kho Xưởng | Hưng Thành Phát Door` — the brand suffix and half the value prop get cut. Target ≤60 chars. On ward pages, drop the brand suffix entirely: the keyword + ward is what earns the click, and brand recognition isn't doing work on a query where you don't yet rank.

### 1.3 Meta descriptions too long — 16 pages fail, 11 more warn

All 20 content pages run 159–179 chars against a ~920px / ~155 char budget. The phone number and CTA sit at the end of most of them — which means **the phone number is what gets truncated**. Move `Gọi 0945 042 345` to the front third of every description, then trim to 155 chars.

### 1.4 Missing trust pages — the E-E-A-T 89

All four return 404: `/gioi-thieu`, `/lien-he`, `/chinh-sach-bao-mat`, `/cong-trinh`.

- **`/lien-he`** is the important one and it is not just an E-E-A-T checkbox. §6 citation building needs a canonical NAP page to point at, and every directory submission wants a contact URL. Right now you're sending them to the homepage.
- **`/gioi-thieu`** — 21 years, 2005 founding, 500+ công trình, Mitadoor dealer status (`gbp-seo-audit.md` action #3). This is the page that credential lives on, and it's the page an LLM quotes when asked *"cửa cuốn Cần Thơ uy tín"*.
- **`/chinh-sach-bao-mat`** — cheap, and the site collects form submissions.

### 1.5 Social profile links absent from the page body

Facebook and Zalo appear in `sameAs` schema and in the floating contact widget, but the crawler found no social profile links in header or footer on any of 21 pages. Add them to the footer. Costs nothing, and it's a corroboration signal for the entity.

---

## Tier 2 — AI / answer-engine visibility

`gbp-seo-audit.md` already flags this as the highest-leverage AI move, and the audit backs it up. GEO score 93.

| # | Finding | Fix |
|---|---|---|
| 1 | **`/llms.txt` → 404** | Static file in `public/`. NAP, service list, price ranges, service area (Ninh Kiều, Bình Thủy, Cái Răng, Ô Môn, Thốt Nốt), Mitadoor dealer status. Cheapest AI-visibility win on the list. |
| 2 | **No date signals on 18 of 21 pages** | No `datePublished`/`dateModified`, no `<time>` elements. On pages titled *"Báo Giá … 2026"* this is a real freshness gap — an LLM has no way to know the price table is current. |
| 3 | **Blog missing `BreadcrumbList`** — 4 pages | `/blog` and all three posts. Ward and service pages have it; blog doesn't. |
| 4 | **`Article` schema incomplete** — 3 posts | Missing `image`, `mainEntityOfPage`, one missing `description`. |
| 5 | **`WebSite` schema has no `SearchAction`** | Minor — sitelinks searchbox. Skip unless the site has search. |
| 6 | **Schema drift on 4 pages** | JSON-LD `description` doesn't match visible page text. Worth a look — the AI/GEO rules penalise it and it's a two-minute fix per page. |
| 7 | **3 orphan sitemap URLs** | `/blog/nhom-duc-vs-thep-tinh-dien` + 2 others are in the sitemap but linked from no crawled page. Directly relevant to Wall 2 — an unlinked page is a page Google won't spend crawl budget on. |

✅ **Keep the `aggregateRating` decision as-is.** The audit did not push for it, and your reasoning in `gbp-seo-audit.md` ("Deliberately not done") is correct — 21 Google reviews emitted as site schema is a structured-data violation.

---

## Tier 3 — Performance & accessibility hygiene

Mobile-first Vietnamese audience on 4G. These are the ones that actually cost you.

| Finding | Detail | Impact |
|---|---|---|
| **45 images (95.7%) missing `width`/`height`** | Homepage | CLS. Use `next/image` — it emits dimensions automatically. |
| **45 images not using `srcset`** | Homepage | Mobile users downloading desktop-size images. |
| **2 above-fold images have `loading="lazy"`** | All 21 pages | Actively delays LCP. Hero image needs `priority` / `fetchpriority="high"`, never lazy. |
| **Homepage HTML is 240 KB** | text-to-HTML ratio 11.5% | 27 KB of text in 240 KB of markup. Also `/sua-chua-cua-cuon-can-tho` 132 KB, one blog post 101 KB. |
| **16 font files loaded** | 13 pages | Cut to 2–3 weights. Vietnamese subsets are large; this is real bytes. |
| **1 render-blocking script in `<head>`** | All pages | Add `defer`. |
| **66 KB inline JS across 11 scripts** | `/sua-chua-cua-cuon-can-tho` | Externalise. |
| **DOM 924 nodes** | Homepage | Borderline (<800 recommended). Low priority. |
| **No `alt-svc` header** | All | Informational — Vercel serves HTTP/2. Ignore. |
| **Response time 548 ms** | `/cua-cuon-ninh-kieu` | Single page, cold cache. Everything else was a Vercel `HIT`. Ignore. |

**Accessibility:**

- **No skip link** — all 21 pages.
- **Price tables missing `<th scope>`** — 9 pages. This one is dual-purpose: proper table headers are also how Google and LLMs extract price data. Given `adoor.com.vn` ranks #1 on `báo giá cửa cuốn Cần Thơ` on published tables (§12.5 item 5), make yours machine-readable.
- **2 of 11 form inputs unlabeled** — homepage.
- **Heading order skips a level** — 5 ward pages (`/cua-cuon-cai-rang`, `/cua-cuon-binh-thuy`, `/cua-cuon-ninh-kieu`, `/cua-cuon-o-mon`, `/cua-cuon-thot-not`). Same template, one fix.
- **Invalid nesting `<a> > <div>`** — every page. Same component.
- **Duplicate headings** — `/sua-chua-cua-cuon-can-tho`, 3 duplicated texts across 6 occurrences.

---

## ⚠️ False positives — do not act on these

The tool's content analyzer is English-language. Roughly 60% of the report's headline severity is an artifact of that.

| Flagged | Reality |
|---|---|
| **`content-keyword-stuffing` — 21 pages, "critical"** | **Ignore completely.** The analyzer tokenizes Vietnamese by syllable and applies an English stopword list. Its "overused words" are `000` (from prices like `1.200.000đ`), plus `cao`, `kinh`, `nhi`, `trong`, `chi` — Vietnamese syllables and function words. On the homepage it counted `contentWords=275` out of `totalWords=2383`, i.e. the stopword filter collapsed. **Do not rewrite any copy over this.** |
| **`cwv-*` "could not measure" — 105 warnings** | Artifact of `--no-cwv`. Not a finding. Real CWV needs a PageSpeed Insights run. |
| **`content-reading-level` "too simplistic (5th grade)" — 20 pages** | Flesch-Kincaid on Vietnamese text. Meaningless. |
| **`eeat-citations` "no links to .gov/.edu"** | Irrelevant for a door installer. |
| **`eeat-disclaimers` "YMYL Financial"** | Triggered by price figures in the motor comparison post. Not YMYL. |
| **`eeat-author-expertise` / `eeat-editorial-policy`** | Blog-publisher rules. A trade business doesn't need an editorial policy. |
| **`content-article-links` link density** | False. |
| **`social-share-buttons`** | Share buttons on a Cần Thơ door-installer page will not be used. Skip. |

---

## What this changes about the plan

Nothing strategic. It **corroborates** it.

`search-domination-plan.md` §2 called Wall 2 *"an authority problem, not a quality problem."* An independent 251-rule crawler scoring the site 96/A with zero broken links, zero redirect issues and 100/100 on technical SEO, crawlability, mobile and JS rendering is about as clean a confirmation as you'll get. There is no hidden technical defect suppressing these pages.

**Sequence:**

1. **Decide the homepage H1 / hub conflict and ship `/cua-cuon-can-tho`.** Blocked on you, not on work. Nine days idle.
2. **One hygiene PR** — headers, titles, descriptions, `/lien-he` + `/gioi-thieu`, hero image `priority`, footer social links. Half a day.
3. **`llms.txt` + date signals.** An hour.
4. **Back to §6 citations.** That is still the only thing that moves rankings.

Re-run to verify: `seomator audit https://hungthanhphat.vn --crawl -m 40 --refresh --format llm -o audit.xml`

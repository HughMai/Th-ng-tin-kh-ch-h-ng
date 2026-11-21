# HTP On-Page vs Competitors — page-by-page, per money keyword

**Run:** 2026-07-31. Companion to `htp/backlink-analysis.md` (off-page) and `htp/competitor-analysis.md` (market/offer). This file answers a different question: **head-to-head, does HTP's page beat the page that outranks it?**

Method: fetched HTP's money pages + the competitor pages ranking above them (Firecrawl, live HTML), parsed each for word count, heading structure, schema types, FAQ, price signals, ward coverage, freshness, title/H1. Every number is from parsed HTML, not inference. Word counts for image-heavy WordPress competitors are visible-text only, so their real "content" is even thinner than the number suggests.

## The headline inverts the usual SEO story

**HTP's pages are already better than the pages beating them — on content.** On the two head terms where HTP has a dedicated page, it wins nearly every on-page dimension. This is strong confirmation that the gap is **off-page** (domain age, GBP prominence, exact-match domains, citations), not on-page. You cannot out-content your way past this because you're already ahead on content.

## The scoreboard

★ = HTP. Bold = winner of the row.

### "cửa cuốn cần thơ"
| Page | Words | FAQ | Price tbl | Wards | 2026 | Schema types |
|---|---|---|---|---|---|---|
| ★ HTP homepage | 2054 | – | – | 5 | Y | 12 |
| ★ HTP /cua-cuon-nhom-can-tho | 1154 | **Y** | **Y** | **8** | Y | **17** |
| #1 cuacuoncantho.com | **393** | – | – | 4 | – | 1 |
| #6 cuacuoncuakeocantho.vn | 1375 | – | – | 2 | Y | 10 |

The **#1 result is a 393-word, single-schema, image-dump page.** It ranks on an **exact-match domain** (cuacuoncantho.com = "cua cuon can tho") + title/H1 that are literally the exact phrase "CỬA CUỐN CẦN THƠ" + age. HTP's dedicated cửa-cuốn page is 3× the content with FAQPage + Service + BreadcrumbList schema, a price table, and all 8 wards. It loses purely on the three off-page/exact-match signals.

### "cửa kéo cần thơ"
| Page | Words | FAQ | Price tbl | Wards | 2026 |
|---|---|---|---|---|---|
| ★ HTP /cua-keo-can-tho | **1045** | **Y** | **Y** | **8** | Y |
| #1 cuacuoncuakeocantho.vn/lap-dat… | 554 | – | – | 1 | – |

**The #1 cửa-kéo page is literally a 404** — its title is "Không Tìm Thấy Trang" (Page Not Found), yet it's still indexed and ranking. HTP's page beats it on every dimension by a wide margin. This is the **most winnable head term** — HTP should overtake it as GBP/age accrue, with zero further content work.

### "cửa nhôm kính cần thơ"  ← the one real content gap
| Page | Words | FAQ | Price tbl | Wards | 2026 | Intent |
|---|---|---|---|---|---|---|
| ★ HTP /cua-nhom-kinh-can-tho | 1237 | Y | Y | **8** | Y | benefit-led |
| #1 dichvucantho.com | **3649** | – | Y | 1 | Y | **báo giá / pricing** |
| #3 Toàn Hưng nhomkinhcantho.com.vn | 1444 | – | – | 1 | Y | catalog |

Here the #1 genuinely out-depths HTP: **3649 words vs 1237**, and its whole frame is **"Báo Giá Thi Công Cửa Nhôm Kính Cần Thơ 2026"** — pricing intent. HTP's page is benefit-led ("Nhà phố của bạn nhìn khác hẳn…"). Two gaps: raw depth, and **searcher-intent** — many "cửa nhôm kính cần thơ" searchers want a price, and dichvucantho answers that on the page. (Note: dichvucantho's body still says "2022 TẠI TÂM NGUYÊN" — stale content wearing a 2026 title. Beatable with genuinely fresh depth.)

## Where HTP already wins (don't touch)
- **Schema**: HTP money pages emit 17 types (HomeAndConstructionBusiness + Service + FAQPage + BreadcrumbList + geo/NAP/hours). No competitor exceeds 10, most have 1.
- **FAQ**: HTP has FAQPage on every money page. **No competitor has one.** This is HTP's best shot at rich-result real estate and AI-answer citation.
- **Ward coverage**: HTP names all 8 Cần Thơ wards per page; competitors name 1–4.
- **Freshness**: HTP is genuinely 2026; several competitors fake it (2026 title, 2022 body).

## What this means for "drive to #1"

The two head terms (cửa cuốn, cửa kéo) are **not** on-page problems. Pouring more words into those pages is wasted motion — you're already ahead. Those are won off-page: reviews, GBP, citations, age (see `backlink-analysis.md` action list).

Only **three** on-page levers survive this analysis:

1. **[REAL WIN] Deepen /cua-nhom-kinh-can-tho toward pricing intent.** The #1 is a 3.6k-word báo giá page. Add a substantial, genuinely-2026 pricing/spec section (hệ Xingfa vs hệ thường, kính options, giá theo m², what drives cost) and interlink hard with /bang-gia-cua-nhom-kinh-can-tho. This is the one page where more/better content directly closes a measured gap.

2. **[ARCHITECTURE — needs Hughie's call] No exact-match "cửa cuốn Cần Thơ" page.** HTP's cửa-cuốn depth lives on /cua-cuon-nhom-can-tho (targets "cửa cuốn *nhôm*"); the head term relies on the homepage, which is diluted across all 3 products (0 prices, no on-page FAQ). The #1 competitor wins with a page that is 100% about the exact phrase. Options: (a) sharpen the homepage's cửa-cuốn focus, or (b) add a dedicated /cua-cuon-can-tho landing page. Both interact with the **locked** homepage-H1 rule in the site's CLAUDE.md — so this is a decision to make, not a silent edit.

3. **[FREE] Ride out cửa kéo.** #1 is a 404. No content work needed; win it with GBP/age.

## Method caveat
Competitor word counts are visible-text from a single live fetch; JS-heavy pages may under-count, image-heavy pages already under-count "real" content. The *direction* of every gap (who's deeper, who has FAQ/schema/pricing) is robust; treat exact word numbers as ±15%.

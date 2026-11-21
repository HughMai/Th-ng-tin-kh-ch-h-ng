# HTP: GEO / AI-search analysis, hungthanhphat.vn (2026-11-19)

Follow-up to [`aeo-plan-2026-11-07.md`](aeo-plan-2026-11-07.md), 12 days on. Run with the claude-seo
`seo-geo` skill (v2.6.2). Method: live fetch of robots.txt, llms.txt, sitemap and 7 pages, each
requested with 11 crawler user-agents; JSON-LD, heading and phone extraction from the server HTML;
RDAP and a live fetch of `hungthanhphatdoor.com`; the 5 canthoreview.vn door lists checked for
HTP; the undeployed branch in `C:\Users\mth97\Website-HTP-aeo` diffed against `origin/main`.
**Not measured this run:** live AI Mode / ChatGPT / Perplexity answers (no DataForSEO; re-run
`bash htp/research/ai-mode-snapshot.sh` for that). The 7 Nov baseline stands: **AI Mode recommends HTP in 0 of 8
"where do I order" questions.**

---

## TL;DR

**GEO readiness: 61/100.** This is this skill's own checklist score, not a predicted citation
rate. The site itself is strong (19/20 technical). The score is held down by off-site authority
(6/20), and none of the 7 Nov off-site actions has happened yet.

| 7 Nov action | Status 19 Nov |
|---|---|
| #1 Retire `hungthanhphatdoor.com` with a 301 | **Not done.** Still on Nasani NS, serving the old site (200), no redirect. **Expires 24/11, in 5 days** |
| #2 Get onto the canthoreview lists | **Not done.** HTP is on 0 of 5 lists |
| #3 Deploy `seo/aeo-mien-tay` | **Not done, and now unsafe as-is.** See below |

**⚠ Do not deploy the AEO branch as it stands.** It is uncommitted, built on the 9 Aug base and
26 commits behind main. It also hard-codes the **old hotline 0945 042 345 in 12 places**
(`public/llms.txt`, `lib/site-data.ts`, the new miền Tây page). Since the 17 Nov decision the
hotline is **0963 021 639 · 0913 574 077**, and that's what all live pages and the schema now use.
Shipping the branch would reintroduce a NAP conflict, the exact thing that confuses AI engines.
The 7 Nov info pack in §4 of the plan has the same stale number and says "bồi thường **200%**".
The live site says **100%**. Fix both before anything goes to TopAZ.

---

## 1. Score breakdown (heuristic)

| Category | Weight | Score | Why |
|---|---|---|---|
| Citability | 25 | 14 | FAQ blocks and listed prices on every money page. But no self-contained "nên đặt ở đâu / ai làm uy tín" answer (that is in the undeployed branch). Prices are now "Liên hệ" on many pages, so AI has fewer quotable facts |
| Structural readability | 20 | 15 | Clean single H1, 25–32 H2/H3 per page, 6–9 question headings on service pages. `bao-gia-cua-cuon-can-tho` has **0** question headings. H1s are long sales lines (e.g. nhôm kính: "Nhà Phố Của Bạn Nhìn Khác Hẳn…"), not "what this page is" |
| Multi-modal | 15 | 7 | 122 công trình pages with real photos. But 95 have no location, and there is **no video** on any page checked |
| Authority & brand | 20 | 6 | No visible or schema `dateModified` on any money page (only the blog has dates). No named person or author. Absent from every canthoreview list. Old domain contradicts the brand. No Wikipedia/Wikidata entity |
| Technical accessibility | 20 | 19 | Fully server-rendered (1,500–2,800 words in raw HTML). Every crawler gets 200. `HomeAndConstructionBusiness` + `Service` + `FAQPage` + `BreadcrumbList` on every money page. 148-URL sitemap. −1: `/llms.txt` is the 9 Aug version |
| **Total** | 100 | **61** | |

## 2. Platform readiness (qualitative, not measured)

| Platform | Readiness | Main blocker |
|---|---|---|
| Google AI Overviews | Medium | Ranks on page 1 for few money queries. AIO cites what already ranks |
| Google AI Mode | Low | Shortlists copy canthoreview, where HTP is absent. It reads the old domain as the "official site" |
| ChatGPT Search | Low–medium | Reads Bing. Bing Webmaster import (7 Nov #5) status unknown, so check it |
| Perplexity | Low | Leans on community sources (Reddit/forums/Facebook). HTP has little there |

## 3. AI crawler access (each user-agent checked separately on `/cua-cuon-can-tho`)

robots.txt is `User-Agent: * / Allow: /` with a sitemap line. No bot-specific rules, and Vercel
did not challenge any of them.

**Search citability:**
- `Googlebot` → 200: eligible for Google Search, AI Overviews and AI Mode
- `OAI-SearchBot` → 200: citable in ChatGPT Search
- `Claude-SearchBot` → 200: citable in Claude search
- `PerplexityBot` → 200: citable in Perplexity
- `bingbot` → 200: Bing index (feeds Copilot and ChatGPT search)

**Training-only (licensing choice, no effect on search visibility):**
- `GPTBot` → 200 (OpenAI training)
- `ClaudeBot` → 200 (Anthropic training)
- `Google-Extended` → 200 (Gemini/Vertex training and grounding; not Google Search inclusion)
- `CCBot` → 200 (Common Crawl)
- `Bytespider` → 200 (ByteDance)

**User-triggered:** `ChatGPT-User` → 200.

No change needed. Allowing everything is right for a local business that wants to be named.

## 4. llms.txt

Present, 5.2 KB, says "Cập nhật lần cuối: 2026-08-09". Its phones match the live site. It
predates the 10–14/11 catalogue, price-gate and offer changes. Per Google's AI optimization guide it
has **no effect on Google Search**, and claude-seo gives it no score weight. It may help non-Google
crawlers. Refresh it when the AEO branch ships, with the **current** hotline. Low priority.

## 5. Brand-mention signals

| Source | HTP presence |
|---|---|
| canthoreview.vn (5 door lists the AI copies) | **0 / 5** (re-checked today) |
| Old domain `hungthanhphatdoor.com` | Live, says "CÔNG TY NHÔM KÍNH HƯNG THÀNH PHÁT DOOR", phones **0973 695 058 · 0888 413 186**, no link to hungthanhphat.vn |
| Google Maps / GBP | In schema `sameAs`. Review count not re-checked |
| Facebook page | In schema `sameAs` |
| YouTube | None found on the site, and no channel in `sameAs`. YouTube mentions correlate most strongly with AI visibility (Ahrefs, 75k brands, 2025-12; correlation only) |
| Wikipedia / Wikidata / Reddit | None |

## 6. Passage-level citability

**Already quotable (keep):** the FAQ blocks on `cua-cuon-can-tho` (7 question headings),
`sua-chua-cua-cuon-can-tho` (9) and `cua-nhom-kinh-can-tho` (8); the blog comparison
"Nhôm đức hay thép tĩnh điện" (dated, 6 question headings); the "Từ 2005, đơn vị đầu tiên sản xuất
và lắp đặt cửa cuốn tại Cần Thơ" claim (a unique, checkable fact).

**Missing:** a 2–4 sentence answer high on each money page to the exact question the AI is
asked, e.g. "Đặt cửa cuốn ở đâu uy tín tại Cần Thơ?". The branch has these. Rebase it, don't rewrite it.

## 7. Server-side rendering

Pass. All content, FAQ text and JSON-LD are in the first HTML response, 1,115–2,792 words per page.
No JavaScript dependency for the text that matters.

---

## 8. Top 5 changes, ranked by impact

| # | Change | Who | Effort | Deadline |
|---|---|---|---|---|
| 1 | **Decide the old domain now; the 7 Nov premise has shrunk.** That decision assumed 17 days of 301; 5 are left. Option A (as decided): let it expire. Option B (**recommended**): renew 1 year (a few hundred thousand đồng), add it in Vercel → Domains, switch nameservers off Nasani so the existing 301 (`c7e7774`) takes over, then let it lapse in 2027. B gives Google months to re-point "official site" to hungthanhphat.vn. It also keeps a squatter from putting your brand on their phone number while AI still calls the domain yours | You | 30 min | **before 24/11** |
| 2 | **Fix and ship the AEO branch.** Commit the work, rebase onto main, replace 0945 042 345 → 0963 021 639 (báo giá) / 0913 574 077 (kỹ thuật), check that no "200%" made it in, rerun lint + build + e2e, then deploy | Claude can do it; you approve | ~1 hr | this week |
| 3 | **Call TopAZ / canthoreview (0795 567 268)** using the plan's §4 script, *after* correcting the info pack's hotline and "200%" → "100%" | You or Dad | 30 min | this week |
| 4 | **Add `dateModified` (schema + one visible "Cập nhật: …" line) to every money page**, set from the real edit date. SE Ranking's 1.3M-citation study saw ~3× more citations for pages updated within 3 months (correlation) | Claude | 30 min | with #2 |
| 5 | **Put a location on công trình pages** (95 of 122 have none) and **start a YouTube channel** of 20–40 s job clips titled "Lắp cửa cuốn tại [phường], Cần Thơ", linked from `sameAs` | Dad knows places; you film | ongoing | — |

## 9. Schema recommendations

- `dateModified` + `datePublished` on every `Service` / `WebPage` (see #4).
- `telephone` in international form `+84963021639` (the local form works, the international one is safer). Keep both hotlines in `contactPoint`.
- Add the YouTube channel and (once listed) the canthoreview profile to `sameAs`.
- `areaServed`: list the provinces you actually take jobs in (Vĩnh Long, An Giang, Đồng Tháp, Cà Mau…) instead of the broad "Đồng bằng sông Cửu Long". The branch already does this for the miền Tây page.
- Do **not** add self-written `aggregateRating` to the business schema. Google ignores self-serving LocalBusiness review markup, and it can draw a manual action.

## 10. Content rewrites (specific)

- **`/bao-gia-cua-cuon-can-tho`:** add 3–4 question H2s ("Cửa cuốn bao nhiêu tiền 1m²?",
  "Giá đã gồm motor và lắp đặt chưa?", "Vì sao giá cửa cuốn chênh nhau?"), each with a 2–3 sentence answer
  that has a number in it. Today 0 of its 32 headings is a question. This is the page AI Mode cited
  *Adoor* for instead of you.
- **H1s on nhôm kính / cửa kéo / sửa chữa:** lead with the category + place, keep the promise after the dash.
  E.g. "Cửa Nhôm Kính Cần Thơ — Cách Âm, Cách Nhiệt, Bền 20 Năm". The cửa cuốn page already does this.
- **Homepage H2 "21 năm làm nghề — chưa một khách nào gọi lại vì sai vật liệu":** a strong claim,
  but AI can't verify it. Follow it with the 2005 / "đơn vị đầu tiên" fact and the review count.

---

## Not recommended

Keyword-stuffed GBP name, mass-generated province pages (doorway / scaled-content policy), paid
or scripted reviews, and treating llms.txt as a ranking lever. Same as 7 Nov.

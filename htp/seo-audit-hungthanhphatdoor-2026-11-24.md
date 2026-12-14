# SEO audit — hungthanhphatdoor.com (legacy domain) — 24/11/2026

Live checks at 07:27 UTC: RDAP (Verisign), DNS, a full crawl of the 221 sitemap URLs, and the redirect config in `Website-HTP/next.config.mjs`. No Search Console, PageSpeed or backlink API data (no credentials configured), so Core Web Vitals, AI-readiness and link counts were **not measured**.

## Verdict

**Don't optimise this site. Renew the domain today and 301 it into hungthanhphat.vn with a page-by-page map.** Its only SEO value is the brand ranking and link equity it can pass on (it ranks #1–3 for the brand search per the 12/11 and 19/11 checks). On its own it scores about **37/100**, measured only on the categories I could check.

| Category (weight) | Score | Why |
|---|---|---|
| Technical (22) | 45 | Domain **expired 03:57 UTC today, not renewed**. Sitemap namespace is invalid (`https://www.sitemaps.org/...` instead of `http://`). Every `lastmod` is the time of the request. `HEAD /` returns 500. Crawlable, HTTPS, robots.txt fine. |
| Content (23) | 35 | 39 district/province doorway pages; Ô Môn vs Ninh Kiều office-glass pages are **99% identical** (627 words each) |
| On-page (20) | 25 | **155 / 221 pages have an empty `<title>`**; 162 have no usable meta description |
| Schema (10) | 40 | One `Organization` block (no `LocalBusiness`); a `sameAs` URL has a stray tab character |
| Images (5) | 55 | 50 / 51 homepage images have alt text; many product PNGs are 0.5–1.4 MB |
| Performance, AI readiness | n/a | Not measured |

## Findings, by priority

### Critical — today

1. **The domain has expired and has not been renewed.** RDAP: expiration `2026-11-24T03:57:54Z`, last changed `2025-11-24`, registrar P.A. Việt Nam, nameservers still `ns1-3.nasani.vn`. It still resolves (210.211.119.42) and serves 200, so it is in the registrar's post-expiry grace window. If it passes grace → redemption → drop, anyone can register it and pick up HTP's brand traffic.
   - *Fix:* renew at P.A. Việt Nam today, for at least 2 years (Google wants the redirects kept for a year or more).
   - *How we'd know it failed:* RDAP `expiration` doesn't move to 2027+ within 24 h of payment.

2. **The 301 map that's ready to ship sends 220 of 221 URLs to the homepage.** `next.config.mjs` (commit `c7e7774`, July) was written for "93 live URLs". Only 1 of its 8 specific rules (`/tu-nhom-kinh-gia-dinh`) matches a URL in today's sitemap. Google usually treats a mass redirect to the homepage as a soft 404, so most of the equity those pages carry would be dropped.
   - *Fix:* replace the 8 hand-picked rules with keyword rules (first match wins). Tested against all 221 URLs, they place **206** on a topical page:

     | Old slug contains | → hungthanhphat.vn | URLs |
     |---|---|---|
     | `sua-cua-cuon` / `sua-chua-cua-cuon` | `/sua-chua-cua-cuon-can-tho` | 1 |
     | `phu-kien-cua-cuon`, `motor` | `/phu-kien-cua-cuon-can-tho` | 3 |
     | `bao-gia` / `bang-gia` | `/bao-gia-cua-cuon-can-tho` | 1 |
     | `cua-cuon` | `/cua-cuon-can-tho` | 50 |
     | `cua-keo` | `/cua-keo-can-tho` | 16 |
     | `lan-can`, `cau-thang` | `/lan-can-nhom-kinh-can-tho` | 15 |
     | `phong-tam` | `/san-pham#phong-tam-kinh` | 8 |
     | `tu-…` (tủ nhôm kính, tủ bếp) | `/san-pham#tu-nhom-canh-kinh` | 20 |
     | `vach` | `/san-pham#vach-kinh-cuong-luc` | 9 |
     | other `kinh-…` (kính cường lực, kính sọc…) | `/san-pham#cua-kinh-cuong-luc` | 43 |
     | `nhom`, `xingfa`, `slim`, `maxpro`, `kinlong` | `/cua-nhom-kinh-can-tho` | 29 |
     | other `phu-kien-…` (glass hardware brands: papo, draho, janus…) | `/cua-nhom-kinh-can-tho` | 11 |
     | everything else (`/`, `/gioi-thieu`, `/lien-he`, policies, `/tin-tuc`…) | `/` | 15 |

     Google drops `#fragments`, so the `/san-pham#…` rows consolidate into `/san-pham`, but visitors still land on the right block. Check the order: "other `kinh-`" catches some nhôm kính company pages (`/cong-ty-nhom-kinh-uy-tin-tai-can-tho`), so put the `nhom` rule above it, or accept the overlap.
   - *How we'd know it failed:* on a sample of old URLs, `curl -sI` shows anything other than one `301` hop to the expected target.

3. **The redirects only work once DNS points at Vercel, and it still points at Nasani.** Steps: (a) Vercel → Website-HTP project → Domains: add `hungthanhphatdoor.com` and `www.hungthanhphatdoor.com`. (b) At P.A. Việt Nam, either switch nameservers to Vercel, or set `A @ 76.76.21.21` and `CNAME www cname.vercel-dns.com`. Use whatever Vercel shows in its Domains screen. (c) Deploy the new map.
   - *How we'd know it failed:* `curl -sI https://hungthanhphatdoor.com/cua-nhom-xingfa` returns `200 Server: Apache` instead of `308/301` from Vercel.

### High — the same week the redirects go live

4. **Search Console Change of Address.** Verify `hungthanhphatdoor.com` as a Domain property, then use Settings → Change of address → `hungthanhphat.vn`. This is the strongest signal Google offers for moving a domain, and it needs step 3 live first.
   - *Leading indicator:* the old domain's indexed pages fall and the brand query shows hungthanhphat.vn in its place within 2–6 weeks.
5. **The old contact form leaks leads.** `/lien-he` posts to `/lien-he-post` on the Nasani CMS, which nobody monitors. The redirect removes it, which is one more reason not to delay.
6. **The old site's phone numbers and name don't match the live NAP.** Its address, 235–237 (281 cũ) Võ Văn Kiệt, matches Google Business Profile and the website footer. (Corrected the same day: the first version of this report called "235" wrong; the outlier is the "230" in Enki's `context/business-htp.md` and root `CLAUDE.md`, as `LOCAL-SEO-ANALYSIS-hungthanhphat.vn.md` noted on 19/11.) The conflict is the phones, **0973 695 058 · 0888 413 186** instead of 0963 021 639 · 0913 574 077, and the name "Công ty Nhôm Kính Hưng Thành Phát Door". Local search reads this as a conflicting citation. The redirect fixes it on this site; directories that copied the old phones still need correcting.

### Not worth fixing (the site is being retired)

The empty titles, doorway pages, sitemap namespace, `lastmod`, `HEAD` 500 and schema. Each is real, but the 301 makes all of them irrelevant. Only fix them if you decide to keep running the old site, which I don't recommend: two sites splitting one brand is the bigger problem.

## Sequence

Renew (1) → add domain to Vercel + DNS (3) with the new map (2) deployed first → verify with curl → GSC Change of Address (4) → watch the brand SERP weekly.

## Leading indicators to monitor (no re-audit needed)

- RDAP expiry date for hungthanhphatdoor.com (moves to 2027+)
- `curl -sI` on 5 old URLs returns a single 301 to the mapped page
- GSC (new property): "Pages" → indexed count for the old domain trending to 0
- GSC (hungthanhphat.vn): impressions on brand queries ("hưng thành phát door", "hung thanh phat cần thơ") rising

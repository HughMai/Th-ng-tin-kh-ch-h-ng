# HTP Backlink & Citation Analysis — Cần Thơ door market

**Run:** 2026-07-23. Companion to `htp/competitor-analysis.md` (market/offer gaps) and `htp/competitor-pricing.md` (price tables).

## Method & its limits — read this before trusting any number

I do **not** have Ahrefs / SEMrush / Majestic / DataForSEO. Those own crawled link indexes; nothing free reproduces them. So "how many backlinks" cannot be answered as a true total by me, and any number claiming to be one would be invented.

What I did instead, all verifiable:
1. Pulled the live SERP (Firecrawl, VN locale) for the three money keywords — 60 results.
2. Identified the real Cần Thơ competitor set, excluding national distributors (Austdoor/Adoor/Alpha-brand pages).
3. For each competitor domain, searched `"domain"` to discover pages referencing it → **distinct referring domains (lower bound, search-discoverable only)**.
4. **Fetched each candidate source page and parsed `<a href>` + `rel`** to separate a real followed backlink from a nofollow link from an unlinked text mention.

Step 4 is the part that matters and the part most audits skip.

## Headline finding

**The Cần Thơ door market has essentially no followed backlinks — for anyone.**

Every ranking directory, toplist and aggregator I checked lists businesses as **plain text (name, address, phone) with no outbound link at all**, or links `nofollow`. Across 9 source pages audited, total followed links to any door company: **zero**.

Competitors are not beating HTP on link equity. They are beating it on **citations, GBP, and age**. That changes what's worth doing.

## ✅ GSC-verified link profile — 2026-07-31 (authoritative, supersedes the estimates below for HTP itself)

Pulled from **Search Console → Links** on `sc-domain:hungthanhphat.vn`. This is Google's own data, not search-discovery inference.

**Total external links: 242.** So the answer to "do I have any backlinks" is *yes* — but read the shape before celebrating.

| Linking site | Linking pages | **Target pages** |
|---|---|---|
| nhungtrangvang.com | 109 | **1** |
| trangvangvietnam.com | 70 | **1** |
| yellowpages.vn | 38 | **1** |
| yellowpages.com.vn | 15 | **1** |
| niengiamtrangvang.com | 9 | **1** |

**Top linking text:** `www hungthanhphat vn` · `(empty)` · `http hungthanhphat vn`

### What this actually is

**One directory listing, syndicated 242 times.** All five domains are mirror properties of the same operator (Yellow Pages Vietnam / Trang Vàng). Every one of them links to exactly **one** target page — the homepage — from 241 category, province and tag pages inside their own network. Not a single deep link to any service or ward page.

Anchor text is raw-URL only. No keyword anchors, which is consistent with an auto-generated directory record rather than an editorial mention.

| Dimension | Verdict |
|---|---|
| Referring domains | **5 — effectively 1** (single operator, mirrored) |
| Link equity for organic rank | **≈ zero.** Trang Vàng nofollows all outbound links (verified 07-23 by parsing source pages; carried over — the specific 2026 source pages are not in Google's index, so not re-verified today) |
| Value as a **local citation** | **Real.** Trang Vàng is Vietnam's largest business directory and the market's biggest citation source. NAP consistency here feeds GBP prominence |
| Deep links | **None.** 100% homepage |

### Consequences

1. **Plan action 2.7 (Trang Vàng / yellowpages.vn) is already done** — HTP is in the network. Don't re-submit; **claim and correct** the existing record instead.
2. ⚠️ **Verify the NAP on that listing.** `competitor-analysis.md` found googlemediavn still serving the **2022 address**. If the Trang Vàng record carries the old address, that error is currently syndicated across 242 pages. This is the single highest-volume NAP risk in the profile.
3. **The link-equity conclusion is unchanged.** 242 nofollow homepage links from one operator do not move organic rank. Citations, GBP and age still decide this market — so CADOOR and the Mitadoor dealer PR (plan §6) remain the highest-value targets precisely because they are *different* sources, not more of the same one.
4. ⚠️ **Namesake contamination confirmed.** Searching the Trang Vàng network for "Hưng Thành Phát" surfaces *Thép Hưng Thành Phát* (steel), *Hưng Thành Phát Việt Nam* (paper), *Gốm Sứ Hưng Thành Phát* (ceramics), *Vòng bi Hưng Thành Phát* (bearings) — none of them HTP. Reinforces the brand-confusion hazard already logged in `competitor-analysis.md`.

## Link-source audit — who actually passes a link

| Source | Ranks for money terms | Outbound business links | Followed? |
|---|---|---|---|
| canthoreview.vn (3 toplists) | yes, page 1 | 0 | — text only |
| toplistcantho.com | yes | 0 | — text only |
| thosuacua.com | yes | 0 | — text only |
| mytour.vn (2 toplists) | yes | 0 | — text only |
| thangmaynidec.vn top10 | yes | 0 | — text only |
| topaz.vn toplist | yes | 0 | — text only |
| mivicomposite.vn | — | 0 | — text only |
| trangvangvietnam.com (Trang Vàng) | yes | 5 | **all nofollow** |
| vieclamcantho.com.vn | — | 1 | **nofollow** |

Trang Vàng is Vietnam's largest business directory and the single biggest citation source in the market — and it nofollows every outbound link.

## Per-competitor referring domains (search-discovered, social excluded)

Lower bound. Real totals are higher, but the *composition* is representative, and composition is the point.

| # | Competitor | Ref. domains | Character of the profile |
|---|---|---|---|
| 1 | nhomkinhcantho.com.vn (Toàn Hưng) | 11 | Strongest. Trang Vàng ×3, mytour, canthoreview, topaz ×2, thangmaynidec, tripi, mivicomposite, vieclamcantho (only nofollow link found). Job listings + toplists. |
| 2 | cuacuoncuakeocantho.vn | 9 | Trang Vàng ×4, canthoreview, mytour, yellowpages, nhungtrangvang. Heavy FB/TikTok/YouTube. Broadest directory spread. |
| 3 | cuacuonalpha.com | 7 | Trang Vàng, trangvangtructuyen, yellowpages, ai-hay.vn. Two are infra scanners (bgp.he.net), not real. |
| 4 | cuanhomkinhcantho.com (Dinh Cảnh) | 5 | tripi, nhomkinhmientay + BuiltWith/BGP noise. Thin. |
| 5 | phuocsanhwindow.com | 5 | mytour, thangmaynidec + social. Thin. |
| 6 | cuacuonmientay.com | 4 | Social only (FB/IG/TikTok/YT). No directories. |
| 7 | vietdungcantho.vn | 3 | FB + expired-domain tracker. **Site returns 502 Bad Gateway.** |
| 8 | quangvinhdoor.com | 3 | dongnaireview + scanner noise. |
| 9 | cuacuoncantho.com | 2 | FB + TikTok only — *and it ranks #1 for "cửa cuốn cần thơ" on an exact-match domain with almost no links.* |
| 10 | cuanhomxingfacantho.com | 2 | FB + scanner. |

**Read #9 twice.** The #1 result for your biggest keyword has two social profiles and no link profile. It ranks on exact-match domain + age + GBP. That is a beatable position.

## HTP's actual position

Search for `"hungthanhphat.vn"` returns 9 referring domains — **all nine are a different company**: Công Ty TNHH Thép Hưng Thành Phát, a steel supplier in HCMC (yellowpages.com.vn, trangvangvietnam, topsatthep, niengiamtrangvang, mytour steel toplists…). None relate to the Cần Thơ door business.

HTP's real external footprint, by NAP fingerprint (`0945042345`, `0913574077`, "Võ Văn Kiệt"):

| Source | Status |
|---|---|
| facebook.com/HTP page | Own property, not a third-party citation |
| googlemediavn.com listing | **Now returns no content** (2.2 KB, no brand mention) via both direct fetch and Firecrawl. The page recorded on 2026-07-19 with the stale 105 Đường 3/2 address no longer resolves — verify by hand in a browser; may be a bot block rather than removal. |
| pg.maptons.com, contact.page | Auto-generated Google Maps scrapes. No value, no link. |
| trangvangvietnam.com | **HTP is NOT listed** on the Cần Thơ listing pages competitors appear on. |

**Verified followed backlinks to hungthanhphat.vn: 0. Third-party citations: ~1, and it may be gone.**

Brand-confusion tax, confirmed live: searching your own brand surfaces Hưng Thịnh Phát, Huy Thành Phát, Thành Phát Door, Nam Thành Phát. Commit `c366e02` (schema `legalName`) was the right instinct — this data supports it.

## What this means

The gap is **not** link equity — nobody has any. The gap is that HTP is **absent from the citation layer** competitors occupy, and citations (consistent NAP across directories) are a documented local-pack ranking factor even when nofollow.

Ranked by leverage:

1. **Get listed on the toplists that already rank** — canthoreview.vn (TOPAZ MEDIA), toplistcantho, mytour, thangmaynidec, topaz.vn. These are page-1 pages for your money terms. No link, but referral traffic + citation + a customer reading "5 đơn vị cửa cuốn Cần Thơ" and not seeing you is a lost job. Editorial/paid — cap at nominal (action #3 in `competitor-analysis.md`).
2. **Claim Trang Vàng + Yellow Pages VN.** Every competitor is there; HTP is not. Nofollow, but it is *the* NAP anchor in Vietnam.
3. **Fix / re-create the googlemediavn listing** — verify by hand first, then correct to 235–237 Võ Văn Kiệt.
4. **GBP reviews to 20+.** With no link equity anywhere in the market, the map pack is decided by proximity, categories and reviews. This is the highest-leverage lever you own outright and the Zalo bot already asks.
5. **Do not buy links.** In a market where the whole ecosystem is nofollow/unlinked, a sudden followed-link profile is an anomaly, and PBN/paid links in VN SEO are exactly the footprint that earns a manual action.

## Re-run

Re-run this file quarterly, or after any citation push, to see whether the market's link posture changes. If a competitor suddenly gains followed links, that is a signal worth reacting to.

*Sources: live SERP + page fetches 2026-07-23. Every "0 outbound links" figure comes from parsing `<a href>` in the fetched HTML, not from inference.*

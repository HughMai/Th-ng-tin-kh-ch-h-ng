# HTP Google Ads: one landing page per sitelink

**Written:** 2026-11-12 · **Owner:** Hughie · **Planned by:** Claude Fable · **Built by:** Claude Opus 5.5 (high effort)

**Status:** live 2026-11-12 (Website-HTP `678c786`); all 10 sitelinks repointed, so §7 is done.

**Goal:** every one of the 19 sitelinks in campaign `Werich` lands on a page that opens with exactly what the sitelink promised and has one ask. Today 9 do (cross-links to the four `/lp/*` pages). This plan covers the other 10.

**Works with:** [`conversion-plan-2026-11-11.md`](conversion-plan-2026-11-11.md) (the four ad pages) and `references/landing-page-5-levers.txt`.

---

## 1. The 10 sitelinks that still land on SEO pages

Read from the live account on 2026-11-12 (Assets → Associations → Sitelink). Impressions and clicks are since Nov 10.

| # | Ad group | Sitelink text | Description lines | Lands on today | Impr / clicks |
|---|---|---|---|---|---|
| 1 | Cua cuon | Bảng giá cửa cuốn | Bảng giá niêm yết theo m² · Motor tính riêng, VAT ghi rõ | `/bao-gia-cua-cuon-can-tho` | 13 / 0 |
| 2 | Cua cuon | Cửa cuốn nhôm khe thoáng | Dòng công nghệ Đức êm, thoáng · Khảo sát đo tận nơi miễn phí | `/cua-cuon-nhom-can-tho` | 13 / 2 |
| 3 | Cua cuon | Cửa cuốn nhà xưởng | Cửa cuốn khổ lớn cho kho, xưởng · Xưởng thật ở Bình Thủy từ 2005 | `/cua-cuon-nha-xuong-can-tho` | 8 / 0 |
| 4 | Cua keo | Bảng giá cửa kéo | Giá đã gồm vật tư và lắp đặt · Báo giá rõ trước khi thi công | `/bang-gia-cua-keo-can-tho` | 25 / 10 |
| 5 | Cua keo | Cửa kéo thép Đài Loan | Cửa kéo mặt tiền nhà phố, tiệm · Không cần motor, đóng mở nhẹ | `/cua-keo-thep-can-tho` | 24 / 6 |
| 6 | Nhom kinh | Lan can, cầu thang kính | Kính cường lực, phụ kiện inox · Thi công trọn gói tại Cần Thơ | `/lan-can-nhom-kinh-can-tho` | 37 / 9 |
| 7 | Nhom kinh | Bảng giá nhôm kính | Bảng giá nhôm kính tham khảo · Đo và báo giá tận nơi miễn phí | `/bang-gia-cua-nhom-kinh-can-tho` | 35 / 7 |
| 8 | Sua chua | Sửa cửa kéo | Kẹt ray, lệch bánh xe · Chỉnh ray, thay bánh xe tại chỗ | `/cua-keo-can-tho` (an install page) | 60 / 7 |
| 9 | Sua chua | Remote, bình lưu điện | Cài lại remote tận nhà · Thay bình lưu điện bị chai | `/phu-kien-cua-cuon-can-tho` | 55 / 3 |
| 10 | Sua chua | Sửa, thay motor cửa cuốn | Motor cháy, yếu hoặc chạy giật · Thợ đến tận nơi, báo giá trước | `/sua-chua-cua-cuon-can-tho` | 2 / 0 |

What is wrong with the current destinations: each has the site menu, the footer link groups and 1,400+ words; several H1s lead with a slogan instead of the term the visitor tapped ("Bấm Remote Lúc 11 Giờ Đêm, Không Một Tiếng Động", "Cầu Thang Nhà Bạn Có Thể Nhìn Như Biệt Thự"); #8 sends a repair search to an install page.

## 2. Design rules (from the Unbounce "40 best landing pages" study)

Each rule names the example in the article it comes from.

1. **The headline is the thing they tapped.** H1 opens with the sitelink text plus "Cần Thơ" (Jet Pet: "Dog Boarding Vancouver"; blow LTD.: "Eyelash Extensions At Home", no cute copy).
2. **Give them what they came for first.** The section the sitelink promised is the first thing under the hero: the price table on a "Bảng giá" page, real job photos on a product page, the repair price list on a repair page (Spotify: "knows what you're here for and they're giving it to you, front and center").
3. **One message, repeated.** The page's term appears in the H1, the price heading, the FAQ and the closing line (Campaign Monitor: "one singular message").
4. **One ask, one field.** Install and price pages: the Zalo-number form. Repair pages: the call button. No menu, no footer link groups (Netflix: one-field form; article FAQ: "too many calls to action" is the first listed mistake).
5. **Proof at the ask, and third-party.** Google rating and a real review sentence under the button; numbers over adjectives: "★ 5.0 · N đánh giá Google", "từ 2005" (Wavehuggers: third-party scores; Class Creator: numbers above the fold).
6. **Real photos only.** Job photos from the công trình library, captioned as such (Wavehuggers: real customers beat a polished stock shot).
7. **Short, with the rest folded away.** At most about 300 visible words outside tables; FAQ and secondary price groups in accordions (HomeLoanGurus: under 200 words converts best in its category; Bariatric Eating: collapsible FAQ; Blue Forest Farms: keep it short to get contact sooner).
8. **Name the visitor's problem on repair pages.** The intro lists the symptoms in the customer's words: kẹt ray, lệch bánh xe, remote không ăn, motor cháy (Border Buddy, HomeLoanGurus: problem-first headline; Sundae: self-identifying copy).
9. **The ask follows the visitor.** Keep the existing bottom bar on phones (Panda7: floating CTA header).

Not adopted: countdown offers and promo codes (Woolx, Smalls, Wavehuggers). HTP has no real deadline, and the copy rubric forbids invented urgency.

## 3. The 10 new pages

All under `/lp/<slug>`, `noindex`, not in the sitemap, built from the existing `AdLanding` template and `lib/lp-data.ts`.

| # | New slug | H1 keyword | H1 promise | Ask | First section under the hero |
|---|---|---|---|---|---|
| 1 | `bang-gia-cua-cuon-can-tho` | Bảng Giá Cửa Cuốn Cần Thơ | Niêm Yết Theo m², Motor Tính Riêng | form | Prices: the 6 door families, then the motor table (`MOTOR`), "chưa VAT" stated |
| 2 | `cua-cuon-nhom-khe-thoang-can-tho` | Cửa Cuốn Nhôm Khe Thoáng Cần Thơ | Công Nghệ Đức, Chạy Êm, Thoáng Gió | form | Photos of khe thoáng jobs, then `NAN_DUC` prices |
| 3 | `cua-cuon-nha-xuong-can-tho` | Cửa Cuốn Nhà Xưởng Cần Thơ | Khổ Lớn Cho Kho, Xưởng | form | Photos of xưởng jobs, then prices for the large-span families |
| 4 | `bang-gia-cua-keo-can-tho` | Bảng Giá Cửa Kéo Cần Thơ | Đã Gồm Vật Tư Và Lắp Đặt | form | Prices: the `CUA_KEO` table with the small-door surcharge note |
| 5 | `cua-keo-thep-can-tho` | Cửa Kéo Thép Đài Loan Cần Thơ | Không Cần Motor, Đóng Mở Nhẹ | form | Photos of cửa kéo on nhà phố and tiệm, then prices |
| 6 | `lan-can-cau-thang-kinh-can-tho` | Lan Can, Cầu Thang Kính Cần Thơ | Kính Cường Lực, Thi Công Trọn Gói | form | Photos if real lan can jobs exist in the library; otherwise prices |
| 7 | `bang-gia-nhom-kinh-can-tho` | Bảng Giá Nhôm Kính Cần Thơ | Đo Và Báo Giá Tận Nơi Miễn Phí | form | Prices: `NHOM_KINH`, first two groups open, the rest folded |
| 8 | `sua-cua-keo-can-tho` | Sửa Cửa Kéo Cần Thơ | Chỉnh Ray, Thay Bánh Xe Tại Chỗ | call | Prices: `SUA_KEO`, open |
| 9 | `remote-binh-luu-dien-cua-cuon-can-tho` | Remote, Bình Lưu Điện Cửa Cuốn Cần Thơ | Cài Lại Remote Tận Nhà, Thay Bình Bị Chai | call | Prices: the remote and bình lưu điện rows |
| 10 | `sua-motor-cua-cuon-can-tho` | Sửa Motor Cửa Cuốn Cần Thơ | Thợ Đến Tận Nơi, Báo Giá Trước | call | Prices: the sửa motor and thay motor rows |

The promise half of each H1 repeats the sitelink's own description line, so the tap and the page say the same thing. The executor may reword a promise only to keep it true to the live site's facts.

**Form wording on price pages (1, 4, 7).** If the catalog the Zalo bot sends does contain the price list, the card says "Ghi số Zalo để nhận bảng giá đầy đủ" with the button "Nhận bảng giá qua Zalo". If it does not, keep the current wording.

## 4. Template changes

Small, and nothing changes for the four existing pages.

1. `AdLandingPage` gets `lead?: "prices" | "photos"`. `AdLanding` renders that section directly after the hero and keeps the rest of the order.
2. When `lead` is `"prices"`, the hero photo is hidden on phones, so the table is what the first scroll shows. Desktop keeps the two-column hero.
3. `ZaloQuoteCard` takes an optional `form` (default `INSTALL_FORM`), so a price page can use its own title and button label.
4. `LpSlug` gains the 10 slugs. `generateStaticParams` and the `noindex` metadata already follow the data.
5. Shared copy stays shared: the repair promises, repair steps and repair FAQ become constants used by pages 8–10 and the existing repair page. No block is pasted ten times.

## 5. Content rules

- **Nothing new is promised.** Every claim, price and time already appears on the live site or in `bang-gia-data.ts`. Where a page needs a fact the site doesn't state, the page goes without it and the executor reports the gap.
- **Prices are computed** from `bang-gia-data.ts` where the data exists. Hand-written tables (lan can, repairs) mirror the live SEO page and get a parity test, like `SUA_CUON` has today.
- **Known conflict to leave alone and report:** the repair table says "Thay motor nhập khẩu mới 1.500.000 – 4.000.000 đ", while `MOTOR` lists motor + remote at 3.300.000–5.500.000 đ. Page 10 uses the repair table only.
- **Reviews** are real Google reviews, never the family's own.
- **Voice:** `Enki/htp/copy-rubric.md` and `Website-HTP/CLAUDE.md`. Plain statements, numbers, no slogans, warranty text only as the approved phrase.

## 6. Done when

- All 10 routes build statically and return 200; unknown slugs under `/lp` still 404.
- e2e (extend `e2e/ads-landing.spec.ts`), for each new page:
  - the H1 starts with the keyword;
  - the ask (form field or call button) is inside the first 360×740 screen;
  - the promised section is the first section after the hero;
  - there is no site menu and no footer link group;
  - `robots` is `noindex` and the slug is absent from the sitemap;
  - mirrored price rows match their SEO page.
- The existing e2e suite still passes, and `next build` and lint are clean.
- Each page is checked in a headed system browser (`playwright-cli`, msedge) at 360×740 and at desktop width, with a screenshot kept for review.

## 7. Not in this build (Hughie decides)

1. Pushing to `main` (Vercel deploys on push).
2. Changing the 10 sitelinks' Final URLs in Google Ads to the new pages, keeping `utm_content=sitelink`.

## 8. After launch

Judge by sitelink, not by page count. Every sitelink is already tagged, so GA4 shows leads per page. Review after about 100 sitelink clicks in total; pages whose sitelink earns no clicks get their sitelink text changed before the page is touched.

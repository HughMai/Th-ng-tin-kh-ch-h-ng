# Google Ads setup runbook (HTP)

**Written:** 2026-11-07 · **Owner:** Hughie · **Status:** ready to run once the gates in §0 are green · **Updated 2026-11-07 evening:** launch = installs (C2), 5tr₫/month, Dad answers 0913 574 077
**Evidence:** [`reports/Effective Google Ads for HTP.md`](../../reports/Effective%20Google%20Ads%20for%20HTP.md) (deep research, 5 tracks), cross-checked by Gemini Argon and re-verified by Claude (see §11).
**Supersedes** the "Set by hand", "Assets" and "Conversions" sections of [`README.md`](README.md) and plan §3.2–3.5 wherever they differ.

Do the sections in order. Each step says where to click, what to enter and why.

---

> **2026-11-15, live account = 2 campaigns (Claude, at Hughie's request). This block is current; the older ones below are history.**
> Why: Hughie sees competition only on cửa cuốn. Installs cover the whole delta; repairs cover nội thành Cần Thơ only. Google sets locations per campaign and Maximize clicks ignores ad-group bids, so repair moved to its own campaign.
>
> | | **Werich** (installs) | **SUA-CT - Sua chua noi thanh** (repairs) |
> |---|---|---|
> | Open in Google Ads | [campaign](https://ads.google.com/aw/campaigns?campaignId=24453197704&ocid=8653545267) · [settings](https://ads.google.com/aw/settings/campaign/search?campaignId=24453197704&ocid=8653545267) · [ad groups](https://ads.google.com/aw/adgroups?campaignId=24453197704&ocid=8653545267) · [keywords](https://ads.google.com/aw/keywords?campaignId=24453197704&ocid=8653545267) | [campaign](https://ads.google.com/aw/campaigns?campaignId=24472713583&ocid=8653545267) · [settings](https://ads.google.com/aw/settings/campaign/search?campaignId=24472713583&ocid=8653545267) · [ad groups](https://ads.google.com/aw/adgroups?campaignId=24472713583&ocid=8653545267) · [keywords](https://ads.google.com/aw/keywords?campaignId=24472713583&ocid=8653545267) |
> | Locations | An Giang, Cần Thơ, Cà Mau, Đồng Tháp, Vĩnh Long (the merged provinces = khắp miền Tây; Long An is now in Tây Ninh and is left out) | 10 km around 230 Võ Văn Kiệt, Bình Thủy (nội thành) |
> | Location option | Presence only | Presence only |
> | Bidding | Manual CPC: Cua cuon ₫10,000 · Cua keo ₫5,000 · Nhom kinh ₫5,000 | Maximize clicks, CPC cap **₫4,000** |
> | Budget | ₫150,000/day | ₫50,000/day |
> | Ad groups | Cua cuon, Cua keo, Nhom kinh live; Sua chua paused | Sua chua only (17 "sửa…" keywords live); the 36 install keywords and the 3 install groups paused |
>
> - **Total ₫200,000/day ≈ ₫6,1tr/month + 8% VAT ≈ ₫6,6tr**, up from the 5tr₫ cap. Funds were "running low" on 15/11 with auto-reload off.
> - **Watch:**
>   - Google's first-page estimates (read 15/11 at the old 20 mi) are cửa cuốn ₫12–26k, cửa kéo ₫7–17k and nhôm kính ₫5–15k. At ₫10k most cửa cuốn keywords show "Below first page bid". If their impressions drop, raise Cua cuon to ₫15k.
>   - SUA-CT's ₫4k cap sits below Werich's old repair CPC (₫11k average). If it stops serving, raise the cap before widening the radius.
> - Details: `decisions/log.md` and `history/sessions.md` (Session 27), 2026-11-15.

> **2026-11-12: ads and sitelinks now land on the `/lp/*` pages.** Each ad → its own `/lp` page; 19 ad-group sitelinks, each to a distinct page with the Zalo form (repair: call bar), all `utm_content=sitelink`. Full list and reasons: `decisions/log.md` and `htp/SYSTEM-MAP.md` changelog, 2026-11-12.

> **2026-11-11, first read of the numbers (Nov 7–10): 34 clicks, ₫324,642, 2 lead taps from ads (1 call, 1 Zalo).**
> - **Conversion tracking set up (Claude, 11-11, at Hughie's request).** All three GA4 events are imported, Primary, Count = One: `call_click` → Phone call lead, `zalo_click` → Contact, `form_submit` → Request quote ("Submit lead form" isn't offered for GA4 imports). Phone call lead, Contact and Request quote are account-default and used by `Werich`; Get directions is not. Taps on the Search ad's own call button can't be conversions in Vietnam (no forwarding numbers): read them as clicks via Segment → Click type → Phone calls.
> - **Funds:** ₫140,317 left on 11-11 (under one day at ₫150,000/day), auto-reload off. Top up or the ads stop.
> - **Numbers (11-11):** the site's main number is now **0963 021 639**, second 0913 574 077; 0945 is off the site. Zalo stays on 0913. The ad's **call asset still rings 0913**: Hughie decides whether it moves to 0963. The repair-page rework is on branch `fix/ads-landing-repair` (`C:\Users\mth97\Website-HTP-ads-landing`), waiting for Hughie's go-ahead and a rebase onto today's `main`.
> - **Where the visits went:** homepage 32, `/cua-keo-can-tho` 14, repair page 6. One click came from a real repair search.
> - Details: `decisions/log.md`, 2026-11-11.

> **2026-11-10, live account = 1 campaign `Werich`, 4 ad groups (Claude, at Hughie's request).**
> - **Why:** the first 2 days (Nov 7–9) spent ~89% of ₫165,978 on broad keywords (nhôm kính, cửa nhôm, cửa kéo) that all showed the repair ad.
> - **Ad groups:**
>   - **Sua chua** (was "Ad group 1"): 6 repair keywords, the existing repair ad (Final URL updated to `/sua-chua-cua-cuon-can-tho?utm_source=google&utm_medium=cpc&utm_campaign=sua-chua`), 4 ad-group sitelinks.
>   - **Cua cuon:** 12 keywords, the C2 `Cua cuon can tho` ad, 4 ad-group sitelinks.
>   - **Cua keo:** 8 keywords, the C2 `Cua keo moi` ad, without "theo m²" until the site deploy (the live /cua-keo-can-tho prices by door size), 4 ad-group sitelinks.
>   - **Nhom kinh:** 10 keywords, the C3 `Cua nhom kinh` ad ("2026" and "Giá niêm yết theo m²" replaced with "bảng giá tham khảo" to match the live page), 4 ad-group sitelinks.
> - **Sitelinks:** removed the disapproved `/bang-gia-phu-kien-can-tho` (404) sitelink and the campaign-level sitelink associations; assigned 4 dedicated ad-group sitelinks per ad group (16 total).
> - **Paused, not removed:** all 35 broad keywords, and 13 product keywords in Sua chua.
> - **Campaign negatives:**
>   - Added: `thanh bình` / `hoà mỹ` / `hòa mỹ` (competitors seen in search terms), `kéo cũ` / `sắt cũ`, plus their unaccented spellings.
>   - Removed: `cửa kính lùa` (now a nhôm kính product).
> - **Waiting on Hughie:**
>   - ~~Google's "Local services" policy flag blocked 5 keywords until an exception is requested~~ **Exception requested 2026-11-10 (Hughie's go-ahead), all 5 "Under review":** `[lắp đặt cửa cuốn cần thơ]`, `"cửa cuốn giá rẻ cần thơ"`, `"lắp đặt cửa cuốn"` (Cua cuon), `"sửa cửa cuốn"`, `"sửa chữa cửa cuốn"` (Sua chua). If Google rejects them, it may ask for advertiser verification.
>   - Google Business Profile is linked to Ads (Tools → Data manager: "1 linked"; GA4 also linked).
>   - Location radius is 20 mi, not 15 km.
> - All four groups share one ₫150,000/day budget. Check spend per ad group every Monday (§6).

> **2026-11-09, launch switched to REPAIRS (C1).** Hughie's goal: people see the ad and tap to call Dad (0913 574 077) straight away. Repair searchers do that; install buyers compare prices first. **Build C1 from §12** with §3a's settings (CPC cap from the repair keywords). Use the call asset 0913 574 077, the shared negatives plus the 7 C1 negatives, and the ad schedule = the hours Dad can pick up. Use the launch pack in `launch/` (rebuilt for C1 + C4). The C2 install sections below stay as the next phase. Before launch, Dad confirms: (1) "thợ đến/có mặt trong ngày" and "30–60 phút" for rail jams can be honoured every ad day; (2) repairs take no deposit ("sửa xong mới thanh toán"); (3) average repair ticket and margin, for the CPL target (§7).

## Launch shape

| | Launch (phase 1) | Later |
|---|---|---|
| **C2 · Lắp mới: cửa cuốn + cửa kéo** (4 ad groups, 15 keywords, 4 RSAs) | ✅ 135.000₫/day | Max Conversions at ≥15 real leads/30 days |
| **C4 · Thương hiệu** (4 exact keywords, 1 RSA) | ✅ 10.000₫/day cap (spends only when the name is searched) | Pause test after 2–4 weeks |
| C1 · Sửa chữa | ⏸ parked | Phase 2: once C2 has a firm verdict and there's budget on top (§8.2) |
| C3 · Nhôm kính | ⏸ parked | Phase 3 |

**Decided 2026-11-07 (Hughie + Dad):**
- **Budget:** 5tr₫/month. Read here as *including* VAT, so 145.000₫/day across C2 + C4. If Dad meant 5tr₫ before VAT, raise C2 to 150.000₫/day.
- **Launch with installs**, not repairs, because installs make more money than repairs (G7).
- **Dad answers 0913 574 077**, phone and Zalo: the ads' primary number. **Mom answers 0945 042 345**, the secondary number (and the GBP/organic one).
- **Installs:** đặt cọc when the đơn hàng is confirmed, the rest paid on the delivery or installation day. Ads and site say "trả đủ vào ngày lắp đặt", not "lắp xong mới thanh toán".
- **Price per m²** is the standard for cửa kéo (and cửa cuốn).

**Cost:** at most ≈4,41tr₫/month of ad spend (145.000₫ × 30,4) + VAT. VAT is 8% until 31 Dec 2026, then 10% unless Vietnam extends the cut ([Google](https://support.google.com/google-ads/answer/2375370?hl=en)). That's ≈4,76–4,85tr₫ all in. Brand rarely spends its full 10.000₫, so expect less. Google can spend up to 2× the daily budget on a single day but bills at most 30,4× it per month.
**Why only two campaigns:** all four campaigns together cost 210.000₫/day (≈6,4tr₫/month). Splitting 5tr₫ three or four ways starves every campaign of the conversions it needs to be judged. **Breakeven:** one install job is ~3,46tr₫ gross profit, so ~1,3 jobs a month pays for the ads.

---

## How we'll know it works: cost, monitoring, accuracy

**What it costs**

| Item | Cost |
|---|---|
| Ad spend | At most 4,41tr₫/month + VAT: ≤4,76tr₫ at 8% (Nov–Dec 2026), ≤4,85tr₫ at 10% (from Jan). Billed in arrears by Google Việt Nam, or drawn from the MoMo/card balance |
| Tools | 0₫: Google Ads, Ads Editor, the Google Ads phone app, GA4, Search Console, the CRM |
| Time | Hughie: 5 min/day for the first 14 days, then 1 hour every Monday and 15 min a month. Dad and Mom: ask one question per new customer and pick the CRM source |
| Optional, later | An ads-only tracking number (Stringee/OMICall). Get a quote only if, after week 2, ad calls still can't be told apart from other calls |

**What we can see, and how well**

| How the lead arrives | What Google records | What we record | Accuracy |
|---|---|---|---|
| Form on the site | A conversion (GA4 import at launch; native once the labels are set) | CRM row tagged `google_ads:<campaign>`, with gclid and lead_id | **High**, close to 1:1 |
| Call button on the ad | A click ("Mobile clicks-to-call" in the click-type report). Never whether the call connected or booked | Dad's call log: calls to 0913 in ad hours | **Medium.** 0913 also sits on old listings, so not every 0913 call is an ad |
| Call or Zalo tap on the site | `call_click` / `zalo_click`: a tap, not a conversation | Ad visitors are routed to 0913, so it's Dad's log again | **Medium.** Taps overcount; week 2 sets the tap → real-call ratio |
| Maps / location asset (directions, calls from Maps) | Click types only | GBP number 0945, so Mom's phone | **Low.** Mixed with organic Maps calls |
| Walk-in after seeing an ad | Nothing | Only if someone asks | **Low** |

**The habit that makes it measurable:** for every new customer, Dad or Mom asks *"Anh/chị biết bên em qua đâu, thấy quảng cáo trên Google hay tìm trên bản đồ?"* and picks the CRM source. The CRM no longer defaults one. Won jobs with source Google ÷ spend = **cost per job**, the only number that decides anything. Google's "Conversions" column is an early signal, not the verdict.

**What "working" looks like (estimates; Keyword Planner on setup day replaces them):**
- **Clicks:** at a 10.000–12.000₫ average CPC, 135.000₫/day buys ~11–13 clicks a day (~350–400 a month), if a 15 km circle has that many install searches. It may not, and unspent budget isn't billed.
- **Leads:** if 3–8% of clicks become a form, call or Zalo contact, that's ~10–30 leads a month. LocaliQ's 2026 US home-improvement average is 8%. The 3% floor is a cautious guess for Vietnamese mobile traffic.
- **Breakeven:** ~1,3 install jobs a month. At a 15–25% close rate, 10 leads ≈ 1,5–2,5 jobs.
- **When we'll know:**
  - a directional read at 10 real leads (~weeks 3–6);
  - a firm verdict at 30 (~months 2–3). That's why G1 asks for 3 months.

**Monitoring:**
- Daily checks for the first 14 days (§5).
- The Monday hour (§6).
- Monthly cost per job (§6).
- Decision gates (§7).
- In Google Ads' email notification preferences, turn on the policy (disapproval) and billing emails. There's no built-in "budget spent" alert; the daily check covers spend.

---

## 0. Gates: don't open the account until these are ✅

| # | Gate | Owner | Why it blocks |
|---|---|---|---|
| G1 | ✅ **Budget: 5tr₫/month** (2026-11-07). Still confirm with Dad that it runs **3 months**. A firm verdict takes weeks 7–13, not 3 | Hughie + Dad | His rule: paid ads only with his budget OK |
| G2 | **Answering rule.** ✅ Dad answers **0913 574 077** (phone + Zalo); ✅ Mom answers **0945 042 345**. ✅ The site now shows ad visitors 0913 first (see §2b f). Still to agree: (a) Dad's hours, which become the ad schedule (the site lists 08:00–17:30 Mon–Sat); (b) missed calls returned in ≤5 min, Zalo and form leads answered in ≤5 min, install quotes in writing in ≤24 h; (d) Dad's Zalo allows messages and friend requests from strangers (Zalo → Cá nhân → Quyền riêng tư), or ad visitors' Zalo taps dead-end. *History, now resolved:* (c) **who answers 0945 042 345**. That number is on the GBP (so on Maps and the location asset), on every landing page's call button, and behind the site's Zalo button (`zalo.me/0945042345`). Ad clicks that land on the site mostly reach 0945, not Dad. Fix it one of 3 ways: someone on 0945 follows the same rule; set carrier call forwarding (busy/no answer) from 0945 to 0913 and keep the 0945 Zalo on a phone that's watched; or change the site's call/Zalo buttons to 0913 for Google Ads visitors (code; keep 0945 as the GBP/NAP number) | Family | In Oct 2026, 5 of 5 non-referral CRM leads went unquoted. Paid clicks with no answer are wasted money |
| G3 | **Accountant:** legal form (hộ kinh doanh or company; ⚠️ the site's schema already says **"Công ty TNHH SX - TM - DV Hưng Thành Phát"**, from the shop sign. If that's the registered entity, Google's VAT is deductible and Decree 330 fines are at the *organisation* rate, not the hộ kinh doanh half rate assumed in G6),  MST, exact registered name and address, and whether HTP can deduct Google's VAT (a company paying non-cash can; a hộ kinh doanh can't). Also decide **the public name** shown in advertiser verification and the Ads Transparency Center (business name vs Dad's name) | Hughie + accountant | The invoice's VAT ID can't be changed later. Verification fails if the name doesn't match the documents |
| G4 | **CRM fixes** (`product/htp-crm`): (a) ✅ **done 2026-11-07**: the source dropdown opens on "— Chọn —" and the wizard won't continue until a source is picked (`tests_smoke_source_required.py`). Not deployed yet; (b) log a báo giá **when it is sent**, not at chốt; (c) record first-response minutes on each lead | Hughie (code) | Without (a), every paid buyer is filed as a referral. Without (b), "quote sent" fires at closing |
| G5 | **Website** (`Website-HTP`), see the §2b spec. ✅ **Code done 2026-11-07, not deployed:** (a) privacy-policy page (draft until the lawyer checks it); (b) remarketing off on the Ads tag; (c) Ads conversion labels and `transaction_id`; (d) click IDs kept 90 days, latest gclid kept, gbraid/wbraid captured; (f) ad visitors see Dad's 0913 first; plus the deposit wording and the m² cửa kéo FAQ. **To finish:** review the diff, deploy, and run the §5 test lead | Hughie (code) | (a) and (b) are the minimum privacy position before the AW tag goes live. See G6 |
| G6 | **Lawyer, one question:** under the PDPL (Law 91/2025, Decree 356/2025, fines under Decree 330/2026 since 19 Aug 2026), may a hộ kinh doanh run Google Ads **conversion measurement** (no remarketing) with a privacy-policy disclosure only? Or is an **opt-in banner** required, and is a transfer impact assessment (TIA) needed? | Hughie → lawyer | See the trade-off below. GA4 has been live without a banner since 6 Nov, so the same answer covers it |
| G7 | ✅ **Decided 2026-11-07: installs (C2).** Dad: installs make more than repairs. C1 is parked. *Original question, kept for history:* **Launch campaign: repairs or installs?** Repairs are the default: cheaper clicks, faster answers. Argon's cross-check argues for installs: cửa cuốn + cửa kéo are 76% of revenue, one install job (~3,46tr₫ gross profit) covers a month of spend, and install leads arrive by form or Zalo with a gclid, while repair leads mostly tap the ad's call button, which Google can't count in Vietnam. **Rule:** if Dad's records show repairs are frequent and earn ≥~300.000₫ gross profit per job, launch C1. That's breakeven at ~160.000₫ per lead if ~60% of repair callers book, both assumptions. Otherwise launch C2 (cửa cuốn + cửa kéo) at the same 100.000₫/day, after the §8.2 copy checks. Never both on this budget | Hughie + Dad | Decides which campaign the whole budget feeds |

**The G6 trade-off, before you ask the lawyer.** The research recommends an opt-in banner with consent mode set to "denied" by default. But Google only models the missing conversions above **700 ad clicks per 7 days** per country and domain ([Google](https://support.google.com/google-ads/answer/10548233?hl=en)), and HTP will get ~12–30 clicks a day. So with a default-denied banner, every visitor who doesn't tap "accept" disappears from conversion counts, and nothing models them back. The CRM would then be the only reliable measure. That's survivable (the CRM is the real measure anyway), but know it before choosing. For scale: Decree 330 fines organisations 30–50tr₫ for collecting data without valid consent, and a hộ kinh doanh is fined at the individual rate, half that (Argon's reading of Decree 330 Art. 7(2) with Decree 118/2021; the lawyer confirms). Whatever the lawyer says, **remarketing stays off** and **no customer phone numbers are uploaded** until there's an unticked, logged opt-in (§8). **5/12/2026: Hughie overrode this for Meta** ("I care about conversion"): the Meta Pixel goes live with no banner, so site visitors can be retargeted on Facebook and Instagram (decisions log 2026-12-05). Google remarketing is still off, and the phone-upload rule stands.

---

## 1. Open the account (≈30 min)

1. Sign in with a **family-owned Google login**, not a personal one. Turn on 2-step verification.
2. Go to ads.google.com → **Start now** → **Switch to Expert Mode** → **Create an account without a campaign**. If the wizard pushes a Smart or Performance Max campaign, back out. Google stopped new Smart campaigns through the API on 23 Sep 2026, but the web UI may still offer them. Don't take one either way.
3. **Billing country** Vietnam · **time zone** (GMT+07:00) Hồ Chí Minh · **currency** VND. Currency and time zone can't be changed later.
4. **Billing profile:** the exact registered name, MST and address from G3. Payment method: a card in the same name, or **MoMo**. With MoMo the first top-up is manual (minimum 160.000₫), and MoMo says later payments are debited automatically from the linked wallet. If the account ends up on prepaid (manual) payments, ads stop the moment the balance hits 0₫, so keep a buffer and turn on low-balance emails. The invoice comes from Công ty TNHH Google Việt Nam, monthly, by the 5th business day. Check Billing → Promotions for a new-advertiser offer, and take it only if its spend condition fits the budget.
5. **Advertiser verification:** start it now (Billing → Advertiser verification). Have the registration certificate, the owner's CCCD and proof of address ready. Review takes up to 5 business days. The brand campaign makes Google ask early anyway, and business name/logo assets and the Zalo message asset require verification.
6. **Admin → Access and security:** add Hughie as Admin with his own login. Never share a password. Keep **one account**: never open a second one "to test" (Google treats that as circumventing systems, and it can suspend both accounts without warning).
7. **Recommendations → Auto-apply → turn every item off.** Several of them add broad match, add keywords or set bid targets on their own.
8. **Admin → Linked accounts:**
   - **Google Business Profile:** link it, then accept the request in GBP. This is what makes the location asset, and with it Maps eligibility, possible.
   - **Google Analytics (GA4):** property `562912877`.
   - **Search Console:** `sc-domain:hungthanhphat.vn`. This helps the call asset's phone number pass verification.

---

## 2. Conversions and website changes

### 2a. At launch: import GA4 key events (no code)

1. **GA4 → Admin → Data display → Events:** star `form_submit`, `call_click` and `zalo_click` as **key events**. This has been waiting since 6 Nov. Ignore the three `debug_source: ga4-setup` test events.
2. **Google Ads → Goals → Conversions → + New conversion action → Import → Google Analytics 4 → Web:** select the three.
3. Set each one:

| Action | Optimisation | Value (provisional) | Count |
|---|---|---|---|
| `form_submit` | Primary | 300.000₫ | One |
| `call_click` | Primary | 100.000₫ | One |
| `zalo_click` | Primary | 100.000₫ | One |

The values only matter once bidding moves to Maximize Conversions; under Maximize Clicks they're for reporting. **Taps are primary only while bidding is Maximize Clicks.** Before any switch to Maximize Conversions, demote `call_click` and `zalo_click` to Secondary (§7). Otherwise Smart Bidding would chase taps, which are cheap to trigger by accident or on purpose. Taps measure intent, not contact, which is why they're valued below a form. Re-set the values after week 2 from the real tap → call/thread ratio (§5). Leave **enhanced conversions off** for now (§8).

> **Why not the "Google forwarding number" from the old README:** call reporting, forwarding numbers and call-duration conversions **aren't offered in Vietnam** (it isn't among the 30 listed countries). Google never sees a call. Calls are counted by the site's `call_click`, the click-type report (§5) and the family's own call log.

### 2b. Website spec for G5 (`Website-HTP`)

Verified against the code on 2026-11-07:

| Change | File | Now | Needed |
|---|---|---|---|
| (a) Privacy policy | new `/chinh-sach-bao-mat` page, linked in the footer and next to every form | ✅ built (draft) | Names the recipients (Google, Vercel, Zalo/VNG, Meta if the pixel is ever set), says data may be processed outside Vietnam, explains how to withdraw. Wording checked by the lawyer (G6) |
| (b) Remarketing off | `components/Analytics.tsx` line 42 | ✅ done in code | `gtag('config', ADS_ID, { allow_ad_personalization_signals: false })`. Also GA4 → Admin → Data collection → turn ads personalisation off for Vietnam |
| (c) Native Ads conversions | `lib/track.ts`, `hooks/useLeadSubmit.tsx` | ✅ done in code. Inert until the env vars `NEXT_PUBLIC_GOOGLE_ADS_LABEL_FORM` / `_CALL` / `_ZALO` are set; the form also sends a `lead_id` that reaches the CRM note | Also fire `gtag('event','conversion',{send_to: ADS_ID+'/'+LABEL, value, currency:'VND', transaction_id})`, with labels from env vars. `transaction_id` = an ID generated per submission and sent to the CRM. When this goes live, set the GA4 imports to **Secondary**. Never have both primary, or every lead counts twice |
| (d) Click IDs | `lib/attribution.ts`, `app/api/contact/route.ts` | ✅ done in code (gbraid/wbraid/lead_id go to the CRM note) | 90 days; keep first-touch utm, also store the **latest** gclid, and capture `gbraid`/`wbraid` (iPhone clicks often arrive without a gclid) |
| (f) Ad-visitor number swap | `components/AttributionCapture.tsx` | ✅ done in code. Visitors with a Google Ads click see the hotlines in the opposite order: 0913 (Dad) first, 0945 (Mom) second; their Zalo button opens Dad's Zalo. Organic visitors and the GBP keep 0945 first | Keeps NAP consistent for SEO, and makes Dad's call log a rough count of ad calls |
| (e) Phone format for uploads | CRM export (phase 2) | `0945 042 345` style | `+84945042345` (E.164) before hashing |

Then paste the AW ID into Vercel as `NEXT_PUBLIC_GOOGLE_ADS_ID` (**Production only**), redeploy, and check the live HTML loads `AW-…` once, through the same single gtag.js as GA4.

---

## 3. Build C2 · Lắp mới: cửa cuốn + cửa kéo (≈40 min, Google Ads Editor)

The CSV campaign name stays `C2 - Cua cuon moi`. Since 2026-11-07 it also holds the cửa kéo install ad group (`Cua keo moi`).

### 3a. Campaign settings

| Setting | Value | Note |
|---|---|---|
| Type | Search | No Performance Max, no AI Max |
| Networks | **Google Search only.** Untick **Search Partners** *and* **Display Network** | Both are ticked by default. Maps counts as Google Search, so nothing is lost |
| Locations | **Radius 15 km** around 235–237 Võ Văn Kiệt, Bình Thủy | ⚠️ Never target "Can Tho" (ID 9040377). Since the 2025 merger it is 6.360 km² including Sóc Trăng and Hậu Giang. Never pick a district marked "Removal Planned". Check the map: does 15 km reach Ô Môn? Widen or narrow on purpose. Then **exclude Vĩnh Long and Đồng Tháp**: a 15 km circle crosses the Hậu River into both. Skip the exclusion only if Dad wants install jobs there |
| Location options | **Presence**: people in or regularly in your targeted locations | Overrides Google's default "Presence or interest" |
| Languages | Skip | Google removed campaign language targeting for Search in Sept 2026. If Editor still shows the field, leave it at default |
| Budget | **135.000₫/day** | With C4's 10.000₫ the most Google can bill is ≈4,41tr₫/month + VAT ≈ 4,76tr₫ (8%) / 4,85tr₫ (10%), inside Dad's 5tr₫. Install searches in a 15 km circle may not use it all; unspent budget isn't billed |
| Bidding | **Maximize clicks**, max CPC limit = Keyword Planner's **top-of-page bid (high range)** for `cửa cuốn cần thơ`, `lắp đặt cửa cuốn cần thơ`, `cửa kéo cần thơ`; **12.000₫** if the planner shows nothing | 12.000₫ is a guess. Install clicks cost more than repair clicks. A cap below the going rate keeps the ads, and their call and location assets, off the top. The CSV's Max CPC column is ignored under this strategy. After launch, adjust only per §5 |
| Ad schedule | **Dad's answering hours (G2).** Default: Mon–Sat 08:00–17:30 (the site's listed hours), cut to the hours he can actually pick up | An install searcher who rings out calls the next shop. Widen only if after-hours leads get an instant auto-reply and are worked first thing next morning |
| AI Max | **Off.** Check at creation: it may default on for new campaigns | Off also means no text customisation and no final-URL expansion. The live site still shows "500+ Công Trình", which AI Max could write back into ads |
| Automatically created assets | Off | Same reason |
| Device bid adjustments | **None** | A +20% mobile adjustment quietly lifts the CPC cap by 20% |
| IP exclusions | The shop Wi-Fi's public IP | So family members checking the ads don't pay for clicks |

### 3b. Import

1. **Keywords:** the `C2 - Cua cuon moi` rows of [`google-ads-keywords.csv`](google-ads-keywords.csv): 15 rows in 4 ad groups (`Cua cuon can tho`, `Bao gia cua cuon`, `Loai cua cuon`, `Cua keo moi`), exact and phrase only, no broad.
2. **Ads:** the 4 `C2 - Cua cuon moi` rows of [`google-ads-rsa.csv`](google-ads-rsa.csv).
3. **Negatives:**
   - In the web UI: Tools → Shared library → **Negative keyword lists** → new list `HTP chung`. Paste the 73 rows of [`google-ads-negatives.csv`](google-ads-negatives.csv) that have a blank Campaign column, then apply the list to **C2 and C4**.
   - Add the 7 rows marked `C2 - Cua cuon moi` as campaign-level negatives on C2 (brand terms, plus `cửa tự động` / `cửa kính lùa`, which a later nhôm kính campaign needs to be free to use).
   - Repair searches are deliberately **not** negated. While C1 is parked, someone searching "sửa cửa cuốn giá rẻ cần thơ" can still reach C2's phrase keywords, and they're still a paying customer. If repair terms take more than ~20% of C2's spend in the search terms report, add `sửa` as a C2 negative.
4. **Pins** (the CSV has no pin columns, so set them by hand in each ad). Pin these headlines to **Position 1**, leave everything else unpinned, and ignore the Ad Strength drop that follows:

| Ad group | Pin to position 1 |
|---|---|
| Cua cuon can tho | `Cửa Cuốn Cần Thơ` · `Xưởng Cửa Cuốn Từ 2005` |
| Bao gia cua cuon | `Báo Giá Cửa Cuốn Theo m²` · `Bảng Giá Cửa Cuốn Cần Thơ` |
| Loai cua cuon | None. Let Google match the type headline (`Cửa Cuốn Công Nghệ Đức`, `Cửa Cuốn Khe Thoáng`…) to the search |
| Cua keo moi | `Cửa Kéo Cần Thơ` · `Lắp Cửa Kéo Cần Thơ` |

### 3c. Assets (C2)

| Asset | Content |
|---|---|
| **Call** | **0913 574 077** (Dad answers; also his Zalo). It's already on the site (`lib/site-data.ts` hotlines, OG image), which helps it pass Google's phone-number verification. Schedule = the ad schedule. "Call reporting unavailable" is expected in Vietnam |
| **Location** | From the linked GBP. ⭐ This makes the ads eligible for **Map search ads** (top of the Maps results list) and **"Sponsored" Local Ads** on Search, with the 5,0★. A square map pin is possible but not guaranteed. Maps-only serving doesn't exist. The GBP shows 0945 042 345, so callers from Maps reach that number: see G2 |
| **Sitelinks** (all on hungthanhphat.vn. Google allows off-domain sitelinks only for a few third-party sites, and only with the domain spelled out in the link text, so "Liên hệ Zalo" can't work) | `Bảng giá cửa cuốn` → /bao-gia-cua-cuon-can-tho · `Cửa cuốn nhôm` → /cua-cuon-nhom-can-tho · `Bảng giá cửa kéo` → /bang-gia-cua-keo-can-tho · `Công trình thật` → /cong-trinh |
| **Callouts** | `Khảo sát miễn phí` · `Xưởng thật từ 2005` · `Chỉ đặt cọc khi chốt đơn` · `Báo giá trước khi lắp` · `Bảng giá công khai` |
| **Structured snippet** (Loại) | Cửa cuốn nhôm · Cửa cuốn Đài Loan · Cửa cuốn khe thoáng · Cửa cuốn tấm liền · Cửa kéo thép · Cửa kéo inox |
| ~~Message (Zalo)~~ | **Not at launch.** It needs a Zalo Official Account plus advertiser verification, and when it serves the call button doesn't. Dad's 0913 Zalo is a personal account. Revisit if HTP opens an OA |

**Install copy checks (moved here from §8.2, done 2026-11-07):**
- `công nghệ Đức` is kept only as a **product-type name**. It's the trade name for this slat type and appears on 13 site pages. The bare `Đài Loan, Đức, Inox` headline read as "made in Germany", so it's now `Đài Loan, Công Nghệ Đức`. Never write "nhập khẩu Đức" or "hàng Đức" without CO/CQ.
- `Báo Giá Cửa Cuốn 2026` → `Báo Giá Cửa Cuốn Theo m²`, and the keyword `bảng giá cửa cuốn 2026` → `bảng giá cửa cuốn`. "2026" goes stale on 1 Jan.
- "không giá bẫy" and "Không phát sinh sau ký" were reworded to be bounded by the quote, matching the C1 rule.
- The new `Cua keo moi` ad uses only wording that's on /cua-keo-can-tho: thép, nhôm, inox SUS 304; hoa văn; "không cần motor, ít hỏng"; giá đã gồm lắp đặt; bảng giá theo m²; khảo sát miễn phí, báo giá tận nơi.
- **Deposit terms (2026-11-07):** HTP takes a cọc on the đơn hàng and the rest on the delivery or installation day. So the 11 install pages say "trả đủ vào ngày lắp đặt", and the install ads (C2, and C3 for later) say `Chỉ Đặt Cọc Khi Chốt Đơn` / "Cọc khi chốt đơn, phần còn lại trả ngày lắp" instead of "lắp xong mới thanh toán". If Dad confirms the balance is paid *after* the door is installed and working, upgrade both to "lắp xong mới trả phần còn lại". Repairs keep "sửa xong mới thanh toán", which assumes repairs take no deposit.
- Left out on purpose:
  - "Giá thấp hơn 20–30% so với cửa cuốn" and "khó phá hơn cửa cuốn". Both are comparative claims (Decree 87/2026).
  - "Lắp đặt trong ngày". It isn't in the claims register.
  - A cửa kéo "từ …đ" price. Prices are per m², so the ad points to the bảng giá (`Bảng Giá Cửa Kéo Theo m²`) instead.

Every claim in the ads and assets is live on the site. Keep it that way: if a page price changes, change the ad the same day.

---

## 4. Build C4 · Thương hiệu (≈10 min)

- Same networks, location, Presence, schedule and AI Max-off settings as C2.
- Budget **10.000₫/day**; Maximize clicks with a max CPC of **3.000₫**.
- The 4 `C4 - Thuong hieu` keywords (now **exact** match) and the `Brand` RSA. Pin `Hưng Thành Phát Door` to position 1.
- The same call asset (0913 574 077), location asset and sitelinks as C2.
- **After 2–4 weeks:** check Auction Insights. If no competitor bids on the name, pause C4 for 2–4 weeks and see whether total leads drop. If they don't, the brand clicks weren't adding leads.

---

## 5. Before go-live, and the first 14 days

**Pre-flight (≈20 min):**
- [ ] Every ad and asset shows Eligible/Approved (reviews take up to 1 business day).
- [ ] **Ad Preview and Diagnosis** with the location set to Bình Thủy: `cửa cuốn cần thơ`, `cua cuon can tho`, `báo giá cửa cuốn cần thơ`, `cửa kéo cần thơ`, `hưng thành phát`. Don't google your own ads live.
- [ ] Conversions show "Recording" (or "No recent conversions", not "Inactive").
- [ ] **Test lead:** on your phone, open the C2 `Cua cuon can tho` final URL (with its utm), submit the form marked TEST, and check the CRM shows `google_ads:cua-cuon-moi`. Then delete it.
- [ ] **Test call:** ring 0913 574 077 and 0945 042 345 from an outside phone during ad hours. Both must be picked up, or forwarded, within a few rings (G2c).
- [ ] Re-check networks, location, Presence, schedule, budget, auto-apply off and billing active.

**Daily for the first 14 days (5 min):** disapprovals; spend vs budget; the search terms report (negate off-intent terms the first time they appear); every paid lead matched to the call log, Zalo or CRM with its first-response time.

**Settle the unknowns in week 1–2** (no desk research could answer these):

| Unknown | Where to look | If yes / if no |
|---|---|---|
| Do Maps and Local Ads actually serve in a VN account? | Segment → **Click type**: "Get directions", "Mobile clicks-to-call" | No direction clicks in 2 weeks → check location asset status and GBP link |
| Do unaccented searches match accented keywords? | Search terms: `cua cuon can tho…` | Should match (accents are close variants). If not, add unaccented exact keywords |
| Do unaccented negatives leak? | Search terms: `tuyen dung`, `banh cuon`… | The 37 unaccented phrase negatives should catch them. Add any new leak |
| Is "đ" treated like "d"? | Search terms with `dai loan`, `cong nghe duc` | If not, add unaccented exact keywords for the types |
| Is the CPC cap competitive? | Avg CPC; "Search lost IS (rank)"; status "Limited by bid" | Limited by bid with a healthy CTR → raise the cap 1.000–2.000₫ at a time |
| How many taps become real calls? | `call_click` count vs the family call log | Re-set the §2a values. If ad calls can't be told apart, consider an ads-only number (Stringee/OMICall) in phase 2 |
| Invalid clicks | Columns: Invalid clicks / Invalid click rate | Google auto-credits. Exclude clearly abusive fixed IPs; paid click-fraud tools aren't worth it at this budget |

---

## 6. The Monday hour

| Min | Task |
|---|---|
| 0–10 | Reconcile the week's conversions against the CRM, call log and Zalo. Every paid lead needs a first-response time and a quote status before anything in the account changes |
| 10–25 | Search terms: negate off-intent terms, promote converting terms to exact keywords, tag SEO candidates |
| 25–35 | Rolling **28-day** numbers per campaign against the §7 gates |
| 35–45 | Dismiss recommendations and confirm auto-apply is still off. Optimisation score isn't a KPI: dismissing raises it as much as applying |
| 45–50 | Disapprovals; the call asset schedule matches staffed hours; ad prices still match page prices |
| 50–60 | Change log: at most **one** material change per campaign per week |

**Monthly:** cost per **job** by campaign (from won jobs); the invalid-click credit report; download the VAT invoice; test the landing page on a mid-range Android over 4G; export 90 days of search terms and build or upgrade one page for the group with the most real leads (the ads → SEO loop).

---

## 7. Decision gates (replace the plan's 7-day rules)

| Decision | Rule |
|---|---|
| Flag a keyword or ad group | Spent **3× the target CPL** with no real lead. Diagnose (search terms, page, answering) before pausing |
| Directional read on a campaign | ≥10 real leads in a rolling 28 days (roughly weeks 4–6) |
| Firm verdict | ≥30 real leads (roughly weeks 7–13) |
| Scale +20–30%, ≥2 weeks between steps | 28-day CPL ≤ target with ≥10 leads **and** "Limited by budget" **and** the G2 answering standard held. **No budget increase while any paid lead in the last 28 days missed the standard** |
| Pause a campaign | 28-day CPL > 2× target with ≥10 leads, or spent 5× target with <2 leads |
| Switch C2 to **Maximize Conversions** | ≥15 CRM-reconciled leads in the last 30 days *in C2*, and §2b(c) native conversions live, **and** taps demoted to Secondary so the primary goal is real leads (forms, CRM-qualified uploads). If most real leads are calls Google can't see, the primary goal won't reach 15; stay on Maximize Clicks. Dismiss Google's early Target CPA prompts |
| Move to **Target CPA** | ≥30 leads in 30 days; set the target at the actual 30-day CPA, not a hopeful one |
| Targets | **Install (C2, launch):** breakeven CPL ≈519.000–865.000₫ (3,46tr₫ gross profit per job × 15–25% close). Start with a **target CPL of 500.000₫**, and re-set it from the real close rate after 10 leads. **Repair (C1, later):** needs Dad's real repair ticket size, margin and close rate. Never one target for both |

Google's Oct 2026 docs say budget and target changes don't restart "Learning". Only new strategies, new campaigns, ad groups or keywords, or goal changes do. Small budget steps are still right, but for comparability, not learning. Batch structural changes.

---

## 8. Phase 2+ (not at launch)

1. **CRM → Google uploads** (qualified lead, job won with gross-profit value) via Google Sheets or Data Manager, matched by gclid (90-day window) or hashed +84 phone (63 days). Needs: §2b(c)–(e), plus an **unticked, logged opt-in** on the form (timestamp, wording version, lead ID) and a verbal or Zalo opt-in for phone leads, per G6. No phone number is uploaded without consent.
2. **C1 repairs (parked 2026-11-07):** add it only once C2 has a firm verdict *and* Dad adds budget on top. Never by splitting C2's 135.000₫. Before launch: get Dad's repair ticket size, margin and close rate for a CPL target (§7). Copy the 7 campaign-level negatives (brand, `cửa tự động`, `cửa kính lùa`) onto C1 too. Apply `HTP chung`. Build it from §12. C1's settings are the same as C2's §3a, except a CPC cap from the repair keywords (8.000₫ fallback) and the budget Dad adds. Consider a **Zalo message asset** on C2 then (needs a Zalo OA; use a distinctive starter message so the OA inbox can count Google chats). Check more install keywords in Keyword Planner: `cửa cổng xếp`, `cửa xếp`.
3. **C3 nhôm kính:** last. It's ~14% of revenue, not "line #1". When it launches, remove `cửa kính lùa` / `cửa tự động` from its negatives.
4. **Image assets:** eligible only after 60 days with recent spend.
5. **Performance Max:** not before Search has ~30 conversions in 30 days *and* there's budget on top of Search.

---

## 9. Open questions

| Question | Owner |
|---|---|
| PDPL: is measurement-only tagging with disclosure enough, or is an opt-in banner and a TIA needed for a hộ kinh doanh? (G6) | Lawyer |
| Legal form, invoice name, MST, VAT rate 8% vs 10% (G3) | Accountant |
| Real repair ticket size, margin and close rate → repair CPL target | Dad |
| ~~Deposits on installs?~~ ✅ Resolved 2026-11-07: cọc on the đơn hàng, balance on delivery or installation day. Ads and site reworded. **Still check:** do repairs ever take a deposit? If yes, "sửa xong mới thanh toán" needs the same fix | Dad |
| ~~Cửa kéo price stated 2 ways~~ ✅ Resolved 2026-11-07: per m² is the standard; the /cua-keo-can-tho FAQ now says so | Hughie |
| The bảng giá pages are titled "2026". Update them to 2027 in January, or the page and the search results look stale | Hughie |
| Crew confirms "có mặt trong ngày" and "30–60 phút" (rail jams) can be honoured every day the ads run. Both are live on the site; add them to the claims register (plan §9) | Dad + crew |
| The public name for verification and the Transparency Center | Hughie + Dad |
| The live site still shows "500+ công trình" on 7 pages and "toàn Cần Thơ / toàn bộ Cần Thơ" free travel (post-merger that includes Sóc Trăng and Hậu Giang). Not an ads blocker, but fix it on the site | Hughie |
| The site footer shows no business registration details (registered name, MST/GPKD number). Websites selling goods are expected to show them (Decree 52/2013 as amended by 85/2021), and they help advertiser verification and Google's business-info checks. Add them once G3 confirms the details | Hughie + accountant |
| `hungthanhphatdoor.com` still serves an indexable page titled "CÔNG TY NHÔM KÍNH HƯNG THÀNH PHÁT DOOR" (checked 7 Nov). Redirect it to hungthanhphat.vn (already on the backlog since 11 Aug), so Google and customers don't see two versions of HTP | Hughie |

---

## 10. What changed in the import files on 2026-11-07

| File | Change | Why |
|---|---|---|
| `google-ads-rsa.csv` | Removed the phone number from all ad text (12 headlines → `Bấm Gọi Đặt Lịch Sửa` / `Bấm Gọi Hẹn Khảo Sát` / `Bấm Gọi Để Được Tư Vấn`; 7 descriptions reworded) | Google's editorial policy: no phone numbers in ad text. The call asset carries the number |
| | `·` separators → commas (12 headlines) | Precaution. Google allows symbols "used in commonly acceptable ways", and Argon found no case of middle-dot disapprovals, but commas remove the doubt at no cost |
| | `Xưởng Thật 21 Năm` → `Xưởng Thật Từ 2005` (8 + 4 descriptions) | "21 năm" becomes false on 1 Jan 2027 |
| | `Motor Nhập Rẻ Hơn Hãng` → `Sửa Motor Từ 300.000đ` | An unproven comparison: Decree 87/2026 fines 40–60tr₫ (individuals) |
| | `Có Bảo Hành Sau Sửa` → `Sửa Motor Tại Nhà` | Warranty terms aren't written down. Matches the 2026-11-06 fact-check rule |
| | `Không Phát Sinh Thêm` / `Không Phụ Phí Ẩn` → `Không Phát Sinh Ngoài Báo Giá`; `Giá Thật Không Phụ Phí Ẩn`, `Không Có Giá Bẫy` reworded | Absolute price promises → bounded by the quote |
| | "toàn Cần Thơ" lines → "nội thành Cần Thơ" (the homepage's own wording) | Post-merger, "toàn Cần Thơ" promises free travel to Sóc Trăng |
| | `Đi Sớm Trước Giờ Mở Cửa` and its description removed | A promise not on the site and not in the claims register |
| | `Nhôm Xingfa Chính Hãng` → `Nhôm Hệ Xingfa` | A "genuine" claim needs CO/CQ on file |
| `google-ads-keywords.csv` | C4 brand: phrase → **exact** | "Hưng Thành Phát" is a common business name; phrase match would show the ads for other firms |
| `google-ads-negatives.csv` | Dropped `miễn phí` | The ads offer free surveys, so it blocked exactly those searchers |
| | `cửa cuốn cũ` → `mua/bán cửa cuốn cũ`, `thu mua cửa cuốn` | The old negative blocked "sửa cửa cuốn cũ" (repairing an old door) |
| | `bánh cuốn` broad → phrase | As broad it blocked any search containing both "bánh" and "cuốn", e.g. "bánh xe cửa cuốn" |
| | +37 unaccented **phrase** copies (`tuyen dung`, `ha noi`, `banh cuon`…) | Negatives don't match close variants (accents). Phrase match because unaccented words are ambiguous ("ban" = bán/bàn/bản) |
| | `cửa tự động`, `cửa kính lùa` → C1 only; + 3 brand negatives in C1 | Keeps nhôm kính usable later; keeps brand searches out of the repair numbers |

All files pass Google's length limits (longest headline 29/30, longest description 80/90) with no duplicate headline inside any ad.

---

**Evening, 2026-11-07: launch switched to installs (C2):**

| File | Change | Why |
|---|---|---|
| `google-ads-rsa.csv` | New `Cua keo moi` RSA in C2 (15 headlines, 4 descriptions, all from /cua-keo-can-tho) | Cửa kéo installs had no ad. Cửa cuốn + cửa kéo are 76% of revenue |
| | `Đài Loan, Đức, Inox` → `Đài Loan, Công Nghệ Đức` (2 ads) | The bare "Đức" reads as an origin claim |
| | `Báo Giá Cửa Cuốn 2026` → `Báo Giá Cửa Cuốn Theo m²` (2 ads) | Stale on 1 Jan |
| | "không giá bẫy" → "ghi rõ trên báo giá"; "Không phát sinh sau ký" → "Không phát sinh ngoài báo giá" | Same rule as the C1 rewrites: implied comparison, absolute promise |
| `google-ads-keywords.csv` | +5 `Cua keo moi` keywords (`cửa kéo cần thơ` exact; `lắp cửa kéo cần thơ`, `giá cửa kéo`, `cửa kéo inox`, `cửa sắt kéo` phrase); `bảng giá cửa cuốn 2026` → `bảng giá cửa cuốn` | Install coverage; no year in keywords. Checked: no shared or C2 negative blocks any C2 keyword |
| `google-ads-negatives.csv` | The 7 campaign-level rows moved from `C1 - Sua chua` to `C2 - Cua cuon moi` | C2 is the launch campaign. Copy them back to C1 if it ever launches |

All files still pass Google's limits: longest headline 29/30, longest description 82/90, no duplicate headline inside any ad, no phone number in ad text. 13 RSAs, 48 keywords, 80 negatives.

**Later on 2026-11-07: deposit terms and launch prep:**
- `google-ads-rsa.csv`: `Lắp Xong Mới Thanh Toán` → `Trả Đủ Vào Ngày Lắp Đặt` in every install ad (C2 and C3; 13 cells). HTP takes a cọc on the đơn hàng. Limits still pass (29/30, 82/90).
- **Website (`Website-HTP`, uncommitted, on branch `seo/llms-txt-and-fb-link` next to that branch's own unrelated WIP):**
  - New files: `app/chinh-sach-bao-mat/page.tsx`.
  - Rewritten: `components/AttributionCapture.tsx` (the number swap).
  - Edited: `lib/attribution.ts`, `lib/track.ts`, `hooks/useLeadSubmit.tsx`, `app/api/contact/route.ts`, `components/Analytics.tsx`, `components/LeadForm.tsx`, `components/sections/{Contact,QuoteAndContact,Footer,CtaBand,Hero}.tsx`, and 9 install pages (deposit wording; the cửa kéo FAQ now says per m²).
  - Checks: `tsc` clean; `next build` passes. In Edge, an ad-click URL showed 0913 first and opened Zalo on 0913, while an organic visit kept 0945.
- **CRM (`product/htp-crm`, uncommitted):** `views.py`, `app.py` and the new `tests_smoke_source_required.py`. All 34 smoke tests pass.

---

**2026-11-07, after the red-team review:** in `google-ads-rsa.csv`, `Trả Đủ Vào Ngày Lắp Đặt` → `Chỉ Đặt Cọc Khi Chốt Đơn` (a payment term rewritten as a benefit). `Inox SUS 304 Không Gỉ` → `Cửa Kéo Inox Cần Thơ`, and "SUS 304" was dropped from the cửa kéo description, because there's no supplier proof on file. "Không phải đơn vị nhận rồi giao lại — xưởng nhà tự làm" → "Xem ảnh công trình thật…" (unverified for Mitadoor doors). The launch pack was rebuilt. Image assets and the logo are in `launch/images/`: clean photos only, since most project photos carry stamped text, which Google rejects.

---

## 11. Cross-check (Gemini Argon, re-verified by Claude, 2026-11-07)

Argon checked the 26 claims that setup depends on against primary sources. **22 confirmed, 3 partly confirmed, 1 unverified, 0 contradicted.** Claude re-opened the sources behind the changes made here.

**Confirmed, and the setup relies on them:**
- Forwarding numbers aren't offered in Vietnam (30-country list).
- Call-only ads end Feb 2027.
- Language targeting was removed for Search.
- AI Max bundles text customisation and final-URL expansion.
- Budget changes don't restart Learning.
- No phone numbers in ad text.
- Zalo message assets need verification and hide the call button.
- Maps eligibility via the location asset; no Search Partners needed.
- Close variants include accents.
- **"Negative keywords with accent marks are considered 2 different negative keywords"** (Google, re-checked verbatim).
- Data Manager API since 15 Jun 2026; 90/63-day upload windows.
- E.164 before hashing.
- PDPL, Decrees 356 and 330 dates and fines; Art. 28(8), Art. 20 and Art. 38 as cited.
- Law 75/2025, Decree 342/2025 and Decree 87/2026.
- Google Vietnam billing and **VAT 8% until 31 Dec 2026** (Google's page, re-checked verbatim).
- MoMo 160.000₫ minimum (re-checked on MoMo's page).
- 500 IP exclusions; LocaliQ figures (they're averages, not medians); Thumbtack's 25%; the 2×/30,4× spend caps.

**Corrected here:**
- Smart campaigns are blocked through the **API** from 23 Sep 2026; the web UI may still offer them (§1).
- The middle-dot ban was overstated: commas kept as a precaution (§10).
- The zalo.me sitelink rule is non-exhaustive, but "Liên hệ Zalo" fails anyway, because allowed third-party links need the domain in the text (§3c).
- A hộ kinh doanh is fined at the individual (half) rate under Decree 330 and Decree 87 (§0, G6).
- The VAT rate returns to 10% on 1 Jan 2027.

**Taken from Argon's strategic review:**
- the repairs-vs-installs fork, now decided by Dad's numbers (G7);
- the CPC cap set from Keyword Planner rather than a fixed 8.000₫ (§3a);
- across-river location exclusions (§3a);
- taps out of the primary goal before Smart Bidding (§2a, §7);
- capturing `gbraid`/`wbraid` (§2b);
- prepaid-balance shutoffs and the new-advertiser promotion (§1);
- footer business details and the old namesake domain (§9).

**Rejected, with reasons:**
- *"The gtag isn't live."* Argon read a stale August file. GA4 `G-J9V6E0XGS3` loads on all four landing pages (checked 7 Nov).
- *Competitor-brand negatives (austdoor, mitadoor, adoor).* HTP repairs every brand, so "sửa cửa cuốn austdoor" is a buyer. HTP is also a Mitadoor dealer.
- *Exact match only.* With 21 keywords, a 15 km radius and a tiny budget, reach is the binding constraint. Phrase match plus weekly search-term review and 80 negatives is the mainstream low-volume setup (Adalysis, Optmyzr).
- *Drop the brand campaign at launch.* It costs almost nothing on exact match, and the 2–4-week pause test (§4) answers the cannibalisation question with HTP's own data.
- *The old domain "risks a misrepresentation suspension".* Overstated: it is HTP's own name, not another company, and it isn't used in ads. Still worth redirecting (§9).
- *Google tag gateway / first-party tag serving.* Not worth the complexity at this volume.
- *A gclid code inside a pre-filled Zalo message.* Interesting, but untested; zalo.me links may not support pre-filled text. Form leads already carry the gclid. Revisit in phase 2.

---

## 12. Parked: C1 · Sửa chữa build notes (kept from the 2026-11-07 morning plan)

The 21 keywords and 5 RSAs are still in the CSVs under `C1 - Sua chua`.

### C1 import

1. **Keywords:** the `C1 - Sua chua` rows of [`google-ads-keywords.csv`](google-ads-keywords.csv) (21 rows, exact and phrase only, no broad).
2. **Ads:** the 5 `C1 - Sua chua` rows of [`google-ads-rsa.csv`](google-ads-rsa.csv).
3. **Negatives:**
   - In the web UI: Tools → Shared library → **Negative keyword lists** → new list `HTP chung`. Paste the 73 rows of [`google-ads-negatives.csv`](google-ads-negatives.csv) that have a blank Campaign column, then apply the list to **C1** (it is already on C2 and C4).
   - Copy the 7 rows now marked `C2 - Cua cuon moi` onto C1 as campaign-level negatives (brand terms, plus `cửa tự động` / `cửa kính lùa`, which a later nhôm kính campaign needs to be free to use).
4. **Pins** (the CSV has no pin columns, so set them by hand in each ad). Pin these headlines to **Position 1**, leave everything else unpinned, and ignore the Ad Strength drop that follows:

| Ad group | Pin to position 1 |
|---|---|
| Sua cua cuon | `Sửa Cửa Cuốn Cần Thơ` · `Cửa Cuốn Không Lên?` |
| Motor cua cuon | `Thay Motor Cửa Cuốn` · `Sửa Motor Cửa Cuốn CT` |
| Cua cuon hong | `Cửa Cuốn Không Lên?` · `Cửa Cuốn Bị Kẹt` · `Sửa Cửa Cuốn Cần Thơ` |
| Remote va binh dien | `Sửa Remote Cửa Cuốn` · `Cài Remote Cửa Cuốn` · `Thay Bình Lưu Điện` |
| Sua cua keo | `Sửa Cửa Kéo Cần Thơ` · `Cửa Kéo Kẹt Ray?` |

### C1 assets

| Asset | Content |
|---|---|
| **Call** | Whichever number answers repairs within the G2 standard (0913 574 077 if Dad). Schedule = the ad schedule. "Call reporting unavailable" is expected in Vietnam |
| **Location** | From the linked GBP. ⭐ This makes the ads eligible for **Map search ads** (top of the Maps results list) and **"Sponsored" Local Ads** on Search, with the 5,0★. A square map pin is possible but not guaranteed. Maps-only serving doesn't exist |
| **Sitelinks** (all on hungthanhphat.vn. Google allows off-domain sitelinks only for a few third-party sites, and only with the domain spelled out in the link text, so "Liên hệ Zalo" can't work) | `Phụ kiện, remote` → /phu-kien-cua-cuon-can-tho · `Sửa cửa kéo` → /cua-keo-can-tho · `Công trình thật` → /cong-trinh · `Bảng giá cửa cuốn` → /bao-gia-cua-cuon-can-tho |
| **Callouts** | `Sửa xong mới thanh toán` · `Xưởng thật từ 2005` · `Báo giá trước khi sửa` · `Có mặt trong ngày` · `Miễn phí đi lại nội thành` |
| **Structured snippet** (Dịch vụ) | Sửa motor · Thay remote · Chỉnh ray · Thay lò xo · Bình lưu điện · Sửa cửa kéo |
| ~~Message (Zalo)~~ | **Not on C1.** When the message button serves, the call button doesn't. It belongs on install campaigns (phase 2) |

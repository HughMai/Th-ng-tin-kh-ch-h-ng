# Google Ads local features, Maps ads, Cần Thơ geo-targeting and Vietnamese search behaviour (for HTP, checked 2026-11-07)

*Method: Google Ads / Local Services / Ads-policy Help Center pages fetched live on 2026-11-07. Google's geotargets CSV (latest file, dated 2026-10-06) was downloaded and filtered for Vietnam. Plan read first: `htp/paid-acquisition-plan.md` §3 (lines 155–292), `htp/ads/README.md`, `htp/ads/google-ads-keywords.csv`. "Plan check" bullets mark where evidence supports or contradicts plan items (a)–(e).*

---

## 1. How do ads appear on Google Maps in 2026? (location assets, GBP linking, campaign types, eligibility, failure reasons, Search Partners)

### Takeaway
A **Search campaign with an approved location asset linked to a verified Google Business Profile (GBP)** can serve on Google Maps. It appears as **Map search ads** at the top of Maps results lists and **Map suggest ads** (Maps mobile app only). On Google Search the same ads can appear as "Local Ads" embedded in local modules or the "More places" list, showing the GBP star rating. **No Search Partners opt-in is needed**: Google classes Google Maps and the Maps app as "Google search sites". Two limits:
- **Square-logo "Promoted pins"** are documented for Performance Max for store goals and Smart campaigns, not for Search.
- **You cannot run a Maps-only campaign.**

Google's Maps documentation names no country restriction, but I found no Vietnam-specific confirmation that these formats serve there. **Status in Vietnam: no restriction documented; not independently confirmed.** **Plan item (a): supported in substance, with naming and expectation corrections (see Inferences).**

### Cited Findings
- "Google Maps is an available serving surface for the following campaigns: Demand Gen, Performance Max, Smart Search, and Search with Location Assets." — [Google Ads Help: Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)
- Google lists three steps to make Maps show Search ads:
  - "Enable location assets".
  - "Use location targeting and bid by location… so that your bids increase for people located near your business". It links to "Target customers near an address with location assets".
  - "Optimize your keywords… that relate to your location and what people are searching for locally".
  — [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)
- "Note: Currently, you can't serve ads exclusively in Google Maps." — [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en); repeated in [About advertising in Google Maps](https://support.google.com/google-ads/answer/16388390?hl=en)
- "Having active, approved location assets at the account or campaign level is the primary requirement to be eligible for Google Maps ad formats." Setup means linking "your verified Google Business Profile". — [About advertising in Google Maps](https://support.google.com/google-ads/answer/16388390?hl=en)
- Google lists 4 Maps ad types — [About advertising in Google Maps](https://support.google.com/google-ads/answer/16388390?hl=en):
  - **Promoted pins:** "square-shaped pins directly on the map". For "a Performance Max for store goals campaign, promoted pins will show your logo"; for "a Smart campaign, the pin will show the type of business". They appear when browsing, searching, along a route in Directions view, and periodically during navigation.
  - **Map search ads:** "your ad will show at the top of the map search results list. This may include corresponding ad pins on the map as well as business information, including your location, contact information, and directions." "To use Map search ads, you must have location assets linked." "Supported for Search campaigns, Performance Max for store goals campaigns, Smart campaigns, and Shopping campaigns."
  - **Map suggest ads:** an autocomplete suggestion as the user types; "display only on the Google Maps mobile app"; needs PMax for store goals, Smart, or Search.
  - **Placesheet ads:** on business detail pages; need Travel or PMax for store goals.
- **Conflicting signal on pins for Search:** a second page says Local Ads (which "serve on Performance Max and Search") "can show on the map at your location as square pins and within search results in Google Maps… these two ad formats don't necessarily appear together." — [Google Ads Help: About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en). This sits awkwardly with the Maps page above, which ties logo/icon promoted pins to PMax store goals and Smart campaigns.
- Local Ads "feature key business information such as your star rating, address, phone number, store images, and store hours, often sourced from your linked Google Business Profile". "Advertisers must have their location assets linked at the account or campaign level to be eligible for Local Ads." — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- On Google Search, Local Ads "can appear as independent ad-units or embedded ads within organic modules". In the expanded "More places" list they appear "alongside other business listings, clearly marked as 'Sponsored.'" On Maps, "Users located nearby or that show interest in your location may view your ad." — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- Billing differs by campaign type:
  - Search on Maps is "charged on a standard cost-per-click (CPC) basis when a user interacts with the ad (such as clicking for directions, calling the business, or visiting the website). Interactions like swiping through photos are not charged." PMax store-goals logo pins are billed CPM. — [About advertising in Google Maps](https://support.google.com/google-ads/answer/16388390?hl=en)
  - Local Ads charge for: headline/sitelink clicks; a headline that opens the GBP; "map" clicks for directions; Call/Directions/Website buttons; and map pins. "You will only be charged for one click type, even if a user clicks more than one." — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- Maps performance is read via Segment → Click type: "Get location detail clicks", "Get direction clicks", "Mobile clicks-to-call clicks". — [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)
- **Search Partners are not required for Maps:** "Google search sites: Ads can appear above or below search results on Google Search. They can appear beside, above, or below search results on the Shopping tab, Google Images, Google Maps, and the Maps app." Search partners are a separate inventory (third-party sites, YouTube search results, and so on). — [Google Ads Help: About the Google Search Network](https://support.google.com/google-ads/answer/1722047?hl=en)
- How location assets work — [Google Ads Help: About location assets](https://support.google.com/google-ads/answer/2404182?hl=en):
  - Linking runs through Tools → Shared library → **Location manager** → "+" → "Our locations" → Google Business Profile → "Select a Business Profile Manager account", with optional filters. Alternatively, link GBP and Ads in **Business Manager** → Apps & services.
  - "You can choose only one type of location asset in an account."
  - Locations "are eligible to show with any Search, Display, or Video ad in your account, assuming they're approved through the integrity verification process."
  - Location data "is sourced directly from Google Maps and Google Business Profile".
  - "If you mark your business… as temporarily or permanently closed in Business Profile, your Google Ads location assets for those locations won't show".
  - "Phone numbers with location assets are verified to confirm they represent the business being promoted."
- Documented failure causes:
  - "Unverified Phone Number" disapprovals when the site uses dynamic number insertion or third-party call tracking. The fix is to link Search Console, or place gtag directly in the raw HTML; deployment through Google Tag Manager can't verify the domain. — [Google Ads Help: About call assets](https://support.google.com/google-ads/answer/2453991?hl=en)
  - "For sponsored map listings showing incorrect numbers, check for conflicting settings between ad assets and your linked Google Business Profile." — [Google Ads Help: Google forwarding number](https://support.google.com/google-ads/answer/2382961?hl=en)
  - Small location targets "may cause ads to only show intermittently or not at all". Ads don't appear when searching Google.com from outside the targeted area; the Ad Preview and Diagnosis tool shows them instead. — [Google Ads Help: advanced location options](https://support.google.com/google-ads/answer/1722043?hl=en)
- Service-area businesses: "If you serve customers at their location and don't have a physical storefront, ensure your Google Business Profile is set up as a service area business." — [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)
- "When your location assets are active, Google Ads automatically creates various local actions conversions… Key actions include: Get directions… (Biddable in Performance Max & Search)". The extracted list was cut off at the next item ("Clicks to…"). — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- Waze ads are US-only and need PMax for store goals. — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- New Smart campaigns "cannot be created since 3 August 2026, according to the Google Ads API feature deprecations page"; existing ones keep serving. This is a secondary source. — [Relevant Audience: Google Ads deprecations 2026 and 2027](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)
- A text check of the three fetched Maps/Local Ads pages found no country list and no mention of Vietnam. — [7040605](https://support.google.com/google-ads/answer/7040605?hl=en), [16388390](https://support.google.com/google-ads/answer/16388390?hl=en), [3246303](https://support.google.com/google-ads/answer/3246303?hl=en)

### Inferences
- **Plan check (a) — supported, with corrections:**
  1. The core claim holds: "a Search campaign with a location asset linked to the GBP is eligible to serve on Google Maps … with your name, rating, and a Call button". The ads carry the star rating, address and phone number, and offer Call/Directions/Website buttons.
  2. "The paid pin above the organic three" (README) overstates it for a Search campaign. The guaranteed Search formats are the **top-of-list Map search ad** (pins "may" accompany it) and Map suggest ads in the app. The square logo **Promoted pin** is documented as a PMax-for-store-goals or Smart-campaign format. The two Google pages conflict on square pins for Search, so treat a pin as a bonus, not the deliverable. Rename C5 to something like "Maps/Local via location asset".
  3. C5 cannot be a standalone Maps campaign, because Maps-only serving isn't possible. It is the location asset attached to C1–C4, which is what the plan's "inherits C1/C2" row already implies. Don't give it a budget line.
  4. On Google Search itself, location-asset ads can sit inside the local pack/"More places" list as "Sponsored". This is the closest thing to "above the organic three" and is where the 5.0★ rating becomes visible.
  5. Keep Search Partners off. Maps doesn't need them.
- The other routes to logo pins are poor fits:
  - PMax for store goals is built around store visits, store sales and direction actions. HTP's value is phone and Zalo leads.
  - Smart campaigns reportedly can no longer be created (since Aug 2026).
  - Neither looks worth it for HTP at 210K₫/day.
- Pre-launch checklist derived from the documented failure causes:
  - GBP is verified and not marked closed.
  - The Ads login has manager/owner access to that GBP.
  - The location asset status shows "approved".
  - The GBP phone matches the call asset number and the number on the landing page, served as static HTML with no dynamic number insertion.
  - If HTP serves at customers' homes, set the GBP service area as well as the workshop address.
  - Test with the Ad Preview tool rather than live searches, since Google suppresses ads to searchers outside the targeted area.
- GBP linking makes the organic "no keyword in GBP name" problem (Wall 1) irrelevant to paid eligibility. Ads don't depend on organic Maps rank. Relevance still comes from keywords and location bids, per Google's three setup steps.

### Gaps
- No Vietnam-specific confirmation was found (Google page, Vietnamese agency write-up, or advertiser report) that Map search ads or Local Ads actively serve in Vietnam in 2025–2026. Google's pages give no country list. A Vietnamese-language search turned up only generic or older English material. Verify after launch with the Click-type segment ("Get direction clicks", "Mobile clicks-to-call clicks").
- The conflict between Google's two pages on whether Search-campaign Local Ads show as square pins is unresolved.
- The full list of auto-created "local actions" conversions was cut off, so I couldn't confirm a "clicks to call" local action, or whether it works in Vietnam.
- Neither page documents a minimum review count before the star rating appears in Local/Maps ads. HTP's 5.0 rating rests on an unknown number of reviews.
- Demand Gen on Maps (listed as a Maps surface) was not investigated; it's out of scope for a Search-first plan.

---

## 2. Which assets are available to advertisers in Vietnam (call/forwarding numbers, message, lead form, price, promotion, image, business name/logo)? Is Local Services Ads available?

### Takeaway
- **Call assets:** usable. **Google forwarding numbers and call reporting: confirmed unavailable in Vietnam**, which is not on Google's country list. So **plan item (b), "use Google's forwarding number so calls are tracked automatically", is contradicted.** Calls from the ad's call button can't be recorded as call conversions in Vietnam.
- **Message assets:** Google's Help page now explicitly supports **Zalo** (Official Account ID or custom `zalo.me` URL), alongside WhatsApp, SMS and Facebook Messenger. It is beta and needs advertiser verification.
- **Local Services Ads:** **confirmed unavailable** (11 countries, Vietnam not among them). The plan's caveat is correct.
- **Lead forms:** requirements are known; the "supported countries" list wasn't found, so Vietnam is **unclear**.
- **Image assets:** blocked for a brand-new account (60-day rule).
- **Business name/logo:** need advertiser verification.
- **Promotion assets:** "all languages".
- **Price assets:** Vietnamese support **unverified**.

### Cited Findings
- **Google forwarding number countries:** Argentina, Australia, Belgium, Brazil, Canada, Chile, Colombia, Czech Republic, Denmark, France, Germany, Hungary, India, Indonesia, Ireland, Israel, Italy, Japan, Mexico, Poland, Portugal, Romania, Russia, Slovakia, South Africa, Spain, Sweden, Switzerland, United Kingdom, United States. **Vietnam is absent; the page never mentions Vietnam.** — [Google Ads Help: Google forwarding number](https://support.google.com/google-ads/answer/2382961?hl=en)
- How forwarding numbers work: they start "when you turn on the call reporting". The number "is displayed in your call assets or your website… instead of your business number". Google "tracks details about the call like time, duration, campaign, and ad group" and "automatically routes the call to your actual business phone number." — [Google forwarding number](https://support.google.com/google-ads/answer/2382961?hl=en)
- "You can count calls as conversions by turning on call reporting… Only available on the Search Network, call reporting uses Google forwarding numbers to give you detailed conversion information." — [Google Ads Help: About call assets](https://support.google.com/google-ads/answer/2453991?hl=en)
- "Phone calls can be configured as biddable conversions when call tracking is enabled" — [Google Ads Help: About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)
- Search-result snippets for the forwarding-number page carried this line: "If you're advertising in a country that doesn't support GFNs, reported calls aren't available. In this case, call metrics are shown as call clicks." I could not find it in the text extracted on 2026-11-07, so it may come from an older version. It is consistent with the country list. — [Google forwarding number](https://support.google.com/google-ads/answer/2382961)
- Call-asset display: "If their device can make calls, a clickable call button will be shown under your responsive search ad. On desktop devices, a 'Call us' button will appear… we'll show your provided phone number… along with a QR code." — [About call assets](https://support.google.com/google-ads/answer/2453991?hl=en)
- "Google requires that the phone numbers in call-only ads, call assets, message assets, and location assets must be in service in the location you're targeting and relate to the advertised company." — [Ads policy: Destination requirements](https://support.google.com/adspolicy/answer/6368661?hl=en)
- **Message assets** — [Google Ads Help: About message assets](https://support.google.com/google-ads/answer/14888522?hl=en):
  - "currently in beta"; they work with Search and Performance Max.
  - Requirements: "A good history of policy compliance", an eligible vertical, and "Completed Advertiser verification program".
  - "If you're a new advertiser to Google, your message asset impressions may be temporarily limited until you have accumulated positive user interactions."
- **Zalo is a supported message platform:** "select the country for your WhatsApp or SMS number… For Facebook Messenger and Zalo, provide your URL with username. You can also provide a custom URL name or your account ID for Zalo." The examples given are "Zalo Official account ID: https://zalo.me/OA ID" and "Zalo custom URL: https://zalo.me/custom URL name". — [About message assets](https://support.google.com/google-ads/answer/14888522?hl=en)
- More message-asset rules — [About message assets](https://support.google.com/google-ads/answer/14888522?hl=en):
  - "Confirm that your headline has no mention of the messaging platform"; there is a configurable "Starter message".
  - "During message asset creation, select 'Conversions' as your bid goal… set Max conversions or tCPA".
- "No other asset types are triggered when serving the message button. This means that your message assets won't show calls, lead forms, or other asset types." Message assets serve "on both Android and iOS". — [Google Ads Help: How message assets work](https://support.google.com/google-ads/answer/16669188?hl=en)
- Zalo support was first spotted on 26 Nov 2025: "Google is also rolling out support for more messaging apps, including Facebook Messenger and Zalo". — [Search Engine Roundtable](https://www.seroundtable.com/google-ads-facebook-zalo-messenger-40493.html)
- **Lead form assets** — [Google Ads Help: About lead form assets](https://support.google.com/google-ads/answer/9423234?hl=en):
  - Base requirements: good policy history, an eligible vertical, and a privacy-policy link.
  - Extra condition for Display, or a Search ad whose headline opens the form directly: "Reputable advertisers spending more than $1,000 USD per account (or more than $15,000 USD across all accounts) may also be eligible to use these formats", plus advertiser verification.
  - To serve in the lead-form format, the campaign must use conversion-focused bidding, be optimised toward a Google lead-form conversion goal, and run responsive search ads.
  - "Lead forms are available to eligible advertisers in supported countries." No list is given on the page.
- **Image assets (Search):** the account must be "open for at least 60 days", have "active text ads, and Search spend in the last 30 days… greater than 0", and be in an eligible vertical. Up to 20 images. — [Google Ads Help: About image assets for Search campaigns](https://support.google.com/google-ads/answer/9566341?hl=en)
- **Business name and logo assets:** the account must "Complete Advertiser verification". — [Google Ads Help: About business information](https://support.google.com/google-ads/answer/12497613?hl=en)
- **Promotion assets:** "can show your offers in all languages across various formats, including mobile and desktop, on the Search Network and YouTube". Setup asks for the promotion's language and currency. — [Google Ads Help: About promotion assets](https://support.google.com/google-ads/answer/7367521?hl=en)
- **Price assets:** the page was fetched, but the extracted text had no language or country list. Vietnamese support is not confirmed. — [Google Ads Help: About price assets](https://support.google.com/google-ads/answer/7065415?hl=en)
- **Local Services Ads:** the country selector lists "Austria, Belgium, Canada, France, Germany, Ireland, Italy, Spain, Switzerland, United Kingdom, United States". "Local Services Ads are available only for certain service categories." — [Local Services Help: Getting started with Local Services Ads](https://support.google.com/localservices/answer/6224841?hl=en). Google's Local Ads page treats LSA as a separate product ("For Local Services Ads, check Local Services Help"). — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en)

### Inferences
- **Availability summary for HTP (Vietnam):**

| Feature | Status in Vietnam | Basis |
|---|---|---|
| Location asset / Maps / Local Ads | No restriction documented; not independently confirmed | §1 sources |
| Call asset (number shown, call button) | Available, no country restriction found; number must be in service locally | [2453991](https://support.google.com/google-ads/answer/2453991?hl=en), [6368661](https://support.google.com/adspolicy/answer/6368661?hl=en) |
| Google forwarding number / call reporting / call conversions | **Confirmed unavailable** | [2382961](https://support.google.com/google-ads/answer/2382961?hl=en) |
| Message asset → Zalo | **Supported platform** (beta; advertiser verification; possible early impression limits) | [14888522](https://support.google.com/google-ads/answer/14888522?hl=en) |
| Lead form asset | Unclear: no country list; spend threshold applies to headline-opens-form format | [9423234](https://support.google.com/google-ads/answer/9423234?hl=en) |
| Image assets | Not at launch: 60-day account age plus active spend | [9566341](https://support.google.com/google-ads/answer/9566341?hl=en) |
| Business name / logo | Available after advertiser verification; no country limit found | [12497613](https://support.google.com/google-ads/answer/12497613?hl=en) |
| Promotion asset | Available ("all languages") | [7367521](https://support.google.com/google-ads/answer/7367521?hl=en) |
| Price asset | Unclear (Vietnamese not confirmed) | [7065415](https://support.google.com/google-ads/answer/7065415?hl=en) |
| Local Services Ads | **Confirmed unavailable** | [6224841](https://support.google.com/localservices/answer/6224841?hl=en) |

- **Plan check (b) — contradicted.** The README says "Use Google's forwarding number so calls are tracked as conversions automatically". That is impossible in Vietnam. Replacement:
  - Show 0945 042 345 directly in the call asset.
  - Read ad-call volume from the Click-type segment ("Mobile clicks-to-call").
  - Keep the site's `call_click` as the website-side proxy. It only sees calls placed from the landing page, not from the ad's own call button.
  - Reconcile by asking callers how they found HTP. Conversion-tracking design belongs to the tracking researcher.
- Consequence for bidding: the most valuable action (an emergency repair call from the ad) is invisible to Smart Bidding as a conversion. That weakens the plan's switch to "Maximise Conversions after 15–20 conversions". The conversions that do get counted will skew toward on-site form, call and Zalo clicks.
- **Do advertiser verification on day 1.** It gates business name/logo, message assets (Zalo) and the lead-form headline formats.
- **Zalo message asset versus call asset:** when the message button serves, the call button does not, so the two compete per impression.
  - C1 (emergency repair, call-first): keep the call asset dominant. A Zalo button could divert urgent callers into slower chat.
  - C2/C3 (new installs, quote-shopping), where Vietnamese buyers send photos and measurements: Zalo is a natural fit to test.
  - The asset's documented "Conversions" bid goal clashes with the plan's weeks 1–2 "Maximise Clicks" setting.
- Lead forms add little. Customers phone or message rather than fill forms (per the brief), and the headline-opens-form format needs more than $1,000 of spend.

### Gaps
- No country list for lead forms, so their Vietnam eligibility is unknown.
- Vietnamese-language support for price assets, structured-snippet headers (the plan's "Dịch vụ" snippet) and callouts was not verified.
- Whether message assets serve at all under Maximise Clicks / manual CPC, or only under conversion-based bidding, is not documented in the pages read.
- How Google reports message-asset chats (whether they count as conversions) is not documented in the pages read.
- Whether the Zalo option appears in a new Vietnamese account during the beta is unknown.
- The call-asset scheduling options (the plan's "scheduled 07:00–19:00") were not re-verified in this pass.

---

## 3. Call-only ads: status in 2025–2026 and the current best way to drive calls from mobile Search

### Takeaway
Call-only ("call") ads are being retired. **Creation was removed in February 2026, and existing call-only ads stop getting impressions in February 2027.** Google's replacement is **responsive search ads plus call assets**. HTP's plan uses RSAs plus a call asset, which is already the recommended path. With no forwarding number in Vietnam, calls are reachable but measurable only as clicks (see §2).

### Cited Findings
- "Call ads (call-only ads) are being deprecated… Key Dates: **February 2026**: All options to create a new call-only ad will be removed. **February 2027**: All existing call-only ads will stop receiving impressions." Google recommends replacing them with "responsive search ads with call assets". The notice is dated October 3, 2025. — [Google Ads Help: Action Required: Transition from call ads to call assets](https://support.google.com/google-ads/answer/16598240?hl=en)
- The developer-side notice is "Upgrade your Call-Only Ads to Responsive Search Ads with Call Assets in the Google Ads API" (Oct 2025). — [Google Ads Developer Blog](https://ads-developers.googleblog.com/2025/10/upgrade-your-call-only-ads-to.html)
- "Any ad group whose only ad is a call only ad goes dark on that date… Google published no regional carve out". This is a secondary summary of the Google notices. — [Relevant Audience](https://www.relevantaudience.com/google-ads-en/google-ads-deprecations-2026-2027-timeline/)
- Mobile call button under the RSA; on desktop, a "Call us" button with a QR code that pre-fills the dialer. — [Google Ads Help: About call assets](https://support.google.com/google-ads/answer/2453991?hl=en)
- On Maps and in Local Ads: Call, Directions and Website action buttons. "Mobile clicks-to-call clicks" is a reportable Maps click type. — [About Local Ads](https://support.google.com/google-ads/answer/3246303?hl=en); [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)
- A message (Zalo) button, when it serves, suppresses the call button. — [How message assets work](https://support.google.com/google-ads/answer/16669188?hl=en)
- Device mix, Vietnam, Oct 2026: mobile 68.18%, desktop 30.77%, tablet 1.05% of web traffic. — [Statcounter: Desktop vs Mobile vs Tablet, Viet Nam](https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet/viet-nam)

### Inferences
- The plan doesn't use call-only ads, so it is consistent with the deprecation and nothing needs migrating.
- The best current call stack for HTP:
  1. RSA plus a call asset with the real number in C1 (the plan already has the "Gọi 0945 042 345" headline).
  2. A location asset, for call buttons on Maps and in Local Ads.
  3. A landing page with a sticky click-to-call bar (already built).
  4. Matching numbers across GBP, call asset and site, to avoid the "incorrect number on sponsored map listings" failure.
- Desktop still carries about 31% of Vietnamese web traffic. The desktop QR "Call us" path means desktop clicks aren't wasted for a call business.

### Gaps
- The Google Ads Help Center navigation (Nov 2026) lists a "Call campaigns" topic. I did not investigate whether this is a new campaign type or just call-ad/asset documentation, nor whether it is available in Vietnam.
- Trade-press snippets disagree on whether the API creation cut-off was January or February 2026. This doesn't matter for UI users.

---

## 4. Location targeting for Cần Thơ: radius vs area, "Presence", and the 1 July 2025 reorganisation (do old districts still exist as targets?)

### Takeaway
Google has **already rebuilt Vietnam's geotargets on the post-merger structure**. In the latest file (2026-10-06):
- **"Can Tho" (ID 9040377) is an Active "Municipality" whose children are exactly 31 Active Wards plus 72 Active Communes (103).** That matches Resolution 1668's 31 phường and 72 xã.
- The 103 include all of former Sóc Trăng and Hậu Giang. The old Sóc Trăng and Hậu Giang provinces are "Removal Planned".
- Only two old Cần Thơ districts survive as legacy "District" targets, **Ninh Kiều and Bình Thủy, both "Removal Planned"**. Cái Răng, Ô Môn, Thốt Nốt, Phong Điền, Cờ Đỏ, Thới Lai and Vĩnh Thạnh now exist only as **new, smaller wards or communes of the same name**.

Consequence: **"Cần Thơ" by name now means 6,360 km² and about 4.2 million people.** **Plan item (c):** "Presence" is right. "Cần Thơ + 15km" must be built as a **radius around the workshop or location asset, or as a hand-picked ward set**, never as the city name.

### Cited Findings
- Resolution 202/2025/QH15 merges the "toàn bộ diện tích tự nhiên và dân số" (entire area and population) of Cần Thơ city, Sóc Trăng and Hậu Giang into a new city still called Cần Thơ. It covers 6,360.83 km² and about 4.2 million people, and borders An Giang, Đồng Tháp, Cà Mau, Vĩnh Long and the East Sea. — [Mekong ASEAN](https://mekongasean.vn/can-tho-cong-bo-bo-may-chinh-quyen-moi-tai-103-xa-phuong-43274.html)
- The exact population is 4,199,824. The city has "103 đơn vị hành chính cấp xã, gồm 31 phường và 72 xã" (103 commune-level units: 31 wards and 72 communes). The old Bình Thủy district area is now 3 wards — [Thư viện Nhà đất](https://thuviennhadat.vn/phap-ly-nha-dat/cap-nhat-danh-sach-phuong-moi-quan-binh-thuy-sau-sap-nhap-can-tho-692473.html):
  - **Thới An Đông** (from Trà An, Trà Nóc, Thới An Đông)
  - **Bình Thủy** (from An Thới, Bình Thủy, and the rest of Bùi Hữu Nghĩa)
  - **Long Tuyền** (from Long Hòa and the rest of Long Tuyền)
- Resolution 1668/NQ-UBTVQH15 (16/06/2025) sets the new wards — [LuatVietnam](https://luatvietnam.vn/hanh-chinh/nghi-quyet-1668-nq-ubtvqh15-2025-sap-xep-don-vi-hanh-chinh-cap-xa-can-tho-403016-d1.html):
  - Ninh Kiều = Tân An + Thới Bình + Xuân Khánh
  - Cái Khế = An Hòa + Cái Khế + part of Bùi Hữu Nghĩa
  - Tân An = An Khánh + Hưng Lợi
  - An Bình = An Bình + xã Mỹ Khánh + part of Long Tuyền
  - Cái Răng = Lê Bình + Thường Thạnh + Ba Láng + Hưng Thạnh
  - Hưng Phú = Tân Phú + Phú Thứ + Hưng Phú
  - Ô Môn = Châu Văn Liêm + Thới Hòa + Thới An + xã Thới Thạnh
  - The resolution cites Local Government Organisation Law No. 72/2025/QH15.
- A legal Q&A titled "Sau sáp nhập TP Cần Thơ còn quận không?" (Does Cần Thơ still have districts after the merger?) reports the city has no districts after the merger. Search snippet only; the page returned HTTP 403. — [ThuVienPhapLuat](https://thuvienphapluat.vn/hoi-dap-phap-luat/sau-sap-nhap-tp-can-tho-con-quan-khong-138055401.html)
- **Google geotargets** — page: [Google Ads API: Geo targets](https://developers.google.com/google-ads/api/data/geotargets) ("Latest zipped CSV (2026-10-06)"; previous 2026-08-12); file: [geotargets-2026-10-06.csv.zip](https://developers.google.com/static/google-ads/api/data/geo/geotargets-2026-10-06.csv.zip). My filter of that file shows:
  - **Vietnam (3,749 rows):**
    - Communes: 2,621 Active
    - Wards: 686 Active
    - Districts: 236, all "Removal Planned"
    - Provinces: 28 Active, 29 "Removal Planned" (28 matches the post-merger count of provinces)
    - Municipalities: 12 Active
    - Cities: 69 Active, 37 "Removal Planned"
  - **Can Tho 9040377** ("Can Tho,Vietnam", Municipality, Active) has these children: Ward Active 31, Commune Active 72, District "Removal Planned" 6, Municipality Active 1. The last is a duplicate "Can Tho,Can Tho,Vietnam" (9053233) with no children.
  - **Active targets for the old urban core:**
    - Wards: Ninh Kieu 9267066, Cai Khe 9267057, Tan An 9267067, An Binh 9267069, **Binh Thuy 9267065**, **Long Tuyen 9267068**, **Thoi An Dong 9267063**, Cai Rang 9267070, Hung Phu 9267026, O Mon 9267062, Phuoc Thoi 9267061, Thoi Long 9267060, Thot Not 9264407, Tan Loc 9264409, Thuan Hung 9267085, Trung Nhut 9267086
    - Communes: Phong Dien 9267076, Nhon Ai 9267075, Thoi Lai 9267077, Co Do 9267082, Vinh Thanh 9267088
  - **Former Sóc Trăng and Hậu Giang units, now under Can Tho:** Soc Trang (ward) 9267010, My Xuyen 9267008, Vinh Chau 9267198, Tran De 9267199, Vi Thanh 9267124, Nga Bay 9267022, Long My 9267120, Phung Hiep 9267134, among others.
  - **Marked "Removal Planned":**
    - Provinces: Soc Trang 9047183, Hau Giang 9047175
    - Cities: Soc Trang 9053236, Vi Thanh 9053240, Nga Bay 9074092
    - Legacy "District"-type rows under Can Tho: **Ninh Kieu 9208989**, **Binh Thuy 9251435**, Long Hoa 9234514, Phuoc Thoi 9247187, Hung Loi 9251987, An Thoi 9261243
  - No legacy rows remain for the old Cái Răng, Ô Môn, Thốt Nốt (urban districts) or Phong Điền, Cờ Đỏ, Thới Lai, Vĩnh Thạnh (rural districts). Their names exist only as the new Ward/Commune targets above.
- Location options: "Target your ads to people in, regularly in, or who've shown interest in geographic locations… You can select whether you'd like your ad to appear for someone's physical location, locations of interest, or both." — [Google Ads Help: About targeting geographic locations](https://support.google.com/google-ads/answer/2453995?hl=en)
- More on location options — [Google Ads Help: advanced location options](https://support.google.com/google-ads/answer/1722043?hl=en):
  - "Presence or Interest" reaches people who "not only exist in your targeted locations, but have shown an interest in your targeted locations". Presence is suggested when you "only want to target users in specific locations".
  - Targeting uses signals including "users' settings, devices, and behavior"; "100% accuracy is not guaranteed".
  - Radius needs "at least 1 km", and locations must meet "minimum privacy thresholds".
  - "Location targeting doesn't determine geographic borders."
  - For AI Max "locations of interest", a location named in the query is considered first.
- Google's Maps setup links to "Target customers near an address with location assets", meaning radius targeting around the linked location. — [Show local search ads on Google Maps](https://support.google.com/google-ads/answer/7040605?hl=en)

### Inferences
- **Plan check (c):**
  - **"Presence" is supported** by Google's own guidance for advertisers who only want people physically in the area.
  - **"Cần Thơ + 15km" is ambiguous and risky after the merger.** Selecting "Cần Thơ" (9040377) by name now includes former Sóc Trăng and Hậu Giang (6,360 km²). Drawing the radius around the merged municipality's pin is also uncertain, because the pin's position after the merger is unknown.
  - Build the radius around the **workshop address or the GBP location asset in Bình Thủy**, or select named new wards (Ninh Kiều, Cái Khế, Tân An, An Bình, Bình Thủy, Long Tuyền, Thới An Đông, Cái Răng, Hưng Phú, Ô Môn…).
  - Check the map preview to see whether 15 km reaches Ô Môn and Thốt Nốt.
- **Don't select "Removal Planned" targets.** That means the legacy Ninh Kiều/Bình Thủy "District" rows and the Sóc Trăng/Hậu Giang provinces. They will presumably disappear and leave the campaign with a broken target. When searching the location picker for "Ninh Kiều" or "Bình Thủy", two entries may appear; pick the **Ward** (9267066 / 9267065).
- **Copy risk created by the merger:** the description "Phục vụ toàn Cần Thơ, không tính phí đi lại" (serving all of Cần Thơ, no travel fee) now legally covers Sóc Trăng, Vị Thanh and Ngã Bảy as well. Either narrow the claim (for example "nội thành Cần Thơ", inner-city Cần Thơ, or named areas), or accept free long trips. The headline "Bình Thủy · Ninh Kiều" stays valid because both are still official ward names, though each now covers less area than the old district.
- Under Presence, Cần Thơ natives living in HCMC who search for a parent's broken shutter won't see the ads. This is an acceptable trade-off for a 210K₫/day budget.
- Google has migrated 3,307 Active ward and commune targets nationally (2,621 communes plus 686 wards). A Vietnamese legal site puts the official national total of commune-level units at 3,321, per a listing title. That suggests the migration is essentially complete. — [ThuVienPhapLuat listing](https://thuvienphapluat.vn/hoi-dap-phap-luat/danh-sach-3321-dvhc-cap-xa-cua-34-tinh-thanh-sau-sap-nhap-2025-chi-tiet-ra-sao-138053823.html)

### Gaps
- What centre point Google uses for a radius around the merged "Can Tho" municipality, and what boundary the duplicate 9053233 covers. Check visually in the UI.
- When the "Removal Planned" rows will be deleted, and what happens to campaigns still using them, is not documented in the pages read.
- Whether GBP and Maps addresses for HTP have been or need to be updated to the new ward names was not researched.

---

## 5. Vietnamese query behaviour: diacritics vs unaccented queries, close variants, local door vocabulary, "gần đây"/near-me, voice, mobile

### Takeaway
Google's documentation says close variants apply to **all match types with no opt-out**, and that they include "**accents**" in **all languages**. So accented exact and phrase keywords should also catch unaccented queries such as "sua cua cuon can tho". **Plan item (e) is therefore supported**, and there's no need to duplicate the keyword list without diacritics. However, I found no Vietnamese-specific confirmation, including whether **đ↔d** counts as an "accent". Verify in the week-1 search-terms report.

- **Search engines:** Google is about 93% of searches in Vietnam.
- **Devices:** mobile is about 68% of web traffic.
- **No reliable 2024–2026 data** was found on the share of unaccented queries, on "gần đây" behaviour, or on voice search in Vietnam.

### Cited Findings
- "By default, all keyword match types are eligible to match to close variants. There's no way to opt out." — [Google Ads Help: Keyword close variants: Definition](https://support.google.com/google-ads/answer/9342105?hl=en)
- The "Words with closely related syntax" variant type is defined as "misspellings, singular or plural forms, stemmings (for example, floor and flooring), abbreviations, or accents", applying to **"All languages"**. — [Keyword close variants: Definition](https://support.google.com/google-ads/answer/9342105?hl=en)
- Other variant types are listed for a language set **that includes Vietnamese**: implied words ("[daydream vr headset]… 'daydream headset' since 'vr' is implied") and phrase reorderings ("red shoes" → "running shoes red"). — [Keyword close variants: Definition](https://support.google.com/google-ads/answer/9342105?hl=en)
- "Broader match types capture all the queries of narrower match types… a phrase match keyword will match all the searches as the same keyword in an exact match." — [Google Ads Help: About keyword matching options](https://support.google.com/google-ads/answer/7478529?hl=en)
- Exact match has included "implied words, paraphrases, and other terms with the same meaning" since the 2018 change (an older document). — [Google Ads Help: Match the intent of a search with close variants](https://support.google.com/google-ads/answer/9131274?hl=en)
- Vietnamese poses tone and diacritic transcription problems ("ca means to chant; cà, tomato; cá, fish"). Google sampled northern and southern accents when building Vietnamese voice search. **Dated 24/07/2013, so possibly outdated.** — [VOV](https://english.vov.vn/en/society/google-voice-search-comes-to-vietnam-262925.vov)
- Search engine share in Vietnam, Oct 2026: Google 93.38%, CocCoc 5.6%, Bing 0.62%, Yahoo 0.3%. — [Statcounter: Search Engine Market Share Viet Nam](https://gs.statcounter.com/search-engine-market-share/all/viet-nam)
- Web traffic by device, Oct 2026: mobile 68.18%, desktop 30.77%, tablet 1.05%. — [Statcounter](https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet/viet-nam)
- Internet use: 85.6 million internet users (Oct 2025), 84.2% penetration; 137 million cellular connections (134% of population); 79.0 million social media identities. — [DataReportal: Digital 2026 Vietnam](https://datareportal.com/reports/digital-2026-vietnam)
- Door-trade vocabulary used by Vietnamese business directories and press:
  - "Cửa Sắt Kéo" (steel pull gate) — [Yellow Pages VN category](https://yellowpages.vn/cls/484603/cua-sat-keo.html)
  - "cửa kéo đài loan" (Taiwan-style pull gate) — [Trang Vàng category](https://trangvangvietnam.com/products/165220/cửa-kéo-đài-loan.html)
  - "cửa cuốn đài loan" (Taiwan-style rolling shutter) — [Trang Vàng category](https://www.trangvangvietnam.com/products/131324/cửa-cuốn-đài-loan.html)
  - "cửa cổng xếp" (folding gate), in a VnExpress headline — [VnExpress](https://vnexpress.net/lua-chon-cua-cong-xep-tai-truong-hung-phat-3563807.html)
- HTP's current keyword list already covers several of these local terms: "cửa cuốn đài loan", "cửa cuốn khe thoáng", "cửa cuốn tấm liền", "bình lưu điện cửa cuốn", "sửa cửa cuốn tại nhà", "thay motor cửa cuốn cần thơ". It has no "cửa xếp"/"cửa sắt kéo", no "mô tơ" spelling, no "lưu điện" without "bình", no "điều khiển" (remote) and no "gần đây" terms. — [htp/ads/google-ads-keywords.csv](C:/Users/mth97/Enki/htp/ads/google-ads-keywords.csv)

### Inferences
- **Plan check (e) — supported:**
  - Accented exact and phrase keywords are the right default. Google says accent variants match automatically in all languages, and phrase covers exact.
  - Adding unaccented duplicates is probably redundant. If week-1 search terms show unaccented queries are *not* matching, especially đ↔d forms such as "dai loan", add unaccented exact variants for the top C1 keywords only.
- **Ambiguity grows without diacritics.** "cua cuon" is also read as crab/rolls, which compounds the spring-roll problem the plan already observed. The account-level negatives (food terms such as "gỏi cuốn", "bánh cuốn", "cua") matter more than usual. See Gaps on whether negatives match accent variants.
- Candidate terms to validate in Keyword Planner before adding. These are candidates, not volume claims:
  - "cửa xếp", "cửa sắt kéo", "cửa cổng xếp" (synonyms of cửa kéo)
  - "mô tơ cửa cuốn" (a common spelling of motor)
  - "lưu điện cửa cuốn"
  - "điều khiển cửa cuốn" / "remote cửa cuốn"
  - "sửa cửa cuốn gần đây"
- Exact match now covers "same meaning" and implied words for Vietnamese. So [sửa cửa cuốn] may already pick up "sửa cửa cuốn gần đây" or "thợ sửa cửa cuốn". Watch the search-terms report before adding near-me variants.
- Voice queries come out as fully accented text from speech recognition, so they don't add a diacritics problem; they mainly lengthen queries. This is inferred from how ASR works, not from Vietnam data.
- Google holds about 93% of search and mobile is about 68% of web traffic. Mobile tap-to-call/Zalo is the main conversion surface. CocCoc (5.6%) can't be bought through Google Ads; Bing is negligible.

### Gaps
- **Share of Vietnamese queries typed without diacritics:** no reliable 2024–2026 statistic found (Vietnamese and English searches tried).
- **No Google statement specific to Vietnamese diacritics**, including whether đ↔d is treated as an accent variant.
- **Whether negative keywords match accent variants.** Google's negative-keyword documentation (not fetched in this pass) is generally understood to say that negatives do *not* match close variants. If that holds, the 39 accented negatives won't block unaccented queries such as "cua cuon tuyen dung", and unaccented copies of the key negatives would be needed. Verify.
- **"gần đây"/near-me behaviour in Vietnam:** no Think with Google or other data found.
- **Voice-search share in Vietnam (2024–2026):** none found. A 2019 We Are Social figure surfaced via Statista but was not verified.
- **Search volumes for Cần Thơ door terms:** need Keyword Planner access; not available to this research.

---

## 6. Zalo: how Search ads can connect to Zalo, what Google policy allows, and the measurement impact

### Takeaway
The compliant route is now the **message asset with Zalo**, which Google's Help page explicitly supports via an **Official Account ID or custom zalo.me URL**. **Sitelinks pointing at zalo.me are not permitted** by default: sitelinks must match the final URL's domain. Google's third-party exceptions name sites such as Facebook, YouTube and Instagram, but **Zalo is not listed**. Final URLs that are zalo.me, or that redirect there, run into "Destination mismatch" and lose all on-site tracking.

So the plan's **"Liên hệ Zalo" sitelink should land on a hungthanhphat.vn page**, where `zalo_click` fires, not on zalo.me.

### Cited Findings
- Zalo setup in message assets: "For Facebook Messenger and Zalo, provide your URL with username. You can also provide a custom URL name or your account ID for Zalo… Zalo Official account ID: https://zalo.me/OA ID; Zalo custom URL: https://zalo.me/custom URL name". Message assets also have a configurable "Starter message", and the headline must not mention the messaging platform. — [Google Ads Help: About message assets](https://support.google.com/google-ads/answer/14888522?hl=en)
- Zalo support was reported rolling out on 26 Nov 2025. — [Search Engine Roundtable](https://www.seroundtable.com/google-ads-facebook-zalo-messenger-40493.html)
- A headline click goes to the website; a click on the message button "start[s] a conversation with your business". The message button suppresses calls and lead forms. — [Google Ads Help: How message assets work](https://support.google.com/google-ads/answer/16669188?hl=en)
- Sitelink policy: "The following is not allowed: Sitelink URLs that don't match the domain of the ad's final URL." Third-party exceptions apply only "under limited circumstances". Examples given: "select online retailers (Amazon, Best Buy), a Facebook page, Twitter account, YouTube video, LinkedIn profile, or Instagram account". In those cases the link text "must… include the full domain name", and if it doesn't, Google "may insert it into the headline". — [Ads policy: Sitelink asset requirements](https://support.google.com/adspolicy/answer/1054210?hl=en)
- "Destination mismatch" disapproval triggers include "The domain or domain extension in the display URL doesn't match the final and mobile URLs" and "Redirects from the final URL that take the user to a different domain". — [Ads policy: Destination requirements](https://support.google.com/adspolicy/answer/6368661?hl=en)
- Zalo had 78.3 million monthly active users in Vietnam, equal to 77.0% of the population and "91.4 percent of Vietnam's internet users". — [DataReportal: Digital 2026 Vietnam](https://datareportal.com/reports/digital-2026-vietnam)

### Inferences
- **Plan check, sitelink "Liên hệ Zalo":** fine if it points to an on-domain contact page with a Zalo button. That keeps `zalo_click` measurable in GA4 and Ads. A direct zalo.me sitelink risks disapproval, or Google inserting "zalo.me" into the headline, and the click becomes invisible to site tracking.
- **Adding a Zalo message asset requires:**
  - A **Zalo Official Account** (OA) or custom URL. A personal-number `zalo.me/09…` link is not among the documented formats.
  - Advertiser verification.
  - Ideally conversion-based bidding, which conflicts with the weeks 1–2 Maximise Clicks plan.
  - The plan's RSA headlines don't mention Zalo, so they are compliant.
- **Measurement:** chats started from the message asset happen off-site, so GA4 `zalo_click` won't fire for them.
  - Use Google's message-asset reporting (metrics unknown).
  - Tag Google-originated chats with a **distinctive Starter message** so they can be counted manually in the Zalo OA inbox (for example "Chào HTP, em thấy quảng cáo trên Google…", roughly "Hi HTP, I saw your ad on Google…").
  - The tracking design belongs to the conversion-tracking researcher.
- **Where to deploy the Zalo message asset:**
  - C2/C3 (installs and quotes), where photo-and-measurement chats are normal.
  - C1 only as a test, because each Zalo impression displaces the call button.

### Gaps
- Whether a Zalo personal account (rather than an OA) works in message assets.
- Whether the Zalo option is visible to a new Vietnamese account during the beta.
- What metrics or conversions message assets report.
- Whether Google has in practice approved or disapproved zalo.me sitelinks: no Vietnamese practitioner report was found in Vietnamese or English searches.

---

## 7. Ad scheduling: when do Vietnamese households and shop owners search for door repair or installation (hour of day, day of week, Sundays)?

### Takeaway
**No hour-of-day or day-of-week search data for door repair or installation in Vietnam was found.** The only timing evidence is general and dated: RMIT (Sep 2023) says **20:00–22:00 is the ideal time to advertise to Vietnamese users**, in a social/chat context, not search. **Plan item (d), 07:00–19:00 Mon–Sat, is a staffing assumption, not an evidence-based schedule.** It excludes every Sunday and the 19:00–22:00 window that the one available source rates highest.

### Cited Findings
- "8 đến 10 giờ tối là thời điểm lý tưởng trong ngày để quảng cáo tới người dùng Việt" (8–10 pm is the ideal time of day to advertise to Vietnamese users). The same piece says 97% of users go online several times a day, averaging 6.4 hours. **Sep 2023, older than 2024; based on social and chat platforms, not Google Search.** — [RMIT University Vietnam](https://www.rmit.edu.vn/vi/tin-tuc/tat-ca-tin-tuc/2023/sep/ven-man-do-hot-cua-chat-va-mang-xa-hoi-o-viet-nam)
- The plan sets "Ad schedule **07:00–19:00 Mon–Sat**, matching 08:00–17:30 plus a shoulder", with the call asset "scheduled 07:00–19:00". — [htp/paid-acquisition-plan.md §3.2/§3.4](C:/Users/mth97/Enki/htp/paid-acquisition-plan.md)
- A Zalo message asset lets a customer start a conversation that HTP can answer later. — [Google Ads Help: About message assets](https://support.google.com/google-ads/answer/14888522?hl=en)
- Searches for Vietnamese consumer trends, Google "khung giờ" (time-slot) data and Think with Google APAC turned up annual keyword reports only, with no hourly patterns. — [VnEconomy: Người Việt đang tìm kiếm gì nhiều nhất trên Google?](https://vneconomy.vn/nguoi-viet-dang-tim-kiem-gi-nhieu-nhat-tren-google.htm)

### Inferences
- Rolling shutters on Vietnamese shophouses are opened at opening time and closed at night, so failures are likely discovered early morning and evening, including Sundays when shops trade. This is an inference, unsourced. The plan's cutoffs (start 07:00, end 19:00, no Sunday) sit right on those moments.
- **An evidence-gathering alternative:**
  - For the first 2–4 weeks, run ads roughly 06:00–22:00, 7 days a week. Keep the daily budget as the cost control.
  - Schedule the **call asset to staffed hours** (if asset scheduling is available as the plan assumes; not re-verified).
  - Let the **Zalo message asset and the landing page's Zalo button** cover off-hours.
  - Then trim using Google Ads' hour-of-day and day-of-week reports.
  - If the family really can't answer outside 08:00–17:30, the plan's schedule is defensible. Frame it as a capacity choice, not as where demand is.

### Gaps
- No Google Trends hourly data, no Think with Google APAC hour-of-day data for home services in Vietnam, and no Vietnamese door-trade data on when repair calls arrive.
- No data on Sunday search behaviour for home repairs in Vietnam.
- HTP's own call log by hour would be the best prior and should be checked if it exists.

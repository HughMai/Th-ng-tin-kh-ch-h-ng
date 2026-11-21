# Google Ads Conversion Tracking and Data Privacy for HTP (Cần Thơ, Vietnam), as of 2026-11-07

*Scope: measurement and privacy only. Google Ads Help pages, Google developer docs and the Vietnamese legal texts (via hethongphapluat.com and luatvietnam.vn) were fetched and read on 2026-11-07. Practitioner and law-firm material is labelled as such, and "search-snippet level" means the claim came from a search-result summary rather than a page I read in full. Legal content is informational, not legal advice. Points that need a lawyer are flagged **[lawyer check]**. Availability tags: **[VN: available]**, **[VN: unavailable]**, **[VN: unclear]**.*

---

## 1. Native Google Ads tag vs importing GA4 key events; primary vs secondary; lead values

### Takeaway
Bid on **native Google Ads conversion actions**, fired from the existing single gtag.js with the AW- ID, and keep GA4 key events for analytics. If GA4 events are imported as well, they have to stay **secondary** so leads are not counted twice. Give all lead taps the same stage and proxy values built from HTP's own CRM economics: about 3.46M VND gross profit per job (16.8M × 20.6%) multiplied by the measured lead-to-job rate. Once the CRM-fed "qualified lead (báo giá sent)" stage reaches about 15 a month, make it the single primary goal.

### Cited Findings
**How imported GA4 key events behave in Google Ads** [VN: available; GA4 and the Ads tag are global products, and no country restriction appeared in the docs read]
- A Google Ads conversion created from a GA4 key event shares its data between the two products: "the conversion data is shared between Google Ads and Google Analytics so you're viewing the same data across platforms." — [Google Ads Help: Create Google Ads conversions based on Google Analytics key events](https://support.google.com/google-ads/answer/10632359?hl=en)
- Attribution of GA4-imported web conversions is controlled **in GA4** (Advertising > Conversion management > Conversion Attribution Settings). The choices are "Google Paid Channels" or "Paid and Organic Channels". Since June 2023 the default for newly linked properties has been Google Paid Channels. — [same page](https://support.google.com/google-ads/answer/10632359?hl=en)
- "You won't see view-through conversions if you are importing conversions from Analytics because native Google Ads conversion measurement is required for this feature." — [same page](https://support.google.com/google-ads/answer/10632359?hl=en)
- If the account already has goals from an Analytics property, Google sets GA4-based conversion actions to "secondary" "to prevent counting the same event twice for bidding." — [same page](https://support.google.com/google-ads/answer/10632359?hl=en)
- Practitioners agree on the risk: when a native Ads tag and an imported GA4 event both measure the same lead and both are primary, every lead is counted twice — [Delante](https://delante.co/differences-in-conversion-counts-google-ads-vs-analytics/); [Datanostro troubleshooting](https://datanostro.com/cs/docs/troubleshooting/ts-double-conversions-in-google-ads/) (search-snippet level)
- Imported GA4 conversions arrive later than native-tag conversions, but practitioner estimates disagree, ranging from about 12 h (last click) to 24–48 h or more. Google's own documentation, as read, did not confirm a figure — [Analyzify](https://analyzify.com/hub/discrepancy-between-google-ads-and-ga4); [Singlegrain](https://www.singlegrain.com/blog-posts/analytics/google-ads-conversion-tracking-troubleshooting-and-setup/) (search-snippet level)
- Google Ads uses data-driven attribution by default. GA4 reports can each use different models (for example, the traffic acquisition report is last-click), so the two platforms report different numbers — [Delante](https://delante.co/differences-in-conversion-counts-google-ads-vs-analytics/)
- In 2024 GA4 "conversions" were renamed "key events". Only Google Ads conversions, imported or native, drive Smart Bidding — [Relevant Audience: GA4 key events guide](https://www.relevantaudience.com/analytics/ga4-key-events-guide/) (search-snippet level)
- The Google Ads tag "sets new cookies on your domain, which will store information about the ad click that brought someone to your site", and Google asks advertisers to give "clear and comprehensive information about data collection, and obtaining consent where legally required." — [Google Ads Help: Import phone call conversions](https://support.google.com/google-ads/answer/6275629?hl=en)

**Enhanced-conversions platform change in 2026**
- "Starting in April 2026: Google Ads will simultaneously accept user-provided data from website tags, Data Manager, and API connections." "Starting in June 2026: Enhanced conversions for web and leads will be combined into a single feature with a simple on/off switch." Existing users are migrated automatically if they already accepted the customer data terms. — [Google Ads Help: Updates to your enhanced conversions settings](https://support.google.com/google-ads/answer/16884284?hl=en)

**What to optimise to (primary vs secondary)**
- "Select a single stage of your lead-to-sale funnel as your bid optimization goal; choose a goal with a relatively short conversion delay and at least 15 monthly conversions." — [Google Ads Help: Value-based Bidding Best Practices](https://support.google.com/google-ads/answer/14792795?hl=en)
- Google advises against "selecting goals from multiple stages of your Lead Journey Mapping for optimization". Lead-gen goals such as "qualified lead", "converted lead", "book appointment" and "request quote" "automatically trigger invalid traffic protections, built specifically for lead generation campaigns." The native Lead Journey Mapping tool maps funnel stages and lets you attach conversion actions, values and delays to each. — [Google Ads Help: Best practices for generating high-quality leads](https://support.google.com/google-ads/answer/13489421?hl=en)
- Practitioners recommend one conversion action per funnel stage (for example, qualified lead and closed deal): the stage you bid on is primary and the rest are secondary — [Relevant Audience: Offline conversion import guide](https://www.relevantaudience.com/google-ads-en/google-ads-offline-conversion-import-guide/) (practitioner, summarising Google guidance)
- Phone-number click conversions: "Unlike other phone call conversion measurement, this feature only tracks clicks on your phone number, not actual phone calls." **[VN: available — tag-based]** — [Google Ads Help: Measure phone number clicks on a mobile website](https://support.google.com/google-ads/answer/6095878?hl=en)

**Lead values**
- Google says to "specify the value you want to maximize, like sales revenue, profit margins, or lead scores". It adds: "If exact values are challenging to determine, utilize proxy values that align with your business priorities," and notes that "Particular answers on lead forms may indicate higher quality leads." — [Value-based Bidding Best Practices](https://support.google.com/google-ads/answer/14792795?hl=en)
- Upload every conversion with a value if you plan to use tCPA, tROAS or Maximize conversion value — [Relevant Audience OCI guide](https://www.relevantaudience.com/google-ads-en/google-ads-offline-conversion-import-guide/) (practitioner summary of Google guidance)
- From June 2026, "Maximize conversions with a Target CPA" is relabelled "Target CPA" and "Maximize conversion value with a Target ROAS" becomes "Target ROAS". Bidding behaviour does not change. — [Google Ads Help: About Smart Bidding using value-based bidding for Search and Shopping](https://support.google.com/google-ads/answer/15099424?hl=en)

### Inferences
- **Recommended conversion-action set for HTP**, built from the findings above. All lead taps sit in one "lead" stage, which keeps to Google's single-stage rule while giving bidding enough volume:

| Conversion action | How measured | Phase 1 (launch) | Phase 2 (≥15 qualified leads/mo) | Value | Counting |
|---|---|---|---|---|---|
| Lead – web form | Native AW event on confirmed HTTP 200 (existing `form_submit`), `transaction_id` = CRM lead id, enhanced-conversion phone where consented (§4) | **Primary** | Secondary | V (full lead value) | One |
| Lead – call tap (web) | Native AW event on `tel:` click (existing `call_click`) | **Primary** | Secondary | ≈ V × (tap→real-lead rate) | One |
| Lead – Zalo tap (web) | Native AW event on `zalo.me` click (existing `zalo_click`) | **Primary**, because most customers use Zalo; leaving it out under-trains bidding | Secondary | ≈ V × (tap→real-lead rate) | One |
| Call-asset interactions ("Calls from ads", no forwarding number) | Google ad-interaction data (§2) | **Secondary**. Without a duration filter every call-asset click would count as a conversion, so the action would show a 100% conversion rate | Secondary | — | One |
| Qualified lead (báo giá sent) | Offline/ECL upload from CRM (§3) | Secondary (observe) | **Primary** | V_q from CRM | One |
| Job won | Offline/ECL upload from CRM with the order's gross profit | Secondary | Secondary (value-based bidding only if ≥15/mo, §3) | Actual gross profit | One |
| GA4 key events (`form_submit`, `call_click`, `zalo_click`) | GA4 import | Secondary, or not imported at all | Secondary | — | — |

- **Lead-value arithmetic** using the CRM figures in the brief: 16,800,000 × 0.206 ≈ **3,460,000 VND gross profit per won job**. Lead value V = 3.46M × lead→job rate: 10% → ~346k, 20% → ~692k, 30% → ~1.04M VND. Use gross profit rather than revenue so "conversion value / cost" reads as a margin-based return. The 16.8M figure is an all-order average. Ads aimed at repairs (sửa chữa) will close at much smaller tickets, so compute V separately for each campaign's service line.
- **Native tag vs GA4 import for HTP:** both are workable. Native is better here because it supports view-through, has no import lag, keeps attribution inside Google Ads, and accepts `transaction_id`. The plan already provisions the AW- ID for it (§2.8). What must not happen is **both versions of the same event set to primary**.
- **Plan check, `ads/README.md` "import these three from GA4 and mark form_submit and call_click as primary":** *partially supported.* Importing works. The cost is no view-through, attribution governed by GA4 settings, and import lag, and native AW conversions are the cleaner choice. Leaving `zalo_click` secondary conflicts with the brief's own observation that most customers message on Zalo. Making `call_click` primary is acceptable only as a launch proxy, because a tap is not a call.
- **Plan check, §2.8 "Conversions fire on a confirmed HTTP 200, never on submit":** *supported* by Google's emphasis on capturing lead submissions accurately ([VBB best practices](https://support.google.com/google-ads/answer/14792795?hl=en)). Add `transaction_id` (the CRM lead id) so double submits are deduplicated and the web conversion can later be joined to the offline outcome.
- **Plan check, §2.8 "GA4 and Google Ads share one gtag.js load":** sound, since one Google tag can serve several destinations (not re-verified this session). In practice the bigger double-counting risk is duplicated *conversion actions* (native plus import, both primary), not a duplicated script.

### Gaps
- No official Google figure for GA4-import latency was found; the practitioner figures conflict.
- Not checked: whether GA4's user-provided-data collection can supply enhanced conversions for *imported* key events. This matters only if HTP stays on GA4 import.
- HTP's tap→lead and lead→job rates for each channel are unknown and must be measured in the CRM before values can be anything more than placeholders.

---

## 2. Phone calls and Zalo: forwarding numbers in Vietnam, fallbacks, third-party tracking, Zalo leads

### Takeaway
**Google forwarding numbers, and with them call reporting, are not available in Vietnam.** The plan's line "Use Google's forwarding number so calls are tracked as conversions automatically" will not work. In a Vietnamese account there is no call-duration measurement, no "calls >60s" conversion, no website call tracking through a forwarding number, and no phone-call conversion import. Four fallbacks remain, from weakest to strongest:
1. Tap conversions on the site (`tel:` and `zalo.me`).
2. Call-asset interaction data.
3. A **dedicated number (and Zalo account) used only for ads**, which lets HTP count real calls and messages in its own logs.
4. **Uploading CRM outcomes keyed by the hashed caller phone** (enhanced conversions for leads). This is the only route found that can tie phone and Zalo leads without a gclid back to the ads.

### Cited Findings
- **Google's forwarding-number country list (read 2026-11-07):** Argentina, Australia, Belgium, Brazil, Canada, Chile, Colombia, Czech Republic, Denmark, France, Germany, Hungary, India, Indonesia, Ireland, Israel, Italy, Japan, Mexico, Poland, Portugal, Romania, Russia, Slovakia, South Africa, Spain, Sweden, Switzerland, United Kingdom, United States. **Vietnam is not listed and does not appear anywhere on the page.** **[VN: unavailable]** — [Google Ads Help: Google forwarding number](https://support.google.com/google-ads/answer/2382961?hl=en). The same table, also without Vietnam, appears on [About call reporting](https://support.google.com/google-ads/answer/2454052?hl=en).
- Call reporting assigns a forwarding number "enabling you to track details like call duration, call start time, caller phone number for calls over 15 seconds (except in India), and whether the call was connected". Turning it off "shows your direct business number but prevents Google Ads from tracking calls." Google adds: "If you'd like to show your own business number or use third-party call tracking, you can turn off call reporting." — [About call reporting](https://support.google.com/google-ads/answer/2454052?hl=en)
- The "Calls from ads" conversion requires "a business in an eligible country… The country code of the phone number added to a call asset or location asset should be in the list of eligible countries." Google also states: "If you turn off call reporting, or in the rare event a Google forwarding number isn't available, conversions will be classified based on ad interaction data." **[VN: duration-based call conversions unavailable; interaction-based classification unclear]** — [Google Ads Help: Measure calls from ads](https://support.google.com/google-ads/answer/6095882?hl=en)
- Call recording and "AI qualified call leads" are "currently limited to calls where both parties are in the U.S. or Canada." **[VN: unavailable]** — [same page](https://support.google.com/google-ads/answer/6095882?hl=en)
- Importing phone-call conversions "requires Google forwarding numbers". Calls-from-ads imports need "at least one call asset or call-only ad using a Google forwarding number". Website call conversions rely on a "phone snippet [that] replaces a phone number on your website with a Google forwarding number." **[VN: both unavailable]** — [Google Ads Help: Import phone call conversions](https://support.google.com/google-ads/answer/6275629?hl=en)
- Phone-number click conversions track "only… clicks on your phone number, not actual phone calls." **[VN: available]** — [Measure phone number clicks on a mobile website](https://support.google.com/google-ads/answer/6095878?hl=en)
- Forwarding numbers "shouldn't be copied and promoted outside of Google Ads… can change or be reassigned at any time" (relevant only in countries where they exist) — [Google forwarding number](https://support.google.com/google-ads/answer/2382961?hl=en)
- **Third-party call tracking, general mechanics:** each source gets its own number, and dynamic number insertion (DNI) swaps the number on the site through a JavaScript snippet. Pool size limits accuracy: "if you only have five tracking numbers but twenty simultaneous visitors from Google Ads, some sessions won't get unique numbers." — [iovox guide](https://blog.iovox.com/guide-to-call-tracking-google-analytics-google-ads-google-tag-manager/) (2020, possibly outdated; search-snippet level). If a provider is not integrated with Google Ads, call outcomes can be uploaded as offline conversions — [Cometly](https://www.cometly.com/post/track-phone-call-conversions-from-ads) (search-snippet level)
- **Vietnamese providers:** Stringee's site presents StringeeX, a cloud contact-centre and API product with softphone call handling — [Stringee](https://stringee.com/vi). OMICall presents a multi-channel virtual PBX ("Tổng đài ảo đa kênh") and hotline numbers ("Đầu số tổng đài") — [OMICall](https://omicall.com/). Neither page, as fetched, mentioned ad call tracking, DNI or a Google Ads integration.
- **Zalo:** no official Google documentation on measuring `zalo.me` clicks was found. Google's click-conversion guidance says to add an event snippet to the button or link being measured — [Google Developers (VI): Đo lường lượt chuyển đổi](https://developers.google.com/tag-platform/devguides/conversions?hl=vi). A vendor page describes tracking a Zalo chat widget through GTM — [Boei](https://boei.help/track-zalo-on-google_tag_manager) (vendor marketing).

### Inferences
- **Reliability ladder for HTP's phone and Zalo measurement:**

| Method | VN status | What it actually measures | Reliability as a lead signal |
|---|---|---|---|
| Forwarding-number call reporting / "Calls from ads" with duration (e.g. >60 s) | **Unavailable** | — | — |
| Website call conversions (forwarding-number DNI) | **Unavailable** | — | — |
| Import phone-call conversions | **Unavailable** (needs a forwarding number) | — | — |
| Call-asset clicks, "classified based on ad interaction data" | **Unclear**: Google's wording implies a fallback, but whether a VN account can create or use the action needs testing in the UI | A tap on the ad's call button | Low. Every tap counts, with no duration filter |
| Website `tel:` tap (`call_click`) | **Available**, already built | A tap, not a connected call | Low–medium |
| Website `zalo.me` tap (`zalo_click`) | **Available**, already built | Intent to open Zalo, not a message sent | Low |
| Dedicated ads-only number (virtual hotline from a Stringee/OMICall-type provider, a telco, or a second SIM), shown in the call asset and swapped onto the site for ad sessions | **Plausible**: providers sell numbers and PBX logs, but no ads integration was found | Real calls with caller ID, time and duration from the PBX log | Medium–high for counting ad calls; attribution only at campaign level unless the number pool is per campaign |
| Session-level DNI that captures the gclid | **Unclear**: no Vietnamese vendor found | A real web call tied to the click | High, if a vendor exists |
| CRM outcome upload keyed by hashed caller phone (enhanced conversions for leads, §3) | **Available** (no country restriction found) | A real qualified lead or job, matched to signed-in Google users who engaged with an ad | Medium; Vietnamese match rate unknown |

- **Low-cost "static DNI" HTP could build itself.** `lib/attribution.ts` already stores the utm/gclid for 30 days. When a session carries a gclid or `utm_medium=cpc`, swap the sticky bar's phone number and Zalo link to an **ads-only number and ads-only Zalo account**. Every call or message reaching those = ad-driven. Staff log the outcome in the CRM, and the hashed phone goes up via enhanced conversions for leads. Keep the Google Business Profile and organic pages on the main number. Local-SEO consistency belongs to another researcher, so this is only a caution.
- **Zalo specifically:** `zalo_click` is the right real-time proxy. Once the person messages, though, the conversation carries no click ID. The outcome loop therefore relies on staff recording the customer's phone (Zalo is phone-based) in the CRM and uploading it hashed with the qualified/won conversion. Vietnamese consent is needed before that upload (§5).
- **Plan check, `ads/README.md` call asset "Use Google's forwarding number so calls are tracked as conversions automatically":** **contradicted.** Vietnam is not an eligible country. Keep the call asset if it shows (asset availability is another researcher's scope), but measure calls through the methods above.
- **Plan check, §5 CPL definition "call >60s":** the definition is good, but in Vietnam it **cannot come from Google Ads**. It has to come from the PBX or phone logs plus the CRM, and the same applies to "a Zalo/Messenger thread with an address".

### Gaps
- Untested: whether a Vietnamese account with call reporting off can create a "Calls from ads" action, and what it then counts.
- No Vietnamese provider was confirmed to offer DNI with gclid capture or a Google Ads integration. Stringee/OMICall capabilities beyond their homepages were not verified, and current product pages or pricing should be checked directly.
- Not researched: Zalo Official Account APIs (webhooks, retrieving a follower's phone with consent) and whether `zalo.me` links support prefilled reference text.
- No published enhanced-conversions-for-leads match rates for Vietnam were found.

---

## 3. Offline conversion import: feeding "qualified lead / quote sent" and "job won (value)" back from the CRM

### Takeaway
Google now steers new adopters to **enhanced conversions for leads (ECL)**, which matches uploads by **gclid and/or hashed phone/email**, rather than classic gclid-only import. From **15 June 2026** API uploads go through the **Data Manager API**, and the legacy Google Ads API path is blocked for new users. A small business with a SQLite/Python CRM does not need the API: a nightly export to a **Google Sheet or CSV, pulled by a scheduled upload or Data Manager**, covers it. Upload windows are **90 days after the click for gclid and 63 days for user-provided data**. Value-based bidding needs **≥15 conversions a month at the chosen stage**, which HTP's job-won volume is unlikely to reach soon.

### Cited Findings
- "Starting June 15, 2026, offline conversions import and enhanced conversions for leads uploads will be migrated to the Data Manager API and blocked in the Google Ads API. Developer tokens that haven't sent a request between January 2026 through June 2026 will not be allowlisted for legacy access." — [Google Ads Help: About offline conversion imports](https://support.google.com/google-ads/answer/2998031?hl=en)
- "If you have not already adopted offline conversion import, we recommend starting with enhanced conversions for leads instead. Enhanced conversions for leads is an upgraded offline conversion import that is easier to set up and offers benefits like durable, more accurate reporting, engaged-view conversions, cross-device conversions." — [same page](https://support.google.com/google-ads/answer/2998031?hl=en)
- ECL "uses user-provided data, such as email addresses, to supplement imported offline conversion data." Hashed data is matched "to the same data collected on your website (for example, lead form) and to signed-in customers who engaged with your ad." **[VN: no country restriction found]** — [Google Ads Help: Set up enhanced conversions for leads](https://support.google.com/google-ads/answer/11021502?hl=en)
- ECL prerequisites: auto-tagging on, first-party data (email or phone) on the website lead form, compliance with the customer data policies, and acceptance of the Customer Data Terms. Google prefers email because it is "highly unique… and isn't prone to being reformatted in your CRM". For phone, the tag strips symbols and dashes, "but the number must contain a country code." Google recommends collecting both email and phone for match rate. — [Google Ads Help: Configure Google Tag Manager for enhanced conversions for leads](https://support.google.com/google-ads/answer/11347292?hl=en)
- **Time windows:** Google keeps the gclid for 90 days, and older clicks are rejected as too old. Conversions matched on user-provided data can be uploaded up to 63 days after the ad click. Wait 4–6 hours after creating a conversion action before uploading. Conversions within a day of the click may not register yet, so include an extra day in each import. Processing takes 24–48 hours. Adjustments or retractions are allowed for up to 55 days. — [Relevant Audience OCI guide](https://www.relevantaudience.com/google-ads-en/google-ads-offline-conversion-import-guide/) (practitioner, summarising Google docs)
- **Upload methods:**
  - **One-time file upload** (from a computer, Google Sheets, HTTPS or SFTP). Unhashed data is allowed in a manual upload, and Google hashes it before upload.
  - **Scheduled upload** from a Google Sheet or HTTPS/SFTP file. For ECL, scheduled files must already be SHA-256 hashed after normalisation.
  - **Google Ads Data Manager**, which Google calls the fastest way to set up ECL, with both gclid and user-provided data usable as match keys. Its Google Sheets, Cloud Storage, S3, HTTP and SFTP connectors re-import the past 90 days on every run. Its MySQL, PostgreSQL, BigQuery, Redshift and Snowflake connectors import the last 14 days per run.
  - **API or CRM connectors.**

  — [Relevant Audience OCI guide](https://www.relevantaudience.com/google-ads-en/google-ads-offline-conversion-import-guide/) (practitioner)
- **Bidding on imported data:** upload at least daily, or on a consistent schedule. Upload values for tCPA, tROAS or Maximize conversion value. Run daily uploads for one to two conversion cycles before including the action in "Conversions". Allow about six weeks of steady value data before adopting tROAS. Standard gclid import supports external (fractional) attribution, while ECL does not and must use a Google model such as data-driven. — [Relevant Audience OCI guide](https://www.relevantaudience.com/google-ads-en/google-ads-offline-conversion-import-guide/) (practitioner, summarising Google)
- Third-party uploaders send a stable event id mapped to Google's `transactionId` so repeated uploads are deduplicated — [Zernio docs](https://docs.zernio.com/platforms/google-ads/conversions) (search-snippet level)
- **Volume thresholds:**
  - Target ROAS on Search: "At least 15 conversions in the past 30 days at the conversion tracking level" — [Google Ads Help: About Target ROAS bidding](https://support.google.com/google-ads/answer/6268637?hl=en)
  - Value-based bidding generally: choose a stage with "at least 15 monthly conversions", and allow a ramp-up of "at least 2 weeks or 3 conversion cycles before evaluating performance" — [Value-based Bidding Best Practices](https://support.google.com/google-ads/answer/14792795?hl=en)
  - **Unverified:** a PPC news site says June 2026 guidance judges tROAS over at least 50 conversions with "meaningful, varied conversion values", against 30 for tCPA. This could not be confirmed on a Google page — [PPC Land](https://ppc.land/value-based-bidding/) (search-snippet level)
  - **Unverified:** a guide quotes Google as advising value uploads "for 4 weeks or 3 conversion cycles, whichever is longer, before activating value-based bidding" — [Elevarus](https://elevarus.com/value-based-bidding-lead-generation-2026/) (search-snippet level)

### Inferences
- **A pipeline HTP can actually run.** Add a nightly Python job to the CRM that writes rows to a Google Sheet (or an HTTPS CSV), then have **Data Manager** or a **scheduled upload** pull it. Use two conversion actions created as "offline" and matched by gclid and/or user data:
  1. **"Qualified lead – báo giá sent"**, fired when a quote row is created. It usually lands days after the click, well inside 63/90 days.
  2. **"Job won"**, fired when an order is marked won, with the value set to the order's gross profit (VND) and the order id used as the transaction id.
  - Each row carries the conversion name, conversion time with timezone (+07:00), value, currency VND, order or lead id, the **gclid when present**, and the **customer phone normalised to E.164 (+84…) and SHA-256 hashed**. Scheduled ECL files must be pre-hashed; normalisation is covered in §4.
  - Only upload phones of customers who consented to ad-measurement sharing (§5).
- **Why ECL rather than gclid-only for HTP:** the brief says most customers phone or use Zalo, and those leads never carry a gclid. Matching by hashed phone against signed-in Google users who engaged with an ad is the only documented way they can count at all. Web-form leads should send both the gclid and the hashed phone.
- **Plan check, §2.7 gclid capture:** *supports* offline import. Three gaps:
  - (a) `lib/attribution.ts` keeps tags for **30 days**, while Google accepts gclid uploads for **90**. Leads arriving on days 31–90 lose their click id.
  - (b) **"First touch wins"** suits internal source reporting, but for uploads the CRM should also keep the **most recent ad click id**. A first-touch gclid older than 90 days is rejected.
  - (c) iOS traffic can carry `gbraid`/`wbraid` instead of `gclid`. Their support in uploads was **not verified** this session (see Gaps).
- **When imported data should drive bidding:** "Qualified lead" can become the primary goal once it holds at least 15 a month with a short delay, per Google's single-stage rule. "Job won with value" should stay secondary until it reaches at least 15 a month. With about 30 conversions in total, that may never happen, so value-based bidding on jobs is a later-stage option, not a launch setting.
- Upload junk leads as "qualified = no" by **not** uploading them, and retract mistaken uploads within 55 days. This keeps the bidding signal clean.

### Gaps
- `gbraid`/`wbraid` handling in Data Manager or Sheets uploads was not verified.
- Untested: whether ECL matches calls placed straight from the call asset (no site visit, no on-site tag capture), using only "signed-in customers who engaged with your ad". The unified 2026 setting suggests upload-only data is accepted, but no Google statement on match quality for that case was found.
- Data Manager's own help page was not read directly; connector details come from a practitioner guide.
- The default conversion window for offline actions, and the settings for the 2026 unified enhanced conversions, were not re-verified.

---

## 4. Enhanced conversions (web and leads), phone hashing (+84 E.164), consent mode outside the EEA

### Takeaway
Enhanced conversions add hashed first-party data (phone or email) to tag and offline conversions. In 2026, web and leads become a single switch that accepts data from tags, Data Manager and the API. Phones must be in **E.164 format, for example `+84945042345`**, before SHA-256 hashing; a leading-zero local format will not match. **Google requires consent mode / the EU consent policy only for EEA, UK and Swiss users, so not for Vietnam.** It becomes *useful* in Vietnam because Vietnamese law arguably requires opt-in consent for tracking-based ad targeting (§5). Consent mode is how the tags honour a banner while keeping modelled conversions.

### Cited Findings
- Enhanced conversions "supplements your existing conversion by sending hashed first party conversion data (from your website tags or your imported offline events)". **[VN: no country restriction found]** — [Google Ads Help: About enhanced conversions](https://support.google.com/google-ads/answer/9888656?hl=en)
- The unified setting: April 2026 simultaneous acceptance from tags, Data Manager and API; June 2026 one on/off switch, with no more method selection — [Updates to your enhanced conversions settings](https://support.google.com/google-ads/answer/16884284?hl=en)
- Upload format: one to five `UserIdentifier`s per conversion. `hashed_email` is trimmed, lowercased, with dots and +suffixes removed for gmail.com/googlemail.com, then SHA-256 hex. `hashed_phone_number` is "E.164 format, SHA-256 hex". — [Google Ads API: Upload identifiers](https://developers.google.com/google-ads/api/docs/conversions/upload-identifiers)
- In the tag, Google strips symbols and dashes from phone numbers, "but the number must contain a country code" — [Configure GTM for ECL](https://support.google.com/google-ads/answer/11347292?hl=en)
- Google's customer data policies require advertisers to:
  - "disclose to customers that you share their information with third-parties to perform ad measurement services on your behalf"
  - "Obtain customer consent for such third-party sharing and use where legally required"
  - comply with all applicable data-protection laws

  Uploaded data "will be subject to Google Ads Data Processing Terms". Conversions in sensitive categories cannot be used in enhanced conversions. — [Google Ads Policies: Customer data policies](https://support.google.com/adspolicy/answer/7475709?hl=en)
- Google's EU User Consent Policy duties apply to "end users in the European Economic Area, the UK and Switzerland." — [Google EU user consent policy](https://www.google.com/about/company/user-consent-policy/)
- **How consent mode works:**
  - It "doesn't provide a consent banner"; it passes the banner's choices to the tags.
  - In advanced mode the tags default to a consented state "unless a specific choice has been made", with regional differences for the EEA, Switzerland and the UK.
  - While consent is denied, the tags send "cookieless pings", and advanced mode gives "an advertiser-specific model".
  - `ad_storage` can default to "denied".

  **[VN: available as a feature; not required by Google]** — [Google Ads Help: About consent mode](https://support.google.com/google-ads/answer/10000067?hl=en)

### Inferences
- **Normalising Vietnamese phones:** `0945 042 345` → strip spaces, dots and dashes → drop the trunk `0` → prefix `+84` → `+84945042345` → SHA-256 lowercase hex. The tag hashes for you, but HTP's form collects local format (`09…`), so the site must convert to `+84…` *before* passing `user_data`, or nothing will match. Apply the same function in the CRM export so web and offline hashes agree. Collect email optionally, since Google calls it the stronger key. This conversion procedure is derived from Google's E.164 requirement and is not a Google-published Vietnam example.
- **Where to switch it on:** add enhanced conversions to the native `form_submit` conversion (phone, email if present) and to the CRM uploads (§3), with the Customer Data Terms accepted. Gate both on the consent described in §5.
- **Consent mode in Vietnam:** not mandated by Google. If HTP adds the opt-in banner that PDPL Art. 28(8) and Decree 330's fines point towards (§5), use **advanced** consent mode with defaults set to denied. Modelled conversions then partly recover what the banner hides. The v2 signals `ad_user_data` and `ad_personalization` exist but their behaviour was not re-verified this session. A banner that defaults to "accepted" would itself be a fineable "default consent mechanism" under Decree 330 (§5).

### Gaps
- No Google statement was found on consent-mode modelling quality or thresholds for small accounts outside the EEA.
- Consent-mode v2 parameter details were not re-read this session.

---

## 5. Vietnam's PDPL (Law 91/2025/QH15), Decree 356/2025 (replacing Decree 13/2023) and Decree 330/2026: what applies to HTP

### Takeaway
The PDPL has been in force since **1 January 2026**. **Decree 356/2025/NĐ-CP** implements it and **replaced Decree 13/2023**, and **Decree 330/2026/NĐ-CP** (effective **19 August 2026**) sets the fines.

**What HTP must do:**
- Get **purpose-specific, verifiable, opt-in consent** before collecting or using customer phones. Silence and pre-ticked boxes are not consent, and fines run VND 30–80M per act.
- Get **explicit consent before tracking-based ad targeting** such as remarketing (PDPL Art. 28(8)).
- Tell people what is collected, why, by whom, and what their rights are.

**Where it gets complicated:**
- Uploading hashed phones to Google is almost certainly both *processing* and a **cross-border transfer** ("using platforms outside Vietnam to process personal data collected in Vietnam"). The same is true of the Vercel-hosted form and GA4.
- Household businesses and micro-enterprises are exempt from the DPIA, from updating assessments, and from appointing a DPO (Arts. 21, 22, 33(2)). The exemption list **does not name Art. 20(2), the cross-border transfer impact assessment (TIA)**.
- Decree 356 classes **"data tracking behaviour… on online services" as sensitive**, which could strip the exemption altogether.

Both points need **[lawyer check]**.

### Cited Findings
**Status and timeline**
- PDPL Art. 38(1): "Luật này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2026" (in force from 1 January 2026); passed 26/06/2025 — [PDPL Điều 38](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-38). **Conflict:** [Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnam-law-on-personal-data-protection-latest-developments-and-insights.html/) states the law "will take effect on July 1, 2026", which contradicts the statute text. Treat it as an error.
- Decree 356/2025/NĐ-CP was issued 31 Dec 2025 and took effect 1 Jan 2026, replacing Decree 13/2023 — [Tilleke & Gibbins, 27 Aug 2025 (updated)](https://tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look); [LuatVietnam: full text of Decree 356](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html). **Sources discussing Decree 13 obligations are outdated from 2026.**
- Transition: processing that already had consent under Decree 13 before 1 Jan 2026 may continue without re-consent — [PDPL Điều 39](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-39)
- Later instruments:
  - **Decree 392/2026/NĐ-CP** amended Decree 356 Art. 17 (inserting clause 2a), Art. 18(4)–(6) and Art. 19(4). The amended Art. 18(4) says the TIA dossier "phải luôn có sẵn để phục vụ hoạt động kiểm tra" (must always be available for inspection).
  - **Resolution 22/2026/NQ-CP** routes TIA notifications to the Ministry of Public Security, which forwards them to the **provincial police** by area, scale and field.

  — [LuatVietnam Decree 356 annotations](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- **Decree 363/2026/NĐ-CP** (19 Sep 2026) sets penalties in the separate "data" field and expressly does not cover violations under the cybersecurity/PDP sanctions decree — [Cần Thơ legal-education portal](https://pbgdpl.cantho.gov.vn/quy-dinh-xu-phat-vi-pham-hanh-chinh-trong-linh-vuc-du-lieu)

**What counts as personal and sensitive data**
- Basic personal data includes the name, contact address, "Số điện thoại" (phone number), "Thông tin về tài khoản số" (digital account info), and other information that helps identify a person — [Decree 356 Art. 3](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- Sensitive personal data includes "(h) Vị trí của cá nhân được xác định qua dịch vụ định vị" (location from positioning services) and **"(l) Dữ liệu theo dõi hành vi, hoạt động sử dụng dịch vụ viễn thông, mạng xã hội, dịch vụ truyền thông trực tuyến và các dịch vụ khác trên không gian mạng"** (data tracking behaviour and activity on telecom, social-network, online-communication and other online services) — [Decree 356 Art. 4(1)](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)

**Consent: wording and form**
- PDPL Art. 9:
  - Consent is valid only if voluntary and informed of (a) the data type and purpose, (b) the controller, and (c) the data subject's rights and obligations.
  - It must be expressed "bằng phương thức rõ ràng, cụ thể, có thể in, sao chép bằng văn bản, bao gồm cả dưới dạng điện tử hoặc định dạng kiểm chứng được" (clear, specific, printable/copyable, including electronic or verifiable form).
  - It must be given **per purpose**, with no bundled conditions, and stays valid until changed.
  - "**Sự im lặng hoặc không phản hồi không được coi là sự đồng ý**" (silence or non-response is not consent).

  — [PDPL Điều 9](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-9)
- Decree 356 Art. 6:
  - Consent methods must be **verifiable** as to who consented, when and to what. Accepted methods include writing, a recorded call, SMS consent syntax, and email or website/app consent mechanisms.
  - The controller **must store consent** and bears the burden of proof.
  - It "không được thiết lập phương thức mặc định đồng ý" (must not set default-consent mechanisms) or create unclear or misleading choices.
  - When sensitive data is involved, the data subject must be told it is sensitive.

  — [Decree 356 Art. 6](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- The PDPL adds consent exemptions, including processing needed to fulfil contractual obligations of the data subject *and* the service provider. Consent-exempt processing still requires a monitoring mechanism. — [Tilleke & Gibbins](https://tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look). **Partial conflict:** [Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnam-law-on-personal-data-protection-latest-developments-and-insights.html/) describes the exemptions as limited mainly to national security, public health, legal obligations or state interest.
- Data-subject requests (withdraw, restrict, object): respond within **2 working days** and execute within **15 days**, or 20 days when processors or third parties are involved — [Luật Việt An summary of Decree 356](https://luatvietan.vn/diem-moi-cua-nghi-dinh-356-2025-so-voi-nghi-dinh-13-2023-ve-huong-dan-bao-ve-du-lieu-ca-nhan.html); [Decree 356 text](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)

**Advertising-specific rule (PDPL Art. 28)**
- Art. 28(3): processing customers' data for advertising-service business needs consent, with the customer knowing the content, method, form and frequency, plus an opt-out. Art. 28(5): the right to stop receiving advertising.
- **Art. 28(8)**: anyone who "sử dụng dữ liệu cá nhân để quảng cáo theo hành vi hoặc có mục tiêu cụ thể hoặc cá nhân hóa quảng cáo" (uses personal data for behavioural, targeted or personalised ads):
  - "(a) Chỉ được thu thập dữ liệu cá nhân thông qua việc theo dõi trang thông tin điện tử… ứng dụng khi có sự đồng ý của chủ thể dữ liệu cá nhân" (may collect data by tracking websites or apps **only with consent**)
  - "(b)" must let people refuse sharing, set retention periods, and delete data that is no longer needed.

  — [PDPL Điều 28](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-28)

**Cross-border transfer and impact assessments**
- PDPL Art. 20(1): cross-border transfer covers (a) moving data stored in Vietnam to storage abroad, (b) Vietnamese entities transferring data to foreign organisations, and **(c) "sử dụng nền tảng ở ngoài lãnh thổ… để xử lý dữ liệu cá nhân được thu thập tại Việt Nam"** (using platforms outside Vietnam to process data collected in Vietnam).
- Art. 20(2): the transferor must prepare a **cross-border transfer impact assessment (TIA) dossier** and send the original to the PDP agency **within 60 days of the first transfer**. It is done once and updated under Art. 22.
- Art. 20(6) exemptions: state agencies; organisations storing *their employees'* data on cloud services; data subjects transferring their own data; and other cases set by the Government.

  — [PDPL Điều 20](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-20)
- Decree 356 Art. 17(1) restates the cases, including transfer "trên dịch vụ điện toán đám mây của nhà cung cấp dịch vụ ở nước ngoài" (onto a foreign provider's cloud). Art. 17(3) adds exemptions: press/media; transfers already made public by law; emergencies protecting life, health or property; cross-border HR management; and data supplied for cross-border transport, logistics, money transfer, payment, hotels, visas or scholarships. **No exemption covers ad measurement or analytics.** — [Decree 356 Art. 17](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- The TIA dossier contains a report (Form 09), a copy of the contract or document binding transferor and recipient, and the transferor's policies and procedures — [Decree 356 Art. 18](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html); notification uses Forms 01a/01b to the Ministry of Public Security — [Luật Việt An](https://luatvietan.vn/diem-moi-cua-nghi-dinh-356-2025-so-voi-nghi-dinh-13-2023-ve-huong-dan-bao-ve-du-lieu-ca-nhan.html)
- Transfers under Decree 356 Art. 7 need a written agreement with the recipient covering purpose, data types, processing period and deletion, and legal basis. Art. 12 requires encryption at rest and in transit, plus strict access control, for personal data on cloud services. — [Decree 356 Arts. 7, 12](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- PDPL Art. 21: a processing-impact assessment (DPIA) within 60 days of first processing. Art. 22: DPIA and TIA dossiers updated every 6 months when there are changes. Art. 33(2): organisations must appoint qualified data-protection staff or hire a DPO service. — [Điều 21](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-21); [Điều 22](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-22); [Điều 33](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-33)

**Small-business and household-business relief**
- PDPL Art. 38(2): **small enterprises and startups** may choose whether to apply **Arts. 21, 22 and 33(2)** for five years from 1 Jan 2026. Art. 38(3): **household businesses (hộ kinh doanh) and micro-enterprises** "không phải thực hiện" (are not required to apply) Arts. 21, 22 and 33(2). Neither relief applies to entities that sell data-processing services, **directly process sensitive personal data**, or process data of a large number of people. — [PDPL Điều 38](https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-38)
- Decree 356 Art. 41 sets "large number" at the point when the cumulative total reaches **100,000 data subjects** — [Decree 356 Art. 41](https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html)
- Law-firm summaries describe the relief as covering "DPIA" and "DPO" requirements and never mention the Art. 20(2) TIA explicitly — [Tilleke & Gibbins](https://tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look); [Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnam-law-on-personal-data-protection-latest-developments-and-insights.html/)

**Penalties**
- PDPL framework: up to **5% of prior-year revenue** for cross-border transfer violations (or VND 3 billion if that is higher or there is no revenue); up to **10× the proceeds** of illegal data trading; up to **VND 3 billion** for other violations — [Tilleke & Gibbins](https://tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look)
- **Decree 330/2026/NĐ-CP** (cybersecurity and PDP sanctions) was issued **19/8/2026** and is effective the same day — [VOV](https://vov.vn/chinh-tri/tu-1982026-tu-y-thu-thap-xu-ly-du-lieu-ca-nhan-bi-phat-toi-70-trieu-dong-post1326424.vov). It applies extraterritorially, Tilleke reads its immediate effect as a signal of active enforcement, and the Ministry of Public Security is the authority — [Tilleke: Decree 330](https://www.tilleke.com/insights/vietnam-issues-cybersecurity-and-personal-data-protection-sanctions-decree/)
- Decree 330 maximums: consent violations up to **VND 70M**; DPIA violations up to **VND 100M**; TIA violations up to **5% of revenue or VND 3B**; breach-notification violations up to **VND 80M** — [Tilleke: Decree 330](https://www.tilleke.com/insights/vietnam-issues-cybersecurity-and-personal-data-protection-sanctions-decree/)
- Decree 330 detailed bands:
  - **VND 30–50M**: a default consent mechanism, unclear consent UI, no per-purpose consent, failing to tell people their data is sensitive, or collecting beyond scope or without consent. The last rises to **50–80M for sensitive data**.
  - **VND 50–70M**: treating silence as consent, or continuing after a stop request.
  - **VND 100–800M**: using technical means to collect data unlawfully.
  - **VND 20–30M**: failing to prepare, maintain, submit or update a DPIA on time.
  - **VND 30–50M**: TIA procedural violations.
  - **VND 40–60M**: missing the 72-hour breach notice.
  - **Up to VND 30M**: failures in appointing data-protection staff.
  - Compared with the March 2026 draft, DPIA/TIA fines were "significantly reduced" and the per-data-subject multiplier was removed. The figures are stated for organisations; individuals face different levels (the passage was truncated in retrieval).

  — [Conventus Law: Decree 330](https://conventuslaw.com/featured-content/vietnam-no-longer-a-draft-decree-330-officially-brings-personal-data-protection-into-the-enforcement-phase/); consistent with [LSVN](https://lsvn.vn/phat-den-70-trieu-dong-voi-cac-vi-pham-ve-xu-ly-du-lieu-ca-nhan-a178276.html) (30–50M for processing without consent; 50–70M for silence-as-consent)

### Inferences
- **Does uploading hashed phones to Google count?** Almost certainly it is processing, and a cross-border transfer under PDPL Art. 20(1)(b)/(c) and Decree 356 Art. 17(1). A hashed phone is pseudonymous but is matched to identifiable Google accounts, so it still "helps identify a specific person" (Decree 356 Art. 3(11)). No Vietnamese guidance treating hashing as anonymisation was found. The same logic catches **GA4/Ads tags, the Vercel-hosted form handler, and the Meta Pixel**, and the CRM too if its server is abroad. Zalo, a Vietnamese platform, is presumably not cross-border, but this was not verified.
- **Can HTP rely on the household/micro exemption?**
  - If HTP is a hộ kinh doanh or micro-enterprise, it clearly has **no DPIA (Art. 21), no assessment updates (Art. 22) and no DPO (Art. 33(2))** obligations, provided it stays under 100k data subjects and does not "directly process sensitive data".
  - **Two open questions [lawyer check]:**
    - (1) The **Art. 20(2) TIA** is not on the exemption list. Read literally, a household business that uses foreign platforms still owes a TIA dossier within 60 days. Practitioner summaries skip the point, and odd as it is, the exemption covers *updating* the TIA (Art. 22) but not *preparing* it.
    - (2) If deploying GA4/Ads tags counts as "directly processing" **Art. 4(1)(l) behaviour-tracking data**, HTP would lose the exemption *and* owe sensitive-data notices.
  - A conservative stance meanwhile:
    - prepare a short TIA dossier (Form 09, with Google's Ads Data Processing Terms and Vercel's terms as the "binding document") and keep it on file, which matches the amended Art. 18(4) "always available for inspection" wording;
    - minimise what is sent (hashed phone only, no addresses);
    - hold off remarketing and Customer Match until advised.
- **Consent design the evidence supports** (draft wording for a lawyer to review):
  - **Contact for quote/service:** possibly consent-exempt as contract performance (Tilleke), but asking anyway is cheap.
  - **Sharing a hashed phone with Google for ad measurement:** a *separate*, **unticked**, optional checkbox, for example: "☐ Tôi đồng ý để Hưng Thành Phát chia sẻ số điện thoại của tôi (đã mã hóa một chiều) với Google để đo lường hiệu quả quảng cáo. Dữ liệu có thể được xử lý ở ngoài Việt Nam. Tôi có thể rút lại bất cứ lúc nào qua Zalo/điện thoại 0945 042 345." ("I agree that Hưng Thành Phát may share my phone number, one-way hashed, with Google to measure ad performance. The data may be processed outside Vietnam. I can withdraw at any time via Zalo or phone on 0945 042 345.")
  - **Log** the timestamp, form version, wording and lead id in the CRM to meet the Art. 6 verifiability and storage duties.
  - **Phone and Zalo leads:** consent can be captured as a Zalo message reply (printable/copyable) or on a recorded call (both listed in Decree 356 Art. 6). Without it, do not upload that customer's phone, and rely on the gclid alone where one exists.
- **Cookie/tag consent:** remarketing lists from the AW tag (the plan's §2.8 says "Conversions + remarketing lists") and the Meta Pixel fall under **PDPL Art. 28(8)(a)**, so tracking-based targeting needs consent. Under Decree 330, a banner that pre-accepts or treats browsing as consent is itself fineable (VND 30–50M). Pure conversion measurement is legally greyer. An opt-in banner with Google consent mode (advanced) is the conservative choice and costs some measured volume.
- **Privacy policy contents,** derived from Art. 9(2), Art. 28(8)(b), Decree 356 Arts. 5–6, and Google's disclosure requirement:
  - controller identity and contacts;
  - data types (name, phone, address, Zalo identity, photos and quote/order details, web identifiers such as cookies, utm, gclid and IP);
  - each purpose and its legal basis;
  - recipients by name (Google LLC Ads/Analytics, Vercel, Zalo/VNG, Meta if the pixel stays) and the cross-border processing statement;
  - retention periods per data type;
  - data-subject rights and how to exercise them (2 working days to respond, 15 days to act);
  - security measures;
  - the policy version and date.
- **Plan check:** the plan's §2.7/§2.8 contains no consent or privacy step. Given Decree 330 has been enforced since 19 Aug 2026, consent capture belongs *before* the AW- ID and enhanced conversions go live, not after.

### Gaps
- HTP's legal form (hộ kinh doanh or company) and size class were not confirmed. The micro/small definitions under the SME support law (Decree 80/2021) were not re-verified this session.
- The content of **clause 2a of Decree 356 Art. 17**, inserted by **Decree 392/2026**, could not be retrieved, and Decree 392's purpose was not confirmed by search. It may change cross-border duties. **[lawyer check]**
- No official guidance or enforcement case was found on whether SME use of GA4, Google Ads or hashed uploads triggers a TIA, or whether running tags means "directly processing" Art. 4(1)(l) sensitive data.
- Not confirmed: whether a hộ kinh doanh is fined at organisational or individual rates under Decree 330, or the exact individual/organisation ratio.
- No circulars under the PDPL were found. EY and PwC PDFs on Decrees 356 and 330 were located but not read: [EY Decree 356](https://www.ey.com/content/dam/ey-unified-site/ey-com/vi-vn/technical/tax/documents/ey-vietnam-legal-alert-march-2026-decree-no356-2025-nd-cp-providing-detailed-guidance-for-implementation-of-personal-data-protection-law-viet.pdf), [GV Lawyers Decree 330](https://gvlawyers.com.vn/wp-content/uploads/2026/08/VN_Legal-alert_-PDP-under-Decree-No.-330.2026-1.pdf).

---

## 6. Attribution in 2026 and judging results at ~30 conversions; which weekly metrics matter

### Takeaway
Data-driven attribution is the default and works at any volume, but Google says it performs best at **200 conversions and 2,000 interactions in 30 days**, far above HTP's scale. With about 30 conversions, every CPL figure carries roughly **±35% statistical noise**, so the plan's 7-day CPL kill and scale rules will mostly be reacting to chance. Judge on cumulative 30-day numbers, use CRM-backed **cost per qualified lead and cost per job** as the real scoreboard, and check **impression share and search terms** weekly as the leading indicators.

### Cited Findings
- "Data-driven attribution is the default attribution model for most conversion actions." "All conversion actions are eligible for data-driven attribution (DDA), regardless of conversion or interaction volume," but Google recommends "at least 200 conversions and 2,000 ad interactions in supported networks within a 30-day period". **[VN: available]** — [Google Ads Help: About data-driven attribution](https://support.google.com/google-ads/answer/6394265?hl=en)
- Credit for GA4-imported conversions follows GA4's channel-eligibility setting (Google Paid Channels by default for new links since June 2023) — [Create Google Ads conversions based on GA4 key events](https://support.google.com/google-ads/answer/10632359?hl=en)
- After a bidding change, allow "a ramp-up period of at least 2 weeks or 3 conversion cycles before evaluating performance" — [Value-based Bidding Best Practices](https://support.google.com/google-ads/answer/14792795?hl=en)
- Google Ads (data-driven) and GA4 reports (often last-click) will not match, by design — [Delante](https://delante.co/differences-in-conversion-counts-google-ads-vs-analytics/)
- Lead-gen goals such as "qualified lead" trigger lead-gen invalid-traffic protections — [Best practices for generating high-quality leads](https://support.google.com/google-ads/answer/13489421?hl=en)

### Inferences
- **Statistics at HTP's volumes** (Poisson 95% intervals, computed here):
  - 30 conversions → true rate ~20–43 (CPL uncertain by about ±35%).
  - 10 conversions → ~4.8–18.4 (CPL could be off by about 2×).
  - Two campaigns at about 15 conversions each cannot be told apart unless their CPLs differ by roughly 2× or more.
  - **Plan check, §5 "CPL > 2× target for 7 days → pause":** too noisy when 7 days may hold 2–5 conversions. Prefer **"spend ≥ 3× target CPL with zero real leads"**, or 30-day cumulative CPL.
  - **"Zero conversions after 100 clicks → tracking is broken":** *reasonable.* At an assumed 5% conversion rate, P(0 in 100) ≈ 0.6%; at 3%, ≈ 4.8%; at 2%, ≈ 13%. It is a valid alarm if the expected rate is at least 3%.
- **Plan check, §5 worked example:** the placeholders (900k repair ticket, 50% margin, 40% close, 180k breakeven CPL) are superseded by the CRM figures in the brief (16.8M average order, 20.6% retail margin → 3.46M gross profit per job). Breakeven CPL = 3.46M × close rate, for example ~692k VND at 20%. Recompute per service line, because repairs differ from installs.
- **Conversion windows:** the window for an imported "Job won" action must cover the click-to-job lag, so set it near the 90-day maximum for that action. Lead-tap actions can stay at the default window. The default and range were not re-verified this session.
- **Attribution setting:** keep data-driven, the default. At low volume it behaves close to last-click anyway. Do not attempt external or fractional attribution, which ECL does not support (§3).
- **Weekly scoreboard for HTP:**
  - Spend.
  - **CPL by type**: form, call tap, Zalo tap, plus real calls from the ads-only number (§2).
  - **Cost per qualified lead** (báo giá sent, from the CRM).
  - **Cost per job won** (CAC) and **gross profit per job**, giving gross-profit return on spend.
  - **Search impression share** with budget-lost and rank-lost share. This is a volume-independent leading indicator, though the metric definitions were not re-verified here.
  - Search-terms review (the plan's ads→SEO loop).
  - **Rolling 30-day cumulative numbers**, not single weeks. The Google Ads "Conversions" column will understate phone and Zalo jobs, so the CRM's `source` / `source_detail` numbers should be the truth set for CAC.

### Gaps
- Google's default conversion window and the configurable range were not re-verified; the 30-day default and 1–90-day range are prior knowledge.
- Impression-share metric definitions and any 2026 changes were not checked. Bidding-strategy thresholds beyond those quoted belong to the bidding/optimisation researchers.
- HTP's real conversion rates and close rates are unknown, so the statistical thresholds above use assumed rates.

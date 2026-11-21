# Vietnam account, billing, policy and legal practicalities for HTP's Google Ads (as of 2026-11-07)

Scope: opening and paying for a Vietnamese Google Ads account, tax and invoices, advertiser verification and suspension risk, Vietnamese advertising law and Google claim policies applied to HTP's actual ad copy, click fraud, real CPC and competitor ad activity, and own versus agency or rented accounts. This is informational, not legal or tax advice. Points marked "lawyer check" or "accountant check" need a professional before money or claims go live.

Plan files checked: `htp/paid-acquisition-plan.md` (§2.6, §3, §7, §9), `htp/ads/README.md`, `htp/ads/google-ads-rsa.csv` (12 RSAs, scanned by script on 2026-11-07).

---

## 1. Opening an account in Vietnam in 2026: currency, time zone, payments, billing entity, VAT and invoices

### Takeaway
Since 1 April 2025, Vietnamese advertisers are billed by **Công ty TNHH Google Việt Nam**, a local company. It issues VND invoices with Vietnamese VAT on top of ad spend: 10% as announced, and possibly 8% from 1 July 2025 to 31 December 2026 under Decree 174/2025. A company can therefore get a deductible VAT invoice, as long as its tax code, legal name and address in the billing profile exactly match its tax registration. The plan's "VND + Asia/Ho_Chi_Minh, can't change later" rule is correct. The plan says nothing about VAT, the tax-status/billing-profile choice, or invoice data, and these must be set correctly on day one.

### Cited Findings
- **Billing entity changed to Google Vietnam from 1 April 2025.** Google emailed Vietnamese customers that from 1-4-2025 "Công ty TNHH Google Việt Nam sẽ xuất hóa đơn thanh toán cho các đối tác khách hàng bằng tiền Việt Nam đồng và đi kèm thuế VAT 10%". Google Asia Pacific Pte. Ltd. (Singapore) transfers its contractual rights and obligations with Vietnamese advertising customers to the Vietnamese entity — [Tuổi Trẻ, 6 Dec 2024](https://tuoitre.vn/van-phong-google-viet-nam-hoat-dong-tu-nam-toi-20241206144146855.htm). Customers were also to receive updated terms of service from 1/1/2025 onward — [Doanh nghiệp Hội nhập, 6 Dec 2024](https://doanhnghiephoinhap.vn/google-xac-nhan-mo-cong-ty-tai-viet-nam-hoat-dong-chinh-thuc-tu-thang-42025-89592.html).
- Google Vietnam Company Limited was established on 31/05/2023 with HQ in HCMC (District 1) and began official operations on 01/04/2025. This source dates the contract transfer to **01/03/2025**, which conflicts with Tuổi Trẻ's 1/4/2025. It says customers must update the **tax code (MST), name and address to match their tax-authority registration** in Google Ads for a valid invoice — [Gonnapass](https://gonnapass.com/hoa-don-google-tai-viet-nam/).
- **Input-VAT deduction conditions (companies).** These are an accountant's reading, not official text:
  - the ad service serves VAT-able business;
  - a VAT invoice issued by **Công ty TNHH Google Việt Nam** carries the buyer's correct name, address and MST ("Hóa đơn trả trước hoặc hóa đơn từ Google Asia Pacific không đủ điều kiện khấu trừ");
  - payment is non-cash (bank transfer or card statement);
  - the buyer declares VAT by the credit method.

  Worked example: 100,000,000đ spend + 10% = 110,000,000đ, with 10,000,000đ deductible. The ad spend net of VAT is deductible for CIT. If the business pays with a personal or international card, it should keep the bank statement plus an internal financial rule or decision authorising that person to pay company costs — [Kế toán Thuận Thiên](https://ketoanthuanthien.vn/hoi-dap/hoa-don-google-ads-co-duoc-khau-tru-thue-gtgt-khong/).
- **8% vs 10% conflict.** The same accountant claims "Từ ngày 01/07/2025, mức thuế GTGT đối với dịch vụ quảng cáo được giảm xuống 8% (thay vì 10%) cho doanh nghiệp áp dụng phương pháp khấu trừ, theo Nghị định 174/2025/NĐ-CP" — [Kế toán Thuận Thiên](https://ketoanthuanthien.vn/hoi-dap/hoa-don-google-ads-co-duoc-khau-tru-thue-gtgt-khong/). The 8% reduction window under Decree 174/2025 is cited as 01/07/2025–31/12/2026 and applies only to goods and services not on the decree's exclusion lists — [VATupdate on Decree 174/2025](https://www.vatupdate.com/2025/10/15/basis-for-applying-8-or-10-vat-rates-according-to-decree-174-2025-nd-cp); [Kế toán Thuận Thiên Q&A on 8% vs 10% for ad services](https://ketoanthuanthien.vn/hoi-dap/dich-vu-cung-cap-dich-vu-chay-quang-cao-facebook-google-cho-khach-hang-se-xuat-hoa-don-gtgt-8-hay-10-tu-01-07-2025/). Google's own announcement said 10% ([Tuổi Trẻ](https://tuoitre.vn/van-phong-google-viet-nam-hoat-dong-tu-nam-toi-20241206144146855.htm)), but it predates the reduction. I found no source showing the rate actually printed on a Google Vietnam invoice after July 2025.
- **How Google's invoices behave** ([Google Ads Help: invoices, statements, receipts](https://support.google.com/google-ads/answer/1723045)):
  - Local tax invoices are generated monthly, at the latest by the 5th business day of the following month.
  - Once issued they cannot be changed, even if billing info was wrong. Since January 2022, cosmetic changes (name, address) can be regenerated, but "Other information, such as VAT ID, cannot be changed retrospectively on the invoice."
  - There is no separate local invoice per campaign.
  - For postpay/prepay, Google doesn't mail or email invoices; you download them from Billing → Documents, and payment receipts can be printed from Transactions.
- **Older foreign-contractor-tax (FCT) regime, flagged as pre-2024 and likely superseded for Google Ads.** When a Vietnamese company bought ads from foreign platforms not headquartered in Vietnam, it had to declare and pay FCT on the vendor's behalf (5% VAT + 5% CIT) and could deduct the VAT paid on the vendor's behalf as input VAT — [VCCI](https://en.vcci.com.vn/using-advertising-services-of-facebook-and-google-how-to-calculate-the-tax).
- **Currency is permanent.** Google: the currency "is permanently set when you set up your account… cannot be updated because it is used to determine how you are billed" — [Google Ads Help: language, time zone, currency settings](https://support.google.com/google-ads/answer/9842104).
- **Time zone is effectively permanent.** "Time zone changes are no longer supported in standard serving accounts. If you need to manage your ads in a different time zone, you must create a new account." Only manager accounts can be reset once, eastward only — [Google Ads Help: time zone setting](https://support.google.com/google-ads/answer/17006726).
- **Payment set-up basics.** Billing information must be provided before creating a Google Ads account. Adding a card can trigger a temporary pre-authorisation hold that drops within a week — [Google Ads Help: add a payment method](https://support.google.com/google-ads/answer/2375375).
- **MoMo e-wallet works for Google Ads in Vietnam.** The flow is Billing → Summary → "Nạp tiền" → choose MoMo, with a **minimum top-up of 160.000đ**; you link MoMo to the Google account. "Ở những lần thanh toán sau, Google sẽ tự động trừ tiền vào MoMo mà bạn đã liên kết." MoMo gift cards for Google ads apply automatically — [MoMo FAQ](https://www.momo.vn/hoi-dap/lam-sao-de-toi-su-dung-momo-de-nap-tien-dich-vu-quang-cao-google-ads). MoMo charges users no fee for Facebook/Google/TikTok ad top-ups — [MoMo FAQ: fees](https://www.momo.vn/hoi-dap/thanh-toan-quang-cao-bang-momo-co-ton-phi-khong). MoMo has also run Google Ads promo codes, e.g. "GGA30", 30.000đ off a first payment from 400.000đ (date not shown) — [MoMo promo](https://www.momo.vn/tin-tuc/khuyen-mai/google-ads-nhap-ma-gga30-nhan-the-qua-giam-30000d-4356).
- A Vietnamese agency guide (dated **29/10/2023**, possibly outdated) lists the payment-profile fields: profile name, payer name, address, **mã số thuế**, phone, email, payment method. It lists the methods as credit card, debit card, Google Ads gift card and bank transfer, and says the profile is then verified by email/SMS code — [Adsplus via 24HMoney](https://24hmoney.vn/news/tao-ho-so-thanh-toan-google-ads-huong-dan-chi-tiet-c53a2054679.html).
- **Household business (hộ kinh doanh) tax from 2026.** Under Art. 10 of Resolution 198/2025/QH15, presumptive tax (thuế khoán) and the license fee (lệ phí môn bài) end on 01/01/2026, and households move to self-declaration. Revenue ≤500 million đ/year is exempt from VAT and PIT. Households with revenue above 500 million and up to 3 billion đ/year can pay PIT on profit (revenue minus costs) "nếu xác định được chi phí đầu vào". The Ministry of Finance is drafting a decree on declaration and e-invoices for household businesses — [einvoice.vn, 16/03/2026](https://einvoice.vn/tin-tuc/hkd-tinh-thue-khi-bo-thue-khoan).

### Inferences
- **What tax means in cash.** Budget the ad spend plus VAT. A 3–4M đ/month spend costs about **3.24–4.32M đ at 8%**, or **3.3–4.4M đ at 10%**. From 1 Jan 2027 the 10% rate applies unless the reduction is extended.
- **Company.** A company gets a deductible VAT invoice and a CIT-deductible cost, as long as the billing profile's legal name, address and MST match the business registration from the first month. A VAT ID cannot be fixed retroactively on an issued invoice, so a wrong first month is lost.
- **Hộ kinh doanh.** A household does not use the VAT credit method, so the VAT on Google's invoice is a sunk cost.
  - On the revenue-percentage method, ad spend isn't deductible at all.
  - If HTP's revenue is 500M–3bn đ and it elects the profit method, Google's invoice in the household's name and tax code becomes a cost document worth having. That makes correct invoice details relevant for a hộ too (accountant check).
- **FCT.** With Google Vietnam, a local entity, now the seller, the old foreign-contractor withholding (5% + 5%) should no longer apply to Google Ads bought directly. This is inference from the April 2025 change, so ask the accountant to confirm.
- **Card fees.** Paying a Vietnamese entity in VND should also avoid the foreign-transaction surcharges that applied when billing ran through Singapore. I didn't verify this — check with the bank.
- **MoMo vs card.** MoMo is the lowest-friction Vietnamese payment rail. Its 160.000đ minimum and auto-debit after linking make it workable for a 100K đ/day start. A card in the business owner's name is the more conventional route.
  - Whichever is used, the payer name should match the business or owner in the billing profile; see Q2 on suspicious-payment suspensions.
  - For a company that wants VAT deduction, pay from a company bank account or card, or keep the authorising internal rule the accountant mentions.
- **PLAN CHECK, supported.** `ads/README.md` step 1, "currency VND and timezone Asia/Ho_Chi_Minh — neither can be changed later without starting a new account", matches Google's current help on both points.
- **PLAN CHECK, missing.** Plan §2.6 lists only "Google Ads account, link GBP + GA4". Add:
  - (a) billing profile set up as the business, not as a person, with the exact registered name, address and tax code;
  - (b) the payment method and its owner;
  - (c) a monthly routine to download the invoice after the 5th business day for the accountant;
  - (d) the ad budget expressed before and after VAT.
- **PLAN CHECK, budget arithmetic.** Plan §3.2's daily budgets (C1 100K + C2 50K + C3 50K + C4 10K) sum to **210K đ/day ≈ 6.4M đ/month before VAT**. That does not match §7's "~4,2tr₫ Google … at full tilt" (≈138K đ/day) or the 3–4M đ starting budget. Week-2 "C1 only at 100K/day" is ≈3.0M đ/month before VAT, which does fit the starting budget.

### Gaps
- No official Google Vietnam document confirmed the VAT rate actually printed on Google Vietnam invoices after 1 July 2025 (8% vs 10%). Check the first invoice, Decree 174/2025 Appendices I–II, and an accountant.
- I couldn't verify whether a Google Vietnam invoice is a Vietnamese-standard e-invoice (hóa đơn điện tử under Decree 123/2020 as amended) or only a Google-format tax invoice. Ask the accountant whether the PDF from Billing → Documents is sufficient.
- I couldn't load Google's official "payment options for Vietnam" list, so it's unconfirmed whether bank transfer or manual payments are currently offered to new VND accounts. Only a 2023 agency guide and MoMo's FAQ were found. MoMo's FAQ asks whether it supports threshold (postpay) billing, but the answer wasn't retrieved.
- Which tax code a hộ kinh doanh should enter, given the 2025 move toward personal ID numbers as tax codes, and whether Google accepts it, was not verified (accountant check).
- Whether Google lets you change the billing profile's account type (individual vs business) after creation, for Vietnam, was not verified. Treat it as fixed and choose correctly at creation.
- Google welcome or promotional credit offers for new Vietnamese advertisers in 2026 were not researched.

---

## 2. Advertiser verification and the most common new-account suspensions (with prevention and appeals)

### Takeaway
Every advertiser will eventually be asked to verify. Once a deadline is set, missing it pauses the account, review takes up to 5 business days, and the verified name is shown publicly in ad disclosures and the Ads Transparency Center. New Vietnamese accounts mostly die from billing problems (suspicious payment, unpaid balance, chargebacks, promo abuse) and from "circumventing systems", including multiple-account and agency linkages. The prevention is boring: one account, one real business identity, matching documents, a payment method in the same name, and no chargebacks.

### Cited Findings
- **What verification is.** Google notifies advertisers by in-account notification or email with a deadline. When an account is selected, "some of your ads may be restricted". After verification, "some of your info will appear in ad disclosures and the Ads Transparency Center" — [Google: Advertiser verification](https://support.google.com/adspolicy/answer/9703665).
- **Why accounts are selected.** Reasons include Google's transparency efforts, under which "all advertisers will eventually complete advertiser verification"; ad content or behaviour labelled potentially suspicious; certain industries; ads on brand-related queries; using often-misused features; and suspended accounts that must verify to appeal — [Google: Advertiser verification](https://support.google.com/adspolicy/answer/9703665).
- **When Google pauses until verification.** This happens when it suspects violations including **Misleading representation** and **Unreliable claims**, suspects you are circumventing verification, or can't verify your information or behaviour — [Google: Advertiser verification](https://support.google.com/adspolicy/answer/9703665).
- **False information and age.** "Submitting false info will be a violation of the Circumventing systems policy and result in the suspension of your account"; users must be 18 or older — [Google: Advertiser verification](https://support.google.com/adspolicy/answer/9703665).
- **Deadlines and review time.** "Your account will be paused if you don't complete advertiser verification by the deadline… it can take up to 5 business days for Google Ads to review." If paused, "You'll be able to run ads again only if you complete advertiser verification" — [Google: Tasks required for verification](https://support.google.com/adspolicy/answer/15577076).
- **Organization tasks.** Organizations may enter a D-U-N-S number. "After 3 unsuccessful attempts, you'll be asked to submit your organization's documents instead", alongside organization info — [Google: Tasks required for verification](https://support.google.com/adspolicy/answer/15577076).
- **Common document failures.** These are "a mismatch between the provided organization name and the documents, expired documents, or documents missing key information." Business-operations answers must be "current and consistent with the documents you've submitted" — [Google: Advertiser verification](https://support.google.com/adspolicy/answer/9703665).
- **Older timeline (March 2022, flagged as outdated).** Advertisers had 30 days to answer the "About your business" questions and a further 30 days to complete all required steps — [Google: 2022 verification update (VI)](https://support.google.com/adspolicy/answer/11490266?hl=vi). The current pages say only "deadline shown on the account page".
- **Billing and payment suspension reasons.** These are promotional code abuse, requesting a chargeback, suspicious payment activity and unpaid balance — [Google: Account suspensions overview](https://support.google.com/google-ads/answer/2375414); [Google: Billing and payment suspensions](https://support.google.com/adspolicy/answer/13704200).
- **Circumventing systems is "egregious".** Suspension happens "upon detection and without prior warning. You will not be allowed to advertise with Google Ads again", and accounts are reinstated "only… in compelling circumstances". Google may review your ad, website, accounts and third-party sources — [Google: Abusing the ad network](https://support.google.com/adspolicy/answer/6020954).
- **Multiple-account abuse best practices.** Google's guidance:
  - "Limit bulk account creation: Avoid creating a lot of accounts in a short period of time, including by using different email addresses."
  - "Connect accounts to real businesses."
  - "Use trusted payment methods."
  - "If you're connected to other accounts that have been suspended, those suspensions need to be successfully reinstated through the appeal process."
  - "Check with your agency."

  Source: [Google: Circumventing systems](https://support.google.com/adspolicy/answer/15938075).
- **Editorial violations get warned first.** Violations such as phone numbers in ad text "will not lead to immediate account suspension… A warning will be issued at least 7 days prior to any suspension" — [Google: Editorial](https://support.google.com/adspolicy/answer/6021546).
- **Appeal process.** Use the **Contact Us** link in the account notification to reach the appeal form; status shows "Appeal pending" and the result arrives by email; you can re-appeal. Some advertisers must pass verification to appeal, and "If Google isn't able to verify their identity after 3 attempts, they won't be allowed to appeal." Billing-suspended advertisers may be asked to verify their payment method — [Google: Account suspensions overview](https://support.google.com/google-ads/answer/2375414).
- **Who local repair advertisers verify as.** In the Ads Transparency Center (queried 2026-11-07, region Vietnam), several door-repair advertisers show **personal names**: "Đinh văn hiến" for cuacuoncantho.vn, "TỐNG NGỌC XUÂN" for suacuacuon247.com, "NGÔ VĂN HUY" for thosuacuacuon.vn, "trần văn chiến" for cuacuonduc.com. Others show companies, e.g. "Công ty TNHH Phát Triển Giải Pháp Tin Học Bền Vững ITGREEN" for suacuacuonphuongnam.com — [Ads Transparency Center: suacuacuon247.com](https://adstransparency.google.com/?region=VN&domain=suacuacuon247.com); [cuacuoncantho.vn](https://adstransparency.google.com/?region=VN&domain=cuacuoncantho.vn).

### Inferences
- **The name HTP verifies under becomes public.** If HTP is a hộ kinh doanh verifying as an individual, the owner's personal name (e.g. Dad's) would appear on ads and in the Transparency Center, as with the competitors above. Verifying as an organization shows the exact name on the registration document. Decide which name the family wants public before starting. The name entered must match the document character for character, since a name mismatch is the first failure reason Google lists.
- **Prevention checklist for HTP:**
  - Use one Google Ads account under one Google login owned by the family, not a staff member's.
  - Keep the business name and address identical across verification documents, the billing profile, the GBP and the website footer.
  - Pay by a card or MoMo wallet in the same person's or business's name.
  - Keep the balance funded and never charge back; dispute charges through Google instead.
  - Don't open a second account "to test".
  - Don't let an agency create a fresh account for HTP inside an MCC with unknown history (see Q6).
  - Avoid any third-party promo-code scheme.
- **Verification is likely to be triggered early.** HTP plans brand-keyword ads (C4 "hưng thành phát"), and the original plan featured another brand, "Mitadoor". Google lists "running ads on brand-related queries" as a selection reason. Have documents ready (business registration certificate, owner's CCCD, proof of address) before launch.
- **PLAN CHECK.** Nothing in plan §2.6 or the README prepares for verification or names the legal entity. Add a pre-launch step: gather the registration certificate and ID, decide individual vs organization, and record the exact legal name.

### Gaps
- Google's current per-country list of acceptable organization documents for Vietnam wasn't retrieved. It's unconfirmed whether a Giấy chứng nhận đăng ký hộ kinh doanh is accepted for organization verification, or whether a hộ must verify as an individual.
- I found no official Google statement that using a VPN, shared devices or shared IPs by itself triggers suspension. That is common Vietnamese agency folklore and remains unverified. Google's official framing is "circumventing systems" and "multiple account abuse".
- I found no Vietnam-specific statistics on suspension rates for new accounts.

---

## 3. Vietnamese advertising law and Google claim policies, applied to HTP's ad copy

### Takeaway
The legal frame changed three times in 2025–2026:
- **Law 75/2025/QH15** amended the Advertising Law, effective **1 Jan 2026**.
- **Decree 342/2025/ND-CP**, effective **15 Feb 2026**, replaced Decrees 181/2013 and 70/2021.
- **Decree 87/2026/ND-CP**, effective **15 May 2026**, set the advertising fines.

For HTP the live legal risks are three:
1. **Unsubstantiated comparisons.** "Motor Nhập Rẻ Hơn Hãng" carries fines of 40–60M đ for an individual, 80–120M đ for an organization.
2. **Misleading quality or price claims.** Top band 80–100M đ for an individual.
3. **Promises the shop can't always keep.** "Không phát sinh thêm", "không tính phí đi lại, toàn Cần Thơ", and a warranty headline that slipped in.

Separately, every one of the 12 RSAs breaks Google's **"phone number in ad text"** rule. That produces disapprovals, not fines.

### Cited Findings
- **Law 75/2025/QH15.** Passed 16/6/2025 and effective 01/01/2026. It adds Art. 15a obligations for "người chuyển tải sản phẩm quảng cáo" (influencers, KOLs and others who directly endorse products online), including providing documents on request and liability for false or misleading content. It adds online-ad rules in Art. 23: clear ad labelling, close/report features for non-fixed ads, and removal **within 24 hours** of a competent authority's request. Foreign cross-border providers must register, declare and pay tax in Vietnam, must not work with publicly named violators, and must not place ads next to illegal content — [LuatVietnam: 7 điểm mới Luật Quảng cáo sửa đổi 2025](https://luatvietnam.vn/linh-vuc-khac/diem-moi-cua-luat-quang-cao-sua-doi-2025-883-102813-article.html).
- **Decree 342/2025/ND-CP.** Issued 26/12/2025. Art. 17 governs non-fixed online ads: they must close with one interaction, static images can have no wait, and video waits are capped at 5 seconds — [LSVN](https://lsvn.vn/nhung-diem-moi-cua-nghi-dinh-342-2025-nd-cp-quy-dinh-chi-tiet-luat-quang-cao-a169273.html). It takes effect **15/02/2026** and **replaces Decree 181/2013/NĐ-CP and Decree 70/2021/NĐ-CP**. It applies to Vietnamese and foreign parties and lists 11 groups of special products affecting health or the environment with specific content requirements — [Thư Viện Pháp Luật: Decree 342/2025](https://thuvienphapluat.vn/van-ban/Thuong-mai/Nghi-dinh-342-2025-ND-CP-huong-dan-Luat-Quang-cao-687658.aspx); [Thị trường Tài chính Tiền tệ](https://thitruongtaichinhtiente.vn/quy-dinh-chi-tiet-mot-so-dieu-cua-luat-quang-cao-75885.html); [Vietnamnet](https://vietnamnet.vn/tu-15-2-quang-cao-online-chi-duoc-cho-tat-toi-da-5-giay-2478814.html). LuatVietnam records Decree 70/2021 as replaced by 342/2025 — [LuatVietnam: Decree 70/2021](https://luatvietnam.vn/thuong-mai/nghi-dinh-70-2021-nd-cp-205922-d1.html).
- **Decree 70/2021 (historical, effective 15/9/2021).** It governed cross-border advertising, with the Ministry of Information and Communications as focal point — [LuatVietnam 2021](https://luatvietnam.vn/tin-phap-luat/quang-cao-tren-google-facebook-5-diem-moi-can-biet-tu-15-9-2021-230-31764-article.html). It is now superseded.
- **Prohibited claims (Law on Advertising 2012, Art. 8, still the base).**
  - Using "nhất", "duy nhất", "tốt nhất", "số một" or similar without legal documentary proof is prohibited. "Tài liệu hợp pháp" is defined in Art. 2 of Circular 10/2013/TT-BVHTTDL — [Thư Viện Pháp Luật Q&A](https://thuvienphapluat.vn/hoi-dap-phap-luat/so-sanh-hang-hoa-voi-nhau-co-vi-pham-phap-luat-ve-quang-cao-khong-156852.html).
  - Ads that directly compare one's own price, quality or efficacy with the same kind of product of another organization or individual are prohibited, cited as Art. 8 clause 10 — [Luật Long Phan](https://luatlongphan.vn/quang-cao-so-sanh-truc-tiep-gia-chat-luong-hang-hoa-co-bi-phat-khong); see also [Ministry of Justice legal-support note on comparative ads](https://htpldn.moj.gov.vn/Pages/chi-tiet-pho-bien.aspx?ItemID=174). Secondary sources disagree on the clause number.
- **Fines under Decree 87/2026/ND-CP.** Issued 27/3/2026, effective **15/5/2026** — [LuatVietnam list of 2026 sanction decrees](https://luatvietnam.vn/linh-vuc-khac/danh-sach-nghi-dinh-xu-phat-vi-pham-hanh-chinh-ban-hanh-nam-2026-883-108608-article.html). Bands as reported:
  - **20–40M đ**: using a person's image or words without consent, among others.
  - **40–60M đ**: insulting organizations or individuals, **"quảng cáo so sánh không có căn cứ"**, and content harmful to children or customs.
  - **80–100M đ**: among others, **"quảng cáo sai lệch, gây nhầm lẫn về chất lượng, giá trị, công dụng của sản phẩm, hàng hóa, dịch vụ"**.

  Source: [Doanh nghiệp Hội nhập](https://doanhnghiephoinhap.vn/tu-1552026-siet-manh-vi-pham-quang-cao-muc-phat-cao-nhat-toi-100-trieu-dong-132411.html). A lawyer cites **Art. 50(4)**, 40–60M đ for individuals, and says the decree also sanctions comparing one's products with others' same-kind products "nhưng không có tài liệu hợp pháp chứng minh". The headline's "tới 120 triệu" reflects organizations paying double — [Báo Lào Cai, 10/5/2026](https://baolaocai.vn/tu-155-quang-cao-xuc-pham-nguoi-khac-co-the-bi-phat-toi-120-trieu-dong-post899312.html). Remedies include forced correction and removal of violating ads — [Thuế Hải quan](https://thuehaiquan.tapchikinhtetaichinh.vn/tu-ngay-155-phat-nang-hanh-vi-quang-cao-thoi-phong-cong-dung-san-pham-155218.html).
- **Prior regime (Decree 38/2021, likely superseded).** False advertising was fined 60–80M đ (Art. 34(5)) — [Đại biểu Nhân dân](https://daibieunhandan.vn/quang-cao-sai-su-that-bi-xu-phat-the-nao-10310937.html). Organizations paid double individuals (Art. 5(2) as amended by Decree 128/2022) — [Thư Viện Pháp Luật](https://thuvienphapluat.vn/hoi-dap-phap-luat/quang-cao-sai-su-that-ve-chat-luong-san-pham-bi-xu-phat-nhu-the-nao-138046115.html).
- **Google Misrepresentation policy.** It covers unacceptable business practices, misleading representation, **dishonest pricing practices**, clickbait, misleading ad design, **unreliable claims**, unclear relevance and **unavailable offers**. Unreliable claims: "Making inaccurate claims or claims that entice the user with an improbable result… as the likely outcome… is not allowed" — [Google: Misrepresentation](https://support.google.com/adspolicy/answer/6020955); [Google: Unreliable claims](https://support.google.com/adspolicy/answer/15936857).
- **Google Editorial: phone numbers.** "Entering a phone number in ad text" is not allowed (example: "Call 1-800-123-4567" in a description). The fix is to "consider using call assets or call-only ads instead" — [Google: Phone number in ad text](https://support.google.com/adspolicy/answer/14848200).
- **Google Editorial: symbols.** "Punctuation or symbols that aren't used correctly or for their intended purpose" and "Invalid or unsupported characters" are not allowed — [Google: Punctuation and symbols](https://support.google.com/adspolicy/answer/14847994).
- **2025 provincial merger.** Resolution 202/2025/QH15 (12/6/2025) merged **Sóc Trăng, Hậu Giang and Cần Thơ into one city named Cần Thơ** — [LuatVietnam: Resolution 202/2025](https://luatvietnam.vn/hanh-chinh/nghi-quyet-202-2025-qh15-cua-quoc-hoi-ve-viec-sap-xep-don-vi-hanh-chinh-cap-tinh-402728-d1.html).
- **HTP's RSA file** (script scan of `htp/ads/google-ads-rsa.csv`, 12 ads):
  - "0945" appears in **12 headlines (every ad) and 7 descriptions**.
  - The "·" separator appears in 12 headlines across 11 ads.
  - "Có Bảo Hành Sau Sửa": 1 headline (C1/Motor).
  - "Motor Nhập Rẻ Hơn Hãng": 1 headline (C1/Motor).
  - "Nhôm Xingfa Chính Hãng": 1 headline (C3/Nhôm kính).
  - "Công nghệ Đức": 1 headline + 3 descriptions (C2).
  - "phát sinh": 4 headlines + 1 description.
  - "phụ phí ẩn": 6 headlines.
  - "giá bẫy": 1 headline + 1 description.
  - "21 năm": 8 headlines + 4 descriptions.
  - "phí đi lại": 4 headlines + 5 descriptions.
  - "toàn Cần Thơ": 2 headlines + 5 descriptions.
  - "miễn phí" (free survey): 7 headlines + 7 descriptions.
  - "30–60 phút": 1 headline + 1 description.

  Source: [google-ads-rsa.csv](C:/Users/mth97/Enki/htp/ads/google-ads-rsa.csv).

### Inferences
Claim-by-claim read for HTP. Ratings are my risk judgement. Lawyer check on anything rated High.

| Claim (where) | VN law angle | Google policy angle | Risk | Suggested action |
|---|---|---|---|---|
| **"Gọi 0945 042 345"** (all 12 ads; 7 descriptions) | — | Editorial: phone number in ad text **not allowed** | **Certain disapproval** | Delete from all headlines and descriptions; use the call asset already planned in §3.4 |
| **"Motor Nhập Rẻ Hơn Hãng"** (C1/Motor) | A price comparison against "hãng" (brand-maker motors) = comparing with another organization's same-kind product. Needs legal documentary proof or it falls in the 40–60M đ (individual) / 80–120M đ (organization) comparison band | Unreliable claims / misleading representation if not substantiated on the landing page | **High** | Remove, or replace with a self-referential price ("Motor nhập từ 1.500.000đ"). Not in the §9 claims register |
| **"Có Bảo Hành Sau Sửa"** (C1/Motor) | Warranty is a regulated claim element; HTP's warranty is unwritten (plan §2.5) | Unavailable offers / misleading if terms aren't shown | **Medium–High** | Remove until §2.5's written warranty exists. **Contradicts README's "No warranty claim appears anywhere in these ads"** |
| **"Nhôm Xingfa Chính Hãng"** (C3) | A "genuine brand" claim is a quality/origin assertion; needs supplier CO/CQ documents | Misleading representation; trademark holders can complain | **Medium–High** | Keep only with CO/CQ on file and named on the page; else "Nhôm hệ Xingfa". Not in §9 |
| **"Công nghệ Đức"** (C2) | Technology/origin implication; needs supplier documentation | Misleading representation if the product is generic | Medium | Keep only if the product line's maker documents it |
| **"Không Phát Sinh Thêm" / "Không Phụ Phí Ẩn" / "Không Có Giá Bẫy"** | An absolute price promise; one surprise charge makes the ad misleading on price (80–100M đ band) | Dishonest pricing practices if extra charges occur | Medium | Reword to "Không phát sinh ngoài báo giá", and make sure the crew always quotes before starting work |
| **"Không Tính Phí Đi Lại" + "toàn Cần Thơ"** (C1, 5–6 ads) | Since the 2025 merger, "toàn Cần Thơ" literally includes former Sóc Trăng and Hậu Giang. A refused far-away call makes the claim untrue | Unavailable offers | Medium | Bound it ("Nội thành Cần Thơ" or named wards) or confirm the family will honour it city-wide. Plan §9 marks it ✅ without this caveat |
| **"Sửa motor từ 300.000đ" / "Thay motor từ 1.500.000đ"** | "Từ" pricing is fine if real and shown identically on the landing page | Dishonest pricing if the landing page differs | Low | Keep; README already ties them to the FAQ |
| **"Xưởng Thật 21 Năm" / "từ 2005"** | Capability claim; the shop must be able to prove it (the schema `foundingDate` is self-asserted, not legal proof) | Misleading representation if challenged | Low | Keep a registration certificate or other proof of 2005. **"21 năm" becomes untrue on 1 Jan 2027**; prefer "Từ 2005", which never expires |
| **"Sửa Xong Mới Thanh Toán" / "Lắp Xong Mới Thanh Toán"** | A service-method promise must match practice | Unavailable offers if not honoured | Low | Keep; it's live on the site |
| **"Xử Lý Tại Chỗ 30–60 Phút", "Thợ Đến Trong Ngày"** | Speed promises | Unreliable claims if often missed | Low–Medium | Add to the §9 register; confirm with the crew |
| **"Không qua trung gian / không giao lại thầu phụ"** | Implied contrast with unnamed competitors; insulting ads carry a 40–60M đ band, but these don't name anyone | — | Low | Keep; never name a competitor |
| **"·" separators** (11 ads) | — | Possible "symbols not used for their intended purpose" disapproval | Low–Medium | Swap to commas or hyphens before import, or watch for disapprovals |

- Under Decree 342/2025's special-product list, doors and windows do not appear to need pre-approved ad content (no "xác nhận nội dung quảng cáo"). This is inference: the 11 groups are health- or environment-related.
- **PLAN CHECK, contradicted.**
  - `ads/README.md` says the RSAs are "validated against Google's limits". That check covered lengths only, not policy; the phone-number rule fails all 12 ads.
  - Plan §3.4's headline list also includes "Gọi 0945 042 345".
  - The README's no-warranty statement is contradicted by the C1/Motor headline.
- **PLAN CHECK, incomplete.** §9's claims register omits "Motor Nhập Rẻ Hơn Hãng", "Nhôm Xingfa Chính Hãng", "Công nghệ Đức", "Không phụ phí ẩn / giá bẫy", "Khảo sát miễn phí" and "30–60 phút".
- **PLAN CHECK, supported.** The README's 2026-11-07 removal of "Đại Lý Mitadoor", "báo giá trong 30 phút" and "500+ Công Trình" is consistent with Google's misrepresentation and unverified-claim risk and with Vietnam's documentary-proof logic.

### Gaps
- I couldn't retrieve the official text of Decree 87/2026 Art. 50 (thuvienphapluat and luatminhkhue returned 403). The exact clause, and the fine for "nhất/tốt nhất/số 1" without proof, were not confirmed. Press figures conflict: one outlet says "thổi phồng công dụng" carries up to 40M đ, while another puts misleading quality/value/use claims at 80–100M đ.
- It's unconfirmed whether Decree 87/2026 fully repeals Decree 38/2021 (press doesn't say).
- It's unconfirmed whether Law 75/2025 amended Art. 8's comparison ban. Decree 87's wording, which sanctions comparisons "không có tài liệu hợp pháp chứng minh", hints that comparisons backed by legal documents may now be tolerated (lawyer check).
- Whether an unnamed comparison like "rẻ hơn hãng" counts as "so sánh trực tiếp" is contested in commentary. No case law was found.
- I found no evidence of any enforcement action against a small local service business for Google search-ad copy in 2025–2026, so the realistic enforcement likelihood is unknown. Google disapproval is the more probable consequence.
- Whether Google's location target for "Cần Thơ" reflects the post-merger boundaries wasn't checked; it matters for the "toàn Cần Thơ" promise.

---

## 4. Click fraud ("click tặc"): how real, what Google does, IP-exclusion limits, and whether paid tools are worth it at 3–4M đ/month

### Takeaway
Competitor clicking is a known Vietnamese complaint, but I found no reliable 2025–2026 Vietnam-specific data. Google filters invalid clicks before billing, credits later-detected ones automatically, and lets you exclude up to 500 IPs per campaign. At a 3–4M đ/month budget, third-party tools (about US$49–349/month) would eat 30–100%+ of spend and aren't worth it. Use the free Google reports and a manual IP list.

### Cited Findings
- **How Google handles invalid clicks.** "You won't be charged for invalid clicks or impressions… If Google detects invalid clicks after you were previously billed for them, you receive a credit on your next invoice where appropriate and possible." The Overview page shows an **Invalid traffic** card — [Google: Invalid clicks](https://support.google.com/google-ads/answer/42995).
- **Competitor clicks count.** Invalid traffic explicitly includes "competitors who manually click to increase your spend". Detection uses automated filters, machine learning and manual reviews.
  - Clicks caught before the bill cycle ends are removed from metrics and billing.
  - Credits for later detections appear on invoices but don't adjust campaign data; the **Invalid Activity Credit Report** shows adjusted clicks and cost.
  - Many filtered clicks against small credit amounts is "normal because these numbers are not directly related."

  Source: [Google: About invalid traffic](https://support.google.com/google-ads/answer/11182074).
- **IP exclusion limits.** "You can exclude up to 500 IP addresses per campaign", and an asterisk can replace the last block. Account-level IP exclusions also exist. IP exclusions aren't available for Performance Max, video, App, hotel or Smart Display campaigns — [Google: Exclude IP addresses](https://support.google.com/google-ads/answer/2456098).
- **Vietnamese reports (older, AdWords era, possibly outdated).** Brands Vietnam describes competitors repeatedly clicking ads to drain budgets, notes that IP blocking is the advertiser's tool, and says there is no complete prevention — [Brands Vietnam](https://www.brandsvietnam.com/13753-can-than-voi-click-tac-khi-chay-google-adwords-tai-viet-nam). Znews reported click-for-hire tools sold openly in online business groups — [Znews](https://znews.vn/dot-tien-vao-google-adwords-voi-click-tac-tai-vn-post787514.html).
- **Global benchmark (vendor data, biased toward selling protection).** Average invalid-click rate is 11.5% across 85,000 Google Ads accounts, rising to 14.8% for Search campaigns, with data to 30/06/2025 — [Fraud Blocker](https://fraudblocker.com/articles/invalid-click-rate-benchmarks-for-google-ads).
- **Tool prices** (international list prices; none Vietnam-specific found):
  - ClickSambo: about €14/month detection, €33/month protection — [Capterra](https://www.capterra.com/p/10031556/ClickSambo/alternatives/).
  - Click Guardian: from $49/month — [Capterra AU](https://www.capterra.com.au/reviews/175084/click-guardian).
  - ClickCease: Pro about $149/month, Advanced about $349/month — [GetApp](https://www.getapp.com/all-software/a/clickcease).
  - ClickGuard: Lite $89/month, Pro $199/month — [Search Atlas](https://searchatlas.com/blog/clickcease-vs-clickguard/).
  - PPC Protect: pricing not public — [SpotSaaS](https://www.spotsaas.com/compare/ppc-protect-vs-clickcease).
  - Reviewers note that tools mostly automate the same 500-IP exclusion, and that Google may refuse refund requests based on third-party tool data — [GetApp](https://www.getapp.com/all-software/a/clickcease).

### Inferences
- **The maths kills paid tools at this budget.** At roughly 25,000–27,000 đ/USD (an unsourced assumption), US$49–149/month is about 1.2–4M đ, i.e. 30–130% of a 3–4M đ budget. Even an optimistic 15% invalid rate on a 3.5M đ budget is about 525K đ, and Google already filters or credits part of it. The cheapest tier (ClickSambo, about €14) is the only one plausibly sized for HTP, and even then only if fraud is observed.
- **Do this instead (free):**
  1. Add the Invalid clicks / Invalid click rate columns and check them weekly.
  2. Run the Invalid Activity Credit Report monthly.
  3. Watch for clustered clicks with zero calls from the same area or time.
  4. Exclude obviously abusive IPs from the web-server or analytics logs, up to 500 per campaign.
  5. Exclude the shop's own Wi-Fi IP so family and staff checking the ads don't click them.
- **IP blocking is weak against mobile competitors.** Vietnamese mobile users usually share carrier IPs that change, so IP lists stop repeat clickers on fixed broadband but not a determined competitor on 4G. This is inference, not sourced.
- **PLAN CHECK, consistent.** Plan §3.2's "Presence" location option, the 07:00–19:00 schedule, and exact/phrase-only match all narrow exposure, though they belong to other researchers' scope. The plan says nothing about click fraud; add a weekly invalid-click check to §5's Monday review rather than buying a tool.

### Gaps
- I found no 2025–2026 Vietnam- or Cần Thơ-specific data on how often competitors click-bomb local service ads.
- No pricing was found for Vietnamese "chống click ảo" services (local vendors or agency add-ons). Search results returned only international tools.
- It's unclear whether Google's competitor-click detection works as well for low-volume local campaigns, where a few clicks are a large share of spend.

---

## 5. Real CPC and cost benchmarks for door/home-improvement keywords, the 8,000 đ cap, and who is advertising now

### Takeaway
I found **no credible published 2024–2026 CPC data** for "cửa cuốn", "sửa cửa cuốn", "cửa nhôm kính" or "cửa kéo" in Vietnam, let alone Cần Thơ versus HCMC/Hanoi. The only Vietnamese figure (1,000–1,500 đ/click) is AdWords-era and obsolete. The Ads Transparency Center does show these keywords are **contested right now**: Austdoor runs ads via two agencies, and national "sửa cửa cuốn" lead sites have run text ads through November 2026. The 8,000 đ cap can't be validated externally. Treat it as a hypothesis and test it with Keyword Planner and impression-share data in HTP's own account.

### Cited Findings
- **Only Vietnamese CPC figure found (old).** VnEconomy reported about 1,000–1,500 đ per click; it covers the AdWords era, is undated in the snippet, and is obsolete — [VnEconomy](https://vneconomy.vn/google-xam-nhap-linh-vuc-quang-cao-bang-tu-khoa-tai-viet-nam.htm).
- **US benchmarks, not applicable to Vietnam.** Average Google Ads CPC rose in 2025 (about $5.26–5.42 in US-centric datasets), with home improvement among the higher-CPC categories — [Search Engine Land, 2025](https://searchengineland.com/google-ads-costs-keep-rising-but-conversion-rates-improved-in-2025-477927).
- **Keyword Planner data quality.** It gives planning estimates, not invoice-level truth, and accounts without spend often see only volume ranges — [LLMrefs 2026 guide](https://llmrefs.com/blog/check-cpc-for-keywords).
- **Ads Transparency Center, queried 2026-11-07 with the Vietnam region filter, via the Center's public search endpoints.** "First/last shown" are the creative date fields. Format codes: 2 = image (banner HTML returned), 1 = text (inferred), 3 = likely video (unconfirmed).

| Domain | Advertiser identity Google shows | Creatives (VN) | Shown |
|---|---|---|---|
| austdoor.com | **CÔNG TY CỔ PHẦN TRUYỀN THÔNG SEMTOP** (8, image/display) and **CÔNG TY TNHH APPROI** (4, text) — both agency names, not Austdoor | 12 | 2025-12-01 → 2026-11-07 (live) — [ATC](https://adstransparency.google.com/?region=VN&domain=austdoor.com) |
| cuacuoncantho.vn | Đinh văn hiến (individual) | 1 text | 2023-09-01 → 2026-10-06 — [ATC](https://adstransparency.google.com/?region=VN&domain=cuacuoncantho.vn) |
| suacuacuon247.com | TỐNG NGỌC XUÂN (individual) | 3 text | 2025-08-23 → 2026-11-06 (live) — [ATC](https://adstransparency.google.com/?region=VN&domain=suacuacuon247.com) |
| thosuacuacuon.vn | NGÔ VĂN HUY (individual) | 2 (text + fmt 3) | 2026-09-14 → 2026-11-06 (live) — [ATC](https://adstransparency.google.com/?region=VN&domain=thosuacuacuon.vn) |
| cuacuonduc.com | trần văn chiến (individual) | 4 text | 2026-04-25 → 2026-05-02 — [ATC](https://adstransparency.google.com/?region=VN&domain=cuacuonduc.com) |
| suacuacuonphuongnam.com | Công ty TNHH Phát Triển Giải Pháp Tin Học Bền Vững ITGREEN (IT/agency company) | 2 (text + fmt 3) | 2026-05-23 → 2026-08-31 — [ATC](https://adstransparency.google.com/?region=VN&domain=suacuacuonphuongnam.com) |
| cuamitadoor.vn | (appears as an ad domain in ATC search suggestions) | 0 returned for VN | — |
| hungthanhphat.vn | — | 0 | — (expected; HTP hasn't launched) |

- **More domains in the Transparency Center.** Searching "austdoor" returns 10 ad-serving domains (austdoor.com, austdoors.vn, austdoor.net, austdoors.com, austdoor.asia, austdoor247.com, austdoorvina.com, austdoorgroup.vn, austdoorhanoi.net, austdoorvungtau.vn). Searching "suacuacuon" returns 20 repair-lead domains, many city-named (suacuacuonhanoi.vn, suacuacuonbinhduong.com, suacuacuontayninh.com, suacuacuonphuongnam.com, suacuacuoncaptoc24h.net…) — [Ads Transparency Center](https://adstransparency.google.com/?region=VN).

### Inferences
- **Paid repair search is not empty.** Several national-style repair-lead sites with personal-name advertisers are buying Google ads now, and a Cần Thơ-named domain (cuacuoncantho.vn) ran a text ad until about a month ago. The Transparency Center can't show whether these target Cần Thơ, so whether HTP will meet them in the auction is unknown. Plan §3.1's framing ("SEO bait-farms with no workshop") should be read as "bait farms that also buy ads". That is a reason to lean on HTP's real-workshop and price-transparency counter-position, not a reason to expect a free auction.
- **Volume at the cap.** At an 8,000 đ cap, 3–4M đ/month buys **at least 375–500 clicks**, and more if average CPC sits below the cap. C1's 100K đ/day buys at least 12 clicks/day.
- **Whether 8,000 đ is enough.** It is plausible for long-tail Cần Thơ repair terms with few competitors. It may lose impression share on head terms ("sửa cửa cuốn", "cửa cuốn cần thơ") if national lead sites and Austdoor's agencies bid higher. Verify in the first 1–2 weeks, before trusting the cap, by checking:
  - Keyword Planner's "top of page bid (low/high range)" for Cần Thơ;
  - "Search lost IS (rank)";
  - first-page/top-of-page bid estimates.

  This testing belongs mostly to the bidding and optimisation researchers. The cost point is that the cap is unvalidated, not wrong.
- **Real cash cost includes VAT** (8–10%, see Q1). A 3–4M đ budget is about 3.24–4.4M đ out of pocket.
- **PLAN CHECK.**
  - §3.3's 8,000 đ cap: neither supported nor contradicted. There are no public data; it needs in-account validation.
  - §3.1 "New install: Adoor, Austdoor dealers, real budgets": supported. Austdoor ads are live in Vietnam across display and text via two agency identities.
  - §3.1's implication that repair search is low-competition: partly contradicted. Repair-lead advertisers are active nationally.

### Gaps
- There are no Vietnamese agency case studies with real CPCs for door keywords, and no province vs HCMC/Hanoi CPC split. The searches tried were "giá thầu CPC cửa cuốn", "chi phí quảng cáo google ads cửa nhôm kính", "CPC trung bình ngành xây dựng nội thất" and "giá thầu đầu trang cửa cuốn".
- The Transparency Center gives no bid, spend or within-country geo data, so it's unknown which of the advertisers above target Cần Thơ.
- "Adoor" and "hethongcua" suggestions were retrieved but their creatives weren't checked. Cần Thơ door shops by name (e.g. Cửa Cuốn Miền Tây, Quốc Hải) weren't checked one by one; only domains discoverable by keyword were.
- Only the first page (≤40 creatives) per domain was retrieved, so counts are lower bounds.

---

## 6. Own account vs agency or rented account ("tài khoản agency / thuê tài khoản")

### Takeaway
Agency-owned and rented accounts are common in Vietnam; Austdoor's own ads run under agency identities. For HTP they trade a small set-up convenience for three structural risks:
1. HTP doesn't own its account history, conversion data or Transparency Center identity.
2. HTP inherits suspension risk from accounts it is linked to.
3. The VAT invoice goes to whoever pays Google, so HTP gets an agency invoice (with the agency's margin) or none.

Own the account. If an agency helps, link it as a manager to HTP's account.

### Cited Findings
- **Agency identities in practice.** Austdoor's Vietnam ads are disclosed under **CÔNG TY CỔ PHẦN TRUYỀN THÔNG SEMTOP** and **CÔNG TY TNHH APPROI**, not Austdoor. suacuacuonphuongnam.com's ads run under an IT company's name (ITGREEN) — [Ads Transparency Center: austdoor.com](https://adstransparency.google.com/?region=VN&domain=austdoor.com); [suacuacuonphuongnam.com](https://adstransparency.google.com/?region=VN&domain=suacuacuonphuongnam.com).
- **Google on linked accounts.** "If you're connected to other accounts that have been suspended, those suspensions need to be successfully reinstated through the appeal process… Check with your agency." Google also warns against bulk account creation, including "using different email addresses" — [Google: Circumventing systems](https://support.google.com/adspolicy/answer/15938075). Circumventing-systems suspensions are permanent upon detection — [Google: Abusing the ad network](https://support.google.com/adspolicy/answer/6020954).
- **Vietnamese agency view (January 2025).** Buying an account risks "tài khoản giả hoặc bị vi phạm chính sách của Google". Buyers should check for a clean history and completed verification and demand a warranty if the account is locked; small businesses suit a regular account, agencies an MCC — [Adsplus via 24HMoney](https://24hmoney.vn/news/nhung-luu-y-truoc-khi-mua-tai-khoan-google-ads-c53a2501478.html).
- **Grey market.** "Threshold accounts" (postpay accounts with credit thresholds) are openly sold in 2026 — [MegaDigital](https://megadigital.ai/en/blog/google-ads-threshold-account/). Some vendors pitch agency accounts registered in no-VAT countries as a way to "avoid VAT" — [Partnerkin, Jan 2024](https://partnerkin.com/en/blog/publications/avoid-paying-vat-on-google-ads).
- **Invoices follow the payer.** Google's local invoices are issued per account to the billing profile that pays; for consolidated billing, documents sit with the "paying manager" account — [Google: invoices](https://support.google.com/google-ads/answer/1723045). Since April 2025 that invoice is a Vietnamese VAT invoice from Google Vietnam — [Tuổi Trẻ](https://tuoitre.vn/van-phong-google-viet-nam-hoat-dong-tu-nam-toi-20241206144146855.htm).

### Inferences
**Pros of an agency or rented account** (all inference):
- Instant start with an already-verified, already-funded account.
- Postpay "threshold" credit.
- Someone else handles verification and payment friction.
- Some agencies issue a Vietnamese VAT invoice for the whole service.

**Cons for HTP** (inference):
- **Data and history ownership.** Conversion history, Quality Score, search-term reports and audience lists stay with the agency's account. That is exactly the asset plan §5 calls "the real prize", the ads→SEO search-term flywheel.
- **Public identity.** HTP's ads would show an agency's or stranger's name in disclosures and the Transparency Center. That undercuts the "xưởng thật / not a middleman" positioning, which is the core of HTP's copy.
- **Suspension contagion.** Being in an MCC or payment web with unknown accounts exposes HTP to related-account suspensions it can't appeal itself.
- **Invoicing.** If the agency pays Google, Google's VAT invoice goes to the agency. HTP gets the agency's invoice (with markup), or none from informal account renters. Offshore "no-VAT" accounts give HTP no valid Vietnamese invoice at all (accountant check).
- **Policy.** Buying or renting accounts sits close to "circumventing systems" and "multiple account abuse". If the rented account is a suspended advertiser's workaround, HTP's ads go down with it.

**Recommended structure:**
- HTP creates its own account, with the family's Google login as admin and the billing profile in HTP's legal name.
- If Hughie or an agency manages it, link a manager (MCC) account to HTP's account; HTP keeps admin and billing.
- Never accept "chúng tôi cấp tài khoản".

**PLAN CHECK, consistent.** Plan §2.6 and the README assume HTP's own account ("Create the Google Ads account… link GBP + GA4"). The evidence supports keeping it that way, and Hughie managing it directly fits the solo-leverage goal.

### Gaps
- No Vietnamese source with current (2025–2026) agency or rental price lists, fee structures, or examples of invoices issued to clients was retrieved.
- I found no data on how often rented accounts get suspended in Vietnam.
- It wasn't verified whether Google's Vietnamese terms (updated from 1/1/2025) explicitly prohibit account resale or rental.

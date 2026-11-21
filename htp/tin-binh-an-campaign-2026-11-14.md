# Tin Bình An — selling the door to the child who isn't home (2026-11-14)

**Owner:** Hughie · **Status:** proposal; nothing built, posted, priced or decided · **Built by:** Claude Opus 5.5 on the Claude plan (Hughie challenged Claude to come up with it, so it wasn't routed to Argon)
**Starts from:** the Alex M H Smith "dormant market" analysis Hughie pasted on 14/11 (*Actually, you don't need a gap in the market*), checked against [`3x-plan-2026-11-13.md`](3x-plan-2026-11-13.md), [`copy-rubric.md`](copy-rubric.md), [`ads/lp-offer-2026-11-14.md`](ads/lp-offer-2026-11-14.md), [`../htp-agency/memory.md`](../htp-agency/memory.md) and the code paths cited in §6.
**Labels:** ✅ live or verified · ⚠️ needs Dad (or a test) before it goes public · *estimate* = mine, not measured.

---

## 0. The idea

**The person who buys the door doesn't have to be the person who opens it.**

Every door ad in Cần Thơ talks to whoever is standing in front of the house. The dormant buyer is somewhere else: a daughter on a factory shift in Taiwan, a son working in Korea, a couple renting in Bình Dương. Their parents still crouch every morning to unlock a heavy cửa kéo or a manual cửa cuốn, and if anyone offers to replace it, they say what every Vietnamese parent says: *"Còn xài được mà con."*

So HTP sells the child a door that sends word home: motor, bình lưu điện, and a small read-only sensor. Every morning, when Ba Má open up, a phone in Taipei buzzes:

> **🔔 Cửa nhà Ba Má — Đã mở · 5:02**

That's the campaign. **TIN BÌNH AN:** *Ba Má mở cửa. Con nhận tin bình an.*

Why this one:
- **It reaches a buyer nobody else is talking to.** In the August sweep of 456 Vietnamese door ads, the only three that mention parents are a car-key shop, a feng-shui bookstore and a sutra notebook. The 24-site teardown has none. And no Cần Thơ door business runs Facebook ads at all (rubric §4b).
- **It gets around the dormant market's one objection.** The parent thinks the door is fine and won't spend. The child doesn't have to ask. (*"Hỏi là Ba Má nói không."*)
- **A door is a gift the whole street sees.** A TV stays inside the house. A new front door is in front of every neighbour, every morning, and Ba Má get to tell them who paid for it.
- **It runs on promises HTP already keeps:** chạy thử trước mặt chủ nhà ✅, 30 phút có giá in working hours ✅, bình lưu điện so the door opens in a power cut ✅, làm cửa ở Cần Thơ từ 2005 ✅.
- **It leaves a product behind.** After Tết, "Tin Bình An" becomes a line on every motorized quote, next to the bình lưu điện. That's Smith's point: winning the dormant market makes you distinctive in the organic one too.

**Before anything goes out** (§6, §9):
1. Put a sensor on the showroom shutter and screenshot the real alert on a phone outside Vietnam. If it's flaky, the idea dies here, for about ₫300k.
2. Point every call to action at the shop's own Zalo. The website form rejects foreign numbers, and the bot passes photos to the family group as the text "[ảnh, tệp hoặc sticker]".
3. Two calls are yours (Tết, and reaching buyers outside the area). Four are Dad's (motorizing old doors, which device to fit and its price, a refundable deposit, the 6-month bảo trì visit).

**The cheapest test:** one honest post with the real screenshot in ten Facebook groups (Vietnamese in Taiwan, Korea and Japan; miền Tây people in Saigon and Bình Dương), plus one TikTok. Make the film only if at least 5 conversations about a real house in HTP's area arrive by Fri 18 Dec (§8).

---

## 1. Why it works: Smith's five questions, answered again

| Smith's question | The pasted analysis said | This campaign says |
|---|---|---|
| 1. What's the underlying value? | Effortless security, weather immunity, an acoustic sanctuary | For Ba Má: no more crouching and hauling at 5 am. For the child: proof, every morning, that Ba Má are up |
| 2. Who wants it but isn't shopping? | Ageing townhouse owners, street-front retailers, landlords | **Their children who live away.** The owners are the hardest buyers in the market: *"còn xài được"* |
| 3. How do you make the value obvious? | Zero-dust retrofit, an An Tâm 24/7 tier, a split-screen video in the bot | **A notification you can screenshot.** The benefit sits on a lock screen |
| 4. Which channels reach them first? | CCTV and solar installers, leasing brokers, car dealers as referral partners | Facebook groups and TikTok where Vietnamese abroad and in Saigon already gather; the family Zalo group; the showroom on the airport road at Tết. None needs a partner or a commission (Dad's rule) |
| 5. What does buying it say about the buyer? | "Family protector", "modern contractor" | For the child: *con có hiếu, con lo được cho Ba Má.* For Ba Má: a gift they get to show the street |

---

## 2. What's actually sold

**The bundle:** a motorized door, a bình lưu điện, and one Tin Bình An sensor set up so the family's phones get open/close alerts.

| Tier | For | Priced parts today (`pricing.py`, retail) | Open |
|---|---|---|---|
| **A. Gắn motor cho cửa cuốn kéo tay** | A manual cửa cuốn in good shape | Moto + rmoc 300kg ₫3.300.000 · Bình tích điện ₫2.200.000 | ⚠️ Does the crew motorize doors HTP didn't make? Labour price? Sensor price? |
| **B. Thay cửa mới** | Old cửa kéo, rusted or bent shutters | Per quote (cửa cuốn + motor + bình) | Sensor price |
| **C. Chỉ gắn Tin Bình An** | Doors that already have a motor | Sensor + setup | ⚠️ Price. Do the 8-point phiếu kiểm tra on the same visit (rubric §3b) |

Tier A's two priced parts come to ₫5,5M before labour and the sensor, so a typical gift lands around ₫6–6,5M (*estimate*). That's about a week's pay at Taiwan's or Korea's minimum wage, but most of a month's pay in Bình Dương (*estimate*), which is why the family-group message in §4.5 matters. Tier B is an ordinary door order (CRM average ₫16,8M, median ₫9,5M).

**Device rules, not negotiable:**
- **Read-only.** Tin Bình An reports that the door opened; it can't open it. Sell that as a feature: *không ai mở cửa nhà Ba Má từ xa được.*
- **The family owns the account.** Pair it on a family phone, share it to the child, and remove HTP's access before leaving. A list of when houses open is a burglar's map, and HTP shouldn't hold one.
- **Ba Má agree before it's switched on.** It's *báo bình an*, not surveillance.
- **It isn't an alarm.** No message can just mean the WiFi or the power is out. Say so at handover and in the FAQ, and never sell it as a safety or medical device.
- **Test it before selling it** (§7, week 1). HTP already lists "smart phone WiFi openers" (`context/business-htp.md` §2.4). Check whether that unit pushes an *opened* alert to shared family members even when the door is opened with the RF remote. If it doesn't, a separate WiFi door sensor (Tuya/Smart Life type, roughly ₫200–300k retail, *estimate*) does it natively. Name the device "Cửa nhà Ba Má" and screenshot the real alert wording before anything is filmed. Ads show the real screen, never a mock-up.

---

## 3. The offer, for the child far away

*$100M Offers*, Value Equation:

| Lever | What the child fears | What HTP does |
|---|---|---|
| Dream outcome | Ba Má struggling on their own | Ba Má never haul the door again; a tin bình an every morning; something to show the neighbours |
| Perceived likelihood | "I can't check out a company from Taipei" | Since 2005 ✅; showroom on Võ Văn Kiệt; 5,0★ on Google; a video of Ba Má's first press before the balance is paid ⚠️ |
| Time delay | "It'll drag on and I'm not there to chase it" | 30 phút có giá in working hours ✅; HTP books the date with Ba Má directly |
| Effort and sacrifice | Coordinating from abroad | Send one video of the door; HTP does the rest |

**The stack.** Every extra arrives after the job, so none of it reads as a discount (rubric §3b):
1. **Video lần bấm đầu tiên.** The technician films Ba Má's first press, if they're happy to be filmed, and sends it to the child on Zalo. Two minutes of work, and the emotional payoff of the whole purchase. Private by default; posting it needs written consent.
2. **Thiệp của con.** The child's message printed on a card, handed over with the remote in a small box. About ₫10–20k (*estimate*).
3. **Hồ sơ cửa gửi cho con.** The CO/CQ photo, models, install date and warranty end date, already planned as an LP bonus (`lp-offer` §2.4), sent to the person who paid as well as to Ba Má.
4. ⚠️ **Lần bảo trì đầu tiên sau 6 tháng** (300.000đ, your price from 14/11): *vệ sinh ray, tra dầu, chỉnh lò xo, kiểm tra remote và bình lưu điện.* It's also how a thợ gets back inside the house.

**Guarantee:** *Lắp xong, Ba Má bấm thử, con coi video rồi mới trả hết.* ⚠️ For a buyer abroad, the video is the nghiệm thu. It extends "lắp xong mới trả tiền" ✅ instead of inventing a new promise. ⚠️ Plus: *Ba Má không chịu lúc bên em tới đo? Bên em hoàn cọc.*

**Scarcity, real only.** Slots come from the crew's actual calendar. Two delivery options, so Tết never forces a promise the crew can't keep:
- **Lắp trước Tết**, while slots last;
- **Thiệp trước Tết, lắp sau Tết.** The card reaches Ba Má for Tết, and the job goes into the quieter weeks after. This also keeps the 1%-a-day late clause out of the peak.

**Name (MAGIC):** *Quà Tết "Ba Má Khỏi Kéo Cửa"* for the season; *Tin Bình An* stays as the evergreen product. Later wrappers: Ngày của Mẹ (Sun 9 May 2027), Vu Lan (rằm tháng Bảy, around mid-August; check the date), mừng thọ.

---

## 4. The creative

**Craft rules for everything below:**
- **No music over the door.** The silence is the proof. The video-ad fact-check (`htp-agency/campaigns/2026-11-06-video-ad`, fix #7) cut *"êm ru"* because a still photo can't prove it. Real audio can.
- **Má is the boss, not a victim.** She scolds, she negotiates, she brags. No sad piano, no frailty. Pity ads read as poverty porn and get scrolled past.
- **Real families, real installs, real screens.** Skits are labelled as skits. Names below are placeholders.
- Southern voice (*Ba Má, coi, vô, nha, giùm, êm ru*); none of the rubric's banned words; no prices, no warranty years, no *đền 200%* (claims register: dealer kit only), no "Đức" as a quality claim. Blur the house number on Timemark photos (agency memory §4).

### 4.1 Hero film: *5 GIỜ 02* (60s, 9:16; 15s cut below)

Shoot it only after the test passes, with the first family who agrees, on a phone, with the real crew.

| t | Picture | Sound and words |
|---|---|---|
| 0–3s | A dark dorm room. A phone on a pillow lights up at 06:02: **🔔 Cửa nhà Ba Má — Đã mở** | A buzz, nothing else |
| 3–6s | Thảo, late 20s, factory uniform on a hook behind her, smiles at it. Super: **Đài Loan · 6:02** | Room tone |
| 6–10s | Cần Thơ. Má presses a remote and the shutter rises. Super: **Cần Thơ · 5:02** | The door's own sound, barely a hum |
| 10–12s | Super: **Hồi trước đâu có vậy.** | — |
| 12–19s | Months earlier, 5 am, rain. Má crouches to unlock the old cửa kéo and hauls it open. A hand goes to her back | The real screech, rain |
| 19–27s | Zalo video call. Thảo: *"Má, để con thay cái cửa cho Má nha."* Má: *"Thôi, còn xài được mà con. Tốn tiền chi."* | Dialogue |
| 27–30s | Super: **Ba Má nào cũng nói vậy.** | — |
| 30–36s | On the dorm stairs, Thảo forwards a clip of the door from the family Zalo group to HTP's Zalo. A reply arrives. Super: **Nên con không hỏi nữa.** | Zalo tones |
| 36–44s | Install day, the real crew. Má hovers: *"Con nhỏ này, nói hoài không nghe…"* The technician hands her a small box with a remote and a card: *"Má khỏi kéo cửa nữa nha. — Thảo"* | Dialogue |
| 44–50s | The first press. The door rises. Má laughs: *"Trời đất, êm ru!"* The technician films it on his phone | Real sound |
| 50–55s | A neighbour sweeping across the street: *"Ủa, cửa mới hả chị Tư?"* Má, chin up: *"Con Thảo bên Đài Loan làm cho đó."* | Dialogue |
| 55–60s | Taiwan. Thảo pockets the phone and heads out to her shift. End card: **Ba Má mở cửa. Con nhận tin bình an.** · HTP logo · *Làm cửa ở Cần Thơ từ 2005 · Lắp xong, Ba Má bấm thử, con coi video rồi mới trả hết · Zalo 0945 042 345* | — |

**15s cut:** the notification (0–3s) → Má presses, near-silent door (3–7s) → old door screech and *"Còn xài được mà con"* (7–11s) → end card (11–15s).
**Time-zone versions:** *7:02 · Hàn Quốc* or *Nhật*; *5:02 · Bình Dương*. The time gap is the distance, so keep it exact.

### 4.2 Key visual

A real lock-screen screenshot at 6:02 showing the alert. Headline: **Ba Má dậy rồi.** Sub: *Mỗi sáng Ba Má bấm remote mở cửa, điện thoại con báo một tin.* Footer: *Hưng Thành Phát · Cần Thơ · Zalo 0945 042 345.* This is the asset for the cheapest test (§8). It needs nothing but the week-1 sensor.

### 4.3 Skit series: *Ba Má Nào Cũng Nói Vậy* (TikTok and Reels, 15–25s, staff or family, labelled as skits)

1. **"Còn xài được mà."** The child offers to replace the taped-up 20-year-old fan, the remote kept in a plastic bag, the screeching cửa kéo. Ba Má, every time: *"Còn xài được mà."* Super: **Ba Má nào cũng nói vậy.** Last line: **Vậy thì đừng hỏi.** · Zalo 0945 042 345.
2. **"Con cọc rồi."** Video call. *"Má ơi, con đặt thay cửa cho Má rồi nha."* — *"Trời ơi, tốn tiền! Hủy đi! Cửa còn xài được!"* — *"Con cọc rồi Má."* Two beats of silence. *"…Vậy hả. Màu gì? Để Má coi."* Super: **Cọc trước, nói sau.** ⚠️ Run this one only if Dad agrees to the refund, and end on *Ba Má không chịu? Bên em hoàn cọc.* The trick works on Ba Má; the refund protects the child.
3. **"Ai làm cửa cho vậy?"** Day 1: a neighbour asks, and Má says *"Thằng Út bên Hàn làm cho đó."* Day 2: another neighbour, the same answer, louder. Day 3: Má opens the door and announces it before anyone asks. Super: **Tivi để trong nhà. Cánh cửa thì cả xóm đều thấy.**

### 4.4 Post and ad copy (hotline in the body, rubric §4b)

**A: the objection**
> Ba Má nào cũng nói: "Cửa còn xài được mà con."
> Rồi sáng nào cũng cúi xuống mở khóa, kéo cánh cửa nặng trịch lên.
>
> Hưng Thành Phát gắn motor, bình lưu điện cho cửa nhà Ba Má ở Cần Thơ, kèm một cảm biến nhỏ: mỗi sáng cửa mở, điện thoại con báo tin.
>
> Con ở xa vẫn đặt được:
> 1. Gửi video cánh cửa (có tiếng) qua Zalo. Trong giờ làm việc, 30 phút có giá.
> 2. Bên em hẹn ngày với Ba Má, lắp xong chạy thử trước mặt Ba Má.
> 3. Con coi video Ba Má bấm lần đầu rồi mới trả hết. ⚠️
>
> Zalo/gọi 0945 042 345. Hưng Thành Phát, làm cửa ở Cần Thơ từ 2005.

**B: the notification** (replaces A's first two lines)
> 6 giờ 02 sáng ở Đài Loan. Điện thoại rung: "Cửa nhà Ba Má — Đã mở."
> Là Má vừa bấm remote ở Cần Thơ. Là Ba Má dậy rồi.

**C: the street** (replaces A's first two lines)
> Tivi mua về để trong nhà. Cánh cửa thì cả xóm đều thấy.
> Sáng nào hàng xóm cũng hỏi: "Ai làm cửa cho vậy chị Tư?" Và sáng nào Má cũng được khoe con.

**The test post for the groups** (facts only; the real screenshot plus one real HTP door photo):
> Em là Hưng Thành Phát, xưởng cửa ở Bình Thủy, Cần Thơ, làm từ 2005.
> Nhiều nhà ở quê vẫn xài cửa kéo, cửa cuốn kéo tay: sáng nào Ba Má cũng cúi xuống mở khóa, kéo lên nặng trịch. Hỏi thay thì Ba Má nói "còn xài được".
> Giờ bên em gắn motor + bình lưu điện cho cửa nhà Ba Má, kèm một cảm biến nhỏ: sáng nào cửa mở, điện thoại anh chị ở xa báo "Cửa nhà Ba Má — Đã mở". Ảnh là tin báo thật trên điện thoại bên em đang thử.
> Anh chị ở xa vẫn đặt được: gửi video cánh cửa qua Zalo 0945 042 345, bên em báo giá, hẹn ngày với Ba Má, lắp xong quay video Ba Má bấm lần đầu gửi anh chị coi.
> Nhà Ba Má ở [khu vực Ba chốt] thì nhắn em nha.

### 4.5 The message for the family Zalo group

HTP sends this with every gift quote so the buyer can forward it. Siblings often split a big gift for Ba Má, and the share action here is a forward, not a post (rubric §3b).
> Mấy anh chị em ơi, mình góp tiền thay cửa cho Ba Má nha. Sáng nào Má cũng kéo cái cửa đó.
> Hưng Thành Phát (Cần Thơ, làm từ 2005) báo giá trọn gói đây: [báo giá].
> Lắp xong Ba Má bấm thử, có video gửi vô nhóm rồi mới trả hết.
> Ai góp bao nhiêu nhắn vô đây nha.

### 4.6 Homecoming banner (showroom, the last two weeks before Tết)

**Về ăn Tết, nhìn cửa nhà Ba Má nha.** · *Tin Bình An · 0945 042 345*

Nine syllables, readable from a motorbike. The showroom is on Võ Văn Kiệt, the road from the airport into the city. A child home for Tết, looking properly at the old door for the first time in a year, is exactly the Choice-before-Need moment Smith describes. ⚠️ Check the ward's rule for a banner on the shop front.

---

## 5. Where it runs, in order

1. **Organic first.** No spend, and nothing waits on the ad gates.
   - Ten Facebook groups: Vietnamese workers and families in Taiwan, Korea and Japan, and miền Tây hometown groups in Saigon and Bình Dương. Pick them for recent activity and rules that allow a story post. One post each, and every comment answered by hand.
   - HTP's Page and the staff profile (through `fb_posts.py`; nothing posts until approved).
   - TikTok for the skits and, with consent, first-press videos.
2. **Paid, only if the organic test passes, the gates in `paid-acquisition-plan.md` clear, and Dad sets the ceiling.** Meta, Vietnamese language, two cells: (a) Taiwan, Korea, Japan; (b) TP.HCM, Bình Dương, Đồng Nai. The copy names the provinces so the right people pick themselves out. ₫150.000 a day for 21 days, ₫3.150.000 in all, the same daily rate as Google Ads. Use a Messages ad only if someone answers the Page inbox within the hour; otherwise link to the shop's Zalo.
   - **What a sale can cost:** an average retail order (₫16,8M) carries about ₫3,46M gross profit at the 20,6% table margin. Scale only while ad spend per gift install stays under about ₫1,15M, a third of that. Tier A's margin isn't known; assume it can't carry paid ads and lives on organic and the quote line.
3. **The banner** (§4.6).
4. **The organic market.** After the first ten gift jobs, add a Tin Bình An line to every motorized quote, beside the bình lưu điện. The 3× plan (Phase 1, item 3) targets 50% bình attach; putting a bình in every gift job pushes the same number.

---

## 6. From post to install

1. **Post or ad → the shop's own Zalo, not the website form or the bot.**
   - `Website-HTP/components/LeadForm.tsx:20` (and `app/api/contact/route.ts:4`, `components/sections/Contact.tsx:23`) accepts only `/^0(3|5|7|8|9)\d{8}$/`, so +886, +82 and +81 numbers are rejected. Don't change the shared form before T-2026-00 closes on Sat 28/11; it would contaminate that test.
   - The bot forwards customer photos to the family group as the text "[ảnh, tệp hoặc sticker]" (`product/htp-crm/zalo-bot/bot.js:147`), so a door video sent there goes unseen.
   - The CRM itself is fine: `normalize_phone` (`store.py:51`) keeps the digits, so foreign numbers store.
2. **The child sends the door video (with sound), the address and who's at home.** Expect these between 18:00 and 23:00 VN time, after shifts end in Taiwan, Korea and Japan. The 30-minute promise covers 7:30–17:30. For evening messages, say when the price will arrive (*"trước 9 giờ sáng mai"*) and keep to it.
3. **Price, then deposit** by VietQR (under whatever deposit rule Dad sets), then HTP calls Ba Má for a date.
4. **Install, test run, first-press video to the child, balance by VietQR.** Then hand over the card and remote, share the sensor to the child, and remove HTP's access.
5. **CRM:** for the first five gift orders, put the payer's and Ba Má's details in the order note, with source "tin-binh-an". Build a separate payer field only if the campaign works.

---

## 7. Timeline (weekdays checked)

| When | What |
|---|---|
| To Fri 20 Nov | Nothing. The 3× plan's Phase 0 comes first |
| Sat 21 – Fri 27 Nov | Sensor on the showroom shutter; alert tested on a phone outside Vietnam; screenshot taken. Your two calls and Dad's four (§9) |
| Sat 28 Nov – Fri 4 Dec | Key visual from the real screenshot; skits 1 and 3; the ten group posts and one TikTok |
| Sat 5 – Fri 18 Dec | Answer, price and install the first gift jobs, filming every first press. **Fri 18 Dec: go/no-go** (§8) |
| Sat 19 Dec – Fri 22 Jan | If go: shoot *5 giờ 02* with the first family who agrees. Paid test Mon 28 Dec – Sun 17 Jan, if approved |
| Sat 23 Jan – Fri 5 Feb | Homecoming banner; "thiệp trước Tết" orders. **Tết is Sat 6 Feb** |
| After Tết | Install the card orders; Tin Bình An line on every motorized quote; next wrapper Ngày của Mẹ (Sun 9 May) |

---

## 8. Scoreboard and rules

| Measure | Definition | Rule |
|---|---|---|
| **Qualified conversation** | A Zalo or Messenger thread from someone living outside the area about a house inside it, with an address | Organic test, to Fri 18 Dec: **5 or more → make the film; 0–1 → stop or change the hook.** This judges the idea, not the channel; a channel verdict still needs 30 conversions (decision log) |
| Quotes, deposits, installs | Logged in the CRM the day the quote goes out (3× plan 0.5) | — |
| Ad spend per gift install (paid only) | Spend ÷ installs | Scale only below ~₫1,15M |
| First-press videos and consents | Videos sent; written OKs to post | Every job gets a private video |
| Tin Bình An attach on ordinary motorized quotes | Counted after Tết | Set the target after ten quotes |

The thresholds are my estimates. Change them before the test starts, not after.

---

## 9. Decisions needed

**Yours:**
1. **Un-park Tết for this campaign only,** as the gift occasion, with no install deadline. Your 14/11 answer keeps Tết off the `/lp` pages, and this doesn't touch them. If you'd rather not, launch at Ngày của Mẹ.
2. **Reach buyers outside the service area.** Decision 2026-10-21 says views outside the area are worth nothing and paid ads are geo-targeted. The reason behind it still holds: the house is inside the area, and only conversations about such a house count.

**Dad's:**
3. Will the crew motorize manual shutters HTP didn't make (tier A), and at what labour price?
4. Which device: the WiFi opener HTP already sells, or a separate read-only sensor? At what price?
5. A refunded deposit if Ba Má say no at the measuring visit.
6. The first bảo trì visit (300.000đ) included with a gift job. This is already open from Session 24.

Nothing here touches his standing rules: no referral rewards, no mass texting, no discounts.

---

## 10. From the pasted analysis: kept, sharpened, dropped

**Kept and sharpened:**
- The dormant market, narrowed from the owners to their children.
- The An Tâm smart tier: the peace of mind belongs to the child.
- The family-protector signal, which becomes the gift the street sees.
- The plumber caveat: a bình in every package, the 6-month visit, and tier C as a cheap way into homes that already have a motor.
- The old-versus-new split screen, which becomes the film's before-and-after sound.

**Dropped:**
- **Installer, broker and car-dealer referral partners.** Every version pays for introductions, which Dad has ruled out, and each one is a new relationship to run (3× plan §6, "Attention").
- **"Ultra-quiet German shutter."** HTP's models are *công nghệ Đức*, a style label, not German-made. The claim wouldn't pass the claims gate.
- **The zero-dust 6-hour retrofit guarantee.** It's a timed promise nobody has timed, and the đúng hẹn clause already shows what time promises cost. Time the crew on five jobs first.
- **Video in the bot's greeting.** Fix inbound media first (§6).
- **The street nameplate** stays optional: small, on the bottom rail, and only with the owner's OK.

---

## 11. What could go wrong

- **Shares, not sales.** This is a film people cry at and forward. Count conversations and deposits only, never views (decision 2026-10-21).
- **Ba Má refuse at the door.** The refundable deposit covers it, and the crew is told never to push. The child can also send a sibling or a neighbour round first.
- **False alarms.** No alert because the WiFi or the power is out. Tell the family at handover, put it in the FAQ, and never sell the sensor as a safety device.
- **Privacy.** HTP keeps no access to any family's account (§2).
- **Peak-season capacity.** "Thiệp trước Tết, lắp sau Tết" exists so the campaign never sells slots the crew can't fill.
- **Copycats.** Any shop can buy a sensor. None can copy films of real HTP families, and in Cần Thơ whoever says it first owns it.

---

## Sources in the repo

- `3x-plan-2026-11-13.md`: §1 baseline, §2.1 capacity, §3A bình attach, §6 risks, §8 Dad's decisions.
- `copy-rubric.md`: §2 banned words, §3b back-end extras and the forwardable message, §4b paid copy and the absence of Cần Thơ door ads on Facebook.
- `ads/lp-offer-2026-11-14.md`: §2.4 bonuses and MAGIC; §6 your 14/11 answers (Tết parked, 30 minutes, bảo trì 300.000đ, hours, service area).
- `paid-acquisition-plan.md` §9 claims register; `../htp-agency/memory.md` §3 margins, §4 Dad's rules and the content decision.
- `research/ad-library-vn-2026-08.csv` (456 rows) and `competitor-copy-teardown.md`, searched for *ba má / bố mẹ / cha mẹ / con ở xa / xa nhà / đi làm xa / biếu / hiếu thảo / báo hiếu*.
- `../product/htp-crm/pricing.py:218–224` prices; `../product/htp-crm/store.py:51`; `../product/htp-crm/zalo-bot/bot.js:147`; `Website-HTP/components/LeadForm.tsx:20`.

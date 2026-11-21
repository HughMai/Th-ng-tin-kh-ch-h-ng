# HTP copy rubric — the anti-slop gate

Every public post (Facebook, Zalo, GBP, TikTok caption) passes this before it enters
`content-machine/queue/`. Applies to Claude and to Hughie equally.

The failure this exists to prevent is not bad grammar. It is **copy that any competitor
could have posted** — fluent, on-brand, and worth nothing.

---

## 0. The one test that matters

> **Could Adoor post this exact caption about one of their jobs, changing only the address?**

If yes, it is slop. Rewrite it. Everything below is just how to reliably pass this test.

## 1. The facts gate — no facts, no draft

**Do not write a caption from photos alone.** Photos tell you what a door looks like, not
what happened. Without facts you will write adjectives, and adjectives are what every
competitor writes.

Minimum to draft: **3 concrete facts** about this specific job, at least one from the
customer's side.

| Counts as a fact | Does not count |
|---|---|
| "cửa cũ kẹt 3 năm, mở phải hai người" | "cửa chắc chắn" |
| "14 cửa sổ + 3 cửa đi, làm 3 ngày" | "công trình lớn" |
| "nhà gần sông, chủ sợ hơi muối ăn ray" | "kín nước kín gió" |
| "khách đi so 4 chỗ mới quay lại" | "khách hài lòng" |
| "lắp lúc nhà đang tô, phải che bụi" | "thi công gọn gàng" |
| "chú Tám tự vẽ mẫu hoa văn" | "thẩm mỹ cao" |

If the facts aren't there, **ask for them** — don't invent, don't pad. See §6 for how they
get collected.

## 2. Banned phrases — the market's shared vocabulary

These are true, meaningless, and used by every shop in Cần Thơ. Never use them as a
selling point. (Fine inside a specific sentence: *"nhà gần sông nên chú sợ nước tạt — bên
em đi ron kín hết khe"* uses the idea without the cliché.)

```
chắc chắn · bền đẹp · kín nước kín gió · thẩm mỹ cao · uy tín chất lượng
giá cả hợp lý · tận tâm · chuyên nghiệp · đội ngũ giàu kinh nghiệm
cam kết hài lòng · sang trọng · hiện đại · an toàn tuyệt đối
không cong vênh mối mọt · đa dạng mẫu mã
```

**Also banned: the adjective bullet list.** Three bullets of `• [tính từ] — [tính từ]` is
the single clearest tell that a machine wrote it. Facts can go in bullets. Adjectives can't.

### Banned superlatives — 19 of 24 competitors use these

```
số 1 · top 1 · hàng đầu · tốt nhất · rẻ nhất · uy tín nhất · lớn nhất
```

Measured across the sample: `hethongcua` uses 27 superlatives on a single page,
`cuacuonthudo` 18. When every shop in Vietnam declares itself number one, the claim carries
**zero information** — it is not just weak, it actively signals you're one of the crowd.

> **Rule: replace every superlative with a checkable number.**
> `đơn vị hàng đầu Cần Thơ` → `21 năm, chưa một khách nào gọi lại vì sai vật tư`

The second sentence is the only kind that can still be believed in this market, precisely
because it could be proven false.

**Also avoid `giá rẻ`** (15/24 use it) and leading with promos/discounts (16/24). That is
the race HTP has decided not to run — *"no strategic benefit to being the second-lowest
priced player"* ($100M Offers).

## 3. Say the thing only HTP can say — ranked by measured scarcity

Every post must carry **at least one** of these, and prefer the top of the list. The
"who else" column is a literal count from 24 competitor sites nationwide — full method and
evidence in [`competitor-copy-teardown.md`](competitor-copy-teardown.md).

| # | Lane | Who else claims it |
|---|---|---|
| 1 | **Lắp xong, chạy thử, ký nghiệm thu rồi mới trả tiền** | **0 / 24** |
| 2 | **Sai vật tư đền 200% — ghi trong hợp đồng** | 1 / 24 |
| 3 | **CO/CQ mỗi bộ cửa** (makes #2 checkable) | 3 / 24 |
| 4 | **Khảo sát trong ngày · 30 phút có giá qua Zalo** | quote turnaround: 0 / 24 ※ |
| 5 | **Xưởng thật** — sản xuất tại xưởng, không nhận rồi giao lại | — |
| 6 | **21 năm · 500+ công trình · chưa một khách nào gọi lại vì sai vật tư** | — |

**Lead with #1.** Pay-after-install is the single claim in the entire research that
literally nobody else in Vietnam makes, and it is the exact antidote to the customer's
documented fear (material swaps after signing). It is HTP's most under-used asset.

### ⚠️ "Khảo sát miễn phí" is weak, though not as weak as first measured

**Correction (2026-08-08):** an earlier pass reported "10 of 24 offer a free survey". That
regex also matched *miễn phí vận chuyển*, so it conflated free shipping with free survey.
The accurate split: **free survey/tư vấn 4/24 · free shipping 8/24 sites (34 ads)**.

So a free survey is a mild differentiator, not a strong one — and still far too weak to
carry a hook while the guarantee stack sits unused.

**※ Be precise about which speed you claim.** No competitor names a **survey or quote
turnaround** — that lane is genuinely open, so sell *"24 giờ có báo giá"* / *"30 phút qua
Zalo"*. But **same-day install is already claimed** in paid (`Cửa Cuốn Đà Lạt — "LẮP NHANH
TRONG NGÀY"`), so don't present that as unique.

### 🔴 Write repair copy first — but put it on the right channel

Repair is the highest-intent, fastest-cash segment in `client-acquisition-sprint.md`, and
it is where pain hooks work. The one repair advertiser found on Facebook writes
*"NHANH CHÓNG - UY TÍN - CHẤT LƯỢNG"* — three banned words in a row, and it leads the
category by default. **The copy lane is wide open.**

**But the channel is not Facebook.** Repair is a *search* behaviour — a door breaks and the
owner Googles it; nobody browses a feed looking for a repairman. The evidence:

| | Facebook | Google |
|---|---|---|
| repair (`sửa cửa cuốn`) | ~26 ads nationally | `thosuacua.com` alone runs **98** |
| Cần Thơ door advertisers | **0** | **Adoor: 37** |

Write repair copy for **Google Ads + GBP**. Write new-install and proof content for
**Facebook**, where Cần Thơ is uncontested.

### Don't hook on the MITADOOR badge

`Mitadoor` returns **~3 ads nationally**; `Austdoor` returns ~58 with 27 active dealers.
The authorised-dealer badge is a **trust** signal to include, not a **demand** signal to
lead with. "Austdoor" is the brand name buyers actually search.

### Beating Adoor — the one advertiser taking HTP's search intent

Adoor is **ACORP GROUP VIỆT NAM**, a national brand (*"chi nhánh 3 miền Bắc Trung Nam"*),
not a Cần Thơ shop. All 36 of its live Google creatives were read
([teardown](competitor-copy-teardown.md#adoor-teardown--all-36-live-google-creatives)).
Don't fight on budget or breadth. Fight where a national advertiser structurally can't follow:

| Their weakness | HTP's counter |
|---|---|
| Copy is auto-generated: *"Giá chỉ B. Dịch vụ hạng A. Chăm sóc hạng A."* — repeated across ads | Any real human sentence beats it |
| **Zero local proof** in 36 creatives — all *"toàn quốc"* | The address, the xưởng, the family, 21 năm ở Cần Thơ |
| *"Bảo hành trọn đời"* but **no** đền 200%, no CO/CQ, no pay-after-install | The full guarantee stack — checkable, in writing |
| Rolling discounts (10%, 15%, *"trong tháng này"*) train buyers to wait | Never discount; sell certainty instead |

⚠️ **They advertise for dealers** — *"Báo giá cửa Slim cho Đại Lý"* + *"chiết khấu lên đến
XX% giá trị đơn hàng"*. Dealers are ~70% of HTP revenue and are under active national
attack. Dealer-facing copy is not optional.

### Market price anchor for bảo trì

Austdoor is already selling maintenance at **324k** (*"BẢO DƯỠNG CỬA CUỐN CHỈ 324K"*). HTP's
`bảo trì định kỳ` is still listed as *planned* — the offer is validated and priced by the
manufacturer already.

Two more near-open lanes worth taking: **bảo trì định kỳ** (2/24) and **hợp đồng rõ ràng**
(2/24).

### The full claims map — 24 websites + 456 ads

| Claim | Sites /24 | Ads /456 | Verdict for HTP |
|---|---|---|---|
| `chính hãng` | **18** | 23 | **Table stakes — say it.** HTP is an authorised MITADOOR dealer and doesn't state it in copy |
| `bảo hành 5 năm+` | **12** | 1 | **Table stakes — name the years.** Silence reads as weakness |
| `24/7 · 24/24` | 12 | 12 | Don't match — 6–7 person crew, don't promise what breaks |
| `ISO / chứng nhận` | 9 | 1 | HTP's CO/CQ is stronger *and* rarer (3/24) |
| `giá tốt nhất / rẻ nhất` | 9 | 8 | **Never** — the race HTP declined |
| `miễn phí vận chuyển` | 8 | **34** | Most common claim in ads. HTP already does free travel nội thành — start saying it |
| `miễn phí khảo sát/tư vấn` | 4 | 2 | Mild differentiator |
| `cam kết đúng hẹn` | **4** | **0** | ⬅ see below |
| `bảo trì định kỳ` | 3 | 1 | Near-open (Austdoor sells it at 324k) |
| `CO/CQ` | 3 | 0 | HTP has it; almost nobody else says it |
| `1 đổi 1` | 1 | 3 | — |
| `hoàn tiền` | 0 | 1 | — |
| **`đền / bồi thường`** | **0** | **0** | **HTP's 200% is unique across the entire corpus** |
| **`lắp xong mới thanh toán`** | **0** | 19※ | **Unique in the category** |

**※ The most useful number in this table.** Nineteen ads use *"kiểm tra rồi mới thanh toán"* —
but all for **physical goods COD**, never for installation. So Vietnamese buyers *already
understand and trust the concept*, while **no door company applies it**. Instantly
understood **and** uncontested: the rarest combination an offer can have.

## 🏆 The move that wins — the 3 ĐÚNG stack

The customer's documented fears (`.agents/product-marketing.md`) are: materials swapped,
**install runs late**, supplier goes quiet after quoting. HTP covers fear #1 and nothing else.

`cam kết đúng hẹn` appears on **4 of 24 sites and 0 of 456 ads — and not one attaches a
penalty.** A date promise with money behind it is the single largest unclaimed guarantee in
this market.

Per *$100M Offers*: reverse the specific risk, make it checkable, and **name the offer**.

> ### 3 ĐÚNG — bên em cam kết bằng văn bản
> 1. **ĐÚNG VẬT TƯ** — sai vật liệu so với hợp đồng, đền 200%. CO/CQ mỗi bộ cửa. *(have)*
> 2. **ĐÚNG HẸN** — trễ ngày hẹn lắp, bên em tự giảm giá. *(new — nobody claims this)*
> 3. **ĐÚNG TIỀN** — lắp xong, chạy thử, ký nghiệm thu rồi mới trả tiền. *(have)*

Three legs, each falsifiable, each a fear reversed, one repeatable name. Adoor answers this
with *"Giá chỉ B. Dịch vụ hạng A."*

⚠️ **Leg 2 is a real financial commitment — scope it before publishing.** Fabrication is
~1 week powder-coated / ~3 days uncoated, and suppliers slip. Recommended: the clock starts
at the confirmed install date (after materials land), the penalty is capped, and force
majeure is excluded. It only works because the CRM already tracks promised dates — do not
promise it before the ops side can hold it.

### Numbers to match or beat

- **Warranty: market standard is 5 năm** (of 12 sites stating terms: 5 năm ×11, 10 năm ×5,
  2 năm ×5). State the term explicitly — silence reads as weakness.
- **18 of 24 publish giá/m².** HTP doesn't. That is a deliberate choice that costs the
  comparison click. Ranges in the teardown; the "giá từ …đ/m²" middle path is still Dad's
  unresolved call.

A post using none of these lanes is a post that could belong to anyone.

## 3b. Two offers that need copy — the gift and the check-up

Added 2026-08-09, from a Hormozi *Scale or Fail* teardown. Both obey one rule:
**give away the thing whose perceived value is furthest above its cost to deliver.** For a
~15%-blended-margin fabricator that means giving away **labour hours, never steel**. A free
door costs real money; a thợ's half-hour on a route he is already driving does not. Copy
that gives away margin is copy that loses money — this section exists to keep the two apart.

### Offer A — the referral gift

The program itself is specified in [`referral-program.md`](referral-program.md), which owns
who refers, when they're asked, and what it costs. **This section owns only how it is
written.** The reward there is already a free bảo trì visit; these are the copy rules that
make it land.

| Rule | Why |
|---|---|
| **Name the contents.** Not *"một lần bảo trì miễn phí"* → *"vệ sinh ray, tra dầu, chỉnh lò xo, kiểm tra remote và bình lưu điện"* | "Bảo trì" is an abstraction; the list is a picture of a person working in your house. Same cost, several times the perceived value — the entire mechanism of this section |
| **State a đồng value only once HTP sells bảo trì at that price.** | Austdoor already prices bảo dưỡng at **324k** (§3), so the anchor exists in the market — but quoting a competitor's number for HTP's gift is a claim HTP can't stand behind. Price the service, then say the number |
| **Friend first, referrer second** — what their người quen gets, then what they get | The referrer is doing a favour, not collecting a bounty. Copy that leads with the reward makes them feel paid to sell |
| **Register: cảm ơn, never ưu đãi.** Banned in referral copy: `ưu đãi`, `khuyến mãi`, `tặng ngay`, `chương trình hấp dẫn` | Promo register turns a thank-you into a sales push and makes the referrer look like an agent to their own friend |
| **The deliverable is the forwardable Zalo message**, not the post | The share action in this market is a forward. A beautiful post nobody can forward does nothing — script already drafted in `referral-program.md` |
| Facts gate (§1) still applies | A referral post with no job in it is still slop |

⚠️ **This is not a discount and must never read as one.** §2 rules out promo-led copy, and
that rule holds: a gift handed over *after* the job is installed and paid is not a price
cut. A discount offered *before* payment trains the buyer to wait for the next one — that
is precisely Adoor's 10% / 15% / *"trong tháng này"* treadmill. **Keep every giveaway on the
back end of the transaction.**

### Offer B — kiểm tra cửa (the free check-up)

**This is not khảo sát.** Khảo sát is pre-sale measurement for a door HTP is about to sell,
4/24 competitors offer it, and §3 already grades it as weak. This is a **diagnostic on a
door HTP did not sell** — the repair lane, which the teardown found nearly empty on
Facebook (~26 ads nationally) and which `client-acquisition-sprint.md` names as the fastest
cash in the business.

| | Khảo sát miễn phí | **Kiểm tra cửa** |
|---|---|---|
| Whose door | One that doesn't exist yet | The one already on their house |
| Customer state | Building, comparing prices | Something is wrong, or they fear it will be |
| Who else offers it | 4 / 24 | Not found in the corpus |
| Output | A báo giá | **A phiếu kiểm tra — written, photographed, handed over** |

**The phiếu is the whole offer.** A free look costs nothing and is worth nothing; a written
report with photos is an artifact the customer keeps, shows their spouse, and cannot get
from anyone else in Cần Thơ. Check and record, at minimum: **ray, lá cửa, trục cuốn, mô tơ,
lò xo, bình lưu điện, remote, công tắc.**

Copy rules:

| Rule | Why |
|---|---|
| **Channel: Google Ads + GBP. Not Facebook.** | Repair is search behaviour (§3) — nobody browses a feed for a repairman |
| **Hook on the symptom, never on the word "miễn phí"** — *"Cửa kéo lên nghe rột rột?"* not *"Kiểm tra cửa MIỄN PHÍ!"* | `miễn phí` is the single most common claim in Vietnamese door ads (34/456). Free is the terms, not the hook. The two competitors in 24 who write to a human are both repair shops leading with pain |
| **Name the duration** — *"15 phút"* | Removes the real objection, which is not money but "how long is this man in my house" |
| **End the phiếu with one named next step and a price for it** | Otherwise this is a free-quote farm that converts nothing. The check-up is the diagnosis; the fix is the sale |
| **Say what happens when nothing is wrong** — *"cửa còn tốt, bên em nói thẳng, không vẽ việc"* | This is `tư vấn không upsell` (product-marketing) made checkable, and it is the fear every repair customer actually has |

Two loops worth noting: a check-up puts a thợ back inside a past customer's home, which is
referral trigger #3 in `referral-program.md`; and a phiếu with a photo of a failed ray is
exactly the fact-carrying material §1 demands and §6 struggles to collect.

⚠️ **Gated by capacity, not by copy.** A 6–7 person crew doing free 15-minute visits across
the Mekong is the failure mode — this launches nội thành Cần Thơ only, and only once the
CRM can book it. Do not publish ahead of ops, same as leg 2 of the 3 ĐÚNG stack.

## 4. The hook — first line earns the rest

Per [`references/hormozi/playbook-hooks.md`](../references/hormozi/playbook-hooks.md): name
the **WHO** or the **PAIN** in line one. Additionally, for HTP:

- The hook must be **falsifiable** — a specific claim that could be checked, not a mood.
- No rhetorical questions that answer themselves (*"Bạn muốn cửa đẹp không?"*).
- Địa danh in line 1 or 2 — Cần Thơ people share posts about their own neighbourhood.

| Weak (mood) | Strong (specific) |
|---|---|
| "Xây nhà tới khúc chọn cửa là rối nhất" | "Nhà chú Tám ở Ô Môn có 14 cửa sổ — bên em làm 3 ngày" |
| "Cửa cuốn nhà anh vừa hoàn thiện" | "Cửa cũ kẹt 3 năm, mở phải hai người. Thay xong trong 1 buổi." |

### The market's biggest gap: nobody writes a headline

18 of the 24 sites researched open with the identical SEO formula —
`[Báo Giá] + [sản phẩm] + [thương hiệu] + [Chính Hãng/Giá Rẻ] + [2026] + | [công ty]`.
Those are search strings, not arguments. **The entire market optimises for Google and
writes nothing for the person reading.**

Exactly two of 24 open with a hook aimed at a human — and both are **repair** businesses,
where the customer arrives already in pain:

- `thosuacua`: **"Cửa kẹt? Cửa hỏng? Gọi…"**
- `vuacuacuon`: **"Sửa Cửa Cuốn 24/24 | Thợ Giỏi, Có Mặt Nhanh"**

Two lessons. First, writing one real sentence to a human is a competitive act here — the
bar is on the floor. Second, **the repair segment is where pain hooks work**, which is the
same segment the sprint doc names as fastest cash. Repair copy should lead with the
breakdown; new-install copy should lead with the fear of being cheated.

## 4b. Paid copy — different rules from organic

From the Ad Library sweep of 340 active Vietnamese door ads
([teardown Part 2](competitor-copy-teardown.md#part-2--paid-copy-facebook-ad-library-sweep)):

- **Put the hotline in the ad body.** 208/340 do it. VN buyers tap a number, not a button.
- **Only 4% of door ads state a warranty** (14/340) vs 20/24 websites. The category strips
  trust out of paid copy and leads with discount + price. **That inversion is the opening:**
  an ad built on đền 200% / lắp xong mới trả tiền would not resemble any other door ad in
  the feed.
- **Don't copy the clearance style** (`XẢ KHO`, `GIẢM SỐC`, bold-unicode). It is the
  accessory dropshippers' register — 26% of "cửa cuốn" ad spend in Vietnam is people
  selling CR2032 batteries and remotes, and sounding like them cheapens a 21-year fabricator.
- **No door business in Cần Thơ is running Facebook ads at all** (2 Cần Thơ ads in 340,
  neither a door company). Uncontested auction when HTP is ready — still gated behind
  20+ Google reviews per `growth-plan.md`.

Benchmark hook to beat, the best in the entire paid sample — and it's from a smart-switch
seller, not a single fabricator managed better:

> **"⚠ Vĩnh biệt nỗi lo mất chìa khóa cửa cuốn."**

## 5. Structure

- **Vietnamese only**, family-shop register (*bên em*, *anh/chị*) — match `social-pack.md`.
- **No prices.** Giá theo kích thước → nhắn/gọi. *Exception:* a **gift or a fixed service**
  may state its value once HTP itself sells it at that price (§3b) — the rule exists because
  door prices vary by size, not to hide numbers.
- 80–150 words for Facebook. Zalo shorter.
- Ends with the NAP block + hashtags (see `social-pack.md`).
- One idea per post. A post about a nhôm kính job is not also a dealer recruitment ad.

## 6. Where facts come from — the Hermes intake

The gate above fails closed: with no facts there is no post. So facts must be collected at
the job, not reconstructed later.

**Channel: Hermes on Telegram** ([`agents/hermes/hermes.py`](../agents/hermes/hermes.py)) —
already running, already on everyone's phone, no CRM work needed.

The ask, once per finished job, from whoever was there:

```
Xong nhà nào? (tên/khu vực)
Cửa gì, bao nhiêu bộ?
Khách gặp vấn đề gì trước khi gọi bên em?
Có gì khó/lạ ở công trình này không?
+ 3 ảnh sau khi dọn
```

Sixty seconds. That is the entire difference between an archive of job files and an archive
of marketing. Hermes' job is **capture and store** — not to write the caption. A fast model
writing Vietnamese sales prose produces more template-speak, not less; drafting stays here.

---

## Worked example — the 2026-08-07 Ô Môn post, graded

What actually went out:

> Xây nhà tới khúc chọn cửa là rối nhất — cửa nào kín nước, cửa nào chịu nắng… 🤔
> […] Bên em làm:
> • Nhôm hệ chắc, kính an toàn — **kín nước kín gió, không cong vênh mối mọt**
> • Cửa sổ kèm khung bảo vệ, vừa thoáng sáng vừa an tâm
> • Đo đạc, gia công, lắp đặt trọn gói + bảo hành đầy đủ

| Check | Result |
|---|---|
| Could Adoor post this? | **Yes** — fails the only test that matters |
| Facts about this job | **0** — address only |
| Banned phrases | 3 (`kín nước kín gió`, `không cong vênh mối mọt`, adjective bullet list) |
| HTP-only lane used | **none** of the 5 |
| Hook falsifiable | No — a mood, not a claim |

It is fluent, correctly formatted, on-voice, obeys every rule in `social-pack.md` — and it
is still slop, because it contains no information. **Format compliance is not quality.**
That is the trap this rubric exists to catch.

With three facts from the van it would have been a different post — and no better writer
was required, only better input.

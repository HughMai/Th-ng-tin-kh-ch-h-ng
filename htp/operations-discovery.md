# HTP Operations Discovery — A-to-Z Interview Guide

**Purpose:** Fully understand how Hưng Thành Phát actually operates, end to end, so you can automate the highest-leverage parts with AI.
**How to use:** This is a field guide, not a form. Sit with Mom/Dad and staff, walk the whole order lifecycle, and take notes *in their words*. Each section ends with an **🤖 Automation lens** — the moment you hear pain, tag it. Don't design solutions during discovery; just map and mark.

> Business = Hưng Thành Phát (HTP). Products: **Cửa Cuốn** (roller shutters), **Cửa Kéo** (sliding/pull doors), **Cửa Nhôm Kính** (aluminium-glass doors). Customer tiers: **KH** (retail) and **ĐL** (dealer/distributor), different pricing. Current tooling: staff quoting form (index.html) → Báo Giá in Google Sheets → Excel.

---

## 0. Start here — the 5 questions if you only have 30 minutes

1. Walk me through **one order start to finish** — from the moment a customer first contacts us to the day we get paid in full. Who touches it at each step?
2. Where does the process **get stuck or slow** most often? What's the thing everyone complains about?
3. What do we do **the same way over and over** every single day? (Repetition = automation candidate.)
4. What only **you (Mom/Dad)** know — that if you were away for a month, nobody could do?
5. If you could wave a wand and make **one task disappear**, what would it be?

Everything below is the deep version of these five.

---

## 1. Business model & economics — the money map

- How does the business make money — sale, install, or both? Do we mark up materials, charge for labour, or bundle?
- Roughly what's the **monthly revenue**, and what split comes from Cửa Cuốn vs Cửa Kéo vs Cửa Nhôm Kính?
- What split comes from **KH (retail)** vs **ĐL (dealers)**?
- What's the rough **gross margin** on a typical door — after materials and labour, what's left?
- What's the **average order value**? Biggest order ever? Smallest job we'll still take?
- How many orders/quotes do we do per **week / month**?
- Is the business **seasonal**? Which months are busy, which are dead, and why (Tết, weather, construction cycles)?
- What does a **good month vs a bad month** look like — in orders, not just cash?
- Who are our **competitors**, and why do customers pick us over them (price, speed, quality, trust, location)?

**🤖 Automation lens:** If nobody can answer the revenue split or margin without digging through Excel, that's a *reporting/dashboard* opportunity. If pricing/margin lives only in Dad's head, that's a *knowledge-capture* opportunity.

---

## 2. Products, specs & pricing

- List every product line and the **variants** within each (motor vs manual roller, door sizes, materials, colours, grades).
- For each product: what **inputs** decide the price? (width × height, material grade, motor brand, number of slats, accessories, glass type…)
- How is a price **calculated** today — formula, price list, or gut/experience?
- Where does the **price list** live, and how often does it change? Who updates it when material costs move?
- What's the difference between **KH pricing and ĐL pricing** — flat discount %, tiered, negotiated per dealer?
- Do we give **discounts**? Who's allowed to, and how much? Is it consistent or ad-hoc?
- What **accessories / add-ons** get attached (remotes, locks, backup battery, rails, motors) and how are they priced?
- What's the **warranty** offered per product, and does that change the price?
- How do we handle **custom / non-standard** jobs that don't fit the price list?

**🤖 Automation lens:** This is the core of quoting automation. If price = a formula on measurable inputs, an AI/quote tool can generate Báo Giá instantly and consistently — killing errors and speeding response. Capture every pricing rule here.

---

## 3. Where customers come from — lead gen & marketing

- How do customers **find us**? Rank the channels: walk-in, referrals, phone, Zalo, Facebook, Google, signboard, existing dealers, repeat customers.
- Roughly what **% of new business** comes from each channel?
- Do we do any **advertising**? Where, how much, and does it work?
- What's our **Google Business Profile / Facebook page** situation — active, reviews coming in, who manages it?
- When someone messages on **Zalo/Facebook**, who replies, and **how fast**? What happens after hours / during install jobs?
- How many inquiries turn into **quotes**, and how many quotes turn into **orders** (rough conversion)?
- Do we ever **lose a customer because we replied too slowly** or forgot to follow up?
- Do we ask happy customers for **referrals or reviews**? How?

**🤖 Automation lens:** Speed-to-lead + follow-up. This is your home turf. If replies to Zalo/Facebook are slow or dropped when staff are on-site, an auto-responder / follow-up sequence is high leverage. Slow first response + no follow-up = lost jobs you can measure.

---

## 4. The sales & quoting flow — inquiry → Báo Giá → deposit

Walk this step by step; this is where the current tool lives.

- A customer inquires. **What info do we ask for** first? (product, size, location, budget?)
- Do we need a **site visit / measurement** before quoting? Who goes, how is it scheduled, how long does it take?
- Who **builds the Báo Giá**, using what (the form, Excel, by hand)? How long does it take per quote?
- How is the quote **sent** to the customer — printed, Zalo photo, PDF, email?
- What happens **after** we send it — do we follow up? When? Who tracks pending quotes?
- How much **back-and-forth / negotiation** happens before a yes?
- When they say yes, how do we take a **deposit** — how much %, paid how (cash, transfer, Zalo Pay)?
- Where do we **record the confirmed order** so production knows to start?
- How often do quotes have **errors** (wrong price, wrong size) and what happens when they do?

**🤖 Automation lens:** Two big ones. (1) *Quote generation* — auto-fill Báo Giá from inputs. (2) *Quote follow-up* — nobody tracks pending quotes = money left on the table. A simple "sent quote → auto-reminder in 2 days" flow could lift conversion.

---

## 5. Order intake & production / manufacturing

- Once an order is confirmed, **how does production find out** — verbal, paper slip, Zalo message, spreadsheet?
- What are the **steps to build** each product type, and how long does each take?
- Do we **manufacture in-house, assemble, or outsource** any part? What exactly?
- How is the **production queue** managed — first-in-first-out, by promised date, by who shouts loudest?
- How do we track **which orders are in progress vs done**? Is there a board, sheet, or is it in someone's head?
- What causes **delays** in production most often (materials, labour, machine, rework)?
- How do we know we have the **materials** to start a job? (→ links to Section 6.)
- What's the **defect / rework rate**, and how do we catch quality problems?

**🤖 Automation lens:** Order tracking. If production status lives in someone's head or scattered Zalo messages, a shared order-status board (even a simple one) removes "where's my door?" chaos and lets customers get automatic updates.

---

## 6. Suppliers, procurement, materials & inventory

- What are the **main raw materials** (aluminium, slats, motors, glass, rails, locks, remotes) and who supplies each?
- How many **key suppliers**, and how dependent are we on any single one?
- How do we **order materials** — phone, Zalo, standing order? Who decides when to reorder?
- What are typical **lead times** from supplier, and how often do late materials delay a job?
- Do we hold **inventory / stock**, or buy per-order? How do we know what's in stock?
- How do we **track stock** today — count by eye, notebook, spreadsheet, nothing?
- Have we ever **started a job then run out** of a part? How often?
- How do **material price changes** flow into our quotes? (→ links to Section 2 pricing.)

**🤖 Automation lens:** Inventory + reorder alerts. If stock is tracked by eye, low-stock surprises stall production. Even a lightweight stock sheet with reorder thresholds is leverage. Also: material-price changes auto-updating the quote price list.

---

## 7. Installation, delivery & scheduling

- Who does **installs** — in-house team(s), subcontractors, how many people?
- How are installs **scheduled and assigned** — calendar, whiteboard, Dad's phone?
- How far do we **travel**? Do we route multiple jobs in a day?
- How long does a typical **install take** per product?
- How does the customer know **when we're coming**? Do we confirm/remind them?
- What goes **wrong on-site** most often (wrong measurement, access, missing part, customer not home)?
- Who **signs off** the job as complete, and how is that recorded?
- How is the **final payment** collected — on-site, after, transfer?

**🤖 Automation lens:** Scheduling + customer reminders. Auto "we're installing tomorrow at 9am" reminders cut no-shows. If scheduling is in one person's head, a shared calendar removes the single point of failure.

---

## 8. After-sales — warranty, service, complaints, reviews

- What's the **warranty** per product, and how do customers claim it?
- How often do we get **service / repair callbacks**, and for what?
- How are **complaints** handled today — who, how fast, recorded anywhere?
- Do we do **preventive maintenance** or only fix when it breaks?
- Do we **stay in touch** with past customers at all (a year later, "how's the door")?
- How do we handle **Google/Facebook reviews** — do we reply? (Note: `/htp-review` already drafts these.)
- Do repeat customers or their **referrals** come back to us? How do we know?

**🤖 Automation lens:** Retention + reviews + reactivation. Past customers are the cheapest next sale. A "6-month check-in" or "ask for a review after install" flow is easy leverage. Review replies are already semi-automated.

---

## 9. Money — invoicing, payments, receivables, books, tax

- How do we **invoice** — do we even issue formal invoices, or just Báo Giá + receipt?
- How do customers **pay** — cash, bank transfer, Zalo Pay, on credit? What's the mix?
- **Deposits:** standard %? When taken, when is the balance due?
- **Dealers (ĐL):** do they buy on **credit / net terms**? How much is owed to us right now (receivables)?
- How do we **track who owes us money**, and who chases it? How often do we get burned by late/non-payment?
- How is **bookkeeping** done — notebook, Excel, accountant, software?
- How do we know if a **specific job made money** vs lost money?
- **Tax / hoá đơn (VAT invoices):** who handles it, how much is manual?

**🤖 Automation lens:** Receivables tracking is often the quiet money-leak — especially dealer credit. An auto "you owe X, due Y" reminder and a live receivables list can recover real cash. Job-level profitability reporting turns Excel into decisions.

---

## 10. People, roles & communication

- List **everyone** who works here and **what they actually do** (title ≠ real job).
- Who is the **bottleneck** — the person every decision or task waits on?
- How do staff **communicate** internally — in person, Zalo group, phone, paper?
- What happens when **Mom or Dad is away** — what stalls?
- Who handles the **phone / Zalo / Facebook** during the day? What gets missed when they're busy?
- What tasks are **pure repetition** that a person does daily/weekly? (List them all — this is gold.)
- Where do **mistakes** happen because of miscommunication or handoffs?
- What's **written down** vs what lives only in someone's memory?

**🤖 Automation lens:** Every "only Mom knows" and every daily repetitive task is a candidate. The bottleneck person is where automation frees the most time. Capture tribal knowledge before automating it.

---

## 11. Customers & relationships

- Who's our **ideal customer** — the one we wish we had more of?
- How many customers are **one-time** vs **repeat**? Which product drives repeats?
- For **dealers (ĐL):** how many, how often do they order, how are those relationships managed? Who's our biggest dealer and what % of revenue is them (concentration risk)?
- Do we have a **customer list / contact database** anywhere, or is it scattered across Zalo/phones/paper?
- Do we know a customer's **history** when they come back, or do we start from scratch each time?
- What makes customers **trust us / stay** — and what makes them leave?

**🤖 Automation lens:** A simple CRM / customer list is foundational. If contacts are scattered, no follow-up, retention, or reactivation automation is possible until they're in one place. This may be step zero.

---

## 12. Tools, data & where information lives

- List **every tool/system** in use: the quoting form, Google Sheets, Excel, Zalo, Facebook, phone notes, paper books, calculator.
- For each: what's it used for, who uses it, and does it **talk to** anything else or is it an island?
- What's **digital** vs **paper** vs **verbal**?
- Where is the **single source of truth** for: prices, orders, customers, stock, money — or is there none?
- What data do we **re-type** from one place into another? (Double entry = automation candidate.)
- What's the **internet / device** situation — smartphones, computers, wifi at the workshop?
- What have we **tried before** to organise this that didn't stick, and why?

**🤖 Automation lens:** Re-typing data between systems is the clearest automation signal there is. Islands of data (form → Sheet → Excel → Zalo) are integration opportunities. Note device/internet reality — solutions must fit how staff actually work.

---

## 13. The owner's head — tribal knowledge & bottlenecks

- What decisions **only Mom/Dad** can make? (pricing edge cases, discounts, supplier choice, hiring)
- What do you know from **20 years of experience** that you've never written down?
- What are you **spending time on that you hate** or that's beneath your skill?
- If the business had to run **without you for a month**, what breaks first?
- What have you **always wanted to fix** but never had time for?
- What are you **afraid** automation/change might break or lose?

**🤖 Automation lens:** This section protects you. Automate the repetitive and the rules-based; *keep humans* on judgment, relationships, and trust. Documenting tribal knowledge is often the real first win — and it de-risks the parents' eventual step-back.

---

## 14. Synthesis — turning answers into an automation build list

After the interview, score each candidate you tagged. Build the highest score first.

| Candidate (what you'd automate) | Frequency (daily=5…rare=1) | Time saved / occurrence | Pain level (1–5) | AI/automation fit (1–5) | Score (F×T×P×Fit) |
|---|---|---|---|---|---|
| e.g. Auto-generate Báo Giá | | | | | |
| e.g. Quote follow-up reminders | | | | | |
| e.g. Order status tracking | | | | | |
| e.g. Zalo/FB speed-to-lead reply | | | | | |
| e.g. Dealer receivables reminders | | | | | |
| e.g. Stock reorder alerts | | | | | |
| e.g. Customer list / CRM | | | | | |

**Rules for picking the first build:**
1. **Start where it hurts + repeats.** High frequency × high pain beats "cool."
2. **One well-built automation > five half-done.** Ship one, prove time saved, then next.
3. **Don't automate a mess** — if a process is broken/undocumented, fix/document it first (Section 13).
4. **Fit reality** — it has to work on the phones and habits staff already use (Zalo, Excel), or it won't stick.
5. **Measure the before.** Time the manual task now so you can prove the win later.

---

### First-pass hypotheses (validate against real answers — don't assume)

Based on what the AIOS already knows, the likely top bets — **in priority order, pending your interview**:
1. **Quote automation** — Báo Giá generation from inputs (the form is already halfway there).
2. **Quote follow-up** — nobody tracks pending quotes; conversion leak.
3. **Speed-to-lead on Zalo/Facebook** — slow/dropped replies when staff are on-site.
4. **Order status tracking** — kill the "where's my door?" chaos.
5. **Dealer receivables reminders** — quiet cash leak on ĐL credit.

Confirm or kill each with the questions above before building anything.

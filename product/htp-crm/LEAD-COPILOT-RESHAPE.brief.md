# ARCHITECTURAL BRIEF: Reshaping the Lead Response & Copilot System

## Objective
Pivot away from building an uncalibrated autonomous AI salesperson bot. Instead, build a human-in-the-loop lead response system that guarantees every inbound lead is called back within 5–15 minutes, equipped with an AI copilot that drafts quotes using `pricing.py` and logs the gap between the catalog table price and Ba's actual charged price.

---

## The Verdict & Context (Input from Hughie & 5-Agent Council)

> **THE VERDICT: RESHAPE (Confidence: high)**
> 
> **The call in one line:** Don't build an AI salesperson yet. Build the system that makes sure a person calls every lead back, with an AI copilot that drafts replies and records the gap between Ba's price and the table price.
> 
> **Why:** The engine design is sound: the LLM reads the chat and Python does the maths, so the shadow week effectively becomes a log of open quotes and of how Ba prices. The plan speeds up the step that already works: the catalog already reaches a lead in 90 seconds, while 7 leads were never called. A bot that promises "gọi trong ít phút" with nobody to make the call loses the customer faster than silence would. The answer is to build the person-behind-the-bot loop first and add the copilot on top. Auto-send comes later, and only once the data earns it.
> 
> **Biggest risk:** The bot makes promises nobody keeps. Its 16,58 triệu "trọn gói" is really about 18,23 triệu, because VAT is on by default and was applied on 91 of 110 quotes. It promises a call in minutes at 9:52 pm and books surveys nobody confirms. All of this would come from a burner account that can't see the family's replies, so the 4-hour pause when a human steps in can never trigger.
> 
> **Biggest upside:** It turns Ba's pricing judgment into data. Every draft Ba corrects pairs the table price with the real one. That calibrates `pricing.py`, which is what the planned sales coordinator needs after Tết and what any future auto-quote would need.
> 
> **Money read:** Average order is ~16,8M. At ~9 leads a month and an assumed 15% close rate, about 22M a month of revenue is being lost to leads nobody calls, and a 5-minute rule fixes that for free. At this volume, a 15-second bot adds almost nothing over 5 minutes. It only pays off near the 100-leads-a-month target. Running costs don't matter: under $2 a month in tokens and 2,5M VND a year for Zalo OA. The first money comes from calling the 7 open leads this week. Hughie can ship the reshaped first version in 3–5 days.
> 
> **The cheapest 48-hour test:** The riskiest assumption is that a fast reply converts when someone follows up. Name one lead owner, call the 7 open leads, and for 48 hours have a person answer every inbound message within 5 minutes. Log the count, the question asked, and whether a survey got booked. Alongside that, show Ba 20 of the price comparisons already run and ask which rule explains the discount (builder or homeowner, haggling, or rounding).
> 
> **Four Gated Steps:**
> 1. **Make sure someone calls back (days).** One owner and one phone. In the CRM, a list of open leads showing age and quoted or not. A re-alert every 5 minutes until someone acknowledges, then a Telegram ping to Hughie at 15 minutes. Forward the actual photos instead of "[ảnh, tệp hoặc sticker]".
> 2. **Copilot that drafts, a person sends.** The LLM extracts sizes, `pricing.py` computes, and the draft goes to the CRM lead page or the owner's 1:1 chat. It never goes to a group, which keeps the no-VND rule. Mẹ or Ba sends it from the shop's own Zalo. Log the draft price against the price actually sent.
> 3. **Calibrate the table first.** Before any automatic quote, `pricing.py`'s retail prices have to match what Ba actually charges.
> 4. **Official channels only, and only once there's volume.** Use the Zalo OA that's already in the code, plus Meta once a Messages campaign is funded. Auto-send only for an intent where 30 drafts in a row went out unedited. AI never sends from the burner.
> 
> **Non-negotiable Rules & Fixes:**
> - Quote reply: Range with VAT and UPS (lưu điện) option where applicable, labelled "giá tham khảo, chốt sau khảo sát", NEVER "trọn gói". Time handoff ("7h30 sáng mai [tên] gọi chị").
> - Price gap: Retail prices Ba actually charged sat a median 5% (cửa cuốn) and 11% (cửa kéo) below `pricing.py`, and only 35% were within ±5%. Must log and calibrate.
> - Locked rules: NO VND amounts in Zalo groups. Warranty terms MUST NOT be stated publicly. No VietQR references (dropped in commit fa86fb9). "3 ĐÚNG" includes "Giá chốt không phát sinh".
> - Security: Order-status lookup by typed phone number must be dropped or restricted (prevent strangers reading orders).
> - Simplify: District question ("anh/chị ở quận nào?") instead of Haversine radius. Drop Vision pre-tagging and Instagram.

---

## Technical Environment (HTP CRM)
- **App Stack:** FastAPI (Python 3.12), SQLite (WAL mode, `./data/htp.db`), vanilla HTML/Tailwind CSS, no npm build step.
- **Key Modules in `product/htp-crm`:**
  - `app.py`: FastAPI routes, auth session cookies, lead webhooks (`/yeu-cau`, `/api/lead`).
  - `store.py`: SQLite schema, customer/lead records (`customers` table with `stage='lead'|'customer'`), reminders, activity touches.
  - `pricing.py`: Authoritative catalog pricing engine (`door_retail_price`, `cuacuon_price`, `cuakeo_price`, `phu_kien_nhanh`, `manual_line_total`).
  - `views.py`: Server-rendered HTML templates with Tailwind CSS.
  - `zalo_client.py`: Zalo OA API wrapper.
- **External Integration:**
  - Production Hostinger VPS ("Hermes") at `187.77.133.39`.
  - Telegram alert bot (`@BaoBei09bot`) via Hermes for urgent escalations.

---

## What Neon Needs to Produce

As **Gemini 4 Neon** (High Thinking / Architectural Planner), provide a comprehensive, rigorous execution blueprint:

1. **Architecture & Schema Design:**
   - Specific database schema additions to `customers` or a new `lead_events`/`quote_drafts` table (tracking lead age, owner, acknowledged timestamp, called timestamp, quoted status, draft table price, actual price sent by Ba, and price delta).
   - Escalation alert daemon or background worker design (how the 5-min repeating alert and 15-min Telegram escalation run cleanly without breaking the "no cron in CRM" rule, e.g. using Hermes or sidecar worker).
2. **Step-by-Step Implementation Plan:**
   - **Phase 1: Open Leads Dashboard & Escalation Alerts.**
     - Exact routes, store functions, and UI additions to `/khach` (or dedicated `/leads` tab).
     - Visual badges: lead age in minutes, uncalled counter, 1-click "Acknowledge" & "Đã gọi" buttons.
     - Escalation logic: 5m repeated alert -> 15m Telegram ping to Hughie (`@BaoBei09bot`).
     - Photo forwarding fix (forward real image URL/bytes instead of placeholder text).
   - **Phase 2: Copilot Quote Drafting & Price Gap Tracker.**
     - LLM size/spec extractor flow.
     - `pricing.py` integration to generate range + VAT + UPS options + reference notice.
     - 1:1 copilot draft display on CRM lead detail page.
     - Price gap logging: UI input to record what Ba actually quoted, storing the difference against table price.
   - **Phase 3: Table Calibration Tooling.**
     - Reporting query/view comparing historical quoted vs charged prices to calibrate `pricing.py`.
3. **Safety, Security & Rule Enforcement:**
   - Explicitly verify: No VND in group chats, no VietQR references, no public warranty dumps, secure phone lookup.
4. **Verification & Smoke Tests:**
   - Exact test functions to write in `tests_smoke_leads_copilot.py`.

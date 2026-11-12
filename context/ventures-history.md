# Ventures & Historical Post-Mortems

This document is the historical record of all business ventures, software products, and strategic experiments conducted within the Enki ecosystem.
Future AI agents: consult this document to understand past experiments, why specific directions were abandoned or preserved, and the strategic rationale behind Hughie's business decisions.

---

## 1. Australian Trades Speed-to-Lead (May – November 2026)

- **Status:** Deprecated and completely removed on 2026-11-12 (`f61b98c`).
- **Target Market:** Emergency trade businesses (electricians, plumbers, auto mechanics) in Wollongong, NSW, Australia.
- **Problem Statement:** Australian trades lose an estimated 30–62% of incoming customer calls when on-site or after hours. Every missed call is a lost \$300–\$1,200 job.
- **What Was Built:**
  - `product/speed-to-lead-demo`: Multi-tenant FastAPI application deployed on Hostinger VPS behind Caddy.
  - Twilio integration on live Australian mobile number `+61468089224`.
  - Inbound missed-call webhook triggering instant SMS text-back within 10 seconds.
  - AI conversation engine powered by Claude Sonnet 4.6 for human-sounding appointment booking.
  - Live AI Voice Agent utilizing Deepgram Voice Agent API and Retell AI with Australian accent ("Thalia").
  - Shadow FSM (Finite State Machine) for non-blocking conversation state tracking.
  - Scraper and audit generator (`clients/onepagers/`) for 35 Wollongong trade businesses.
  - Pilot onboarding: Crown St Auto (John's automotive shop).
- **Why It Was Deprecated (Post-Mortem):**
  - **The Distribution Bottleneck:** A comprehensive audit on 2026-07-31 (`ventures/2026-07-31-can-tho-venture-analysis.md`) revealed that despite a sophisticated software stack, the sales campaign had **zero cold contacts made** (`Touches = 0`). The product failed not on technology, but because outbound agency sales were never executed.
  - **Regulatory Overhead:** Managing international Australian telephony (Twilio regulatory bundles, ACMA SMS carrier spam filters, Australian voice latency) created disproportionate maintenance overhead for a solo operator based in Vietnam.
  - **Strategic Focus:** The family business (HTP Door) presented an immediate operational bottleneck (hundreds of millions of VND in uncollected quotes and paper debt) with an existing customer base. Capital and attention were shifted 100% to HTP.

---

## 2. Sợi Fashion Store & CLO-3D Automation (May – November 2026)

- **Status:** Consolidated and moved outside Enki into `C:\Users\mth97\CLO-3D/` on 2026-11-12.
- **Problem Statement:** Automating 3D fashion design workflows, garment pattern simulation, and digital apparel prototyping using CLO-3D and AI.
- **What Was Built:**
  - `CLO-3D MCP Server`: Model Context Protocol server exposing CLO-3D's Python API to AI agents.
  - `fashion-store`: Responsive modern fashion e-commerce storefront prototype.
  - API reference documentation, project assets, and automated pattern testing scripts.
- **Why It Was Moved:**
  - Fashion tech and 3D CAD modeling represent a distinct, specialized creative discipline separate from HTP Door operations and AIOS system tooling.
  - Cleanly decoupled to preserve repository clarity while keeping all MCP configs intact (`~/.claude.json`).

---

## 3. QR Menu Restaurant Ordering (July – November 2026)

- **Status:** Deprecated and deleted on 2026-11-12.
- **Target Client:** Mylan Restaurant.
- **Problem Statement:** High staff costs and order mix-ups during peak restaurant hours.
- **What Was Built:**
  - Standalone FastAPI + SQLite application (`product/qr-menu/`).
  - Three distinct web surfaces:
    1. Diner interface (`/?t=<table>`): Digital menu, item customization, cart, and instant order placement.
    2. Staff kitchen display (`/staff`): Real-time polling board (5s) with audio chimes for new incoming orders and ticket status toggles (New → Preparing → Served).
    3. Owner admin portal (`/admin`): Live item availability ("86" toggle), price editing, and category management.
  - Architecture: SQLite WAL mode, HMAC-SHA256 signed session cookies, zero external dependencies.
- **Significance & Post-Mortem:**
  - While Mylan's single-tenant deployment concluded, the architectural patterns developed here (FastAPI modular routes, WAL-mode SQLite, signed cookies, role-based dependencies) served as the direct template for `product/htp-crm`.
  - Deleted to eliminate dead codebase clutter.

---

## 4. 230 Võ Văn Kiệt Commercial Real Estate (October 2026)

- **Status:** Active planning and negotiations.
- **Property:** 230 Võ Văn Kiệt, P. An Hòa, Q. Bình Thủy, TP. Cần Thơ.
  - Prime commercial frontage adjacent to the HTP Door showroom on the arterial road leading to Cần Thơ International Airport.
  - Formerly leased to Bách Hóa Xanh (BHX) at 40M VND/month until lease termination in late 2026.
- **Strategy & Analysis:**
  - **Option A (Primary — Corporate Re-Leasing):** Documented in `ventures/2026-10-19-230-vvk-leasing.md`.
    - Identified commercial corridor gaps on Võ Văn Kiệt (no Pharmacity, An Khang, Highlands, Phúc Long, Circle K, KFC, Jollibee on the strip).
    - Ranked target list: Thế Giới Di Động / Điện Máy Xanh, Circle K, Highlands Coffee, fast food chains.
    - Strict lease terms: Floor rent >= 40M VND/mo, 5–10 year term, 3–6 month deposit, annual escalation 5–10%.
  - **Option B (Contingency — Modern Mini-Grocery):** Documented in `ventures/2026-10-20-230-vvk-grocery-plan.md` and `ventures/2026-10-20-230-vvk-suppliers.md`.
    - Detailed operational blueprint for Hughie to operate a tech-enabled convenience/grocery market if corporate leasing stalled.
    - Mapped wholesale supplier contacts (Mekong Delta agricultural suppliers, FMCG distributors, beverage distributors).

---

## 5. Cần Thơ Regional Venture Analysis (July 2026)

- **Status:** Strategic reference (`ventures/2026-07-31-can-tho-venture-analysis.md`).
- **Research Scope:** Evaluated 5 potential startup business models in Cần Thơ using a multi-persona roast council (Contrarian, Expansionist, Logician, Researcher, Buyer):
  1. Industrial supply & automation for Cần Thơ industrial zones (13 IZs / VSIP Cần Thơ).
  2. Cold-chain storage leasing for agricultural and seafood exports.
  3. Commercial rooftop solar installation under Decree 243/2026.
  4. Construction labor training and subcontracting agency.
  5. Door & facade manufacturing scale-up (expanding HTP Door).
- **Core Insights:**
  - Revealed real HTP family net profit is ~40–50M VND/month (after deducting 6–7 factory wages, showroom lease, transport, and overhead).
  - Highlighted that Cần Thơ's industrial curve (VSIP Phase 1) will hit peak revenue in 2027–2028, not 2026.
  - Proved that scaling HTP Door with digital software and regional dealer networks yields the highest risk-adjusted return on invested capital.

---

## 6. Synthesis: Founder Operating Principles

1. **Client-Zero Validation:** The fastest path to building high-value software is solving your own real, daily operational bleeding (HTP CRM replaced lost paper quotes and recovered millions in gross revenue).
2. **Beware the Code Trap:** A pristine codebase with zero sales conversations creates zero dollars. Measure customer acquisition touches, not just git commits.
3. **Radical Simplicity:** Vanilla JS, SQLite WAL, and single-file FastAPI backends outperform complex microservices for speed of execution, cost efficiency, and operational reliability.

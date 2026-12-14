# Business Context: Hưng Thành Phát (HTP Door)

This document is the authoritative business and operations reference for **Hưng Thành Phát (HTP Door)**.
Future AI agents: consult this document when modifying quoting logic, customer workflows, pricing structures, or marketing copy.

---

## 1. Company Profile

- **Legal / Trading Name:** Hưng Thành Phát (HTP Door / Cửa Hưng Thành Phát).
- **Core Business:** Manufacturing, supply, and installation of premium architectural doors and automated entrance solutions.
- **Showroom & Real Estate:** 230 Võ Văn Kiệt, P. An Hòa, Q. Bình Thủy, TP. Cần Thơ (Coordinates: 10.0477682, 105.7590847).
- **Primary Market:** Cần Thơ City and the greater Mekong Delta region (Hậu Giang, Sóc Trăng, Vĩnh Long, An Giang).
- **Ownership & Key Personnel:**
  - **Founder / Operations & Tech Lead:** Hughie (Mai Trung Hiếu) — sole trader ABN 75 676 747 316.
  - **Family Leadership:** Oversees day-to-day manufacturing, welding, installation crews, and dealer relationships.
  - **Key Staff:** Factory welders, aluminum fabricators, installation technicians, and dedicated accountant (Kế toán).

---

## 2. Product Lines & Technical Specifications

Detailed formula and catalog logic is coded in `product/htp-crm/pricing.py` and documented in `product/htp-crm/BAOGIA-PRICING-LOGIC.md`.

### 2.1 Cửa Cuốn (Roller Shutters)

HTP distributes and installs German- and Australian-technology roller shutters. In public
copy, describe HTP's work on these jobs as “phân phối” or “lắp đặt”. Reserve “sản xuất tại
xưởng HTP” for products the workshop actually makes. [Company introduction](../htp/copy-rubric.md)

1. **Cửa cuốn công nghệ Đức (German Technology):**
   - Premium aluminum alloy slats, electrostatic powder coating, sound-dampening rubber strips.
   - Genuine Models: `KV 380`, `KV 422 R`, `KV 432 R`, `KV 468 R`, `CT 5222 R`, `MT 5222 R` (plus newly verified models).
   - Features: khe thoáng (ventilation holes), integrated safety auto-reverse sensors, anti-drop brake mechanisms.
2. **Cửa cuốn công nghệ Đài Loan (Taiwanese Technology):**
   - Galvanized steel painted/powder-coated slats.
   - Thicknesses: `6zem`, `8zem`, `1ly` (1.0 mm).
   - Drive: Motorized (dùng motor) or manual pull (kéo tay bằng lò xo).
3. **Cửa cuốn công nghệ Úc (Australian Technology):**
   - Seamless color-coated sheet steel (Tole mạ màu), ultra-quiet continuous sheet.
   - Variants: Tole màu 5.2 zem, Tole màu 5.2 zem blusc.
4. **Cửa cuốn Inox:**
   - 304 stainless steel slats, rust-proof, high security.
   - Thicknesses: `6zem`, `8zem`.

### 2.2 Cửa Kéo (Sliding Folding Doors)
- **Taiwanese style folding doors:**
  - **Types:** Có lá (with bottom/top privacy panels) and Không lá (open trellis lattice for airflow).
  - **Key Components:**
    - Thanh U (U-channels): 6zem, 8zem, 1ly, 1.2ly, 1.4ly. Available colors: Xám ghi, Vàng kem, Cà phê, Trắng sữa, Xám thường.
    - Nhíp (scissors lattice): Inox or enameled steel, thickness grades 1.8mm – 2.5mm.
    - Lá (privacy slats): Powder-coated steel, standard height 1.8m – 2.0m.
    - Ray & Máng (tracks & top guides): Galvanized or Inox.

### 2.3 Cửa Nhôm Kính (Aluminum Glass Doors & Windows)
- **Architectural systems:**
  - Xingfa nhập khẩu chính hãng (Quảng Đông red label) Hệ 55, Hệ 93.
  - Topal Slim / Xingfa Class A.
  - Glass: Kính cường lực 8mm, 10mm, 12mm; kính dán an toàn 2 lớp 6.38mm / 8.38mm.
  - Gaskets & Hardware: Kinlong, Draho, Cmech multi-point locking accessories.

### 2.4 Động cơ & Phụ kiện (Motors & Accessories)
- **Motors:** Motor xích kéo YH Đài Loan (300kg, 400kg, 500kg, 600kg, 800kg, 1000kg), Motor liên doanh AC/DC.
- **Power Backup (UPS / Bình lưu điện):** Titadoor, Austdoor, IQ power backup for 24h–48h emergency operation.
- **Controls & Safety:** Rolling-code remote controls (chống dò mã), infrared photo-eye beam sensors, smart phone WiFi openers.

---

## 3. Customer Segments & Pricing Strategy

Every product in `product/htp-crm/pricing.py` has two distinct price columns:

### 3.1 Khách Hàng (KH) — Retail Homeowners
- **Target:** Homeowners, villa builders, shop renovators.
- **Pricing:** Full retail price covering fabrication, delivery, professional installation, on-site warranty, and customer care.
- **Deposit Policy:** Standard 30% advance deposit upon quote acceptance (`chốt`), balance payable upon installation and handover.

### 3.2 Đại Lý (ĐL) — Trade Partners & Contractors
- **Target:** General contractors, architects, steel fabrication workshops, regional door installers.
- **Pricing:** Wholesale trade rate (giá sỉ / thợ).
- **Credit Terms (Công Nợ):** Often operate on credit cycles (gối đầu) or partial down payment. CRM tracks dealer debt balances in the **Công nợ** tab.

### 3.3 Pricing Principles
- **No speculative pricing:** Never invent door models or prices. If a special requirement arises, sales uses the `"Giá đặc biệt"` manual override in the CRM.
- **Transparent Surcharges:** Small doors below threshold area (e.g. < 6m²) carry fixed minimum area or small-door fabrication surcharges to maintain unit economics.
- **VAT Toggle:** Quotes can opt-in or opt-out of 8%/10% VAT with a single tap in the wizard.

---

## 4. Operational Workflows & Tech Stack

```mermaid
flowchart LR
    A["Prospect / Ad Click"] --> B["hungthanhphat.vn<br>(Vercel / Next.js 14)"]
    B -->|Zalo Phone Number| C["CRM Lead Intake<br>(/api/yeu-cau)"]
    C -->|Instant DM| D["Zalo Work Bot<br>(Sends Catalog PDF)"]
    C -->|Alert| E["Zalo Group Ping<br>(Staff Workshop)"]
    E --> F["Báo Giá Calculation<br>(product/htp-crm)"]
    F -->|One-Tap Chốt| G["Đơn Hàng Production"]
    G -->|Item by Item| H["Factory Fabrication"]
    G -->|Daily Sync| I["Sổ Thu Chi<br>(product/htp-thuchi)"]
```

1. **Lead Generation & Advertising:**
   - Google Ads account "Werich" (`214-275-7239`) running search campaigns in Cần Thơ and neighboring provinces.
   - Targeted landing pages (`/lp/cua-cuon-can-tho`, `/lp/cua-keo-can-tho`, `/lp/cua-nhom-kinh-can-tho`, `/lp/sua-cua-cuon-can-tho`).
   - One-field Zalo number capture across all pages.
2. **Instant Delivery via Zalo Bot:**
   - Ingests phone via `POST /api/yeu-cau`.
   - Zalo bot (`htp-crm-bot` via `zca-js`) delivers `catalog-htp.pdf` directly to prospect's Zalo within 90 seconds.
   - Pings HTP family workshop group without exposing prices: names prospect and status ("GỌI NGAY" if DM fails).
3. **Quoting & Contracting (Báo Giá & Hợp Đồng):**
   - Generated inside `product/htp-crm`.
   - Clean professional print / PDF with Mai Trung Hiếu digital signature and dynamic VietQR payment code.
   - Formal contract generator `product/htp-crm/hopdong.py` produces signed `.docx` contracts with strict schedule clauses.
4. **Production Hand-off & Tracking:**
   - One-tap "Chốt" converts quote into an active Đơn hàng.
   - Bot broadcasts each item independently (#29.1, #29.2) to the workshop group.
   - Multi-door orders are categorized under all relevant product chips in the UI.
5. **Cash Flow & Financial Reconciliation:**
   - Deposits and completed payments sync automatically from CRM to `product/htp-thuchi` (Sổ Thu Chi).
   - Dedicated accountant logs expenses (Chi) with segregated authentication.

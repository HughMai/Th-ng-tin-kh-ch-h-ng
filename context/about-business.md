# About the Business

## 1. Hưng Thành Phát (HTP Door) — Core Operating Business

Family business specializing in door manufacturing, supply, and installation in Vietnam.
- **Products:** Cửa Cuốn (roller shutters), Cửa Kéo (sliding doors), Cửa Nhôm Kính (aluminum glass doors), and motor/accessories (phụ kiện).
- **Customer Segments:**
  - **KH (Khách hàng lẻ / Retail):** Homeowners and retail buyers.
  - **ĐL (Đại lý / Dealers / Trade):** Trade partners and installers with trade pricing discounts.
- **Core Systems Built & Maintained:**
  - **HTP CRM (`product/htp-crm`):** FastAPI + SQLite PWA deployed at `crm.hungthanhphat.vn`. Manages leads, calculates quotes (Báo Giá with automated formulas, PDF/Excel generation, QR payments, Mai Trung Hiếu digital signature), converts quotes to orders (Đơn hàng), tracks manufacturing progress, and triggers Zalo group bot digests for workshop staff.
  - **Sổ Thu Chi (`product/htp-thuchi`):** Daily financial book deployed at `thuchi.187-77-133-39.sslip.io`. Automatically syncs payments from CRM into daily Thu (revenue) and tracks manual Chi (expenses) with independent accountant auth.
  - **Capture Link:** Jotform quote-request form `form.jotform.com/261988351543062` for capturing customer door requirements.

## 2. AIS-OS / AI Automation Services

Personal AI Operating System and automation development infrastructure.
- **Entity & Registration:**
  - **ABN:** `75 676 747 316` (Sole trader under Hughie's personal name).
  - **GST:** Not registered (below $75k threshold).
- **Hosting & Infrastructure:**
  - Hostinger VPS (`187.77.133.39`, hostname `Hermes`).
  - Caddy reverse proxy managing automated ZeroSSL / Let's Encrypt TLS for HTP web applications.
  - Hermes Agent running in Docker with OpenRouter / Telegram gateway (`@BaoBei09bot`).


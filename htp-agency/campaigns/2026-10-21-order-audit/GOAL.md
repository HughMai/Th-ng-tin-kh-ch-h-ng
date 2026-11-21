# Goal
Scan every HTP order since the CRM went live (95 orders, 17 Jul → 20 Oct 2026) and report what we find — patterns, gaps, and the top 3 marketing moves the data supports. Due today (2026-10-21).

**Type:** audit, not a campaign. Writer only runs if the Strategist's plan calls for copy.
**Data:** `product/htp-crm/data/prod-snapshot-2026-10-21.db` — read-only snapshot of the live CRM (87 customers, 95 orders, 179 order_items, 101 quotes). Use this, not `htp.db` (demo data).
**Constraints:** no customer names/phones in any file — counts and segments only.
**Started:** 2026-10-21

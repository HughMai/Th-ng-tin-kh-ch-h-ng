# Design System — HTP CRM ("Quiet Ledger")

The system already lives in [`static/app.css`](static/app.css). This file is the source of
truth for *why*; `app.css` is the source of truth for *what*. If they disagree, `app.css` is
the bug — fix it there and note the change in the Decisions Log below.

**The one thing to remember:** *"I can read it and tap it without my glasses, and without
asking Hughie."* Every decision below is tested against that sentence. Legibility and reach
beat density, polish, and screen real estate every time.

## Product Context

- **What this is:** Sổ khách hàng Hưng Thành Phát — a server-rendered Vietnamese CRM for a
  family door business. Customers, quotes (báo giá), orders, installs, debts.
- **Who it's for:** Mẹ and Bố, in their fifties, on mid-range Android phones, often outdoors,
  usually one-handed. Customers see only the public request form and the printed báo giá.
- **Space:** Vietnamese SMB trade software. Peers are KiotViet, Sapo, MISA — all of which
  ship dense 14px desktop-first UIs. This does not.
- **Project type:** Internal tool, mobile-first, plus two customer-facing document surfaces.
- **Primary viewport:** 390×844. Desktop (≥900px) is an additive shell, never the design target.

## Aesthetic Direction

- **Direction:** Industrial/Utilitarian, warmed. A paper ledger, not a dashboard.
- **Decoration level:** Minimal. Typography, one accent, and a hairline do all the work. No
  illustration, no gradients, no imagery, no icons in the navigation.
- **Mood:** Calm, plain, unhurried. It should feel like a well-kept book, not like software
  that wants attention.
- **Anti-goals:** SaaS purple, dashboard chrome, icon-only navigation, skeleton loaders,
  anything that implies the user should already know what a widget does.

## Typography

- **All roles:** Be Vietnam Pro (400/500/600/700). Display, body, UI, and data — one family.
  Chosen because it was drawn for Vietnamese: stacked diacritics (ế, ượ, ỗ, ằ) stay legible at
  12–14px where Latin-first faces collapse into mush.
- **Code:** none. There is no code surface in this product.
- **Loading:** self-hosted `woff2`, Vietnamese subset, `font-display:swap`, ~90KB for four
  weights. **Never load from a CDN** — the app must work on a bad connection, and a blocked
  Google Fonts request must not delay first paint.
- **Fallback:** `system-ui, 'Segoe UI', Roboto, sans-serif`.
- **Numerals:** `font-variant-numeric: tabular-nums` on every money, quantity, area, and date
  field. Non-negotiable — columns of VND must align on the decimal.

### Scale

| Token | Size | Weight | Role |
|---|---|---|---|
| `--fs-2xl` | 27px | 700 | Grand totals, document titles. The largest thing on a screen is always money. |
| `--fs-xl` | 22px | 700 | Stat card numbers, login brand, customer name on detail pages. |
| `--fs-lg` | 18px | 600 | Top bar title. |
| `--fs-base` | 16.5px | 400 | Body, inputs, card names, button labels. Deliberately larger than the 14–15px category norm. |
| `--fs-sm` | 14px | 400–500 | Secondary lines, form labels, table cells, bottom-bar labels. |
| `--fs-label` | 13px | 600 | Uppercase section headers, `.09em` tracking. |
| `--fs-xs` | 12.5px | 500–600 | Chips, badges, table headers. The floor — nothing is smaller. |

Line height 1.45 body, ~1.2 for display sizes. Letter-spacing `-.01em` to `-.02em` above 22px,
`+.06em` to `+.09em` on uppercase labels.

## Color

- **Approach:** Restrained. One brand blue, one warm neutral ramp, four status pairs. Color
  means something or it is not used.
- **Rule:** No hex outside `:root`. Every component reads a token. This is already enforced in
  `app.css` and must stay that way.

| Token | Hex | Usage | Contrast |
|---|---|---|---|
| `--ink` | `#292524` | Primary text | 13.7:1 on paper |
| `--ink-muted` | `#57534e` | Secondary text, form labels | 6.9:1 on paper |
| `--ink-faint` | `#6f6a64` | Section labels, nav, stat labels, date headers | 4.8:1 on paper, 5.4:1 on white |
| `--paper` | `#f4f3f1` | App background | — |
| `--surface` | `#ffffff` | Cards, inputs, documents | — |
| `--surface-sunken` | `#eceae7` | Board columns, hints | — |
| `--line` | `#e6e4e0` | Hairlines, card borders | — |
| `--line-strong` | `#d3d0cb` | Input borders, document rules | — |
| `--brand` | `#0f4c81` | Primary action, top bar, active nav | 8.9:1 with white |
| `--brand-deep` | `#0c3d68` | Hover, desktop sidebar | — |
| `--brand-soft` | `#eef3f8` | Hover wash | — |
| `--brand-tint` | `#dce9f4` | Focus ring | — |
| `--zalo` | `#0068ff` | Zalo actions **only** — never decorative | — |

### Status pairs (text / background)

| State | Text | Background | Contrast |
|---|---|---|---|
| ok | `#146c34` | `#e2f0e5` | 5.5:1 |
| danger | `#b91c1c` | `#faeae8` | 5.5:1 |
| warn | `#92510c` | `#f9efdc` | 5.4:1 |
| info | `#1660a0` | `#e1ecf6` | 5.5:1 |

**Minimum contrast is 4.5:1 for every text token on every surface it can land on.** When adding
or changing a color, measure it against both `--paper` and `--surface` before committing.

- **Dark mode:** none, permanently. See "Deliberate departures".

## Spacing

- **Base unit:** 4px. Scale `--sp-1` 4 · `--sp-2` 8 · `--sp-3` 12 · `--sp-4` 16 · `--sp-5` 24 ·
  `--sp-6` 32.
- **Density:** Comfortable, trending spacious. Fewer rows per screen is the accepted cost.
- **Touch targets:** 48px minimum for primary buttons and segmented controls, 44px for filter
  pills and secondary taps, 42px for buttons inside board cards. Nothing interactive goes below 42px.

## Layout

- **Approach:** Grid-disciplined, mobile-first. Single column at 390px; the ≥900px sidebar shell
  is additive and must never become the design target.
- **Content width:** 560px mobile wrap, 1240px desktop wrap, 820px forms, 900px documents (the
  sheet's padding leaves 770px, enough for the 10-column table's 760px min-width on a desktop).
- **Border radius:** `--r-sm` 6 (menu items, callouts) · `--r-md` 8 (cards, buttons, inputs) ·
  `--r-lg` 10 (board columns) · `--r-pill` 999 (chips, filters). Radius is hierarchical, never
  uniform — a chip and a card should not share a corner.
- **Elevation:** one shadow, `0 1px 2px rgba(41,37,36,.05)`, on board cards only. Everything else
  separates with a hairline.
- **Boards:** the lists stack down the page on phones, so the whole day is one scroll; flex
  columns side by side from 900px.
- **Detail pages (đơn hàng, báo giá):** the phone order is how often a part is needed: who, what's
  in it + giấy tờ, money, tiến độ, then every "Sửa …" folded into one group, Xóa last. From
  1100px `.split` puts the hạng mục / tổng / giấy tờ / money in a 380px right-hand column; the
  DOM keeps the phone order and the grid places each part.

## The document surface (báo giá / hóa đơn / biên nhận)

The only screens a customer ever sees, and the only ones that get printed. They are documents,
not app screens with a print stylesheet bolted on.

- **Background:** pure `#ffffff`, never `--paper`. Paper warmth is for the app; a quote should
  look like it came off a printer.
- **Structure:** ruled tables with `--line-strong` borders, not borderless cards. A 2px `--ink`
  rule under the company header and above the grand total.
- **One table for all three:** the 10 columns of the nhôm kính quote Hughie picked
  (`htp/bao-gia-nhom-kinh/`): (1) Hình minh họa · (2) Nội dung · (3) Màu sắc · (4) ĐVT ·
  (5)(6) Rộng × Cao mm · (7) SL · (8) Tổng diện tích · (9) Đơn giá · (10) Thành tiền, a
  (1)…(10) index row, group rows, and the totals as the table's last rows. Under I. HẠNG MỤC
  CỬA each cửa is a block: its row, then its own phụ kiện as "Phụ kiện: …" rows in column (2)
  with their own ĐVT / SL / đơn giá / thành tiền (giá 0 prints "Đã bao gồm"). II. PHỤ KIỆN &
  KHÁC holds only lines that belong to no cửa (chi phí khác, an old báo giá's phụ kiện).
  `views._doc_table` draws it for the hóa đơn / biên nhận and `baogia.build_baogia_xlsx` for
  the báo giá — change one, change the other. Totals sit in a second `<tbody>`, never a
  `<tfoot>` (print repeats a tfoot on every page); each cửa block is its own `<tbody>` so print
  keeps a cửa with its phụ kiện.
- **Hình minh họa:** the one place this system allows illustration, because it is information,
  not decoration: a technical elevation of each cửa (`doc_draw.py`): mặt đứng with W / H
  dimension lines, opening lines meeting at the hinge side. Colours are the `--dw-*` tokens;
  the xlsx PNGs mirror them. The drawing spans its cửa's block (rowspan in HTML, merged A
  cells in the xlsx). Phụ kiện and khác lines get no drawing of their own. A document where no
  line has a drawing leaves the column out: 9 columns, (1)…(9), and in the xlsx Nội dung takes
  A:B. A hóa đơn covering several đơn keeps it on every table if any đơn has a drawing, so the
  tables line up (24/11/2026).
- **Phone:** the table scrolls sideways inside `.inv-scroll`; below 600px the totals' labels sit
  left and their amounts stay pinned to the scroll box's right edge.
- **Total:** `--fs-2xl` (27px), 700, `--brand`, tabular numerals, right-aligned. It is the
  largest element on the page.
- **Signature block:** two 44px ruled fields at the foot — the document gets signed and stamped
  by hand.
- **Print:** hide `.top`, `.nav`, `.no-print`; white background; drop card borders and padding.
- **Never** put a VND figure into a Zalo group message. Prices live in the app and on the
  document only. (See [`ZALO-BOT-PLAN.md`](ZALO-BOT-PLAN.md).)

## Motion

- **Approach:** Minimal-functional. Motion confirms a state change and does nothing else.
- **Duration:** 140ms (`--speed`), single value. No long/medium/short ladder.
- **Easing:** `ease-out` for everything.
- **Animatable properties:** `background`, `border-color`, `box-shadow`, `opacity`, and the
  wizard progress bar width. **Never** transform, translate, or scale.
- **Rationale:** on a slow Android over 3G, animation reads as lag, and lag reads as broken.

## Deliberate departures

Three choices that break from the category on purpose. They are the identity — do not "fix" them.

1. **Big type over density.** 16.5px body and 48px buttons where peers ship 14px and 32px. Fewer
   rows fit on a screen. Accepted: the users are in their fifties, outdoors, one-handed.
2. **Warm paper, not SaaS white.** `#f4f3f1` with a brown-grey ink ramp instead of cool
   `#f8fafc` and slate. Reads as a ledger book; softer under workshop fluorescents.
3. **Light mode only, permanently.** A dark theme doubles the contrast surface area for zero
   requests from the two people who use this daily. The system is deliberately half the size it
   could be.

## Decisions Log

| Date | Decision | Rationale |
|---|---|---|
| 2026-07-23 | Design system codified as "Quiet Ledger" | Name taken from the existing `app.css` header comment; the system was already coherent and undocumented. |
| 2026-07-23 | R1 — `--ink-faint` `#8a8580` → `#6f6a64` | 3.3:1 on paper failed WCAG AA. It styles bottom-nav labels, section headers, stat labels, and date headers — text the primary users read daily. Now 4.8:1. |
| 2026-07-23 | R5 — `--ok-text` `#15803d` → `#146c34` | 4.3:1 on `--ok-bg` was the only failing status pair; the other three cleared 5.4:1. Now 5.5:1, and the green call button improves 5.0:1 → 6.5:1. |
| 2026-07-23 | R2 — added `--fs-2xl: 27px` | Scale topped out at 22px, leaving grand totals and document titles with no legitimate size above it. |
| 2026-07-23 | R3 — added `--fs-label: 13px` | Uppercase Vietnamese with diacritics at 12.5px + `.09em` tracking was the smallest text in the app; section labels needed separating from fine print. |
| 2026-07-23 | R4 — document surface specced | Báo giá and hóa đơn had four print rules and no design intent, despite being the only customer-facing surfaces. |
| 2026-07-23 | No dark mode, permanently | Zero demand from the two daily users; halves the contrast surface to maintain. |
| 2026-11-18 | Báo giá, hóa đơn, biên nhận take the nhôm kính template's 10-column table with technical drawings; added `--dw-*` tokens | Hughie picked that layout ("use it in báo giá, hóa đơn, biên nhận for all products"). A drawing per cửa shows the khách what is being quoted; it is information, so the no-illustration rule doesn't cover it. |
| 2026-11-18 | Phụ kiện live under each cửa: on the documents as "Phụ kiện: …" rows in the cửa's block; on the forms as the `.pk-box` under every cửa (wizard block, Thêm / Sửa cửa) | Hughie: "a part under every door … in the nội dung sản phẩm". `.pk-box` rows put tên on its own full-width line and SL · giá · × (64px / 1fr / 44px) under it, tied by a 3px `--line-strong` left rule, so a 390px phone never crushes the name; quick-adds are `.btn.done` (48px). Documents widened 860 → 900px: at 860 the table's min-width hid Thành tiền on every desktop. |
| 2026-11-23 | `.chip` gets `tabular-nums`; Hôm nay adds a "Sắp lắp đặt · 7 ngày tới" column (accent info) after "Lắp hôm nay" | Hughie: show upcoming installs, easy to see and manage. Each card leads with a date chip (amber "Ngày mai · Thứ Ba 24/11", info "Thứ Năm 26/11 · còn 3 ngày") and a readiness chip (green "Sản xuất xong"; "Chưa sản xuất xong · đã làm 1/3" amber, red the day before), then Đ/c, Zalo/Gọi, Xem đơn / Chỉ đường. Chips now carry dates and counts, so they take the tabular-nums rule. "Lắp hôm nay" cards put Đã lắp xong on its own full-width row: three buttons wrapped it onto two lines at 390px. |
| 2026-11-23 | Hóa đơn of every đơn of a khách (`customer_invoice_page`): hóa đơn header + khách block, then per đơn an `.inv-don` heading (brand, 700) above its own 10-column table closing on Cộng tiền hàng / VAT / Tổng đơn, then a colgroup-only `.doc-sum` table for the grand total. Màu sắc / nội dung / ghi chú / phụ kiện start uppercase on every surface (`pricing.cap_text`). | Hughie: one printable hóa đơn for khách with several đơn, and colours/words starting with a capital. Reusing `_doc_table` per đơn keeps it identical to the single hóa đơn; the grand total shares the column widths so the amounts line up. |
| 2026-11-23 | "Chọn đơn để in" on the hóa đơn of several đơn: a `.card.no-print` above the sheet, one `.pick-row` per đơn (48px, the whole row taps, 22px checkbox) with #, sản phẩm, ngày lắp, tổng and a Còn nợ / Đã thu đủ chip (khách lẻ), then one "Xem hóa đơn" button. Not auto-submitting on each tick. | Hughie: "make it a selection, what if they had 3 orders and already pay 1?" One submit after ticking several is kinder to a slow phone than a reload per tap. |
| 2026-11-30 | Inner pages carry "← {parent}" at the left of the top bar (`page(back=…)`: the tab's name, or "Quay lại" for a page under a page; 44px tap, full white, the title ellipsizes beside it). The báo giá title is just its số. A save that comes back to the same page lands where it was tapped (`app.js`). Số lượng keeps the stepper's width (`.unit-field:has(>.qty-step)` 144px). | Hughie: "hard to use and maneuver around". Installed as an app there is no browser Back, and every save on a đơn stacked another copy of it in Android's Back, so the only way up was a link three screens down; each save also threw you to the top. At 360–412px the + of the cửa form hung off the screen and the form slid sideways. The intake wizard gets no top link: its own "← Quay lại" steps sit beside it, and an exit there would drop what was typed. |
| 2026-11-30 | Layout pass. Phone bar: 5 tabs at `--fs-sm` (Báo cáo moves to the computer sidebar only). Boards stack on phones. Đơn hàng: hạng mục + giấy tờ, then Thanh toán, then Tiến độ, then "Sửa đơn" (ngày, địa chỉ, ghi chú, VAT, làm tròn, hạng mục), Sửa chữa, Xóa last; an empty đơn opens its hạng mục editor under the head. Báo giá: tổng (with Đã đặt cọc / Còn lại) and Xuất / In above "Hạng mục (n)"; cọc, thuế, làm tròn, chi phí khác, ngày & ghi chú fold into "Sửa báo giá" (`<details>`, same forms and routes), "Quay lại danh sách" gone. Khách: Đơn hàng above Báo giá, Gắn Zalo at the bottom, care log shows the latest 5 + "Xem thêm". `.split` two columns from 1100px. | Hughie picked all three fixes after a phone review on the 12/11 snapshot: the đơn page put Còn lại two screens down under seven Sửa rows with Xóa in the middle; the báo giá had five always-open forms with their own Lưu and the exports at the very bottom; the khách page was four screens, half of it automatic "Đổi trạng thái"; Hôm nay hid every list but the first past the screen edge; six 12px tabs nearly touched. Same buttons, clearer order: Mẹ/Bố need one walk-through. |
| 2026-11-30 | Money surfaces. Every đơn has a Thanh toán panel: `.money-head` (Còn lại at `--fs-2xl`, danger while owed, ok at 0đ, warn for Thu dư) over a `.paybar` (8px, `--ok-text` fill) and `.kv` rows, then one Thu tiền form (`_thu_tien_form`: Tiền mặt / Chuyển khoản `.seg`, the amount + Lưu, a green "Đã thu đủ X" that asks first, "+ Ngày khác, ghi chú" folded); it folds to "+ Ghi thêm tiền" once paid. Every khoản is a `.pay-row` (56px summary: ngày + loại left, amount right, "Sửa" in brand) that opens its own edit form with Xóa last. Công nợ: tabs as `.filters`, the view's total first, a card per đơn / đại lý with the amount on the right edge (`.card-money`), a "N ngày" chip (danger from 30), and Zalo · Gọi · Thu tiền on one row (`.pay-open` takes a full line when open). Sổ nợ: newest first as `.pay-row`s with the running còn. Khách: `.filters` (Khách lẻ / Đại lý / Còn nợ), newest activity first, còn nợ on the card's right edge, only Đại lý gets a chip. Sổ đơn hàng: a đại lý card in its sổ nợ gets the same còn nợ chip and Điều chỉnh box as a khách lẻ's, posting into the sổ with a full reload (its payment can clear another card), and no "Đã thanh toán". | Hughie: "on đơn hàng i have no where to input how much they pay and adjust" + "optimize the khách and công nợ page". A đại lý đơn had no money block at all, a khách lẻ đơn folded its form, nothing could be corrected but deleted (a 13px "Xóa" link), Công nợ had no total, and the khách list was a name-sorted phone book where every "anh …" sat together. Lưu is the form's first button so Enter on the phone keyboard saves the typed amount; Đã thu đủ is counted on the server so a page left open while Thu Chi took the same money can't take it twice. |
| 2026-12-05 | A đại lý đơn's Thanh toán panel: the green button is "Đã thu đủ X" for this đơn's còn lại (was "Trả hết sổ nợ" for the whole sổ); the whole sổ is settled from Công nợ. "Chọn đơn để in" gives a đại lý's đơn the same Còn nợ / Đã thu đủ chip and hint as a khách lẻ's, ticks only the đơn still owed, and the sheet closes on Đã thanh toán / CÒN LẠI of the đơn printed (was CÒN NỢ of the whole sổ). | Hughie: "if it done, tick it as thanh toán, dont mix with others đơn hàng" + "it mix the payment of others đơn into different đơn again". A Trả hết sổ nợ from one đơn's page paid every đơn and named none, so it showed up on a đơn put in the sổ later. |
| 2026-12-05 | Sổ nợ of a đại lý is organised by đơn. Head card: Còn nợ (or Trả dư), a facts line (N đơn còn nợ · N chưa ghi sổ · N đã thu đủ · trả lần cuối), Zalo · Gọi · Thu tiền for the whole sổ folded (`.pay-open`, its green button "Trả hết sổ nợ"). Then "Đơn còn nợ · N", oldest first: a card per đơn (#, sản phẩm, ngày lắp/giao, Tổng · đã trả, còn nợ on the right edge) linking to the đơn, with its own Thu tiền whose "Đã thu đủ" pays that đơn alone; a "Ghi nợ không theo đơn" card when the sổ holds more than its đơn explain. "Chưa ghi vào sổ nợ · N đơn" (`.chip.chasing` "Chưa ghi sổ", Ghi vào sổ nợ behind a confirm) for đơn from before the sổ wrote itself. "Đã thu đủ · N đơn" folded as on Sổ đơn hàng (`details.card`). The sổ nợ lines last, each naming its đơn's sản phẩm. | Hughie: "currently lacking info, only have đơn number, how to check which one have done and which not, optimize for organization and work". The page was one total, one form and lines reading "Đơn hàng #46"; which đơn were paid had to be worked out by hand. Status is always text and colour together (còn nợ / Đã thu đủ / Chưa ghi sổ). |
| 2026-12-05 | Công nợ gets the Khách list's Tìm: a `.search` form above the tabs ("Tìm tên hoặc SĐT…"), every card carrying its folded tên + SĐT (`data-n` / `data-p`) so typing narrows the cards in place on every tab, Đã thu included; a group's h2 / ngày header hides once none of its cards match, "Không tìm thấy ai." when nothing does. The tabs keep ?q=; with JS off the form GETs ?q= and the route filters. The totals stay the whole list's. | Hughie: "give a search bar in công nợ". Same pattern and placement as Khách, so it reads the same on both pages. |
| 2026-12-05 | Sổ nợ head card gets a second row: Xem khách (`.btn.fit`, its own width) + In phiếu tính tiền (the multi-đơn phiếu, owing đơn pre-ticked). Every đơn card there and on the Khách page reads "Chốt dd/mm/yyyy · lắp/giao dd/mm/yyyy" (`_don_dates`); the Khách page's đại lý đơn get còn nợ / Đã thu đủ / Chưa ghi sổ like the sổ nợ page. | Hughie: "give the in phiếu tính tiền nhiều đơn … ngày chốt đơn = ngày lên sổ bắt đầu sản xuất - also need hiển thị, and ngày giao lắp đặt. give xem khách button". |
| 2026-12-05 | Desktop first (Hughie: "optimize for phone just a bit, largely on pc"). Hôm nay's board columns shrink to 220px min so 4 fit a 1280px screen; every Gọi has its SĐT printed above it on a PC (`.pc-only`, off where the header already shows it); Sổ đơn hàng gets the Công nợ Tìm (tên / SĐT / #đơn — "#46" is that đơn alone) via the shared `_tim_form` / `_TIM_JS`, Công nợ totals follow the search, the đơn page header leads with Chốt; a đại lý card in Sổ đơn hàng gets the one-tap Đã thanh toán (pays that đơn alone); Đã thu says which đơn a đại lý paid. | Audit on a PC with real data: the 4th Hôm nay column was cut off, Gọi can't dial from a computer and no card printed the number, Sổ đơn hàng had no search. Phones keep working; secondary buttons in the narrower board columns may wrap to two lines. |

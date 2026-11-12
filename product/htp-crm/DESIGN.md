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
| `--fs-sm` | 14px | 400–500 | Secondary lines, form labels, table cells. |
| `--fs-label` | 13px | 600 | Uppercase section headers, `.09em` tracking. |
| `--fs-xs` | 12.5px | 500–600 | Chips, badges, table headers, nav labels. The floor — nothing is smaller. |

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
- **Content width:** 560px mobile wrap, 1240px desktop wrap, 820px forms, 520px documents.
- **Border radius:** `--r-sm` 6 (menu items, callouts) · `--r-md` 8 (cards, buttons, inputs) ·
  `--r-lg` 10 (board columns) · `--r-pill` 999 (chips, filters). Radius is hierarchical, never
  uniform — a chip and a card should not share a corner.
- **Elevation:** one shadow, `0 1px 2px rgba(41,37,36,.05)`, on board cards only. Everything else
  separates with a hairline.
- **Boards:** horizontal scroll-snap at 84vw per column on phones so one swipe lands one list;
  flex columns on desktop.

## The document surface (báo giá / hóa đơn)

The only screens a customer ever sees, and the only ones that get printed. They are documents,
not app screens with a print stylesheet bolted on.

- **Background:** pure `#ffffff`, never `--paper`. Paper warmth is for the app; a quote should
  look like it came off a printer.
- **Structure:** ruled tables with `--line-strong` borders, not borderless cards. A 2px `--ink`
  rule under the company header and above the grand total.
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

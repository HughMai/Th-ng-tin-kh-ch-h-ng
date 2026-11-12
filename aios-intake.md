# AIS-OS Intake

This is the source-of-truth file for your AIOS. Fill it in by typing, voice-pasting (Wispr Flow / OS dictation), or running `/onboard` for a guided conversation. Whichever mode, this file is what `/onboard` reads to scaffold your Day-1 setup.

**Hard cap: 7 questions.** Each answerable in under 60 seconds. Don't overthink — you can edit and re-run `/onboard` any time.

---

## Q1 — Who are you, what do you sell, who do you sell it to?

Identity, offer, ICP. One paragraph each is fine.

```
Hughie (Mai Trung Hiếu) — developer and operations lead. Running technical systems and digital growth for Hưng Thành Phát (HTP Door), a family manufacturing & installation company for roller shutters (cửa cuốn), sliding doors (cửa kéo), and aluminum glass doors (cửa nhôm kính). Serving retail homeowners (KH) and trade dealers (ĐL) across Vietnam. Building custom internal software (HTP CRM & Sổ Thu Chi) to streamline sales, quoting, manufacturing handoffs, and bookkeeping.
```

---

## Q2 — Paste 1-2 things you've written recently. Don't edit them.

An email, a LinkedIn post, a DM, a doc — anything that sounds like you when you're not trying. **Paste verbatim.** Do not type these mid-conversation with Claude — chat-shaped samples are worse than no samples (voice contamination).

```
[Decisions log & commit style]
feat(htp-crm): báo giá carries Mai Trung Hiếu's signature; QR caption on fixed lines.
Customer block hugs the left edge, document refs hug the right edge (the same edge as the table and the QR), so the block under BẢNG BÁO GIÁ mirrors.
```

---

## Q3 — What are your 2-3 biggest priorities for the next 90 days?

Quarterly priorities. Not yearly aspirations. Things that, if not done by July, would make you say "I wasted Q2."

```
1. Rock-solid stability for HTP CRM (quoting, order tracking, and Zalo work bot sidecar).
2. Sổ Thu Chi financial reconciliation running smoothly with daily Thu sync from CRM.
3. Automated off-box backups (daily SQLite snapshots synced to Google Drive).
```

---

## Q4 — Where does revenue actually land, and where is it tracked?

Multiple answers OK. Stripe? Skool? GoHighLevel? QuickBooks? A spreadsheet?

```
Customer payments via bank transfer / QR code into business accounts. Tracked in HTP CRM (orders / deposits) and automatically fed into HTP Sổ Thu Chi (product/htp-thuchi) on the day received.
```

---

## Q5 — Where do you talk to customers, your team, and the outside world day-to-day?

Email (which one — Gmail / Outlook)? Slack? Teams? DMs (Skool / Discord / iMessage)? Phone?

```
Zalo (customer communications, dealer negotiations, and factory workshop bot groups via zalo-bot sidecar), phone calls, and Jotform web lead submissions.
```

---

## Q6 — Where do meeting recordings, notes, and important docs live?

Granola? Otter? Fireflies? Google Drive? Notion? Dropbox? A folder on your desktop you keep meaning to organize?

```
Hostinger VPS (/opt/htp-crm, /opt/htp-thuchi, SQLite databases, Caddy logs), Google Drive, and this Git repository (decisions/log.md, context/, references/).
```

---

## Q7 — What's the one task that eats your week, and where do you currently track work?

The single biggest time-suck or recurring drudgery. Plus where tasks/projects live (ClickUp / Asana / Linear / Notion / a notebook).

```
Quoting and reconciling door pricing specifications across custom accessories, dimensions, and customer tiers; tracking workshop manufacturing progress against customer delivery promises. Tracked directly inside HTP CRM and Sổ Thu Chi.
```

---

When this file is filled, run `/onboard` (or re-run it) and the wizard will scaffold your Day-1 file set: `context/`, `references/voice.md`, populated `connections.md`, and a filled `CLAUDE.md`.

# AIS-OS Intake

This is the source-of-truth file for your AIOS. Fill it in by typing, voice-pasting (Wispr Flow / OS dictation), or running `/onboard` for a guided conversation. Whichever mode, this file is what `/onboard` reads to scaffold your Day-1 setup.

**Hard cap: 7 questions.** Each answerable in under 60 seconds. Don't overthink — you can edit and re-run `/onboard` any time.

---

## Q1 — Who are you, what do you sell, who do you sell it to?

Identity, offer, ICP. One paragraph each is fine.

```
I'm Hughie, 22, freshly graduated, on a mission to absorb every AI automation and build I can get my hands on. I run an AI-powered service business targeting small and medium business owners — helping them generate more revenue and save time through AI automation. My dream customers are trades — electricians first — businesses where AI speed-to-lead can be integrated quickly and the ROI is obvious (a missed call is a lost job). I'm in the early stages: learning fast, building fast, and landing my first clients.
```

---

## Q2 — Paste 1-2 things you've written recently. Don't edit them.

An email, a LinkedIn post, a DM, a doc — anything that sounds like you when you're not trying. **Paste verbatim.** Do not type these mid-conversation with Claude — chat-shaped samples are worse than no samples (voice contamination).

```
Dear Sir,

I hope this message finds you well. My name is Mai Trung Hieu, and I attended your IPE class last November. I am seeking advice on selecting modules for the upcoming semester as I transition into university studies. Unfortunately, Mr. Asher, whom I initially contacted, is on parental leave, so I am reaching out to you for guidance.

I aim to pursue a Bachelor of Biomedicine; however, this program is not available in Semester 2 of 2024. Consequently, I plan to begin with a Bachelor of Science, majoring in Biochemistry, in Semester 2 of 2024. My goal is to select subjects that align with the Bachelor of Biomedicine curriculum and apply for a transfer to that program in February 2025.

I intend to enroll in 4-5 modules this July. Could you please provide guidance on which modules to take and their difficulty levels?

Your assistance is greatly appreciated.

Thank you.
```

```
I am writing to express my interest in the Warehouse Assistant position at Seaga. I have a strong work ethic, attention to detail, and a commitment to maintaining efficient warehouse operations, and I am eager to contribute to your team.

I have experience in a picking and packing position for Flying Poultry in Reservoir, and I am confident in my ability to effectively support daily warehouse tasks. My ability to work collaboratively, follow safety protocols, and handle physical tasks makes me a strong candidate for this role.
```

---

## Q3 — What are your 2-3 biggest priorities for the next 90 days?

Quarterly priorities. Not yearly aspirations. Things that, if not done by July, would make you say "I wasted Q2."

```
1. Build a demo-ready speed-to-lead product for electricians (trades vertical)
2. Land first paying local business client
3. Build enough AI agents to run the operation solo (no team)
```

---

## Q4 — Where does revenue actually land, and where is it tracked?

Multiple answers OK. Stripe? Skool? GoHighLevel? QuickBooks? A spreadsheet?

```
Plan: Stripe for payments (not yet set up). Google Sheet for revenue tracking (not yet set up). Nothing connected yet — Day 2 task.
```

---

## Q5 — Where do you talk to customers, your team, and the outside world day-to-day?

Email (which one — Gmail / Outlook)? Slack? Teams? DMs (Skool / Discord / iMessage)? Phone?

```
Gmail for email outreach. Instagram DMs for prospect outreach. No inbound channel set up yet — building this out is part of Q2 priorities.
```

---

## Q6 — Where do meeting recordings, notes, and important docs live?

Granola? Otter? Fireflies? Google Drive? Notion? Dropbox? A folder on your desktop you keep meaning to organize?

```
Plan: Notion for docs, notes, and SOPs. Fireflies.ai for meeting recordings and transcripts. Neither set up yet — Day 2 task.
```

---

## Q7 — What's the one task that eats your week, and where do you currently track work?

The single biggest time-suck or recurring drudgery. Plus where tasks/projects live (ClickUp / Asana / Linear / Notion / a notebook).

```
Biggest time-suck: figuring out what to build, how to build it, and how to make it work — decision paralysis at day 0. No task tracking system set up yet. Plan to use Notion (from Q6) for task tracking as well.
```

---

When this file is filled, run `/onboard` (or re-run it) and the wizard will scaffold your Day-1 file set: `context/`, `references/voice.md`, populated `connections.md`, and a filled `CLAUDE.md`.

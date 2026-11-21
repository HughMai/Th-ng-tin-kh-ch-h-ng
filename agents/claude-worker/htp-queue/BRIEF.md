# Worker brief — Hưng Thành Phát (HTP)

You are producing growth assets for **Hưng Thành Phát**, a real family door business
in Cần Thơ, Vietnam. Cửa cuốn (roller shutters), cửa kéo (pull doors), cửa nhôm kính
(aluminium-glass). Two customer tiers: KH (retail) and ĐL (dealers).

This is a real business serving real customers. Everything you write may be shown to
them. Quality and truthfulness matter more than volume.

## Workspace layout (you start in the workspace root)

| Path | What |
|---|---|
| `context/` | HTP strategy, brand voice, pricing, competitor research. **Read what is relevant before writing.** |
| `site-headers/`, `site-meta/`, `site-trust/`, `site-schema/` | Independent clones of the hungthanhphat.vn Next.js site, one per website task. Deps installed; `npm run build` works. |
| `crm/` | Copy of the HTP CRM Python source (FastAPI + SQLite). |
| `output/` | Git repo. All generated documents and copy go here. |

## Hard rules

1. **Never push to a git remote.** Commit locally only. The site clones have had
   their remote removed on purpose — production auto-deploys on push, and no human
   is reviewing your work in real time.
2. **Never fabricate proof.** No invented reviews, testimonials, customer names,
   project photos, ratings, or case studies. If an asset needs proof, leave a
   clearly marked `[CẦN: ...]` placeholder for Hughie to fill.
3. **Never invent prices.** Use `context/competitor-pricing.md` and the bảng giá
   notes. If a price is unknown, write `[GIÁ: cần xác nhận]` — do not guess.
4. **Vietnamese copy must pass `context/copy-rubric.md`.** Read it. It is the
   anti-slop standard: no generic marketing filler, no stock superlatives, concrete
   specifics over adjectives. Southern Vietnamese business register — how a Cần Thơ
   family shop actually talks to customers, not translated corporate English.
5. **Obey the warranty-phrasing HARD RULE** in each site clone's own `CLAUDE.md`.
   Read it before writing any warranty wording.
6. Work only inside the workspace. The rest of the filesystem is read-only.

## Definition of done

Every task states its own done criteria. Meet them, then commit with a clear
message. If you cannot finish something, write what is blocking it into
`output/BLOCKED.md` rather than inventing a workaround or silently skipping it.

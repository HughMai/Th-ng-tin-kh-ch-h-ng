# HTP Content Machine

Raw photos/videos in → approved Vietnamese posts out (Facebook Page, Zalo, TikTok).
The brain lives in the `/content-machine` skill; this folder is the assembly line.

## The loop (what Hughie does)

1. **Dump** everything into `inbox/` — phone exports, Zalo saves, any mess, any folders.
2. Say **`/content-machine ingest`** — dedupes, inventories, files it in `library/`.
3. Say **`/content-machine draft`** — Claude looks at the media, tags it, and writes
   ready-to-post drafts into `queue/` using the proven templates from `../social-pack.md`.
4. **Approve** (`/content-machine review`) — read, tweak, say OK. Nothing is ever posted
   without your eyes; the title line becomes `# APPROVED — ...`.
5. **Publish** — `python publish.py queue/<file>.md`. Posts to the Facebook Page for real,
   and for Zalo copies the caption + drops the media in `zalo-ready/<slug>/` and opens it
   (Zalo has no story API — that half stays a 20-second manual post). The same caption,
   photos and `story:` video also go to the "Khách Hàng qua web" Zalo group through the
   group bot, so Hughie can save them on his phone for Nhật ký. Add `--dry-run` to
   preview. The draft then moves to `posted/` with the FB permalink appended.

## Folders

| Folder | What | In git? |
|---|---|---|
| `inbox/` | Dump zone. Emptied by ingest. Duplicates parked in `_duplicates/`. | no (media) |
| `library/` | Deduped media, stable ids (`m0001.jpg`), inventoried in `manifest.json`. | no (media) |
| `queue/` | Draft posts awaiting approval — one .md per post. | yes |
| `posted/` | Approved + published posts, date-prefixed. The posting log. | yes |

`manifest.json` is the single inventory: id, hash, size, category, which post used it.

## Rules the machine enforces

- Vietnamese only, family voice (see `../social-pack.md` — the 8 templates).
- No prices in public posts. No dealer-job photos.
- Nothing publishes without an explicit APPROVED — `publish.py` refuses otherwise.
- Media tagged `doi-thu-xau` is a hard stop; `publish.py` refuses to post it.
- Every post carries: 📞 0974 387 181 · 235–237 Võ Văn Kiệt, Bình Thủy, Cần Thơ · hungthanhphat.vn

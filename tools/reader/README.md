# Reader

Personal PDF read-aloud with Kokoro voices. Remembers where you stopped in each book, across devices.

**Live:** https://reader.187-77-133-39.sslip.io (password in `/opt/reader/.env` on the VPS).
Deploy steps: `references/vps-access.md` → "Deploying Reader".

**Local (offline):** double-click `run.bat` → http://127.0.0.1:8765. No password locally.
First run installs packages and downloads the voice model (~115 MB), once. The local
library is separate from the live one.

- **Upload PDF**: books are saved in `library/`.
- **Resume**: every sentence you reach is saved; the app reopens your most recent book where you
  stopped. Switching back to a tab/device jumps to wherever another device got to.
- **Speed**: slider or −/+ (0.5× to 3×). Up to 2× Kokoro generates the voice at that speed;
  above 2× the browser speeds it up the rest of the way.
- **Keys**: Space play/pause, ← → previous/next sentence. Click any sentence to read from there.
- **Voices**: edit `VOICES` in `server.py` (full list: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md).
- **Remove a book**: delete its folder in `library/`.

Scanned PDFs (images, no selectable text) are rejected. They'd need OCR first.

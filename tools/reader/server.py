"""PDF read-aloud with Kokoro voices. Remembers where you stopped in each book, across devices.

Local:  run.bat  (or .venv\\Scripts\\python server.py)  ->  http://127.0.0.1:8765
Server: uvicorn server:app  (see Dockerfile). Set READER_PASSWORD to require a login.
"""
import hashlib
import hmac
import io
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.request
import uuid
import wave
import webbrowser
from pathlib import Path

import numpy as np
import pymupdf
import uvicorn
from fastapi import FastAPI, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from kokoro_onnx import Kokoro
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
LIBRARY = ROOT / "library"
MODELS = ROOT / "models"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
# int8 runs ~1.5x faster than the full model at near-identical quality; it keeps up on the 1-core VPS.
MODEL_FILE, VOICES_FILE = "kokoro-v1.0.int8.onnx", "voices-v1.0.bin"
PORT = 8765
PASSWORD = os.environ.get("READER_PASSWORD", "")  # empty = no login (local use)
SESSION_TOKEN = hmac.new(PASSWORD.encode(), b"reader-session", hashlib.sha256).hexdigest()

# Best-rated English voices from hexgrad/Kokoro-82M VOICES.md. a* = US accent, b* = UK accent.
VOICES = {
    "af_heart": "Heart (US, female)",
    "af_bella": "Bella (US, female)",
    "am_michael": "Michael (US, male)",
    "bf_emma": "Emma (UK, female)",
    "bm_george": "George (UK, male)",
}

BOOK_ID = re.compile(r"^[0-9a-f]{12}$")
# A sentence runs to . ! ? or … (plus any closing quote/bracket) followed by whitespace, or to the end.
SENTENCE = re.compile(r"\S.*?(?:[.!?…]+[\"'”’)\]]*(?=\s)|$)")
MAX_CHUNK = 300  # longer sentences are split at a comma/space so each clip stays short

LOGIN_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Reader</title>
<style>
  :root { --bg: #faf8f4; --surface: #fff; --text: #1d1b18; --line: #e6e1d8; --accent: #2f6f5e; --accent-text: #fff; --error: #b3261e; }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #161513; --surface: #201e1b; --text: #ece8e1; --line: #34312c; --accent: #6cc3a6; --accent-text: #0f1a16; --error: #f2b8b5; }
  }
  body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: var(--bg); color: var(--text); font: 16px/1.5 system-ui, sans-serif; }
  form { width: min(320px, 100% - 32px); display: grid; gap: 12px; padding: 24px; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; }
  h1 { margin: 0; font-size: 1.25rem; }
  input, button { font: inherit; padding: 10px 12px; border-radius: 8px; border: 1px solid var(--line); background: var(--bg); color: inherit; }
  button { background: var(--accent); color: var(--accent-text); border-color: var(--accent); cursor: pointer; }
  p { margin: 0; color: var(--error); font-size: .875rem; }
</style></head><body>
<form method="post" action="/login">
  <h1>Reader</h1>
  <input type="password" name="password" placeholder="Password" autocomplete="current-password" autofocus required>
  {error}<button>Log in</button>
</form></body></html>"""


def ensure_models():
    MODELS.mkdir(exist_ok=True)
    for name in (MODEL_FILE, VOICES_FILE):
        path = MODELS / name
        if not path.exists():
            print(f"Downloading {name} (one-off, ~115 MB total)...", flush=True)
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(MODEL_URL + name, part)
            part.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def book_dir(book_id):
    if not BOOK_ID.match(book_id) or not (LIBRARY / book_id).is_dir():
        raise HTTPException(404, "Book not found")
    return LIBRARY / book_id


def split_sentences(text):
    out = []
    for sentence in SENTENCE.findall(text):
        while len(sentence) > MAX_CHUNK:
            cut = next(
                (i for sep in (", ", "; ", ": ") if (i := sentence.rfind(sep, MAX_CHUNK // 2, MAX_CHUNK)) > 0),
                sentence.rfind(" ", 0, MAX_CHUNK),
            )
            if cut <= 0:
                cut = MAX_CHUNK
            out.append(sentence[: cut + 1].strip())
            sentence = sentence[cut + 1 :].strip()
        if sentence:
            out.append(sentence)
    return out


def extract_pages(pdf_path):
    """One list of sentences per PDF page."""
    pages = []
    with pymupdf.open(pdf_path) as doc:
        for page in doc:
            text = re.sub(r"([a-z])-\n([a-z])", r"\1\2", page.get_text())  # re-join words hyphenated across lines
            pages.append(split_sentences(re.sub(r"\s+", " ", text).strip()))
    return pages


def to_wav(samples, rate):
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


ensure_models()
LIBRARY.mkdir(exist_ok=True)
kokoro = Kokoro(str(MODELS / MODEL_FILE), str(MODELS / VOICES_FILE))
tts_lock = threading.Lock()
app = FastAPI()


@app.middleware("http")
async def require_login(request: Request, call_next):
    if PASSWORD and request.url.path != "/login" and not hmac.compare_digest(request.cookies.get("session", ""), SESSION_TOKEN):
        if request.url.path.startswith("/api/"):
            return JSONResponse({"detail": "Not logged in"}, status_code=401)
        return RedirectResponse("/login", status_code=303)
    return await call_next(request)


@app.get("/login")
def login_page():
    return HTMLResponse(LOGIN_PAGE.replace("{error}", ""))


@app.post("/login")
def login(request: Request, password: str = Form("")):
    if not PASSWORD or not hmac.compare_digest(password.encode(), PASSWORD.encode()):
        time.sleep(1)  # slows down password guessing
        return HTMLResponse(LOGIN_PAGE.replace("{error}", "<p>Wrong password.</p>"), status_code=401)
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie(
        "session", SESSION_TOKEN, max_age=365 * 24 * 3600,
        httponly=True, samesite="lax", secure=request.url.scheme == "https",
    )
    return resp


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/voices")
def voices():
    return VOICES


@app.get("/api/books")
def list_books():
    books = [read_json(p) for p in LIBRARY.glob("*/meta.json")]
    return sorted(books, key=lambda b: b["last_read"], reverse=True)


@app.post("/api/books")
def upload_book(file: UploadFile):
    data = file.file.read()
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "That file isn't a PDF.")
    book_id = uuid.uuid4().hex[:12]
    folder = LIBRARY / book_id
    folder.mkdir(parents=True)
    (folder / "book.pdf").write_bytes(data)
    pages = extract_pages(folder / "book.pdf")
    if not any(pages):
        shutil.rmtree(folder)
        raise HTTPException(400, "No readable text in this PDF. It's probably scanned images.")
    write_json(folder / "pages.json", pages)
    meta = {
        "id": book_id,
        "title": Path(file.filename or "Untitled").stem,
        "pages": len(pages),
        "page": 0,
        "sentence": 0,
        "last_read": time.time(),
    }
    write_json(folder / "meta.json", meta)
    return meta


@app.get("/api/books/{book_id}")
def get_book(book_id: str):
    folder = book_dir(book_id)
    return {**read_json(folder / "meta.json"), "content": read_json(folder / "pages.json")}


class Progress(BaseModel):
    page: int = Field(ge=0)
    sentence: int = Field(ge=0)


@app.post("/api/books/{book_id}/progress")
def save_progress(book_id: str, progress: Progress):
    folder = book_dir(book_id)
    meta = read_json(folder / "meta.json")
    meta.update(page=progress.page, sentence=progress.sentence, last_read=time.time())
    write_json(folder / "meta.json", meta)
    return {"ok": True}


class Speech(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    voice: str
    # Generating at the reading speed costs proportionally less CPU than speeding up afterwards.
    speed: float = Field(1.0, ge=0.5, le=2.0)


@app.post("/api/tts")
def tts(speech: Speech):
    if speech.voice not in VOICES:
        raise HTTPException(400, "Unknown voice")
    lang = "en-gb" if speech.voice.startswith("b") else "en-us"
    with tts_lock:
        samples, rate = kokoro.create(speech.text, voice=speech.voice, speed=speech.speed, lang=lang)
    return Response(to_wav(samples, rate), media_type="audio/wav")


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}"
    print(f"Reader ready: {url}")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.5, webbrowser.open, [url]).start()
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")

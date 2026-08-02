#!/usr/bin/env python3
"""Ingest Agent (M1): turn anything in inbox/ into atomic, linked vault notes.

Zero dependencies: talks to the local Ollama HTTP API with urllib.
Formats:
  .md/.txt            native
  .rtf/.docx/.html    macOS textutil
  .pdf                pdftotext (brew install poppler)
  .pptx               stdlib zipfile, slide XML text
  .png/.jpg/.jpeg/... local vision model transcribes the image
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INBOX = REPO / "inbox"
VAULT = REPO / "vault"
PROCESSED = REPO / "processed"

import backend

OLLAMA_URL = backend.OLLAMA_URL
VISION_MODEL = os.environ.get("OLLAMA_VISION_MODEL", "llava")

IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic")

SYSTEM_PROMPT = """You distill raw input into atomic notes for a personal knowledge vault.

Rules:
- One note per distinct idea or fact. Small and self-contained.
- Title: short, specific, unique. Body: a few sentences, markdown.
- Wikilinks are the heart of the vault. In every note body, link every
  concept that is (or deserves to be) its own note using [[wikilink]]
  syntax. Reuse titles from the existing notes list whenever one fits;
  invent new [[links]] for concepts worth their own note later.
  A note body without at least one [[wikilink]] is almost always wrong.
- 1-3 lowercase tags per note.

Example body:
"[[Ollama]] runs models like [[Qwen 2.5]] fully locally, so notes never
leave the machine. This enables [[Token Economics]] at zero cost."

Respond with ONLY a JSON array, no prose:
[{"title": "...", "body": "...", "tags": ["..."]}]"""


def ollama_chat(model: str, messages: list[dict]) -> str:
    payload = json.dumps({
        "model": model,
        "stream": False,
        "messages": messages,
        "options": {"temperature": 0.2},
    }).encode()
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat", data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=900) as resp:
        return json.load(resp)["message"]["content"]


def model_available(name: str) -> bool:
    """True if the given model is installed in Ollama."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=5) as r:
            names = [m["name"] for m in json.load(r).get("models", [])]
        return name in names or any(n.split(":")[0] == name.split(":")[0] for n in names)
    except (urllib.error.URLError, OSError, ValueError):
        return False


def extract_pptx(path: Path) -> str:
    """Pull visible text out of slide XML, one paragraph per <a:p>."""
    chunks = []
    with zipfile.ZipFile(path) as zf:
        slides = sorted(n for n in zf.namelist()
                        if re.match(r"ppt/slides/slide\d+\.xml$", n))
        for name in slides:
            xml = zf.read(name).decode(errors="replace")
            paragraphs = [
                " ".join(re.findall(r"<a:t>([^<]*)</a:t>", p))
                for p in re.split(r"</a:p>", xml)
            ]
            text = "\n".join(p for p in paragraphs if p.strip())
            if text:
                chunks.append(f"[Slide {len(chunks) + 1}]\n{text}")
    return "\n\n".join(chunks)


def extract_image(path: Path) -> str:
    """Transcribe an image with a local vision model."""
    encoded = base64.b64encode(path.read_bytes()).decode()
    return ollama_chat(VISION_MODEL, [{
        "role": "user",
        "content": "Transcribe all text in this image and briefly describe "
                   "what it shows. Plain text only.",
        "images": [encoded],
    }])


def extract_text(path: Path) -> str | None:
    suffix = path.suffix.lower()
    if suffix in (".md", ".txt"):
        return path.read_text(errors="replace")
    if suffix in (".rtf", ".docx", ".html", ".htm"):
        out = subprocess.run(
            ["textutil", "-convert", "txt", "-stdout", str(path)],
            capture_output=True, text=True,
        )
        return out.stdout if out.returncode == 0 else None
    if suffix == ".pdf":
        if shutil.which("pdftotext"):
            out = subprocess.run(
                ["pdftotext", str(path), "-"], capture_output=True, text=True
            )
            return out.stdout if out.returncode == 0 else None
        print(f"  skip {path.name}: install pdftotext (brew install poppler)")
        return None
    if suffix == ".pptx":
        return extract_pptx(path)
    if suffix in IMAGE_SUFFIXES:
        if not backend.is_local():
            print(f"  skip {path.name}: images are read by a local vision model, "
                  f"which needs Ollama. Text formats work on any backend.")
            return None
        if not model_available(VISION_MODEL):
            print(f"  skip {path.name}: needs a local vision model. "
                  f"Pull one, e.g.  ollama pull llava  "
                  f"then set OLLAMA_VISION_MODEL=llava")
            return None
        print(f"  vision: {VISION_MODEL}")
        return extract_image(path)
    print(f"  skip {path.name}: format {suffix or '(none)'} not supported yet")
    return None


def parse_notes(raw: str) -> list[dict]:
    match = re.search(r"\[.*\]", raw, re.DOTALL)
    if not match:
        raise ValueError(f"no JSON array in model output:\n{raw[:500]}")
    notes = json.loads(match.group())
    return [n for n in notes if n.get("title") and n.get("body")]


def safe_filename(title: str) -> str:
    return re.sub(r'[/\\:*?"<>|#^\[\]]', "-", title).strip()[:120] or "untitled"


def write_note(note: dict, source: str) -> Path:
    path = VAULT / f"{safe_filename(note['title'])}.md"
    counter = 2
    while path.exists():
        path = VAULT / f"{safe_filename(note['title'])} {counter}.md"
        counter += 1
    tags = ", ".join(note.get("tags", []))
    path.write_text(
        f"---\ntags: [{tags}]\nsource: \"{source}\"\n---\n\n{note['body'].strip()}\n"
    )
    return path


def distill(text: str, filename: str, existing: list[str]) -> list[dict]:
    prompt = (
        f"Existing notes in the vault:\n{json.dumps(existing) if existing else '(none)'}\n\n"
        f"Input file: {filename}\n---\n{text[:12000]}"
    )
    return parse_notes(backend.chat(SYSTEM_PROMPT, prompt, temperature=0.2))


def main() -> None:
    VAULT.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    files = [f for f in sorted(INBOX.iterdir()) if f.is_file() and not f.name.startswith(".")]
    if not files:
        print("inbox empty, nothing to do")
        return

    existing = sorted(p.stem for p in VAULT.glob("*.md"))
    print(f"model: {backend.describe()} · inbox: {len(files)} file(s) · vault: {len(existing)} note(s)")

    for f in files:
        print(f"→ {f.name}")
        try:
            text = extract_text(f)
        except Exception as e:
            print(f"  extract error: {e}")
            continue
        if not text or not text.strip():
            continue
        try:
            notes = distill(text, f.name, existing)
        except Exception as e:
            print(f"  error: {e}")
            continue
        for note in notes:
            path = write_note(note, f.name)
            existing.append(path.stem)
            print(f"  + {path.name}")
        shutil.move(str(f), PROCESSED / f.name)

    print("done")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Ingest Agent (M1): turn anything in inbox/ into atomic, linked vault notes.

Zero dependencies: talks to the local Ollama HTTP API with urllib.
Formats: .md/.txt natively; .rtf/.docx/.html via macOS textutil;
.pdf via pdftotext if installed. Unsupported files are skipped and reported.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INBOX = REPO / "inbox"
VAULT = REPO / "vault"
PROCESSED = REPO / "processed"

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:14b")

SYSTEM_PROMPT = """You distill raw input into atomic notes for a personal knowledge vault.

Rules:
- One note per distinct idea or fact. Small and self-contained.
- Title: short, specific, unique. Body: a few sentences, markdown.
- Link related concepts with [[wikilinks]] inside the body. Prefer titles
  from the existing notes list when they fit; new [[links]] are allowed.
- 1-3 lowercase tags per note.

Respond with ONLY a JSON array, no prose:
[{"title": "...", "body": "...", "tags": ["..."]}]"""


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
    print(f"  skip {path.name}: format {suffix or '(none)'} not supported yet")
    return None


def ollama_chat(user_prompt: str) -> str:
    payload = json.dumps({
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.2},
    }).encode()
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat", data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.load(resp)["message"]["content"]


def parse_notes(raw: str) -> list[dict]:
    match = re.search(r"\[.*\]", raw, re.DOTALL)
    if not match:
        raise ValueError(f"no JSON array in model output:\n{raw[:500]}")
    notes = json.loads(match.group())
    return [n for n in notes if n.get("title") and n.get("body")]


def safe_filename(title: str) -> str:
    return re.sub(r'[/\\:*?"<>|]', "-", title).strip()[:120] or "untitled"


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


def main() -> None:
    VAULT.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    files = [f for f in sorted(INBOX.iterdir()) if f.is_file() and not f.name.startswith(".")]
    if not files:
        print("inbox empty, nothing to do")
        return

    existing = sorted(p.stem for p in VAULT.glob("*.md"))
    print(f"model: {MODEL} · inbox: {len(files)} file(s) · vault: {len(existing)} note(s)")

    for f in files:
        print(f"→ {f.name}")
        text = extract_text(f)
        if not text or not text.strip():
            continue
        prompt = (
            f"Existing notes in the vault:\n{json.dumps(existing) if existing else '(none)'}\n\n"
            f"Input file: {f.name}\n---\n{text[:12000]}"
        )
        try:
            notes = parse_notes(ollama_chat(prompt))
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

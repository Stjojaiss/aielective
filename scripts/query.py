#!/usr/bin/env python3
"""Query Agent (M3): answer questions by walking the vault's wikilink graph.

Not text search, not RAG over chunks: the model picks entry notes, Python
walks the link graph around them, the model answers ONLY from that subgraph,
and every answer ends with the traversal path (the receipt).

Usage:
  python3 scripts/query.py "what do I know about local models?"
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VAULT = REPO / "vault"

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:14b")

MAX_NOTES = 15   # subgraph cap sent to the model
DEPTH = 2        # link hops from entry notes

ENTRY_PROMPT = """You route questions to a markdown knowledge vault.
Given a question and all note titles, pick the 1-3 titles most likely to
hold the answer. Respond with ONLY JSON: {"entries": ["title", ...]}"""

ANSWER_PROMPT = """You answer questions from a personal knowledge vault.
You get the question and a set of notes (title, body).

Rules:
- Answer ONLY from the notes. No outside knowledge.
- If the notes do not cover it, set answer to exactly what is missing
  and covered to false.
- If notes contradict each other, present both sides, do not pick one.
  A contradiction is still an answer from the vault: keep covered true.
- List every note title you actually used in "used".

Respond with ONLY JSON:
{"answer": "...", "used": ["title", ...], "covered": true}"""


def ollama(system: str, user: str) -> dict:
    payload = json.dumps({
        "model": MODEL, "stream": False,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "options": {"temperature": 0.1},
    }).encode()
    req = urllib.request.Request(f"{OLLAMA_URL}/api/chat", data=payload,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resp:
        raw = json.load(resp)["message"]["content"]
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"no JSON in model output:\n{raw[:500]}")
    return json.loads(match.group())


def load_notes() -> dict[str, str]:
    return {p.stem: p.read_text() for p in sorted(VAULT.glob("*.md"))
            if not p.name.startswith("_")}


def body_of(text: str) -> str:
    parts = text.split("---", 2)
    return parts[2].strip() if len(parts) == 3 else text.strip()


def build_graph(notes: dict[str, str]) -> dict[str, set[str]]:
    """Undirected adjacency over existing notes."""
    graph = {t: set() for t in notes}
    for title, text in notes.items():
        for target in re.findall(r"\[\[([^\]|]+)", body_of(text)):
            if target in notes and target != title:
                graph[title].add(target)
                graph[target].add(title)
    return graph


def walk(graph: dict[str, set[str]], entries: list[str]) -> dict[str, list[str]]:
    """BFS from entries. Returns {note: path_from_entry}, capped."""
    paths = {e: [e] for e in entries}
    frontier = list(entries)
    for _ in range(DEPTH):
        nxt = []
        for node in frontier:
            for neighbor in sorted(graph[node]):
                if neighbor not in paths and len(paths) < MAX_NOTES:
                    paths[neighbor] = paths[node] + [neighbor]
                    nxt.append(neighbor)
        frontier = nxt
    return paths


def step(message: str) -> None:
    """One line of progress on stderr, so a slow local model never looks stuck."""
    print(f"  \033[2m{message}\033[0m", file=sys.stderr, flush=True)


def ask(question: str) -> dict:
    notes = load_notes()
    if not notes:
        return {"answer": "The vault is empty.", "paths": [], "covered": False}
    graph = build_graph(notes)

    # Progress goes to stderr so stdout stays a clean, pipeable answer.
    # A local model takes a while; silence reads as a hang.
    step(f"routing the question over {len(notes)} notes...")
    routing = ollama(ENTRY_PROMPT, json.dumps(
        {"question": question, "titles": sorted(notes)}))
    entries = [e for e in routing.get("entries", []) if e in notes] \
        or sorted(notes)[:3]

    paths = walk(graph, entries)
    subgraph = {t: body_of(notes[t])[:1500] for t in paths}

    step(f"walking the graph from {', '.join(entries)} "
         f"({len(subgraph)} notes reached), answering...")
    result = ollama(ANSWER_PROMPT, json.dumps(
        {"question": question,
         "notes": [{"title": t, "body": b} for t, b in subgraph.items()]}))

    used = [u for u in result.get("used", []) if u in paths]
    return {
        "answer": result.get("answer", "").strip(),
        "covered": bool(result.get("covered")),
        "entries": entries,
        "used": used,
        # the walked notes, as titles, so a UI can light up the traversal
        "walk": [paths[u] for u in used],
        "paths": [" → ".join(f"[[{n}]]" for n in paths[u]) for u in used],
    }


def main() -> None:
    if len(sys.argv) < 2:
        print('usage: query.py "your question"')
        sys.exit(1)
    result = ask(" ".join(sys.argv[1:]))
    print(result["answer"])
    if result["paths"]:
        print("\nPath:")
        for p in result["paths"]:
            print(f"  {p}")
    if not result["covered"]:
        print("\n(not covered by the vault)")


if __name__ == "__main__":
    main()

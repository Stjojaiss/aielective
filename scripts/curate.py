#!/usr/bin/env python3
"""Curator Agent (M2): keep the vault clean.

Mechanical analysis first, then two focused model passes:
  pass 1  duplicates + contradictions (content judgment)
  pass 2  link hygiene: fix broken wikilinks, connect orphans
          (orphans and broken links are computed in Python, the model
           only judges what they should point to)

Applied actions:
  merges        losers deleted, links rewired to the kept note
  conflicts     callout in both notes + entry in vault/_conflicts.md,
                never resolved automatically
  link_fixes    broken links retargeted to existing titles
  orphan_links  unconnected notes get a Related line

Safety: the vault lives in git. Review with `git diff vault/`,
undo with `git checkout`. The human stays the judge.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VAULT = REPO / "vault"

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:14b")

CONTENT_PROMPT = """You curate a personal markdown knowledge vault.
You receive every note (title, body). Two jobs:

1. merges: notes stating the SAME idea. keep = better title,
   merged_body = one good body combining all content and [[wikilinks]].
   Only true duplicates, never merely related notes.
2. conflicts: pairs of notes whose factual claims CONTRADICT each other
   (different dates, numbers, or opposite statements about the same thing).
   Read carefully and compare facts across notes. Never resolve, only report.

Respond with ONLY JSON:
{"merges": [{"keep": "title", "remove": ["title"], "merged_body": "..."}],
 "conflicts": [{"a": "title", "b": "title", "reason": "..."}]}"""

LINK_PROMPT = """You fix the link structure of a markdown knowledge vault.
You receive all note titles, a list of BROKEN wikilinks (their target does
not exist), and a list of ORPHAN notes (no links in or out).

1. link_fixes: for each broken link, pick the existing title it should
   point to. If no existing title genuinely fits, skip it.
2. orphan_links: for each orphan, suggest 1-3 existing titles that are
   genuinely related. If nothing fits, skip it. Never force links.

Respond with ONLY JSON:
{"link_fixes": [{"note": "title", "old": "bad target", "new": "Existing Title"}],
 "orphan_links": [{"note": "title", "related": ["Existing Title"]}]}"""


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


def links_in(text: str) -> list[str]:
    return re.findall(r"\[\[([^\]|]+)", text)


def note_path(title: str) -> Path:
    return VAULT / f"{title}.md"


def replace_link(text: str, old: str, new: str) -> str:
    return re.sub(r"\[\[" + re.escape(old) + r"\]\]", f"[[{new}]]", text)


def save(notes: dict[str, str], title: str, text: str) -> None:
    notes[title] = text
    note_path(title).write_text(text)


def main() -> None:
    notes = load_notes()
    if len(notes) < 2:
        print("vault too small to curate")
        return
    report = []

    # --- mechanical analysis ---------------------------------------------
    linked = set()   # notes with any connection
    broken = []      # (note, bad target)
    for title, text in notes.items():
        for target in links_in(body_of(text)):
            if target in notes:
                linked.add(title)
                linked.add(target)
            else:
                broken.append((title, target))
    orphans = sorted(set(notes) - linked)
    print(f"model: {MODEL} · vault: {len(notes)} note(s) · "
          f"broken links: {len(broken)} · orphans: {len(orphans)}")

    # --- pass 1: duplicates + contradictions ------------------------------
    digest = json.dumps([{"title": t, "body": body_of(x)[:1200]}
                         for t, x in notes.items()])
    content = ollama(CONTENT_PROMPT, digest)

    for m in content.get("merges", []):
        keep = m.get("keep")
        removed = [r for r in m.get("remove", []) if r in notes and r != keep]
        if keep not in notes or not removed or not m.get("merged_body"):
            continue
        save(notes, keep,
             notes[keep].replace(body_of(notes[keep]), m["merged_body"].strip()))
        for loser in removed:
            note_path(loser).unlink()
            del notes[loser]
            for title in list(notes):
                fixed = replace_link(notes[title], loser, keep)
                if fixed != notes[title]:
                    save(notes, title, fixed)
        report.append(f"merged {removed} into '{keep}'")

    conflicts_file = VAULT / "_conflicts.md"
    for c in content.get("conflicts", []):
        a, b = c.get("a"), c.get("b")
        if a not in notes or b not in notes:
            continue
        line = f"- [[{a}]] vs [[{b}]]: {c.get('reason', '')} ({date.today()})\n"
        header = "# Conflicts\n\nFlagged by the Curator Agent. Human decides.\n\n"
        existing = conflicts_file.read_text() if conflicts_file.exists() else header
        if line not in existing:
            conflicts_file.write_text(existing + line)
        for title, other in ((a, b), (b, a)):
            if "⚠️ conflict" not in notes[title]:
                save(notes, title, notes[title].rstrip() +
                     f"\n\n> [!warning] ⚠️ conflict\n> Contradicts [[{other}]], see [[_conflicts]].\n")
        report.append(f"conflict flagged: '{a}' vs '{b}'")

    # --- pass 2: link hygiene (skip if nothing to do) ----------------------
    if broken or orphans:
        hygiene = ollama(LINK_PROMPT, json.dumps({
            "titles": sorted(notes),
            "broken_links": [{"note": n, "target": t} for n, t in broken],
            "orphans": orphans,
        }))

        for fix in hygiene.get("link_fixes", []):
            title, old = fix.get("note"), (fix.get("old") or "").strip("[]")
            new = (fix.get("new") or "").strip("[]")
            if title not in notes or new not in notes or old == new or new == title:
                continue
            fixed = replace_link(notes[title], old, new)
            if fixed != notes[title]:
                save(notes, title, fixed)
                report.append(f"link fix in '{title}': [[{old}]] → [[{new}]]")

        for o in hygiene.get("orphan_links", []):
            title = o.get("note")
            related = [r for r in o.get("related", []) if r in notes and r != title]
            if title not in orphans or not related or "Related:" in notes.get(title, ""):
                continue
            links = ", ".join(f"[[{r}]]" for r in related)
            save(notes, title, notes[title].rstrip() + f"\n\nRelated: {links}\n")
            report.append(f"orphan '{title}' linked to {related}")

    if report:
        print("\n".join(f"  · {line}" for line in report))
        print(f"{len(report)} action(s) applied. Review with: git diff vault/")
    else:
        print("vault is clean, nothing to do")


if __name__ == "__main__":
    sys.exit(main())

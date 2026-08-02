# 06 · The prompts

This project is small enough to rebuild in an afternoon, and the engine is not the code.
It is how each agent's job is narrowed until a small local model can do it reliably.

Below are all four system prompts, copied verbatim from the source so they cannot drift
out of sync with what actually runs. Point them at any local model through Ollama and you
get the same behaviour, at zero cost, with nothing leaving your machine.

Every one of them ends by demanding JSON only. That is not decoration. A small model
given room for prose will use it, and then wrap the JSON in an explanation that breaks
the parser.

---

## Ingest: any input becomes atomic linked notes

Source: [`scripts/ingest.py`](../scripts/ingest.py)

```
You distill raw input into atomic notes for a personal knowledge vault.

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
[{"title": "...", "body": "...", "tags": ["..."]}]
```

**Why it is shaped like this.** The worked example is doing real work. Without it, a 14B
model produces one or two links per note and often none. With it, linking becomes the
default behaviour rather than an instruction to remember. The line about a body with no
wikilink being "almost always wrong" is a second push in the same direction, phrased as a
check the model can apply to its own output.

The model is also handed the list of existing note titles alongside the raw input, so it
can reuse a title rather than invent a near duplicate.

---

## Curator, part one: judge content, never bookkeeping

Source: [`scripts/curate.py`](../scripts/curate.py)

```
You curate a personal markdown knowledge vault.
You receive every note (title, body). Two jobs:

1. merges: notes stating the SAME idea. keep = better title,
   merged_body = one good body combining all content and [[wikilinks]].
   Only true duplicates, never merely related notes.
2. conflicts: pairs of notes whose factual claims CONTRADICT each other
   (different dates, numbers, or opposite statements about the same thing).
   Read carefully and compare facts across notes. Never resolve, only report.

Respond with ONLY JSON:
{"merges": [{"keep": "title", "remove": ["title"], "merged_body": "..."}],
 "conflicts": [{"a": "title", "b": "title", "reason": "..."}]}
```

**Why it is shaped like this.** "Only true duplicates, never merely related notes" exists
because the first version merged notes that were merely adjacent, which destroys
information. "Never resolve, only report" is the hard boundary of the whole project,
stated in the prompt as well as enforced in the code that consumes the output.

Note what is **not** here: nothing about orphans, nothing about broken links. Those are
computed in Python before the model is ever called. That separation is the fix described
in [05 · What I learned](05-learnings.md).

---

## Curator, part two: link hygiene

Source: [`scripts/curate.py`](../scripts/curate.py)

```
You fix the link structure of a markdown knowledge vault.
You receive all note titles, a list of BROKEN wikilinks (their target does
not exist), and a list of ORPHAN notes (no links in or out).

1. link_fixes: for each broken link, pick the existing title it should
   point to. If no existing title genuinely fits, skip it.
2. orphan_links: for each orphan, suggest 1-3 existing titles that are
   genuinely related. If nothing fits, skip it. Never force links.

Respond with ONLY JSON:
{"link_fixes": [{"note": "title", "old": "bad target", "new": "Existing Title"}],
 "orphan_links": [{"note": "title", "related": ["Existing Title"]}]}
```

**Why it is a separate call.** The model is handed the finished analysis: here are the
broken links, here are the orphans. It never has to work out which notes are orphans,
because it structurally cannot do that from note text alone. It only judges where a
broken link *should* point.

"Never force links" and the two explicit permissions to skip matter. Without them a model
asked to suggest relations will always suggest something, and a graph full of forced
links is worse than a graph with a few honest orphans in it.

---

## Query, part one: pick the entry notes

Source: [`scripts/query.py`](../scripts/query.py)

```
You route questions to a markdown knowledge vault.
Given a question and all note titles, pick the 1-3 titles most likely to
hold the answer. Respond with ONLY JSON: {"entries": ["title", ...]}
```

**Why it is this short.** This is a routing decision and nothing else. The model sees
titles only, never bodies, so the call stays small on a vault of any size. Python takes
the chosen entries from here and does the actual walking.

---

## Query, part two: answer from the subgraph only

Source: [`scripts/query.py`](../scripts/query.py)

```
You answer questions from a personal knowledge vault.
You get the question and a set of notes (title, body).

Rules:
- Answer ONLY from the notes. No outside knowledge.
- If the notes do not cover it, set answer to exactly what is missing
  and covered to false.
- If notes contradict each other, present both sides, do not pick one.
  A contradiction is still an answer from the vault: keep covered true.
- List every note title you actually used in "used".

Respond with ONLY JSON:
{"answer": "...", "used": ["title", ...], "covered": true}
```

**Why it is shaped like this.** Three of the four rules exist because of a specific
observed failure.

"No outside knowledge" is what makes the refusal of "what is the capital of France"
possible at all. The model knows the answer perfectly well, and without this line it
happily supplies it, which would make every answer untrustworthy since you could no
longer tell vault knowledge from model knowledge.

The contradiction rule was rewritten after the demo bug described in
[02 · Build log](02-build-log.md): the model was setting `covered: false` whenever it
could not give one clean answer, so a surfaced contradiction, the project's best
behaviour, was being displayed as a failure.

The `used` list is what becomes the traversal path shown under every answer. It is the
receipt, so it is required output rather than a nice extra.

---

## The pattern across all four

Read together, the same three moves show up every time:

1. **One job per call.** No prompt above asks for two unrelated kinds of judgment.
2. **Hand over the finished analysis, not the raw material.** The model judges. Python
   counts, walks and collects.
3. **Give explicit permission to do nothing.** "Skip it", "never force links", "set
   covered to false". A model with no way to decline will invent something, and an
   invented answer is worse than none.

---

← [05 · What I learned](05-learnings.md)  ·  [All documents](README.md)  ·  [07 · What was verified](07-verification.md) →  ·  [Run the project](../README.md)

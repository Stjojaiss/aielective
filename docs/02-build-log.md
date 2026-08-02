# 02 · Build log

Written session by session while building, not reconstructed afterwards. Each entry
follows the same three lines: what I did, why I did it, and what it taught me. The
original entries were kept in German in my own vault, and are translated here.

Oldest first.

---

## 2026-07-07 · Kickoff

**What.** Picked the project and wrote the one page proposal, which took four
iterations: rough structure, then a designed PDF, then a heavy cut for less text, then
the course requirements folded in. Created the `aielective` repository, built the M1
ingest pipeline, and tested it end to end against a local `qwen2.5:3b`.

**Why.** The proposal was due within the week, and the final deadline sat in the same
period as my main project submission. Starting M1 early was the only way to defuse
that collision.

**Learned.** The system Python on macOS is 3.9, so `from __future__ import annotations`
is needed for modern type hints. More interesting: a 3B model already produces usable
atomic notes. It does not link them proactively though, so the prompt needed tuning
rather than a bigger model.

---

## 2026-07-07 · M1 v0.2, multi format and wikilinks

**What.** Ingest now handles PDF via `pdftotext`, PPTX by unzipping the slide XML with
the standard library, and images through a local vision model. Added the wikilink rule
with a worked example to the system prompt. Tested end to end on all three formats and
generated six notes.

**Why.** "No format left behind" was the M1 success criterion from the proposal. A
knowledge system that only accepts markdown does not survive contact with real
material, which arrives as slides and photos of whiteboards.

**Learned.** The local vision model reads whiteboard photos reliably, transcribing the
bullets correctly with no cloud OCR involved. The 14B model does set wikilinks, but
noisily: `[[curator]]` where `[[Curator Agent]]` exists, and an invented `[[wikiloop]]`
pointing nowhere.

I deliberately did **not** clean that up mechanically. Tidying exactly that kind of mess
is the Curator Agent's job in M2, so the noise became free test data instead of a
problem to solve twice.

---

## 2026-07-07 · M2 Curator built

**What.** `scripts/curate.py`: duplicate merging including rewiring links onto the
surviving note, contradiction flags as a callout in both notes plus a `_conflicts.md`
listing, broken link repair, and orphan reconnection. Tested with a planted duplicate
and a planted date contradiction, July 20 against July 27. Both were caught.

**Why.** The link noise from M1 was the test data, and the Curator is the heart of the
memory hygiene thesis. If this agent does not work, the project has no claim.

**Learned, and this is the most important entry in the log.** Version one used one large
prompt that asked the model to do everything at once. It **missed the contradiction
entirely** and misjudged which notes were orphans, because a note cannot see its own
incoming links from its own text.

Version two does the graph analysis deterministically in Python, orphans and broken
links included, and gives the model only narrow judgment jobs in two separate calls.
Both failures disappeared immediately.

The lesson: give small models narrow jobs and keep the bookkeeping in code. That is
precisely the small model skill the course brief calls valuable, and I now had it as a
failure I fixed rather than a principle I read.

---

## 2026-07-08 · M3 Query Agent and web UI

**What.** `scripts/query.py`, where the model picks entry notes, Python runs a breadth
first search across the wikilink graph, the model answers only from that subgraph, and
the answer ends with the traversal path. Plus `scripts/serve.py`, the web UI as a single
standard library file on `localhost:8765`.

**Why.** This is the core thesis of the project: answers with receipts instead of RAG
chunks.

**Tested.** The deadline question was answered correctly **and** the planted July 20
against July 27 conflict was surfaced in the answer rather than silently resolved to one
side. "What is the capital of France" was refused cleanly, with no outside knowledge
leaking in even though the base model obviously knows it.

**Status.** M1 to M3 complete, nineteen days before the deadline. Remaining: the pitch,
bundling the portfolio, and the text to speech stretch goal.

---

## 2026-07-22 · Demo, and a bug the demo exposed

**What.** Recorded a demo clip of the running system. Rebuilt the web UI to draw the
vault as a force directed graph that dims everything except the notes the agent actually
walked, then re-recorded the demo against that new UI. Reworked the pitch deck twice:
first reframing it around how the app works instead of what it is, then cutting it down
to a five minute run with the rest kept as backup slides for questions.

**Why.** A path printed as text is a claim. A path lit up in a graph is evidence. The
receipt idea only lands emotionally if you can see the subgraph light up.

**Learned.** Building the demo found a real bug that testing had not. Answers that
surfaced a contradiction were being tagged "not covered by vault", because the model set
`covered: false` whenever it could not give one clean answer. That is wrong: a surfaced
contradiction is a successful answer from the vault, not a failure to answer. Fixed in
the prompt by stating it explicitly, which is the line "a contradiction is still an
answer from the vault: keep covered true".

Second lesson, about the visualization: the graph view is built from the same
`build_graph()` function the Query Agent walks. That was a deliberate choice so the
picture cannot drift away from the actual retrieval. A pretty diagram that shows a path
the answer did not take would be worse than no diagram.

---

## 2026-07-28 · Make it plug and play

**What.** Wrote `start.py`, a menu that checks whether Ollama is running, lets you pick a
model, and drives ingest, curate, query and the web UI from one place. Added
`run.command`, `run.sh` and `run.bat` as double click wrappers. Enriched the shipped
vault so the graph is worth looking at on first launch. Bundled the portfolio.

**Why.** Up to this point running the project meant knowing which of four scripts to
call and which environment variable to set. Everything a reviewer has to work out for
themselves is a place where the project fails silently in someone else's hands.

**Learned.** The shipped vault matters more than expected. An empty vault makes a
knowledge tool look broken on first run, since every question is honestly refused. With
notes already in it, the first question a new user asks gets a real answer with a real
path, and the point of the project lands within a minute.

---

## 2026-08-02 · Restructure the repository around the story

**What.** Reorganized the repository so the path to the product is readable from the
repository itself rather than only from the PDF: this `docs/` folder, a rewritten front
page README, and a written record of the discarded ideas that until now only existed in
my head and in commit messages.

**Why.** The deadline moved, and the submission requirement is a well structured
repository that a stranger can clone, run and understand, including how it came about
and what was abandoned along the way. A PDF is a snapshot. The repository is the thing
that stays.

**Learned.** Writing down the discarded ideas was harder than writing down the decisions,
and more useful. A decision log records what I chose. It quietly hides the fact that
most of the thinking went into things that are not in the final code at all.

---

← [01 · Where the idea came from](01-origin.md)  ·  [All documents](README.md)  ·  [03 · Decision log](03-decisions.md) →  ·  [Run the project](../README.md)

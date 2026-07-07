# Decision Log

Every notable decision with its reasoning. Newest at the bottom. Required for the course portfolio ("nachvollziehbar").

## 2026-07-07 · Project chosen

**Decision:** Build "A Second Brain That Maintains Itself": an agentic curation layer (Ingest, Curator, Query) on a markdown vault.
**Why:** I already run an Obsidian vault as a personal knowledge base and hit its limits weekly (duplicates, contradictions, orphan notes). The project formalizes a real need instead of inventing a demo. Memory hygiene for agents is an open research problem, not tutorial material.
**Alternatives considered:** AR field guide generator, self-explaining codebase, adaptive learning engine, multi-agent dashboard. Rejected for weaker fit between effort, originality, and personal use.

## 2026-07-07 · Fully local stack

**Decision:** OpenCode as agent runtime, Ollama for models (qwen2.5-coder:14b default), plain Python with zero dependencies for pipelines.
**Why:** Privacy (personal notes never leave the machine), zero running cost (only my own hardware), and the deliberate exercise of getting real work out of small local models. Token economics and local-vs-cloud weighing are exactly the skills the course values.
**Trade-off accepted:** Local models are weaker than frontier cloud models. The evaluation of where that ceiling sits is part of the academic outcome, not a bug.

## 2026-07-07 · Vault lives inside the repo

**Decision:** The project operates on `vault/` inside this repository, not directly on my private Obsidian vault.
**Why:** The submission must include the full project directory; a self-contained vault makes the project portable and reviewable. My private vault stays private. Pointing the pipeline at another vault later is a one-line change.

## 2026-07-07 · M1 format support

**Decision:** Ingest supports md/txt natively, rtf/docx/html via macOS textutil, pdf via pdftotext when installed. Images and pptx deferred.
**Why:** Ship a working end-to-end loop first, then widen the funnel. textutil and pdftotext keep the zero-dependency rule intact.

## 2026-07-07 · Images via local vision model

**Decision:** Images are transcribed by gemma4:26b (vision-capable, already pulled) through the same Ollama API, then distilled like any text. No OCR library, no cloud vision API.
**Why:** Keeps the zero-dependency and fully-local rules intact. One code path for all formats: extract text, then distill.

## 2026-07-07 · Wikilinks enforced by prompt, not post-processing

**Decision:** The system prompt demands wikilinks in every note body, with an example. No mechanical post-processing that injects links.
**Why:** Links should carry meaning, not string matches. Trade-off: small models sometimes produce noisy links ([[curator]] vs [[Curator Agent]]). Cleaning that up is exactly the Curator Agent's job (M2), so the noise becomes test data.

## 2026-07-07 · Curator: mechanical analysis first, model second

**Decision:** Orphans and broken wikilinks are computed in Python (graph analysis), the model only judges content: what duplicates what, what contradicts what, where a broken link should point. Two focused model calls instead of one big one.
**Why:** First version asked the model to do everything in one call and it missed a planted date contradiction and misjudged orphans (it cannot see incoming links). Splitting judgment from bookkeeping fixed both: the planted July 20 vs July 27 conflict was caught immediately. Lesson: give small models narrow jobs and do the deterministic work in code.

## 2026-07-07 · Git as the curator's undo button

**Decision:** The curator applies changes directly, no interactive confirmation. Review happens via `git diff vault/`, undo via `git checkout`.
**Why:** An approval prompt per action would make nightly runs impossible. Git gives full auditability for free, and conflicts (the genuinely dangerous case) are never auto-resolved anyway.

## 2026-07-08 · Query: graph traversal instead of RAG chunks

**Decision:** The Query Agent routes the question to entry notes (model), walks the wikilink graph around them in Python (BFS, depth 2, capped), and answers only from that subgraph. Every answer ends with the traversal path. Uncovered questions are refused, not guessed.
**Why:** This is the project's core claim: answers with receipts. A chunk-based RAG answer cannot say WHY it knows something; a path like [[Deadline]] → [[Presentation Date]] can. Same pattern as the Curator: deterministic graph work in code, narrow judgment jobs for the model.
**Verified:** deadline question answered correctly AND the planted July 20/27 conflict was surfaced in the answer instead of silently picking a side; "capital of France" was refused.

## 2026-07-08 · Web UI as a single stdlib file

**Decision:** http.server + one embedded HTML page, no framework, no build step.
**Why:** The UI's only job is the demo: ask, read answer, see the path. A framework would add nothing but submission weight. Zero-dependency rule holds across the whole project.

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

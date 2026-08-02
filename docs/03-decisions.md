# 03 · Decision log

Every notable decision with its reasoning and its trade-off. Written at the time the
decision was made, newest at the bottom.

For the decisions that went the other way, the things I considered and threw out, see
[04 · Ideas I discarded](04-discarded-ideas.md).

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

## 2026-07-22 · The graph view is drawn from the same function the agent walks

**Decision:** The force-directed graph in the web UI is built from `build_graph()`, the exact function the Query Agent traverses, rather than from a separate export or a prettier derived structure.
**Why:** A visualization that can disagree with the retrieval is worse than no visualization, because it would show a path the answer did not actually take and nobody would notice. Binding them to one function makes that class of lie impossible rather than merely unlikely.
**Trade-off accepted:** The layout is constrained by what the real graph looks like, so the demo cannot be made to look tidier than the vault genuinely is.

## 2026-07-22 · A surfaced contradiction counts as a covered answer

**Decision:** When the vault holds two contradicting notes, the answer keeps `covered: true` and presents both sides, instead of falling back to "not covered by vault".
**Why:** Found while recording the demo: the model was setting `covered: false` whenever it could not produce one clean answer, so the project's best behaviour was being displayed as a failure. Surfacing a contradiction is a successful answer from the vault. The distinction that matters is whether the vault holds the material, not whether the material agrees with itself.
**Fixed in:** the answer prompt, by stating the rule explicitly rather than by post-processing the flag.

## 2026-07-28 · One menu instead of four scripts

**Decision:** `start.py` became the front door: it checks that Ollama is running, lets the user pick a model, and drives ingest, curate, query and the web UI. The four scripts remain directly callable for anyone who prefers them.
**Why:** Every step a reviewer has to work out for themselves is a place where the project fails in someone else's hands. Knowing which of four scripts to run and which environment variable to set is exactly that kind of step.
**Trade-off accepted:** A menu is not a compiled application. It still needs Python and Ollama present. See [04 · Ideas I discarded](04-discarded-ideas.md) for why a packaged binary was considered and dropped.

## 2026-07-28 · Ship the vault with real notes in it

**Decision:** The repository ships a populated `vault/`, not an empty folder.
**Why:** A knowledge tool with an empty vault looks broken on first run, because the honest answer to every question is a refusal. With notes already present, the first question a new user asks returns a real answer with a real traversal path, and the point of the project lands inside a minute.
**Trade-off accepted:** The shipped notes are mine, so a reviewer sees my subject matter first. Menu option 2 imports their own notes whenever they want to replace it.

## 2026-08-03 · One provider seam, local by default

**Decision:** All three agents now call `scripts/backend.py` instead of talking to Ollama directly. It picks a backend from the environment: an Anthropic key, an OpenAI-compatible key, or, when neither is set, local Ollama.
**Why:** Evaluating this project required a nine gigabyte download before the first question. That is a reasonable price for adopting it and an unreasonable one for looking at it. Everything above the seam is unchanged, so the shortcut costs the project nothing architecturally.
**Why it does not undermine the local-first claim:** local remains the default and the argued position; the cloud path is opt-in, a pasted key is held in memory for the session and never written to disk, and both the launcher and the README state that notes leave the machine in that mode. See [04 · Ideas I discarded](04-discarded-ideas.md#2-cloud-models-as-the-default), where the rejected idea was cloud *as the default*, which is still rejected.
**Trade-off accepted:** one more file and one more code path to keep honest. Reading images stays local-only, because transcription needs a local vision model, so image ingest is skipped with a message on cloud backends.
**Detail worth recording:** current Claude models reject `temperature` with a 400, so the Anthropic path deliberately sends no sampling parameters, unlike the Ollama path. Thinking is on by default there and shares the `max_tokens` budget with the answer, so the budget is generous and the effort level low. Neither is guesswork; both come from the current API reference.

## 2026-08-02 · The repository is the deliverable, not the PDF

**Decision:** Restructured so the full path to the product lives in `docs/` inside the repository, including a written record of discarded ideas, with the PDF and deck kept as the polished artifacts in `portfolio/`.
**Why:** A PDF is a snapshot of one moment and it goes stale the day after it is exported. The repository is what someone clones, runs and reads afterwards. If the reasoning only exists in an attachment, it effectively stops existing once the attachment is filed away.
**Trade-off accepted:** Some material now exists in two places, the documents here and the illustrated PDF. The documents in `docs/` are the source of truth if they ever disagree.

---

← [02 · Build log](02-build-log.md)  ·  [All documents](README.md)  ·  [04 · Ideas I discarded](04-discarded-ideas.md) →  ·  [Run the project](../README.md)

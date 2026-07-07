# Portfolio — A Second Brain That Maintains Itself

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

This document is the entry point into the portfolio. It should be understandable even if you have never heard of this project. For the full decision-by-decision trail see [`decision-log.md`](decision-log.md); for the raw session-by-session narrative see [`journal-export.md`](journal-export.md).

## The problem, in one paragraph

I run an Obsidian vault as my personal knowledge base and hit the same wall every note-taking tool eventually hits: duplicates pile up, old notes contradict new ones, notes nobody links to become invisible, and there is no honest answer to "what do I actually know about X?" Search does not fix this because the problem is not finding text, it is that nobody curates the knowledge.

## The idea, in one diagram

```
inbox/  →  Ingest Agent  →  vault/ (markdown notes, wikilink graph)
                               ↑↓
                          Curator Agent (merge, flag, link)
                               ↓
                          Query Agent (graph traversal, answers with source path)
```

Three agents, each with one job, all running on local models through Ollama and OpenCode. No cloud, no cost, no data leaves the machine.

| Agent | Job | Success looks like |
|---|---|---|
| Ingest | Any format in (md, txt, pdf, pptx, images, rtf/docx/html), atomic linked notes out | Zero manual formatting |
| Curator | Merge duplicates, flag contradictions, fix broken links, connect orphans | Vault stays clean without me |
| Query | Answer by walking the graph, not by text search | Every answer shows its source path |

## Why this is more than a RAG demo

Standard retrieval pipelines solve *reading*: embed documents, search, paste into a prompt. This project targets *knowing*: consolidation, conflict resolution, and forgetting — what agent research calls memory hygiene. These are open problems, not solved ones, and a vault I use daily is an honest testbed for how far local models can carry them.

## What exists, and what I verified

All three milestones were built and tested end to end within two days (2026-07-07 and 2026-07-08), well ahead of the July 27 deadline. Every claim below was run, not just written:

**M1 — Ingest.** Fed a PDF, a PPTX, and a photo of a whiteboard into `inbox/`. Got back six atomic, tagged, linked markdown notes with correct source attribution. The vision-capable local model (gemma4:26b) transcribed the whiteboard photo's three bullet points correctly with zero cloud OCR.

**M2 — Curator.** Planted a duplicate note and a factual contradiction (two notes claiming different dates for the same event) on purpose. First version of the curator missed the contradiction entirely — it judged everything in one large prompt and could not hold both the content judgment and the link bookkeeping at once. Splitting the work (deterministic graph analysis in Python, two narrow model calls for judgment only) fixed it: the second run merged the duplicate correctly and caught the date conflict, flagging both notes instead of silently picking a side.

**M3 — Query.** Asked "when is the course deadline and what happens that day?" — got the correct answer *and* an explicit surfacing of the still-unresolved date conflict, with a traversal path (`[[Coding Course Final Deadline]] → [[Presentation Date July 20]]`) showing exactly how the system got there. Asked "what is the capital of France?" — the system refused instead of guessing, because the vault does not contain that fact. Both behaviors are the actual point of the project: answers with receipts, not answers with confidence.

A local web UI (`scripts/serve.py`, one dependency-free Python file) makes this usable without a terminal:

![Web UI](webui-screenshot.png)

## The most important lesson so far

Small local models are not weaker versions of large cloud models that you use the same way and get worse results. They need narrower jobs. Every place in this project where a single model call was asked to do two things at once (judge content AND track graph structure; judge duplicates AND judge contradictions in one pass), it silently failed at one of them. Every place where the deterministic, mechanical part (graph traversal, link detection, orphan detection) was moved into plain Python and the model was left with one narrow judgment call, it succeeded. This is the practical shape of "token efficiency and knowing what small models can do" — the skill explicitly named as valuable in the course brief — not an abstract principle but a debugging habit.

## Stack and why

OpenCode as the agent runtime, Ollama for local inference (qwen2.5-coder:14b for text, gemma4:26b for vision), plain Python (standard library only, no pip dependencies anywhere in the project) for every pipeline. This was a deliberate choice, not a default: privacy (personal notes never leave the machine), zero running cost (only the hardware I already own), and forcing the exercise of getting real, reviewable work out of models that fit on a laptop. The trade-off — local models are weaker than frontier cloud models — is not hidden; where that ceiling sits in practice is part of the academic outcome, argued with evidence above rather than asserted.

## Repository map

```
aielective/
├── scripts/
│   ├── ingest.py     M1 — any format in, atomic linked notes out
│   ├── curate.py     M2 — merge duplicates, flag conflicts, fix links
│   ├── query.py      M3 — graph-traversal answers with source paths
│   └── serve.py       M3 — local web UI (localhost:8765)
├── .opencode/agent/   curator.md, query.md — interactive OpenCode agents
├── vault/            the knowledge base itself (markdown + wikilinks)
├── inbox/            drop new material here
├── processed/        ingested inputs, moved out of the inbox
└── portfolio/
    ├── PORTFOLIO.md        this document
    ├── decision-log.md     every decision, with reasoning, timestamped
    └── webui-screenshot.png
```

Full commit history in git is itself part of the trail: four commits, one per milestone plus the initial scaffold, each with a message explaining what changed and why.

## Status and what's left

- [x] M1 Ingest — done 2026-07-07
- [x] M2 Curator — done 2026-07-07
- [x] M3 Query + web UI — done 2026-07-08
- [ ] Run the pipeline on real coursework and vault material for a week, to get genuine (not planted) failure cases for the final evaluation
- [ ] 15-minute pitch with live demo
- [ ] Stretch: spoken answers via a local text-to-speech model (Chatterbox, already set up separately)

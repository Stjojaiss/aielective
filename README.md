# A Second Brain That Maintains Itself

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

A local agentic layer for a personal knowledge vault: it ingests anything, keeps itself clean, and answers with receipts. Runs entirely on local hardware via OpenCode and Ollama. No cloud, no cost, no data leaves the machine.

## Architecture

```
inbox/  →  Ingest Agent  →  vault/ (markdown notes, wikilink graph)
                               ↑↓
                          Curator Agent (merge, flag, link)
                               ↓
                          Query Agent (graph traversal, answers with source path)
```

| Agent | Job | Success looks like |
|---|---|---|
| Ingest | Any format in, atomic linked notes out | Zero manual formatting |
| Curator | Merge duplicates, flag contradictions, link orphans | Vault stays clean without me |
| Query | Walk the graph, not text search | Every answer shows its source path |

## Requirements

- [Ollama](https://ollama.com) running locally (`ollama serve`), with at least one model pulled (default: `qwen2.5-coder:14b`)
- [OpenCode](https://opencode.ai) for interactive agent sessions
- Python 3 (system Python is enough, no dependencies)

## Usage

Drop files into `inbox/`, then:

```sh
python3 scripts/ingest.py            # default model
OLLAMA_MODEL=qwen2.5:3b python3 scripts/ingest.py   # smaller/faster model
```

Distilled atomic notes land in `vault/`, processed inputs move to `processed/`.

Run the Curator (duplicates, contradictions, link hygiene):

```sh
python3 scripts/curate.py
git diff vault/    # review the curator's work; git checkout to undo
```

Contradictions are never resolved automatically: both notes get a warning callout and the pair is listed in `vault/_conflicts.md` for the human to decide.

Ask the vault (CLI or web UI):

```sh
python3 scripts/query.py "when is the course deadline?"
python3 scripts/serve.py    # web UI at http://localhost:8765
```

The Query Agent picks entry notes, Python walks the wikilink graph around them, and the model answers only from that subgraph. Every answer ends with the traversal path, and questions the vault cannot answer are refused instead of guessed.

The web UI draws the vault as a force-directed graph. Ask a question and everything dims except the notes the agent walked: path edges turn green, the entry note pulses. Drag a note to move it, scroll to zoom, hover to trace its links. The picture is built from the same `build_graph()` the agent walks, so it cannot drift from the retrieval.

Interactive agent sessions (custom agents defined in `.opencode/agent/`):

```sh
opencode
```

## Milestones

- **M1 Ingest (Jul 13):** inbox in, clean linked notes out
- **M2 Curator (Jul 20):** scheduled duplicate and contradiction pass
- **M3 Query (Jul 27):** graph answers with reasoning paths, local web UI
- **Stretch:** spoken answers via local text-to-speech

## Portfolio

Decision log and build journal live in `portfolio/`. Every notable decision is recorded with its reasoning, as required for the course submission.

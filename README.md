# A Second Brain That Maintains Itself

**A local agentic layer for a personal knowledge vault. It ingests anything, keeps itself
clean, and answers with receipts.**

Everything runs on your own hardware through Ollama. No cloud, no account, no API key, no
cost, and nothing leaves the machine. Zero pip dependencies: the Python standard library
only.

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

![The vault as a live graph, with the notes the agent walked lit up](portfolio/demo-shots/2-local-models-why.png)

*Ask a question and the notes the agent actually walked light up green while the rest
dims. The path under the answer is the receipt.*

---

## Run it in three steps

No account, no API key, no cloud bill. Works on macOS and Linux, and on Windows through
`run.bat`. The vault already ships with notes, so you can ask it something the moment it
starts.

**1. Get the project.**

[**Download it as a ZIP**](https://github.com/zebraaigency-ux/aielective/archive/refs/heads/main.zip)
and unzip it, or clone it:

```sh
git clone https://github.com/zebraaigency-ux/aielective.git
cd aielective
```

**2. Install [Ollama](https://ollama.com)** (free, no sign-up) and pull a model once:

```sh
ollama pull qwen2.5-coder:14b     # recommended, about 9 GB
ollama pull qwen2.5:3b            # lighter alternative, about 2 GB
```

**3. Start it.**

```sh
python3 start.py
```

Or just **double-click `run.command`** on macOS, or `run.bat` on Windows.

That is everything. Python 3 is already on macOS and Linux, and there is nothing to
`pip install` because the project uses only the standard library.

### What you get

`start.py` is a friendly menu. It checks that Ollama is running, lets you pick a model,
and drives the whole system:

| Option | What it does |
|---|---|
| **1 Add files** | Distill everything in `inbox/` into the vault |
| **2 Import notes** | Copy notes from any folder, an Obsidian vault, an export, a messy Downloads folder, then distill them |
| **3 Clean up** | Merge duplicates, flag contradictions, repair links |
| **4 Ask a question** | Answered from your notes, with the source path |
| **5 Open the web UI** | The live graph at `localhost:8765` |
| **6 Change model** | Switch between installed Ollama models |

---

## What it actually does

Every note-taking system dies the same death. The problem is not storage and it is not
search. The problem is that nobody curates the knowledge: duplicates pile up, old notes
contradict new ones, orphan notes go invisible.

So this is not another search box. It is an agent that does the curation a human never
gets around to doing.

```
inbox/  ->  Ingest Agent  ->  vault/ (markdown notes, wikilink graph)
                                 ^ |
                                 | v
                            Curator Agent (merge, flag, link)
                                   |
                                   v
                            Query Agent (graph traversal, answer with source path)
```

| Agent | Job | Success looks like |
|---|---|---|
| **Ingest** | Any format in, atomic linked notes out | Zero manual formatting |
| **Curator** | Merge duplicates, flag contradictions, link orphans | The vault stays clean without me |
| **Query** | Walk the graph, not text search | Every answer shows its source path |

**The design rule behind all three:** do the deterministic work in plain Python, graph
traversal, link detection, orphan detection, and leave the model exactly one narrow
judgment call at a time. That rule was not a preference. It is what fixed the failures
described in [what I learned](docs/05-learnings.md).

**The human stays in the loop.** The Curator never resolves a contradiction on its own.
When two notes disagree it flags both and lists the pair in `vault/_conflicts.md` for a
person to decide. The system is built to keep knowledge honest, not to overwrite your
judgment with a guess.

---

## How it came to be

The full path from idea to product lives in [**`docs/`**](docs/), written while building
rather than reconstructed afterwards.

| # | Document | What you get |
|---|---|---|
| 01 | [Where the idea came from](docs/01-origin.md) | The real problem, the four project ideas I rejected, why this one won |
| 02 | [Build log](docs/02-build-log.md) | Session by session: what I built, why, what it taught me |
| 03 | [Decision log](docs/03-decisions.md) | Every notable decision with its reasoning and trade-off |
| 04 | [Ideas I discarded](docs/04-discarded-ideas.md) | Fifteen things thrown out, and the reason for each |
| 05 | [What I learned](docs/05-learnings.md) | Small models need narrow jobs, and the lessons around it |
| 06 | [The prompts](docs/06-prompts.md) | All four system prompts verbatim, ready to rebuild |
| 07 | [What was verified](docs/07-verification.md) | Every claim, and the test actually run for it |
| 08 | [Limits and outlook](docs/08-limits-and-outlook.md) | Where it stops working, and what comes next |

The polished artifacts are in [`portfolio/`](portfolio/): a 17 page illustrated
[documentation PDF](portfolio/documentation.pdf), the
[pitch deck](portfolio/presentation.pdf), and a [recorded demo](portfolio/demo/).

---

## Repository map

```
start.py              the menu, the front door for running everything
run.command           double-click launcher (macOS)
run.bat               double-click launcher (Windows)
run.sh                shell launcher (Linux and macOS)

scripts/
  ingest.py           Agent 1: any file in inbox/ becomes atomic linked notes
  curate.py           Agent 2: merge duplicates, flag conflicts, fix links
  query.py            Agent 3: walk the wikilink graph, answer with a path
  serve.py            the web UI, one stdlib file, no build step

vault/                the knowledge base itself, markdown with wikilinks
inbox/                drop files here, then run Add files
processed/            inputs that have already been ingested

docs/                 how the project came to be, decisions, discards, learnings
portfolio/            documentation PDF, pitch deck, demo recording, screenshots
.opencode/            custom agent definitions for interactive OpenCode sessions
opencode.json         OpenCode config, Ollama as the provider
```

## Running the scripts directly

The menu wraps these, but each one runs on its own. Drop files into `inbox/`, then:

```sh
python3 scripts/ingest.py                              # default model
OLLAMA_MODEL=qwen2.5:3b python3 scripts/ingest.py      # smaller, faster model
```

Distilled notes land in `vault/`, and the processed inputs move to `processed/`.

Run the Curator, then review its work as a diff:

```sh
python3 scripts/curate.py
git diff vault/        # review; git checkout to undo
```

Git is the Curator's undo button. That is why it can run unattended on a schedule
without an approval prompt for every action.

Ask the vault, from the terminal or the browser:

```sh
python3 scripts/query.py "when is the course deadline?"
python3 scripts/serve.py                               # web UI at localhost:8765
```

The Query Agent picks entry notes, Python walks the wikilink graph around them, and the
model answers only from that subgraph. Every answer ends with its traversal path, and
questions the vault cannot answer are refused rather than guessed.

Interactive agent sessions, with the custom agents in `.opencode/agent/`:

```sh
opencode
```

## Requirements

- [Ollama](https://ollama.com) running locally, with at least one model pulled.
  Default: `qwen2.5-coder:14b`.
- Python 3. The system Python on macOS and Linux is enough. No dependencies.
- Optional: `pdftotext` for PDF input, a vision model such as `llava` for images,
  [OpenCode](https://opencode.ai) for interactive agent sessions.

Comfortable on a laptop with 16 GB of memory. The 3B model runs on much less.

## Milestones

- **M1 Ingest**, due 13 Jul: inbox in, clean linked notes out. Shipped 7 Jul.
- **M2 Curator**, due 20 Jul: duplicate and contradiction pass. Shipped 7 Jul.
- **M3 Query**, due 27 Jul: graph answers with reasoning paths, local web UI. Shipped 8 Jul.
- **Stretch**: spoken answers via local text to speech.
  [Deliberately not merged](docs/04-discarded-ideas.md#15-spoken-answers-via-local-text-to-speech).

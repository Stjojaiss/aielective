# A Second Brain That Maintains Itself

**A local agentic layer for a personal knowledge vault. It ingests anything, keeps itself
clean, and answers with receipts.**

`100% local` · `zero cost` · `zero pip dependencies` · `nothing leaves the machine`

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

![The system running: a question is asked, the agent walks the graph, and the notes it used light up](portfolio/demo/second-brain-demo.gif)

**[Run it in three steps](#run-it-in-three-steps)** ·
**[How it works](#what-it-actually-does)** ·
**[How it came to be](#how-it-came-to-be)** ·
**[The four frames that are the whole point](#the-four-frames-that-are-the-whole-point)**

---

## Run it in three steps

No account, no API key, no cloud bill. Works on macOS and Linux, and on Windows through
`run.bat`. The vault already ships with notes, so you can ask it something the moment it
starts.

**1. Get the project.**

[**Download it as a ZIP**](https://github.com/zebraaigency-ux/aielective/archive/refs/heads/main.zip)
and unzip it, which gives you a folder called `aielective-main`. Or clone it:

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

**What to expect on the first question.** The model runs on your own machine, so an
answer takes roughly 30 seconds on the 14B model and about 5 on the 3B one. Each step
prints as it happens, so you can watch it route the question and walk the graph rather
than stare at an empty terminal.

### What you get

![The start.py menu running in a terminal](portfolio/diagrams/menu.png)

One menu drives the whole system. It checks that Ollama is running, lets you pick a
model, and needs no configuration:

| Option | What it does |
|---|---|
| **1 Add files** | Distill everything in `inbox/` into the vault |
| **2 Import notes** | Copy notes from any folder, an Obsidian vault, an export, a messy Downloads folder, then distill them |
| **3 Clean up** | Merge duplicates, flag contradictions, repair links |
| **4 Ask a question** | Answered from your notes, with the source path |
| **5 Open the web UI** | The live graph at `localhost:8765` |
| **6 Change model** | Switch between installed Ollama models |

**Bring your own notes.** Option 2 imports markdown, text, PDF and images from any
folder, so you can start from your own knowledge instead of an empty vault.

---

## What it actually does

Every note-taking system dies the same death. The problem is not storage and it is not
search. The problem is that nobody curates the knowledge: duplicates pile up, old notes
contradict new ones, orphan notes go invisible.

Search does not fix this. Search finds text. It cannot tell you that two notes disagree,
it cannot merge a duplicate, and it cannot decide that an old fact was superseded. Those
are acts of curation, not retrieval.

So this is not another search box. It is an agent that does the curation a human never
gets around to doing.

![The architecture at a glance: any input goes through Ingest into the Vault, Query walks it, and the Curator runs on a schedule against the same vault](portfolio/diagrams/arch.png)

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

## The four frames that are the whole point

A clean graph, a surfaced contradiction, a multi hop answer with a visible path, and an
honest refusal. All of it on a laptop, with no cloud call.

### The vault as a live graph

![The vault drawn as a force directed graph in the local web UI](portfolio/demo-shots/0-graph.png)

Each node is an atomic note, each edge a wikilink. The picture is built from the same
`build_graph()` function the Query Agent walks, so it cannot drift away from the actual
retrieval.

### A contradiction surfaced, not hidden

![The agent reports that two notes disagree about the deadline instead of picking one](portfolio/demo-shots/1-deadline-conflict.png)

Asked when the deadline is, the agent walks from `[[Coding Course Final Deadline]]` to
`[[Presentation Date July 20]]` and reports that the two notes disagree, one saying July
27 and the other July 20, instead of silently picking a side.

### An answer with receipts

![A multi hop answer with its traversal path listed underneath](portfolio/demo-shots/2-local-models-why.png)

The path under the answer is the receipt. You can see exactly which notes the reasoning
stood on, which a chunk based retrieval answer can never show.

### An honest refusal

![Asked for the capital of France, the system answers that it is not covered by the vault](portfolio/demo-shots/3-refused-out-of-scope.png)

The underlying model knows the capital of France perfectly well. It is not in the vault,
so the honest answer is to decline. Answers with receipts, not answers with confidence.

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
| 09 | [How this was built, with AI](docs/09-how-this-was-built.md) | The other AI in the room: the models, the setup, the workflow, and what the agent could not do |

The polished artifacts are in [`portfolio/`](portfolio/): a 17 page illustrated
[documentation PDF](portfolio/documentation.pdf), the
[pitch deck](portfolio/presentation.pdf), and the [recorded demo](portfolio/demo/).

**Short on time?** [Ideas I discarded](docs/04-discarded-ideas.md) and
[What I learned](docs/05-learnings.md) carry most of the thinking, and
[How this was built](docs/09-how-this-was-built.md) covers the process: this repository
was itself written in collaboration with Claude Code, and that document says exactly how,
with which models, and where the agent fell short.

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
LICENSE               MIT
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

| Milestone | Due | Shipped |
|---|---|---|
| **M1 Ingest**, inbox in, clean linked notes out | 13 Jul | 7 Jul |
| **M2 Curator**, duplicate and contradiction pass | 20 Jul | 7 Jul |
| **M3 Query**, graph answers with reasoning paths, local web UI | 27 Jul | 8 Jul |
| **Stretch**, spoken answers via local text to speech | open | [deliberately not merged](docs/04-discarded-ideas.md#15-spoken-answers-via-local-text-to-speech) |

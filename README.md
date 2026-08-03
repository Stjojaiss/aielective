# A Second Brain That Maintains Itself

**A local agentic layer for a personal knowledge vault. It ingests anything, keeps itself
clean, and answers with receipts.**

`100% local` · `zero cost` · `zero pip dependencies` · `nothing leaves the machine`

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

![The system running: a question is asked, the agent walks the graph, and the notes it used light up](portfolio/demo/second-brain-demo.gif)

**[Run it](#run-it)** ·
**[How it works](#how-it-works)** ·
**[See it working](#see-it-working)** ·
**[The pitch](#the-pitch)** ·
**[How it came to be](#how-it-came-to-be)**

---

## In one minute

**The problem.** I was drowning in my own notes. Duplicates piled up. Old notes
contradicted new ones. Orphan notes vanished because nothing linked to them. And there
was no honest answer to the simplest question: what do I actually know about this?

Every tool stores knowledge. None of them curate it.

**What this does.** Three agents curate it for me. Drop in anything, a PDF, a set of
slides, even a photo of a whiteboard, and out come small linked notes, filed into what I
already know. Then I ask, and get an answer with its source, in seconds.

**Why you can trust it.** Three behaviours, and they are the whole point:

- **It answers with receipts.** Every answer shows the exact notes it walked, so you can
  check it rather than believe it.
- **It refuses to guess.** If something is not in the vault, it says so instead of
  inventing an answer that sounds right.
- **It surfaces contradictions.** When two notes disagree, it tells you, rather than
  quietly picking a side.

All of it on your own machine. No cloud, no cost, no account.

---

## Run it

**1. Get the project.**
[**Download the ZIP**](https://github.com/Stjojaiss/aielective/archive/refs/heads/main.zip)
(unzips to `aielective-main`) or `git clone https://github.com/Stjojaiss/aielective.git`

**2. Install [Ollama](https://ollama.com)** (free, no sign-up) and pull a model once:

```sh
ollama pull qwen2.5-coder:14b     # recommended, about 9 GB
ollama pull qwen2.5:3b            # lighter alternative, about 2 GB
```

**3. Start it:** `python3 start.py` — or double-click `run.command` (macOS) / `run.bat`
(Windows).

Nothing to `pip install`; Python 3 is already on macOS and Linux. The vault ships with
notes, so you can ask a question immediately. The first answer takes about 30 seconds on
the 14B model and about 5 on the 3B one, with each step printed as it happens.

### Just want to try it? Skip the download.

If you don't want a 9 GB model on your disk, start the launcher without Ollama and paste
an API key when it offers. The same three agents then run against a cloud model instead.

```sh
python3 start.py            # offers to take a key
ANTHROPIC_API_KEY=... python3 start.py     # or set one directly
```

Anthropic and any OpenAI-compatible endpoint work (`OPENAI_API_KEY`, `OPENAI_BASE_URL`).
A pasted key lives in memory for that session only and is never written to disk.

> **In cloud mode your notes are sent to that provider.** That is fine for the demo vault
> shipped here, which is what this shortcut is for. For your own notes, use the local
> setup: privacy is the whole point of the project, and
> [why it is built local-first](docs/04-discarded-ideas.md#2-cloud-models-as-the-default)
> is one of its central decisions.

### What you get

![The start.py menu running in a terminal](portfolio/diagrams/menu.png)

| Option | What it does |
|---|---|
| **1 Add files** | Distill everything in `inbox/` into the vault |
| **2 Import notes** | Copy notes from any folder, an Obsidian vault, an export, a messy Downloads folder |
| **3 Clean up** | Merge duplicates, flag contradictions, repair links |
| **4 Ask a question** | Answered from your notes, with the source path |
| **5 Open the web UI** | The live graph at `localhost:8765` |
| **6 Change model** | Switch between installed models |

---

## How it works

Search does not fix the problem above: search finds text, but it cannot tell you that two
notes disagree, merge a duplicate, or decide that an old fact was superseded. Those are
acts of curation, not retrieval. So this is not another search box.

![The architecture at a glance: any input goes through Ingest into the Vault, Query walks it, and the Curator runs on a schedule against the same vault](portfolio/diagrams/arch.png)

| Agent | Job | Success looks like |
|---|---|---|
| **Ingest** | Any format in, atomic linked notes out | Zero manual formatting |
| **Curator** | Merge duplicates, flag contradictions, link orphans | The vault stays clean without me |
| **Query** | Walk the graph, not text search | Every answer shows its source path |

**The design rule behind all three:** do the deterministic work in plain Python (graph
traversal, link detection, orphan detection) and leave the model exactly one narrow
judgment call at a time. That rule was not a preference. It is what fixed the failures in
[what I learned](docs/05-learnings.md).

**The human stays in the loop.** The Curator never resolves a contradiction on its own.
It flags both notes and lists the pair in `vault/_conflicts.md` for a person to decide.

---

## See it working

<details>
<summary><b>Four frames: a clean graph, a surfaced contradiction, an answer with receipts, an honest refusal</b> — the whole thesis, no install required</summary>

### The vault as a live graph

![The vault drawn as a force directed graph in the local web UI](portfolio/demo-shots/0-graph.png)

Each node is an atomic note, each edge a wikilink. The picture is built from the same
`build_graph()` function the Query Agent walks, so it cannot drift from the retrieval.

### A contradiction surfaced, not hidden

![The agent reports that two notes disagree about the deadline instead of picking one](portfolio/demo-shots/1-deadline-conflict.png)

Asked when the deadline is, the agent walks from `[[Coding Course Final Deadline]]` to
`[[Presentation Date July 20]]` and reports that the two notes disagree, one saying July
27 and the other July 20, instead of silently picking a side.

### An answer with receipts

![A multi hop answer with its traversal path listed underneath](portfolio/demo-shots/2-local-models-why.png)

The path under the answer is the receipt: exactly which notes the reasoning stood on,
which a chunk based retrieval answer can never show.

### An honest refusal

![Asked for the capital of France, the system answers that it is not covered by the vault](portfolio/demo-shots/3-refused-out-of-scope.png)

The model knows the capital of France perfectly well. It is not in the vault, so the
honest answer is to decline.

</details>

---

## The pitch

The whole argument in fifteen slides: the problem, the three agents one at a time, three
proofs from the running system, and why a small local model was the right call. They are
images, so they render right here — nothing to download, nothing to open.

<details>
<summary><b>The deck, slide by slide</b> — problem · three agents · three proofs · why local</summary>

![Title: A second brain that maintains itself. A personal knowledge vault that curates itself and answers only with proof. Fully local.](portfolio/deck/slide-01.jpg)
![Every note app dies the same death: duplicates pile up, old notes contradict new ones, orphan notes vanish, and there is no honest answer to what do I actually know about this.](portfolio/deck/slide-02.jpg)
![Tools store knowledge. Nobody curates it.](portfolio/deck/slide-03.jpg)
![100% local, zero cost, private by design. No cloud, nothing leaves the machine.](portfolio/deck/slide-04.jpg)
![Three agents, one loop: Ingest turns any input into atomic linked notes, the Vault and Curator maintain the knowledge graph, Query walks the graph and answers with a path.](portfolio/deck/slide-05.jpg)
![Agent 1: drop anything in, get atomic notes out. Any format in, one note per idea out, zero manual formatting.](portfolio/deck/slide-06.jpg)
![Agent 2: the vault cleans itself, you stay the judge. Merge duplicates, flag contradictions without ever resolving them, retarget broken links. Graph work is plain Python, the model only judges, and Git makes every run reviewable.](portfolio/deck/slide-07.jpg)
![Agent 3: it walks the graph, not the text. Pick one to three entry notes, walk exactly two hops in plain Python, answer from that subgraph only. The links you already write are the retrieval index: no embeddings, no vector store.](portfolio/deck/slide-08.jpg)
![Not another chatbot. It answers with receipts: every answer shows the exact notes it used, so you can check it instead of trusting it.](portfolio/deck/slide-09.jpg)
![Proof 1, multi-hop retrieval: asked why the project uses local models, the answer is traced across two linked notes rather than derived from a single lucky text chunk.](portfolio/deck/slide-10.jpg)
![Proof 2, refusal to guess: asked for the capital of France, the system says it is not covered. Refused, not guessed. The vault is the only source of truth.](portfolio/deck/slide-11.jpg)
![Proof 3, surfacing contradictions: a planted date conflict between July 20 and July 27 is surfaced instantly with the path to both conflicting notes, instead of being silently resolved.](portfolio/deck/slide-12.jpg)
![Standard RAG solves reading. The Vault solves knowing: proves and refuses instead of guessing, surfaces conflicts instead of ignoring them, keeps continuous memory hygiene instead of a static pile.](portfolio/deck/slide-13.jpg)
![Small models just need narrower jobs. OpenCode hosts the agents, Ollama runs the models locally, the Python standard library does the rest. The first Curator missed a conflict; splitting the work into deterministic Python plus one narrow model call fixed it instantly.](portfolio/deck/slide-14.jpg)
![For anyone whose knowledge outgrows their memory: students and researchers, writers and consultants, privacy-bound work in law, medicine and therapy. Privacy, zero cost and real small-model skill: a choice, not a fallback.](portfolio/deck/slide-15.jpg)

</details>

Everything else lives in [`portfolio/`](portfolio/):

| | What it is |
|---|---|
| 📊 [Pitch deck, PDF](portfolio/presentation.pdf) | The fifteen slides above, for presenting |
| 📄 [Documentation, PDF](portfolio/documentation.pdf) | 17 illustrated pages: architecture, the system running, the key decisions, the central lesson, the evidence, the prompts |
| 🎬 [Demo video](portfolio/demo/second-brain-demo.mp4) | The real thing, recorded: a question asked, the graph walked, the answer with its path |
| 🖥️ [`index.html`](portfolio/index.html) · [`pitch.html`](portfolio/pitch.html) | A guided showcase page, and an earlier HTML version of the deck. Open them in a browser |

GitHub does not preview PDFs, so those two download rather than open. The
[demo screenshots](portfolio/demo-shots/) and [architecture diagrams](portfolio/diagrams/)
are in there as well, reusable on their own.

---

## How it came to be

The full path from idea to product lives in [**`docs/`**](docs/), written while building
rather than reconstructed afterwards.

| # | Document | What you get |
|---|---|---|
| 01 | [Where the idea came from](docs/01-origin.md) | The real problem, the four project ideas I rejected |
| 02 | [Build log](docs/02-build-log.md) | Session by session: what I built, why, what it taught me |
| 03 | [Decision log](docs/03-decisions.md) | Every decision with its reasoning and trade-off |
| 04 | [Ideas I discarded](docs/04-discarded-ideas.md) | Fifteen things thrown out, and the reason for each |
| 05 | [What I learned](docs/05-learnings.md) | Small models need narrow jobs, and the lessons around it |
| 06 | [The prompts](docs/06-prompts.md) | All four system prompts verbatim, ready to rebuild |
| 07 | [What was verified](docs/07-verification.md) | Every claim, and the test actually run for it |
| 08 | [Limits and outlook](docs/08-limits-and-outlook.md) | Where it stops working, and what comes next |
| 09 | [How this was built, with AI](docs/09-how-this-was-built.md) | The models, the setup, and what the agent could not do |

**Short on time?** [Ideas I discarded](docs/04-discarded-ideas.md) and
[What I learned](docs/05-learnings.md) carry most of the thinking.
[How this was built](docs/09-how-this-was-built.md) covers the process: this repository
was itself written with Claude Code, and that document says how, with which models, and
where the agent fell short.

---

<details>
<summary><b>Repository map</b></summary>

```
start.py              the menu, the front door for running everything
run.command           double-click launcher (macOS)
run.bat               double-click launcher (Windows)
run.sh                shell launcher (Linux and macOS)

scripts/
  backend.py          where the model runs: local Ollama, or cloud when a key is set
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

</details>

<details>
<summary><b>Running the scripts directly</b></summary>

The menu wraps these, but each one runs on its own. Drop files into `inbox/`, then:

```sh
python3 scripts/ingest.py                              # default model
OLLAMA_MODEL=qwen2.5:3b python3 scripts/ingest.py      # smaller, faster model
```

Distilled notes land in `vault/`, processed inputs move to `processed/`.

Run the Curator, then review its work as a diff:

```sh
python3 scripts/curate.py
git diff vault/        # review; git checkout to undo
```

Git is the Curator's undo button. That is why it can run unattended on a schedule without
an approval prompt for every action.

Ask the vault, from the terminal or the browser:

```sh
python3 scripts/query.py "when is the course deadline?"
python3 scripts/serve.py                               # web UI at localhost:8765
```

Interactive agent sessions, with the custom agents in `.opencode/agent/`:

```sh
opencode
```

</details>

<details>
<summary><b>Requirements and environment variables</b></summary>

- Python 3. The system Python on macOS and Linux is enough. No dependencies.
- [Ollama](https://ollama.com) with at least one model pulled — **or** an API key, see
  [Run it](#run-it) above.
- Optional: `pdftotext` for PDF input, a vision model such as `llava` for images,
  [OpenCode](https://opencode.ai) for interactive agent sessions.

Comfortable on a laptop with 16 GB of memory. The 3B model runs on much less.

| Variable | Effect |
|---|---|
| `OLLAMA_MODEL` | Which local model to use. Default `qwen2.5-coder:14b` |
| `OLLAMA_URL` | Where Ollama listens. Default `http://localhost:11434` |
| `OLLAMA_VISION_MODEL` | Model used to read images. Default `llava` |
| `ANTHROPIC_API_KEY` | Switches to the Anthropic API |
| `ANTHROPIC_MODEL` | Which Claude model. Default `claude-opus-5` |
| `OPENAI_API_KEY` | Switches to an OpenAI-compatible endpoint |
| `OPENAI_BASE_URL` | That endpoint. Default `https://api.openai.com/v1` |
| `OPENAI_MODEL` | Which model there. Default `gpt-4o-mini` |

Reading images needs a local vision model, so images are skipped in cloud mode. Every
text format works on any backend.

</details>

---

## Milestones

| Milestone | Due | Shipped |
|---|---|---|
| **M1 Ingest**, inbox in, clean linked notes out | 13 Jul | 7 Jul |
| **M2 Curator**, duplicate and contradiction pass | 20 Jul | 7 Jul |
| **M3 Query**, graph answers with reasoning paths, local web UI | 27 Jul | 8 Jul |
| **Stretch**, spoken answers via local text to speech | open | [deliberately not merged](docs/04-discarded-ideas.md#15-spoken-answers-via-local-text-to-speech) |

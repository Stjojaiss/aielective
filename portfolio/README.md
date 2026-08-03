# Portfolio artifacts

The polished, hand-in versions of this project's material. The written record of how it
came to be lives in [`../docs/`](../docs/), which is the source of truth if the two ever
disagree.

Vibe Coding Elective, Hochschule Darmstadt. Johannes Jaissle.

## Documents

| File | What it is |
|---|---|
| [`documentation.pdf`](documentation.pdf) | The 17 page illustrated documentation. Problem, architecture, the three agents, the system running, key decisions, the central lesson, the stack, the evidence, the prompts, and the outlook |
| [`documentation.html`](documentation.html) | The same document as a web page, the source the PDF was exported from |
| [`presentation.pdf`](presentation.pdf) | The pitch deck: fifteen slides covering the problem, the three agents, three proofs from the running system, and why local |
| [`pitch.html`](pitch.html) | An earlier version of the deck as a web page, kept as a record |
| [`index.html`](index.html) | A guided tour page that ties the artifacts together, with the demo playing inline |

## Recordings and images

| Path | What it shows |
|---|---|
| [`demo/second-brain-demo.mp4`](demo/) | The recorded demo of the running system |
| [`demo/second-brain-demo.gif`](demo/) | The same demo as a GIF, for embedding |
| [`demo-shots/0-graph.png`](demo-shots/0-graph.png) | The vault drawn as a live force directed graph |
| [`demo-shots/1-deadline-conflict.png`](demo-shots/1-deadline-conflict.png) | A contradiction surfaced instead of silently resolved |
| [`demo-shots/2-local-models-why.png`](demo-shots/2-local-models-why.png) | A multi hop answer with its traversal path as the receipt |
| [`demo-shots/3-refused-out-of-scope.png`](demo-shots/3-refused-out-of-scope.png) | An honest refusal, because the fact is not in the vault |
| [`diagrams/`](diagrams/) | Architecture, ingest pipeline, query walk, graph hero and menu diagrams |
| [`deck/`](deck/) | The fifteen pitch slides exported as JPEGs, so they render inline on GitHub |
| [`webui-screenshot.png`](webui-screenshot.png) | The earliest web UI, kept as a record of the first version |

Those four demo shots together are the whole thesis in four frames: a clean graph, a
surfaced contradiction, a multi hop answer with a visible path, and an honest refusal,
all running on a laptop with no cloud call.

## Where the reasoning lives

| Question | Document |
|---|---|
| Why this project at all, and what else was considered? | [docs/01 · Origin](../docs/01-origin.md) |
| What happened, day by day? | [docs/02 · Build log](../docs/02-build-log.md) |
| Why was each decision made? | [docs/03 · Decision log](../docs/03-decisions.md) |
| What was tried and thrown away? | [docs/04 · Ideas I discarded](../docs/04-discarded-ideas.md) |
| What did it teach? | [docs/05 · Learnings](../docs/05-learnings.md) |
| How do I rebuild the engine? | [docs/06 · The prompts](../docs/06-prompts.md) |
| What was actually tested? | [docs/07 · Verification](../docs/07-verification.md) |
| Where does it stop working? | [docs/08 · Limits and outlook](../docs/08-limits-and-outlook.md) |

To run the project itself, see the [main README](../README.md).

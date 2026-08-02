# 07 · What was verified

Every claim this repository makes was run, not just written. This document lists the
claim, the test that was actually executed, and what came out.

---

## Milestone tests, run during the build

| Milestone | Test that was actually run | Result |
|---|---|---|
| **M1 Ingest** | Fed a PDF, a PPTX and a photo of a whiteboard into `inbox/` | Six atomic, tagged, linked notes with correct source attribution. The whiteboard's three bullets were transcribed correctly, with zero cloud OCR |
| **M2 Curator** | Planted a duplicate and a factual contradiction, two different dates for one event, on purpose | The first version missed the contradiction. After splitting the work into deterministic analysis plus narrow judgment, the second run merged the duplicate and caught the date conflict, flagging both notes |
| **M3 Query** | Asked the deadline question, then asked for the capital of France | Correct answer plus the unresolved date conflict surfaced, with the path `[[Coding Course Final Deadline]] -> [[Presentation Date July 20]]`. The France question was refused, not guessed |

### The two behaviours that are the whole point

A contradiction was **surfaced instead of silently resolved**. A question outside the
vault was **refused instead of answered with confidence**.

Answers with receipts, not answers with confidence.

---

## Submission check, 2026-08-02

Re-run from a cold start before submission, to confirm the repository still works rather
than assuming it does.

| Check | Command or action | Result |
|---|---|---|
| Ollama reachable | `curl localhost:11434/api/tags` | HTTP 200, models present |
| Query Agent, CLI | `python3 scripts/query.py "What does the Curator agent do?"` | Correct answer plus traversal path `[[Curator Agent]] -> [[Git as Undo Button]]`, `[[Curator Agent]] -> [[Orphan Notes]]`. About 37 seconds on a 14B model |
| Query Agent, web UI | Asked "Why local models instead of cloud?" at `localhost:8765` | Answer returned with a four step path, the walked notes lit up green in the graph while the rest dimmed, tagged "answered from vault" |
| Web UI serves | `python3 scripts/serve.py`, then loaded the page | HTTP 200, force directed graph renders with the full vault |
| Launcher | `python3 start.py` | Menu appears, Ollama check passes, model detected, all six options listed, quit is clean |
| Double click entry | `run.command` / `run.sh` / `run.bat` | Present and executable, each wrapping `python3 start.py` from the script's own directory |
| Repository state | `git status`, `git log` | Clean tree, local branch in sync with the remote |
| Placeholder sweep | Grep for TODO, TBD, placeholder, lorem across docs and source | No hits other than an HTML input placeholder attribute, which is intentional |
| The reviewer's actual path | Downloaded the ZIP from GitHub, unzipped it, ran it from there | 4.5 MB, unpacks clean, no stray `.DS_Store` or `__pycache__`. `run.command` keeps its executable bit through the ZIP, so double-clicking works |
| Query from the downloaded ZIP | `python3 scripts/query.py "What is the Ingest agent?"` | Correct answer with a five step traversal path |
| Ollama missing | Ran the launcher with Ollama unreachable | A readable three step instruction in red, no stack trace |

The web UI answer, verbatim, as one example of the output shape:

```
Local models instead of cloud offer privacy and zero running cost because
personal notes never leave the machine, every model call goes to local
hardware through Ollama, and there is no cloud service reading private
material. Additionally, local inference allows for smaller models, which
is a trade-off discussed in 'Small Models Need Narrow Jobs'.

Path:
  [[Local First Privacy]]
  [[Local Inference]]
  [[Token Efficiency and Local Models]]
  [[Local First Privacy]] -> [[Ollama]]
  [[Local Inference]] -> [[Small Models Need Narrow Jobs]]
```

---

## Provider seam, 2026-08-03

Adding a cloud backend meant touching all three agents, so the local path was re-tested
first: a refactor that quietly breaks the default would be worse than no shortcut at all.

| Check | What was run | Result |
|---|---|---|
| Local path unchanged, Query | `query.py "What is the Curator agent?"` after the refactor | Same answer and same traversal path as before it |
| Local path unchanged, Curator | `curate.py` against the full 82 note vault | Flagged the planted deadline conflict, repaired 3 broken links, exit 0. Vault restored with `git checkout` afterwards |
| Anthropic request shape | Pointed `ANTHROPIC_BASE_URL` at a local stub server and inspected the real request | `POST /v1/messages`, headers `x-api-key` and `anthropic-version: 2023-06-01`, body carries `model`, `max_tokens`, `system`, `messages`, `output_config` — and **no** `temperature`, which current Claude models reject with a 400. Thinking blocks in the reply are skipped and the text block parsed |
| OpenAI-compatible request shape | Same stub, `OPENAI_BASE_URL` | `POST /v1/chat/completions`, `Authorization: Bearer`, body carries `model`, `messages`, `temperature` |
| Launcher, key in environment | `ANTHROPIC_API_KEY=… python3 start.py` with Ollama unreachable | Skips the Ollama check, banner states that notes are sent to the provider, menu works |
| Launcher, no key and no Ollama | `python3 start.py` with Ollama unreachable | Shows the install hint, then offers to take a key, warning that it is session-only and that notes leave the machine |
| Change model on a cloud backend | Menu option 6 with a key set | Explains that the model comes from the environment instead of failing |

**Not verified: a live call to a real provider.** Both cloud paths were exercised against
a stub that returns the documented response shape, which proves the request is built
correctly but not that a real endpoint accepts it. The request format was written from the
current API reference rather than from memory, and the one detail most likely to bite —
`temperature` being rejected — is handled. A first real call still needs a real key.

---

## What is not verified

Stated plainly, because a verification document that only lists passes is not worth
much.

- **Windows.** `run.bat` is written and correct in shape, but I do not have a Windows
  machine and have not executed it there. macOS and Linux are tested.
- **Formats beyond the ones listed.** RTF, DOCX and HTML go through the macOS `textutil`
  tool, so on Linux those three formats fall back to being skipped with a message.
  Markdown, text, PDF, PPTX and images work on both.
- **Scale.** The vault under test holds roughly a hundred notes. The graph walk and the
  curator's whole vault digest are both linear in note count, so a vault of several
  thousand notes would need the curator to work in batches. Not yet needed, not yet
  built.
- **Unplanted failures.** The contradiction and duplicate that M2 catches were planted by
  me. Genuine failures from a week of daily real use are the more honest evidence, and
  collecting them is the current work rather than a finished result.

---

← [06 · The prompts](06-prompts.md)  ·  [All documents](README.md)  ·  [08 · Limits and outlook](08-limits-and-outlook.md) →  ·  [Run the project](../README.md)

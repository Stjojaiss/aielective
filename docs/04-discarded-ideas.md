# 04 · Ideas I discarded

A decision log records what I chose. It quietly hides the fact that most of the thinking
went into things that are not in the final code at all. This document is the other half.

Some of these were built and then deleted. Some were designed on paper and never
written. Both count, and I have marked which is which.

---

## Project level

### 1. The other four project ideas
**Status:** considered, not built.

An AR field guide generator, a self explaining codebase, an adaptive learning engine, and
a multi agent dashboard. Each is discussed with its rejection reason in
[01 · Where the idea came from](01-origin.md#the-four-ideas-i-rejected-first).

The short version: the AR idea would have put the AI work in a thin layer on top of an AR
problem, the documentation agent had no crisp success test, the learning engine needed
real learners over weeks, and the dashboard was coordination shopping for a use case.

### 2. Cloud models as the default
**Status:** rejected as the default. Later added as an opt-in shortcut for reviewers.

The obvious way to make every agent in this project work better is to point it at a
frontier model. I ruled it out on day one for three reasons that all still hold.

Privacy is the first: the entire point is a system I can feed my actual notes, and the
moment those notes go through someone else's API the tool becomes one I cannot use for
the material I most want to use it for. Cost is the second: this is meant to run nightly
for years, and a curator pass over a growing vault is not a one off call. The third is
the one that mattered academically. The course values knowing where the ceiling of a
small local model sits, and you only learn that by hitting it.

The trade-off is real and I have not hidden it. Local models are weaker. Measuring where
that ceiling sits became the academic result rather than an inconvenience.

**What changed at submission time, and what did not.** Trying this project meant a nine
gigabyte model download before you could ask it a single question. That is a fair price
for someone adopting it and an unfair one for someone evaluating it for ten minutes. So
`scripts/backend.py` now routes the same three agents to a cloud model when an API key is
present in the environment.

The decision above is unchanged: local is still the default, still what the design is
argued from, and still the only mode I use for my own notes. The cloud path is a door for
visitors, not a change of address. It is opt-in, a pasted key is never written to disk,
and the launcher states plainly that in that mode the notes do leave the machine. Reading
images still requires a local vision model, so that one capability is genuinely
local-only.

The reason this belongs in the discarded list rather than the decision log: the idea that
was rejected — *cloud as the default* — is still rejected. What got built is a different,
smaller thing that happens to use the same wire.

### 3. A packaged binary application
**Status:** considered, not built. Reconsidered at submission time and dropped again.

The submission allowed an executable or a hosting link, and I looked seriously at
shipping a `.app` bundle built with PyInstaller or similar.

I dropped it because it removes the wrong step. The actual friction in getting this
running is not Python, which is already on macOS and Linux. It is installing Ollama and
pulling a model, which is a nine gigabyte download that no bundle can remove. A binary
would have made the trivial step invisible while the real step stayed exactly as it was,
and it would have added a build toolchain and a code signing problem to a project whose
defining constraint is zero dependencies.

What I shipped instead: `run.command` and `run.bat` as double click wrappers, and a menu
that checks the Ollama prerequisite and tells the user what to do if it is missing. A
packaged app stays on the outlook list in [08](08-limits-and-outlook.md), where it
belongs once a model picker with automatic pulling exists inside the UI.

---

## Architecture

### 4. Vector database and RAG chunking
**Status:** considered, not built.

The default architecture for this kind of tool is embed, search, paste chunks, generate.
I rejected it because it answers a different question than the one I care about.

A chunk based answer cannot say why it knows something. It cannot tell you that two of
its chunks disagree, because similarity search happily returns both and the model
smooths over the difference. The whole claim of this project is answers with receipts,
and a wikilink path is a receipt in a way a similarity score never is.

There is a second reason, more practical: the graph already exists. An Obsidian vault is
a hand built knowledge graph where a human already decided what relates to what. Throwing
that away to rebuild a weaker statistical version of it with embeddings would be
strange.

### 5. Running directly against my private Obsidian vault
**Status:** built first, then reverted.

The very first version pointed at `~/ClaudeVault`. It worked, and it was a bad idea for
two reasons that showed up immediately.

The submission has to include the complete project directory, and my private vault is
not something I can hand to a reviewer. Worse, an agent that merges and rewrites notes
was operating on the only copy of material I actually depend on, with git history that
lived somewhere else entirely.

The project now operates on `vault/` inside the repository. Pointing it at another vault
is a one line change, which is how I use it personally.

### 6. Mechanical wikilink injection
**Status:** built as an experiment, deleted.

When the ingest model produced notes with too few links, the fast fix was obvious: after
generation, scan each body for strings matching existing note titles and wrap them in
brackets automatically.

It worked and I threw it away, because it produces links that carry no meaning. A link
should mean "this concept genuinely belongs to that idea", not "these characters also
appear over there". String matching produces the second while looking exactly like the
first, which makes the graph less trustworthy rather than more connected.

Instead the system prompt demands wikilinks with a worked example, and the noise that a
small model still produces became test data for the Curator. That reframing is the reason
M1 and M2 fit together at all.

### 7. Curator version one, one prompt for everything
**Status:** built, tested, replaced.

The first Curator handed the model every note and asked it to find duplicates, find
contradictions, spot orphans and fix broken links in a single call.

It failed in a way that is easy to miss: it produced confident, plausible output while
**silently missing a planted date contradiction**, and it misjudged orphans because a
note cannot see its own incoming links from its own text. Nothing errored. The output
just quietly was not right.

Version two splits the work. Python computes orphans and broken links deterministically,
and the model gets narrow judgment calls in separate requests. Both failures disappeared
on the next run.

This is the single most valuable thing in the project and it only exists because the
first version was wrong. [05 · What I learned](05-learnings.md) is built on it.

### 8. Automatic contradiction resolution
**Status:** deliberately never built.

An agent that finds two notes disagreeing could pick the newer one, or the one with
better sourcing, and quietly fix the vault. It is one prompt away.

I refuse to build it. The failure mode is silent and permanent: the system would delete
the true note and leave the false one, and by the time I noticed, the evidence would be
gone. A contradiction is exactly the moment a human should look, so both notes get a
warning callout and the pair is listed in `vault/_conflicts.md`.

This is the boundary the whole design runs on. The system is built to keep the knowledge
honest, not to overwrite my judgment with a guess.

### 9. An approval prompt for every curator action
**Status:** considered, not built.

The careful version of the Curator asks before each merge. It also makes a scheduled
nightly run impossible, because nobody is at the keyboard at 3am to approve fourteen
merges.

Git solves it better and for free. The Curator applies changes directly, review is
`git diff vault/`, undo is `git checkout`, and the one genuinely dangerous case is never
auto-resolved anyway. Auditability without an interaction loop.

### 10. An unbounded graph walk
**Status:** built, then capped.

The first Query Agent followed wikilinks as far as they went. On a well connected vault
that reaches most of the graph within a few hops, which puts an enormous subgraph into
the context window, costs a lot of tokens, and makes the answer worse rather than better
because the relevant notes drown.

The walk is now breadth first, depth two, with a cap on collected notes. That is a real
limit and I have listed it honestly in [08](08-limits-and-outlook.md): answers whose
material sits further apart than two hops are not reached.

---

## Implementation

### 11. Every pip dependency I wanted
**Status:** considered repeatedly, never installed.

The zero dependency rule cost me something on four separate occasions, and each time the
workaround turned out to be acceptable:

| What I wanted | What I did instead |
|---|---|
| `networkx` for graph traversal | Adjacency dict and a breadth first search, about thirty lines |
| A PDF library | `pdftotext` if present, and a clear message if not |
| An OCR library for images | A local vision capable model through the same Ollama API |
| A PPTX parser | `zipfile` from the standard library, reading the slide XML directly |

The rule looked like an arbitrary difficulty setting when I set it. It is the reason a
reviewer can clone this and run it with no virtualenv, no lockfile and no install step,
which turned out to matter more than any of the four libraries would have.

### 12. Cloud OCR for images
**Status:** considered, not built.

Rejected for the same reason as cloud models generally, with an extra edge: a photo of a
whiteboard is often the most confidential thing in the whole pipeline. The local vision
model transcribes whiteboard bullets correctly, which I verified rather than assumed.

### 13. A web framework for the UI
**Status:** considered, not built.

React with a build step, or FastAPI with templates. Both would have been more comfortable
to write.

The UI has exactly one job: ask a question, read the answer, see the path light up. A
framework adds a build step, a dependency tree and a node_modules directory to a
submission whose selling point is that it has none of those. It is `http.server` plus one
embedded HTML page in a single file.

### 14. Text search as a fallback
**Status:** considered, not built.

When the graph walk finds nothing, the tempting fallback is to grep the vault and answer
from whatever matches. That would have removed most refusals.

It would also have destroyed the property that makes the project worth anything. An
answer is either supported by a path through the graph or it is not. A fallback that
answers without a receipt turns "I do not have that" into "here is something vaguely
related", which is the exact behaviour I built this thing to avoid. Refusal stayed.

### 15. Spoken answers via local text to speech
**Status:** built separately, deliberately not merged.

The stretch goal from the proposal. A local TTS setup exists on my machine and it works,
but it stayed out of this repository.

It adds a dependency, a model download and a platform specific audio path to a project
whose whole pitch is that it has none of those, and it improves nothing about the claim
the project is actually making. Reading an answer aloud does not make the receipt more
trustworthy. It stays on the outlook list rather than in the submission.

---

## The pattern in hindsight

Reading these back, almost every discard falls into one of three buckets:

1. **Things that would have made the model do more.** One big prompt, automatic conflict
   resolution, a text search fallback. Each was rejected in favour of giving the model
   less to do and putting the mechanical part in code.
2. **Things that would have added a dependency.** Vector store, graph library, web
   framework, OCR, TTS, a packaging toolchain. Each turned out to have a standard library
   or local model answer that was good enough.
3. **Things that would have removed the human from a decision that should stay theirs.**
   Auto-resolving contradictions above all.

Those are not three rules I set out with. They are what the discards look like once they
are written down in one place, which is the reason writing them down was worth the
evening.

---

← [03 · Decision log](03-decisions.md)  ·  [All documents](README.md)  ·  [05 · What I learned](05-learnings.md) →  ·  [Run the project](../README.md)

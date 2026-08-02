# 01 · Where the idea came from

## The problem was personal before it was academic

I keep an Obsidian vault as my working memory. Course material, client work, half
finished thoughts. It grows every week, and every week it gets a little less useful.

Four failure modes, all of them mine:

- **Duplicates pile up.** The same idea gets written three times in three notes,
  because I did not remember writing it the first two times.
- **Old notes contradict new ones.** Two notes claim different facts and both look
  equally confident. Nothing in the tool tells me one of them is stale.
- **Orphan notes go invisible.** Nothing links to them, so I never find them again.
  They may as well not exist.
- **No honest answer** to the simplest question, which is: what do I actually know
  about this?

## Why search does not fix it

My first instinct was that better search would solve this. It does not, and working
out why was the reframing the whole project rests on.

Search finds text. It cannot tell you that two notes disagree. It cannot merge a
duplicate. It cannot decide that an old fact was superseded. Those are acts of
curation, not acts of retrieval. A tool that only stores and searches will always
drift toward mess, because the one job nobody is doing is keeping the knowledge
coherent.

So the project is not another search box. It is an agent that does the curation a
human never gets around to doing.

## The four ideas I rejected first

The elective was open ended, so the first real decision was what to build at all.
Four candidates went on the list before this one.

| Idea | Why I dropped it |
|---|---|
| **AR field guide generator** | Closest to my main degree track and technically fun, but the AI part would have been a thin layer on top of an AR problem. The course is about working with models, not about AR pipelines. |
| **Self explaining codebase** | An agent that documents a repository as it changes. Genuinely useful, but the output is hard to evaluate honestly. "Is this documentation good?" has no crisp success test I could run. |
| **Adaptive learning engine** | A tutor that adjusts to the learner. The interesting part needs many real learners over weeks. In a four week project I would only have been able to demo the shell. |
| **Multi agent dashboard** | Several agents visibly coordinating. Impressive in a demo, but the coordination would have been the point rather than the problem. A solution shopping for a use case. |

The self maintaining vault won on three criteria at once. It formalizes a need I hit
weekly instead of inventing a demo. Its success criteria are crisp and testable, since
a merged duplicate and a caught contradiction are either there or not. And I will keep
using it after the grade, which meant every hour spent on it paid twice.

## Why this is more than a RAG demo

A standard retrieval pipeline solves *reading*: embed the documents, search for
relevant chunks, paste them into a prompt, generate an answer. That is a solved
problem with good libraries, and rebuilding it would have taught me nothing.

This project deliberately targets the harder thing next to it, which agent research
calls **memory hygiene**:

| RAG solves reading | This solves knowing |
|---|---|
| Embed documents into vectors | **Consolidation.** Merge what is really the same |
| Search for similar chunks | **Conflict resolution.** Surface contradictions, do not bury them |
| Paste chunks into the prompt | **Forgetting.** Prune and reconnect what drifted loose |
| Generate a fluent answer | **Traceability.** Every answer shows its path |

The claim the whole project rests on: **answers with receipts, not answers with
confidence.** A chunk based answer cannot explain itself. A graph path such as
`[[Coding Course Final Deadline]] -> [[Presentation Date July 20]]` can.

## The academic question underneath

The vault under test is one I actually use, which means the failure cases are real
rather than staged. That let me ask a concrete research question instead of a vague
one:

> How much of this curation work can a local model on a laptop actually carry today?

The answer turned out to be "more than expected, but only if you carve the job
correctly", which is [document 05](05-learnings.md).

## Constraints I set myself on day one

These were fixed before any code was written, and none of them moved.

1. **Fully local.** Personal notes never leave the machine. No cloud API, no account,
   no API key.
2. **Zero cost to run.** Only hardware I already own.
3. **Zero pip dependencies.** Python standard library only, everywhere. If a feature
   needs a package, find another way or drop the feature.
4. **The human stays in the loop on anything destructive.** The system may merge and
   link on its own. It may never resolve a contradiction for me.

Constraint 3 looked like an arbitrary difficulty setting at the time. It turned out to
be the reason a reviewer can run this project in five minutes without a virtualenv, so
it earned its place.

---

[All documents](README.md)  ·  [02 · Build log](02-build-log.md) →  ·  [Run the project](../README.md)

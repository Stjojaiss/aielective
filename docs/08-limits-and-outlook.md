# 08 · Limits and outlook

## Status

| Item | State |
|---|---|
| M1 Ingest, any format in, atomic linked notes out | **Done** |
| M2 Curator, scheduled duplicate and contradiction pass | **Done** |
| M3 Query and web UI, graph answers with reasoning paths | **Done** |
| Plug and play launcher, one menu instead of four scripts | **Done** |
| Repository documented end to end, this folder | **Done** |
| Run the pipeline on a week of real material for genuine failure cases | In progress |
| Stretch: spoken answers via local text to speech | Set up separately, [deliberately not merged](04-discarded-ideas.md#15-spoken-answers-via-local-text-to-speech) |

## Honest limits

**Local models are weaker than frontier cloud models.** The project measures this rather
than hiding it, but it is a real ceiling on how ambitious any single judgment call can
be. Every prompt in this repository is shaped around that ceiling.

**The graph walk is capped at depth two.** Answers whose material sits further apart than
two hops are not reached. Widening the cap trades recall against token cost and against
answer quality, since a large subgraph drowns the relevant notes. Two is a chosen point
on that curve, not a discovered optimum.

**Planted failure cases prove the mechanism, not the practice.** The duplicate and the
date contradiction that the Curator catches were planted by me. That is enough to show
the mechanism works. Genuine, unplanted failures from a week of daily use would be
stronger evidence, and collecting them is the current work.

**The curator reads the whole vault in one pass.** Fine at a hundred notes. At several
thousand it needs to work in batches, which is a straightforward change that has not been
needed yet.

**Three formats are macOS only.** RTF, DOCX and HTML rely on the macOS `textutil` tool.
On Linux they are skipped with a message rather than silently dropped, but they are
skipped.

## Where it goes next

1. **Even less setup.** A model picker inside the web UI that can pull the model itself,
   which is the missing piece that would make a packaged application worth building. See
   [why the binary was dropped](04-discarded-ideas.md#3-a-packaged-binary-application).
2. **One click import** from Obsidian, Notion and Apple Notes, not just from a folder.
3. **Batched curation** so the vault can grow past a few thousand notes.
4. **Sharpen from real use.** Feed genuine, unplanted failures back into the Curator and
   Query prompts. This is the one that actually improves the system rather than its
   packaging.
5. **Spoken answers** via a local text to speech model, the original stretch goal, once
   it can be added without breaking the zero dependency rule.

## The vision behind the deadline

Accumulate knowledge over years, keep it coherent without constant manual gardening, and
be able to pass it on.

The elective is the first working slice of a personal system I intend to keep using and
growing long after the course is graded. That is also why the discarded ideas were worth
writing down: the next version of this will be built by someone with my notes and my
reasoning, and that someone is me in a year, who will not remember any of it.

---

← [07 · What was verified](07-verification.md)  ·  [All documents](README.md)  ·  [09 · How this was built, with AI](09-how-this-was-built.md) →  ·  [Run the project](../README.md)

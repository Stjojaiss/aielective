# How this project came to be

This folder is the honest record of the build. Not a polished after the fact story, but
what was decided, what was thrown away, what broke, and what it taught me.

The product itself is one directory up. Start with the [main README](../README.md) if you
just want to run it.

## Read in this order

| # | Document | What you get |
|---|---|---|
| 01 | [Where the idea came from](01-origin.md) | The real problem, the four project ideas I rejected, and why this one won |
| 02 | [Build log](02-build-log.md) | Session by session, what I built, why, and what I learned that day |
| 03 | [Decision log](03-decisions.md) | Every notable decision with its reasoning and its trade-off, timestamped |
| 04 | [Ideas I discarded](04-discarded-ideas.md) | Fifteen things I tried or seriously considered and threw out, with the reason |
| 05 | [What I learned](05-learnings.md) | The central lesson about small models, and the smaller ones around it |
| 06 | [The prompts](06-prompts.md) | All four system prompts verbatim, so anyone can rebuild the engine |
| 07 | [What was verified](07-verification.md) | Every claim in this repo, and the test that was actually run for it |
| 08 | [Limits and outlook](08-limits-and-outlook.md) | Where the system stops working, and what comes next |
| 09 | [How this was built, with AI](09-how-this-was-built.md) | The other AI in the room: how the repository itself was made, which models, what the agent could not do |

**Short on time?** [04 · Ideas I discarded](04-discarded-ideas.md) and
[05 · What I learned](05-learnings.md) carry most of the thinking, and
[09 · How this was built](09-how-this-was-built.md) is the one about the process rather
than the product. Every document links to the next one at the bottom, so you can also
just start at [01](01-origin.md) and keep going.

## The short version

I run an Obsidian vault as a personal knowledge base and kept hitting the same wall.
The problem was never storage and never search. The problem was that nobody curates
the knowledge. Duplicates pile up, old notes contradict new ones, orphan notes go
invisible.

So the project is not another search box. It is an agent that does the curation a human
never gets around to doing, running entirely on local hardware.

Three agents, one loop, each with exactly one job:

```
inbox/  ->  Ingest Agent  ->  vault/ (markdown notes, wikilink graph)
                                 ^ |
                                 | v
                            Curator Agent (merge, flag, link)
                                   |
                                   v
                            Query Agent (graph traversal, answer with source path)
```

The single design rule that shaped all three: do the mechanical work in plain Python,
and leave the model exactly one narrow judgment call at a time. Document 05 explains
why that rule was not optional.

## Formal artifacts

The polished versions of this material live in [`../portfolio/`](../portfolio/):
a 17 page illustrated documentation PDF, the pitch deck, and a recorded demo.
This folder is the source material behind them.

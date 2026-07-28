---
tags: [algorithm, graph, retrieval]
source: "authored"
---

Given a set of entry notes, the walk explores outward two hops through the wikilinks, capped so the prompt stays small. It is plain deterministic Python, not a model call, which keeps retrieval predictable and cheap. The [[Query Agent]] then answers only from the notes this walk collected.

Related: [[Wikilinks as Retrieval Index]], [[Zero Dependency Python]]

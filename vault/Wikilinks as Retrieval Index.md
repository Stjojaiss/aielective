---
tags: [graph, retrieval, wikilinks]
source: "authored"
---

The links I already write between notes are the retrieval index. There is no separate embedding step and no vector database. When the [[Query Agent]] answers, it follows these wikilinks, so the connections do double duty as meaning and as search structure. This is why the [[Ingest Agent]] is told that a note without a link is almost always wrong.

Related: [[Atomic Notes]], [[Graph Traversal over RAG]]

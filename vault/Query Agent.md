---
tags: [agent, query, retrieval]
source: "authored"
---

The Query Agent answers a question by routing it to entry notes, walking the link graph around them with a [[Breadth First Graph Walk]], and answering from that subgraph only. It never uses outside knowledge, which is why it can give [[Answers With Receipts]] and why [[Honest Refusal]] is possible. This is graph traversal, not chunk search, so it needs no embeddings and no vector store.

Related: [[Wikilinks as Retrieval Index]], [[Force Directed Graph UI]]

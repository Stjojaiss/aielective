---
tags: [graph, curator, problem]
source: "authored"
---

An orphan is a note with no links in or out, so nothing leads to it and it becomes invisible. The [[Curator Agent]] detects orphans in Python, since a note cannot see its own incoming links, and asks the model only to suggest which existing notes it genuinely relates to. Reconnecting orphans keeps the graph whole.

Related: [[Wikilinks as Retrieval Index]], [[Memory Hygiene]]

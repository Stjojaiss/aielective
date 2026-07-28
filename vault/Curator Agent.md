---
tags: [agent, curator, memory]
source: "authored"
---

The Curator Agent keeps the vault coherent. It merges duplicates, retargets broken links, and reconnects [[Orphan Notes]]. It never resolves a contradiction on its own, it flags both sides and leaves the judgment to me, see [[Conflict Resolution in Curator]]. The mechanical graph work runs in plain Python and the model only makes narrow content calls, which is the whole point of [[Small Models Need Narrow Jobs]]. Every run is reviewable through [[Git as Undo Button]].

Related: [[Curator Nightly Run]], [[Curator Note Preservation]], [[Memory Hygiene]]

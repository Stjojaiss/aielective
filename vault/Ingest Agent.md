---
tags: [agent, ingest, pipeline]
source: "authored"
---

The Ingest Agent turns any file dropped in the inbox into [[Atomic Notes]]. It extracts the text first, then a local model on [[Ollama]] distills it into small linked notes. Images are read by the [[Gemma Vision Model]], so a photo of a whiteboard becomes text with no cloud OCR. Every note it writes is wikilinked, which is what makes [[Wikilinks as Retrieval Index]] work.

Related: [[Curator Agent]], [[Query Agent]], [[Zero Dependency Python]]

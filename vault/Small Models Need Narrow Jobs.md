---
tags: [lesson, models, design]
source: "authored"
---

The central lesson of the project. Every time one model call had to do two things at once, judge content and track graph structure, it silently failed at one of them. Moving the mechanical part into Python and leaving the model a single narrow judgment fixed it every time. This is the practical shape of [[Token Efficiency and Local Models]], learned from real failures rather than asserted.

Related: [[Curator Agent]], [[Qwen 2.5 Coder]]

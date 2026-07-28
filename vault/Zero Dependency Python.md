---
tags: [engineering, constraint, python]
source: "authored"
---

Every pipeline uses only the Python standard library, with no pip packages anywhere in the project. It talks to [[Ollama]] over plain HTTP, reads slides and documents with built in tools, and serves the web UI with the stdlib http server. The constraint keeps the project portable, reviewable, and honest about what is really needed.

Related: [[Force Directed Graph UI]], [[Breadth First Graph Walk]]

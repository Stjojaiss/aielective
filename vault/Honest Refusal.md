---
tags: [trust, design, safety]
source: "authored"
---

When the vault does not contain a fact, the [[Query Agent]] answers that the fact is not covered instead of guessing. Asked for the capital of France, it declines, even though the underlying model plainly knows it, because the vault is the only allowed source of truth. Refusing to guess is what separates a knowledge system you can trust from a chatbot that always sounds sure.

Related: [[Answers With Receipts]]

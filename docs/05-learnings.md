# 05 · What I learned

## The central lesson: small models need narrow jobs

This is the most important thing the project taught me, and it is not an abstract
principle. It is a debugging habit that fixed real failures I ran into.

### The failure

Every place where a single model call was asked to do two things at once, it silently
failed at one of them.

The Curator judged content and tracked graph structure in one large prompt, and it missed
a planted contradiction. Asked to find duplicates and contradictions together, it caught
one and dropped the other. Nothing errored, and the output looked confident and
well formed. That is what makes this failure mode dangerous rather than merely annoying:
a crashed call is a bug report, a plausible wrong answer is not.

### The fix

Every place where the mechanical part was moved into plain Python and the model was left
with exactly one narrow judgment call, it succeeded.

Graph traversal, link detection and orphan detection went into code. The second Curator
run merged the duplicate correctly and caught the July 20 against July 27 date conflict,
flagging both notes instead of silently picking a side.

### The division of labour

The rule that came out of it, and that then shaped every agent in the project:

| Give the model | Give the code |
|---|---|
| Is this a duplicate of that? | Which notes have no incoming links? |
| Do these two notes contradict? | Which wikilinks point nowhere? |
| Which entry note fits this question? | Walk the graph, depth two, from that note |
| Answer from this subgraph only | Collect and cap the subgraph |

The left column is judgment, which is what a language model is for. The right column is
bookkeeping, which is what a computer has always been for. Every failure in this project
came from putting something in the wrong column.

### Why this is the graded skill

The course brief explicitly named token efficiency, weighing local against cloud, and
knowing what small models can do as valuable. This lesson is the practical shape of
exactly that, argued from failures I ran and fixed rather than asserted as theory.

---

## The smaller lessons

### A model cannot see what is not in its context, and it will not tell you

The Curator misjudged orphan notes because I asked "is this note an orphan?" while
handing it only the note. Whether a note is an orphan depends on every *other* note, on
incoming links the note itself has no knowledge of.

The model did not say "I cannot determine this". It guessed, confidently. Any question
whose answer depends on information outside the prompt gets answered anyway, and the
answer looks exactly like a real one. Now I check what a question structurally requires
before asking it.

### Noise from one stage can be test data for the next

The ingest model produced messy wikilinks: `[[curator]]` where `[[Curator Agent]]`
existed, and an invented `[[wikiloop]]` pointing nowhere. My instinct was to fix it at the
source.

Cleaning that up is literally the Curator's job, so fixing it in M1 would have meant
building M2 with no realistic input to test against. Leaving the noise in gave M2 real
failure cases for free. Not every imperfection between stages is a defect. Some of it is
the next stage's test suite.

### A demo finds bugs that testing does not

The `covered: false` bug survived all of my testing and died within minutes of recording
a demo. My tests asked whether the answer was correct. The demo asked how the answer
*looked*, and the system was labelling its single best behaviour, a surfaced
contradiction, as a failure to answer.

Testing checks the thing you thought to check. Demoing forces you through the whole
experience in order, which is a different net and catches different fish.

### Constraints that look arbitrary can pay for themselves

Zero pip dependencies felt like self imposed difficulty for the first two weeks. It cost
me a graph library, a PDF library, an OCR library and a PPTX parser, and each workaround
took time.

The payoff arrived at submission: anyone can clone this and run it with no virtualenv, no
lockfile, no install step and nothing to break in six months. I would not have predicted
that the constraint would end up being the feature.

### An empty tool looks broken

The first fully working version shipped with an empty vault, and it looked like a bug.
Every question was honestly refused, which is correct behaviour and reads as failure.

The fix was to ship real notes so the first question anyone asks returns a real answer
with a real path. Correct behaviour is not the same as understandable behaviour, and the
first thirty seconds decide whether anyone gets to the second minute.

### Local models are further along than I assumed, in a specific way

I expected a 14B model on a laptop to be a toy for this. It is not, but the shape of what
it is good at is specific: narrow classification and short judgment calls with the
material in front of it, reliably. Multi step reasoning across a large context, much less
so.

A local vision model transcribing a whiteboard photo correctly with no cloud involved was
the moment the local first constraint stopped feeling like a sacrifice.

---

← [04 · Ideas I discarded](04-discarded-ideas.md)  ·  [All documents](README.md)  ·  [06 · The prompts](06-prompts.md) →  ·  [Run the project](../README.md)

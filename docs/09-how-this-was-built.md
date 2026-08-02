# 09 · How this was built, with AI

Every other document here describes the product. This one describes the *making* of it,
because in a course about working with AI, how the work was done is part of the subject.

The short version: I did not type most of this project. I spoke it, an agent wrote it,
and I judged the result. What follows is what that actually looked like, including the
parts where it did not work.

---

## Two AI systems, deliberately kept apart

This project contains two completely separate uses of AI, and confusing them would make
the whole account dishonest.

| | Inside the product | Building the product |
|---|---|---|
| **What** | The three agents that ingest, curate and answer | Writing the code, the docs, and this repository |
| **Models** | `qwen2.5-coder:14b`, `qwen2.5:3b`, a local vision model | Claude, through Claude Code |
| **Where it runs** | My laptop, through Ollama | Anthropic's API |
| **Cost** | Zero | Part of my subscription |
| **Sees my notes?** | Yes, and never sends them anywhere | No, it sees the repository |

The product had to be free to run and private, because the whole point is a system I can
feed my real notes. The *tooling* I used to build it had no such constraint, so I used
the strongest model I had access to. Those are different problems and I answered them
differently on purpose.

The [decision to go local](03-decisions.md) applies to the product. It was never a claim
that I wrote the code by hand.

---

## Which models, according to the git history

I did not reconstruct this from memory. Claude Code writes a co-author trailer into each
commit it helps produce, so the repository records its own authorship. Reading it back:

| Date | What was built | Model in the trailer |
|---|---|---|
| 7 Jul, 23:38 to 8 Jul, 00:32 | M1 Ingest, M2 Curator, M3 Query, first portfolio bundle | **Claude Fable 5** |
| 22 Jul, 13:07 to 14:15 | Demo recording, the `covered: false` fix, the graph UI | *no trailer; probably Opus 4.8, from memory and not confirmed* |
| 28 Jul, 18:14 | `start.py`, the plug-and-play launcher | **Claude Opus 4.8 (1M context)** |
| 2 Aug, 17:06 and 17:19 | The `docs/` restructure and the front page | *no trailer recorded* |
| 3 Aug | Progress output, the licence, and this document | **Claude Opus 5 (1M context)** |

Two gaps are left in rather than tidied away. Five commits on 22 July and the first two
of the August restructure carry no trailer, so the honest statement is that the record is
incomplete for those sessions, not that no AI was involved.

For 22 July my recollection is Opus 4.8, and the table says so in exactly those terms: a
recollection, not a record. It would have been easy to write it in as fact, since nobody
could check it. That is precisely why it is worth marking. A project whose central claim
is that an answer should show its source cannot quietly launder a memory into evidence in
its own documentation.

Both gaps were caught while writing this table, which is the argument for writing it: a
documentation habit is only worth something if you also report where it lapsed. The gaps
could have been rewritten out of the history. Leaving them in is the more useful record.

### What the timestamps say

The three milestones were built between **23:38 and 00:32**, in one sitting of under an
hour. Milestone one was scheduled for 13 July, milestone three for 27 July.

The interesting part is not the speed. It is *what* collapsed. The thinking had already
happened: the one page proposal took four iterations before any code existed, and the
architecture, the constraints and the success criteria were decided there. What the agent
compressed was the distance between a decided design and a running program. Everything
upstream of that, deciding what to build and what good would look like, took exactly as
long as it always does.

---

## How the collaboration actually works

**I speak, I do not type.** Almost all of my input is dictated through speech to text.
That has a real effect on the shape of the work: spoken instructions are longer, messier,
and more context-rich than typed ones. I describe a goal and a constraint rather than a
command. It also means I work in prose, so the agent gets my reasoning, not just my
request, which is exactly what it needs to make good judgment calls without me.

**Verification before "done" is a standing rule.** My global instructions to the agent
say that it may never report something as finished without a real check having run, and
that the check must be named in the answer. That rule exists because I got burned: I kept
receiving confident "should work" answers and then finding broken pages myself. So the
rule is now permanent, and the [verification document](07-verification.md) is what it
produces.

**Corrections become rules, not just fixes.** When I correct the agent, the correction
gets written into a persistent instruction file or into memory, so it applies to every
future session rather than just the current one. Over months this compounds: the agent
starts each session already knowing how I want things done.

**The agent works in an isolated copy.** This restructure was done in a git worktree, a
separate checkout on its own branch, so nothing touched my working copy until I merged it
myself. I ran the merge. That boundary is deliberate.

---

## The setup behind it

What makes this more than a chat window, and what the agent actually had available:

| Layer | What it does |
|---|---|
| **Persistent memory** | 56 markdown files holding facts about how I work, my projects and my clients, loaded at the start of every session |
| **Session hooks** | Four scripts: load my knowledge vault at session start, run a memory reflex at the end, register new repositories, and a design radar on each prompt |
| **A nightly routine** | A scheduled job condenses each day's sessions into a report, so context survives between days instead of dying with the session |
| **Skills** | Reusable procedures for recurring work, for example a rule that a built web page must be checked in a real browser before it is shown to me |
| **Tool connections** | The agent can drive a real browser, read and write my notes, and reach the services I use |
| **Worktrees** | Isolated checkouts, so agent work never lands in my working copy uninvited |

The screenshots in this repository were verified this way. The agent opened the running
web UI in an actual browser, asked a question, and looked at the result, rather than
reporting that it should work.

---

## What the AI was good at, and what it was not

This is the part worth grading, so here it is without polish.

**It was good at:** turning a decided design into working code quickly. Writing in a
consistent voice across seventeen pages. Catching the things I would have left out, such
as documenting what was *not* verified. Mechanical work that is easy to get subtly wrong,
such as checking that all 111 internal links in this documentation resolve.

**It was not good at, or could not do:**

- **Finding its own blind spot.** The Curator's first version produced confident output
  while missing a planted contradiction. The agent did not notice. I noticed, because I
  had planted the contradiction on purpose. The most valuable insight in this project
  came from a human designing a test that could fail.
- **Deciding what should never be automated.** The rule that a contradiction is flagged
  and never auto-resolved is a judgment about where a machine should stop. That is a
  values call, and it was mine.
- **Knowing that something correct still looks wrong.** The `covered: false` bug survived
  every test and died the moment I recorded a demo. The agent had verified correctness.
  It took a human going through the experience in order to see that the system was
  labelling its best behaviour as a failure.
- **Taste.** The pitch deck was reworked three times, each time on my call: reframe it
  around how the app works, then cut it to five minutes. No amount of prompting produces
  the judgment that a deck is too long for the room it will be presented in.

The pattern across all four is the same, and it mirrors the project's own central lesson:
**the model is good at execution inside a frame, and the frame is the human's job.** That
is true of the local 14B model curating my vault, and it was true of the frontier model
writing this repository. It is the same finding at two different scales, which is the
thing I did not expect to learn.

---

## Honest limits of this account

- The 22 July session and the first two commits of 2 August have no model trailer. For
  22 July I believe it was Opus 4.8, but I cannot confirm it, and I have kept it labelled
  as a recollection everywhere it appears.
- I have not measured how much of the final code is character-for-character from the
  agent versus edited by me. My impression is that most of the code is agent-written and
  most of the *decisions* are mine, but that is an impression, not a measurement.
- The setup described above is what exists on my machine now. It grew over months and was
  not all in place on 7 July.

---

← [08 · Limits and outlook](08-limits-and-outlook.md)  ·  [All documents](README.md)  ·  [Run the project](../README.md)

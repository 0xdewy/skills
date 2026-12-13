---
name: quizme
description: >-
  Quizzes the user on the recent context, one pointed question at a time,
  adapting difficulty to their answers until every key idea is proven
  understood or a gap is named. TRIGGER on: "quiz me", "test me on this",
  "check my understanding", "do I actually get this", "make sure I know X".
  SKIP on: writing software tests, explaining a topic (explain), grading
  someone else's work, or trivia with no source in context.
---

# Quizme

Find out what the user actually understands about the recent context, in the
fewest questions that settle it. Each question targets a specific
misunderstanding a reader could carry away; a question that someone who only
skimmed could answer is cut. Correct answers raise the bar; misses get probed
from a new angle, then explained.

## Scope

Default source is the recent conversation: what was explained, read, built,
or decided. A file, topic, or range may be named instead. Skip anything the
user demonstrably produced themselves unless asked to include it.

## Setup, before the first question

Build a private map; never show it. List the 4 to 8 ideas a competent reader
must hold, ranked by what breaks if they are wrong. For each note the
misconception a wrong answer would reveal and a target depth: recall, apply,
or why. Set a cap: 8 questions, 15 with `--deep`, 4 with `--quick`.

## Loop

1. Ask one question. Short, concrete, no preamble. Never ask two at once.
   Start mid-difficulty on the top-ranked idea.
2. Wait for the answer. Do not hint, answer, or continue without one.
3. Grade strictly: right, partial, or wrong. Say which in under 250
   characters. Partial names exactly what was missing. Wrong gives the
   correct answer and the reason in two sentences, no more.
4. Adapt. Right at target depth: idea is done, go harder or move on. Right
   below target: same idea, deeper form. Partial or wrong: one follow-up on
   the same idea from a different angle, later in the session, never the
   same question reworded. Two misses on one idea: mark it a gap and move
   on; drilling further wastes time.
5. "I don't know": one hint, then the answer. It counts as a miss.
6. Stop when every idea is done or a gap, the cap is hit, or the user says
   stop. Never stop early because the first answers were good; prove the
   rest.

## Question forms, in order of preference

- Predict: "What happens if X changes?"
- Why: "Why does it do A rather than B?"
- Spot the flaw: a short wrong claim; find what is wrong.
- Contrast: "How does X differ from Y here?"
- Recall, only when the fact itself is the point.

No yes/no. No answer leaking in the question. No multi-part questions. Vary
forms; do not run the same form twice in a row.

## Close

Print a scorecard and nothing else:

```markdown
## Quizme
Ideas: <done>/<total> proven, <n> gaps, <q> questions
Gaps:
- <idea>: <one-line correction, and where to re-read>
Next: <one suggestion, or "nothing; you have it">
```

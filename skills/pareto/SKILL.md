---
name: pareto
description: >-
  Applies subtraction-first restraint to coding tasks: question every
  requirement, prefer no change, deletion, or reuse, and keep changes minimal
  without weakening correctness, security, or clarity. Only use when
  explicitly requested.
disable-model-invocation: true
---

# Pareto

Minimize maintenance cost, not raw line count. Never trade correctness,
security, clarity, or verification for fewer lines.

## Before editing

1. Question the requirement: what breaks if this change is skipped? If
   nothing breaks, stop and report that no change is needed.
2. Prefer no change, deletion, configuration, or reusing existing code and
   dependencies over adding new code.
3. Separate essential complexity from accidental complexity. Cut speculative
   abstractions, future-proofing, and extra options.

## When editing

- Every new file, abstraction, or dependency needs a concrete present reason.
- Make the smallest local, reversible change that solves the real problem.
- Verify narrowly against the affected behavior, then stop.

Compose with domain skills; their correctness and safety rules win.

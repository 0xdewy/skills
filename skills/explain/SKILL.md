---
name: explain
description: >-
  Explains one thing at three depths, each self-contained and hard-capped:
  under 250 characters, then under 500, then under 1000. TRIGGER on: "explain
  X", "what is X", "how does X work", "give me the short and long version",
  "ELI5 then details". SKIP on: changing code, reviewing a diff, debugging a
  specific error, or a question with a one-line factual answer.
---

# Explain

Compress the whole answer three times, to three sizes. Each tier is written
from the source, never from another tier: the 500 is not the 250 plus more
sentences, it is the full picture squeezed into 500 characters. A reader who
opens any one tier gets the complete shape of the answer at that resolution.

## Output

Exactly this shape, nothing before or after:

```markdown
## 250
<explanation>

## 500
<explanation>

## 1000
<explanation>
```

Budgets are hard caps on characters, counted on the text under each
heading. Check your draft via stdin before replying (do not leave a temp file
in the working directory):

```bash
python3 -I scripts/tiers.py <<'EOF'
<draft>
EOF
```

It prints each tier's count and fails on any overage. Cut and rerun until
it passes. Never pad a tier to approach its cap.

## Writing each tier

Write the 1000 first, then the 500, then the 250, each from scratch against
the source. Every tier covers the same ground; what changes is resolution,
not scope. Dropping a point at a smaller size is fine; opening with the
same sentences and tacking more on is not.

- 250: the shape of the whole in one or two sentences.
- 500: the whole again with mechanism visible.
- 1000: the whole again with mechanism, one concrete example, and the main
  caveat. Still no headers, bullets, or code inside a tier.
- No sentence appears in two tiers. `scripts/tiers.py` fails on one.
- Opening sentences differ across tiers; smaller tiers reframe, they do not
  truncate.
- Define a term the first time it appears in a tier, or avoid it.
- Say "unknown" rather than invent a detail to fill space.

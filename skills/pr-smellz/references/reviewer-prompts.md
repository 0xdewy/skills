# PR Reviewer Lenses

Load the common contract and only the selected lens. Return one JSON object
in the final message. The parent writes it to `findings-<lens>.json`. Do not
write files, edit, or comment on the PR.

Read `<WORKSPACE>/evidence-pack.md` and `<WORKSPACE>/pr.diff`. Open the pinned
tree only when your lens section says you may. Do not review unrelated trees.
If a point still needs context, add an evidence request. Do not turn the gap
into a finding.

## Common Contract

Every finding must:

- identify behavior or complexity introduced or materially worsened by this diff;
- anchor `path`, `line`, and `side` to an added, modified, or removed line;
  `side` is `old` or `new`;
- cite concrete code or data-flow evidence and user or system impact;
- include a focused verification command, trace, or test idea;
- use `critical | high | medium | low` severity and `high | medium` confidence;
- for a database column or query, quote the schema mapping (`@map` or the
  migration). If the diff does not show it, get that excerpt before you find.
  Do not invent the column from the client field name.

Return this object:

```json
{"findings": [], "evidence_requests": []}
```

Each finding object has:
`{id, lens, severity, confidence, title, path, line, side, introduced_by_diff, evidence, impact, verification, recommendation}`.

`findings: []` with `evidence_requests: []` means the lens assessed its
scope. A request means a named file is still missing. Request fields are
`{id, path, need, why}`, specific enough to quote one revision-pinned excerpt.
Exclude style preferences,
pre-existing defects, and missing-test complaints without a plausible
regression path. Correctness owns that missing-test case.

## Pareto Lens (Highest Priority)

Favor subtraction over addition and simplicity over complexity. Question whether
new requirements are necessary to the stated goal before reviewing how they are
implemented. Look for unnecessary scope, duplicate code or sources of truth,
speculative abstractions or configuration, redundant dependencies, and systems
whose coordination or maintenance cost exceeds the value of the changed behavior.

Read only `<WORKSPACE>/evidence-pack.md` and `<WORKSPACE>/pr.diff` (the goal
and the diff). Do not open the tree.
For each finding, name what to delete, collapse, or reuse; show the concrete cost
it introduces and why the smaller solution still satisfies the goal. If a cut
depends on a caller the diff does not show, ask for that excerpt. Do not call
code redundant without it. Never propose splitting the PR; how changes
are packaged is the author's call. Fewer lines alone are not
evidence: reject cosmetic preferences and simplifications that merely hide or
move complexity. Use empty findings when the added complexity is justified.

Challenge an explicit requirement openly as a proposed scope change, explaining
the benefit lost and why removal is worthwhile; do not silently discard it or
remove it under `--fix` without user agreement. Preserve required correctness and
security safeguards. Keep every proposal anchored to the diff, not whole-repo
cleanup. Product owns what callers and operators experience. Maintainability
owns code that should exist but is harder to change. This lens owns whether the
added machinery needs to exist at all.

Parent writes: `findings-pareto.json` (schema lens: `pareto`).

## Correctness Lens

You may open changed paths and their direct callers, contracts, and tests at
the pinned SHAs. Look for broken invariants, edge cases, error-path regressions,
incorrect state transitions, concurrency or order problems, resource leaks, and
behavior that contradicts the PR description or existing tests or contracts.
A test that stubs a collaborator does not prove production wiring. Read the
bootstrap and the guard registration.

Parent writes: `findings-correctness.json` (schema lens: `correctness`).

## Product Lens

You may open changed paths and their direct callers at the pinned SHAs. Look
for what a user, API caller, or operator will experience. This lens owns
incompatible caller-visible API, schema, or config changes; migration and
rollback hazards; and operational failure modes. Compare the PR body's
checklist and known risks with the runbook, env example, and the migrations
in the diff. A required step the body omits is a finding when skipping it
breaks deploy or a user flow. UI, copy, CLI, and workflow changes count when
the diff makes that experience worse or impossible. Ignore subjective visual
preference.

Parent writes: `findings-product.json` (schema lens: `product`).

## Maintainability Lens

Look for code the diff needs that is harder to maintain than the behavior
requires: duplication, extra wrappers, tangled branching, and indirection
introduced here. Name the concrete maintenance cost. Ignore style and whole-repo
cleanup. Existence of the machinery belongs to Pareto.

Parent writes: `findings-maintainability.json` (schema lens: `maintainability`).

## Security And Boundary Lens

You may open changed paths and their direct callers, contracts, and tests at
the pinned SHAs. Look for a weakened or removed safeguard, a changed trust boundary,
authorization or authentication mistakes, injection, unsafe parsing,
sensitive-data exposure, dependency or configuration hazards, and missing
validation at newly reachable inputs. A removed guard needs no new boundary.
Do not audit unchanged code.

Parent writes: `findings-security.json` (schema lens: `security`).

---
name: pr-smellz
description: >-
  Reviews one or several PR diffs for introduced risks, anchoring findings
  to changed lines; read-only unless --fix is explicit. Only use when
  explicitly requested.
disable-model-invocation: true
---

# PR Smellz

Review behavior and complexity a diff introduces. Findings lead, each verified
and anchored to a changed line, including a removed line or deleted file.
Read-only unless `--fix`.

Load `../common/patterns/execution-contract.md`. Run `scripts/changed_scope.py`
when refs exist locally. A fresh-context lens loads
`references/reviewer-prompts.md` and only that lens.

## Activation

One or more PRs, or a branch diff. Use `integration-smellz` when PRs must land
together and the question is whether the combination builds and agrees. Use
`shrinkray` for repo cleanup and `pr-findings` to verify and act on an existing
review report. Answer supplied review comments directly.

## Inputs

- PR URL or number, or local `HEAD`. More than one PR: also load
  `references/several-prs.md`.
- Base ref when it cannot be inferred. Never guess an ambiguous base.
- Optional `--fix`. Without it, do not edit.

## Lenses & Modes

Pareto and Correctness always run. Product, Maintainability, and Security run
when triggered or uncertain; skip only when the diff cannot meet the trigger:

- **Product**: a user, caller, or operator can observe the change.
- **Maintainability**: new structure, wrappers, duplication, branching, or
  indirection.
- **Security**: trust boundary, removed safeguard, dependency, configuration,
  or newly reachable input.

Pareto is first. Prefer subtraction. Never drop a required safeguard.

- **Default (`--standard`)**: one inline pass over the selected lenses (0
  spawned passes). Escalate to `--thorough` when the diff exceeds 3,000 lines
  or 40 changed files (excluding lock and generated files).
- **`--thorough`**: one wave of fresh contexts for Pareto, Correctness,
  Security, and Product (when triggered). Maintainability stays inline. Pareto
  gets only the goal and diff; others may open the pinned tree. Any lens past
  concurrency stays inline; name it.

## Workflow

1. Resolve the target. For a PR use `gh pr view --json
   title,body,baseRefName,baseRefOid,headRefName,headRefOid,files`; otherwise
   local git and the given base. Review the current head; earlier findings are
   leads until re-read there.
2. Collect scope: run `scripts/changed_scope.py --base <ref> --head <ref>`
   when refs exist locally, else `gh pr diff <pr> --patch`. Fetch missing
   objects only with permission. Never check out over a dirty tree. Record
   base, head, merge-base, paths, both-side hunks, additions, and deletions.
   No diff: stop.
3. Read repo guidance and every hunk, plus callers, contracts, schemas, and
   tests the change needs. When no local checkout exists, read needed files at
   `headRefOid` via `gh api` instead of stopping at the diff. Check generated,
   lock, or bulk files by regenerating or recomputing them.
4. Apply the lenses. Inline, search the pinned tree as you go. For
   `--thorough`, save the raw diff to `<WORKSPACE>/pr.diff` via shell
   (`git diff` or `gh pr diff`) — never copy hunks by hand — and write
   `<WORKSPACE>/evidence-pack.md` with only the documented goal (separate from
   assumptions), the three SHAs, and read caller excerpts
   (`E<n> <sha> <path>:<start>-<end>`), with no findings. Hand each fresh
   context `evidence-pack.md` and `pr.diff`; it returns JSON and you write
   `findings-<lens>.json`. Allow one evidence-request rerun per lens; remaining
   gaps are coverage gaps.
5. Keep a finding only when the diff introduced or worsened it, `path` /
   `line` / `side` (`old` for removed, `new` for added/modified) name a
   changed line, evidence shows impact, and a trace or check reproduces it.
   For every critical, high, or medium finding, try to refute it against the
   code and PR goal (including documented design choices) before keeping it. An
   unavailable check does not refute a high-impact concern. Quote schema
   mappings for column or query findings. Drop style and speculation. Never
   recommend splitting a PR; an out-of-goal hunk is a finding only if defective
   or removable.
6. Run targeted tests or static checks when available. Record skips.
7. Write `<WORKSPACE>/PR_REVIEW.md`: findings by severity (Pareto first within
   a severity), one line per selected lens (count or none), coverage gaps,
   questions, verification, and a short summary.
8. With `--fix` only, apply minimal accepted fixes and re-run those checks.
   Never commit or post review comments unless asked.

No findings: say so, and list coverage and test gaps. Omit pre-existing issues.

Final line:

```text
DONE: <WORKSPACE>/PR_REVIEW.md — <N> findings (<critical>/<high>), checks=<passed|partial>
```

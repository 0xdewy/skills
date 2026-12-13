---
name: integration-smellz
description: >-
  Deep-reviews every PR in a PM issue or board's multi-repo integration for
  defects, cross-PR contract breaks, and work that can be cut or simplified.
  Read-only. Only use when explicitly requested.
disable-model-invocation: true
---

# Integration Smellz

Find what is wrong with a set of related PRs before they land: defects in each
PR, breaks across PRs and repos, and work to cut. Never report open PRs,
landing order, or pending release steps as findings. Read-only: no merges,
retargets, pushes, comments, or board edits (use `pr-findings` to act on the
report).

Load `../common/patterns/execution-contract.md` and
`references/review-contract.md`.

## 1. Resolve the set

From a PM issue, board view, or PR URLs, refresh every PR's live state and
record repo, number, state, base, head SHA, and stack parent. Drop closed PRs
no longer in the release. Include merged PRs that open ones build on and
consumer repos that read what they change, without expanding to the whole org.

Work in full clones under `WORKSPACE` (`git clone --shared` from a local clone
when present, else clone directly; unshallow and fetch `pull/<n>/head`). Never
fetch into, check out, or build in a shared checkout. Record access failures as
coverage gaps.

## 2. Compose against today's bases

Review each PR as it will land, not as it was written:

1. Per repo, on a detached branch at the current base tip in the `WORKSPACE`
   clone, merge open PRs in stack order with `git merge --no-edit`. If a PR
   conflicts, record it as a finding, abort that merge, and continue composing
   the rest. Base commits since the merge-base touching the same files are
   semantic-merge risks.
2. Check every cross-repo pin each PR records (manifests, lockfiles,
   compatibility files, workflow defaults, test literals): full SHA, on the
   upstream default branch or an in-set PR head, and consistent. A pin to an
   in-set PR head is expected, not a finding.
3. Build the composition in a `WORKSPACE` clone and run the locked check plus
   each PR's tests. A failure is a finding; an unrun build is a gap. Never
   resolve a code conflict: test the head on its own base and mark the
   composition untested. Finish builds before spawning reviewers.

## 3. Map the seams

Write `seams.md` before review: one row per changed interface (wire types,
protocol versions, persisted state, paths, file formats, manifest/config
fields, CLI, policy/idempotency keys, error codes, enums, agent docs). List
producer and every consumer at the composed revisions, including released peers
that still read it. End each row `agrees`, `breaks: <id>`, or
`unchecked: <why>`. The orchestrator owns `seams.md`.

## 4. Review

Read every changed hunk before writing a finding. A reviewer that has not read
its diff has not reviewed that PR; note it in coverage. Never treat the PR body
as the diff.

Spawn fresh-context reviewers, at most 6 at once, each writing only its own
file under `reviews/` (no extra workdirs):

- **Wave 1 (one per open PR)**: its diff against its stack parent, PM goal,
  composition result, and seam rows. Reads its repo at head and peers at
  composed revisions. Applies the lenses and recurring patterns; returns
  findings, seam results, and whether every changed hunk was read.
- **Wave 2 (one seam reviewer)** when multiple repos are involved: takes
  `seams.md`, Wave 1 results, and the cross-PR checklist; closes open rows and
  traces each producer -> consumer -> user path, including failure, retry,
  upgrade, and rollback.

Without subagents, run the roles in sequence and state so.

## 5. Verify, then report

Re-check every finding against source; keep it only if code shows it or a
focused check reproduces it. Merge shared root causes. Run a skeptic pass on
every medium or higher finding to try to refute it, including documented,
user-disclosed design choices. Drop refuted findings and findings on heads that
moved.

Write `INTEGRATION_REVIEW.md` (self-contained; never defer locations or
evidence to `findings.json`):

1. **Findings** by severity: PR(s), `repo:path:line` at SHA, what breaks for
   whom, evidence, and fix. None? First line says "No defects found".
2. **Cuts**: what to delete or simplify, saved cost, lost benefit. Moving a
   change to another PR is not a cut.
3. **Coverage**: per PR, SHA, composed or not, finding count, unread parts
   (fully reviewed = every changed hunk read), and seam tally.
4. **Questions**: open points that could hide a defect.

In chat give counts and one line per critical, high, or medium finding and per
cut; point to `INTEGRATION_REVIEW.md` for the rest.

Final line:
`DONE: <WORKSPACE>/INTEGRATION_REVIEW.md — <N> findings (<critical>/<high>), <M> cuts, <K>/<T> PRs fully reviewed, <S> seams unchecked`

## Watcher mode

When a host supplies `scope.json` and a stage JSON contract, load
`references/watcher-contract.md`; its rules win over conflicting ones above.

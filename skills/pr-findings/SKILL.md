---
name: pr-findings
description: >-
  Verifies findings from a PR or integration review report against current
  code, then fixes your own PR or posts review comments on someone else's PR.
  TRIGGER on: "check these findings", "act on PR_REVIEW.md", "triage this
  review report", "fix or comment on these findings". SKIP on: running a PR
  review (pr-smellz), writing a PR body (pr-describe), or building a plan
  (implement).
---

# PR Findings

Take a review report (such as `PR_REVIEW.md` or `INTEGRATION_REVIEW.md`),
verify every finding against the real code, and act only on what holds up:
fix your own PR directly, or post clear review comments on someone else's PR.

## Inputs

- A review report pasted in or given as a file path.
- Optional PR URL, PR number, or local branch if the report does not name it.

## Workflow

1. **Determine ownership** per PR before making edits or posting comments.
   Compare the PR author (`gh pr view <pr> --json author --jq .author.login`)
   with the signed-in user (`gh api user --jq .login`).
   - Local branch with no PR, or PR authored by you: **own PR** (fix in code).
   - PR authored by someone else: **other's PR** (post PR comments; do not
     edit code unless asked).
   - Multi-PR report: decide per PR.
   - Ownership unclear: ask before editing or commenting.

2. **Verify every finding** against the current code at the PR head (or local
   tree). Treat each finding as a lead, not a fact. Read the file, surrounding
   callers, contracts, and tests before deciding. Classify each finding:
   - **Valid**: confirmed in current code, real impact, not already fixed, and
     not an intentional documented choice.
   - **Invalid or stale**: refuted by code, already fixed, or false positive.
     Drop it.
   - **Uncertain**: impact is unclear or the right fix has unresolved
     trade-offs. Do not guess; skip acting on it and report why.

3. **Act on valid findings**:
   - **Own PR**: apply minimal fixes only for findings where you are certain
     how to fix them cleanly. Do not add unrelated refactors. Run relevant
     tests or checks after editing. Never commit or push unless asked.
   - **Other's PR**: check existing PR review comments first so you do not
     duplicate one. Submit a single `COMMENT` review via `gh api`
     (`repos/{owner}/{repo}/pulls/{number}/reviews`) with inline comments
     anchored to each finding's file and line. Use a top-level PR comment only
     when a finding has no diff line. Write each comment for a reader with no
     prior context: state what breaks, why it matters, and a concrete fix.
     Never mention the report or smellz skills. Never approve or request
     changes unless asked.

## Report

Give a short summary grouped by outcome:

- **Acted on**: fixes applied (with test results) or PR comments posted (with
  PR URL).
- **Dropped**: invalid or stale findings, one line each with the reason.
- **Uncertain**: skipped findings, what you checked, and what needs a decision.

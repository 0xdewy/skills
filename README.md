# Skills

AI behavior packs that coding agents can load for specialized roles. Skills are
closer to workflows than prompt templates: they define activation boundaries,
tooling, verification, and completion signals.

---

## Install

First, install the `skill` CLI to your system:

```bash
./install.sh
```

This symlinks `skill` into a directory on your PATH so the installed command
stays synchronized with the repository source.

```bash
skill install-all            # install every skill in this repo
skill install <path|url>     # install one skill from a local dir or git URL
skill remove  <name>         # remove one
skill list                   # list installed skills
skill update  <name>         # pull latest for git-cloned skills
skill repair                 # repair links and prune broken managed links
skill -y reinstall-all       # non-interactive full relink for scripts/CI
```

Local skills are linked through a central store into Codex, Claude, OpenCode,
Agents, and Hermes discovery directories. `skills/common/` is linked alongside
them so sibling-relative `../common/...` references work after installation.
`skill repair` removes only broken links that point into that managed store;
unrelated user-managed links are preserved.

See [INSTALL.md](INSTALL.md) for Python and system requirements.

---


Every skill is one of two kinds, read off its frontmatter:

- **Model-invocable.** The description carries concise `TRIGGER` and `SKIP`
  phrase boundaries so the agent can route to it:

  ```yaml
  description: Does X. TRIGGER on: "audit my design", "fix the UI".
               SKIP on: "performance issues", "add a backend endpoint".
  ```

- **Human-only.** Costly workflows and personas set
  `disable-model-invocation: true` and say they run only when explicitly
  requested. No trigger list.

```
You: "audit my app's design"
Agent: [loads frontend-qa skill]
Agent: "Evaluating layout consistency, typography, color, spacing..."
```

---

## The Skills

**Review** — find defects before they land:

| Skill | What it does |
|---|---|
| [pr-smellz](skills/pr-smellz/SKILL.md) | Diff-scoped review of one or several PRs with changed-line findings and targeted checks |
| [integration-smellz](skills/integration-smellz/SKILL.md) | Reviews every PR in a multi-repo integration for defects, cross-PR contract breaks, and cuts |
| [pr-findings](skills/pr-findings/SKILL.md) | Verifies findings from a PR or integration review report, then fixes your PR or comments on someone else's |
| [frontend-qa](skills/frontend-qa/SKILL.md) | Headless-browser QA: functional flows, visual audit, scoped fixes proven by re-run |
| [audit-debian-server](skills/audit-debian-server/SKILL.md) | Read-first security audit, hardening, and monitoring for Debian/Ubuntu servers |

**Improve** — make existing work better:

| Skill | What it does |
|---|---|
| [student-counsel](skills/student-counsel/SKILL.md) | The Student builds toward the ideal Form; Socrates, possibly another model, questions it until it is true, good, and beautiful |
| [pareto](skills/pareto/SKILL.md) | Subtraction-first restraint: question requirements, prefer deletion or reuse, keep changes minimal |
| [shrinkray](skills/shrinkray/SKILL.md) | Behavior-preserving cleanup: size and dead code by default, correctness or security on request |
| [invariant-miner](skills/invariant-miner/SKILL.md) | Mines implied behavioral properties and tries to falsify them with generative tests |

**Communicate** — make work legible to others:

| Skill | What it does |
|---|---|
| [explain](skills/explain/SKILL.md) | One thing at three depths: under 250, 500, and 1000 characters, each self-contained |
| [quizme](skills/quizme/SKILL.md) | Adaptive one-question-at-a-time quiz on the recent context until every key idea is proven or a gap is named |
| [implement](skills/implement/SKILL.md) | Carries out a written plan exactly, investigating every uncertain step and adding nothing extra |
| [pr-describe](skills/pr-describe/SKILL.md) | Rewrites a PR title and body for a reader with no context: why, what changed, how to verify |
| [attention](skills/attention/SKILL.md) | Lists the open PRs that need you now: reviews requested, conflicts, failing checks, unresolved threads |
| [vfs-docs](skills/vfs-docs/SKILL.md) | Self-describing docs/ trees: names carry the meaning, depth is zoom, `tree docs/` is the index |

**Reference** — domain facts loaded on request:

| Skill | What it does |
|---|---|
| [rust-evm](skills/rust-evm/SKILL.md) | EVM internals: revm, Foundry, bytecode, Yul, gas optimization |
| [llm-providers](skills/llm-providers/SKILL.md) | Hosted LLM API endpoints, auth headers, env vars, SDKs, and where to find current models |
| [philosopher](skills/philosopher/SKILL.md) | Talk with Plato/Socrates, Nietzsche, Seneca, or Diogenes, each speaking in character from their own public-domain writings |

---

## Retired Skills

Retired skills live in Git history. Restore one only if its behavior is not
covered by a current skill.

## Plugin Compatibility

This repository installs skills, not Codex plugins. A plugin pack that embeds
these skills must keep its own manifest and marketplace validation in its
native toolchain. Validate archived Claude plugin packs with
`claude plugin validate <pack-root>`; validate Codex plugins with the Codex
plugin manifest validator. Do not treat marketplace availability as an
installation—verify installed status separately.

---

## Design Principles

- **Routing before weight.** Frontmatter TRIGGER/SKIP catches user language;
  each skill's Activation section names its neighbours. If a task is one direct
  action, do it directly.
- **Cheap first.** Skills with modes start at `--quick` unless the task
  genuinely needs parallelism, isolated context, or multiple workstreams.
- **Lazy context.** Keep `SKILL.md` small. Put long prompts, examples, scripts,
  and domain facts in lazy-loaded resources.
- **Evidence-backed completion.** `DONE:` is earned by checks, artifacts, or
  cited evidence, not by reviewer enthusiasm.

## Validation

Run the lightweight repo validator after skill edits:

```bash
python3 scripts/validate_skills.py
```

It checks skill frontmatter, size limits, referenced resource paths, invocation
contracts, token budgets, and eval JSON.

To execute evals against a live agent backend and grade the results:

```bash
python3 scripts/run_evals.py --skill pr-findings          # run one skill's evals
python3 scripts/run_evals.py --skill pr-findings --id 1   # one eval
python3 scripts/run_evals.py --all --dry-run              # plan only (no invocations)
```

The runner auto-detects `claude`/`codex`/`opencode` (prefer claude), captures
artifacts per eval into the results dir, and grades via the skill's own
`evals/grade.py` or the canonical generic grader. Use `--backend`, `--model`,
`--grader`, and `--timeout` to override defaults.

For evals with outcome-only assertions, compare the skill against direct work:

```bash
python3 scripts/run_ablation.py --skill invariant-miner --id 3
```

Pass `--grader-model codex:<model>` to judge with Codex instead of the default
Anthropic/Claude path.

---

## Creating a Skill

Skills are `SKILL.md` files with YAML frontmatter that declare their name and
description:

```markdown
---
name: my-skill
description: What it does. TRIGGER on: "these phrases". SKIP on: "those phrases".
---

## Workflow
1. Understand the problem.
2. Do the work.
3. Verify.

DONE: <output> — <summary>
```

Validate any new or edited skill with `python3 scripts/check_sources.py` and `python3 scripts/validate_skills.py`.

---

MIT License. See [LICENSE](LICENSE).

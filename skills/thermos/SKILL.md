---
name: thermos
description: "Run both harsh reviews, the bug and security audit and the code quality audit, with independent reviewers, then merge their findings. Use for thermos, double thermo review, or combined bug, security, and code quality branch audits."
---

# Thermos

Run two review passes independently, then synthesize their results.

## Workflow

1. Determine the scope from the request, PR, current branch, or named files.
2. Gather the diff (`git diff <base>...HEAD`, base usually `main`, plus uncommitted changes) and the full contents of the changed files, so reviewers need not guess.
3. Start two fresh reviewers who did not write the change, in parallel if you can, otherwise one at a time in separate new sessions. Give both the same diff and file context, and ask for prioritized findings with `file:line` evidence.
   - Reviewer one follows [thermo-nuclear-review](../thermo-nuclear-review/SKILL.md): bugs, breaking changes, security, developer experience breakage, feature flag leaks.
   - Reviewer two follows [thermo-nuclear-code-quality-review](../thermo-nuclear-code-quality-review/SKILL.md): maintainability, structure, file size growth, tangled conditionals, abstractions.

   If those files are not available, put the one-line focus above in each brief and ask for a strict, diff-scoped audit.
4. Synthesize: findings first, deduplicated. Weight overlapping findings more heavily, resolve disagreements with your own judgment, and keep the summary brief. Name remaining uncertainty.

With no fresh reviewer available, give the two briefs to a human. A self-review by the author does not count as either pass. Report findings only. Do not edit code or post to the PR unless asked.

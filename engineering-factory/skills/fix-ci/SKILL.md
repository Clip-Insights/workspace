---
name: fix-ci
description: "Find failing PR checks, inspect logs or external check links, and apply focused fixes"
---

# Fix CI

## Trigger

Branch or PR CI is failing and needs a fast, iterative path to green checks.

## Workflow

1. Find the active PR or branch and list its checks. With the GitHub CLI: `gh pr checks --json name,bucket,state,workflow,link`. Without it, use the hosting site's checks page or ask the user for the failing log.
2. Inspect failed jobs and extract the first actionable error. Use the CI service's job logs when available; otherwise use the check link to identify the failing command or service.
3. Apply the smallest safe fix.
4. Run the failing command locally to confirm the fix.
5. If the branch belongs to this task, push the verified fix under [Default delivery](../../policies/shared.md#default-delivery). Otherwise ask before pushing. After a push, re-check the whole check set and repeat until green.

## Guardrails

- Fix one actionable failure at a time.
- Prefer minimal, low-risk changes before broader refactors.
- Keep the hosting service's check list as the source of truth for overall PR CI state.

## Output

- Primary failing job and root error
- Fixes applied in iteration order
- Current CI status and next action

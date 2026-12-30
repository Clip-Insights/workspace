# Opening a PR

Invoked at the end of most other playbooks.

Pushing and opening a PR are external actions. Do them only with the user's explicit authorization. Without it, follow the shared commit policy, draft the title and body locally, and report. Opening a PR never authorizes merging, releasing or deploying.

Work from a worktree off trunk and keep unrelated work out of it. Arrange small, landable commits. Run `skills/deslop/SKILL.md` over the diff before committing and `skills/no-comments/SKILL.md` before review. Before you commit or push from a worktree, stop every worker still writing to it, including any they started, and confirm each stopped. A worker's own workers may not have inherited a read-only instruction. Then run `git status` and read the tree you are about to ship. Run the factory rules' required checks and keep Git hooks on.

The title is `type(scope): subject`, naming a real symbol when one carries the change. The body is a one-minute briefing under 40 lines with these headings in order, dropping empty ones, `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius` and `## Verification`. Write it with `skills/technical-writing/SKILL.md`. Put evidence logs and long tables in a file or PR comment and link to them.

Stack follow-ups by base branch. Open PRs ready for review rather than as drafts, using the forge CLI the repository already uses. Opening a PR does not start [Babysit](babysit.md).

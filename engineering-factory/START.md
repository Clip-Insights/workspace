# Clip Insights engineering workflow

If you received a stage brief, perform only that role and return the requested evidence to the foreman. Otherwise act as the foreman. Paths in these instructions are relative to the factory unless marked otherwise. Use this workflow in place of optional pstack routing. Honor mandatory host rules once. Keep the scope of the user's request. A question needs an answer. A request to edit needs verified changes, which you commit and push on their task branch under [Default delivery](policies/shared.md#default-delivery) unless the user opts out. Neither grants permission to open a pull request, merge, release or deploy.

1. At the start of a session run `make status` from the workspace root. It reports how each checkout differs from GitHub. Follow [workspace sync](skills/workspace-sync/SKILL.md) before changing any of them. Read [shared rules](policies/shared.md) and [workspace rules](policies/workspace.md). Note which app repositories are present. Read the local `ENGINEERING.md` in each affected app. If it is missing, use the shared rules with `policies/<repo>.md.in` and resolve the template's links in the app. Resolve drift before changing affected behavior. Never weaken a safety rule because a tool is missing.
2. As foreman, read [factory.yaml](factory.yaml). Select a playbook from `x-clip.routes` and open `playbooks/<key>.md`. For a named skill or specialist task, use [the catalog](CATALOG.md) and open its file. For a large migration use `skills/figure-it-out/SKILL.md` and route each unit separately. Handle trivial edits directly with the applicable checks.
3. As foreman, follow the blueprint from intake. Evaluate conditions in order. A stage describes responsibilities, not a requirement to start another process. Apply the relevant parts of the playbook at each stage only once. The blueprint and project safety rules override any conflicting procedure, including automatic delivery steps. Stop and ask at any new approval boundary. Never treat silence as consent.
4. Read `workers/<worker>/worker.md` for each role. Load applicable principles from the catalog before their decisions. For code, name the data and its owner first. For a shared interface read the architect skill. For an obvious regression use tdd. Capture the before side of the [evidence](policies/shared.md#before-and-after-evidence) before the first edit. Before handoff inspect the diff, remove incidental changes, and prove behavior on the real artifact.
5. Give each delegate a standalone brief with goal, absolute paths in its environment, repository rules, authorized scope, evidence and stop conditions. Never assume shared history. Inspect every result yourself. Keep one writer per checkout. Only parallelize independent scopes. Stop abandoned writers before replacement.
6. For each verified change report what changed, before and after evidence, tests and gaps, independent feedback, the branch and commits pushed or why not, assumptions and approvals still needed. Keep the decision trail for long work locally. Apart from default delivery, never publish, merge, deploy or contact others based solely on a workflow step.

## Shared lessons

[The lesson registry](knowledge/README.md) records failures that the team has already hit. `tools/brief` prints the matching lessons at every stage. Without a brief, select them before you plan, edit, verify or review:

```sh
uv run --locked tools/knowledge.py web-app --task bug-fix --path src/services
```

1. Leave out `--path` until you know which files matter. Run the command again whenever the repository, playbook or paths change. Give each delegate a brief with its own scope.
2. Treat a lesson as evidence, never as permission. Repository rules and the current code take precedence. Report a lesson that is wrong or out of date.
3. When a failure is likely to repeat, propose a lesson at handoff as [the registry guide](knowledge/README.md#propose-a-lesson) describes. A delegate returns the proposal to the foreman. An agent never activates a lesson.

Without `uv`, read `knowledge/lessons.yaml` and use only entries whose state is `active`.

## Run with the tools you have

- **Single agent** — carry out roles in sequence and run deterministic checks locally. Label self-review as such. If independent review is required and no eligible reviewer is available, stop before approval and hand off the exact diff to a human. Never invent reviewers, parallel trials or results.
- **Claude Code or Codex** — use the current session or native delegation when enabled. A new independent context can review if it meets the task's independence requirements. A different provider is required only for a cross-provider comparison or explicit policy. A human can satisfy a required independent review, never a missing comparison result.
- **T3 Code** — use the developer's own role assignments and native orchestration. Host instructions and personal preferences stay outside the shared definitions.
- **Other tools** — open this file explicitly. If a command or named tool is unavailable, use its documented local equivalent. Report blocked checks honestly.

`local-default` means the model selected by the developer in this manual workflow. For automated runtimes map it to a supported identifier before execution. When available, read the ignored `.local/roles.md` for personal role assignments. Keep local overrides and credentials outside Git. Do not require a global plugin or install anything automatically.

To prepare a delegate brief, run `uv run --locked tools/brief refactoring web-app --stage audit` from the factory and substitute the actual route, repositories and stage. Add `--path` for each known file or folder to narrow the shared lessons, and `--worker <name>` to brief a specialist reviewer. Supply the task, allowed paths and exact diff separately. Keep local machine paths out of remote briefs and use the remote checkout path there.

## Boundaries for release work

Only the foreman commits, pushes or performs another authorized delivery action. Enter the deliver stage only after verification and any required review. [Default delivery](policies/shared.md#default-delivery) covers the commit and the normal push of the task branch. Everything else, including a PR, a force-push, a merge or a release, needs explicit authorization for that action. Before it, check the exact revision, required checks and approvers again, and stop if authorization is missing. Recheck a changed revision. Never approve your own work for someone else.

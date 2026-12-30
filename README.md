# Clip Insights engineering factory

The team shares engineering decisions and checks. Each developer picks their coding agent. Start with [the workflow](START.md) or browse [the playbooks and skills](CATALOG.md).

## Set up a workspace

Clone [the workspace](https://github.com/Clip-Insights/workspace) for a reproducible checkout. It pins this factory and the four apps as submodules.

1. Clone `Clip-Insights/workspace` without `--recurse-submodules`, which would request every repository.
2. From its root run `make setup`, or select a smaller profile that matches your GitHub access. For example, `make setup PROFILE=frontend DEPS=0` requests only the three clients and the factory, without dependencies. [Workspace rules](policies/workspace.md#parent-workspace) list the profiles, the other commands and the pull request order.

Without the parent, set up a standalone workspace.

1. Clone this repository as `engineering-factory` beside any of `backend`, `web-app`, `main-site` and `chrome-extension`.
2. In this folder run `python3 tools/sync --write` to install the entry points and app guides. Use Python 3.10 or newer. Existing custom instructions block the update. Compare them with the corresponding template and preserve any local rules before moving the old file aside.

Then start working in either layout.

1. Open the directory that contains `engineering-factory` in your coding tool so it can read both the factory and the app. Start a new session. If you only have access to the app, its generated guide contains the minimum process and repo-specific safeguards. If an app revision has no `ENGINEERING.md`, the agent uses [the shared rules](policies/shared.md) and `policies/<repo>.md.in` from this factory.
2. Ask your agent to read `engineering-factory/START.md` and explain which checks a folder rename requires. It should pick the web app, find the library tests and include both full verification and offline Playwright for library changes.

| Tool | Entry point |
| --- | --- |
| Codex | The workspace or app `AGENTS.md` points to the workflow. |
| Claude Code | `CLAUDE.md` imports that same entry point. |
| T3 Code | The selected agent uses its own discovery mechanism. Use native orchestration if available. |
| Other assistants | Include the path to [START.md](START.md) in the request. |

UI work also needs the current team copies of `PRODUCT.md` and `DESIGN.md`. These live outside the factory. The parent repository tracks both at its root. An app revision or standalone clone may lack the design guide. Obtain the approved copies before UI work and follow the workspace comparison procedure.

Use [setup-pstack](skills/setup-pstack/SKILL.md) for optional local role assignments in `.local/roles.md`. No subscription, specific model, global plugin or new API key is required by these files. Your tool's own requirements still apply.

## Run a task

Give your agent the desired outcome. For example, ask it to refactor the library hook while preserving folder names returned by the server. The foreman chooses the playbook, captures the behavior, verifies the patch and gets an independent review. A single-agent session can do the implementation and checks, then prepare a review brief for another person.

The agent interprets the [Open Factory blueprint](factory.yaml). These files do not run a daemon, intercept tools, launch providers or enforce permissions. Keep branch protections, repository checks and human approvals in place. The `local-default` model alias is for this manual workflow. Map it in an external runtime before use. The public 0.2.0 format differs from Warp's hosted format.

With [uv](https://docs.astral.sh/uv/) installed, generate a stage brief for a delegate in the same workspace.

```sh
uv run --locked tools/brief refactoring web-app --stage audit
```

Add the goal and diff. For a remote worker, replace local paths with the corresponding checkout paths and include the needed files. Never send private data or credentials. A reviewer who wrote the patch cannot count as independent.

## Change the process

| Edit | Purpose |
| --- | --- |
| `factory.yaml` and `playbooks/` | Route goals, assign workers and define transitions and gates |
| `skills/` and `workers/` | Reusable procedures, engineering principles and roles |
| `policies/workspace.md` | Workspace layouts, cross-repository contracts, approvals and database rules |
| `policies/shared.md` and `policies/<repo>.md.in` | Standalone workflow and app rules. Template links resolve in the target checkout. |
| `scorers/` and [benchmarks](benchmarks/README.md) | Opt-in rubrics and repeatable local trials |

1. Update the source above. Keep the role sheet and trial results local.
2. Run `uv run --locked tools/validate.py --catalog` after changing routes or skill descriptions.
3. Run `python3 tools/sync` to preview drift and `python3 tools/sync --write` to refresh installed guides. The generator checks checkout identity and refuses handwritten changes. Keep the Next.js managed block synchronized with the installed generator.
4. Run `./scripts/verify` here and in every affected application. The factory validates its local schema subset, cross-file references and tests. It compares guides only for the apps that are checked out, so use the parent's `full` profile to check all four. Standalone CI has no apps to compare. Each app checks its generated headers for accidental edits. Only the factory can compare the full text with its source templates. Review generated changes with each app's owners.

For rollout, merge the factory first, then the matching app changes, then the parent pins. To roll back, restore the reviewed factory and guide revisions together. In the parent, revert the pull request that moved their pins. Personal agent preferences remain on the developer's machine.

## Origin

Ported from [t3-pstack 3.1.2](https://github.com/chhoumann/t3-pstack/tree/v3.1.2). [Upstream notices and MIT licenses](vendor/t3-pstack/NOTICE.md) cover the adapted material. The routing skill became START.md and the blueprint. Host dispatch, plugin installation, watcher scripts and model detection became portable instructions or explicit manual steps. The installed plugin stays untouched.

The validation schemas are from [Open Factory Spec at 131a6e0](https://github.com/warpdotdev/open-factory-spec/tree/131a6e04ef01c287967a0470a55a9cf48b05b907) under [Warp's MIT license](vendor/open-factory/LICENSE).

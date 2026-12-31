# Shared lessons

`lessons.yaml` holds failures that the team has already hit, so that no agent repeats them. Git is the only storage. `tools/brief` and `tools/knowledge.py` use the same selection, which depends only on the registry and the arguments. [The workflow](../START.md#shared-lessons) says when to run it.

```sh
uv run --locked tools/knowledge.py backend                                # active lessons for one repository
uv run --locked tools/knowledge.py --task feature --path web-app/src/pages  # the path names the repository
uv run --locked tools/knowledge.py --proposed                             # proposals that await review
uv run --locked tools/knowledge.py --check                                # part of ./scripts/verify
```

Lessons with the scope `[shared]` apply to every repository. If you name no repository, you see only those. A path is relative to its repository or starts with the repository name. It matches a trigger that contains it or lies inside it. The output lists the ids that the task or paths ruled out.

## Fields

The key is the lesson's id. [The schema](lessons.schema.json) requires every field.

| Field | Content |
| --- | --- |
| `scope` | Repository names from `factory.yaml`, or `[shared]` for all of them |
| `triggers.tasks` | Playbook names. Leave empty unless the failure can occur only in those playbooks. |
| `triggers.paths` | Files or folders, without wildcards. Leave empty if the lesson always applies. |
| `symptom`, `failed_approach` | What someone observes, and what caused it or did not work |
| `remedy`, `verification` | What to do instead, and the command or observation that proves it |
| `evidence` | Repository, full commit on `main` and file that support the lesson. For engineering-factory use workspace commits and workspace-relative paths. |
| `owner` | A GitHub login from this repository's CODEOWNERS, who answers for the lesson |
| `lifecycle` | `proposed`, `active`, or `retired` with a `reason`. Only active lessons reach a brief. |

## Propose a lesson

1. Prefer a test, type or lint that makes the failure impossible. Propose a lesson only if the failure is likely to repeat and the code cannot prevent it yet.
2. Look for an existing lesson on the subject. Propose a change to it instead of a second one.
3. Write the entry with `state: proposed`. Leave `evidence` empty until the supporting commit is on `main`.
4. If editing the factory is within your authorized scope, add the entry on a task branch and run `./scripts/verify`. Otherwise return the YAML in your report. Never widen your scope to record a lesson.

Never include credentials, personal or customer data, private messages, or local paths. Never base a lesson on a [benchmark](../benchmarks/README.md) task, its withheld tests or its fix. The check catches common patterns and direct citations only, so read the entry yourself.

## Review a lesson

The owner compares the entry with its evidence, then asks for the change to `active` in a pull request. The code owner's review of that pull request is the approval, and the registry records no other. An agent may prepare the edit when the owner asks, but never decides it. An `active` entry on an unmerged branch is still awaiting review.

When the code makes a lesson obsolete or wrong, set it to `retired` with the reason. Keep the entry so that nobody proposes it again. The same review applies.

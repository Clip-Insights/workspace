## How we work

Use the developer's chosen agent. Follow the shared factory when available. If the factory is missing, say so and apply this minimum process locally.

1. Identify the repository, current changes, user goal and evidence that would prove success. Read the relevant architecture, contract and release notes. Answer questions without editing.
2. Reproduce bugs before fixing them. Pin behavior before refactoring. For a feature, agree on observable outcomes and test the failure boundary. For performance work, repeat the same workload before and after.
3. Keep one writer per checkout. Inspect every delegated diff and rerun its checks. Work sequentially when delegation is unavailable.
4. Verify the actual behavior and run `./scripts/verify` in every changed repository. Report failures and skipped checks. Never bypass Git hooks or weaken tests.
5. Refactors, performance work and optimization require a separate read-only review after implementation. Report the suggestions. Without an eligible independent reviewer, request human review and leave approval pending. A self-check cannot grant approval.
6. Commit and push under [Default delivery](#default-delivery). Report the changes, the [before and after evidence](#before-and-after-evidence), remaining risks and decisions. Get explicit authorization before opening a pull request, publishing in any other way, merging, sending messages or making destructive changes. Releases and deployments require the listed approvers. Keep secrets and environment file contents out of commits, prompts, logs and replies.

Only run backend tests through its isolated scripts. Never run plain `pytest` or `manage.py test` on the host or write through `psql`. For other database commands, resolve the actual Django host in the same environment first. Ask before any nonlocal access. Ask before changing public canonical URLs or redirects. Preserve compatibility with installed clients. Change backend contracts first, then pin reviewed revisions in clients.

Run repository commands from the repository root. Paths in this guide refer to that checkout.

### Default delivery

Commit finished changes and push their task branch without asking again. Working under this guide counts as the user's request for those two actions, in every playbook. The user can opt out for a task or in personal instructions, for example with "don't commit", "don't push" or "keep it local". No commit also means no push.

All of these must hold:

- **Verified.** Every required check, including `./scripts/verify`, passed on the exact content you commit. If unrelated edits were in the checkout during the checks, rerun them in a clean worktree of the commit before you push.
- **Reviewed.** Any required review covered this diff and left no open blocker. If the diff changes afterwards, verify and review it again.
- **Yours.** Every change belongs to this task. Stage named files or hunks, never everything. Read the staged diff for secrets, private data, captures and scratch files. Leave unrelated edits as they are.
- **On a safe branch.** The branch was created for this task and nobody else is writing to it. It is not `main`, a release branch, a protected branch or a detached checkout. Pushing it cannot start a release, a production deployment or an automatic merge.

Push with `git push -u origin <task-branch>`, naming the branch and keeping hooks on. Never force it. If a condition fails or Git rejects the push, leave the work local and report why.

Only the agent that leads the task commits and pushes. Delegates return their diff. A playbook step that calls for a commit during the work may commit a verified unit locally before the required review. Nothing is pushed before that review.

### Before and after evidence

Every handoff and pull request for a change shows the behavior before and after it, captured from the running product or command. Use every row that applies.

| Change | Evidence for both sides |
| --- | --- |
| Motion, navigation or a flow with several steps | Video of the same steps |
| Static appearance, such as CSS, layout or copy | Screenshots of the same page, state and viewport |
| Backend improvement, such as speed, cost or capacity | Benchmark with the same workload, data, machine and settings. Give the run count, median, range and errors. |
| Correctness | The same reproduction, failing before and passing after |
| Anything else | The same command or request on both sides. For a refactor, the same behavior check passes on both. |

- Capture the before side before the first edit, or later from the base commit in a separate worktree. Name both revisions.
- If a side cannot be captured or does not exist, say which one, why, and what you checked instead. Never pass off a still image as proof of motion, an estimate as a benchmark, or a staged or outdated capture as current.
- Use test data. Keep credentials and personal data out of captures, and keep captures out of Git.
- In a pull request, use the template's before and after section, or `## Verification` if it has none. Attach captures to the pull request itself, never to another host. If you cannot attach one, say so there and give its local path only in the handoff.

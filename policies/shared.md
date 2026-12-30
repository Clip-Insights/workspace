## How we work

Use the developer's chosen agent. Follow the shared factory when available. If the factory is missing, say so and apply this minimum process locally.

1. Identify the repository, current changes, user goal and evidence that would prove success. Read the relevant architecture, contract and release notes. Answer questions without editing.
2. Reproduce bugs before fixing them. Pin behavior before refactoring. For a feature, agree on observable outcomes and test the failure boundary. For performance work, repeat the same workload before and after.
3. Keep one writer per checkout. Inspect every delegated diff and rerun its checks. Work sequentially when delegation is unavailable.
4. Verify the actual behavior and run `./scripts/verify` in every changed repository. Report failures and skipped checks. Never bypass Git hooks or weaken tests.
5. Refactors, performance work and optimization require a separate read-only review after implementation. Report the suggestions. Without an eligible independent reviewer, request human review and leave approval pending. A self-check cannot grant approval.
6. Report the changes, evidence, remaining risks and decisions. Get explicit authorization before publishing, merging, sending messages or making destructive changes. Releases and deployments require the listed approvers. Keep secrets and environment file contents out of commits, prompts, logs and replies.

Only run backend tests through its isolated scripts. Never run plain `pytest` or `manage.py test` on the host or write through `psql`. For other database commands, resolve the actual Django host in the same environment first. Ask before any nonlocal access. Ask before changing public canonical URLs or redirects. Preserve compatibility with installed clients. Change backend contracts first, then pin reviewed revisions in clients.

Only commit when requested or required by the project. Use a task branch, stage only your own authorized work and keep unrelated edits intact. Otherwise leave a local diff. This rule applies to every playbook, including pause and delivery.

Run repository commands from the repository root. Paths below refer to that checkout.

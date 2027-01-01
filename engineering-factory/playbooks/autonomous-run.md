# Autonomous run

**You own the exit condition. Define done, then drive to it without stopping.**

Autonomy covers reversible work inside the granted scope. Commits and normal pushes of the task branch follow [Default delivery](../policies/shared.md#default-delivery). Autonomy never grants opening a PR, force-pushing, merging, releasing, deploying, deleting data or sending anything else outside the session. Those need the user's explicit authorization.

1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N changes verified, pixel diff zero).
2. Pick a wake mechanism and name it after the run. Use the host's scheduler or event watch if it has one, and remove it when the run ends. An event to watch (CI, a merge, a ref advancing) gets a watcher with a long time-based heartbeat as fallback. With no event, use a fixed interval sized to when the result is worth checking again. If the host has neither, loop inside the session, and tell the user plainly if the run will need a prompt from them to resume.
3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, commits if it advanced, and discards changes that did not help. A speculative extra that "might help" gets reverted. Sequence the work per `skills/principle-sequence-verifiable-units/SKILL.md`, verifying each unit before the next instead of batching checks at the end.
4. Discoveries that support the goal are yours. Fix broken skills, related bugs, flaky verifiers, review noise, tooling failures, orphaned follow-ups and fixable drift under the factory rules. Keep out-of-band fixes in their own commit or change set. Do not park reversible work for the human. Surface only irreversible or unauthorized actions, genuine product or preference calls that no experiment can settle, and real dead ends. Keep the predicate as the main drive and return to it after each side fix.
5. Checkpoint every iteration per `skills/show-me-your-work/SKILL.md`, one row for what changed and whether the predicate moved.
6. Stop when the predicate is met. A plateau is not a stop, so change approach and push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

**Reply.** Give the exit condition, iterations run, what landed, what was discarded, the before and after evidence and the final predicate state.

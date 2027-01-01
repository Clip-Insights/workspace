# Feature

**You own the design. Plan, review, verify.** Delegate implementation when workers are available and stay in the lead.

1. Trace the affected subsystem.
2. Settle the shape with `skills/architect/SKILL.md`.
3. Write the throughput checkpoint as four todo items. A dimension that does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped.
   - **Blocking first steps.** Gates that run before any fan-out.
   - **Independent workstreams.** Disjoint files, services or layers may run in parallel. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target per `skills/principle-separate-before-serializing-shared-state/SKILL.md`. Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, say why.
4. Give the implementer a specific scope. Name the file paths, the data shape and its organizing structure per `skills/principle-model-the-domain/SKILL.md` (a state machine over scattered booleans, a table or registry over branching, a typed model over repeated shape assumptions, chosen before any logic is written) and the success criteria. When several shapes are valid (error handling, abstraction layer, test structure), use `skills/arena/SKILL.md` so alternatives surface and a cross-judge guards the pick.

   When review is required, keep implementation and review separate. Without delegation, own the diff yourself and request a human reviewer for any independent gate. A writing worker either works in your checkout while you write nothing, or in its own worktree. Commit what it builds on first and name that base commit in the brief. Do not write files or run a suite in a worktree a worker still holds, because fencing a file in prose is not a lock. Make surgical edits, check upstream-derived files against their source, port shared-primitive improvements to all consumers and verify each.
5. Verify on the matching surface and complete the [before and after evidence](../policies/shared.md#before-and-after-evidence). The before side comes from the base revision. "Inconclusive" or wrong-surface is not a pass, so flag it.
6. Arrange small, ordered commits and stack follow-ups per `skills/principle-sequence-verifiable-units/SKILL.md`, building, verifying and committing each unit before the next.
7. If the design is contested, use `skills/interrogate/SKILL.md` before pushing.
8. Push under [Default delivery](../policies/shared.md#default-delivery). For an explicitly requested PR, follow [Opening a PR](opening-a-pr.md).

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner may fan out after the blocking phase. Fan out at the lead level only for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Start a fresh owner rather than chaining interrupts.

**Reply.** Say what you built, the before and after evidence, what you chose and why, the throughput checkpoint and open decisions. Use tables for design alternatives.

# Bug fix

**You own this task. Plan, review, verify.** Delegate investigation and the fix when workers are available, and stay in the lead. Otherwise do them yourself in the same order.

Be scientific. Every shipped line traces to runtime evidence. A speculative extra that "might help" is a hypothesis, not a fix, and does not ship. When evidence refutes a hypothesis, revert what it motivated. Ship the smallest change the evidence justifies and nothing more.

1. Reproduce it yourself on the matching surface through a control skill (such as `skills/control-ui/SKILL.md`), even when a debugging protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the control surface cannot reach the target, and only after driving it as far as it goes. If it will not reproduce directly, synthesize the trigger, tighten conditions or instrument until it fires.
2. Binary-search the cause. Form candidate hypotheses and rule them out until one survives. Seed them with a trace of the affected subsystem and `skills/why/SKILL.md` for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence and eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Do not guess. Keep a long or stubborn hunt going per [Autonomous run](autonomous-run.md). Confirm the surviving mechanism with runtime evidence before any design or review fan-out.
3. Plan the fix. If it crosses a function boundary, use `skills/architect/SKILL.md` first. Give the implementation a specific scope.
4. Verify on the same surface. The original repro now passes. Keep both runs as [before and after evidence](../policies/shared.md#before-and-after-evidence), with screenshots or video when the bug is visible. "Inconclusive" or wrong-surface is not a pass, so flag it. Unit tests show branch behavior, not absence of the bug.
5. Order the commits so the failing repro lands before the fix in history. See `skills/tdd/SKILL.md` for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy or unclear. This applies `skills/principle-sequence-verifiable-units/SKILL.md`.
6. Commit and push under [Default delivery](../policies/shared.md#default-delivery). For an explicitly requested PR, follow [Opening a PR](opening-a-pr.md).

**Reply.** Say what was broken, the root cause, the fix and how you verified it. Show the failing and passing evidence. Redact credentials and personal data.

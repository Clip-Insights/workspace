# Perf issue

**You own the measurement story. Plan, review, verify the numbers.** Tie every fix to a measurement and do not read source instead of measuring.

1. Capture a baseline trace through the matching control skill. Vet the baseline and each later number with `skills/benchmark-checklist/SKILL.md`.
2. Trace the code to ground hypotheses. Do not claim a performance ceiling without running it first. Try the performance mantras in order, cheapest first.
   1. Don't do it. Stop work whose result nothing uses rather than cheapening it.
   2. Do it, but don't do it again.
   3. Do it less.
   4. Do it later.
   5. Do it when they're not looking.
   6. Do it concurrently.
   7. Do it cheaper.

   When an earlier mantra meets the target, stop.
3. Plan the fix from the trace. If it crosses a function boundary, use `skills/architect/SKILL.md` first. Delegate implementation if workers are available and review the diff. Capture a post-fix trace. Verify each attempt before trying the next, per `skills/principle-sequence-verifiable-units/SKILL.md`.
4. Parse and compare the artifacts (for example load JSON into sqlite and diff). "Inconclusive" or wrong-surface is not a pass, so flag it.
5. Cite the measurement as [before and after evidence](../policies/shared.md#before-and-after-evidence) in the handoff and any requested PR.
6. Get an independent read-only review after verification and report the suggestions. If no independent reviewer is available, hand the diff to a human and leave approval pending. After the review, commit and push under [Default delivery](../policies/shared.md#default-delivery). For an explicitly requested PR, follow [Opening a PR](opening-a-pr.md).

For sustained improvement against a metric rather than a one-off fix, use [Hillclimb](hillclimb.md).

**Reply.** Give the baseline number, post-fix number, delta, run count, range and artifact path.

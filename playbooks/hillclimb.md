# Hillclimb

**You own the metric and the experiment's integrity. Supervise and review the attempts.** This is for sustained, iterative improvement of one measurable thing against a target. A one-off fix is [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md).

The core discipline is one change, one measurement, keep or revert. Never stack untested changes and never claim a win from code inspection (`skills/principle-prove-it-works/SKILL.md`).

1. Ground the workload and architecture before choosing the metric. Trace the target, name the realistic workload dimensions that can move the result (data size, history, state, concurrency) and pick a case that reproduces the user's complaint. If no case reproduces it, fix the repro instead of hillclimbing. Then fix one metric, which direction is better, and a checkable stop predicate that pairs a target with a floor on attempts so a lucky early win cannot end the run (for example "at least 50% better than baseline and at least 10 iterations"). Use the user's numbers when given, otherwise agree them.
2. Build the measurement harness, prove its sensitivity, then freeze it (`skills/principle-build-the-lever/SKILL.md`). Run contrasting realistic workloads and confirm the target case shows the symptom while easier cases separate as expected. If the harness cannot distinguish them, revise the workload or metric. Vet it with `skills/benchmark-checklist/SKILL.md` before freezing, and make it print its error count and a count of work done. Once frozen, one repeatable command emits the metric, sampled enough to clear the noise (median of N, not a single run). Record the baseline and a green run of the regression gate (the tests that must keep passing) before any change.
3. Open the decision log per `skills/show-me-your-work/SKILL.md`. Keep a `decision.tsv` with one row per attempt holding id, hypothesis, change, before, after, delta, tests, verdict (kept or reverted) and note. Read it before each attempt. Keep it out of version control.
4. Ground each hypothesis in the model from step 1 so it names a specific mechanism ("defer X off the boot path because it blocks first paint"), not "try memoizing something". For a performance metric, order hypotheses by the performance mantras in step 2 of [Perf issue](perf-issue.md). Borrow only their order, not that step's stop rule.
5. Loop with one hypothesis per iteration.
   - Give the change a tight scope, to a worker if available, and review the diff (`skills/principle-guard-the-context-window/SKILL.md`). Several independent hypotheses may run in parallel, each in its own worktree. Without parallelism, run them one at a time.
   - Measure before and after with the frozen harness and run the regression gate. Do not let parallel runs contend for the machine while measuring.
   - Accept only when the metric moves past noise and the gate stays green. Otherwise revert the change in full.
   - Make one commit per accepted fix, staging only the files you changed (`git add <files>`, never `-A`). Log the row either way.

   Each iteration ends in a check before the next begins. If the run is unattended, borrow only the wake mechanism from [Autonomous run](autonomous-run.md), not its stop rule.
6. Push past the first plateau. After several rejects in a row, change category, combine near-misses, reread the source or try something more radical before concluding the hill is climbed. Correctness and simplicity outrank the number. Revert a win that breaks behavior and keep a simplification that holds the number (`skills/principle-laziness-protocol/SKILL.md`).
7. Stop when the predicate is met, or when the remaining ideas are marginal and not worth their cost. Do not relax the predicate, and do not quit while cheap untried hypotheses remain. If stuck, say so instead of spinning.
8. Get an independent read-only review after verification and report the suggestions. If no independent reviewer is available, hand the diff to a human and leave approval pending. For an explicitly requested PR, follow [Opening a PR](opening-a-pr.md) with the accepted commits stacked in the order they landed.

**Reply.** Give the metric and target, baseline to final with percent delta, iterations run (kept and reverted), each accepted fix on one line, the `decision.tsv` path and the best idea you would try next.

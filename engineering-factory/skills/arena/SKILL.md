---
name: arena
description: "Produce several independent candidates for the same task, pick a base, and graft in the strongest parts of the others. Use for 'arena this', or when one attempt at a non-trivial artifact would lock in the wrong shape."
---

# Arena

Make a checklist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before you start any candidate.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate produces.
2. Derive a rubric of 3 to 6 concrete, gradeable criteria for success on *this* task. It is the picker's tool in Phase D. Candidates see only the task.
3. Choose the candidates. Use at least two, three by default. Prefer different sources: different models, different agent tools, or different people. Add more for several design directions. Repeat one source when the work is volume-bound rather than judgment-sensitive.
4. Give each candidate its own output location (a separate git worktree or a separate temporary directory), so none can overwrite or read another.

## Phase B: Fan out

Give each candidate the task, the path to the shared grounding material, its own output path, and the instruction to produce the artifact plus a short rationale naming the alternatives it considered and rejected.

Run them in parallel if you can. Otherwise run them one at a time, each in a fresh session or context that has not seen the other candidates. Manual equivalent: paste the same brief into separate new chats and save each answer to its own folder. If only one context exists, write the candidates yourself in deliberately different shapes and say they were not independent.

A candidate that produces nothing is a dropout. Continue with the rest and say so.

## Phase C: Cross-judge

After all candidates finish, give a judge the rubric and the candidates labelled only by path. The judge is fresh: it wrote no candidate, and where possible it comes from a different model or vendor than the person or agent doing the pick, or is a human. It inspects only and changes no file. It scores each candidate on each criterion and recommends a base. With no fresh judge available, skip this phase and say so. If the surrounding process mandates an independent judge, stop and ask a human to judge.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each criterion by criterion, not on overall feel, and compare with the judge. Agreement confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous, so read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API ([laziness protocol](../principle-laziness-protocol/SKILL.md)).

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things each. Fold each graft in by hand, redesigning so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus. If they diverge wildly, Phase A was under-specified. Reframe and rerun rather than averaging.

## Phase F: Verify

Verify the synthesized artifact on the real thing: run it, read the values, inspect the diff ([prove it works](../principle-prove-it-works/SKILL.md)). If verification finds a problem the arena missed, either the frame was wrong (reframe and rerun) or a candidate caught it and you missed the graft (go back to Phase E).

## Output

One synthesized artifact and a short note: the base and why, the judge's verdict or why there was no judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, how independent the candidates were, and the verification result.

---
name: interrogate
description: "Adversarial review by independent reviewers who try to break a change or design; only findings proven by a run survive. Use for 'interrogate', 'challenge this', 'stress test this code', 'find blind spots', or 'tear this apart'."
---

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent in your own words from the user's message, the commits, and the PR description ([in your own words](../in-your-own-words/SKILL.md)). Ask the user when the intent is unclear.

## Fan out

Use at least two, ideally three, **fresh** adversaries: reviewers who did not write the change and have not seen the author's reasoning. Prefer different models or tools, or people. Run them in parallel if you can, otherwise one at a time in separate new sessions. If you wrote the change and no fresh reviewer exists, you may probe it yourself, but label the result "self-check, not an interrogation". If an independent review is required, ask a human to run it.

Give each adversary its own copy of the code (worktree or directory) including uncommitted changes, and the scope, the intent, and this brief, with no persona:

> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own copy. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## Verify

Rerun each finding's command yourself. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause. Do not pick a winning reviewer: adversaries find different failures, so the verdict keeps every verified finding.

## Output

- **Intent**: the restatement.
- **Reviewers**: who or what reviewed, and how independent they were.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and who found it. Say "no verified findings" when none survive.
- **Dropped**: for each reviewer, the count of dropped findings and why.

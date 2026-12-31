---
name: figure-it-out
description: "Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or work a human reviews after stepping away. Scales rigor to the task, runs a hypothesis loop, and logs decisions. Use for 'figure it out'."
---

# Figure it out

When the task matches no playbook, design one. The deliverable before any code is the workflow itself: phases that scale rigor to the task, run the scientific method, and leave a decision trail a human can audit later.

## Start

Make a checklist. Its first item is to review the engineering principles that apply (the sibling `principle-*` skills, or the Principles section of [START.md](../../START.md) if present). Then add the phases below.

## Phase A: Frame

Ground first, then commit. Don't start until you can state:

- The definition of done as a predicate that can come out false ([prove it works](../principle-prove-it-works/SKILL.md)).
- Scope, quantified: rough units and effort, plus blockers found while grounding.
- The rigor level, biased high. One-way doors and high blast radius get more. Reversible low-stakes steps get less. Rigor means gates and artifacts, not "try harder".

Present the framing and tradeoffs before a long run. Reversible work proceeds, but a multi-hour run earns one checkpoint. Publishing, deploying, merging, deleting data, and external writes always need approval.

## Phase B: Design the workflow

Decompose into atomic units that land independently. Put the riskiest unknown first. Verification and scaffolding come before features.

- Build the verification check before the work, with the baseline captured from the unchanged state, so it reads "old value vs new value".
- For one-way-door design decisions, sketch competing designs ([architect](../architect/SKILL.md), [arena](../arena/SKILL.md)). Skip this for mechanical work whose shape is already clear.
- Decide what can run in parallel. Split only across real seams, give each worker its own worktree or directory, and don't over-split. Sequential work is fine.
- Write the phase list down. That list is what the human reviews.

Then add the designed steps to the checklist and execute them, logging each as it lands.

## Phase C: Run the loop

Each unit is an experiment: state the hypothesis, make the smallest change, measure against the predicate on the real artifact, keep it if it advanced, revert it if not. Verify each unit before starting the next.

- Verify by inspecting the artifact, never a self-report. When something passes too easily, suspect the observation method.
- Check delegated work with a judge other than the worker. If a worker games the gate, reset and tighten the contract. If the gate is wrong, fix the gate as its own change rather than routing around it.
- A verdict is VERIFIED, NOT VERIFIED, or INCONCLUSIVE. Inconclusive is not a pass. Don't hide a negative.

## Phase D: Keep the audit trail

Keep a decision log as in [show-me-your-work](../show-me-your-work/SKILL.md): one row per decision with what, why, evidence, and result. Offer to commit it if a reviewer needs it to trust the result.

## Phase E: Verify and hand back

Check the whole against the Phase A predicate on the real product. Turn any recurring correction into a gate, lint rule, test, or script.

**Reply:** the playbook you designed, the rigor level and why, the decision log path, what is verified against the predicate, and what is still open.

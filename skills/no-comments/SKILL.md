---
name: no-comments
description: "Have a fresh reviewer condemn unnecessary code comments and workaround code, fix the accepted findings, and offer checks that enforce the constraints comments claim. Use to strip comments before review."
---

# No comments

A reviewer who did not write the code judges the comments. Act on accepted findings.

## Scope

Use the caller's files or diff. Otherwise use the diff against the base branch (default `main`), including the working tree.

## Steps

1. Give a fresh reviewer (a new agent session or a person) the scope and [references/comment-reviewer.md](references/comment-reviewer.md). The reviewer must see the uncommitted changes. It reports and does not edit. If none is available, say that the review was not independent and apply the rubric yourself, or ask a human when independence is required.
2. Inspect the report. Reject application-code edits, scope escapes, deletions covered by an exception, and `MUST KILL` reasons that are wrong. Flags about surprising behavior in our own code stay actionable, and those comments are not restored. A keep survives only with proof that it concerns something we cannot change. Audit for missed lint and type suppressions. Suppressions that hide correctness or safety checks stay `MUST KILL`. Before accepting a thin `IMPORTANT` or `do not remove` verdict either way, trace the symbol and check the history. If a kill is ambiguous, do not restore the comment. If a keep is refuted or still ambiguous, delete it. Send one rejected report back with the failure named. If the second is also rejected, report the job as failed.
3. Apply the accepted deletions. Fix trivial flags directly: delete a dead path, drop a parameter, use the real API. If a fix needs a new shape, sketch it once for the whole accepted set before implementing ([architect](../architect/SKILL.md)).
4. Make the smallest root-cause fix in scope and remove every named workaround. If the root cause is out of scope, land the smallest in-scope fix and report the rest open. Never add symptom guards.
5. Constraint comments say things like `do not remove`, `do not change wording`, or `talk to X before changing`. Keep those about things we cannot change. For the rest, offer the cheapest in-scope type, runtime check, test, or CI lint. Wait for approval. Unattended runs need the caller's pre-approval. If approved, encode it, then delete the comment. Otherwise delete it, report the constraint as unenforced, and sketch the out-of-scope work.
6. Report the deletion count, restored comments, reruns, design sketch, fixes, encoding offers and results, unenforced constraints, and open work.

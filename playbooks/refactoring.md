# Refactoring

**You own the contract. The structure changes. The behavior does not.** This differs from [Feature](feature.md), which adds behavior, and [Bug fix](bug-fix.md), which corrects it.

If the cleanup reveals a missing feature or a real bug, split it out and ship the structural change first against the pinned contract. A redesign is allowed, but name it and route to Feature. Large or cross-cutting structural work belongs to `skills/figure-it-out/SKILL.md`. This playbook is for focused to medium changes.

1. Pin the behavior contract first. Trace the affected subsystem to learn it, then write a characterization test, snapshot or equivalence harness that captures current behavior before any structure moves. If the area has no coverage, write the pin before touching structure. Type checks and lint are not a pin.
2. Name the structure the code is missing per `skills/principle-model-the-domain/SKILL.md`. Boring code stays when the shape is already clear and local. The reshape must delete branches or invalid states, not add indirection.
3. Name the target shape. State what the module layout, types and call graph would be if built today (`skills/principle-foundational-thinking/SKILL.md`, `skills/principle-redesign-from-first-principles/SKILL.md`). If the target crosses a function boundary, use `skills/architect/SKILL.md` before the move.
4. Subtract before you add. Delete dead code, collapse one-caller wrappers, drop redundant validators and remove orphan references before introducing the new shape (`skills/principle-subtract-before-you-add/SKILL.md`). Ship the smallest change that reaches the target (`skills/principle-laziness-protocol/SKILL.md`). Revert speculative cleanup.
5. Move in small behavior-preserving steps, each keeping the pin green. For API reshapes, migrate every caller and delete the old API in the same wave (`skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md`), with no compatibility shims or parallel paths. Where factory rules require older clients or published contracts to keep working, that requirement wins. Check every rename against the actual files, because renames silently miss usages in strings, prose and back-references. Mechanical edits may go to a worker with a specific scope (file paths, names being moved, behavior to hold).
6. Prove behavior is unchanged on the real artifact, not "it compiles" (`skills/principle-prove-it-works/SKILL.md`). For larger reshapes, diff old and new outputs, replay a recorded baseline or smoke-run the matching surface through its control skill.
7. Confirm the change is worth keeping. The measure is reduced reader load (`skills/principle-minimize-reader-load/SKILL.md`). If the diff lowers it nowhere, revert it.
8. Arrange small ordered commits, a subtraction commit, then the reshape, then any follow-on cleanup, keeping each slice green per `skills/principle-sequence-verifiable-units/SKILL.md`. Run [Opening a PR](opening-a-pr.md).

**Reply.** Give the structure that changed, the pin you held it against, the equivalence proof, the reader-load delta, what shipped and what was reverted. No new behavior.

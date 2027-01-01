# Visual parity

**You own pixel-exact equivalence. The baseline is the spec and you do not touch it.** Verify equivalence by image diff, not by eye.

1. Establish the baseline before any migration, using a visual regression harness that screenshots the current component across its states, plus the target when matching two implementations. No baseline means no parity claim. This is a blocking prerequisite, not a follow-up.
2. State and hold these rules against shortcuts. No harness modifications, no baseline tampering and no component restructuring to make a diff pass. If the baseline looks wrong, stop and ask instead of editing it.
3. Migrate one component at a time. Components may be migrated in parallel, one owner and worktree each (`skills/principle-separate-before-serializing-shared-state/SKILL.md`). Shared primitives migrate first as a blocking phase.
4. Verify each component against its baseline with an image diff on the matching surface through `skills/control-ui/SKILL.md`. A nonzero diff fails, so investigate the pixel delta. Repeat until the diff is zero.
5. Keep the baseline, result and diff images as [before and after evidence](../policies/shared.md#before-and-after-evidence), and add video for anything that moves. Commit and push under [Default delivery](../policies/shared.md#default-delivery). For an explicitly requested PR, follow [Opening a PR](opening-a-pr.md) per component or per safe batch.

**Reply.** List components migrated, the before and after images and diff result for each, the baseline harness location and what is left.

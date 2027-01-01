# Pause safely

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** This is explicit only. On "keep going", "going to bed, keep going" or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new and stop any workers you started.
2. Take no irreversible action to pause. No new PR and no new push. Let an authorized push that is already under way finish.
3. Make the work durable. Commit verified units locally on the task branch as [Default delivery](../policies/shared.md#default-delivery) allows, and leave the push to the resumed session. Commit unverified work only if the user asks for a checkpoint, and say in one line of the commit body what is broken or unchecked. Otherwise list the uncommitted paths in the resume note.
4. Write the resume note outside the conversation. Capture intent, what you were doing, progress and what is verified, current state, next steps, key files and gotchas. Put it in a durable file, such as `<slug>-resume.md` in a location a later session can find. If a `skills/show-me-your-work/SKILL.md` trail exists, point at it instead of duplicating it.

**Reply.** Say where you are in the loop, what is on disk and what is still only in your head (paths, no diff dumps), the commits you made, whether the tree is clean and the first action on resume. This is a pause, not a final report.

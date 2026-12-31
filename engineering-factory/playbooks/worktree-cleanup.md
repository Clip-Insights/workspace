# Worktree and simulator cleanup

This is the one playbook that deletes user state with no code review to catch a slip, so the gates below are the review.

1. **Snapshot and audit, writing nothing.** Record `df -h /`. Set `GIT_OPTIONAL_LOCKS=0` so status checks do not write to another agent's index. Take every path from `git worktree list --porcelain`, never hand-typed (`skills/principle-encode-lessons-in-structure/SKILL.md`), and skip the main checkout. For many worktrees, script the audit (`skills/principle-build-the-lever/SKILL.md`). Record for each one the following.
   - Size (`du -sh`) and age of the HEAD commit.
   - Whether HEAD is merged, with `git merge-base --is-ancestor <head> <base>`. The base is the branch PRs actually merge into, which may differ from `origin/HEAD`. Fetching it is a write, so do it deliberately. Squash merges are not ancestors, so PR state is the stronger signal.
   - Uncommitted and ignored files, with `git -C <path> status --porcelain --untracked-files=normal --ignored=matching`. The explicit flag beats a config that hides untracked files.
   - Commits only its HEAD or HEAD reflog reaches, meaning no branch, tag, remote or branch reflog holds them.
   - Whether its branch is pushed, ahead, detached or has no remote.
   - Its PR state. An open or draft PR wins over a newer closed one.
   - The most recent session that worked in it, if the host keeps records. Match the full path so similar names do not collide.
2. **Classify.** Any judgment is advice, not permission. Label each with the first that applies.
   - `hold-wip` for tracked uncommitted edits or unreadable state.
   - `hold-scratch` for untracked files.
   - `hold-reflog` for commits only HEAD or its reflog reaches.
   - `hold-ignored` for ignored files outside known build and cache directories.
   - `hold-open-pr` for an open or draft PR.
   - `verify-recent-chat` for session activity in the last four days.
   - `safe` for merged or with a finished PR.
   - `review` for everything else.

   The pinned and active sessions are the real truth. Get that set from the user and any host records, and check every candidate against it. An audit has marked `safe` a worktree the user had pinned, so the pinned set wins.
3. **Verify usage before deleting.** For every `verify-recent-chat` row or anything doubtful, read this project's session records (workers may help) to learn whether it is pinned or ongoing and which worktrees it touches. Ongoing work can start sibling worktrees for experiments and repros that never appear by name in a session list.
4. **Pause on irreversible loss.**
   - Tracked edits need the diff shown and a decision first, because removing a clean worktree is recoverable from its branch but uncommitted work is gone.
   - Untracked paths must be named and approved. Delete only approved ones with `git --literal-pathspecs -C <path> clean -fd -- <file>...`, so a name such as `notes[1].md` matches only itself.
   - Ignored files such as `.env` or local settings may exist nowhere else. List them and get a decision.
   - Reflog-only commits are kept with `git branch <name> <sha>`. Find them with `git -C <path> reflog`.
   - Treat unreadable state as tracked edits. A `prunable` worktree has lost its directory, a plain remove does not refuse it, and removing it drops its HEAD and reflog. Its id is the directory under `.git/worktrees/` whose `gitdir` file names its path. Inspect with `git log -1 worktrees/<id>/HEAD` and `git reflog show worktrees/<id>/HEAD`. Remove it by path, never with a bulk prune.

   Clean, merged and unused worktrees may proceed. Anything with tracked edits, unknown state, untracked or ignored files, reflog-only commits or current use pauses.
5. **Remove the confirmed set.** For each path run a plain `git worktree remove <path>`. It deletes every ignored file with the directory, and under `status.showUntrackedFiles=no` every untracked file too, so worktrees with either wait for step 4's decision. It refuses a worktree with tracked edits or a lock, and that refusal is the stop. Leave it and report it. Never add a force flag or delete the directory by hand. Branch refs survive. Confirm with `df -h /` and list again.
6. **Simulators and other reclaimers.** Where Apple tooling is present, simulators are often the next biggest win. Options are `xcrun simctl --set testing delete all` (test device clones), `xcrun simctl delete unavailable`, and `xcrun simctl runtime list` then `xcrun simctl runtime delete <id>` for old runtimes. Also consider Xcode `DerivedData` and device support files, and package caches. Each is a deletion, so get approval and clear only caches the user has not asked to keep.

**Reply.** Give `df -h /` before and after with space reclaimed, the worktrees removed and a one-line reason for each held back (which session uses it, or what uncommitted work it has).

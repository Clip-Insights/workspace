---
name: recall
description: "Reconstruct recent working context from chat history, live state, and the shared record (user reports, prior fixes, incidents), then give a tight current-state brief. Use for 'recall my work on X', 'what have I been working on', 'where did I leave off', before starting or resuming work."
---

# Recall

Before you start or resume work, rebuild the user's recent working context and hand back a tight capsule of where things stand and what to do next. Read only what the in-scope threads need, then stop. Stay read-only.

There are two records. Personal history holds what the user and their agents did and decided: chat transcripts, notes, decision logs, stashes, branches. The shared record holds everything that happened around the same code under other names: symptoms users keep reporting, fixes that shipped and were reverted, errors still firing in production. It lives in source control, the issue tracker, team chat, documents, and error tracking. A feature with a long bug tail keeps most of its story there.

1. Route. If the user already gave a full state summary (paths, branch, change), use it and skip the mining. Resuming one specific chat or branch is just reading that one.
2. Lock the scope. Pin the window ("recent" defaults to the last 7 days), the topic if named, and the project (the current one; never read another project's history unasked). State the scope back. Never quietly turn "all" into "recent N".
3. Search history. Use your tool's chat history if it has one and you can read it. Otherwise use `git log --all --since=...`, `git reflog`, `git branch --sort=-committerdate`, `git stash list`, notes, and logs, and ask the user to paste or export relevant chats. Order by last update. Search the topic first and read only matching parts. For each source record: topic, goal, decisions, open threads, corrections, and artifacts, with a pointer. Split across helpers if you have them, keeping raw transcripts out of the main context.
4. Sweep the shared record whenever the topic names a feature, file, subsystem, or bug. Ask of each source: what is the current state, what was tried and didn't hold, what are users still reporting. A null result is a finding. Say which sources you could not reach.
5. Verify against live state. Check surfaced PRs, branches, and tickets with `git`, `gh`, or the hosting site. A note saying something is done is not proof.
6. Write the brief.

## Output contract

Lead with the capsule, then threads, problems, and next move.

- **Capsule.** At most 5 bullets: what this work is and where it stands.
- **Threads.** One line each with exactly one status tag: `[merged #N]`, `[open PR #N]`, `[in flight <branch>]`, `[verified, uncommitted]`, `[reverted #N]`, or `[planned, not started]`.
- **Problems.** At most 5 recurring ones, including symptoms users keep reporting and any fix that shipped and was reverted.
- **Next move.** The single most useful next action, concrete.

Leave out adjacent work unless it blocks this one. Cut detail before you cut threads. Cite history by its pointer and shared findings by source (PR number, ticket ID, link). Strip private context before any public output.

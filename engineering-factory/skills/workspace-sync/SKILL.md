---
name: workspace-sync
description: "Keep the workspace and the app repositories in step with GitHub without losing anyone's work. Use at the start of a session, before starting a branch, after a pull request merges, or when a checkout is behind, detached or has unexpected changes."
---

# Workspace sync

Run commands from the workspace root. `git -C web-app` runs Git inside `web-app/`. Replace it with the repository you mean.

## Start of every session

```sh
make status
```

It fetches each checkout and prints what differs from GitHub, with the next command. It changes no files or branches. Other people and agents share these checkouts, so run a suggested command only on your own work or on a clean checkout that nobody is using.

## Commands

| Situation | Run |
| --- | --- |
| Get the newest version of everything | `make pull` |
| Start work in an app | `git -C web-app fetch origin`<br>`git -C web-app switch --no-track -c <task-branch> origin/main` |
| Your edits are not on a branch | `git -C web-app switch -c <task-branch>` |
| Your branch is behind `main` | Commit first, then<br>`git -C web-app fetch origin`<br>`git -C web-app merge origin/main` |
| Your pull request merged | `git -C web-app switch main`<br>`make pull`<br>`git -C web-app branch -d <task-branch>` |

`make pull` moves only clean checkouts that are on `main` or on no branch. It leaves uncommitted changes, unpushed commits and task branches alone and says so. Treat that as information about someone's work, not as an obstacle to clear.

## Unexpected changes or deleted files

Assume they are someone's unfinished work.

1. Look without changing anything.

   ```sh
   git -C web-app status --short
   git -C web-app diff --stat -- public
   ```

2. Ask the user whose changes they are. Until you know, work in a separate checkout.
3. If the user confirms that the changes to those exact paths are unwanted, put the files back.

   ```sh
   git -C web-app restore public
   ```

   This permanently discards uncommitted edits and deletions under `public`. If there is any doubt, use `git -C web-app stash push -m "<reason>" -- public`, which can be undone.

## Never use these to get in sync

`git reset --hard`, `git clean`, `git checkout -- .`, `git restore .`, `git switch --discard-changes`, `git push --force` or `--no-verify`.

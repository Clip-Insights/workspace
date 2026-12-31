# Clip Insights workspace

One folder for everything: the shared engineering workflow, the product and design documents, and the four applications. The applications are ordinary Git repositories cloned inside this one. Each keeps its own history, pull requests, tests and releases, and the workspace records nothing about their versions.

## Get started

Install Git, Make, uv and Python 3.10 or later. The backend also needs a running container engine.

```sh
git clone https://github.com/Clip-Insights/workspace.git clipinsights
cd clipinsights
make setup
```

`make setup` clones all four applications and installs their dependencies and Git hooks. Only run it on reviewed code. To clone fewer, add a profile. To skip the dependencies, add `DEPS=0`.

| Profile | Applications |
| --- | --- |
| `full` (default) | All four |
| `frontend` | Dashboard, public site and extension |
| `backend` | Django API |
| `web-app` | Dashboard |
| `main-site` | Public site |
| `chrome-extension` | Browser extension |

Run `make doctor` to check the required tools. Then open this folder in T3 Code, Claude Code or Codex. Other tools can start at [the factory entry point](engineering-factory/START.md). Keep model choices and credentials local.

## Work on an application

```sh
make pull
git -C web-app switch -c feature/saved-search
```

Read that app's `ENGINEERING.md`, run its `./scripts/verify` and open the pull request in its repository. When it merges, you are done. Nothing in the workspace needs updating.

```sh
git -C web-app switch main
make pull
```

| Command | Result |
| --- | --- |
| `make pull` | Moves the workspace and each app to its newest `main`. Leaves uncommitted changes, unpushed commits and task branches alone. |
| `make status` | Shows how each checkout differs from GitHub. Changes no files or branches. |
| `make verify` | Checks that the generated guides, product and design documents and theme files match across the repositories. |

Keep one writer per checkout. Parallel agents working on the same app need separate checkouts.

## Change the workspace

This repository holds the root documents, the commands and [the engineering factory](engineering-factory/README.md). Its CI compares the shared files with each app's `main`. When a change touches both, merge the app pull requests first.

To test the workspace commands, run `python3 -m unittest discover -s tests`. To test the factory, run `./engineering-factory/scripts/verify`.

## Move from the submodule layout

Workspaces cloned before January 2027 tracked the applications and the factory as submodules. A fresh clone is simplest. To convert an existing folder in place, first push any unfinished work in `engineering-factory/`. Then move that folder aside and pull.

```sh
git switch main
mv engineering-factory ../engineering-factory-old
git pull --ff-only --no-recurse-submodules origin main
cp -R ../engineering-factory-old/.local engineering-factory/ 2>/dev/null || true
make pull
```

The application folders stay where they are, including any unfinished work. Git warns that it is `unable to rmdir` them, which is expected. Do not delete `.git/modules`, because older checkouts still keep their history there.

## Control access

GitHub enforces access on each repository. This repository contains engineering policies and architecture details, so keep credentials, restricted code and confidential documentation out of it.

Before making the backend private, change the `full` profile in `.github/workflows/verify.yml` to `frontend`. Review organization base permissions and existing team grants too, because a base permission of Read already includes members. Changing visibility cannot recall previous copies. Never put a backend credential in public pull request jobs.

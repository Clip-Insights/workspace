# Clip Insights workspace

Clone one workspace to get the shared engineering workflow and a tested combination of app revisions. Each application keeps its own history, pull requests, tests and releases.

## Get started

Install Git, Make and Python 3.10 or later. Choose the smallest profile you need. This example checks out the clients and factory without installing application dependencies.

```sh
git clone https://github.com/Clip-Insights/workspace.git clipinsights
cd clipinsights
make setup PROFILE=frontend DEPS=0
make verify
```

| Profile | Apps checked out alongside the engineering factory |
| --- | --- |
| `full` (default on first use) | All four applications |
| `frontend` | Dashboard, public site and extension |
| `backend` | Django API |
| `web-app` | Dashboard |
| `main-site` | Public site |
| `chrome-extension` | Browser extension |

Only `make setup` saves the profile in this clone. You can override it for a single command with `PROFILE=...`. Changing profiles leaves existing checkouts on disk. Use a fresh clone for a narrower checkout. A recursive clone requests every repository.

Run `make doctor` to check the selected toolchains. Install uv and the versions in each app's toolchain files. Backend setup also needs a running container engine. Run `make setup` again to install the locked factory dependencies and run each selected app's bootstrap script, including its Git hooks. Only run setup on reviewed code.

Open the root in T3 Code, Claude Code or Codex. Other tools can start at [the factory entry point](engineering-factory/START.md). Keep model choices and credentials local.

## Work on an application

Submodules normally start at a detached commit. Create a branch in each app before editing. For example, to start dashboard work at the workspace revision, run

```sh
git -C web-app switch -c feature/saved-search
make status
```

Read that app's `ENGINEERING.md`, run its `./scripts/verify` and submit the branch in that repository. Keep one writer per checkout. Parallel agents working on the same app need separate checkouts. Parent commits never deploy an application.

To refresh a clean workspace, save your work on a branch first. Use `git switch --detach` inside a clean child when you are ready to leave its branch. Then run these commands at the root.

```sh
git pull --ff-only --no-recurse-submodules
make sync
make verify
```

## Update the shared revisions

Every pin is a commit on that repository's `main`.

`make update` keeps a pin that is ahead of `origin/main`. It stops before moving anything if a pin has commits that `origin/main` lacks. Merge that app's pull request first. After a squash or rebase merge, check that the change is on `main`, then name the app, as in `make update ACCEPT="web-app"`.

After an app change merges, start with a clean full checkout.

```sh
git switch -c chore/refresh-workspace
make update PROFILE=full
git diff --cached --submodule
make verify PROFILE=full
```

Review the staged revisions and link the child pull requests in the workspace pull request. Check for unrelated changes or a move to an older revision. Dependabot checks for submodule updates daily and groups them in one pull request. It does not check for diverged history, so review its pins like any other. Nothing merges automatically.

`make verify` checks the selected revisions against the index, their generated guides, shared product and design documents, and theme files. Run the app checks separately. To run the workspace command tests locally, use `python3 -m unittest discover -s tests -v`.

## Control access

GitHub enforces read and write access on each repository. A profile only selects which repositories to download. The parent exposes repository names, URLs and commit IDs. The factory contains engineering policies and architecture details. Keep credentials, restricted code and confidential documentation out of both.

Before making the backend private, review organization base permissions and existing team grants. A base permission of Read already includes members. To restrict membership, inventory affected repositories, grant necessary team access, then have an owner review the organization-wide change to None. Keep the backend limited to approved teams. Changing visibility cannot recall previous copies.

For a private backend, first change the `full` fallback in `.github/workflows/verify.yml` to `frontend`. Turn off Dependabot submodule updates if it cannot read the private pin. Pull requests from forks may not receive the `WORKSPACE_PROFILE` Actions variable, so the variable alone is not enough. Run full checks separately in a trusted checkout with backend access. Never put a backend credential in public pull request jobs. For restricted developers, use the nonrecursive clone and frontend setup above.

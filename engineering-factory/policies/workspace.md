# Clip Insights workspace

The `Clip-Insights/workspace` repository is the outer folder. It holds this engineering factory, the root `PRODUCT.md` and `DESIGN.md`, the agent entry points and the `Makefile`. The four applications are ordinary, separate Git repositories cloned inside it. The workspace ignores their folders and records nothing about their versions.

Run Git inside the repository you change. Run it at the root only for the workspace's own files, including `engineering-factory/`.

| Folder | Stack | Hosting |
| --- | --- | --- |
| `backend/` | Django 6, Python 3.13, uv, CockroachDB | Google Cloud Run, `europe-west1` |
| `web-app/` | React 19, Vite, JavaScript | Vercel, `app.clipinsights.org` |
| `main-site/` | Next.js 16, TypeScript | Vercel, `clipinsights.org` |
| `chrome-extension/` | React 18, Vite, TypeScript, MV3 | Chrome Web Store |

Read each affected repository’s `ENGINEERING.md` before working. If that revision has none, read `policies/shared.md` and `policies/<repo>.md.in` in the factory, resolve the template's links in the app, and say you used the fallback. `engineering-factory/` owns the workflow and policy templates. Run its `./scripts/verify` after changing it.

## Commands

Run these from the root. [Workspace sync](../skills/workspace-sync/SKILL.md) has the Git commands for each situation.

| Command | Result |
| --- | --- |
| `make status` | Compares every checkout with GitHub and changes no files or branches. Run it at the start of a session. |
| `make pull` | Moves the workspace and each app to its newest `main`. Leaves a checkout alone if it has uncommitted changes, unpushed commits or a task branch. |
| `make setup PROFILE=<name>` | Clones the profile's missing repositories. `DEPS=0` skips their dependencies. |
| `make verify` | Checks the product, design and theme copies, and the generated guides. It does not replace each repository's `./scripts/verify`. |

`full` is the default profile and has all four apps. `frontend` has the three clients. `backend`, `web-app`, `main-site` and `chrome-extension` have one app each.

- **Absent repositories.** Skip the checks of an app that is not checked out and name it in the report. If the task needs it, ask for it. Never infer its contents.
- **Access.** GitHub grants access per repository. Never give workspace CI a token or key that can read every repository. Each repository's own CI checks its code.
- **Branches.** Create a task branch in the repository you change before editing.
- **App changes.** Merge the pull request in the app's repository. The workspace needs no change.
- **Shared changes.** A change to a policy template, `PRODUCT.md` or `DESIGN.md` touches the apps and the workspace. Merge the app pull requests first. Workspace CI compares its files with each app's `main`, so other workspace pull requests fail until the workspace one merges too.

Commits and normal pushes of a task branch follow [Default delivery](shared.md#default-delivery). Each pull request and merge still needs the user's authorization. Merging an app's pull request can deploy it. A merge to the backend's `main` starts a deployment, so follow that repository's release approvals first.

## Boundaries

- **Always:** run `./scripts/verify` in each repo you changed, and `make verify` for workspace changes, before calling the work done. Report a check that could not run. Show [before and after evidence](shared.md#before-and-after-evidence) in the handoff and the pull request.
- **Ask first:** any database command whose resolved host is not local, releases and deploys (each repo's `ENGINEERING.md` names the approvers), and changes to canonical URLs or redirects on `main-site`.
- **Never:** run plain `pytest` or `manage.py test`, write through `psql`, skip Git hooks with `--no-verify`, or put secrets or `.env` contents in a commit, brief, capture or reply.

## Changes that span repos

- **Contracts:** the backend owns `contracts/`. Change it there first, keep the older format readable for installed clients, then update each client's contract pin from the reviewed backend commit.
- **Product and design docs:** `PRODUCT.md` and `DESIGN.md` are byte-identical in this root, `web-app/`, `main-site/` and `chrome-extension/`, because Impeccable stops looking at each Git repo root. Changing them needs all three clients. Edit the root copy, copy it to all three, then check from the root. This check skips absent repositories, and no output means no drift in the rest:

  ```sh
  for r in web-app main-site chrome-extension; do
    [ -e "$r/.git" ] || continue
    for f in PRODUCT.md DESIGN.md; do cmp "$f" "$r/$f"; done
  done
  ```

- **Impeccable:** run `impeccable context` and `impeccable doctor` from the root without `--target`, even when the skill says to pass the file or app. The root has the shared documents and the design hook, which also checks edits inside the app repositories. With `--target`, Impeccable treats the app as a separate project and wrongly reports missing `DESIGN.md` paths and a missing hook. Do not run `impeccable hooks off` in an app to clear that report, because it also stops the root hook there. Commands that inspect files, such as `detect`, still take the app's paths. If only the app is cloned, run Impeccable inside it. The same false reports can appear there.
- **Web theme:** `main-site/app/theme.css` and `web-app/src/styles/theme.css` are also identical. Change both together.

## Tools

- **Next.js docs:** read `main-site/node_modules/next/dist/docs/`, which matches the installed version.
- **Database:** If installed, `.claude/bin/db-read "SELECT ..."` runs read-only `psql` as the SELECT-only `clip_reader` user (password in `~/.pgpass`), on the host in `backend/.env`. That tool does not use Django’s environment overrides. Verify its actual target separately and require explicit approval for nonlocal access. Change schema only through Django migrations. Select only the columns you need and avoid printing user emails, password hashes or tokens.
- **Production logs:** `gcloud run services logs read clipinsights --region europe-west1`, with the `clipinsights` gcloud configuration (`CLOUDSDK_ACTIVE_CONFIG_NAME=clipinsights`; set it explicitly when needed). There is no Sentry.
- **Vercel:** both sites are on an account we have no CLI access to. Ask the user for build logs. `main-site` commits show a Vercel status through `gh`; `web-app` commits do not.
- **GitHub:** `gh` for pull requests.
- **Checks:** `./scripts/verify` in each app repo runs the same checks as its CI job (`backend-verify`, `web-app-verify`, `main-site-verify`, `extension-verify`). `--fast` skips the slow groups. The `prek.toml` hooks lint on commit and run `./scripts/verify` on push. A checkout without `scripts/verify` is outdated: start the task branch from `origin/main` or say the check could not run.

## Database safety

`backend/.env` may point at the hosted CockroachDB cluster, with a user that can write to every table. All commands below run from `backend/`.

- Run backend tests only through `./scripts/verify` or `./scripts/test-backend <path> -k <name>`. Both use an isolated container with a throwaway database and need Docker, OrbStack or Podman.
- Never run plain `pytest` or `manage.py test` on the host. If the isolated runner cannot run, report that; do not fall back to them.
- Before any other command that touches the database (`migrate`, `makemigrations`, `shell`, `runserver` and other `manage.py` commands), print the host Django will actually use. Shell variables override `.env`, so reading `.env` or `DATABASE_HOST` is not enough:

  ```sh
  DJANGO_SETTINGS_MODULE=core.settings uv run python -c \
    "from django.conf import settings; print(settings.DATABASES['default']['HOST'])"
  ```

  Continue only if it is `localhost` or `127.0.0.1`, in the same shell and environment as the command. Otherwise stop and ask.

## Delegation

- **Models:** use the developer’s own tool and settings. Follow `START.md` for role assignment and review independence.
- **Briefs stand alone.** A child sees none of this thread and may not see this file. Give it the goal, exact paths, constraints, checks to run and what to return. Tell it to read `<repo>/ENGINEERING.md` first and to run Git inside that repo.
- **One writer per checkout.** Each app is its own checkout, and so is the workspace root. Treat checkouts as shared unless isolation is confirmed. Do not edit one while a child is writing to it, and run `git status` there before and after. Children in different repos can run in parallel. For isolation, create the worktree from the repo you change. A new worktree of the workspace has no app folders.
- **Backend briefs** repeat the "Database safety" rules above.
- **Review:** read the child's diff and run the checks yourself before accepting it.

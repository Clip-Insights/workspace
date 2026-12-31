# Clip Insights workspace

Four application repositories and the engineering factory, each with its own GitHub repository. They are checked out side by side in one of two layouts:

- **Parent.** The `Clip-Insights/workspace` repository pins all five as direct submodules. It also owns the root `PRODUCT.md`, `DESIGN.md`, agent entry points and `Makefile`.
- **Standalone.** You clone the repositories you need into a plain folder. There is no root repository, no pins and no `make` commands.

Run Git inside the repository you change. In the parent, run Git at the root only for root files and pins.

| Folder | Stack | Hosting |
| --- | --- | --- |
| `backend/` | Django 6, Python 3.13, uv, CockroachDB | Google Cloud Run, `europe-west1` |
| `web-app/` | React 19, Vite, JavaScript | Vercel, `app.clipinsights.org` |
| `main-site/` | Next.js 16, TypeScript | Vercel, `clipinsights.org` |
| `chrome-extension/` | React 18, Vite, TypeScript, MV3 | Chrome Web Store |

Read each affected repository’s `ENGINEERING.md` before working. If that revision has none, read `policies/shared.md` and `policies/<repo>.md.in` in the factory, resolve the template's links in the app, and say you used the fallback. `engineering-factory/` owns the workflow and policy templates. Run its `./scripts/verify` after changing it.

## Parent workspace

At the start of a session run `python3 engineering-factory/tools/drift`, which compares every checkout with GitHub and changes no files or branches. [Workspace sync](../skills/workspace-sync/SKILL.md) has the Git commands for each situation.

Run these commands from the root. `make sync` moves submodules to their pins. It is separate from `tools/sync`, which generates the agent guides.

| Command | Result |
| --- | --- |
| `make setup PROFILE=<name>` | Checks out the profile's repositories. `DEPS=0` skips their dependencies. |
| `make sync` | Restores the recorded pins. |
| `make update` | Proposes the selected repositories' `origin/main` commits as new pins. Stops if `origin/main` lacks a pinned commit. After a squash or rebase merge, confirm the change is on `main` and pass `ACCEPT="<repo>"`. |
| `make verify` | Validates the pins, product and design copies, and generated guides. It does not replace each repository's `./scripts/verify`. |

Every profile includes the factory. `full` is the default and has all four apps. `frontend` has the three clients. `backend`, `web-app`, `main-site` and `chrome-extension` have one app each.

- **Absent repositories.** An empty submodule folder means the profile left it out. Skip its checks and name it in the report. If the task needs it, ask for a wider profile. Never infer its contents.
- **Access.** GitHub grants access per repository. Access to the parent does not include its submodules, so choose a profile that matches your access. Never give parent CI a token or key that can read every repository. Each repository's own CI checks its code.
- **Branches.** A submodule normally starts on a detached HEAD. Create a task branch inside it before editing. Before `make sync` or `make update`, confirm that no writer is active and that each submodule's work is committed on a branch.

The initial workspace uses published app branches until their first factory changes land. Keep those branches available until the workspace points at merged commits. For subsequent updates, follow this order.

1. Open, review and merge the pull request in each changed repository first.
2. Create a task branch in the root and run `make update`. Check that each new pin is a commit on that repository's `origin/main`, never an unmerged branch commit.
3. Stage only the intended root files and pins by path. `git add -A` and `git commit -a` also pick up unrelated submodule moves.
4. Run `make verify` and open the root pull request. List the child pull requests in it.

Each push, pull request and merge still needs the user's authorization. Merging a child pull request can deploy it. A merge to the backend's `main` starts a deployment, so follow that repository's release approvals first.

## Boundaries

- **Always:** run `./scripts/verify` in each repo you changed, and `make verify` for parent changes, before calling the work done. Report a check that could not run.
- **Ask first:** any database command whose resolved host is not local, releases and deploys (each repo's `ENGINEERING.md` names the approvers), and changes to canonical URLs or redirects on `main-site`.
- **Never:** run plain `pytest` or `manage.py test`, write through `psql`, skip Git hooks with `--no-verify`, or put secrets or `.env` contents in a commit, brief or reply.

## Changes that span repos

- **Contracts:** the backend owns `contracts/`. Change it there first, keep the older format readable for installed clients, then update each client's contract pin from the reviewed backend commit. Contract pins are separate from the parent's submodule pins.
- **Product and design docs:** `PRODUCT.md` and `DESIGN.md` are byte-identical in this root, `web-app/`, `main-site/` and `chrome-extension/`, because Impeccable stops looking at each Git repo root. Changing them needs all three clients, so use the `frontend` or `full` profile in the parent. Edit the root copy, copy it to all three, then check from the root. This check skips absent repositories, and no output means no drift in the rest:

  ```sh
  for r in web-app main-site chrome-extension; do
    [ -e "$r/.git" ] || continue
    for f in PRODUCT.md DESIGN.md; do cmp "$f" "$r/$f"; done
  done
  ```

- **Impeccable:** in the parent, run `impeccable context` and `impeccable doctor` from the root without `--target`, even when the skill says to pass the file or app. The root has the shared documents and the design hook, which also checks edits inside the app repositories. With `--target`, Impeccable treats the app as a separate project and wrongly reports missing `DESIGN.md` paths and a missing hook. Do not run `impeccable hooks off` in an app to clear that report, because it also stops the root hook there. Commands that inspect files, such as `detect`, still take the app's paths. In a standalone checkout, run Impeccable inside the app. The same false reports can appear there.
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
- **One writer per checkout.** Each submodule is its own checkout, and so is the parent root. Treat checkouts as shared unless isolation is confirmed. Do not edit one while a child is writing to it, and run `git status` there before and after. Children in different repos can run in parallel. For isolation, create the worktree from the repo you change. A new worktree of the parent has empty submodule folders.
- **Backend briefs** repeat the "Database safety" rules above.
- **Review:** read the child's diff and run the checks yourself before accepting it.

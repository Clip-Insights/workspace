# Clip Insights workspace

Four application repositories and a separate engineering-factory repository. This root is not one, so run Git commands inside the repo you change.

| Folder | Stack | Hosting |
| --- | --- | --- |
| `backend/` | Django 6, Python 3.13, uv, CockroachDB | Google Cloud Run, `europe-west1` |
| `web-app/` | React 19, Vite, JavaScript | Vercel, `app.clipinsights.org` |
| `main-site/` | Next.js 16, TypeScript | Vercel, `clipinsights.org` |
| `chrome-extension/` | React 18, Vite, TypeScript, MV3 | Chrome Web Store |

Read each affected repository’s `ENGINEERING.md` before working. The sibling `engineering-factory` repository owns the workflow and policy templates. Run its `./scripts/verify` after changing it.

## Boundaries

- **Always:** run `./scripts/verify` in each repo you changed before calling the work done, and report a check that could not run.
- **Ask first:** any database command whose resolved host is not local, releases and deploys (each repo's `ENGINEERING.md` names the approvers), and changes to canonical URLs or redirects on `main-site`.
- **Never:** run plain `pytest` or `manage.py test`, write through `psql`, skip Git hooks with `--no-verify`, or put secrets or `.env` contents in a commit, brief or reply.

## Changes that span repos

- **Contracts:** the backend owns `contracts/`. Change it there first, keep the older format readable for installed clients, then update each client's pin from the reviewed backend commit.
- **Product and design docs:** `PRODUCT.md` and `DESIGN.md` are byte-identical in this root, `web-app/`, `main-site/` and `chrome-extension/`, because Impeccable stops looking at each Git repo root. Edit the root copy, copy it to all three, then check from the root (no output means no drift):

  ```sh
  for f in PRODUCT.md DESIGN.md; do for r in web-app main-site chrome-extension; do cmp "$f" "$r/$f"; done; done
  ```

- **Web theme:** `main-site/app/theme.css` and `web-app/src/styles/theme.css` are also identical. Change both together.

## Tools

- **Next.js docs:** read `main-site/node_modules/next/dist/docs/`, which matches the installed version.
- **Database:** If installed, `.claude/bin/db-read "SELECT ..."` runs read-only `psql` as the SELECT-only `clip_reader` user (password in `~/.pgpass`), on the host in `backend/.env`. That tool does not use Django’s environment overrides. Verify its actual target separately and require explicit approval for nonlocal access. Change schema only through Django migrations. Select only the columns you need and avoid printing user emails, password hashes or tokens.
- **Production logs:** `gcloud run services logs read clipinsights --region europe-west1`, with the `clipinsights` gcloud configuration (`CLOUDSDK_ACTIVE_CONFIG_NAME=clipinsights`; set it explicitly when needed). There is no Sentry.
- **Vercel:** both sites are on an account we have no CLI access to. Ask the user for build logs. `main-site` commits show a Vercel status through `gh`; `web-app` commits do not.
- **GitHub:** `gh` for pull requests.
- **Checks:** `./scripts/verify` in each app repo runs the same checks as its CI job (`backend-verify`, `web-app-verify`, `main-site-verify`, `extension-verify`). `--fast` skips the slow groups. The `prek.toml` hooks lint on commit and run `./scripts/verify` on push. A checkout without `scripts/verify` is outdated: update it from `origin/main` or say the check could not run.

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
- **One writer per repo.** The workspace root cannot provide Git worktrees. Treat checkouts as shared unless isolation is confirmed. Do not edit a repo while a child is writing to it, and run `git status` there before and after. Children in different repos can run in parallel.
- **Backend briefs** repeat the "Database safety" rules above.
- **Review:** read the child's diff and run the checks yourself before accepting it.

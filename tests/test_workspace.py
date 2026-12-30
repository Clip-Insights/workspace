"""Exercise the workspace commands against disposable local repositories.

Every test drives the checkout's own `.gitmodules`, `Makefile` and `scripts/` through `make`.
The sibling repositories are fakes, and Git may use only the file protocol.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTORY = "engineering-factory"
CLIENTS = ("web-app", "main-site", "chrome-extension")
THEMES = {"web-app": "src/styles/theme.css", "main-site": "app/theme.css"}
DOCS = {"PRODUCT.md": "product\n", "DESIGN.md": "design\n"}

# Like the real tool, checks the named checkouts, or every one next to the factory.
SYNC_STUB = """#!/usr/bin/env python3
import sys
from pathlib import Path
workspace = Path(__file__).resolve().parents[2]
names = sys.argv[1:] or [git.parent.name for git in workspace.glob("*/.git")]
guides = [workspace / name / "ENGINEERING.md" for name in names]
sys.exit(any(guide.exists() and guide.read_text() != "guide\\n" for guide in guides))
"""


def clean_environment(home):
    inherited = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("GIT_", "MAKE")) and key not in ("MFLAGS", "PROFILE", "DEPS", "ACCEPT")
    }
    return inherited | {
        "HOME": str(home),
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "Workspace Test",
        "GIT_AUTHOR_EMAIL": "workspace@example.invalid",
        "GIT_COMMITTER_NAME": "Workspace Test",
        "GIT_COMMITTER_EMAIL": "workspace@example.invalid",
    }


class WorkspaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = cls.temporary_directory(cls.addClassCleanup)
        cls.env = clean_environment(cls.fixture)
        entries = cls.git(
            ROOT, "config", "--file", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$"
        )
        cls.repos = [line.split(maxsplit=1)[1] for line in entries.splitlines()]
        # Each sibling has three commits: the recorded pin, a later one, and the tip of main.
        cls.commits = {repo: cls.create_sibling(repo) for repo in cls.repos}
        cls.create_superproject()

    def setUp(self):
        tmp = self.temporary_directory(self.addCleanup)
        self.remotes = tmp / "remotes"
        self.workspace = tmp / "workspace"
        shutil.copytree(self.fixture / "remotes", self.remotes)
        self.git(tmp, "clone", "--quiet", str(self.remotes / "clipinsights.git"), "workspace")

    @staticmethod
    def temporary_directory(add_cleanup):
        temporary = tempfile.TemporaryDirectory()
        add_cleanup(temporary.cleanup)
        return Path(temporary.name).resolve()

    @classmethod
    def run_command(cls, *command, cwd):
        return subprocess.run(
            command,
            cwd=cwd,
            env=cls.env,
            text=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=60,
        )

    @classmethod
    def git(cls, cwd, *arguments):
        result = cls.run_command("git", *arguments, cwd=cwd)
        if result.returncode:
            raise AssertionError(f"git {arguments} in {cwd}\n{result.stdout}")
        return result.stdout.strip()

    def make(self, *arguments):
        return self.run_command("make", *arguments, cwd=self.workspace)

    def make_ok(self, *arguments):
        result = self.make(*arguments)
        self.assertEqual(result.returncode, 0, f"make {arguments}\n{result.stdout}")
        return result.stdout

    def make_fails(self, *arguments):
        result = self.make(*arguments)
        self.assertNotEqual(result.returncode, 0, f"make {arguments}\n{result.stdout}")

    @classmethod
    def commit(cls, repo, files):
        for name, text in files.items():
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        cls.git(repo, "add", "--all")
        cls.git(repo, "commit", "--quiet", "--message", "change")
        return cls.git(repo, "rev-parse", "HEAD")

    @classmethod
    def publish(cls, source, name):
        bare = cls.fixture / "remotes" / f"{name}.git"
        cls.git(cls.fixture, "clone", "--quiet", "--bare", str(source), str(bare))

    @classmethod
    def create_sibling(cls, name):
        source = cls.fixture / "sources" / name
        cls.git(cls.fixture, "init", "--quiet", "--initial-branch=main", str(source))
        files = {"README.md": f"{name}\n"}
        if name == FACTORY:
            sync = source / "tools/sync"
            sync.parent.mkdir()
            sync.write_text(SYNC_STUB)
            sync.chmod(0o755)
        else:
            files["ENGINEERING.md"] = "guide\n"
        if name in CLIENTS:
            files |= DOCS
        if name in THEMES:
            files[THEMES[name]] = "theme\n"
        commits = [cls.commit(source, files)]
        commits += [cls.commit(source, {"release.txt": text}) for text in ("next\n", "tip\n")]
        cls.publish(source, name)
        return commits

    @classmethod
    def create_superproject(cls):
        source = cls.fixture / "sources/clipinsights"
        cls.git(cls.fixture, "init", "--quiet", "--initial-branch=main", str(source))
        for name in (".gitmodules", ".gitignore", "Makefile"):
            shutil.copy2(ROOT / name, source / name)
        shutil.copytree(
            ROOT / "scripts", source / "scripts", ignore=shutil.ignore_patterns("__pycache__")
        )
        cls.commit(source, DOCS)
        for repo in cls.repos:
            cls.record_pin(source, repo, cls.commits[repo][0])
        cls.publish(source, "clipinsights")

    @classmethod
    def record_pin(cls, superproject, repo, sha):
        cls.git(superproject, "update-index", "--add", "--cacheinfo", f"160000,{sha},{repo}")
        cls.git(superproject, "commit", "--quiet", "--message", f"pin {repo}")

    def remove_remote(self, repo):
        shutil.rmtree(self.remotes / f"{repo}.git")

    def head(self, repo):
        return self.git(self.workspace / repo, "rev-parse", "HEAD")

    def move_off_pin(self, repo):
        checkout = self.workspace / repo
        self.git(checkout, "commit", "--quiet", "--allow-empty", "--message", "ahead")

    def index_pin(self, repo):
        return self.git(self.workspace, "rev-parse", f":{repo}")

    def saved_profile(self):
        return self.run_command(
            "git", "config", "--local", "--get", "workspace.profile", cwd=self.workspace
        ).stdout.strip()

    def assert_absent(self, repo):
        self.assertFalse((self.workspace / repo / ".git").exists(), f"{repo} was checked out")

    def test_setup_defaults_to_every_repository_at_its_recorded_pin(self):
        self.make_ok("setup", "DEPS=0")

        self.assertEqual(self.saved_profile(), "full")
        for repo in self.repos:
            self.assertEqual(self.head(repo), self.commits[repo][0], repo)
        self.make_ok("verify")

    def test_frontend_setup_works_without_backend_access(self):
        self.remove_remote("backend")

        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")

        self.assertEqual(self.saved_profile(), "frontend")
        for repo in (FACTORY, *CLIENTS):
            self.assertEqual(self.head(repo), self.commits[repo][0], repo)
        self.assert_absent("backend")
        self.make_ok("verify")

    def test_full_setup_fails_without_backend_access(self):
        self.remove_remote("backend")

        self.make_fails("setup", "PROFILE=full", "DEPS=0")

    def test_frontend_setup_fails_without_web_app_access(self):
        self.remove_remote("web-app")

        self.make_fails("setup", "PROFILE=frontend", "DEPS=0")

    def test_unknown_profile_is_rejected_and_keeps_the_saved_one(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")

        self.make_fails("setup", "PROFILE=unknown", "DEPS=0")
        self.assertEqual(self.saved_profile(), "frontend")

        self.git(self.workspace, "config", "--local", "workspace.profile", "unknown")
        self.make_fails("sync")

    def test_sync_applies_new_pins_to_the_saved_selection_only(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        for repo in ("web-app", "backend"):
            self.record_pin(self.workspace, repo, self.commits[repo][1])

        self.make_ok("sync")

        self.assertEqual(self.head("web-app"), self.commits["web-app"][1])
        self.assert_absent("backend")
        self.assertEqual(self.saved_profile(), "frontend")

    def test_sync_keeps_uncommitted_work_when_the_pin_moves(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        # The new pin does not touch this file, so a plain checkout would carry the edit along.
        edited = self.workspace / "web-app/README.md"
        edited.write_text("work in progress\n")
        self.record_pin(self.workspace, "web-app", self.commits["web-app"][1])

        self.make_fails("sync")

        self.assertEqual(edited.read_text(), "work in progress\n")
        self.assertEqual(self.head("web-app"), self.commits["web-app"][0])
        self.make_fails("verify")

    def test_sync_keeps_the_active_branch_when_the_pin_moves(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        web_app = self.workspace / "web-app"
        self.git(web_app, "switch", "--quiet", "--create", "feature/active")
        work = self.commit(web_app, {"feature.txt": "feature\n"})
        self.record_pin(self.workspace, "web-app", self.commits["web-app"][1])

        self.make_fails("sync")

        self.assertEqual(self.git(web_app, "branch", "--show-current"), "feature/active")
        self.assertEqual(self.head("web-app"), work)
        self.make_fails("verify")

    def test_verify_rejects_a_checkout_that_is_not_at_its_pin(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        self.move_off_pin("web-app")

        self.make_fails("verify")

    def test_verify_rejects_drift_between_repositories(self):
        self.make_ok("setup", "DEPS=0")
        # Each change is committed and staged as the pin, so only its content can fail the check.
        drift = [(repo, doc) for repo in CLIENTS for doc in DOCS]
        drift += [*THEMES.items(), ("backend", "ENGINEERING.md")]
        for repo, name in [("web-app", "README.md"), *drift]:
            with self.subTest(repo=repo, file=name):
                self.commit(self.workspace / repo, {name: "changed\n"})
                self.git(self.workspace, "add", repo)

                if name == "README.md":
                    self.make_ok("verify")
                else:
                    self.make_fails("verify")

                self.git(self.workspace / repo, "reset", "--quiet", "--hard", self.commits[repo][0])
                self.git(self.workspace, "add", repo)
        self.make_ok("verify")

    def test_status_names_the_profile_and_reports_a_moved_checkout(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")

        before = self.make_ok("status")
        for expected in ("frontend", FACTORY, "web-app", "main-site"):
            self.assertIn(expected, before)

        self.move_off_pin("web-app")
        self.assertNotEqual(self.make("status").stdout, before)

    def test_update_keeps_a_published_branch_pin_ahead_of_main(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        self.record_pin(self.workspace, "web-app", self.commits["web-app"][2])
        self.make_ok("sync")
        self.git(self.remotes / "web-app.git", "update-ref", "refs/heads/main", self.commits["web-app"][0])
        self.make_ok("update")
        self.assertEqual(self.index_pin("web-app"), self.commits["web-app"][2])
        self.assertEqual(self.head("web-app"), self.index_pin("web-app"))

    def publish_later_commit(self, repo):
        """Add a branch ahead of main on the remote, which existing clones have not fetched."""
        remote = self.remotes / f"{repo}.git"
        tree = self.git(remote, "rev-parse", "main^{tree}")
        sha = self.git(remote, "commit-tree", tree, "-p", "main", "-m", "later")
        self.git(remote, "update-ref", "refs/heads/later", sha)
        return sha

    def diverge_main(self, repo):
        """Replace the remote main with a commit that lacks the later two, as a squash merge does."""
        source = self.remotes.parent / f"{repo}-diverged"
        self.git(self.remotes.parent, "clone", "--quiet", str(self.remotes / f"{repo}.git"), str(source))
        self.git(source, "reset", "--quiet", "--hard", self.commits[repo][0])
        squashed = self.commit(source, {"release.txt": "squashed\n"})
        self.git(source, "push", "--quiet", "--force", "origin", "HEAD:main")
        return squashed

    def test_update_refuses_diverged_main_until_accepted(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        self.record_pin(self.workspace, "web-app", self.commits["web-app"][2])
        self.make_ok("sync")
        squashed = self.diverge_main("web-app")

        self.make_fails("update")
        self.assertEqual(self.index_pin("web-app"), self.commits["web-app"][2])
        self.assertEqual(self.head("main-site"), self.commits["main-site"][0])

        self.make_fails("update", "ACCEPT=main-site")
        self.make_fails("update", "ACCEPT=backend")
        self.make_ok("update", "ACCEPT=web-app main-site")
        self.assertEqual(self.index_pin("web-app"), squashed)
        self.assertEqual(self.head("web-app"), squashed)

    def test_update_keeps_a_newer_pin_that_was_never_fetched(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        tip = self.publish_later_commit("web-app")
        self.record_pin(self.workspace, "web-app", tip)

        self.make_ok("update")

        self.assertEqual(self.index_pin("web-app"), tip)
        self.assertEqual(self.head("web-app"), tip)

    def test_sync_keeps_an_ignored_file_that_a_new_directory_would_replace(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        web_app = self.workspace / "web-app"
        target = self.commit(web_app, {".env/example": "tracked\n"})
        self.git(web_app, "push", "--quiet", "origin", "HEAD:refs/heads/env")
        self.git(web_app, "switch", "--quiet", "--detach", self.commits["web-app"][0])
        exclude = Path(self.git(web_app, "rev-parse", "--absolute-git-dir")) / "info/exclude"
        exclude.parent.mkdir(exist_ok=True)
        exclude.write_text(".env\n")
        (web_app / ".env").write_text("secret\n")
        self.record_pin(self.workspace, "web-app", target)
        self.record_pin(self.workspace, FACTORY, self.commits[FACTORY][1])

        self.make_fails("sync")

        self.assertEqual((web_app / ".env").read_text(), "secret\n")
        self.assertEqual(self.head(FACTORY), self.commits[FACTORY][0])

    def test_sync_keeps_a_commit_made_while_it_fetches(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        web_app = self.workspace / "web-app"
        target = self.publish_later_commit("web-app")
        # Reaching the new pin needs a fetch, during which this upload hook commits in the checkout.
        upload = self.remotes.parent / "upload-pack"
        upload.write_text(
            "#!/bin/sh\n"
            f"env -u GIT_DIR git -C '{web_app}' commit --quiet --allow-empty -m late >&2\n"
            'exec git-upload-pack "$@"\n'
        )
        upload.chmod(0o755)
        self.git(web_app, "config", "remote.origin.uploadpack", str(upload))
        self.record_pin(self.workspace, "web-app", target)

        self.make_fails("sync")

        self.assertEqual(self.git(web_app, "log", "-1", "--format=%s"), "late")

    def test_verify_ignores_a_stale_guide_outside_the_profile(self):
        self.make_ok("setup", "DEPS=0")
        self.commit(self.workspace / "backend", {"ENGINEERING.md": "changed\n"})

        self.make_ok("verify", "PROFILE=frontend")
        self.make_fails("verify")

    def test_failed_full_setup_keeps_the_previous_frontend_selection(self):
        self.remove_remote("backend")
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        self.make_fails("setup", "PROFILE=full", "DEPS=0")
        self.assertEqual(self.saved_profile(), "frontend")
        self.make_ok("sync")

    def test_update_stages_the_tip_of_main_for_the_saved_selection(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        before = self.git(self.workspace, "rev-parse", "HEAD")

        self.make_ok("update")

        for repo in (FACTORY, *CLIENTS):
            self.assertEqual(self.index_pin(repo), self.commits[repo][2], repo)
        self.assertEqual(self.index_pin("backend"), self.commits["backend"][0])
        self.assertEqual(self.git(self.workspace, "rev-parse", "HEAD"), before)
        # Staged pins count as recorded, before anyone commits them.
        self.make_ok("sync")
        self.assertEqual(self.head("web-app"), self.commits["web-app"][2])
        self.make_ok("verify")


if __name__ == "__main__":
    unittest.main()

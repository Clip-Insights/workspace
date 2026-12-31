"""Exercise the workspace commands against disposable local repositories.

Every test drives this checkout's own `Makefile`, `.gitignore` and `scripts/` through `make`.
The app repositories are fakes, and Git may use only the file protocol.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIENTS = ("web-app", "main-site", "chrome-extension")
APPS = ("backend", *CLIENTS)
THEMES = {"web-app": "src/styles/theme.css", "main-site": "app/theme.css"}
DOCS = {"PRODUCT.md": "product\n", "DESIGN.md": "design\n"}

# Like the real tool, checks the guides of the named checkouts.
SYNC_STUB = """#!/usr/bin/env python3
import sys
from pathlib import Path
workspace = Path(__file__).resolve().parents[2]
sys.exit(any((workspace / name / "ENGINEERING.md").read_text() != "guide\\n" for name in sys.argv[1:]))
"""


def clean_environment(home):
    inherited = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("GIT_", "MAKE")) and key not in ("MFLAGS", "PROFILE", "DEPS")
    }
    return inherited | {
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(home),
        "GIT_ALLOW_PROTOCOL": "file",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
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
        for name in APPS:
            files = {"README.md": f"{name}\n", "ENGINEERING.md": "guide\n", ".gitignore": ".env\n"}
            if name in CLIENTS:
                files |= DOCS
            if name in THEMES:
                files[THEMES[name]] = "theme\n"
            cls.publish(name, files)
        files = {name: (ROOT / name).read_text() for name in (".gitignore", "Makefile", "scripts/workspace")}
        cls.publish("workspace", files | DOCS | {"engineering-factory/tools/sync": SYNC_STUB})

    def setUp(self):
        tmp = self.temporary_directory(self.addCleanup)
        self.remotes = tmp / "remotes"
        self.workspace = tmp / "clipinsights"
        self.web_app = self.workspace / "web-app"
        shutil.copytree(self.fixture / "remotes", self.remotes)
        self.git(tmp, "clone", "--quiet", str(self.remotes / "workspace.git"), "clipinsights")

    @staticmethod
    def temporary_directory(add_cleanup):
        temporary = tempfile.TemporaryDirectory()
        add_cleanup(temporary.cleanup)
        return Path(temporary.name).resolve()

    @classmethod
    def run_command(cls, *command, cwd):
        return subprocess.run(command, cwd=cwd, env=cls.env, text=True, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)

    @classmethod
    def git(cls, cwd, *arguments):
        result = cls.run_command("git", *arguments, cwd=cwd)
        if result.returncode:
            raise AssertionError(f"git {arguments} in {cwd}\n{result.stdout}")
        return result.stdout.strip()

    def make_ok(self, *arguments):
        result = self.run_command("make", *arguments, cwd=self.workspace)
        self.assertEqual(result.returncode, 0, f"make {arguments}\n{result.stdout}")
        return result.stdout

    def make_fails(self, *arguments):
        result = self.run_command("make", *arguments, cwd=self.workspace)
        self.assertNotEqual(result.returncode, 0, f"make {arguments}\n{result.stdout}")
        return result.stdout

    @classmethod
    def commit(cls, repo, files):
        for name, text in files.items():
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            if text.startswith("#!"):
                path.chmod(0o755)
            cls.git(repo, "add", "--force", name)
        cls.git(repo, "commit", "--quiet", "--message", "change")
        return cls.git(repo, "rev-parse", "HEAD")

    @classmethod
    def publish(cls, name, files):
        source = cls.fixture / "sources" / name
        cls.git(cls.fixture, "init", "--quiet", "--initial-branch=main", str(source))
        cls.commit(source, files)
        cls.git(cls.fixture, "clone", "--quiet", "--bare", str(source), str(cls.fixture / "remotes" / f"{name}.git"))

    def advance(self, name, files=None):
        """Merge something into main on GitHub, unseen by the workspace."""
        with tempfile.TemporaryDirectory() as tmp:
            self.git(Path(tmp), "clone", "--quiet", str(self.remotes / f"{name}.git"), "other")
            sha = self.commit(Path(tmp) / "other", files or {"later.txt": "later\n"})
            self.git(Path(tmp) / "other", "push", "--quiet", "origin", "HEAD:main")
        return sha

    def head(self, repo):
        return self.git(repo, "rev-parse", "HEAD")

    def branch(self, repo):
        return self.git(repo, "branch", "--show-current")

    def snapshot(self, repo):
        return self.head(repo), self.branch(repo), self.git(repo, "status", "--porcelain")

    def line(self, output, name):
        return output.split(f"\n{name} ", 1)[1] if f"\n{name} " in output else output.split(f"{name} ", 1)[1]

    # setup

    def test_setup_clones_every_app_on_main_and_leaves_the_workspace_clean(self):
        self.make_ok("setup", "DEPS=0")

        for name in APPS:
            self.assertEqual(self.branch(self.workspace / name), "main", name)
        self.assertEqual(self.git(self.workspace, "status", "--porcelain"), "")
        self.make_ok("verify")

    def test_a_smaller_profile_needs_no_access_to_the_other_apps(self):
        shutil.rmtree(self.remotes / "backend.git")

        self.make_fails("setup", "DEPS=0")
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")

        self.assertFalse((self.workspace / "backend/.git").exists())
        self.assertIn("skipped: backend", self.make_ok("verify"))

    def test_an_unknown_profile_is_rejected(self):
        self.make_fails("setup", "PROFILE=unknown", "DEPS=0")

    def test_setup_leaves_an_existing_checkout_as_it_is(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        (self.web_app / "README.md").write_text("work in progress\n")
        self.git(self.web_app, "switch", "--quiet", "--create", "feature")
        before = self.snapshot(self.web_app)
        self.advance("web-app")

        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")

        self.assertEqual(self.snapshot(self.web_app), before)

    # pull

    def test_pull_brings_the_workspace_and_every_clean_app_up_to_date(self):
        self.make_ok("setup", "DEPS=0")
        expected = {name: self.advance(name) for name in APPS}
        root = self.advance("workspace", {"README.md": "newer\n"})

        self.make_ok("pull")

        self.assertEqual(self.head(self.workspace), root)
        for name in APPS:
            self.assertEqual(self.head(self.workspace / name), expected[name], name)
        self.assertIn("up to date", self.make_ok("pull"))

    def test_pull_puts_a_detached_checkout_back_on_main(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        self.git(self.web_app, "switch", "--quiet", "--detach")
        tip = self.advance("web-app")

        self.make_ok("pull")

        self.assertEqual((self.branch(self.web_app), self.head(self.web_app)), ("main", tip))
        self.assertEqual(self.git(self.web_app, "rev-parse", "--abbrev-ref", "main@{upstream}"), "origin/main")

    def test_pull_adopts_a_checkout_that_was_a_submodule(self):
        self.git(self.workspace, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", "--force",
                 str(self.remotes / "web-app.git"), "web-app")
        self.git(self.workspace, "rm", "--quiet", "--cached", "web-app")
        self.git(self.workspace, "rm", "--quiet", "--force", ".gitmodules")
        self.assertTrue((self.web_app / ".git").is_file())
        self.git(self.web_app, "switch", "--quiet", "--detach")
        self.git(self.web_app, "branch", "--quiet", "--delete", "--force", "main")
        tip = self.advance("web-app")

        self.make_ok("pull")

        self.assertEqual((self.branch(self.web_app), self.head(self.web_app)), ("main", tip))

    def test_pull_leaves_every_kind_of_unfinished_work_alone(self):
        def edit():
            (self.web_app / "README.md").write_text("work in progress\n")

        def delete():
            (self.web_app / "README.md").unlink()

        def untracked():
            (self.web_app / "new.txt").write_text("work in progress\n")

        def task_branch():
            self.git(self.web_app, "switch", "--quiet", "--create", "feature")

        def commit_on_main():
            self.commit(self.web_app, {"work.txt": "work\n"})

        def detached_commit():
            self.git(self.web_app, "switch", "--quiet", "--detach")
            self.commit(self.web_app, {"work.txt": "work\n"})

        def bisect():
            self.git(self.web_app, "bisect", "start")
            self.git(self.web_app, "switch", "--quiet", "--detach")

        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        self.advance("web-app")
        pristine = self.workspace.parent / "pristine"
        shutil.copytree(self.web_app, pristine)
        for work in (edit, delete, untracked, task_branch, commit_on_main, detached_commit, bisect):
            with self.subTest(work.__name__):
                shutil.rmtree(self.web_app)
                shutil.copytree(pristine, self.web_app)
                work()
                before = self.snapshot(self.web_app)

                self.assertIn("left alone", self.line(self.make_ok("pull"), "web-app"))

                self.assertEqual(self.snapshot(self.web_app), before)

    def test_pull_keeps_unpushed_commits_on_a_main_that_is_not_checked_out(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        published = self.head(self.web_app)
        work = self.commit(self.web_app, {"work.txt": "work\n"})
        self.git(self.web_app, "switch", "--quiet", "--detach", published)
        self.advance("web-app")

        self.make_fails("pull")

        self.assertEqual(self.git(self.web_app, "rev-parse", "main"), work)
        self.assertEqual(self.head(self.web_app), published)

    def test_pull_keeps_an_ignored_file_that_main_now_tracks(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        self.advance("web-app", {".env": "tracked\n"})
        for detach in (False, True):
            with self.subTest(detached=detach):
                if detach:
                    self.git(self.web_app, "switch", "--quiet", "--detach")
                (self.web_app / ".env").write_text("secret\n")

                self.make_fails("pull")

                self.assertEqual((self.web_app / ".env").read_text(), "secret\n")

    def test_one_failure_is_reported_and_does_not_stop_the_others(self):
        self.make_ok("setup", "PROFILE=frontend", "DEPS=0")
        shutil.rmtree(self.remotes / "web-app.git")
        tip = self.advance("main-site")

        self.assertIn("FAILED", self.line(self.make_fails("pull"), "web-app"))

        self.assertEqual(self.head(self.workspace / "main-site"), tip)

    def test_a_damaged_app_never_redirects_a_command_to_the_workspace(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        (self.web_app / ".git/HEAD").unlink()
        self.git(self.workspace, "switch", "--quiet", "--detach")
        self.git(self.workspace, "switch", "--quiet", "--create", "mine")
        before = self.snapshot(self.workspace)

        self.make_fails("pull")

        self.assertEqual(self.snapshot(self.workspace), before)

    # status

    def test_status_says_what_to_do_and_changes_nothing(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        self.assertNotIn("->", self.make_ok("status"))

        self.advance("web-app")
        self.assertIn("-> make pull", self.make_ok("status"))

        (self.web_app / "README.md").unlink()
        before = self.snapshot(self.web_app)
        output = self.line(self.make_ok("status"), "web-app")
        for expected in ("1 uncommitted", "1 behind main", "Never discard", "git -C web-app switch -c"):
            self.assertIn(expected, output)
        self.assertNotIn("make pull", output)
        self.assertEqual(self.snapshot(self.web_app), before)

    def test_status_never_reports_an_unreachable_app_as_current(self):
        self.make_ok("setup", "PROFILE=web-app", "DEPS=0")
        shutil.rmtree(self.remotes / "web-app.git")

        self.assertNotIn("in sync", self.line(self.make_fails("status"), "web-app"))

    # verify

    def test_verify_rejects_drift_between_repositories(self):
        self.make_ok("setup", "DEPS=0")
        drift = [(name, doc) for name in CLIENTS for doc in DOCS] + [*THEMES.items(), ("backend", "ENGINEERING.md")]
        for name, path in drift:
            with self.subTest(repo=name, file=path):
                file = self.workspace / name / path
                original = file.read_text()
                file.write_text("changed\n")
                self.make_fails("verify")
                file.write_text(original)
        self.make_ok("verify")

    def test_verify_needs_at_least_one_app(self):
        self.make_fails("verify")


if __name__ == "__main__":
    unittest.main()

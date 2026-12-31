import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.validate import ROOT

ENV = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")} | {
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid"}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], env=ENV, check=True, capture_output=True, text=True).stdout.strip()


class DriftTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name).resolve()
        self.remotes, self.workspace = base / "remotes", base / "workspace"
        self.app = self.workspace / "web-app"
        for name, checkout in (("workspace", self.workspace), ("web-app", self.app)):
            git(base, "init", "-q", "--bare", "-b", "main", str(self.remotes / name))
            git(base, "clone", "-q", str(self.remotes / name), str(checkout))
            self.commit(checkout, "logo.svg")
            git(checkout, "push", "-q", "origin", "HEAD:main")
        self.pin()
        git(self.workspace, "push", "-q", "origin", "HEAD:main")
        git(self.app, "switch", "-q", "--detach")
        factory = self.workspace / "engineering-factory"
        (factory / "tools").mkdir(parents=True)
        (factory / "policies").mkdir()
        shutil.copy(ROOT / "policies/web-app.md.in", factory / "policies")
        self.tool = shutil.copy(ROOT / "tools/drift", factory / "tools")
        (self.workspace / ".git/info/exclude").write_text("engineering-factory\n")

    def commit(self, repo, name):
        (repo / name).write_text(name)
        git(repo, "add", name)
        git(repo, "commit", "-q", "-m", name)

    def pin(self):
        sha = git(self.app, "rev-parse", "HEAD")
        git(self.workspace, "update-index", "--add", "--cacheinfo", f"160000,{sha},web-app")
        git(self.workspace, "commit", "-q", "-m", "pin")

    def advance_remote(self, name):
        other = self.remotes.parent / f"other-{name}"
        git(self.remotes, "clone", "-q", str(self.remotes / name), str(other))
        self.commit(other, "later.txt")
        git(other, "push", "-q", "origin", "HEAD:main")

    def drift(self, code=0):
        before = [(git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")) for repo in (self.workspace, self.app)]
        result = subprocess.run([sys.executable, self.tool], env=ENV, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        after = [(git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")) for repo in (self.workspace, self.app)]
        self.assertEqual(before, after)
        root, app = result.stdout.split("web-app  ", 1)
        return root, app

    def test_matching_checkouts_need_no_action(self):
        for part in self.drift():
            self.assertIn("in sync", part)
            self.assertNotIn("->", part)

    def test_a_newer_remote_workspace_is_pulled_before_submodules_move(self):
        self.advance_remote("workspace")
        self.assertIn("git pull --ff-only --no-recurse-submodules origin main, then make sync", self.drift()[0])

    def test_deleted_files_are_kept_for_their_owner(self):
        (self.app / "logo.svg").unlink()
        app = self.drift()[1]
        self.assertIn("Never discard", app)
        self.assertIn("git -C web-app switch -c", app)
        self.assertNotIn("restore", app)
        self.assertNotIn("in sync\n", app.splitlines()[0] + "\n")

    def test_unmerged_commits_are_not_in_sync(self):
        git(self.app, "switch", "-q", "-c", "feature")
        self.commit(self.app, "feature.txt")
        self.assertNotIn("in sync", self.drift()[1])
        self.advance_remote("web-app")
        self.assertIn("git -C web-app merge origin/main", self.drift()[1])

    def test_detached_commits_are_moved_to_a_branch(self):
        self.commit(self.app, "loose.txt")
        app = self.drift()[1]
        self.assertIn("switch -c", app)
        self.assertNotIn("make sync", app)

    def test_checkout_behind_a_new_pin_is_synced(self):
        old = git(self.app, "rev-parse", "HEAD")
        self.commit(self.app, "released.txt")
        git(self.app, "push", "-q", "origin", "HEAD:main")
        self.pin()
        git(self.app, "switch", "-q", "--detach", old)
        self.assertIn("-> make sync", self.drift()[1])
        git(self.app, "switch", "-q", "-c", "finished")
        self.assertIn("switch --detach, then make sync", self.drift()[1])

    def test_an_old_pin_is_reported(self):
        self.advance_remote("web-app")
        self.assertIn("Pin is older than main", self.drift()[1])

    def test_an_unreachable_remote_is_never_reported_as_current(self):
        shutil.rmtree(self.remotes / "web-app")
        app = self.drift(code=1)[1]
        self.assertIn("Not checked", app)
        self.assertNotIn("in sync", app)


if __name__ == "__main__":
    unittest.main()

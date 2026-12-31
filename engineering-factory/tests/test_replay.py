import contextlib
import importlib.util
from importlib.machinery import SourceFileLoader
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.dont_write_bytecode = True
FACTORY = Path(__file__).resolve().parent.parent
loader = SourceFileLoader("replay", str(FACTORY / "tools" / "replay"))
replay = importlib.util.module_from_spec(importlib.util.spec_from_loader("replay", loader))
loader.exec_module(replay)

BUGGY = b"export const name = 'typed';\n"
FIXED = b"export const name = 'saved';\n"
# Stands in for Node and Vitest: the withheld test passes when the app code says 'saved'.
FAKE_NODE = f"""#!{sys.executable}
import json, pathlib, sys
if sys.argv[1:] == ["--version"]:
    print("v22.24.0"); sys.exit()
app = pathlib.Path.cwd()
option = lambda name: next(a.split("=", 1)[1] for a in sys.argv if a.startswith(name + "="))
saved = "saved" in (app / "src/name.js").read_text()
def suite(name, title, ok):
    return {{"name": str(app / name), "status": "passed" if ok else "failed", "message": "", "assertionResults": [
        {{"title": title, "fullName": title, "status": "passed" if ok else "failed", "failureMessages": [] if ok else ["wrong name"]}}]}}
strict = "strict" in (app / "src/name.test.js").read_text()
pathlib.Path(option("--outputFile")).write_text(json.dumps({{"testResults": [
    suite("src/replay-heldout/heldout.test.jsx", "shows the saved name", saved),
    suite("src/name.test.js", "existing", strict)]}}))
"""


class SuiteTest(unittest.TestCase):
    def test_every_task_is_complete_and_keeps_its_answer_out_of_the_prompt(self):
        suite = replay.load_suite()
        self.assertEqual(suite["worker"], "implementer")
        for slug in suite["tasks"]:
            with self.subTest(slug):
                task = replay.load_task(slug)
                raw = replay.read_json(replay.SUITE / "tasks" / f"{slug}.yaml")
                heldout = b"".join(task["heldout"].values()).decode()
                self.assertRegex(task["fixRef"], "^[0-9a-f]{40}$")
                self.assertNotEqual(task["fixRef"], task["base"])
                self.assertNotIn("fixRef", raw)
                self.assertNotIn(raw["successCriteria"], task["prompt"])
                self.assertNotRegex(task["prompt"], "[0-9a-f]{7,40}")
                self.assertTrue(task["regression"])
                for title in task["mustFailBefore"]:
                    self.assertIn(f"it('{title}'", heldout)
                    self.assertNotIn(title, json.dumps(raw, ensure_ascii=False))

    def test_a_task_file_missing_from_the_suite_is_an_error(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            (root / "tasks").mkdir()
            (root / "tasks" / "forgotten.yaml").write_text("{}")
            (root / "suite.yaml").write_text('{"tasks": []}')
            with self.assertRaisesRegex(replay.ReplayError, "forgotten"):
                replay.load_suite(root)
            (root / "suite.yaml").write_text('{"tasks": [], "tasks": []}')
            with self.assertRaisesRegex(replay.ReplayError, "duplicate key"):
                replay.load_suite(root)


class ReplayTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / "web-app"
        lock = {"packages": {"": {}, "node_modules/vitest": {"version": "3.0.0"},
                             "node_modules/other-os": {"version": "1.0.0", "optional": True}}}
        self.git("init", "-q", "-b", "main", str(self.repo), cwd=self.root)
        base = self.commit({"src/name.js": BUGGY, "src/name.test.js": b"strict", ".nvmrc": b"22.24.0\n",
                            "package-lock.json": json.dumps(lock).encode()})
        fix = self.commit({"src/name.js": FIXED})
        self.task = {"slug": "rename", "prompt": "Show the saved name.", "base": base, "fixRef": fix,
                     "mustFailBefore": ["shows the saved name"], "regression": ["src/name.test.js"],
                     "heldout": {"src/replay-heldout/heldout.test.jsx": b"withheld"}}
        self.deps = self.root / "deps" / "node_modules"
        (self.deps / "vitest").mkdir(parents=True)
        (self.deps / ".package-lock.json").write_text(json.dumps(lock))
        self.node = self.root / "node"
        self.node.write_text(FAKE_NODE)
        self.node.chmod(0o755)
        self.results = self.root / ".replay" / "results.jsonl"

    def git(self, *args, cwd=None):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root), "GIT_CONFIG_NOSYSTEM": "1"}
        identity = ["-c", "user.name=test", "-c", "user.email=test@localhost"]
        return subprocess.run(["git", *identity, *args], cwd=cwd or self.repo, env=env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, files):
        replay.write_tree(self.repo, files)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change with the solution")
        return self.git("rev-parse", "HEAD")

    def export(self, name="trial"):
        return replay.export(self.task, self.repo, self.root / name) / "workspace"

    def grade(self, workspace, approve=None, config=None, trial="1"):
        args = SimpleNamespace(workspace=workspace, approve=approve, config=config, trial=trial, seconds=60.0,
                               cost_usd=None, results=self.results, node=str(self.node), deps=self.deps, no_sandbox=True)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = replay.grade(args, self.task, self.repo, ["one", "two"])
        return code, out.getvalue()

    def digest(self, workspace):
        base, _ = replay.read_commit(self.repo, self.task["base"])
        return replay.digest_of(self.task, replay.changes_between(base, replay.read_workspace(workspace))[0])

    def test_export_holds_only_the_starting_code_and_the_prompt(self):
        (self.repo / ".env").write_text("SECRET=1")
        workspace = self.export()
        self.assertEqual(sorted(path.name for path in workspace.parent.iterdir()), ["PROMPT.md", "workspace"])
        self.assertEqual((workspace.parent / "PROMPT.md").read_text(), "Show the saved name.\n")
        self.assertEqual((workspace / "src/name.js").read_bytes(), BUGGY)
        self.assertFalse((workspace / ".env").exists())
        self.assertEqual(self.git("rev-list", "--all", "--count", cwd=workspace), "1")
        self.assertEqual(self.git("remote", cwd=workspace), "")
        self.assertEqual(self.git("status", "--porcelain", cwd=workspace), "")
        self.assertNotIn("solution", self.git("log", "--format=%B", cwd=workspace))
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("cat-file", "-e", self.task["fixRef"], cwd=workspace)

    def test_export_refuses_existing_folders_and_folders_near_the_answers(self):
        for destination in (self.root, self.repo / "trial", FACTORY / "trial"):
            with self.subTest(destination), self.assertRaises(replay.ReplayError):
                replay.export(self.task, self.repo, destination)

    def test_nothing_runs_until_the_exact_patch_is_approved(self):
        workspace = self.export()
        (workspace / "src/name.js").write_bytes(FIXED)
        code, out = self.grade(workspace)
        self.assertEqual(code, replay.NEEDS_APPROVAL)
        self.assertIn("+export const name = 'saved';", out)
        approved = self.digest(workspace)
        self.assertIn(approved, out)
        (workspace / "src/extra.js").write_text("sneaky()")
        code, out = self.grade(workspace, approve=approved, config="one")
        self.assertEqual(code, replay.NEEDS_APPROVAL)
        self.assertIn("does not match", out)
        self.assertFalse(self.results.exists())

    def test_the_real_fix_passes_and_the_untouched_code_fails(self):
        self.assertEqual(replay.prove(self.task, self.repo, str(self.node), self.deps, False), (1, 2))
        workspace = self.export()
        code, out = self.grade(workspace, approve=self.digest(workspace))
        self.assertEqual(code, replay.FAILED)
        self.assertIn("FAILED shows the saved name", out)
        (workspace / "src/name.js").write_bytes(FIXED)
        self.assertEqual(self.grade(workspace, approve=self.digest(workspace))[0], replay.PASSED)

    def test_prove_rejects_a_check_that_already_passes(self):
        self.task["base"] = self.task["fixRef"]
        with self.assertRaisesRegex(replay.ReplayError, "starting code fails"):
            replay.prove(self.task, self.repo, str(self.node), self.deps, False)

    def test_a_patch_cannot_change_tests_or_settings(self):
        workspace = self.export()
        (workspace / "src/name.js").write_bytes(FIXED)
        (workspace / "src/name.test.js").write_text("weakened")
        (workspace / "vitest.config.js").write_text("anything")
        _, out = self.grade(workspace)
        self.assertIn("not graded:\n  src/name.test.js\n  vitest.config.js", out)
        self.assertEqual(self.grade(workspace, approve=self.digest(workspace))[0], replay.PASSED)

    def test_links_in_application_code_are_refused(self):
        workspace = self.export()
        (workspace / "src/link").symlink_to(self.root)
        with self.assertRaisesRegex(replay.ReplayError, "src/link"):
            replay.read_workspace(workspace)

    def test_review_shows_deletions_and_escapes_hidden_characters(self):
        text = replay.review_text({"src/a.js": b"old"}, {"src/a.js": None, "src/b.js": "x\x1b[2K\u202ey".encode()})
        self.assertIn("-old", text)
        self.assertIn("+x\\x1b[2K\\u202ey", text)

    def test_wrong_packages_and_wrong_node_are_setup_errors(self):
        workspace = self.export()
        installed = {"packages": {"node_modules/vitest": {"version": "9.9.9"}}}
        (self.deps / ".package-lock.json").write_text(json.dumps(installed))
        with self.assertRaisesRegex(replay.ReplayError, "vitest 3.0.0 .found 9.9.9"):
            self.grade(workspace, approve=self.digest(workspace))
        with self.assertRaisesRegex(replay.ReplayError, "pins Node 20.0.0, found v22.24.0"):
            replay.check_node(str(self.node), "20.0.0")

    def test_tests_that_did_not_run_count_as_failures(self):
        report = {"testResults": [{"name": "/app/a.test.js", "status": "failed", "message": "import failed", "assertionResults": []}]}
        self.assertEqual(replay.read_report(report, Path("/app"), ["a.test.js", "b.test.js"], ["title"]),
                         {"a.test.js": "import failed", "b.test.js": "did not run", "title": "did not run"})

    def test_compare_uses_the_latest_grade_and_ignores_older_checks(self):
        workspace = self.export()
        self.grade(workspace, approve=self.digest(workspace), config="one")
        (workspace / "src/name.js").write_bytes(FIXED)
        approved = self.digest(workspace)
        self.grade(workspace, approve=approved, config="one")
        self.grade(workspace, approve=approved, config="two")
        (workspace / "src/name.js").write_bytes(BUGGY)
        self.grade(workspace, approve=self.digest(workspace), config="two", trial="2")
        rows = [line.split() for line in replay.compare(self.results, [self.task], ["one", "two"]).splitlines()]
        self.assertEqual([row[:3] for row in rows[1:]], [["one", "1/1", "1/1"], ["two", "1/2", "1/2"]])
        self.assertIn(".replay/", (FACTORY / ".gitignore").read_text().splitlines())
        self.task["mustFailBefore"] = ["a stricter check"]
        self.assertIn("Ignored 4", replay.compare(self.results, [self.task], ["one", "two"]))


@unittest.skipUnless(sys.platform == "darwin", "the built-in sandbox is macOS only")
class SandboxTest(unittest.TestCase):
    def test_home_network_and_outside_writes_are_blocked(self):
        with tempfile.TemporaryDirectory() as stage, tempfile.TemporaryDirectory() as outside:
            stage, outside = Path(stage).resolve(), Path(outside).resolve()

            def run(*command):
                return subprocess.run([*replay.sandbox_command(stage, []), *command], capture_output=True).returncode
            self.assertEqual(run("/usr/bin/touch", str(stage / "ok")), 0)
            self.assertNotEqual(run("/usr/bin/touch", str(outside / "no")), 0)
            self.assertNotEqual(run("/bin/ls", str(Path.home())), 0)
            with socket.create_server(("127.0.0.1", 0)) as server:
                connect = ["/usr/bin/nc", "-z", "-w", "1", "127.0.0.1", str(server.getsockname()[1])]
                self.assertEqual(subprocess.run(connect, capture_output=True).returncode, 0)
                self.assertNotEqual(run(*connect), 0)


if __name__ == "__main__":
    unittest.main()

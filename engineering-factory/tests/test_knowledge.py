import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from tools.validate import ROOT, read

FACTORY = read(ROOT / "factory.yaml", "factory")
STAGES = FACTORY["blueprint"]["stages"]
WORKERS = {path.parent.name: read(path, "worker")["workerRole"] for path in ROOT.glob("workers/*/worker.md")}
TEXT = "A sentence that is long enough to count."


def lesson(scope, state="active", tasks=(), paths=(), **changes):
    return {"scope": [scope], "triggers": {"tasks": list(tasks), "paths": list(paths)},
            "symptom": TEXT, "failed_approach": TEXT, "remedy": TEXT, "verification": TEXT,
            "evidence": [{"repo": "web-app", "commit": "a" * 40, "path": "kept.txt"}],
            "owner": "anaswaleedtahir", "lifecycle": {"state": state}, **changes}


LESSONS = {
    "shared-always": lesson("shared"),
    "web-always": lesson("web-app"),
    "web-storage": lesson("web-app", paths=["src/core/storage"]),
    "web-shipping": lesson("web-app", tasks=["shipping"]),
    "backend-always": lesson("backend"),
    "web-proposed": lesson("web-app", "proposed", evidence=[]),
    "web-retired": lesson("web-app", lifecycle={"state": "retired", "reason": TEXT}),
}


class KnowledgeTests(unittest.TestCase):
    """Drive a copy of the factory that has no adjacent checkouts."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.factory = Path(folder.name).resolve() / "engineering-factory"
        shutil.copytree(ROOT, cls.factory, ignore=shutil.ignore_patterns(".*", "__pycache__"))
        shutil.copytree(ROOT.parent / ".github", cls.factory.parent / ".github")

    def setUp(self):
        self.write(LESSONS)

    def write(self, lessons):
        (self.factory / "knowledge/lessons.yaml").write_text(yaml.safe_dump(lessons, sort_keys=False))

    def run_tool(self, tool, *args, code=0, env=None):
        result = subprocess.run([sys.executable, self.factory / "tools" / tool, *args],
                                capture_output=True, text=True, cwd=self.factory.parent, env=env)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def ids(self, output):
        return [line[4:] for line in output.splitlines() if line.startswith("### ") and line[4:] in LESSONS]

    def shown(self, *args):
        return self.ids(self.run_tool("knowledge.py", *args))

    def test_only_active_lessons_in_scope(self):
        self.assertEqual(self.shown("web-app"), ["shared-always", "web-always", "web-storage", "web-shipping"])
        self.assertEqual(self.shown("backend"), ["shared-always", "backend-always"])
        self.assertEqual(self.shown(), ["shared-always"])
        self.assertEqual(self.shown("--proposed"), ["web-proposed"])

    def test_task_and_path_filters(self):
        always = ["shared-always", "web-always"]
        self.assertEqual(self.shown("web-app", "--task", "shipping"), always + ["web-storage", "web-shipping"])
        for path in ("src/core/storage", "src/core/storage/db/new.js", "src/core", ".", "web-app/src/core/storage/"):
            with self.subTest(path):
                self.assertEqual(self.shown("web-app", "--task", "bug-fix", "--path", path), always + ["web-storage"])
        for path in ("src/core/storage-old/a.js", "src/pages"):
            with self.subTest(path):
                output = self.run_tool("knowledge.py", "web-app", "--task", "bug-fix", "--path", path)
                self.assertEqual(self.ids(output), always)
                self.assertIn("ruled out by the task or paths: web-storage, web-shipping", output)
        self.assertEqual(self.shown("--path", "backend/src/core/storage"), ["shared-always", "backend-always"])
        self.assertEqual(self.shown("backend", "web-app", "--task", "bug-fix", "--path", "backend/src/core/storage"),
                         always + ["backend-always"])

    def test_refuses_paths_it_cannot_place(self):
        for path in ("/tmp/web-app/src", "../web-app/src", "backend/core"):
            with self.subTest(path):
                self.run_tool("knowledge.py", "web-app", "--path", path, code=1)
                self.run_tool("brief", "feature", "web-app", "--path", path, code=2)

    def test_every_stage_and_worker_gets_the_same_lessons(self):
        expected = self.run_tool("knowledge.py", "web-app", "--task", "refactoring", "--path", "src/core")
        self.assertEqual(self.ids(expected), ["shared-always", "web-always", "web-storage"])
        briefed = set()
        for stage, entry in STAGES.items():
            for worker in [None] + [name for name, role in WORKERS.items() if role == WORKERS[entry["worker"]]]:
                with self.subTest(stage=stage, worker=worker):
                    output = self.run_tool("brief", "refactoring", "web-app", "--stage", stage, "--path", "src/core",
                                           *(["--worker", worker] if worker else []))
                    self.assertIn(f"Stage {stage} · {worker or entry['worker']} · refactoring", output)
                    self.assertIn(expected.strip(), output)
                    self.assertNotIn("### web-proposed", output)
                    self.assertNotIn("### web-retired", output)
                    briefed.add(worker or entry["worker"])
        self.assertEqual(briefed, set(WORKERS))
        self.run_tool("brief", "refactoring", "web-app", "--stage", "audit", "--worker", "implementer", code=2)

    def test_direct_roles_are_told_where_to_find_lessons(self):
        for name in WORKERS:
            text = (ROOT / "workers" / name / "worker.md").read_text(encoding="utf-8")
            self.assertRegex(text, "shared lessons.*START.md", name)

    def test_standalone_check_reports_what_it_could_not_check(self):
        self.assertIn("7 lessons passed. 6 citations could not be checked", self.run_tool("knowledge.py", "--check"))

    def test_rejects_invalid_lessons(self):
        solution = json.loads(next(ROOT.glob("benchmarks/*/checks/*/check.json")).read_text())["fixRef"]
        source = LESSONS["web-always"]["evidence"][0]
        cases = {
            "scope must be": {"scope": ["shared", "backend"]},
            "unknown task trigger": {"triggers": {"tasks": ["deploy"], "paths": []}},
            "does not match": {"triggers": {"tasks": [], "paths": ["../backend"]}},
            "owner must be": {"owner": "somebody"},
            "should be non-empty": {"evidence": []},
            "'reason' is a required property": {"lifecycle": {"state": "retired"}},
            "is not one of": {"lifecycle": {"state": "approved"}},
            "unexpected": {"approved_by": "anaswaleedtahir"},
            "remove the email address": {"symptom": f"{TEXT} Ask person@example.com about it."},
            "home path or credential": {"remedy": f"{TEXT} Open /Users/person/notes.txt first."},
            "reveal a benchmark answer": {"evidence": [{**source, "commit": solution}]},
            "would reveal": {"evidence": [{**source, "repo": "engineering-factory", "path": "benchmarks/web-app/suite.yaml"}]},
        }
        for message, change in cases.items():
            with self.subTest(message):
                self.write({"some-lesson": {**copy.deepcopy(LESSONS["web-always"]), **change}})
                self.assertIn(message, self.run_tool("knowledge.py", "--check", code=1))
        registry = self.factory / "knowledge/lessons.yaml"
        registry.write_text(registry.read_text() * 2)
        self.assertIn("Duplicate mapping key", self.run_tool("knowledge.py", "--check", code=1))

    def test_checks_evidence_in_an_adjacent_checkout(self):
        app = self.factory.parent / "web-app"
        self.addCleanup(shutil.rmtree, app)
        clean = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}

        def git(*args):
            return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-C", str(app), *args],
                                  env=clean, check=True, capture_output=True, text=True).stdout.strip()

        def commit(name):
            (app / name).write_text(name)
            git("add", name)
            git("commit", "-q", "--no-gpg-sign", "-m", name)
            return git("rev-parse", "HEAD")

        def cite(sha, path):
            self.write({"some-lesson": lesson("web-app", evidence=[{"repo": "web-app", "commit": sha, "path": path}])})

        app.mkdir()
        git("init", "-q")
        merged = commit("kept.txt")
        git("update-ref", "refs/remotes/origin/main", merged)
        unmerged = commit("later.txt")
        cite(merged, "kept.txt")
        for env in (None, {**clean, "GIT_DIR": str(ROOT / "missing")}):
            self.assertIn("0 citations could not", self.run_tool("knowledge.py", "--check", env=env))
        cite("f" * 40, "kept.txt")
        self.assertIn("unknown evidence commit", self.run_tool("knowledge.py", "--check", code=1))
        cite(merged, "later.txt")
        self.assertIn("does not exist", self.run_tool("knowledge.py", "--check", code=1))
        cite(unmerged, "later.txt")
        self.assertIn("is not on origin/main", self.run_tool("knowledge.py", "--check", code=1))


if __name__ == "__main__":
    unittest.main()

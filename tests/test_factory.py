from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools.validate import ROOT, read, validate_graph


class FactoryTests(unittest.TestCase):
    def test_duplicate_mapping_key(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "factory.yaml"
            path.write_text("name: first\nname: second\n")
            with self.assertRaisesRegex(ValueError, "Duplicate mapping key"):
                read(path, "factory")

    def test_invalid_transition(self):
        graph = read(ROOT / "factory.yaml", "factory")["blueprint"]
        workers = {s["worker"]: "custom" for s in graph["stages"].values()}
        workers[graph["worker"]] = "foreman"
        graph["stages"]["implement"]["to"] = "gone"
        with self.assertRaisesRegex(ValueError, "Unknown destination"):
            validate_graph(graph, workers)

    def test_brief_includes_scope_and_review_boundary(self):
        out = subprocess.check_output([
            sys.executable, ROOT / "tools/brief", "refactoring", "backend", "--stage", "audit"
        ], text=True)
        self.assertIn("Stage audit · reviewer", out)
        self.assertIn("Pause for human input", out)
        self.assertIn("DJANGO_SETTINGS_MODULE=core.settings", out)
        self.assertIn("Pin the behavior", out)
        self.assertNotIn("## Panel UI", out)

    def test_fresh_workspace_and_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            factory = base / "engineering-factory"
            shutil.copytree(ROOT / "policies", factory / "policies")
            (factory / "tools").mkdir()
            cmd = [sys.executable, shutil.copy(ROOT / "tools/sync", factory / "tools")]
            self.assertNotEqual(subprocess.run([*cmd, "--write"], capture_output=True).returncode, 0)
            self.assertFalse((base / "AGENTS.md").exists())
            for repo in ("backend", "main-site", "web-app", "chrome-extension"):
                (base / repo / ".git").mkdir(parents=True)
                policy = base / repo / "scripts/factory/governance.json"
                policy.parent.mkdir(parents=True)
                policy.write_text(json.dumps({"github_repository": f"Clip-Insights/{repo}"}))
            subprocess.run([*cmd, "--write"], check=True, capture_output=True)
            self.assertEqual(subprocess.check_output(cmd), b"")
            for root in (base, base / "backend", base / "main-site", base / "web-app", base / "chrome-extension"):
                self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), "@AGENTS.md\n")
                entry = (root / "AGENTS.md").read_text(encoding="utf-8")
                self.assertIn("engineering-factory/START.md", entry)
                if root != base:
                    self.assertIn("ENGINEERING.md", entry)
                    self.assertIn("./scripts/verify", (root / "ENGINEERING.md").read_text(encoding="utf-8"))
            guide = base / "backend/ENGINEERING.md"
            guide.write_text("private changes")
            (base / "AGENTS.md").unlink()
            result = subprocess.run([*cmd, "--write"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((base / "AGENTS.md").exists())
            self.assertEqual(guide.read_text(encoding="utf-8"), "private changes")

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.validate import ROOT, check_links, read, validate_delivery, validate_graph


class FactoryTests(unittest.TestCase):
    def test_duplicate_mapping_key(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "factory.yaml"
            path.write_text("name: first\nname: second\n")
            with self.assertRaisesRegex(ValueError, "Duplicate mapping key"):
                read(path, "factory")

    def test_delivery_requires_foreman_gate_and_checked_work(self):
        def graph():
            return read(ROOT / "factory.yaml", "factory")["blueprint"]

        validate_delivery(graph())
        delegated = graph()
        delegated["stages"]["deliver"]["worker"] = "implementer"
        ungated = graph()
        del ungated["stages"]["deliver"]["gates"]["authorization"]
        unchecked = graph()
        unchecked["stages"]["implement"]["to"].append({"stage": "deliver", "when": "Always"})
        direct = graph()
        direct["stages"]["implement"]["to"] = "deliver"
        for broken, error in ((delegated, "Only the foreman"), (ungated, "authorization gate"),
                              (unchecked, "Only verify and audit"), (direct, "Only verify and audit")):
            with self.subTest(error), self.assertRaisesRegex(ValueError, error):
                validate_delivery(broken)

    def test_broken_links_and_anchors(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "rules.md"
            target.write_text("## Safe, shared rules\n")
            page = Path(folder) / "page.md"
            page.write_text("# Top\n[a](rules.md#safe-shared-rules) [b](#top) [c](https://example.com/#x)\n")
            check_links(page)
            for link, error in (("rules.md#gone", "Broken anchor"), ("#gone", "Broken anchor"), ("gone.md", "Broken link")):
                page.write_text(f"[a]({link})\n")
                with self.subTest(link), self.assertRaisesRegex(ValueError, error):
                    check_links(page)

    def test_every_change_stage_brief_has_delivery_and_evidence_rules(self):
        for stage in ("implement", "verify", "deliver", "handoff"):
            out = subprocess.check_output([
                sys.executable, ROOT / "tools/brief", "feature", "web-app", "--stage", stage
            ], text=True)
            with self.subTest(stage):
                self.assertIn("### Default delivery", out)
                self.assertIn("### Before and after evidence", out)

    def test_authoring_brief_names_the_catalog_and_checks(self):
        result = subprocess.check_output([
            sys.executable, ROOT / "tools/brief", "authoring-a-skill", "engineering-factory"
        ], text=True)
        self.assertIn("validate.py --catalog", result)
        self.assertIn("./scripts/verify", result)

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

    def test_partial_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            factory = base / "engineering-factory"
            shutil.copytree(ROOT / "policies", factory / "policies")
            (factory / "tools").mkdir()
            cmd = [sys.executable, shutil.copy(ROOT / "tools/sync", factory / "tools")]
            for repo in ("backend", "main-site", "web-app", "chrome-extension"):
                (base / repo).mkdir()
            (base / "web-app/.git").write_text("gitdir: ../.git/modules/web-app\n")
            policy = base / "web-app/scripts/factory/governance.json"
            policy.parent.mkdir(parents=True)
            policy.write_text(json.dumps({"github_repository": "Clip-Insights/web-app"}))
            subprocess.run([*cmd, "--write"], check=True, capture_output=True)
            self.assertEqual(subprocess.check_output(cmd), b"")
            self.assertTrue((base / "web-app/ENGINEERING.md").is_file())
            for repo in ("backend", "main-site", "chrome-extension"):
                self.assertEqual(list((base / repo).iterdir()), [])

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
                if root in (base, base / "backend"):
                    for rule in ("manage.py migrate", "manage.py test", "pytest", "psql", "127.0.0.1", "secrets"):
                        self.assertIn(rule, entry)
                if root != base:
                    self.assertIn("ENGINEERING.md", entry)
                    text = (root / "ENGINEERING.md").read_text(encoding="utf-8")
                    for rule in ("./scripts/verify", "### Default delivery", "### Before and after evidence"):
                        self.assertIn(rule, text)
            (base / "AGENTS.md").unlink()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            subprocess.run([*cmd, "--write"], check=True, capture_output=True)
            guide = base / "backend/ENGINEERING.md"
            guide.write_text("private changes")
            self.assertEqual(subprocess.check_output([*cmd, "web-app", "main-site"]), b"")
            for scope in ("backend", "unknown"):
                self.assertNotEqual(subprocess.run([*cmd, scope], capture_output=True).returncode, 0)
            (base / "AGENTS.md").unlink()
            result = subprocess.run([*cmd, "--write"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((base / "AGENTS.md").exists())
            self.assertEqual(guide.read_text(encoding="utf-8"), "private changes")

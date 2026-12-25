from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import install


class AgentBundle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "Player One"

    def invoke(self, *clients):
        with patch.object(Path, "home", return_value=self.home), \
             patch.object(sys, "argv", ["install.py", *clients]), patch("builtins.print") as log:
            install.main()
        return log.call_count

    def test_all_clients_share_one_bundle_per_location(self):
        self.assertEqual(self.invoke("all"), 3)
        self.assertEqual(self.invoke("codex", "opencode", "gemini", "cursor", "copilot"), 1)
        for folder in (".agents/skills", ".claude/skills", ".gemini/config/skills"):
            path = self.home / folder / "isaac-save-recovery"
            self.assertEqual(install.fingerprint(path), install.fingerprint(install.SOURCE))
            self.assertEqual(install.install(path), "Up to date")
            # Run from outside the skill, as agents do in unrelated workspaces.
            result = subprocess.run(
                [sys.executable, "-B", str(path / "scripts/recover.py"), "--help"],
                cwd=self.home, capture_output=True, check=True, text=True,
            )
            self.assertIn("scan,restore,undo", result.stdout)

    def test_unmanaged_and_modified_files_are_preserved(self):
        path = self.home / ".claude/skills" / install.NAME
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("mine")
        with self.assertRaises(ValueError):
            self.invoke("claude")
        self.assertEqual((path / "SKILL.md").read_text(), "mine")
        self.invoke("codex")
        managed = self.home / install.SHARED / install.NAME
        (managed / "SKILL.md").write_text("my changes")
        with self.assertRaises(ValueError):
            self.invoke("codex")
        self.assertEqual((managed / "SKILL.md").read_text(), "my changes")

    def test_update_and_codex_metadata(self):
        path = self.home / ".gemini/config/skills" / install.NAME
        self.invoke("antigravity")
        (path / "SKILL.md").write_text("earlier version")
        (path / install.STAMP).write_text(install.fingerprint(path))
        self.assertEqual(install.install(path), "Updated")
        text = (path / "SKILL.md").read_text(encoding="utf8")
        self.assertTrue(text.startswith("---\nname: isaac-save-recovery\ndescription:"))
        self.assertIn("$isaac-save-recovery", (path / "agents/openai.yaml").read_text())

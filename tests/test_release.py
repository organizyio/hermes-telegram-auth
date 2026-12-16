"""Synthetic evidence only. No provider or Telegram access."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest

GATE = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/check-release.py"))


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "manifest.json"
        self.expected = GATE["template"]("v0.1.0", "a" * 40, "b" * 40)
        self.data = json.loads(json.dumps(self.expected))
        for name, entry in self.data["checks"].items():
            content = f"synthetic {name}".encode()
            (self.path.parent / (name + ".txt")).write_bytes(content)
            entry.update(passed=True, sha256=hashlib.sha256(content).hexdigest())

    def verify(self, data):
        self.path.write_text(json.dumps(data))
        GATE["verify"](self.path, self.expected)

    def test_exact_records_and_changed_evidence(self):
        self.verify(self.data)
        (self.path.parent / "chatgpt-login.txt").write_text("changed")
        with self.assertRaises(ValueError):
            self.verify(self.data)

    def test_invalid_or_incomplete(self):
        checks = self.data["checks"]
        for data in (
            self.expected, {}, dict(self.data, plugin="f" * 40),
            dict(self.data, hermes="c" * 40), dict(self.data, phase="v1.0.0"),
            dict(self.data, unexpected="field"), dict(self.data, checks={}),
            dict(self.data, checks=dict(checks, ci=dict(checks["ci"], passed=1))),
        ):
            with self.assertRaises(ValueError):
                self.verify(data)
        with self.assertRaises(ValueError):
            json.loads('{"ci":false,"ci":true}', object_pairs_hook=GATE["unique"])

    def test_later_phases_retain_core_checks(self):
        first, second, final = [
            set(GATE["template"](phase, "a" * 40, "b" * 40)["checks"])
            for phase in GATE["PHASES"]
        ]
        self.assertTrue(first < second < final)
        self.assertIn("chatgpt-logout", first)
        self.assertIn("chatgpt-fallback", second)
        self.assertIn("claude-login", final)
        self.assertIn("remote-completion", final)

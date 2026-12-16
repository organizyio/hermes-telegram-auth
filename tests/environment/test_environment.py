"""Exercise failure boundaries that affect fresh checkouts and account-local files."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class EnvironmentTests(unittest.TestCase):
    def run_script(self, name, *args, cwd=None):
        return subprocess.run([str(ROOT / "scripts" / name), *args], cwd=cwd or ROOT,
                              capture_output=True, text=True)

    def test_unknown_option_fails_before_installation(self):
        result = self.run_script("bootstrap.sh", "--unknown")
        self.assertEqual(result.returncode, 2)

    def test_bootstrap_help_does_not_depend_on_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_script("bootstrap.sh", "--help", cwd=tmp)
        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stdout)

    def test_shared_config_allowed_but_staged_local_state_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "project with spaces"
            subprocess.run(["git", "clone", "--quiet", "--no-hardlinks", str(ROOT), str(clone)], check=True)
            path = clone / ".codex/auth.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('{"fixture": "not-a-credential"}\n')
            subprocess.run(["git", "add", "-f", str(path)], cwd=clone, check=True)
            result = subprocess.run(["python3", "scripts/check_repository.py"], cwd=clone,
                                    capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Local-only artifact: .codex/auth.json", result.stderr)

    def test_schema_drift_is_detected_offline(self):
        cache = ROOT / ".tmp/agent-cache/environment.schema.json"
        original = cache.read_bytes()
        try:
            cache.write_bytes(b"{}")
            result = subprocess.run([str(ROOT / ".venv/bin/python"), "scripts/check_environment_config.py"],
                                    cwd=ROOT, capture_output=True, text=True)
        finally:
            cache.write_bytes(original)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("schema cache missing or changed", result.stderr)


if __name__ == "__main__":
    unittest.main()

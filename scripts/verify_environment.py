"""Verify tools/configuration and record a non-secret checkout receipt."""
from importlib.metadata import version
from pathlib import Path
import argparse
import json
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--full", action="store_true", help="Also run make check and make lint")
args = parser.parse_args()
checks = []
receipt = {
    "schema_version": 1,
    "full": args.full,
    "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)),
    "system": platform.system(),
    "architecture": platform.machine(),
    "python": platform.python_version(),
    "tools": {},
    "checks": checks,
    "result": "failed",
    # Repository scripts cannot certify that a managed cloud Build actually ran.
    "managed_cloud_receipt": None,
}
try:
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11+ is required")
    for line in (ROOT / "requirements-dev.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        name, expected = line.split("==")
        actual = version(name)
        if actual != expected:
            raise RuntimeError(f"{name}: expected {expected}, found {actual}; rerun bootstrap")
        receipt["tools"][name] = actual
    spec_version = json.loads((ROOT / ".specify/toolchain.json").read_text())["version"]
    if receipt["tools"]["specify-cli"] != spec_version:
        raise RuntimeError("Spec Kit toolchain and development requirement pins differ")
    commands = [[sys.executable, "scripts/check_environment_config.py"]]
    if args.full:
        commands += [["make", "check"], ["make", "lint"]]
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, check=False)
        checks.append({"command": command[1:] if command[0] == sys.executable else command,
                       "passed": result.returncode == 0})
        if result.returncode:
            raise RuntimeError("Environment verification command failed")
    receipt["result"] = "passed"
except Exception as exc:
    print(str(exc), file=sys.stderr)
finally:
    output = ROOT / ".tmp/environment-receipt.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
if receipt["result"] != "passed":
    raise SystemExit(1)

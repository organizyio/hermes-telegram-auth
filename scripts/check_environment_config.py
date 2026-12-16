"""Validate local/cloud wiring against checked formats and a pinned official schema."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--prepare-schema", action="store_true")
args = parser.parse_args()
pin = json.loads((ROOT / "config/environment-schema.json").read_text())
cache = ROOT / ".tmp/agent-cache/environment.schema.json"
if args.prepare_schema and (not cache.is_file() or hashlib.sha256(cache.read_bytes()).hexdigest() != pin["sha256"]):
    # The URL is a reviewed HTTPS public schema, never a caller-supplied destination.
    data = urllib.request.urlopen(pin["url"], timeout=60).read()
    if hashlib.sha256(data).hexdigest() != pin["sha256"]:
        raise SystemExit("Upstream environment schema changed; review and update its pin")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(data)
if not cache.is_file() or hashlib.sha256(cache.read_bytes()).hexdigest() != pin["sha256"]:
    raise SystemExit("Pinned schema cache missing or changed; run bootstrap")
from jsonschema import Draft201909Validator
cloud = json.loads((ROOT / ".cursor/environment.json").read_text())
Draft201909Validator(json.loads(cache.read_text())).validate(cloud)
expected_install = "./scripts/bootstrap.sh --no-hooks && ./scripts/verify-environment.sh --full"
if set(cloud) != {"build", "install"} or cloud.get("install") != expected_install:
    raise SystemExit("Cloud install must use the shared bootstrap and full verification")
build = cloud.get("build", {})
if build != {"dockerfile": "../.devcontainer/Dockerfile", "context": ".."}:
    raise SystemExit("Cloud build must reuse the shared development Dockerfile")
local = tomllib.loads((ROOT / ".codex/environments/environment.toml").read_text())
if (set(local) != {"version", "name", "setup", "actions"}
    or local.get("version") != 1
    or local.get("setup") != {"script": "./scripts/bootstrap.sh"}):
    raise SystemExit("Local environment must use version 1 and the shared bootstrap")
commands = {action["command"] for action in local.get("actions", [])}
if commands != {"./scripts/verify-environment.sh --full", "make check", "make lint"}:
    raise SystemExit("Local environment actions are incomplete")
worktrees = json.loads((ROOT / ".cursor/worktrees.json").read_text())
if worktrees != {"setup-worktree-unix": ["./scripts/bootstrap.sh"]}:
    raise SystemExit("Worktree setup must use the shared bootstrap")
container = json.loads((ROOT / ".devcontainer/devcontainer.json").read_text())
if container.get("postCreateCommand") != expected_install.replace(" --no-hooks", ""):
    raise SystemExit("Dev container must use shared bootstrap and full verification")
# Every executable adapter delegates to reviewed repository scripts.
for name in ("scripts/bootstrap.sh", "scripts/verify-environment.sh"):
    if not (ROOT / name).is_file():
        raise SystemExit(f"Missing entry point: {name}")
print("Local/cloud environment configuration and pinned schema: OK")

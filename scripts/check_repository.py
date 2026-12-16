"""Check required community files and pinned Spec Kit scaffold without dependencies."""
from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "scripts/bootstrap.sh", "scripts/verify-environment.sh", "requirements-dev.txt",
    ".codex/environments/environment.toml", ".cursor/environment.json", ".cursor/worktrees.json",
    "docs/environments.md", "config/environment-schema.json",
    "DEVELOPMENT.md", "SUPPORT.md", "CITATION.cff",
    ".devcontainer/devcontainer.json", ".devcontainer/Dockerfile",
    ".markdownlint-cli2.jsonc", ".pre-commit-config.yaml", "scripts/precommit.sh",
    "README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
    "AGENTS.md", "THIRD_PARTY_NOTICES.md", ".github/CODEOWNERS",
    ".github/workflows/ci.yml", ".specify/memory/constitution.md",
    ".specify/templates/spec-template.md", ".specify/templates/plan-template.md",
    ".specify/templates/tasks-template.md", "scripts/speckit.sh",
)
errors = [f"Missing or empty file: {name}" for name in REQUIRED
          if not (ROOT / name).is_file() or not (ROOT / name).stat().st_size]
pin = json.loads((ROOT / ".specify/toolchain.json").read_text())
if not re.fullmatch(r"\d+\.\d+\.\d+", pin["version"]):
    errors.append("Spec Kit must use an exact release version")
if not re.fullmatch(r"[0-9a-f]{40}", pin["commit"]):
    errors.append("Spec Kit source commit must be recorded")
for command in ("constitution", "specify", "clarify", "plan", "tasks", "analyze", "implement", "converge"):
    path = ROOT / f".agents/skills/speckit-{command}/SKILL.md"
    if not path.is_file():
        errors.append(f"Missing generated skill: {command}")
    elif pin["version"] not in path.read_text():
        errors.append(f"Generated skill version differs from toolchain: {command}")
if "[PROJECT_NAME]" in (ROOT / ".specify/memory/constitution.md").read_text():
    errors.append("Project constitution still has upstream placeholders")
# A template must not accidentally publish local settings or runtime credentials.
tracked = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, text=True).splitlines()
for name in tracked:
    if ((name.startswith(".codex/") and name != ".codex/environments/environment.toml")
        or (name.startswith(".cursor/") and name not in {".cursor/environment.json", ".cursor/worktrees.json"})
        or name.startswith((".venv/", "node_modules/", ".specify/cache/"))
        or Path(name).name == ".env"
        or (Path(name).name.startswith(".env.") and Path(name).name != ".env.example")):
        errors.append(f"Local-only artifact: {name}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f"Repository scaffold and Spec Kit {pin['version']} wiring: OK")

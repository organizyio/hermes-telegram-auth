#!/usr/bin/env bash
# Shared native, worktree, dev-container, and cloud installation entry point.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
install_hooks=true
case "${1:-}" in
  --no-hooks) install_hooks=false; shift ;;
  --help|-h) echo "Usage: scripts/bootstrap.sh [--no-hooks]"; exit 0 ;;
esac
if [[ $# -ne 0 ]]; then echo "Unknown bootstrap option" >&2; exit 2; fi
cd "$root"
for tool in python3 git make; do
  command -v "$tool" >/dev/null || { echo "Required tool missing: $tool" >&2; exit 1; }
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Python 3.11+ is required")'
if [[ ! -x "$root/.venv/bin/python" ]]; then
  python3 -m venv "$root/.venv"
fi
py="$root/.venv/bin/python"
uv_version="$("$py" -c 'from pathlib import Path; print(next(x.split("==")[1] for x in Path("requirements-dev.txt").read_text().splitlines() if x.startswith("uv==")))')"
if ! "$py" -c 'import importlib.metadata,sys; sys.exit(importlib.metadata.version("uv") != sys.argv[1])' "$uv_version" 2>/dev/null; then
  "$py" -m pip install --disable-pip-version-check "uv==$uv_version"
fi
if ! "$py" - <<'CHECK'
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import sys
for line in Path('requirements-dev.txt').read_text().splitlines():
    if not line or line.startswith('#'):
        continue
    name, expected = line.split('==')
    try:
        if version(name) != expected:
            sys.exit(1)
    except PackageNotFoundError:
        sys.exit(1)
CHECK
then
  "$root/.venv/bin/uv" pip install --python "$py" -r requirements-dev.txt
fi
# Resolve caches while setup has network access; verification never downloads schemas.
"$py" scripts/check_environment_config.py --prepare-schema
./scripts/precommit.sh install-hooks
if [[ "$install_hooks" == true ]]; then ./scripts/precommit.sh install; fi
./scripts/verify-environment.sh

#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ ! -x "$root/.venv/bin/python" ]]; then
  echo "Run ./scripts/bootstrap.sh first." >&2
  exit 1
fi
cd "$root"
export PATH="$root/.venv/bin:$PATH"
exec "$root/.venv/bin/python" scripts/verify_environment.py "$@"

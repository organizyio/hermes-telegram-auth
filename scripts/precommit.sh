#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
export PRE_COMMIT_HOME="${PRE_COMMIT_HOME:-$root/.tmp/agent-cache/pre-commit}"
if [[ -x "$root/.venv/bin/pre-commit" ]]; then
  cd "$root"
  exec "$root/.venv/bin/pre-commit" "$@"
fi
if ! command -v uvx >/dev/null 2>&1; then
  echo "Install uv (https://docs.astral.sh/uv/) to run pinned pre-commit." >&2
  exit 1
fi
cd "$root"
exec uvx --from pre-commit==4.7.0 pre-commit "$@"

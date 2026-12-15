#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if ! command -v uvx >/dev/null 2>&1; then
  echo "Install uv (https://docs.astral.sh/uv/) to run pinned pre-commit." >&2
  exit 1
fi
cd "$root"
exec uvx --from pre-commit==4.7.0 pre-commit "$@"

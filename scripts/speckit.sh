#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -x "$root/.venv/bin/specify" ]]; then
  cd "$root"
  exec "$root/.venv/bin/specify" "$@"
fi
if ! command -v uvx >/dev/null 2>&1; then
  echo "Install uv (https://docs.astral.sh/uv/) to run pinned Spec Kit." >&2
  exit 1
fi
version="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$root/.specify/toolchain.json")"
cd "$root"
exec uvx --from "specify-cli==$version" specify "$@"

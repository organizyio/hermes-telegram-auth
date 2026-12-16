#!/usr/bin/env bash
# Use disposable clones so no hook, virtualenv, or receipt writes reach the host checkout.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
image="${1:-agent-environment-check}"
for adapter in container cloud; do
  docker run --rm --mount "type=bind,src=$root,target=/source,readonly" \
    --env GIT_CONFIG_COUNT=1 --env GIT_CONFIG_KEY_0=safe.directory \
    --env GIT_CONFIG_VALUE_0=/source --env "AGENT_TEST_ADAPTER=$adapter" \
    "$image" bash -lc '
      set -euo pipefail
      test "$(id -u)" != 0
      git clone --quiet --no-hardlinks /source /tmp/project
      cd /tmp/project
      command="$(python3 - <<"PYTHON"
import json, os
from pathlib import Path
if os.environ["AGENT_TEST_ADAPTER"] == "container":
    print(json.loads(Path(".devcontainer/devcontainer.json").read_text())["postCreateCommand"])
else:
    print(json.loads(Path(".cursor/environment.json").read_text())["install"])
PYTHON
      )"
      bash -c "$command"
      ./scripts/bootstrap.sh --no-hooks
      ./scripts/verify-environment.sh --full
      python3 - <<"PYTHON"
import json, os
from pathlib import Path
receipt = json.loads(Path(".tmp/environment-receipt.json").read_text())
assert receipt["result"] == "passed"
assert receipt["managed_cloud_receipt"] is None
if os.environ["AGENT_TEST_ADAPTER"] == "container":
    assert Path(".git/hooks/pre-commit").is_file()
else:
    assert not Path(".git/hooks/pre-commit").exists()
print("Non-root adapter smoke passed:", os.environ["AGENT_TEST_ADAPTER"])
PYTHON
    '
done

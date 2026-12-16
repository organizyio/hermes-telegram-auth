# Plan: Agent Environments

Use pinned tools in a per-checkout `.venv`, cached reviewed schemas/hooks, and
shared bootstrap/verification scripts. Keep native setup idempotent and free of
privileged/global changes. Adapt local setup/actions, worktree commands, the
existing development container, and managed-cloud install recipes to these entry
points. Keep the existing product runtime checks in `make check`.

Validate cloud JSON against the official pinned schema and local TOML against
the version-1 upstream format. Narrow Git allowlists admit shared settings while
rejecting staged local credentials. CI verifies repeated clean setup on Ubuntu
and macOS and runs disposable non-root clones through container/cloud commands.
Verification receipts carry no secret values and cannot certify a managed Build.

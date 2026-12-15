# Feature: Shared Local and Cloud Agent Environments

## Outcome

A contributor or agent can prepare a fresh checkout through a single repeatable
bootstrap on macOS/Linux, in a development container, or in a configured cloud
machine, then run the same verification commands without repository secrets.

## Acceptance

- Setup twice preserves the selected repository and Git identity and succeeds.
- Codex local, editor worktrees, and cloud adapters call shared scripts.
- Local state remains ignored except for explicitly shared configuration files.
- Verification reports exact checkout/tool versions and actual check results.
- CI covers clean native installs and non-root container/cloud-command simulation.
- Managed-cloud success is claimed only with a fresh platform Build/task receipt.

## Boundaries

No agent binary or provider login is installed; no model/account setting is set.
Native Windows uses WSL2 or a container. Managed account publication and desktop
UI selection are separate from repository-side configuration validation.

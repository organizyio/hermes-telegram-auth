# Contributor and Agent Instructions

Read README.md, CONTRIBUTING.md, and .specify/memory/constitution.md first.
Inspect branch and working-tree status before editing; preserve unrelated work.
Run `make check` and project-specific checks before publishing changes.
Use Conventional Commit prefixes and report the checks actually run.

For substantial features, maintain one specification, plan, and task list under
`specs/<number>-<feature>/`. Use the pinned CLI through `scripts/speckit.sh`.
Small fixes may use an issue/PR with reproduction and verification evidence.
Do not claim planned behavior is implemented or that scaffold tests establish
production compatibility. Keep credentials, local settings, and runtime state
out of Git. Use verbose logs when helpful; never log sensitive payloads.

Spec Kit owns feature intent and planning artifacts. AOK integrations are optional;
swarmd integrations are optional. Neither integration is shipped by this template.

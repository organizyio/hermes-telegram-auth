---
name: start-environment
description: Check readiness in a fresh local or cloud task after the shared repository bootstrap has completed.
---

Run `./scripts/verify-environment.sh --full` from the selected repository root.
If the local tool environment is missing or incompatible, run
`./scripts/bootstrap.sh --no-hooks`, then repeat verification.
No application service runs in the template or diagnostic plugin scaffold.
Do not start Hermes or provider login. Follow `docs/environments.md` for platform
setup. Report the exact commit, check results, and managed Build/environment
identifier when available; a local receipt cannot establish a managed-cloud run.

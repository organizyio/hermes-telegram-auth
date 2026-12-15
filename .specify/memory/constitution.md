# Hermes Telegram Auth Constitution

## I. Public contracts and ownership

Describe the user problem, supported behavior, compatibility, and project maturity.
Keep names stable and preserve upstream attribution. Community integrations must
identify their maintainers and relationship to upstream projects.

## II. Specifications proportional to change

Substantial features have one specification, plan, task list, and acceptance
criteria under `specs/<number>-<feature>/`. Small fixes may record reproduction,
scope, and verification in an issue and pull request. Resolve material unknowns
before implementation; record assumptions explicitly.

## III. Evidence before claims

Run `make check` plus project-specific checks. Test observable behavior and failure
paths. Mark planned work as planned; scaffold tests do not prove product or
production compatibility. Document commands actually run and remaining limitations.

## IV. Credential and identity boundaries

Never commit secrets or machine-local state. Do not log sensitive payloads.
Authenticate and authorize sensitive actions using trusted host identity. Keep
credential ownership with the service or runtime that already owns it.

## V. Portable collaboration

Keep feature specifications canonical in this repository. Agent integrations may
render instructions or execute work without creating a second source of truth.
Prefer upstream configuration over maintaining a fork. Pin reviewed dependencies
and upgrade them through focused, verified changes.

## Plugin-specific constraints

Use a flat native general-plugin root and the public registration API. Reuse
existing Hermes providers; never add a competing credential store. Credential
operations require explicit trusted owner, private-chat, and active-profile
binding. The current diagnostic slice performs no authentication or refresh.

## Governance

This constitution governs repository engineering decisions. Amendments require a
pull request describing the reason, compatibility impact, and affected artifacts.
Repository maintainers review changes. Product-specific requirements may strengthen
these principles and must be reflected in the feature plan and acceptance checks.

**Version**: 1.0.0 | **Ratified**: 2026-12-16 | **Last Amended**: 2026-12-16

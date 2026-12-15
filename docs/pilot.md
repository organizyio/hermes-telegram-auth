# Spec Kit pilot

This repository was created using GitHub template generation from
`organizyio/oss-template`. It retains the same community files, baseline checker,
Spec Kit assets, and pinned CLI. The local constitution is tailored to the plugin.

Feature artifacts in `specs/001-telegram-subscription-auth/` were authored and
reviewed as the initial pilot packet; no AI implementation workflow was run.
The checked-in skills let contributors continue that packet in Codex.

The first implemented slice is a dependency-free diagnostic command. It proves
registration and fixed-response behavior, not subscription login, provider parity,
or Telegram authorization. Remaining feature tasks are explicitly unchecked.

## Continue the pilot

1. Read `research.md` and resolve the Hermes release/API compatibility gate.
2. Use `SPECIFY_FEATURE_DIRECTORY=specs/001-telegram-subscription-auth` with the Spec Kit scripts
   to select the existing packet; Spec Kit records a local, ignored feature pointer.
3. Run `$speckit-analyze` to review the packet, then implement one bounded slice.
4. Add behavioral tests and record results against the acceptance checklist.
5. Keep the README maturity statement aligned with actual qualification evidence.

Do not enable credential-bearing operations on the strength of scaffold tests.

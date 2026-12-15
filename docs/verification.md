# Pilot Verification

Recorded for the initial diagnostic scaffold on 2026-12-16.

| Check | Result | Scope |
| --- | --- | --- |
| `make check` | Passed | Repository structure, pinned Spec Kit wiring, feature prerequisite resolution, four diagnostic tests |
| `./scripts/speckit.sh version` | Passed: 1.5.1 | Exact CLI release invoked through uvx |
| `./scripts/speckit.sh integration status` | Passed | Codex integration present; zero modified/missing managed files |
| `hermes plugins doctor --ci <checkout>` with a disposable `HERMES_HOME` | Passed | Real host discovery, manifest parsing, import, and registration |

The host used for the loader check was local Hermes source commit
`a6d60eda2aa6d0bf59189a79647ca8e35600a141` (a development checkout).
This is a loader observation, not a minimum supported release or production
compatibility claim. The doctor reported zero tools and hooks, as expected for
a command-only plugin; the diagnostic tests assert the `subauth` registration.

Source-research baseline for identity-aware work (T007), not an approved runtime: Hermes release `v1.0.4` at source
commit `3158e0779add50282a6fa69e16e4eb2a26a9a623`. See
`specs/001-telegram-subscription-auth/research.md`. Doctor was not re-run on
that pin in this agent environment; live Telegram identity confirmation remains open.
No minimum supported authentication host is established by this source inventory.

ChatGPT API source inventory is complete, but T008 runtime qualification is open.
No private adapter or authentication source revision has been qualified.

Claude source inventory is complete, but T009/T010 remain open. No Claude CLI
version, remote callback transport, credential isolation, or attempt-correlated
completion was qualified. The URL-only initiation proposal has been withdrawn.

No provider credentials were supplied and no subscription login, model refresh,
live Telegram session, two-profile isolation flow, or production deployment was
tested. Those acceptance items remain open in the feature checklist.

GitHub CI runs `make check`; inspect the repository's Actions tab for the current
commit's result. Spec Kit artifacts were authored as a pilot packet; no agent
implementation or convergence command was executed.

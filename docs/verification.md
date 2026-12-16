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

## Native compatibility probes on Hermes v1.0.4

Use a clean clone at the exact commit above in `.tmp/hermes`. Hermes requires
Python 3.14 for its runtime. Use its frozen lock for the dependency overrides.

```sh
uv sync --project .tmp/hermes --frozen --python 3.14 --extra telegram
.tmp/hermes/.venv/bin/python scripts/qualify-hermes.py --host-source .tmp/hermes
.tmp/hermes/.venv/bin/python scripts/probe-native-auth.py
```

The first probe loads a copy in a temporary home, dispatches commands with a
synthetic Telegram source and checks the public provider profile. Discovery and
dispatch passed locally. The ChatGPT profile supplied none of the three device
login hooks, account status hook or account disconnect hook. This limits the
public plugin interface even though the CLI supports device login.

The second probe runs the real CLI with synthetic HTTP responses and disposable
homes. Interrupting a poll left the pool empty. The first add activated an unset
provider. Sequential removal preserved the other account. Provider logout
cleared both entries and the active provider. These observations do not establish
safe concurrent removal, cancellation during save or isolation between profiles
in one home. Do not use provider logout as an account disconnect.

PRs check the reviewed pin. After merge to the default branch, the scheduled
workflow checks the latest stable tag daily. A passing observation never enables
a provider. Follow [release acceptance](release-acceptance.md) for live gates.

## Diagnostic menu

The host probe dispatches the synchronous handler on a worker thread and
supplies a simulated answer to the real chooser. This checks host integration
without creating a bot. On the pinned checkout, these upstream suites also
passed locally (25 tests with pytest 9.1.1 and pytest-asyncio 1.4.0).

```sh
python -m pytest -q -o addopts= tests/gateway/test_telegram_clarify_buttons.py \
  tests/hermes_cli/test_plugin_ask_choice.py \
  tests/gateway/test_clarify_card_retire_on_timeout.py
```

Run the command from the disposable Hermes checkout with an isolated test
home. The suites exercise mocked Telegram rendering, sender, chat and message
checks, text fallback and timeout. They do not prove live delivery or replay
rejection for a sensitive action.

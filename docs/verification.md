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

## Dashboard OAuth on Hermes v1.0.4

**Decision — keep remote login disabled.** The dashboard can run the device
flow, but it controls the credential write. No supported grant restricted to
this plugin, Telegram owner and profile was found. Hermes documents that the
[deployment token](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/apps/docs/content/en/user-guide/features/webapp-auth.md#deployment-session-token)
grants full access and carries no individual user identity. Never supply a
dashboard token to the plugin.

After the pinned setup above, run the following command from the plugin root.

```sh
.tmp/hermes/.venv/bin/python scripts/probe-dashboard-oauth.py .tmp/hermes
```

The probe uses the real dashboard application in memory, a fresh random
test session token, two disposable named profiles and synthetic OpenAI HTTP
responses. It uses no listening port, existing dashboard or live account.
The child drops inherited settings and blocks outbound connections and child
processes. CI checks these observations on the reviewed pin. Passing means
the host behavior was reproduced, including the blockers.

| Case | Observed result |
| --- | --- |
| Start without dashboard authorization | Refused |
| Start in A, poll or cancel from B | Pending in A. Both operations rejected from B. |
| Cancel in A while the exchange response is held | Worker exited without saving a grant |
| Close the initiating client and let the worker finish | Grant saved in A without another client decision. Only A reported a login. |
| Cancel after approval | Dashboard acknowledged cancellation. The grant remained stored. |
| Model selection | Explicit model configuration file unchanged. The separate, previously unset active provider marker became openai-codex. |
| Sign out | Codex rejected the per-account endpoint. Provider disconnect cleared the grant and marker. |

Client closure models loss of the caller. It does not simulate a complete
gateway restart. These tests do not verify actual OpenAI approval, model
inference, credential precedence in an existing account pool or Telegram
delivery. A cancellation acknowledgment alone cannot establish that the user
is signed out. Never relay the raw dashboard catalog, errors or session data.

Revisit when Hermes offers delegated access, a final authorization check
bound to the attempt before it saves, and account-specific disconnect that
preserves selection. Repeat the [live checks](release-acceptance.md) before release.

## Provider extension on Hermes v1.0.4

The [provider API](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/apps/docs/content/en/developer-guide/model-provider-plugin.md#how-discovery-works)
allows a user plugin to replace the registered profile. That does not transfer
control of the built-in ChatGPT login. The extension supplies the implementation
of its own callbacks. It receives no ChatGPT grant from either tested path.

After the pinned setup above, repeat the checks from the repository root.

```sh
.tmp/hermes/.venv/bin/python scripts/qualify-hermes.py --host-source .tmp/hermes
.tmp/hermes/.venv/bin/python scripts/probe-native-auth.py
.tmp/hermes/.venv/bin/python scripts/probe-dashboard-oauth.py .tmp/hermes --extensions
```

The scripts install a synthetic provider in temporary homes only. The installed
command plugin never registers a model provider. Do not install the fixture
in a real profile. It records callback names instead of storing credentials.

| Path | Observation |
| --- | --- |
| Direct calls | A fresh process resolved the override by both openai-codex and codex. The API mode, base URL and auth type matched the bundled profile. The diagnostic command stayed disabled. |
| Guarded completion | The test harness called the synthetic hooks directly using the plugin's session checks. Only the authorized completion reached save. Cancellation, changed ownership and replay could not write. |
| Separate provider name | The dashboard ran start, poll and save for the custom provider in the configured profile only. |
| Same provider name | The built-in dashboard route still handled ChatGPT. None of the three custom device callbacks ran. |
| CLI delegation | The CLI offered add to the custom auth handler. Returning false let Hermes finish the flow and store a synthetic grant without invoking those device callbacks. |

The [dashboard dispatcher](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/web_routers/oauth.py#L547-L588)
selects a built-in starter first. The [CLI](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/auth_commands.py#L484-L548)
lets a custom handler take over add entirely or delegate to the built-in flow.
Neither provides a supported pre-save handoff for the existing ChatGPT grant.
A separate name would require its own authorization implementation and proof
that inference uses the intended credentials. No live login, account migration
or inference was attempted. Keep T008 and the first release blocked.

## Provider-owned storage on Hermes v1.0.4

From the repository root with the clean pinned host and its virtual environment
installed as in the compatibility workflow, run

```sh
.tmp/hermes/.venv/bin/python scripts/probe-provider-storage.py .tmp/hermes
```

The probe installs a test provider in temporary homes. Each operation runs in
a fresh interpreter with a minimal environment and network calls blocked.
The fixture implements [Hermes provider callbacks](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/apps/docs/content/en/developer-guide/model-provider-plugin.md#provider-owned-auth-auth_handler-refresh_credential)
and writes synthetic registrations through the native credential pool.
Only the test harness reads the resulting disposable auth files.

- Two grants survived CLI operations and reload. Refresh rotated the second
  token pair. Removing that account preserved the first account and its
  registration. File permissions excluded group and other access. The model
  config, empty active-provider marker and bundled Codex registration held.
- A named profile's first grant was absent from its sibling and the root.
  **The reverse direction failed isolation.** With the same provider ID,
  an empty sibling selected a root grant through
  [pool inheritance](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/auth.py#L931-L950).
  The test asserts this behavior so a host change prompts review.
- With a different provider ID absent from root, selection returned empty
  before login and after removing the last grant. The original root account
  remained available to root. This depends on the key staying unique.

These checks cover persistence and selection only. Local removal does not
prove revocation. No real authorization, Telegram exchange, concurrent
refresh, model discovery or inference took place.

## Provider-owned callback and exchange

Use the clean pinned Hermes v1.0.4 checkout with Python 3.14 and the
Telegram extra from the host workflow. Run from this repository root.

```sh
.tmp/hermes/.venv/bin/python scripts/qualify-plan.py .tmp/hermes --simulate
```

The simulator uses a local authorization server, a loopback listener on a
random port, disposable RSA signing keys, and a real Hermes provider and
credential pool. It checks that wrong state, duplicate parameters, denial,
missing or bootstrap client IDs never reach exchange. It checks the same
redirect URI, issued client ID and PKCE verifier at exchange. Invalid
signatures, expired or mismatched identity claims, missing plan permission
and cancellation during exchange must leave the pool empty. The successful
case checks registration metadata after reloading, rejects another add,
selects the native grant and tests incomplete and completed response streams.
The simulator also verifies the refresh token and client ID used to revoke.

### Live first registration on macOS

Only the local operator should run this check. It opens the system browser
and requires approval in the same machine's browser within 15 minutes.

```sh
.tmp/hermes/.venv/bin/python scripts/qualify-plan.py .tmp/hermes --live
```

This registers Hermes Telegram Auth with OpenAI for a temporary host.
Use a test account eligible for ChatGPT plan usage. The probe loads signing
keys before opening the browser and only proceeds after verified sign-in.
It uses the selected Hermes grant to list visible models and send one
streaming “Reply with OK” request to the first visible model. That request
uses plan quota. The probe requires a completed response and attempts to
revoke the temporary session after selection, including on inference failure.
The temporary home is deleted on exit. Revocation leaves the app registration
in ChatGPT. If interrupted or revocation is unconfirmed, disconnect the test
registration in ChatGPT settings. Never share a callback URL or code.

This standalone experiment registers a provider only inside the probe.
It preserves the user's existing configuration and uses the native pool
as its only persistent grant store. The live request checks direct Responses
API access with a Hermes-selected grant. Full Hermes agent routing, returning
accounts, concurrent sessions and remote Telegram sign-in remain separate
release checks. CI runs the simulator only.

### Live result on 2026-12-16

On macOS with Hermes v1.0.4 and Python 3.14, the updated probe accepted
the browser callback, exchanged the code, validated the ID token and plan
permission, and selected the saved grant from Hermes. The live models
request succeeded. The Responses stream reached `response.completed` with
completed status. Revocation succeeded and the temporary home was removed.
This verifies direct inference with the Hermes-selected grant only.

A preceding exchange failed strict audience validation before storage.
Remote revocation for that earlier attempt was unconfirmed. The probe now
accepts only the issued ID as a string or a single-element array and checks
the authorized party when present. It attempts revocation on validation
or save failure. The simulator verifies rejected-session cleanup, including
additional audiences and a wrong authorized party.

## Telegram and Hermes inference

Use the pinned checkout and environment from the host workflow. The following
check runs without accounts or network services outside the local machine.

```sh
.tmp/hermes/.venv/bin/python scripts/qualify-plan.py .tmp/hermes --telegram-simulate
```

Hermes discovers the installed plugin and dispatches commands. Its Telegram
adapter builds the inline keyboard and processes button callbacks. The Bot API
transport, browser and OpenAI endpoints are simulated. The check rejects
groups, another user, duplicate starts, cancellation and a changed owner.
It verifies persistence and selection in the real Hermes pool. The model
list supplies the first visible model to the Hermes auxiliary Responses
adapter. Verification requires both output and a completed terminal event.
The test also checks that the configured model did not change.

With `--telegram-live`, only Telegram delivery is simulated. To exercise
SSH forwarding, set `SUBAUTH_SSH_PORT` on the remote probe and use the
[local browser helper](../README.md#enable-owner-sign-in) with the temporary
home printed by the probe. The SSH account must own that home. The test
requires a separate loopback namespace for the local browser.

With `--telegram-bot-live`, provide a dedicated, idle bot with no webhook
and no other poller. Put `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS`
(one numeric ID) in `~/.config/hermes-telegram-auth/test.env`, one assignment
per line, owner-only mode 0600. Keep it outside the repository. Run the
probe, send `/subauth` in the owner DM, tap Sign in, approve in the browser,
check `/subauth status` and choose Test inference in a fresh menu.
The test uses the Hermes Telegram adapter with an isolated command-only
handler. It stops after a successful check or 20 minutes. Live modes
attempt session revocation and discard the temporary home. The bot token
remains operator-managed. Never use a production bot.

On 2026-12-16 the synthetic Telegram path passed with live OpenAI on
macOS and in a separate Linux container reached via SSH. The remote
callback, credential selection, inference and session revocation succeeded.
This covers the plugin's explicit verification request. Ordinary agent
turns, automatic token refresh and multiple profiles are outside this check.

### Live Telegram result on 2026-12-16

The dedicated bot passed the live test at plugin commit `3237536` with
Hermes v1.0.4 (3158e0779add50282a6fa69e16e4eb2a26a9a623). The bot and
Hermes ran in an isolated Linux container. Telegram Desktop and the approval
browser ran on macOS. The SSH connection forwarded the callback across the
two network namespaces.

1. A private owner DM sent `/subauth`. The Sign in inline button started
   the 15-minute browser flow.
2. `/subauth status` reported pending and then connected. The gateway
   acquired the selected grant from the native Hermes pool.
3. `/subauth menu` and the Test inference inline button triggered a real
   plan request. The bot delivered “ChatGPT inference completed through
   Hermes.” The adapter required nonempty output and a completed stream.
4. The probe confirmed model configuration preservation, test session
   revocation, polling shutdown and removal of the temporary Hermes home.

SSH also logged refused connections to the one-shot callback listener.
The validated callback completed and the helper exited successfully.
No production bot, deployment or shared gateway was modified. This test
used the command-only adapter harness. Full agent conversations and
multi-profile deployment remain unverified.

## Native device login preview

Run the following in the pinned test installation. The synthetic probe
uses the real Hermes CLI entry point with offline HTTP fixtures, simulated
Telegram delivery and a stub at the inference stream boundary. It checks
prompt validation, duplicate prevention, cancellation, owner loss,
native credential selection, routing and unchanged model configuration.

```sh
.tmp/hermes/.venv/bin/python scripts/qualify-plan.py .tmp/hermes --telegram-device-simulate
```

For the live test use the dedicated bot file described above and replace
`--telegram-device-simulate` with `--telegram-device-live`. Follow the
[phone flow](../README.md#phone-approval). Confirm the same sequence on the phone and in the gateway trace.
Require a completed stream, nonempty
output, unchanged configuration and the runner's PASS line. Confirm the
phone client separately with the operator. The runner deletes the
temporary home on exit. This is local cleanup only.

### Live device result on 2026-12-16

Passed on Hermes v1.0.4 and Python 3.14 using the isolated command-only
Telegram adapter. The first attempt lacked matching gateway evidence and
was excluded. On the fresh run the operator confirmed the test label and
signed-out status on the phone. The gateway prepared the native device
prompt, then selected the new owner-bound account. The operator reported
the matching connected status. Verification through Hermes produced
nonempty text and a completed Responses stream with the original model
configuration unchanged. The runner reported PASS and exited successfully.

The test used no SSH, desktop callback, public listener or Mini App.
Telegram does not attest client hardware. Phone use relies on the operator.
The disposable home was cleaned up locally. Server-side revocation,
production deployment and multi-account behavior were outside this test.

### Rich dashboard acceptance

The device simulator exercises structured sends and edits, scoped button
callbacks, clipboard and URL payloads, temporary keyboard cleanup, automatic
discovery, manual refresh, fallback retention and inference dispatch.
It cannot check the phone clipboard or keyboard layout.

On a dedicated bot, cancel the first prompt using the reply keyboard.
Confirm it disappears. Start again and use Copy code and Open OpenAI.
Approve on the phone. Look for automatic completion, refresh the list,
open View models, return and run Test connection. Open Subscriptions
and press Close after the checks. The live runner waits for the model
list, a live refresh and inference before Close ends the test and removes
the temporary home. It times out after 20 minutes.
Do not capture a screenshot containing a code.

### Live rich message result on 2026-12-16

The dedicated owner bot sent Telegram rich blocks with embedded actions
and a separate Cancel reply keyboard. The gateway recorded keyboard
cancellation, a new prompt, automatic live discovery after phone approval,
manual refresh, model listing and completed inference through Hermes.
One device-page attempt showed an OpenAI error before approval reached the
gateway. Cancelling and using a fresh code succeeded. No SSH was used.

The original test runner stopped after inference and left visible buttons
offline. The revised test keeps the bot connected through navigation.
Telegram can reject an in-place edit. The live run exercised the replacement
message path and subsequent button callbacks. Clipboard contents stay on
the client and are never inspected by the test runner.

The revised runner ended with a timeout after the successful interactions.
No final Close event was recorded. The navigation probe covers Back,
Subscriptions and Close in simulation. Client-level clipboard and keyboard
behavior still needs explicit visual confirmation.

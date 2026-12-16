# Research and Decisions

## Selected

- Repository and manifest name: `hermes-telegram-auth`.
- Shape: native general command plugin, flat `plugin.yaml` + `register(ctx)` root.
- Initial command: `/subauth`, avoiding collisions with built-in `/model` or auth commands.
- Planning: upstream Spec Kit v1.5.1, Codex integration, no fork or shared preset yet.
- Initial implemented slice: constant public diagnostics; no provider calls/storage.

Reference: [Hermes plugin guide](https://hermesagent.com/docs/developer-guide/plugins)
The documented registration seam is `ctx.register_command(name, handler, description)`.
Calling-session identity is transport context and must be explicitly authorized.

## Hermes host pin (T007)

| Field | Value |
| --- | --- |
| Release tag | `v1.0.4` |
| Annotated tag object | `1afa1d5329a971289fd52f00210d4b4b98e85da6` |
| Source commit | `3158e0779add50282a6fa69e16e4eb2a26a9a623` |
| Upstream | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) |
| Evidence basis | Public release tag + source tree inspection (not a live Telegram run on this agent host) |

Earlier pilot doctor notes in `docs/verification.md` used a separate development checkout
(`a6d60eda2aa6d0bf59189a79647ca8e35600a141`). That remains a loader observation only.
This exact revision is a **source-research baseline**, not a minimum supported
host or a qualified authentication runtime. No host revision is approved for
credential-bearing commands yet. Loader checks, identity/authorization contract
tests, and private-Telegram acceptance must pass on the exact candidate revision
before compatibility can be claimed.

## Command identity interfaces (T007)

Inspected at commit `3158e0779add50282a6fa69e16e4eb2a26a9a623`:

### Registration

`PluginContext.register_command(name, handler, description="", args_hint="", argument_mode=None, busy_policy=None)`
in `hermes_cli/plugins_context.py`.

- Slash name without leading `/`; conflicts with built-ins are skipped.
- Handler may be sync or async.
- Gateway menus use `description` / `args_hint`.

### Dispatch contract

Gateway messaging path (`gateway/run_inbound_hooks.py::_hm_run_plugin_handler`) and CLI
both call `hermes_cli.plugin_command_dispatch.invoke_plugin_command`.

Every surface passes the same context keywords:

| Keyword | Meaning |
| --- | --- |
| `source` | `gateway.session.SessionSource` for messaging; `None` on classic CLI |
| `session_id` | Hermes session id string (may be empty if no session exists yet) |
| `session_key` | Stable conversation key derived from `source` (or CLI session id) |
| `platform` | Platform string (`"telegram"`, `"cli"`, …) |

Optional opt-in: `side_question_token` (leased from the live session agent).

Handlers **opt in by signature**:

- Legacy `def handler(raw_args: str)` receives **only** the argument string (no identity).
- `def handler(raw_args, *, source, session_id, session_key, platform)` receives declared fields.
- `def handler(raw_args, **kwargs)` receives the full context dict.

Sensitive commands **must** declare `source` (and usually `platform`) and fail closed when
identity is missing or ambiguous. Do not rely on ambient env for authorization.

### `SessionSource` fields used for authorization

From `gateway/session.py` (messaging):

| Field | Use for this plugin |
| --- | --- |
| `platform` | Must be Telegram for Telegram-only auth UX |
| `chat_type` | Require `"dm"` / `"private"` plus trusted owner/host access policy; private chat alone does not establish pairing or authorization |
| `chat_id` | Chat binding; refuse groups/channels |
| `user_id` | Stable owner id for allowlist / admin checks |
| `user_name` | Display only; never sole auth factor |
| `thread_id` | Topic/thread scope when present |
| `profile` | Optional route label; resolve and validate the effective profile through trusted host context before using credentials |
| `role_authorized` | Adapter may grant via role; still require explicit owner policy for credential ops |

Wire-invisible flags such as `delivered_via_upstream_relay` exist for relay trust; do not
treat chat text as proof of identity.

### Pre-handler gates already in Hermes

Before a plugin handler runs, the gateway applies slash-command access policy
(`_check_slash_access` / `policy_for_runner_source`). Built-in `/login` additionally
requires a paired DM and, when admin policy is enabled, `policy.is_admin(user_id)`.

This plugin should **mirror that fail-closed pattern** in its own handler (do not assume
gateway policy alone is enough for credential operations):

1. Refuse when `source` is missing (CLI) unless an explicit non-Telegram path is specified later.
2. Refuse when `chat_type` is not a private DM.
3. Refuse when `user_id` is missing or not an authorized owner for the active profile.
4. Resolve the effective active profile from trusted host context. A missing
   `source.profile` can mean the host's active/default profile; it is not permission
   to use process-global credentials. Reject a mismatch or unresolved profile.
5. Bind each attempt to `(platform, chat_id, user_id, effective_profile, provider)`
   and a unique attempt ID. A route label alone does not isolate credential storage.

### Implications for later tasks

- T011 `security.py` should take `source` / `session_key` / `platform`, not parse Telegram
  payloads from `raw_args`.
- Diagnostic `/subauth` may stay legacy `fn(raw_args)` until auth subcommands ship.
- Live Telegram confirmation that `user_id` / `chat_type` / `profile` are populated as
  expected on a real bot remains an open host-qualification step (see unresolved gate 1b).

## ChatGPT / Codex subscription auth (T008)

Inspected at Hermes `v1.0.4` / `3158e077…`. Provider id: **`openai-codex`**
(aliases `codex`, `openai_codex`). Profile: `plugins/model-providers/openai-codex/`,
`auth_type="oauth_external"`, `api_mode="codex_responses"`,
`base_url="https://chatgpt.com/backend-api/codex"`.

### Source-observed login flows

| Flow | Entry | Suitable for Telegram bot UX? |
| --- | --- | --- |
| Device code (default) | `hermes auth add openai-codex`; `hermes_cli.auth_codex._codex_device_code_login` | **Candidate only** — no host loopback, but plugin adapter and lifecycle tests remain open |
| Browser PKCE | `hermes auth add openai-codex --browser` or `auth.codex_login_flow: browser` | **No for headless/Telegram** — needs OpenAI redirect to host `localhost` (fixed port); use only on a desktop Hermes host |

Device-code UX Hermes prints today:

1. Open `https://auth.openai.com/codex/device`
2. Enter `user_code` from `POST {issuer}/api/accounts/deviceauth/usercode`
3. Host polls `POST {issuer}/api/accounts/deviceauth/token` until approved (403/404 = pending), max **15 minutes**
4. Exchange authorization code at OpenAI token endpoint; persist via Hermes (`_save_codex_tokens` / credential pool)

Issuer: `https://auth.openai.com`. Tokens stay in Hermes `auth.json` / `credential_pool.openai-codex`
(host-owned). Plugin must not invent a second store.

### Public vs private surfaces

| Surface | Stability for this plugin |
| --- | --- |
| CLI: `hermes auth add\|status\|logout\|refresh openai-codex` | Supported operator path |
| Status: `get_codex_auth_status()` | Source observation only. Public support and account scope unproven |
| Runtime: `resolve_codex_runtime_credentials(...)` | Host inference; not for chat replies |
| Step helpers `_codex_request_device_code`, `_codex_poll_authorization_code`, `_codex_exchange_authorization_code`, `_save_codex_tokens` | **Private** (`_`-prefixed). Importable in-process from a loaded plugin but **not a documented plugin API** — may change without notice |

There is **no** first-party messaging command that starts Codex login the way `/login`
starts Nous sign-in. Full `_login_openai_codex` / `hermes auth add` paths are TTY-oriented
(print prompts, optional yes/no import of `~/.codex/auth.json`).

### Candidate Telegram flow (not runtime-qualified)

Source inspection suggests the following design for FR-006/008. It is not an
implemented or qualified plugin flow:

1. Prefer **device code only** (never browser PKCE from Telegram).
2. After T011 authorization (owner + private DM + profile), start a host-owned pending flow.
3. Request a device code on the Hermes host; post **only** the verification URL and
   `user_code` to the paired DM (same class of material as Nous `/login`).
4. Poll on the host until success, expiry (15 min), cancel, or error; reply with
   value-free outcomes (`signed in` / `expired` / `cancelled` / `failed`).
5. Persist through a qualified, profile-scoped Hermes pool operation only after
   the current attempt passes its final commit fence. Private save helpers
   are excluded even on a pinned release. Never write tokens into plugin
   files, logs, or Telegram messages.
6. Status/logout/refresh should call Hermes status/refresh APIs and report redacted
   state only.

**Risk:** private `_codex_*` helpers are not a supported plugin API. The exact
candidate source revision is `3158e0779add50282a6fa69e16e4eb2a26a9a623`;
there are currently **no qualified authentication revisions**. A version floor or
successful import does not establish compatibility. Require exact-revision adapter
contract tests before adding a revision to the compatibility matrix. Unknown,
modified, or unqualified revisions must be rejected before any provider call or
credential access. Require a public messaging-safe API or keep login unavailable.

The inspected `_codex_poll_authorization_code` blocks for up to 15 minutes and has
no cooperative cancellation argument. Cancelling an executor future cannot stop
an already-running helper. The adapter needs a qualified bounded host API
that stops polling and fences token exchange/save when an attempt is cancelled,
expired, replaced, or loses authorization. Never run blocking polling directly on
the gateway event loop. Test pending cancellation, cancellation between exchange
and save, restart, replay, profile mismatch, redaction, and unsupported revisions
with synthetic fixtures before considering T008 complete.

The common gates are recorded in [the auth safety contract](contracts/auth-safety.md).

### Explicitly unsupported (ChatGPT path)

- Browser/`--browser` PKCE from Telegram or headless VPS without a tunnel.
- Shipping access/refresh tokens, authorization codes, or `auth.json` contents in chat.
- Treating OpenAI “Extra Usage” / quota 429s as “signed out” (Hermes classifies login
  429 separately from dead credentials).
- Claiming multi-account pool rotation semantics beyond what Hermes already documents
  (same ChatGPT account in two pool rows shares one token family).

## Claude subscription source research (T009 qualification remains open)

Source-research candidates: Hermes `v1.0.4` at
`3158e0779add50282a6fa69e16e4eb2a26a9a623` and DirectSDK plugin at
`2fadff8773c28cc499e3688fe43e54bec8bbfc87`. No Claude Code CLI revision or
complete remote authentication flow has been qualified for this plugin.
The catalog's `requires_hermes: ">=0.21.4"` is the provider's declared requirement,
not evidence that this Telegram auth adapter works on every matching release.

### Source-observed provider options

| Path | Provider id | Auth shape | Current qualification |
| --- | --- | --- | --- |
| Claude Code DirectSDK | `claude-subscription-directsdk-experimental` | `external_process` through the official Claude CLI | Provider candidate only; Telegram login disabled |
| Built-in Anthropic API | `anthropic` (aliases include `claude`, `claude-oauth`, `claude-code`) | Host API key or token | Not a substitute for qualified subscription login; secrets cannot be entered through Telegram |
| Hermes Anthropic PKCE | `hermes auth add anthropic` | Browser URL followed by pasted authorization code | Excluded from Telegram commands under FR-006 |
| `claude setup-token` | Claude Code interactive flow | TTY/token-producing path | Excluded from Telegram commands |

### Remote completion is unresolved

`claude auth login` may open a loopback callback listener on the Hermes host.
The browser opened from a Telegram DM normally runs on a different machine; its
`localhost` is not the Hermes host. A `BROWSER` capture helper or scraped URL only
captures initiation instructions and does not solve callback delivery.
Claude's documented remote fallback shows a code in the browser for pasting into
the terminal. This plugin prohibits transporting that code through Telegram.
See [Claude's remote-login troubleshooting](https://code.claude.com/docs/en/troubleshoot-install#oauth-login-fails-in-wsl2-ssh-or-containers).

Therefore, **URL-only Claude initiation is unavailable**, even when URL capture
works. T009 requires an exact Claude CLI version and a provider-supported
non-Telegram completion transport, with validated callback state/PKCE and attempt
binding, proven on a separate browser and disposable remote host. Do not invent a
redirect URI, rewrite provider URLs, or collect callbacks/codes in chat. If no
supported completion transport meets these constraints, keep initiation disabled
and offer host-login instructions. Any future host-auth status command still
requires the same authorized credential scope; `/subauth status` currently returns
only a fixed diagnostic message.

### Mandatory credential target resolution

The host's existing provider owns credentials; the Telegram plugin owns none.
Before any sensitive operation:

1. Resolve the effective Hermes profile from trusted host context and authorize
   the stable actor in its private chat. A route/profile label is not storage isolation.
2. Resolve the provider's effective host-owned credential target, including the
   active pool row. A pool row can take precedence over configured directories;
   login to one directory while inference uses another row is not acceptable.
3. When a directory-backed target is supported, require an explicit isolated
   directory configured for that profile and pass the same resolved directory to
   login, status, logout, model discovery/refresh, and inference. It is not optional.
4. Reject shared/default service-user directories and paths that resolve through
   symlinks to shared storage. Reject an inherited `CLAUDE_CODE_OAUTH_TOKEN` or
   conflicting pool selection that would override the intended target. Token-backed
   rows without a qualified login mapping must remain unsupported.
5. Use the provider's `isolate_profile_logins` policy where qualified, but still
   verify the effective target. Missing isolation support or ambiguous precedence
   is a denial, not permission to fall back to the service user's login.
6. Never change process-global environment or copy credential files between profiles.

The pinned [provider settings and pool documentation](https://github.com/NousResearch/hermes-official-plugins/blob/2fadff8773c28cc499e3688fe43e54bec8bbfc87/claude-subscription-directsdk/README.md)
describe pool/config-directory/token precedence and shared-login fallback. T010
must qualify these rules for the chosen host, provider, and CLI revisions before
any auth or status operation can use them.

### Completion must belong to the new attempt

Polling `setup_status()` or `claude auth status` until `logged_in` is true is not
proof of new authentication. It may report an older login or an unrelated attempt.
Never report `signed in` for a pending attempt solely because a readiness probe is true.

Require the specific host-owned login operation's successful result, correlated
with its attempt/process handle, provider, effective profile, actor/chat, and
expected credential target. Confirm that target through the qualified host API.
A pre-existing login can produce a separate `already signed in` result without
starting an attempt. If the CLI/API cannot establish completion correlation,
initiation remains disabled. Process exit, cancellation, expiry, and late writes
must obey [the auth safety contract](contracts/auth-safety.md).

### Required Claude qualification scenarios

- Separate-browser remote sign-in completes through a supported non-Telegram
  transport; callback delivery and state validation are demonstrated, not inferred
  from URL capture.
- Existing valid login plus failed or pending new login never reports new success.
- Concurrent/out-of-band login never completes the wrong attempt.
- Inherited token, shared/default directory, symlink escape, wrong profile, and
  conflicting pool row are denied before credential access.
- Two isolated profiles prove identical target resolution for login, status,
  logout, refresh, and inference, with no cross-profile credential change.
- Cancel, timeout, restart, replacement, and late callbacks cannot save credentials
  or report success for a terminated attempt.
- No auth code, setup token, password, callback secret, or provider token enters
  Telegram, logs, exceptions, or test artifacts.

## Unresolved Implementation Gates

1. T007 source inventory is complete; identity/effective-profile runtime tests and
   private-Telegram acceptance remain open. No authentication host is qualified.
2. T008 remains open: qualify the exact-revision Codex adapter, including bounded
   cancellation, token-save fencing, scoped persistence, and fail-closed mismatch handling.
3. T009 remains open: pin the Claude CLI and prove supported remote completion,
   mandatory credential-target isolation, and attempt-correlated success. URL
   capture and readiness polling alone cannot satisfy this gate.
4. T010 remains open: qualify host-owned pool/directory/token precedence,
   cross-profile isolation, and model-refresh failure recovery.
5. Lifecycle implementation, restart semantics, live private-Telegram tests, and
   two-profile acceptance remain open before credential-bearing commands ship.

Identity, ChatGPT, and Claude source inventories are complete research only. No
live OAuth or callback transport was qualified. No credential-bearing command is
enabled. See [verification](../../docs/verification.md) and the unchecked
[acceptance criteria](checklists/acceptance.md).

## Native contract probe, 2026-12-16

[Reproduction and results](../../docs/verification.md#native-compatibility-probes-on-hermes-v104)
cover discovery, dispatch, provider hooks and offline CLI behavior. T008 and
T010 remain open. The documented [provider extension points](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/apps/docs/content/en/developer-guide/model-provider-plugin.md#L283-L287)
exist on the base class but the bundled ChatGPT profile does not implement
them. The CLI owns the credential write. The dashboard worker also commits
inside its own session lock without a plugin authorization callback. Neither
supplies a verified way to recheck the Telegram binding at the point of saving.
Do not automate terminal prompts, reuse dashboard credentials, call private
helpers or write the host store. Repeat the probes on future stable releases.

## Dashboard as a candidate for ChatGPT device login

T031 tested the [dashboard OAuth routes](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/web_routers/oauth.py#L250-L294)
on the pinned host. The dashboard checks cancellation under its save lock,
but the worker has no Telegram owner reauthorization step. A client can stop
observing an attempt while the worker still commits it. The device flow is
therefore unsuitable for the native-only plugin under the current contract.
See [results and reproduction](../../docs/verification.md#dashboard-oauth-on-hermes-v104).
T008, T010, T014, T025 and live acceptance remain open.

## Provider extension qualification

T032 compared an override of openai-codex with a distinct synthetic provider
on Hermes v1.0.4. [Reproduction and findings](../../docs/verification.md#provider-extension-on-hermes-v104)
show the difference between registering callbacks and receiving a native grant.
The plugin can guard a directly invoked synthetic save. The tested dashboard and
delegated CLI paths save independently. Keep the extension test-only. Revisit
when a supported API can bind the native login attempt to a conditional save
on the same host-owned target used for inference. The production plugin stays
a single command plugin and must not replace the user's provider.

## Provider-owned ChatGPT sign-in

T033 found a candidate for self-hosted installations. Evaluate the
[OpenAI open-source preview](https://developers.openai.com/siwc/token-sharing-open-source)
under a separate Hermes provider ID. Check [eligibility](https://developers.openai.com/siwc/quickstart)
for each deployment before enabling it. Keep the Telegram menu in the command
plugin. Leave bundled Codex credentials and callbacks alone. Hermes has
[special handling for Codex refresh](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/agent/credential_pool.py#L1628-L1643).

1. Follow [registration and sign-in](https://developers.openai.com/siwc/token-sharing-open-source/sign-in).
   Use dynamic registration, a stable opaque host identifier, PKCE S256,
   state and nonce. Validate the ID token signature, issuer, expiry, audience,
   nonce and subject against the registration and intended account. Keep the
   issued client ID per registration. Require `chatgpt.tokens.use.direct` for
   plan use. Do not borrow the Codex device flow or its client ID.
2. The callback at `http://127.0.0.1:<port>/auth/callback` reaches the browser's
   machine. A phone browser cannot complete that callback on a remote gateway.
   Prototype sign-in beside the browser first. For a [self-hosted VM](https://developers.openai.com/siwc/token-sharing-open-source/self-hosted-vms),
   qualify a secure transfer of one registration for the same tool, user and
   workspace. Keep the VM's own host ID and give it sole refresh ownership.
   Never send codes, callback URLs or credentials through Telegram.
3. Bind completion to the initiating owner, profile, account and unexpired
   attempt. Reject cancelled or replayed completions before saving. Use the
   native Hermes pool as the sole persistent grant store. The
   [storage probe](../../docs/verification.md#provider-owned-storage-on-hermes-v104)
   reproduced root grant inheritance. Require independently isolated homes
   and OS identities for mutually untrusted users until isolation is proven.
   A distinct provider key alone cannot enforce access control.
4. Verify [session rotation and revocation](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions)
   with the issued client ID, including concurrent refresh and confirmed
   logout. Verify [inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference)
   through Hermes using the intended account on the OpenAI Responses endpoint
   with streaming enabled and storage disabled. Require a completed response,
   model refresh and unchanged current selection.

No supported phone-only handoff was established. Host-assisted login remains
a candidate pending live qualification. T008, T010 and T014 stay open.

### Why the generic PKCE helper needs a provider-owned callback

On first registration OpenAI expects `dynamic_agent_client` at authorization
and the newly issued `client_id` from the callback at token exchange.
Hermes v1.0.4 [passes only the code into exchange](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/auth_oauth_pkce_plugin.py#L500-L522)
and [saves the configured client ID](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/auth_oauth_pkce_plugin.py#L689-L693).
Configuring the generic handler with the bootstrap ID would lose that
distinction. Exercise a provider-owned callback and exchange through the
public auth handler before adding a live flow. Reject a missing issued ID
on first registration or a changed ID on reauthorization. Test that neither
case writes to the native pool.

### First registration experiment

T034 exercises the public provider auth handler with a loopback callback
and a simulated issuer. The first successful exchange uses the issued ID.
The native pool retains the validated identity and grant. A second add is
rejected to avoid replacing a registration. See the [test matrix and live procedure](../../docs/verification.md#provider-owned-callback-and-exchange).
The experiment leaves returning-account validation and remote handoff open.

### Telegram owner and remote browser

Hermes v1.0.4 forwards SessionSource to the slash handler and binds ask_choice
to Telegram clarify prompts. The adapter checks the tapped message and actor.
Only the configured owner in a private chat can start an operation. The
[qualification path](../../docs/verification.md#telegram-and-hermes-inference)
keeps the issued grant on the gateway. SSH forwards only the loopback browser
callback. This is an experimental integration, distinct from the [OpenAI VM
transfer procedure](https://developers.openai.com/siwc/token-sharing-open-source/self-hosted-vms).
Older gateways without the tested command context and picker remain disabled.

## Native device authorization

The [pinned Hermes CLI](https://github.com/NousResearch/hermes-agent/blob/3158e0779add50282a6fa69e16e4eb2a26a9a623/hermes_cli/auth_commands.py)
can activate the first provider on add. A disposable native home contains
that side effect and any late credential writes. The gateway uses its own
native credential pool after reauthorization. The CLI owns polling and
exchange. Unlike the browser registration path this targets the bundled
Codex provider. A device user code is visible to Telegram and the owner's
linked clients. This limits the preview to an explicitly opted-in private bot.

## Telegram presentation

[Rich message buttons](https://core.telegram.org/bots/api#richmessagebutton)
can copy text or open a URL within the content. This leaves the separate
reply markup available for a temporary Cancel keyboard. The pinned Hermes
Telegram adapter uses the Python Telegram Bot raw API request interface
for rich sends and edits. A normal plugin choice prompt uses Hermes'
numbered clarification UI and cannot render these controls.

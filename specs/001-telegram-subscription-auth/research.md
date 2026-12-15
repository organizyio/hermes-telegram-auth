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
| Status: `get_codex_auth_status()` | Usable for redacted `/subauth status` once auth ships |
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
   the current attempt passes its final commit fence. Whether the inspected save
   helpers satisfy that requirement is still open. Never write tokens into plugin
   files, logs, or Telegram messages.
6. Status/logout/refresh should call Hermes status/refresh APIs and report redacted
   state only.

**Risk:** private `_codex_*` helpers are not a supported plugin API. The exact
candidate source revision is `3158e0779add50282a6fa69e16e4eb2a26a9a623`;
there are currently **no qualified authentication revisions**. A version floor or
successful import does not establish compatibility. Require exact-revision adapter
contract tests before adding a revision to the compatibility matrix. Unknown,
modified, or unqualified revisions must be rejected before any provider call or
credential access. Prefer a public upstream messaging-safe API when available.

The inspected `_codex_poll_authorization_code` blocks for up to 15 minutes and has
no cooperative cancellation argument. Cancelling an executor future cannot stop
an already-running helper. The adapter needs a qualified bounded worker/host API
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

## Unresolved Implementation Gates

1. Identity source inventory is complete at the exact research revision. Runtime
   caller identity and effective-profile resolution still need contract tests and
   private-Telegram acceptance; loader success alone is insufficient.
2. T008 remains open: no public messaging-safe Codex auth API or private adapter
   has been qualified. Prove cancellation, scope, persistence, and exact-revision
   rejection before enabling the candidate device flow.
3. T009 remains open: independently establish Claude auth and callback feasibility.
4. T010 remains open: qualify host-owned credential scope, isolation, concurrency,
   model-refresh failure recovery, and restart behavior.

Identity and ChatGPT findings are source research, not a live OAuth run. No
credential-bearing command is enabled. See [verification](../../docs/verification.md)
for the distinction between scaffold checks and provider qualification.

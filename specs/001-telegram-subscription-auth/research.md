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

## Unresolved Implementation Gates

1. ~~Pin a Hermes release and source commit, then document command identity interfaces.~~
   **Source inventory complete at `v1.0.4` / `3158e077…`; runtime qualification is open.** Remaining:
   1b. Live private-Telegram run on a host at that pin confirming `SessionSource` fields
   and slash access policy for the configured owner.
2. Identify public supported auth APIs for ChatGPT and Claude separately. Verify
   whether device/browser verification is supported without callbacks or secrets
   being transported through chat. If not, keep that provider unavailable.
3. Verify host credential storage scope, cancellation, expiry, and concurrency.
4. Identify the supported provider-model refresh API and failure/recovery semantics.
5. Establish restart semantics for pending flows; choose host-owned state where
   possible. Do not persist credential-bearing state in plugin-owned files.

No authentication runtime is qualified by this source inspection. The identity
dispatch contract above still needs runtime and authorization evidence. The real-host doctor result is recorded separately
in `docs/verification.md`.

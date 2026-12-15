# Research and Decisions

## Selected

- Repository and manifest name: `hermes-telegram-auth`.
- Shape: native general command plugin, flat `plugin.yaml` + `register(ctx)` root.
- Initial command: `/subauth`, avoiding collisions with built-in `/model` or auth commands.
- Planning: upstream Spec Kit v1.5.1, Codex integration, no fork or shared preset yet.
- Initial implemented slice: constant public diagnostics; no provider calls/storage.

Reference: https://hermesagent.com/docs/developer-guide/plugins
The documented registration seam is `ctx.register_command(name, handler, description)`.
Calling-session identity is transport context and must be explicitly authorized.

## Hermes host pin (T007)

| Field | Value |
| --- | --- |
| Release tag | `v1.0.4` |
| Annotated tag object | `1afa1d5329a971289fd52f00210d4b4b98e85da6` |
| Source commit | `3158e0779add50282a6fa69e16e4eb2a26a9a623` |
| Upstream | https://github.com/NousResearch/hermes-agent |
| Evidence basis | Public release tag + source tree inspection (not a live Telegram run on this agent host) |

Earlier pilot doctor notes in `docs/verification.md` used a separate development checkout
(`a6d60eda2aa6d0bf59189a79647ca8e35600a141`). That remains a loader observation only.
**Minimum supported host for identity-aware command work is Hermes `v1.0.4`
(`3158e077…`).** Re-run `hermes plugins doctor` against that pin before enabling
credential-bearing commands.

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
| `chat_type` | Private chat gate: treat `"dm"` / `"private"` as paired DM (same pattern as built-in `/login`) |
| `chat_id` | Chat binding; refuse groups/channels |
| `user_id` | Stable owner id for allowlist / admin checks |
| `user_name` | Display only; never sole auth factor |
| `thread_id` | Topic/thread scope when present |
| `profile` | Multiplex profile namespace (active Hermes profile binding) |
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
4. Bind any pending auth flow to `(platform, chat_id, user_id, profile)` — same key shape
   `/login` uses for in-flight attempts.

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

### Supported login flows

| Flow | Entry | Suitable for Telegram bot UX? |
| --- | --- | --- |
| Device code (default) | `hermes auth add openai-codex`; `hermes_cli.auth_codex._codex_device_code_login` | **Yes, in principle** — user opens a URL and enters a short code; no host loopback |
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

### Telegram-safe approach (qualified)

For FR-006/008 without putting secrets in chat:

1. Prefer **device code only** (never browser PKCE from Telegram).
2. After T011 authorization (owner + private DM + profile), start a host-owned pending flow.
3. Request a device code on the Hermes host; post **only** the verification URL and
   `user_code` to the paired DM (same class of material as Nous `/login`).
4. Poll on the host until success, expiry (15 min), cancel, or error; reply with
   value-free outcomes (`signed in` / `expired` / `cancelled` / `failed`).
5. Persist through Hermes pool/save helpers — never write tokens into plugin files,
   logs, or Telegram messages.
6. Status/logout/refresh should call Hermes status/refresh APIs and report redacted
   state only.

**Risk:** relying on private `_codex_*` helpers couples the plugin to Hermes internals.
Mitigations: pin Hermes `v1.0.4+`, wrap imports behind a thin adapter, and keep the
provider unavailable if imports fail. Prefer upstreaming a messaging-safe Codex login
hook later rather than scraping CLI stdout.

### Explicitly unsupported (ChatGPT path)

- Browser/`--browser` PKCE from Telegram or headless VPS without a tunnel.
- Shipping access/refresh tokens, authorization codes, or `auth.json` contents in chat.
- Treating OpenAI “Extra Usage” / quota 429s as “signed out” (Hermes classifies login
  429 separately from dead credentials).
- Claiming multi-account pool rotation semantics beyond what Hermes already documents
  (same ChatGPT account in two pool rows shares one token family).

## Claude subscription auth (T009)

Inspected against Hermes `v1.0.4` / `3158e077…` plus the official catalog plugin
`claude-subscription-directsdk` (catalog pin `2fadff8773c28cc499e3688fe43e54bec8bbfc87`,
`requires_hermes: ">=0.21.4"`).

### Provider options

| Path | Provider id | Auth shape | Telegram login without secrets? |
| --- | --- | --- | --- |
| Claude Code DirectSDK (recommended subscription) | `claude-subscription-directsdk-experimental` | `external_process` → `claude` CLI | **Partial** — start/relay `claude auth login`; post **URL only** if captured; never paste tokens. Completion via `claude auth status` / plugin `setup_status` |
| Built-in Anthropic API | `anthropic` (aliases `claude`, `claude-oauth`, `claude-code`) | `auth_type="api_key"` with `ANTHROPIC_API_KEY` / `ANTHROPIC_TOKEN` / `CLAUDE_CODE_OAUTH_TOKEN` | API keys: **no** (secrets). Env token already on host: status-only from Telegram |
| Hermes Anthropic PKCE | `hermes auth add anthropic` → `run_hermes_oauth_login_pure` | Browser authorize URL, then **paste authorization code** into Hermes | **No** for this plugin’s FR — authorization codes are secrets; must not travel through Telegram |
| `claude setup-token` | Feeds `CLAUDE_CODE_OAUTH_TOKEN` / Claude Code creds | Interactive TTY (`subprocess` inherits stdio) | **No** from Telegram |

### DirectSDK (subscription) details

- Install: `hermes plugins install claude-subscription-directsdk` (official catalog).
- Binary: `claude` (override `CLAUDE_SUBSCRIPTION_DIRECTSDK_COMMAND`); missing CLI → install hint, provider still listed.
- Login Hermes expects: `claude auth login` (and optional `CLAUDE_CONFIG_DIR=<dir> claude auth login` for pool rows).
- Status: plugin `setup_status()` → `{available, logged_in, plan, detail, login_command}` from `claude auth status` (no inference).
- Credentials: owned by Claude Code / Hermes credential pool for that provider — **not** this Telegram plugin’s files.
- Catalog pin requires Hermes `>=0.21.4`; our research host pin is `v1.0.4` (newer). Re-check catalog `requires_hermes` before release notes.

### Telegram-safe approach (qualified)

1. Require DirectSDK (or document host already logged-in Claude Code) before offering Claude login UX.
2. After T011 gates, spawn `claude auth login` on the Hermes host as the Hermes service user (optional `CLAUDE_CONFIG_DIR` for a dedicated login dir).
3. Capture a browser/verification **URL** from CLI stdout or a recorded `BROWSER` helper (same idea as Hermes Desktop external-process sign-in). Post **only the URL** to the paired admin DM.
4. Do **not** ask the user to paste authorization codes, setup tokens, or OAuth tokens into Telegram.
5. Poll `setup_status` / `claude auth status` until logged in, timeout, or cancel; reply value-free.
6. If URL capture is unreliable on a given Claude Code version, keep Claude **login unavailable** from Telegram and tell the operator to run `claude auth login` on the host, then use `/subauth status`.

### Explicitly unsupported (Claude path)

- Relaying Hermes Anthropic PKCE “paste code” through Telegram.
- Running `claude setup-token` through Telegram or echoing `sk-ant-oat…` tokens.
- Treating Console API keys as Claude Pro/Max subscription auth.
- Claiming DirectSDK works without a working `claude` binary on the Hermes host.

## Unresolved Implementation Gates

1. ~~Pin a Hermes release and source commit, then document command identity interfaces.~~
   **Done for API contract at `v1.0.4` / `3158e077…`.** Remaining:
   1b. Live private-Telegram run on a host at that pin confirming `SessionSource` fields
   and slash access policy for the configured owner.
2. ~~Identify public supported auth APIs for ChatGPT … without secrets in chat.~~
   **Done for ChatGPT/`openai-codex` device-code path.** Remaining:
   2b. Prototype adapter against private `_codex_*` helpers on a disposable `HERMES_HOME`
   (no production tokens in CI); decide ship-behind-adapter vs wait for upstream public API.
3. ~~Identify public supported auth APIs for Claude … without secrets in chat.~~
   **Done (see Claude section).** Remaining:
   3b. On a disposable host with Claude Code installed, prove URL capture for
   `claude auth login` + status poll without putting codes/tokens in chat; otherwise ship
   status-only + host-login instructions for Claude.
4. Verify host credential storage scope, cancellation, expiry, and concurrency
   (Codex 15-minute device poll + Claude CLI login lifetime + Hermes pools — still needs
   explicit T010 write-up).
5. Identify the supported provider-model refresh API and failure/recovery semantics.
6. Establish restart semantics for pending flows; choose host-owned state where
   possible. Do not persist credential-bearing state in plugin-owned files.

Identity + ChatGPT device-code + Claude DirectSDK/PKCE findings are from the pinned Hermes
tree and published official-plugin sources, not from a live OAuth run in this environment.
The real-host doctor result is recorded separately in `docs/verification.md`.

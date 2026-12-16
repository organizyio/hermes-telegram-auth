# Feature Specification: Telegram Subscription Authentication

**Feature**: `001-telegram-subscription-auth` | **Created**: 2026-12-16
**Status**: Single-owner ChatGPT preview. Claude and broader account management remain planned.
**Input**: Build a standalone Hermes general plugin that exposes Telegram commands
for existing ChatGPT/Claude subscription providers and model refresh.

## User Scenarios & Testing

### User Story 1 — Inspect plugin readiness (Priority: P1)

A user can discover the command and see truthful implementation status without
exposing credentials or invoking provider code.

**Independent test**: Load the plugin with a recording context; invoke help/status.

**Acceptance scenarios**:

1. Given a compatible host, registration adds exactly one `subauth` command.
2. Given `/subauth status`, the current scaffold reports authentication unavailable.
3. Given unknown or sensitive-looking input, the response contains no echoed input
   and no authentication action occurs.

### User Story 2 — Authenticate a subscription provider (Priority: P2, ChatGPT preview)

An authorized owner in a private Telegram chat initiates a supported ChatGPT or
Claude authentication flow through existing Hermes provider APIs.

**Independent test**: In two isolated Hermes profiles, complete a simulated flow
and prove caller binding, cancellation, expiry, and credential isolation.

**Acceptance scenarios**:

1. Authorized private-chat initiation returns only the provider-approved public
   verification instructions, never credentials or callback secrets.
2. A missing identity, unauthorized user, group chat, or different profile cannot
   start, poll, complete, cancel, or inspect a sensitive flow.
3. Expired/cancelled flows cannot complete; duplicate completions have no effect.
4. Unsupported provider flows fail with a bounded explanation and no writes.
5. An existing or concurrent login cannot complete an unrelated pending attempt.
6. Claude initiation stays unavailable until a supported non-Telegram callback
   transport completes on the exact candidate host/provider/CLI revisions.

### User Story 3 — Refresh available models (Priority: P3, ChatGPT preview)

After successful authentication, the plugin refreshes the provider's model list
automatically. The owner can also retry from Telegram.

**Independent test**: Stub the host refresh API and assert profile/provider scope;
then qualify against the chosen host release.

**Acceptance scenarios**:

1. Refresh updates only the chosen provider in the active authorized profile.
2. Timeout/failure leaves the prior usable model configuration intact.
3. Responses and logs contain no provider secrets.

### User Story 4 — Manage multiple accounts (planned after core ChatGPT)

An owner can list, add, name, select, reauthenticate and disconnect individual
accounts within a provider. Hermes owns their credentials and inference routing.

**Independent test**: In each of two profiles, add two accounts. Select one,
simulate unavailability, reorder the pool during a confirmation, and disconnect
the last account. Check the actual identity used for inference after each change.

**Acceptance scenarios**:

1. A stale selection never modifies the account now occupying its former index.
2. Without opt-in, only the selected account may serve requests. With opt-in,
   only permitted accounts in that profile and provider may serve requests.
3. If Hermes cannot enforce these choices, report the native behavior and disable
   unsupported controls. Never describe a preference as an account lock.

## Requirements

- **FR-001**: Install from a flat root with `plugin.yaml` and `register(ctx)`.
- **FR-002**: Remain a general command plugin; reuse existing host providers.
- **FR-003**: Provide truthful help/status; never reflect raw command input.
- **FR-004**: Authorize sensitive actions using trusted host caller identity and
  private-chat context. Missing/ambiguous context fails closed.
- **FR-005**: Bind every pending flow to a unique attempt ID, effective profile,
  authorized actor, chat, provider, and resolved host-owned credential target. Use
  the same isolated target for login, status, logout, refresh, and inference; deny
  shared defaults, ambiguous scope, or credential overrides.
- **FR-006**: Keep credentials in host-owned storage. Never accept passwords,
  tokens, or raw OAuth callback URLs through Telegram commands.
- **FR-007**: Bound flow lifetime, polling, retries, concurrency, and cancellation.
  Correlate completion with the specific host-owned operation; status readiness
  alone is insufficient. Terminated attempts cannot make late credential writes.
- **FR-008**: Use only behaviorally qualified exact host/provider/CLI revisions
  and adapters; unsupported or modified revisions fail before provider calls or
  credential access. Claude remote initiation also requires a qualified supported
  non-Telegram callback transport; capturing a URL is insufficient.
- **FR-009**: Redact sensitive data from replies, logs, exceptions, and fixtures.
- **FR-010**: Document compatibility and actual verification before release.
- **FR-011**: Offer slash commands and inline buttons with equivalent checks.
  Reauthorize each callback. Reject stale, replayed or misdirected actions.
- **FR-012**: Login, model refresh and confirmed sign-out preserve model and
  provider selection. Warn before disconnecting the active account. Disconnect
  only the confirmed target. Never silently switch to another subscription.
- **FR-013**: Distinguish successful login from successful model discovery. On
  timeout, stale data or failure, preserve the prior usable list and offer retry.
- **FR-014**: Scope account actions and opt-in fallback to the provider and
  effective profile. Use only existing supported public Hermes capabilities.

## Edge Cases

Replayed updates; simultaneous flows; provider denial; expired authorization;
missing caller context; shared/group chat; profile switches; host restart; provider
API drift; network failure; partial refresh; and secrets in user-supplied input.

## Success Criteria

- **SC-001**: Diagnostic registration and non-echo tests pass without a provider.
- **SC-002**: Every unauthorized-context scenario causes zero credential writes
  and zero credential reads or provider-auth calls in automated tests.
- **SC-003**: Two-profile tests demonstrate no cross-profile flow or credential access.
- **SC-004**: Supported-provider success/cancel/expiry/error paths pass on a pinned
  Hermes release, with no secrets in captured output.
- **SC-005**: Each provider is enabled only after a qualified end-to-end flow;
  unqualified flows remain explicitly unavailable.
- **SC-006**: The [release checklist](checklists/acceptance.md) passes for every
  capability claimed in the release. A missing mandatory capability blocks it.

## Scope and Assumptions

Only the diagnostic slice is shipped now. Provider API compatibility, exact
supported flows, and trusted identity delivery are research gates, recorded in
`research.md`. No existing subscription is assumed to permit an arbitrary flow.
Use existing profiles only. Exclude onboarding, provisioning, permissions
management, separate workers or services, billing, new providers and Mini Apps.
No private API adapters, host forks or second credential store.

## Phone approval preview

In an isolated single-owner default home, allow the owner to initiate
native ChatGPT device login, check status, cancel and request one inference
via commands or inline choices. The sole outbound challenge is the native
user verification code and a fixed OpenAI URL in the private owner DM.
No inbound codes, callback links, token material or shell input are accepted.

## Rich Telegram controls

Use structured Telegram rich blocks in native CLI mode. The owner opens
ChatGPT with a labeled button. Claude remains visibly unavailable. Copy
the device code locally with a native clipboard button. Show Cancel on the
reply keyboard only while the attempt is pending. Remove the challenge and
keyboard after completion, expiry or cancellation. Support manual catalog
refresh and a quota-labeled connection test without changing models.

## Telegram UX requirements

Use the [interaction contract](contracts/telegram-ui.md) and [acceptance checklist](checklists/ux.md).

| ID | Journey | Expected behavior |
| --- | --- | --- |
| UX-001 | [Subscriptions](../../docs/ux/flows/subscriptions.md) | Open the private dashboard and dismiss it without signing out. |
| UX-002 | [Provider selection](../../docs/ux/flows/claude-login.md) | Offer ChatGPT and keep Claude visibly disabled. |
| UX-003 | [Device approval](../../docs/ux/flows/chatgpt-login.md) | Complete phone approval through the native CLI without SSH. |
| UX-004 | [Clipboard](../../docs/ux/flows/device-authorization.md) | Copy only the public challenge locally and open the fixed OpenAI URL. |
| UX-005 | [Cancellation](../../docs/ux/flows/device-authorization.md) | Cancel via the keyboard or command and prevent late commits. |
| UX-006 | [Completion](../../docs/ux/flows/chatgpt-login.md) | Automatically return to the account and attempt prompt and keyboard cleanup. |
| UX-007 | [Model discovery](../../docs/ux/flows/model-refresh.md) | Refresh without changing selection and distinguish fallback results. |
| UX-008 | [Inference](../../docs/ux/flows/connection-test.md) | Disclose quota and require completed nonempty output. |
| UX-009 | [Recovery](../../docs/ux/states/errors.md) | Reject stale actions and allow a fresh dashboard. |
| UX-010 | [Account lifecycle](../../docs/ux/flows/account-management.md) | Keep switching and logout unavailable until separately qualified. |

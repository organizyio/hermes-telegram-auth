# Feature Specification: Telegram Subscription Authentication

**Feature**: `001-telegram-subscription-auth` | **Created**: 2026-12-16
**Status**: Draft for provider integration; diagnostic slice implemented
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

### User Story 2 — Authenticate a subscription provider (Priority: P2, planned)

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

### User Story 3 — Refresh available models (Priority: P3, planned)

After authentication, an authorized owner refreshes the existing provider's model
availability without affecting another profile or inventing a new model provider.

**Independent test**: Stub the host refresh API and assert profile/provider scope;
then qualify against the chosen host release.

**Acceptance scenarios**:

1. Refresh updates only the chosen provider in the active authorized profile.
2. Timeout/failure leaves the prior usable model configuration intact.
3. Responses and logs contain no provider secrets.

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

## Edge Cases

Replayed updates; simultaneous flows; provider denial; expired authorization;
missing caller context; shared/group chat; profile switches; host restart; provider
API drift; network failure; partial refresh; and secrets in user-supplied input.

## Success Criteria

- **SC-001**: Diagnostic registration and non-echo tests pass without a provider.
- **SC-002**: Every unauthorized-context scenario causes zero credential writes
  and zero provider-auth calls in automated tests.
- **SC-003**: Two-profile tests demonstrate no cross-profile flow or credential access.
- **SC-004**: Supported-provider success/cancel/expiry/error paths pass on a pinned
  Hermes release, with no secrets in captured output.
- **SC-005**: Each provider is enabled only after a qualified end-to-end flow;
  unqualified flows remain explicitly unavailable.

## Scope and Assumptions

Only the diagnostic slice is shipped now. Provider API compatibility, exact
supported flows, and trusted identity delivery are research gates, recorded in
`research.md`. No existing subscription is assumed to permit an arbitrary flow.
No billing, model-provider implementation, Mini App UI, or fleet management is included.

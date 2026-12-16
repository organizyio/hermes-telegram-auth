# Implementation Plan: Telegram Subscription Authentication

**Feature**: `001-telegram-subscription-auth` | **Date**: 2026-12-16
**Spec**: [spec.md](spec.md)
**Status**: Single-owner ChatGPT preview implemented. See the [Telegram UI contract](contracts/telegram-ui.md).

## Summary

Ship a standalone native command plugin, initially limited to inert diagnostics.
Qualify host identity, provider auth, and model-refresh seams before implementing
any credential-bearing operation. Maintain one feature packet and task list.

## Technical Context

- Language: Python 3.11+; flat root native Hermes plugin.
- Current dependencies/storage: standard library plus host interfaces. No persistent plugin credentials.
- Tests: `unittest`; real-host plugin doctor in a disposable `HERMES_HOME`.
- Planned host coupling: supported public command registration and host-owned
  ChatGPT/Claude provider/auth/model APIs; exact revisions and behavioral qualification
  are gates in [the auth safety contract](contracts/auth-safety.md).
- Target: Hermes CLI/gateway, with sensitive actions restricted to authorized
  private Telegram contexts.
- Constraints: no credentials in chat; no replacement provider stack; no profile
  traversal; no provider calls from diagnostics.

## Constitution Check

Public contract and maturity are documented. Feature intent and acceptance criteria
are canonical in this packet. The diagnostic slice is independently tested.
Provider qualification, authorization, and credential isolation remain required
before sensitive operations can be marked complete.

## Delivery and ownership

1. Integration reconciles the tooling and research branches. Keep one native
   plugin root with `plugin.yaml` and `register(ctx)` in `__init__.py`.
2. Compatibility qualifies the latest stable Hermes revision in a disposable
   home. Use public interfaces only. Evaluate Claude separately in parallel.
3. Security builds owner and profile validation and a bounded attempt lifecycle.
   Telegram adds commands and inline buttons against the same contracts.
   Independent QA checks denial, replay, restart and late writes with synthetic
   fixtures. No sensitive operation can run until its public host API passes.
4. **v0.1.0** requires ChatGPT login, status, cancellation, confirmed logout,
   automatic and manual model refresh, and real private Telegram acceptance.
   Validate actual inference and two profiles. Record any missing capability
   and withhold the release until all core checks pass.
5. **v0.2.0** targets account management and opt-in fallback. Require native
   enforcement of selection and account scope before exposing controls.
6. **v1.0.0** targets Claude remote completion and cross-provider regression.
   Require a supported channel outside Telegram for secrets and evidence of
   success tied to the exact login attempt.

## Verification

Run `make check`, `make lint`, and pinned Hermes integration checks on pull
requests. Check for new stable releases daily. A new version starts unqualified.
Record exact revisions, tests, unsupported capabilities and recovery steps
before updating compatibility claims. Run [live acceptance](checklists/acceptance.md)
for each release candidate with owner consent. Keep secrets out of CI and evidence.

## First registration qualification

Run a provider-owned first registration outside Telegram in a disposable
Hermes home. Exercise the browser callback, grant validation, native pool
save and selection against a local identity server before operator-approved
live qualification. Require a completed streaming response and record
revocation separately. Only the simulator may run on CI. The experiment
does not enable production commands or change the bundled provider.

## Owner Telegram integration

Bind the one configured owner to an isolated default home and opaque host ID.
Carry Hermes session context into a bounded background sign-in. Reauthorize
before save and allow cancellation while the browser or token exchange is
pending. Restrict the inference check to a fixed prompt with the selected native
grant. Use the native picker and Telegram callback authority. Exercise the
same flow with an isolated bot before enabling any production gateway.

## Native CLI path

Opt in per gateway process. Run the pinned Hermes CLI with fixed arguments
and a fresh native home per attempt. Keep CLI output private and extract
only the expected device prompt. Kill the child on cancellation or expiry.
After exit, check the unique native row, owner, target and empty destination
before adding it to the host pool. Use Hermes discovery and a scoped
Responses request without changing the user's configured model.

## Rich dashboard

Keep slash authorization in Hermes. Register scoped Telegram callbacks
and the private Cancel text handler through the native plugin factory.
Bind each action to the initiating owner, chat, message and current screen.
Send structured blocks through the existing Telegram application and use
a fresh message when installing or removing a keyboard. Observe the
attempt asynchronously. Recheck native account ownership for catalog
requests and inference. Preserve verified model IDs across fallback results.

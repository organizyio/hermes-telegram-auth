# Implementation Plan: Telegram Subscription Authentication

**Feature**: `001-telegram-subscription-auth` | **Date**: 2026-12-16
**Spec**: [spec.md](spec.md)
**Status**: Diagnostic slice implemented; sensitive features gated on research

## Summary

Ship a standalone native command plugin, initially limited to inert diagnostics.
Qualify host identity, provider auth, and model-refresh seams before implementing
any credential-bearing operation. Maintain one feature packet and task list.

## Technical Context

- Language: Python 3.11+; flat root native Hermes plugin.
- Current dependencies/storage: standard library only; no runtime storage.
- Tests: `unittest`; real-host plugin doctor in a disposable `HERMES_HOME`.
- Planned host coupling: supported public command registration and host-owned
  ChatGPT/Claude provider/auth/model APIs; exact revisions and behavioral qualification
  are gates in [the auth safety contract](contracts/auth-safety.md).
- Target: Hermes CLI/gateway, with sensitive actions restricted to authorized
  private Telegram contexts until other contexts are explicitly qualified.
- Constraints: no credentials in chat; no replacement provider stack; no profile
  traversal; no network or storage operations in the diagnostic slice.

## Constitution Check

Public contract and maturity are documented. Feature intent and acceptance criteria
are canonical in this packet. The diagnostic slice is independently tested.
Provider qualification, authorization, and credential isolation remain required
before sensitive operations can be marked complete.

## Project Structure

```text
plugin.yaml
__init__.py              # public register(ctx) hook
auth_commands.py        # fixed diagnostics now; routing later
tests/test_plugin.py
specs/001-telegram-subscription-auth/
```

Proposed later modules: `security.py`, `chatgpt_auth.py`, `claude_auth.py`,
`models_refresh.py`. Add them only after host seams are verified; do not create
speculative provider implementations.

## Delivery

1. Scaffold: template generation, local constitution, feature packet, diagnostic
   registration, tests, and CI.
2. Qualification: pin Hermes; prove trusted caller context and safe host-owned
   provider APIs. Record exact interfaces and supported flows in `research.md`.
3. Authorization: stable actor/chat/profile binding, private-chat enforcement,
   denial/error tests, and bounded flow lifecycle.
4. Provider flow: integrate one qualified provider, then the second independently.
   Claude requires a supported non-Telegram callback transport, mandatory credential
   target isolation, and attempt-correlated completion; URL capture/status polling
   alone cannot enable it.
   Retain host credential ownership; never introduce a parallel secret store.
5. Model refresh and release: scoped host refresh, recovery tests, two-profile
   tests, real Telegram acceptance, compatibility matrix, and release evidence.

## Verification

`make check` verifies scaffold integrity and diagnostic behavior. Real-host doctor
checks loader compatibility in an isolated home. Full feature acceptance also
requires the scenarios in `checklists/acceptance.md`; loader success alone cannot
satisfy those criteria. Do not record unrun checks as passed.

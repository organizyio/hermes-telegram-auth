# Authentication Safety Contract

All requirements below are planned qualification gates. Current commands remain
inert diagnostics. This document does not certify a working provider adapter.

## Exact compatibility

| Component | Source-research candidate | Qualified authentication revisions |
| --- | --- | --- |
| Hermes host | `3158e0779add50282a6fa69e16e4eb2a26a9a623` (`v1.0.4`) | None |

Match the exact tested source revision, adapter contract, and provider CLI version
before enabling sensitive operations. A semver floor, present symbol, loader pass,
or green scaffold CI does not qualify compatibility. Unknown/modified revisions
and missing or changed interfaces fail before provider calls or credential access.
Add future compatible revisions only with linked behavioral evidence; never imply
that every newer release is supported.

## Effective profile and credential scope

Resolve owner, private chat, and effective profile from trusted host context.
An optional route label is not a credential boundary. Missing/ambiguous scope or
conflicting host context denies access before any credential read or write.

Resolve one host-owned credential target for that effective profile and provider;
use it for login, status, cancellation, logout, model refresh, and inference.
Reject fallback to another profile, shared service-user credentials, or an
inherited token that overrides the selected target. Establish host-owned isolation
and consistent target selection before enabling any provider operation. No second
plugin credential store is permitted.

## Attempt-bound lifecycle

Bind each pending operation to a unique attempt ID, provider, effective profile,
authorized actor, and private chat. Bound lifetime, polling, and concurrency.
Record only non-secret metadata and host-owned opaque handles in plugin state.

A successful status probe is readiness evidence, not proof of a new login.
Pre-existing credentials, concurrent login, and account changes outside the
attempt cannot complete it. Require a success result correlated with that attempt
and confirmation of its intended host-owned credential target. If the host cannot
provide that correlation, keep initiation disabled rather than infer success.
Return `already signed in` separately when no new attempt is needed.

Cancellation, expiry, replacement, logout, restart, or authorization loss must
stop/contain worker activity and revoke the attempt's ability to commit results.
Recheck the attempt ID and authorization immediately before any credential write.
A cancelled future does not terminate an already-running thread or child process.
If an external CLI writes credentials internally, qualify its process termination
and write boundary first; a wrapper check after process exit is insufficient.
Terminal attempts cannot be revived by late callbacks, polls, or replayed updates.
After restart, default to terminated attempts unless host-owned recovery semantics
have been explicitly qualified.

## Required behavioral evidence

- Unknown source revision and changed adapter interfaces cause zero provider calls
  and zero credential access.
- Missing identity, wrong chat, unresolved profile, and cross-profile operations
  are denied before touching credentials.
- A pre-existing login does not complete a new attempt.
- A concurrent/out-of-band login does not complete the wrong attempt.
- Cancelled, expired, replaced, restarted, and replayed attempts cannot write or
  report success, including the interval between token exchange and save.
- Polling remains bounded and does not block gateway command processing.
- Replies, logs, exceptions, and test artifacts contain no credential material.

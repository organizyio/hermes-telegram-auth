# Acceptance Checklist

## Implemented Diagnostic Slice

- [x] Native root manifest and one `register(ctx)` hook.
- [x] Exactly one diagnostic command registers.
- [x] Help/status truthfully report missing authentication.
- [x] Unknown/sensitive-looking input is never echoed.
- [x] No provider calls or credential/state access occur in current code.

## Required Before Sensitive Operations Ship

- [ ] Pinned Hermes release and verified public provider APIs.
- [ ] Authorized stable owner identity and private-chat enforcement.
- [ ] Missing/ambiguous context denies before any sensitive operation.
- [ ] Cross-profile and wrong-chat access denied.
- [ ] Success, denial, cancellation, expiry, restart, and replay covered.
- [ ] No credentials in replies, logs, exceptions, or fixtures.
- [ ] Scoped model refresh preserves prior usable configuration on failure.
- [ ] Real private-Telegram and two-profile acceptance evidence recorded.
- [ ] README and compatibility table accurately reflect supported providers.

Doctor/loading success does not complete this second group.

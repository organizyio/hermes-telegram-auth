# Acceptance Checklist

## Implemented Diagnostic Slice

- [x] Native root manifest and one `register(ctx)` hook.
- [x] Exactly one diagnostic command registers.
- [x] Help/status truthfully report missing authentication.
- [x] Unknown/sensitive-looking input is never echoed.
- [x] No provider calls or credential/state access occur in current code.

## Required Before Sensitive Operations Ship

- [ ] Exact host/provider/CLI revisions qualified with behavioral evidence; source inventory alone is insufficient.
- [ ] Authorized stable owner identity and private-chat enforcement.
- [ ] Missing/ambiguous context denies before any sensitive operation.
- [ ] Cross-profile and wrong-chat access denied; shared defaults, token overrides, pool conflicts, and symlink escapes rejected.
- [ ] Login/status/logout/refresh/inference use the identical resolved host credential target.
- [ ] Remote Claude callback completion works without a code/callback secret entering Telegram.
- [ ] Existing or concurrent login cannot falsely complete a new attempt.
- [ ] Success, denial, cancellation, expiry, restart, and replay covered, including late credential-write fencing.
- [ ] No credentials in replies, logs, exceptions, or fixtures.
- [ ] Scoped model refresh preserves prior usable configuration on failure.
- [ ] Real private-Telegram and two-profile acceptance evidence recorded.
- [ ] README and compatibility table accurately reflect supported providers.

Doctor/loading success does not complete this second group.

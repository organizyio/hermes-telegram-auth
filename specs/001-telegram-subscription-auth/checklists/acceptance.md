# Acceptance Checklist

## Implemented Diagnostic Slice

- [x] Native root manifest and one `register(ctx)` hook.
- [x] Exactly one diagnostic command registers.
- [x] Help/status truthfully report missing authentication.
- [x] Unknown/sensitive-looking input is never echoed.
- [x] No provider calls or credential access occur in diagnostics.

## Mandatory for v0.1.0 ChatGPT and each subsequent provider

Run these checks for ChatGPT first. Repeat for Claude before enabling it.
Record separate results by revision and provider. Leave unverified items open.

- [ ] Exact host/provider/CLI revisions qualified with behavioral evidence; source inventory alone is insufficient.
- [ ] Authorized stable owner identity and private-chat enforcement.
- [ ] Missing/ambiguous context denies before any sensitive operation.
- [ ] Cross-profile and wrong-chat access denied; shared defaults, token overrides, pool conflicts, and symlink escapes rejected.
- [ ] Login/status/logout/refresh/inference use the identical resolved host credential target.
- [ ] Existing or concurrent login cannot falsely complete a new attempt.
- [ ] Success, denial, cancellation, expiry, restart, and replay covered, including late credential-write fencing.
- [ ] No credentials in replies, logs, exceptions, or fixtures.
- [ ] Scoped model refresh preserves prior usable configuration on failure.
- [ ] Real private-Telegram and two-profile acceptance evidence recorded.
- [ ] README and compatibility table accurately reflect supported providers.
- [ ] Clean install on latest stable Hermes and passing Linux, macOS and container CI.
- [ ] Real login from a private Telegram DM, status and verified inference through the intended account.
- [ ] Commands and buttons agree. Reject another actor, group messages, stale taps and wrong bot or message.
- [ ] Automatic refresh after login and manual retry distinguish fresh results from cached lists.
- [ ] Confirmed logout disconnects only the intended account. Aborted confirmation changes nothing.
- [ ] Login, refresh and logout preserve model and provider selection, including after restart.

Doctor success alone cannot qualify a release. Missing core ChatGPT operations
block v0.1.0. Advanced account features and Claude can follow independently.

## v0.2.0 account management

- [ ] Two accounts in each of two profiles pass US4, including duplicate login and concurrent pool edits.
- [ ] Verify actual inference on account loss with and without fallback. Excluded accounts never serve requests.
- [ ] Verify removing the last account cannot activate inherited credentials.

## v1.0.0 Claude and cross-provider acceptance

- [ ] Remote Claude completion works without a code or callback secret entering Telegram.
- [ ] Verify CLI-owned credentials, pool precedence and attempt correlation on pinned revisions.
- [ ] Repeat core and account checks for Claude. Neither provider changes the other's credentials or routing.

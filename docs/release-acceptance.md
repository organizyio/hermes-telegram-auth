# Release acceptance

Keep the release blocked until each required operation works through supported
Hermes interfaces. A passing loader test, a mock or a host login outside Telegram
cannot substitute for the live flow. A missing capability leaves its check pending.

## Prepare a candidate

Use a clean checkout at the proposed plugin commit. Verify the latest stable
Hermes tag against the upstream release, check out its exact commit in a clean
disposable host, and record both revisions. The host argument must come from
that checkout. Compare it to the running installation before testing.

Use two isolated test homes A and B, separate test subscriptions, a real test
bot, its owner, a second Telegram actor and a group. Use separate OS users
or containers for independent users. Keep production credentials out of reach.
Only the owner completes browser authorization. Never paste tokens, callback
URLs or authorization codes into Telegram or evidence.

## Required for the first release

For each check record the setup, observed outcome and relevant sanitized
run references. Use aliases A and B only. Never keep raw chats, screenshots,
device prompts, account identifiers or debug traces in these notes.

- **ci** — Verify successful Linux, macOS, container and host integration jobs on the candidate. Include the stable Hermes tag and exact plugin and host revisions.
- **install** — Install the candidate from a clean checkout, enable it and restart. Confirm one command registration and check help from a private message.
- **authorization** — Try sensitive actions from the second actor and group. Verify denial before provider calls or credential access. Include instrumented missing and conflicting profile tests.
- **callbacks** — Exercise buttons and slash commands. Reject stale, replayed, expired and wrong-owner taps even after profile reassignment.
- **redaction** — Inspect replies, failures, logs and test artifacts locally. Include synthetic secret-marker checks. Stop and remediate any disclosure.
- **docs** — Verify compatibility claims, installation, supported actions and rollback against this candidate.
- **chatgpt-login** — Start `/subauth login chatgpt` in A. Complete the provider flow in a browser. Prove this attempt produced the new session. Reject false success from existing or concurrent logins.
- **chatgpt-status** — Verify disconnected, pending and connected states against the same host target through `/subauth status` and buttons.
- **chatgpt-inference** — Send a harmless test request with the intended subscription selected. Verify the actual serving account using host evidence.
- **chatgpt-refresh** — Verify live discovery after login and manual `/subauth refresh chatgpt`. Preserve model and provider. Simulate timeout and confirm the previous usable list survives and login still succeeds.
- **chatgpt-cancel** — Cancel via `/subauth cancel chatgpt` and repeat with expiry. Verify no late success or credential write, including a controlled race before saving.
- **chatgpt-restart** — Restart mid-login. Confirm stale actions fail, pending work cannot save and a fresh attempt can succeed.
- **chatgpt-isolation** — Repeat concurrently in B. Verify no action in A reads or mutates B. Rule out fallback to inherited credentials.
- **chatgpt-logout** — Cancel a sign-out prompt, then confirm `/subauth logout chatgpt`. Verify only the intended subscription disconnects, including after restart. Preserve model and provider selection without using another account.

## Later releases

For v0.2.0 repeat the above and add **chatgpt-accounts** and **chatgpt-fallback**.
Use two accounts per profile. Add, list, rename, select, reauthenticate and remove
one. Reject stale confirmations after reordering. Prove actual serving identity
with fallback off, then opt in and exhaust the preferred account. Verify only
eligible accounts serve requests and excluded accounts remain unused.

For v1.0.0 repeat all provider checks for Claude with the corresponding command
and file names. Record the exact provider plugin and CLI revisions. Verify
**remote-completion** from another device without sending secrets through chat,
and **cross-provider** isolation when cancelling, refreshing or removing the last
account. Verify no implicit account becomes active.

## Check private evidence

Create a fresh directory outside the checkout. Set `HERMES_SOURCE` to the
verified source directory. Use the same milestone and host for both commands.

```sh
records="$(mktemp -d)"
host="$(git -C "$HERMES_SOURCE" rev-parse HEAD)"
python3 scripts/check-release.py v0.1.0 --host-sha "$host" --template > "$records/manifest.json"
```

Write one redacted `<check>.txt` per manifest entry beside the manifest.
After independent review, set each successful entry's `passed` to true and
`sha256` to the lowercase digest from `shasum -a 256` on that file.
Leave failed, skipped or unobserved checks false.

```sh
python3 scripts/check-release.py v0.1.0 "$records/manifest.json" --host-sha "$host"
```

The checker verifies completeness, revision binding and file integrity.
Reviewers must verify the observations, redaction and provenance themselves.
Retain private records outside Git. Publish only a reviewed summary.
On failure disable the candidate, stop pending work, disconnect test accounts
through the host, restore the last verified plugin if available and repeat
the affected tests on the next candidate.

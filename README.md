# Hermes Telegram Auth

Community-maintained Hermes command plugin for subscription authentication from
Telegram. Maintained by Organizy; not an official Nous Research plugin.

**Development preview.** Use the private Telegram menu to check which
subscription operations are available. The plugin cannot authenticate, inspect
an account, disconnect it or refresh models yet. It never opens a credential
store. **The first release is blocked.**

The [provider-owned sign-in investigation](specs/001-telegram-subscription-auth/research.md#provider-owned-chatgpt-sign-in)
now includes a [standalone callback and exchange probe](docs/verification.md#provider-owned-callback-and-exchange).
[Live desktop verification](docs/verification.md#live-result-on-2026-12-16) passed for Hermes credential selection and direct streaming inference.
Telegram sign-in remains disabled.

## Try the development branch

Use a disposable Hermes installation for this preview. The tested host is
Hermes v1.0.4 on Python 3.14. From a checkout of this branch with a clean
test home, copy the flat plugin into that home and enable it. Use an empty
destination to avoid replacing another installation.

```sh
target="${HERMES_HOME:?set a disposable Hermes home}/plugins/hermes-telegram-auth"
mkdir -p "$HERMES_HOME/plugins" && mkdir "$target" &&
  cp plugin.yaml ./*.py "$target/" &&
  hermes plugins enable hermes-telegram-auth
```

Restart the test gateway. In a private chat with its Telegram bot, try
`/subauth` or `/subauth menu`. Hermes presents ChatGPT, Claude and Help choices.
The host controls how they render and may include an Other option. Never
enter tokens, passwords, authorization codes or callback URLs in chat.

| Command | Result |
| --- | --- |
| `/subauth help` | Text usage, also shown if the picker is unavailable |
| `/subauth status` | Plugin readiness only |
| `/subauth status chatgpt` | ChatGPT support and host sign-in guidance |
| `/subauth status claude` | Claude support and host sign-in guidance |

Buttons and commands display static guidance. Neither a button tap nor a
typed choice authorizes any account operation. The plugin uses the native
Hermes chooser inside the command handler, preserving gateway command policy.

## Compatibility and release requirements

| Target | Current evidence |
| --- | --- |
| Hermes v1.0.4 | Real plugin discovery and dispatch with simulated Telegram input |
| ChatGPT | The tested [provider override](docs/verification.md#provider-extension-on-hermes-v104) receives no native login grant. Both CLI and [dashboard](docs/verification.md#dashboard-oauth-on-hermes-v104) save independently of plugin authorization. |
| Claude | Remote completion and isolated CLI sign-in remain unverified. |
| Multiple accounts | Sequential CLI removal tested offline. Concurrent changes, strict selection and fallback remain unverified. |

See [verification](docs/verification.md) for reproducible checks and
[release acceptance](docs/release-acceptance.md) for the required live evidence.
The [feature specification](specs/001-telegram-subscription-auth/spec.md),
[plan](specs/001-telegram-subscription-auth/plan.md) and
[task list](specs/001-telegram-subscription-auth/tasks.md) track delivery.

## Development

For Codex and local/cloud agent setup, see [environments](docs/environments.md).

See [DEVELOPMENT.md](DEVELOPMENT.md) for local setup, the dev container, and
pre-commit checks; [SUPPORT.md](SUPPORT.md) explains where to get help.

Python 3.11+ and Make:

```sh
make check
```

With Hermes available, validate against a disposable home:

```sh
HERMES_HOME="$(mktemp -d)" hermes plugins doctor --ci "$PWD"
```

The repository was generated from [organizyio/oss-template](https://github.com/organizyio/oss-template).
It includes Spec Kit v1.5.1 skills for Codex; see [the workflow guide](docs/spec-kit.md)
and [pilot notes](docs/pilot.md). Use `./scripts/speckit.sh version` to inspect the pinned CLI.

## License

MIT. See [third-party attribution](THIRD_PARTY_NOTICES.md).

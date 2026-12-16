# Hermes Telegram Auth

Community-maintained Hermes command plugin for subscription authentication from
Telegram. Maintained by Organizy; not an official Nous Research plugin.

**Status: Spec Kit pilot scaffold. Authentication and model refresh are planned,
not implemented.** The current plugin only registers `/subauth help` and
`/subauth status`; it never reads, writes, or transmits credentials.

## Install the diagnostic scaffold

Requires a Hermes installation supporting native `plugin.yaml` plugins and
`ctx.register_command`. No Python dependencies beyond the Hermes host are needed.
The plugin root is the repository root.

```sh
hermes plugins install organizyio/hermes-telegram-auth
hermes plugins enable hermes-telegram-auth
```

In a Hermes chat (including Telegram), run:

```text
/subauth help
/subauth status
```

The status response explicitly reports that authentication is unavailable. Commands
such as `login`, `logout`, and `refresh` currently return help and perform no action.
No provider implementation, OAuth flow, or credential storage is bundled.

## Planned behavior

An authorized owner in a private Telegram chat will be able to initiate supported
ChatGPT/Claude subscription flows through existing Hermes providers, inspect
redacted status, and refresh provider model availability. Credentials remain in
the active Hermes profile. See the [feature specification](specs/001-telegram-subscription-auth/spec.md),
[implementation plan](specs/001-telegram-subscription-auth/plan.md), and
[remaining tasks](specs/001-telegram-subscription-auth/tasks.md).

Provider integration and trusted caller identity require qualification against a
pinned Hermes release before enabling sensitive commands. This scaffold has no
claimed production or end-to-end Telegram compatibility.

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

# Hermes Telegram Auth

Community-maintained Hermes command plugin for subscription authentication from
Telegram. Maintained by Organizy; not an official Nous Research plugin.

**Development preview.** A single Telegram owner can start ChatGPT sign-in,
check status, cancel and test inference through Hermes. These actions require
an explicitly configured, isolated default home. Other installations get
diagnostics only. The first release remains blocked on lifecycle and isolation
checks. See [verification](docs/verification.md#telegram-and-hermes-inference).

Explore the [Telegram UX flows](docs/ux/README.md) and [design guide](DESIGN.md).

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

## Enable owner sign-in

Use a dedicated test bot and one gateway process in a fresh default Hermes
home. The plugin checks the clean [tested Hermes revision](https://github.com/NousResearch/hermes-agent/commit/3158e0779add50282a6fa69e16e4eb2a26a9a623)
and rejects named profiles. Configure Telegram normally. Set the gateway's
`TELEGRAM_ALLOWED_USERS` to the one numeric owner ID. Supply these variables
in the gateway process environment before starting it.

| Variable | Value |
| --- | --- |
| `SUBAUTH_OWNER_ID` | Same numeric Telegram user ID |
| `SUBAUTH_HOME` | Absolute canonical path of the isolated default Hermes home |
| `SUBAUTH_HOST_ID` | Stable UUID unique to this host. Generate once with `python3 -c 'import uuid; print(uuid.uuid4())'` |
| `SUBAUTH_MODE` | `native-cli` for phone approval or `browser` (default) for the existing browser flow. |
| `SUBAUTH_SSH_PORT` | Optional unused port on both machines, for example `41465`. Omit for a gateway with a local browser. |

In the owner's private bot chat, send `/subauth` or `/subauth menu`.
Phone mode uses Telegram Rich Messages with labeled buttons. Browser mode
retains the Hermes numbered picker. Claude is shown as coming soon.

| Command | Result |
| --- | --- |
| `/subauth login chatgpt` | Start one approval lasting up to 15 minutes |
| `/subauth status` or `/subauth status chatgpt` | Check pending login or local grant availability |
| `/subauth cancel chatgpt` | Cancel a pending attempt before the credential save |
| `/subauth verify chatgpt` | Send one short test request through Hermes. Uses ChatGPT plan quota. |
| `/subauth refresh` or `/subauth refresh chatgpt` | Request a fresh account catalog in phone mode |
| `/subauth cancel` | Cancel phone approval |
| `/subauth help` | Show usage |

### Phone approval

Set `SUBAUTH_MODE=native-cli`, leave `SUBAUTH_SSH_PORT` unset and start
with an empty `openai-codex` pool. Use a dedicated OS account with no
other Codex credentials or custom endpoints. Use only a private owner DM.
Telegram may retain the short-lived user code in messages and notifications.

1. Send `/subauth`, choose **ChatGPT Plus / Pro**, then **Sign in with ChatGPT**.
2. Tap **Copy code**, then **Open OpenAI**. Paste only on
   [OpenAI device authorization](https://auth.openai.com/codex/device).
   Approve only a login you started. Never send a code back to the bot.
3. Return to Telegram. The bot removes the prompt and Cancel keyboard,
   then shows connection status and requests the model catalog automatically.
   Use **Cancel sign-in** on the reply keyboard to stop a pending attempt.
4. Use **View models** or **Refresh models**. **Test connection** sends one
   short inference request and consumes plan quota.

Use a Telegram client that supports rich message buttons. Device authorization
must be enabled for your account and workspace. The phone clipboard may retain
the code after the message is deleted. A failed live discovery keeps the last
verified list for this account during this gateway session. Use Hermes
`/model` to change your selected model.

Hermes runs its own CLI in a temporary home. Only the completed credential
for this attempt can enter the gateway's native `openai-codex` pool.
This enables use by that Hermes home. Keep it isolated. The configured model
is preserved. Retiring the home removes local credentials without revoking
access at OpenAI. No SSH, Mini App or public callback is needed.

### Browser approval

With a desktop gateway, approve in its browser. For a headless gateway with
`SUBAUTH_SSH_PORT` set, run the following on your computer once login starts.
Use your trusted SSH alias for the same gateway OS account, its absolute
Hermes home and the configured port. Both processes must share the gateway
loopback interface. SSH must permit local forwarding. Python 3 is required
on both ends.

```sh
python3 scripts/open-gateway-login.py my-gateway /home/me/.hermes 41465
```

Keep the helper running through browser approval. It reads a one-time
request over SSH from a private Unix socket and forwards the loopback
callback. No public listener or credential relay is needed. Never send
codes, authorization URLs or tokens through Telegram. A phone browser alone
cannot complete this flow.

Check status, then run verification. Discovery uses the first visible model
for this check only. Your configured model and bundled Codex provider stay
unchanged. The plugin stores one registration in the native
`subauth-chatgpt-plan` pool. This preview does not switch normal agent
conversations, refresh expired grants, replace accounts or implement logout.
For cleanup, disconnect the test registration in ChatGPT settings and retire
the disposable home.

## Compatibility and release requirements

| Target | Current evidence |
| --- | --- |
| Hermes v1.0.4 | [Live owner DM and inline buttons](docs/verification.md#live-telegram-result-on-2026-12-16) with the isolated adapter harness |
| ChatGPT | Provider-owned sign-in, native credential storage and scoped Hermes inference. See [the tested path](docs/verification.md#telegram-and-hermes-inference). |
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

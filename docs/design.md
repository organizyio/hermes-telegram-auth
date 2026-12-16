# Plugin architecture

The flat repository root exports `register(ctx)` from [the entry point](../__init__.py).
This is a general command plugin. Hermes owns slash-command policy,
Telegram transport, credentials and model selection.

- [Owner authorization](../security.py) and [login orchestration](../telegram_login.py)
  check the caller, pinned host, default home and pending attempt.
- Browser mode uses [provider registration](../chatgpt_auth.py) and the Hermes
  choice picker. Native CLI mode uses [device login](../native_cli.py) in
  a temporary Hermes home before an authorized import into the native pool.
- The [dashboard](../telegram_rich.py) registers scoped Telegram handlers.
  [Screen builders](../rich_screens.py) produce rich blocks and reply markup.

See [installation](../README.md), [interaction design](../DESIGN.md)
and the [feature plan](../specs/001-telegram-subscription-auth/plan.md).

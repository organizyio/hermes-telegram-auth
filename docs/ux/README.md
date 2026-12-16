# Telegram UX guide

These screen previews describe the single-owner `native-cli` mode in the
[phone setup](../../README.md#phone-approval). Browser mode retains numbered
choices. Unconfigured hosts provide diagnostics only.

| Journey | Status | Evidence boundary |
| --- | --- | --- |
| [Subscriptions](flows/subscriptions.md) | Live verified | Menu and provider selection. Close tested in simulation |
| [ChatGPT sign-in](flows/chatgpt-login.md) | Live verified | Phone approval and automatic completion |
| [Device authorization](flows/device-authorization.md) | Live verified | Prompt and cancellation. Clipboard contents are client-local |
| [Model refresh](flows/model-refresh.md) | Live verified | Discovery, refresh and listing. Fallback tested in simulation |
| [Connection test](flows/connection-test.md) | Live verified | Completed inference and subsequent interaction |
| [Claude sign-in](flows/claude-login.md) | Unavailable | Disabled control |
| [Account management](flows/account-management.md) | Proposed | Single account only |
| [Sign out](flows/sign-out.md) | Proposed | No logout action |

Read the [navigation map](navigation.md), [principles](principles.md),
[components](components.md), [copy](content.md), [authentication states](states/authentication.md)
and [recovery guide](states/errors.md). See [evidence](../verification.md#live-rich-message-result-on-2026-12-16)
and [open checks](../../specs/001-telegram-subscription-auth/checklists/ux.md)
before making platform claims. [Screenshot policy](screenshots/README.md)
applies to every client.

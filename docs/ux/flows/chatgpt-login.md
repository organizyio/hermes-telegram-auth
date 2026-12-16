# ChatGPT sign-in

**Live verified** · [Flow index](../README.md) · [Recovery](../states/errors.md)

Open **ChatGPT Plus / Pro** or use `/subauth status` to inspect the account.
The signed-out screen shows the following text.

> **ChatGPT Plus / Pro**
>
> Sign in with your subscription to use Codex models in Hermes.
>
> **Sign in with ChatGPT** · Subscriptions

Tap **Sign in with ChatGPT** or send `/subauth login chatgpt` to open
[device authorization](device-authorization.md). After approval, the plugin
imports the correlated grant into Hermes and requests the catalog.

> **ChatGPT connected**
>
> ChatGPT connected.
>
> 12 models · Selection unchanged
>
> View models · Refresh models
>
> Testing sends one short request using your plan quota.
>
> **Test connection** · Subscriptions

The count is illustrative. Reopening a connected account shows “Your
subscription is available in Hermes.” Reopening login does not replace
the account. Return through **Subscriptions** or choose
[models](model-refresh.md) or [testing](connection-test.md).

# Device authorization

**Live verified** · [Flow index](../README.md) · [Recovery](../states/errors.md)

Start from [ChatGPT sign-in](chatgpt-login.md) with no pending attempt.
The following code is synthetic.

> **Sign in to ChatGPT**
>
> Copy this one-time code, then enter it only at auth.openai.com.
>
> `ABCD-1234`
>
> **Copy code** · **Open OpenAI**
>
> Waiting for approval · Up to 15 minutes
>
> Return here after approval. Never send the code in chat.

1. **Copy code** writes to the phone clipboard. No callback confirms paste.
2. **Open OpenAI** opens [the device page](https://auth.openai.com/codex/device).
   Paste there and approve the request you initiated.
3. Return to Telegram. Completion replaces the prompt with the account screen.

**Cancel sign-in** is on the reply keyboard. Either `/subauth cancel` or
`/subauth cancel chatgpt` also stops a pending attempt. Expect a signed-out
screen and removal of the keyboard. The [state table](../states/authentication.md)
covers expiry. Clipboard and notification history may outlive deletion.

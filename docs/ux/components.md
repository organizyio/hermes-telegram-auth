# Telegram components

[Screen builders](../../rich_screens.py) produce structured rich message
blocks for the [dashboard controller](../../telegram_rich.py).

| Element | Payload | Usage |
| --- | --- | --- |
| Heading | `heading`, size 2 | Screen name |
| Paragraph and divider | `paragraph`, `divider` | Status, instructions and quota notice |
| Code or model list | `pre` | Literal text, one model per line |
| Safety note | `footer` | Return to Telegram and keep the code private |
| Action row | `buttons`, centered | One action or View models beside Refresh models |
| Local copy | `copy_text` | Only the short-lived user code |
| Browser | `url` | Fixed OpenAI device page |
| Navigation | `callback_data` | Opaque, single-screen action |
| Unavailable provider | `disabled` | Claude preview |
| Reply keyboard | `keyboard`, `resize_keyboard` | Danger-styled Cancel sign-in |
| Keyboard removal | `remove_keyboard` | Completion or cancellation |

Use primary styling for sign-in, copy and test actions. Use link styling
for Back, Subscriptions and Close. Ordinary actions use the client default.
Rich edits can fall back to replacement. See the [contract](../../specs/001-telegram-subscription-auth/contracts/telegram-ui.md).

# Native Telegram interaction contract

Applies to the [phone preview](../../../docs/ux/README.md) and the
[feature requirements](../spec.md#telegram-ux-requirements). The
[authentication contract](auth-safety.md) retains the release gates.

1. Route slash commands through Hermes. Require an authorized private
   Telegram sender on the pinned native host before entering the dashboard.
2. Bind callbacks to the bot, actor, chat, current message and opaque action.
   Clear the previous screen's actions on transition. Reject replay even
   when Telegram preserves a message ID across edits.
3. Render structured blocks via `sendRichMessage`. Try `editMessageText`
   with `rich_message` for ordinary transitions. Replace on edit failure.
   Keyboard changes require fresh sends. Deletion is best effort.
4. Keep device polling and exchange in Hermes. The sole clipboard payload
   is the current user code. Never put grants or codes in callback data.
   Limit the keyboard handler to the private Cancel text and recheck scope.
5. Return to the account after completion. Preserve verified IDs by scope
   and credential ID if discovery falls back. Test only on explicit request.
   No screen changes the configured model.

Check [the UX checklist](../checklists/ux.md) when a transition changes.

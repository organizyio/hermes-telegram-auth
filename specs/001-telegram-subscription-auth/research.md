# Research and Decisions

## Selected

- Repository and manifest name: `hermes-telegram-auth`.
- Shape: native general command plugin, flat `plugin.yaml` + `register(ctx)` root.
- Initial command: `/subauth`, avoiding collisions with built-in `/model` or auth commands.
- Planning: upstream Spec Kit v1.5.1, Codex integration, no fork or shared preset yet.
- Initial implemented slice: constant public diagnostics; no provider calls/storage.

Reference: [Hermes plugin guide](https://hermesagent.com/docs/developer-guide/plugins)
The documented registration seam is `ctx.register_command(name, handler, description)`.
Calling-session identity is transport context and must be explicitly authorized.

## Unresolved Implementation Gates

1. Pin a Hermes release and source commit, then verify the host passes stable
   actor/chat/profile identity to slash-command handlers in Telegram private chats.
2. Identify public supported auth APIs for ChatGPT and Claude separately. Verify
   whether device/browser verification is supported without callbacks or secrets
   being transported through chat. If not, keep that provider unavailable.
3. Verify host credential storage scope, cancellation, expiry, and concurrency.
4. Identify the supported provider-model refresh API and failure/recovery semantics.
5. Establish restart semantics for pending flows; choose host-owned state where
   possible. Do not persist credential-bearing state in plugin-owned files.

No provider API names or stable compatibility versions are invented in this packet.
The real-host doctor result is recorded separately in `docs/verification.md`.

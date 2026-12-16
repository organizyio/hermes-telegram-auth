# Command Contract

## Implemented

- `/subauth` and `/subauth menu` use the native Hermes choice prompt in a
  private Telegram conversation. Other contexts receive text help.
- `/subauth help` and `/subauth status` return usage and diagnostic status.
- `status <provider>` and `login <provider>` return the same static provider
  guidance as the menu. Other recognized provider actions report unavailable.
- Unrecognized input, picker cancellation and transport failures return help.
  Never echo input. No diagnostic action reads account state.

The plugin registers one slash command. Hermes owns button rendering,
timeouts and delivery. A choice has no authority to modify an account.

## Planned, Disabled

`login <provider>`, `cancel <provider>`, `logout <provider>`, and
`refresh <provider>` require qualified host APIs and trusted authorization.
Provider choices are `chatgpt` and `claude`, subject to qualification. Unsupported
flows remain unavailable. Sensitive status must also be authorized before it can
replace the scaffold's constant status response.

All sensitive requests require a trusted authorized actor, private Telegram chat,
and active profile. Missing identity or wrong scope fails before provider access.
Never use user-supplied display names, profile paths, or argument text as authority.

Sensitive commands must obey [the auth safety contract](auth-safety.md). Claude
initiation is disabled until supported non-Telegram remote completion is proven;
URL capture alone cannot enable it. A generic `logged_in` response is never a new
attempt's success. Resolve the same isolated host-owned credential target for all
provider operations before any credential access; ambiguity denies the request.

## Interaction rules for planned operations

- Use the same authorization and operation logic for slash commands and inline
  buttons. Bind each sensitive tap as described in [the state model](../data-model.md).
  Do not accept credential material through callbacks or free text.
- After login, refresh the provider's model list automatically. Manual refresh
  retries discovery. Refresh never changes the selected model or renews tokens
  on the user's behalf. Report login and discovery results separately.
- Before logout, warn if the selected model depends on the account. Require
  one fresh confirmation from the same owner and DM, bound to the account.
  Recheck ownership and cancel outstanding attempts before disconnecting.
  Keep the configured model and provider. Describe the actual effect on the
  host account without claiming remote revocation.
- Account management adds listing, naming, selection, reauthentication,
  disconnection and fallback settings. Request an explicit selection when
  multiple targets exist. Never infer identity from a label or pool position.

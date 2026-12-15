# Command Contract

## Implemented

- `/subauth` or `/subauth help`: fixed usage and maturity message.
- `/subauth status`: fixed diagnostic status; no auth-state inspection.
- Any other input: fixed usage message; never echo the input or take action.

The plugin registers `subauth` exactly once using the public host API. All current
responses are public, contain no runtime-derived data, and have no side effects.

## Planned, Disabled

`login <provider>`, `cancel <provider>`, `logout <provider>`, and
`refresh <provider>` require qualified host APIs and trusted authorization.
Provider choices are `chatgpt` and `claude`, subject to qualification. Unsupported
flows remain unavailable. Sensitive status must also be authorized before it can
replace the scaffold's constant status response.

All sensitive requests require a trusted authorized actor, private Telegram chat,
and active profile. Missing identity or wrong scope fails before provider access.
Never use user-supplied display names, profile paths, or argument text as authority.

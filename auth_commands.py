"""Inert pilot diagnostics; sensitive operations are deliberately unavailable."""

HELP = (
    "Usage: /subauth [help|status]. "
    "Pilot scaffold only: authentication, logout, and model refresh are not implemented. "
    "Do not send passwords, tokens, or OAuth callback URLs in chat."
)
STATUS = (
    "Hermes Telegram Auth: diagnostic scaffold. "
    "Authentication and model refresh are not implemented. "
    "No credentials were read or changed."
)


def handle_subauth(raw_args: str) -> str:
    """Return fixed public diagnostics without echoing possibly sensitive input."""
    if raw_args.strip().lower() == "status":
        return STATUS
    return HELP

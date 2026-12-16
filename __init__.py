"""Standalone Hermes command plugin. Registration never opens a provider."""

from .auth_commands import handle_subauth
from .telegram_login import TelegramLogin


def register(ctx):
    """Let the gateway apply its slash policy before presenting any menu."""
    login = TelegramLogin()

    def subauth(raw_args: str, *, source=None, platform=None) -> str:
        reply = login.dispatch(
            raw_args, source, platform, getattr(ctx, "ask_choice", None)
        )
        if reply is not None:
            return reply
        return handle_subauth(
            raw_args,
            source=source,
            platform=platform,
            ask_choice=getattr(ctx, "ask_choice", None),
        )

    ctx.register_command(
        "subauth",
        handler=subauth,
        description="Private Telegram ChatGPT sign-in, status and inference check",
    )

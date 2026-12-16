"""Standalone Hermes command plugin. Registration never opens a provider."""

import os

from .auth_commands import handle_subauth
from .telegram_login import TelegramLogin


def register(ctx):
    """Let the gateway apply its slash policy before presenting any menu."""
    login = TelegramLogin()

    dashboard = None
    if os.getenv("SUBAUTH_MODE") == "native-cli" and hasattr(
        ctx, "register_telegram_handler"
    ):
        from .telegram_rich import COMMANDS, Dashboard

        dashboard = Dashboard(login)
        ctx.register_telegram_handler(dashboard.wire)

    def subauth(raw_args: str, *, source=None, platform=None):
        if (
            dashboard
            and dashboard.bot
            and getattr(platform, "value", platform) == "telegram"
            and type(raw_args) is str
        ):
            action = COMMANDS.get(" ".join(raw_args.lower().split()))
            if action:
                return dashboard.command(source, action)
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

    subauth.dashboard = dashboard
    ctx.register_command(
        "subauth",
        handler=subauth,
        description="Private Telegram ChatGPT sign-in, status and inference check",
    )

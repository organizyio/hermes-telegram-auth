"""Standalone Hermes command plugin. Registration never opens a provider."""

from .auth_commands import handle_subauth


def register(ctx):
    """Let the gateway apply its slash policy before presenting any menu."""
    def subauth(raw_args: str, *, source=None, platform=None) -> str:
        return handle_subauth(raw_args, source=source, platform=platform,
                              ask_choice=getattr(ctx, "ask_choice", None))

    ctx.register_command(
        "subauth", handler=subauth,
        description="Show subscription support and private Telegram diagnostics",
    )

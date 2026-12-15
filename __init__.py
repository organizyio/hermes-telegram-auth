"""Native Hermes general plugin. No provider or credential access at registration."""

from .auth_commands import handle_subauth


def register(ctx):
    """Register an inert diagnostic command through the public Hermes API."""
    ctx.register_command(
        "subauth",
        handler=handle_subauth,
        description="Show subscription-auth pilot help and implementation status",
    )

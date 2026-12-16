"""Static support information. No provider operation is qualified yet."""

from .security import private_sender

HELP = (
    "Usage: /subauth [menu|help|status|status chatgpt|status claude]\n"
    "Open /subauth menu in a private Telegram chat. "
    "Remote authentication is not implemented. "
    "Never send passwords, tokens, or callback URLs in chat."
)
STATUS = (
    "Subscription access unavailable. Remote authentication and model refresh "
    "are not implemented. No credentials were read or changed."
)
SUPPORT = {
    "chatgpt": (
        "ChatGPT · unavailable in Telegram. The tested Hermes provider lacks "
        "native device login hooks. For host sign-in, run "
        "hermes auth add openai-codex in the intended Hermes profile. "
        "The first account can activate the provider if none is set."
    ),
    "claude": (
        "Claude · unavailable in Telegram. Use the provider's sign-in on "
        "the Hermes host. Never paste browser codes or callback URLs here."
    ),
}
_CHOICES = (("chatgpt", "ChatGPT"), ("claude", "Claude"), ("help", "Help"))
_REQUESTS = {"status", "login", "logout", "cancel", "refresh", "accounts"}


def handle_subauth(raw_args: str, *, source=None, platform=None, ask_choice=None) -> str:
    """Use the native picker only for public information, never for consent."""
    if not isinstance(raw_args, str) or len(raw_args) > 80:
        return HELP
    words = raw_args.lower().split()
    if words == ["status"]:
        return STATUS
    if len(words) == 2 and words[0] in _REQUESTS and words[1] in SUPPORT:
        if words[0] in ("login", "status"):
            return SUPPORT[words[1]]
        return STATUS
    if words not in ([], ["menu"]):
        return HELP
    if (not callable(ask_choice) or getattr(platform, "value", platform) != "telegram"
            or not private_sender(source)):
        return HELP
    try:
        choice = ask_choice(
            "Subscription support · diagnostics only. Never enter a secret.",
            [{"value": key, "label": label} for key, label in _CHOICES],
        )
        return SUPPORT.get(choice, HELP) if type(choice) is str else HELP
    except Exception:
        # Transport exceptions may include the original Telegram update.
        return HELP

"""Telegram InputRichMessage blocks. No parsing of markup or command output."""

from .native_cli import URL

CANCEL = "Cancel sign-in"
KEYBOARD = {
    "keyboard": [[{"text": CANCEL, "style": "danger"}]],
    "resize_keyboard": True,
}
REMOVE = {"remove_keyboard": True}


def title(text):
    return {"type": "heading", "size": 2, "text": text}


def paragraph(text):
    return {"type": "paragraph", "text": text}


def row(*buttons):
    return {"type": "buttons", "align": "center", "buttons": list(buttons)}


def device(code):
    return [
        title("Sign in to ChatGPT"),
        paragraph("Copy this one-time code, then enter it only at auth.openai.com."),
        {"type": "pre", "text": code},
        row({"text": "Copy code", "copy_text": {"text": code}, "style": "primary"}),
        row({"text": "Open OpenAI", "url": URL}),
        {"type": "divider"},
        paragraph("Waiting for approval · Up to 15 minutes"),
        {
            "type": "footer",
            "text": "Return here after approval. Never send the code in chat.",
        },
    ]


def screen(action, connected, models, note, button):
    back = button("Subscriptions", "menu", "link")
    refresh = button("Refresh models", "refresh")
    if action == "menu":
        blocks = [
            title("AI subscriptions"),
            paragraph("ChatGPT · " + ("Connected" if connected else "Signed out")),
            row(button("ChatGPT Plus / Pro", "account", "primary")),
            {"type": "divider"},
            paragraph("Claude · Coming soon"),
            row({"text": "Claude Pro / Max", "disabled": {}}),
        ]
        if connected:
            blocks.append(row(refresh))
        return [*blocks, row(button("Close", "close", "link"))]
    if not connected:
        return [
            title("ChatGPT Plus / Pro"),
            paragraph(
                note or "Sign in with your subscription to use Codex models in Hermes."
            ),
            row(button("Sign in with ChatGPT", "login", "primary")),
            row(back),
        ]
    if action == "models":
        return [
            title("ChatGPT models"),
            paragraph("Use /model in Hermes to change your selection."),
            {"type": "pre", "text": "\n".join(models) or "No verified catalog yet."},
            row(refresh),
            row(button("Back", "account", "link")),
        ]
    return [
        title("ChatGPT connected"),
        paragraph(note or "Your subscription is available in Hermes."),
        {"type": "divider"},
        paragraph(
            f"{len(models)} models · Selection unchanged"
            if models
            else "Model catalog unavailable"
        ),
        row(button("View models", "models"), refresh),
        paragraph("Testing sends one short request using your plan quota."),
        row(button("Test connection", "verify", "primary")),
        row(back),
    ]

"""Exercise the registered rich dashboard with a fake Telegram transport."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from chatgpt_auth import check


async def exercise(handler, actor, command, response):
    from hermes_cli.models_catalog_static import CuratedFallbackModels

    dash = handler.dashboard
    app = MagicMock()
    bot = app.bot = AsyncMock()
    bot.do_api_request.return_value = {"message_id": 42}
    dash.wire(app, None)
    check(app.add_handler.call_count == 2, "Handler registration")
    ctx = SimpleNamespace(bot=bot)
    query = AsyncMock(message=SimpleNamespace(message_id=42))
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=1234, is_bot=False),
        effective_chat=SimpleNamespace(id=1234, type="private"),
        callback_query=query,
    )

    def payload():
        return bot.do_api_request.call_args.kwargs["api_kwargs"]

    def button(label):
        return next(
            b
            for block in payload()["rich_message"]["blocks"]
            for b in block.get("buttons", [])
            if b["text"] == label
        )

    async def tap(label):
        query.data = button(label)["callback_data"]
        await dash.tap(update, ctx)

    await command("menu")
    check(
        bot.do_api_request.call_args.args[0] == "sendRichMessage",
        "Expected rich message",
    )
    check("disabled" in button("Claude Pro / Max"), "Claude unavailable")
    update.effective_user.id = 999
    await tap("ChatGPT Plus / Pro")
    check(bot.do_api_request.call_count == 1, "Foreign callback")
    update.effective_user.id = 1234
    await tap("ChatGPT Plus / Pro")
    await dash.tap(update, ctx)
    check(bot.do_api_request.call_count == 2, "Callback replay")
    await tap("Sign in with ChatGPT")
    check(button("Copy code")["copy_text"]["text"] == "ABCD-1234", "Clipboard")
    check(button("Open OpenAI")["url"] == "https://auth.openai.com/codex/device", "URL")
    check(
        payload()["reply_markup"]["keyboard"][0][0]["text"] == "Cancel sign-in",
        "Keyboard",
    )
    await dash.cancel(update, ctx)
    await asyncio.wait_for(dash.watcher, 10)
    check(
        payload()["reply_markup"]["remove_keyboard"]
        and "ABCD-1234" not in str(payload()),
        "Cleanup",
    )
    await tap("Sign in with ChatGPT")
    await asyncio.wait_for(dash.watcher, 30)
    check(dash.login.catalog and bot.delete_message.called, "Auto discovery")
    await tap("Refresh models")
    check("Models refreshed" in str(payload()), "Refresh")
    with patch(
        "hermes_cli.codex_models.get_codex_model_ids",
        return_value=CuratedFallbackModels(["fallback"]),
    ):
        await tap("Refresh models")
        check("unavailable" in str(payload()), "Fallback mislabeled")
    await tap("View models")
    check(
        "fixture" in str(payload()) and "fallback" not in str(payload()),
        "Preserve last verified",
    )
    await tap("Back")
    response.reset_mock()
    await tap("Test connection")
    check(response.called and "Test passed" in str(payload()), "Rich inference")
    await tap("Subscriptions")
    await tap("ChatGPT Plus / Pro")
    await tap("View models")
    await tap("Back")
    await tap("Refresh models")
    await tap("Subscriptions")
    await tap("Close")
    check(not dash.actions and dash.message is None, "Close after inference")
    print(
        "PASS: rich callbacks, clipboard payload, cancellation, model refresh and inference"
    )

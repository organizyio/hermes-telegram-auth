"""Live test bot only. No general-purpose agent or shell on this endpoint."""

import asyncio
import inspect
import logging
import os
from types import SimpleNamespace

from chatgpt_auth import check


async def poll(handler, bridge, active):
    from gateway.config import PlatformConfig
    from gateway.plugin_command_choice import chat_choices
    from hermes_cli.plugin_command_dispatch import invoke_plugin_command
    from plugins.platforms.telegram.adapter import TelegramAdapter
    from telegram import Bot

    logging.disable(logging.CRITICAL)
    token = os.environ.pop("TELEGRAM_BOT_TOKEN")
    async with Bot(token) as bot:
        check(not (await bot.get_webhook_info()).url, "Refusing a bot with a webhook")
        name = bot.username
    adapter = TelegramAdapter(PlatformConfig(enabled=True, token=token))
    runner = SimpleNamespace(
        _delivery_adapter_for=lambda source: adapter,
        _thread_metadata_for_source=lambda source: None,
    )
    done = asyncio.Event()
    device = os.getenv("SUBAUTH_MODE") == "native-cli"

    stages = set()

    def report(stage):
        print("Rich screen:", stage, flush=True)
        stages.add(stage)
        if (
            stage == "close"
            and {"verified", "refreshed", "models"} <= stages
            and active()
        ):
            done.set()

    if device:
        check(handler.dashboard, "No native dashboard")
        handler.dashboard.observe = report

    async def handle(event):
        source = event.source
        if event.get_command() != "subauth" or not bridge.binding(source):
            return None
        if device:
            print("Owner command received", flush=True)
        with chat_choices(runner, source, "test"):
            reply = await asyncio.to_thread(
                invoke_plugin_command,
                handler,
                event.get_command_args(),
                source=source,
                platform=source.platform.value,
                session_key="test",
                session_id="test",
            )
        if inspect.isawaitable(reply):
            return await reply
        for prefix, stage in (
            ("Open on your phone", "Device prompt prepared"),
            ("ChatGPT connected", "Native account selected"),
            ("ChatGPT operation failed", "Operation failed"),
            ("ChatGPT sign-in in progress", "Pending approval"),
        ):
            if reply and reply.startswith(prefix):
                print(stage, flush=True)
        if reply == "ChatGPT inference completed through Hermes.":
            check(active(), "Model changed")
            done.set()
        return reply

    adapter.set_message_handler(handle)
    try:
        check(await adapter.connect(), "Telegram connection failed")
        if device:
            check(handler.dashboard.bot, "Missing native transport")
        print(f"Ready for owner /subauth in @{name}", flush=True)
        await asyncio.wait_for(done.wait(), 1200)
        await asyncio.sleep(3)
        print("PASS: real Telegram command, login and Hermes inference", flush=True)
    finally:
        await adapter.disconnect()

"""Exercise the pinned adapter and dispatcher with simulated Telegram transport."""

import asyncio
import inspect
import os
import shutil
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from chatgpt_auth import check


async def run(plan, launch, active, test_bot=False):
    from gateway.config import PlatformConfig
    from gateway.plugin_command_choice import chat_choices
    from gateway.session import Platform, SessionSource
    from hermes_cli import plugins
    from hermes_cli.plugin_command_dispatch import invoke_plugin_command
    from plugins.platforms.telegram.adapter import TelegramAdapter

    home = Path(os.environ["HERMES_HOME"])
    root = Path(__file__).resolve().parents[2]
    target = home / "plugins" / "hermes-telegram-auth"
    target.mkdir(parents=True)
    for f in [root / "plugin.yaml", *root.glob("*.py")]:
        shutil.copyfile(f, target / f.name)
    if not test_bot:
        os.environ["TELEGRAM_ALLOWED_USERS"] = "1234"
    os.environ.update(
        SUBAUTH_OWNER_ID=os.environ["TELEGRAM_ALLOWED_USERS"],
        SUBAUTH_HOME=str(home),
        SUBAUTH_HOST_ID=plan.host_id,
    )
    plugins.discover_plugins()
    handler = plugins.get_plugin_command_handler("subauth")
    check(callable(handler), "Discovery")
    bridge = import_module(handler.__module__ + ".telegram_login")
    if test_bot:
        from test_transport import poll

        return await poll(handler, bridge, active)
    actor = SessionSource(
        platform=Platform.TELEGRAM, chat_id="1234", user_id="1234", chat_type="dm"
    )
    check(bridge.binding(actor), "Owner scope")
    adapter = TelegramAdapter(PlatformConfig(enabled=True, token="synthetic"))
    adapter._bot = AsyncMock()
    adapter._app = MagicMock()
    runner = SimpleNamespace(
        _delivery_adapter_for=lambda source: adapter,
        _thread_metadata_for_source=lambda source: None,
    )

    async def command(args, source=actor):
        result = await asyncio.to_thread(
            invoke_plugin_command,
            handler,
            args,
            source=source,
            platform="telegram",
            session_key="test",
            session_id="test",
        )

        return await result if inspect.isawaitable(result) else result

    async def menu(index):
        message = MagicMock(
            chat_id=1234, message_id=100 + index, message_thread_id=None, text="Pick"
        )
        message.chat.type = "private"
        adapter._bot.send_message = AsyncMock(return_value=message)
        with chat_choices(runner, actor, "test"):
            from approval.clarify_gateway import clear_session

            timer = asyncio.get_running_loop().call_later(12, clear_session, "test")
            task = asyncio.create_task(command("menu"))
            for _ in range(100):
                if adapter._clarify_state or task.done():
                    break
                await asyncio.sleep(0.025)
            check(adapter._bot.send_message.called, "Keyboard missing")
            markup = adapter._bot.send_message.call_args.kwargs["reply_markup"]
            buttons = [b for row in markup.inline_keyboard for b in row]
            query = AsyncMock()
            query.message = message
            query.data = buttons[index].callback_data
            query.from_user = MagicMock(
                id=1234, first_name="Test", is_bot=False, username="test"
            )
            update = MagicMock(callback_query=query)
            await adapter._handle_callback_query(update, MagicMock())
            check(query.edit_message_text.called, "Tap rejected")
            timer.cancel()
            return await asyncio.wait_for(task, 90)

    for user, chat, kind in [("999", "999", "dm"), ("1234", "-10", "group")]:
        other = SessionSource(
            platform=Platform.TELEGRAM, chat_id=chat, user_id=user, chat_type=kind
        )
        check("unavailable" in await command("login chatgpt", other), "Owner gate")
    if os.getenv("SUBAUTH_MODE") == "native-cli":
        import runpy

        native = import_module(handler.__module__ + ".native_cli")
        prompt = (
            b"  1. Open this URL in your browser:\n     https://auth.openai.com/codex/device\n\n"
            b"  2. Enter this code:\n     ABCD-1234\n\n"
            b"Waiting for sign-in... (press Ctrl+C to cancel)\n"
        )
        check(native.challenge(prompt) == "ABCD-1234", "Expected prompt")
        for invalid in (
            prompt[:-1],
            prompt.replace(b"auth.openai.com", b"other.invalid"),
            prompt.replace(b"ABCD-1234", b"arbitrary output"),
        ):
            check(native.challenge(invalid) is None, "Unsafe CLI prompt")
        fixture = runpy.run_path(str(root / "scripts" / "probe-native-auth.py"))[
            "CHILD"
        ]
        with (
            patch.object(native, "MAIN", fixture),
            patch(
                "hermes_cli.codex_models.get_codex_model_ids", return_value=["fixture"]
            ),
            patch.object(native.Plan, "check_response") as response,
        ):
            for scenario in ("cancel", "owner-change"):
                reply = await menu(0)
                check(
                    "ABCD-1234" in reply and "synthetic" not in reply, "Device button"
                )
                check(
                    "in progress" in await command("login chatgpt"), "Duplicate login"
                )
                if scenario == "cancel":
                    check("cancelled" in await command("cancel chatgpt"), "Cancel")
                elif scenario == "owner-change":
                    os.environ["SUBAUTH_OWNER_ID"] = "9876"
                    await asyncio.sleep(3)
                    os.environ["SUBAUTH_OWNER_ID"] = "1234"
                for _ in range(100):
                    status = await command("status")
                    if "in progress" not in status:
                        break
                    await asyncio.sleep(0.2)
                if scenario == "cancel":
                    check(
                        "cancelled" in status
                        and not native.selected(bridge.binding(actor)),
                        "Late save",
                    )
                elif scenario == "owner-change":
                    check(not native.selected(bridge.binding(actor)), "Owner changed")
            from rich_probe import exercise

            await exercise(handler, actor, command, response)
            check(active(), "Model changed")
            print(
                "PASS: Telegram device prompt, cancellation, native selection and inference routing"
            )
        return
    if plan.issuer.startswith("http://127.0.0.1:"):
        from threading import Event

        for scenario in ("cancel", "owner-change"):
            started, release = Event(), Event()

            def hold(url, started=started, release=release):
                started.set()
                release.wait(4)

            with (
                patch.object(bridge, "browser", hold),
                patch.object(bridge, "plan_for", lambda client, scope: plan),
            ):
                check("Approve" in await command("login chatgpt"), "Slash start")
                check(await asyncio.to_thread(started.wait, 4), "Browser start")
                check(
                    "in progress" in await command("login chatgpt"), "Duplicate start"
                )
                if scenario == "cancel":
                    check("cancelled" in await command("cancel chatgpt"), "Cancel")
                else:
                    os.environ["SUBAUTH_OWNER_ID"] = "9876"
                release.set()
                await asyncio.sleep(0.55)
                os.environ["SUBAUTH_OWNER_ID"] = "1234"
                check(
                    "in progress" not in await command("status")
                    and not bridge.pool().entries(),
                    "Late save",
                )
    with (
        patch.object(bridge, "browser", launch),
        patch.object(bridge, "plan_for", lambda client, scope: plan),
    ):
        check("Approve" in await menu(0), "Sign-in button")
        print(
            "PASS: synthetic owner tap dispatched via Hermes Telegram adapter",
            flush=True,
        )
        for _ in range(1900):
            status = await command("status")
            if "in progress" not in status:
                break
            await asyncio.sleep(0.5)
        check("connected" in status, "Telegram sign-in")
        check("connected" in await command("login chatgpt"), "Duplicate login")
        print("PASS: owner login and native pool selection", flush=True)
        check("completed" in await menu(2), "Hermes inference")
        check(active(), "Model changed")
        print(
            "PASS: synthetic Telegram verify button through Hermes Responses adapter",
            flush=True,
        )

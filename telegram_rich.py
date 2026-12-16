"""Owner-only Telegram screen controller for the native Hermes CLI."""

import asyncio
import os
import secrets
from contextlib import suppress

from . import native_cli
from . import rich_screens as ui
from .telegram_login import FAILED, DevicePrompt, binding

COMMANDS = {
    "": "menu",
    "menu": "menu",
    "status": "account",
    "status chatgpt": "account",
    "login chatgpt": "login",
    "verify chatgpt": "verify",
    "cancel": "cancel",
    "cancel chatgpt": "cancel",
    "refresh": "refresh",
    "refresh chatgpt": "refresh",
}


class Dashboard:
    def __init__(self, login):
        self.login = login
        self.lock = asyncio.Lock()
        self.bot = self.scope = self.source = self.message = self.challenge = None
        self.actions = {}
        self.watcher = None
        self.observe = lambda stage: None

    def wire(self, app, adapter):
        from telegram.ext import CallbackQueryHandler, MessageHandler, filters

        self.bot = app.bot
        app.add_handler(CallbackQueryHandler(self.tap, pattern=r"^subauth:"))
        app.add_handler(
            MessageHandler(
                filters.ChatType.PRIVATE & filters.Text([ui.CANCEL]), self.cancel
            )
        )

    def valid(self):
        return (
            self.scope is not None
            and os.getenv("SUBAUTH_MODE") == "native-cli"
            and binding(self.source) == self.scope
        )

    def owner(self, update, ctx):
        return (
            ctx.bot is self.bot
            and self.valid()
            and update.effective_chat
            and update.effective_chat.type == "private"
            and str(update.effective_chat.id) == self.scope.chat_id
            and update.effective_user
            and not update.effective_user.is_bot
            and str(update.effective_user.id) == self.scope.actor_id
        )

    async def tap(self, update, ctx):
        query = update.callback_query
        async with self.lock:
            if (
                not self.owner(update, ctx)
                or not query.message
                or query.message.message_id != self.message
                or query.data not in self.actions
            ):
                with suppress(Exception):
                    await query.answer(
                        "This screen has expired. Send /subauth to reopen."
                    )
                return
            with suppress(Exception):
                await query.answer()
            await self.run(self.actions[query.data])

    async def cancel(self, update, ctx):
        async with self.lock:
            if self.owner(update, ctx) and self.challenge:
                self.observe("cancel-keyboard")
                await self.run("cancel")

    async def command(self, source, action):
        async with self.lock:
            scope = binding(source)
            if not scope or not self.bot or (self.scope and scope != self.scope):
                return FAILED
            self.source, self.scope = source, scope
            await self.run(action, fresh=True)
            return None

    async def delete(self, message):
        if message:
            with suppress(Exception):
                await self.bot.delete_message(
                    chat_id=self.scope.chat_id, message_id=message
                )

    async def show(self, blocks, *, keyboard=None, fresh=False):
        payload = {"chat_id": self.scope.chat_id, "rich_message": {"blocks": blocks}}
        if keyboard:
            payload["reply_markup"] = keyboard
        previous = self.message
        if previous and not fresh and not keyboard:
            try:
                await self.bot.do_api_request(
                    "editMessageText", api_kwargs={**payload, "message_id": previous}
                )
                return
            except Exception:  # noqa: BLE001
                self.observe("replace")
        result = await self.bot.do_api_request("sendRichMessage", api_kwargs=payload)
        self.message = result["message_id"]
        await self.delete(previous)

    async def run(self, action, fresh=False):
        self.actions.clear()
        try:
            if not self.valid():
                return
            if self.challenge:
                if action == "cancel":
                    await asyncio.to_thread(
                        self.login.control, "cancel", self.source, self.scope, True
                    )
                else:
                    await self.bot.send_message(
                        chat_id=self.scope.chat_id,
                        text="Waiting for OpenAI approval. Use Cancel sign-in to stop.",
                    )
                return
            if action == "close":
                await self.delete(self.message)
                self.message = None
                self.observe("close")
                return
            entry = await asyncio.to_thread(native_cli.selected, self.scope)
            note = ""
            if action == "login" and not entry:
                prompt = await asyncio.to_thread(
                    self.login.control,
                    "login",
                    self.source,
                    self.scope,
                    True,
                    rich=True,
                )
                if isinstance(prompt, DevicePrompt):
                    try:
                        if not self.valid() or not self.login.sessions.active(
                            self.scope, prompt.attempt
                        ):
                            self.login.sessions.cancel(self.scope, prompt.attempt)
                            return
                        await self.show(ui.device(prompt.code), keyboard=ui.KEYBOARD)
                    except Exception:
                        self.login.sessions.cancel(self.scope, prompt.attempt)
                        raise
                    self.challenge = self.message
                    self.watcher = asyncio.create_task(self.watch(prompt.attempt))
                    self.observe("prompt")
                    return
                note = prompt
            elif action == "refresh" and entry:
                ok = await asyncio.to_thread(self.login.refresh, self.scope, entry)
                note = (
                    "Models refreshed."
                    if ok
                    else "Live refresh unavailable. Keeping the last verified list."
                )
                self.observe("refreshed" if ok else "unavailable")
            elif action == "verify" and entry:
                await asyncio.to_thread(native_cli.infer, entry)
                note = "Test passed. ChatGPT replied through Hermes."
            elif action == "finished":
                note = self.login.outcome
                if entry:
                    self.observe(
                        "auto-refreshed"
                        if (self.scope, entry.id) in self.login.catalog
                        else "no-catalog"
                    )
                elif note == "ChatGPT sign-in cancelled.":
                    self.observe("cancelled")
            elif action == "cancel":
                note = "No pending sign-in."
            if not self.valid():
                return
            models = self.login.catalog.get((self.scope, entry.id), ()) if entry else ()

            def button(label, target, style=None):
                key = "subauth:" + secrets.token_hex(12)
                self.actions[key] = target
                return {
                    "text": label,
                    "callback_data": key,
                    **({"style": style} if style else {}),
                }

            await self.show(
                ui.screen(action, bool(entry), models, note, button),
                fresh=fresh,
                keyboard=ui.REMOVE if action == "finished" else None,
            )
            self.observe("verified" if action == "verify" and entry else action)
        except Exception:  # noqa: BLE001 - never relay provider or Telegram payloads
            self.actions.clear()
            self.observe("failed")
            with suppress(Exception):
                await self.bot.send_message(
                    chat_id=self.scope.chat_id, text=FAILED, reply_markup=ui.REMOVE
                )

    async def watch(self, attempt):
        while self.login.pending == attempt:
            await asyncio.sleep(0.5)
        async with self.lock:
            await self.delete(self.challenge)
            self.message = self.challenge = None
            if self.valid():
                await self.run("finished", fresh=True)

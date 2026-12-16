"""Behavioral checks for the diagnostic slice, with no Hermes dependency."""

import importlib.util
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "hermes_telegram_auth", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)]
)
PLUGIN = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = PLUGIN
SPEC.loader.exec_module(PLUGIN)


class RecordingContext:
    def __init__(self):
        self.commands = {}

    def register_command(self, name, handler, description=""):
        if name in self.commands:
            raise AssertionError("Duplicate command registration")
        self.commands[name] = (handler, description)


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.ctx = RecordingContext()
        PLUGIN.register(self.ctx)
        self.handler = self.ctx.commands["subauth"][0]

    def test_registers_exactly_one_public_command(self):
        self.assertEqual(list(self.ctx.commands), ["subauth"])
        self.assertTrue(self.ctx.commands["subauth"][1])

    def test_help_is_truthful(self):
        for args in ("", "help", "  HELP  "):
            with self.subTest(args=args):
                response = self.handler(args)
                self.assertIn("Usage: /subauth", response)
                self.assertIn("not implemented", response)

    def test_status_does_not_claim_authentication(self):
        for args in ("status", "  STATUS  "):
            with self.subTest(args=args):
                response = self.handler(args)
                self.assertIn("not implemented", response)
                self.assertIn("No credentials were read or changed", response)

    def test_unavailable_operations_never_echo_sensitive_input(self):
        marker = "synthetic-secret-marker-for-test"
        requests = (
            f"login chatgpt {marker}",
            f"logout claude {marker}",
            f"refresh chatgpt {marker}",
            f"status {marker}",
            f"https://example.invalid/callback?code={marker}",
            f"unknown\n{marker}",
        )
        expected = self.handler("help")
        for args in requests:
            with self.subTest(operation=args.split()[0]):
                response = self.handler(args)
                self.assertEqual(response, expected)
                self.assertNotIn(marker, response)


    def test_native_picker_is_private_and_has_no_provider_side_effects(self):
        source = SimpleNamespace(platform="telegram", user_id="7", chat_id="7", chat_type="dm")
        self.ctx.ask_choice = Mock(return_value="chatgpt")
        for args in ("", "menu"):
            for provider in ("chatgpt", "claude"):
                self.ctx.ask_choice.return_value = provider
                reply = self.handler(args, source=source, platform="telegram")
                self.assertEqual(reply, self.handler("status " + provider))
                self.assertIn("unavailable", reply)
        self.assertEqual(self.ctx.ask_choice.call_count, 4)
        self.ctx.ask_choice.reset_mock()
        for key, value in (("chat_type", "group"), ("chat_id", "8"), ("user_id", None),
                           ("delivered_via_upstream_relay", True)):
            bad = SimpleNamespace(**{**vars(source), key: value})
            self.assertEqual(self.handler("menu", source=bad, platform="telegram"), self.handler("help"))
        self.handler("menu", source=source, platform="discord")
        self.ctx.ask_choice.assert_not_called()

    def test_choice_cancel_timeout_and_transport_errors_return_help(self):
        source = SimpleNamespace(platform="telegram", user_id=7, chat_id=7, chat_type="private")
        self.ctx.ask_choice = Mock(side_effect=[None, "secret-marker", [], RuntimeError("secret-marker")])
        for _ in range(4):
            reply = self.handler("menu", source=source, platform="telegram")
            self.assertEqual(reply, self.handler("help"))
        self.assertEqual(self.ctx.ask_choice.call_count, 4)

    def test_all_remote_operations_remain_disabled(self):
        for provider in ("chatgpt", "claude"):
            for verb in ("login", "cancel", "refresh", "logout", "accounts"):
                self.assertIn("unavailable", self.handler(f"{verb} {provider}"))
        self.assertEqual(self.handler("menu"), self.handler("help"))


if __name__ == "__main__":
    unittest.main()

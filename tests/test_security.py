"""Test trusted identity checks without a live Telegram account."""

from types import SimpleNamespace
import unittest

from security import authorize


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.source = SimpleNamespace(platform=SimpleNamespace(value="telegram"),
                                      chat_type="dm", user_id="42", chat_id="42")
        self.context = dict(owner_id=42, active_profile="alice", provider="chatgpt",
                            target_id="row-1")

    def test_private_owner_and_matching_route(self):
        scope = authorize(self.source, **self.context)
        self.assertEqual((scope.actor_id, scope.chat_id), ("42", "42"))
        self.source.profile = "alice"
        self.source.chat_type = "private"
        self.assertEqual(authorize(self.source, **self.context), scope)
        self.assertNotIn("row-1", repr(scope))

    def test_invalid_source(self):
        self.assertIsNone(authorize(None, **self.context))
        for field, value in [
            ("platform", "discord"), ("chat_type", "group"), ("chat_type", None),
            ("user_id", "43"), ("user_id", None), ("chat_id", "-42"),
            ("chat_id", "43"), ("chat_id", None), ("profile", "bob"),
            ("is_bot", True), ("profile_route_rejected", True),
            ("shared_session", True), ("delivered_via_upstream_relay", True),
            ("parent_chat_id", "42"), ("detached_route", "old"),
        ]:
            with self.subTest(field=field, value=value):
                source = SimpleNamespace(**{**vars(self.source), field: value})
                self.assertIsNone(authorize(source, **self.context))

    def test_malformed_ids_cannot_match_even_when_equal(self):
        for value in (None, True, "042", "-42", "４２", " 42", 0, 2**52, 42.0, "@alice"):
            with self.subTest(value=value):
                self.source.user_id = self.source.chat_id = value
                self.context["owner_id"] = value
                self.assertIsNone(authorize(self.source, **self.context))

    def test_route_label_cannot_substitute_for_trusted_host_binding(self):
        self.source.profile = "alice"
        for field, value in [
            ("owner_id", "43"), ("owner_id", None), ("active_profile", None),
            ("active_profile", "../alice"), ("provider", "unknown"),
            ("target_id", None), ("target_id", ""), ("target_id", ["a", "b"]),
        ]:
            with self.subTest(field=field, value=value):
                self.assertIsNone(authorize(self.source, **{**self.context, field: value}))

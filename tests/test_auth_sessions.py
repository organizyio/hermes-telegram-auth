"""Prove that synthetic late results cannot commit through the session fence."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import importlib.util
from pathlib import Path
import sys
from threading import Event
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "session_test_plugin", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)]
)
sys.modules[SPEC.name] = importlib.util.module_from_spec(SPEC)
from session_test_plugin.auth_sessions import Sessions
from session_test_plugin.security import Scope


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.sessions = Sessions(ttl=10, limit=2, clock=lambda: self.now)
        self.scope = Scope("42", "42", "alice", "chatgpt", "row-1")
        self.other = Scope("43", "43", "bob", "chatgpt", "row-2")
        self.key = self.sessions.begin(self.scope)
        self.write = Mock(return_value=True)

    def test_bounds_and_profiles(self):
        self.assertIsNone(self.sessions.begin(None))
        self.assertIsNone(self.sessions.begin(replace(self.scope, target_id="row-2")))
        self.assertIsNotNone(self.sessions.begin(self.other))
        self.assertIsNone(self.sessions.begin(replace(self.scope, provider="claude")))
        self.assertFalse(self.sessions.cancel(self.other, self.key))
        self.assertTrue(self.sessions.active(self.scope, self.key))
        self.assertFalse(self.sessions.active(self.other, self.key))
        self.now = 10
        self.assertFalse(self.sessions.active(self.scope, self.key))
        self.assertFalse(self.sessions.commit(self.key, lambda: self.scope, self.write))
        self.write.assert_not_called()
        self.assertIsNotNone(self.sessions.begin(self.scope))

    def test_only_one_concurrent_completion(self):
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(
                lambda _: self.sessions.commit(self.key, lambda: self.scope, self.write),
                range(20)))
        self.assertEqual(sum(results), 1)
        self.write.assert_called_once()

    def test_cancel_during_reauthorization_blocks_late_result(self):
        started, resume = Event(), Event()

        def resolve():
            started.set()
            resume.wait(timeout=5)
            return self.scope

        with ThreadPoolExecutor(max_workers=1) as executor:
            pending = executor.submit(self.sessions.commit, self.key, resolve, self.write)
            self.assertTrue(started.wait(timeout=5))
            self.assertTrue(self.sessions.cancel(self.scope, self.key))
            replacement = self.sessions.begin(self.scope)
            resume.set()
            self.assertFalse(pending.result())
        self.write.assert_not_called()
        self.assertTrue(self.sessions.active(self.scope, replacement))

    def test_expiry_during_resolution(self):
        def resolve():
            self.now = 10
            return self.scope

        self.assertFalse(self.sessions.commit(self.key, resolve, self.write))
        self.write.assert_not_called()

    def test_restart_and_unknown_attempt_never_resolve(self):
        resolver = Mock(return_value=self.scope)
        self.assertFalse(Sessions().commit(self.key, resolver, self.write))
        self.assertFalse(self.sessions.commit("unknown", resolver, self.write))
        resolver.assert_not_called()
        self.write.assert_not_called()

    def test_reauthorization_loss_consumes_attempt(self):
        for changed in (None, self.other, replace(self.scope, target_id="row-3"),
                        replace(self.scope, provider="claude"), replace(self.scope, profile="bob")):
            self.assertFalse(self.sessions.commit(self.key, lambda: changed, self.write))
            self.assertFalse(self.sessions.commit(self.key, lambda: self.scope, self.write))
            self.key = self.sessions.begin(self.scope)
        self.write.assert_not_called()

    def test_host_errors_are_terminal_and_do_not_escape(self):
        failure = Mock(side_effect=RuntimeError("synthetic-private-data"))
        self.assertFalse(self.sessions.commit(self.key, failure, self.write))
        key = self.sessions.begin(self.scope)
        self.assertFalse(self.sessions.commit(key, lambda: self.scope, failure))
        self.assertFalse(self.sessions.commit(key, lambda: self.scope, self.write))
        self.write.assert_not_called()

"""Owner-only ChatGPT actions. The gateway runs one isolated default profile."""

import os
import time
import uuid
from contextlib import nullcontext
from contextvars import copy_context
from threading import Lock, Thread

from .auth_sessions import Sessions
from .security import authorize

PIN = "3158e0779add50282a6fa69e16e4eb2a26a9a623"
MENU = [
    ("login", "Sign in to ChatGPT"),
    ("status", "ChatGPT status"),
    ("verify", "Test inference (uses quota)"),
    ("cancel", "Cancel sign-in"),
    ("help", "Help"),
]
FAILED = (
    "ChatGPT operation failed. Check the gateway and retry. Never paste codes here."
)


def binding(source):
    if not os.getenv("SUBAUTH_OWNER_ID"):
        return None
    from hermes_cli.version_info import get_version_info
    from hermes_constants import (
        get_default_hermes_root,
        get_hermes_home,
        get_process_hermes_home,
    )

    version = get_version_info()
    home = get_hermes_home()
    if (
        version.commit != PIN
        or version.dirty
        or str(home) != os.getenv("SUBAUTH_HOME")
        or home != home.resolve()
        or home != get_default_hermes_root()
        or home != get_process_hermes_home()
        or home.parent.name == "profiles"
    ):
        return None
    port = int(os.getenv("SUBAUTH_SSH_PORT", "0"))
    if port and not 1024 <= port <= 65535:
        return None
    host = uuid.UUID(os.environ["SUBAUTH_HOST_ID"]).urn
    return authorize(
        source,
        owner_id=os.environ["SUBAUTH_OWNER_ID"],
        active_profile="default",
        provider="chatgpt",
        target_id=host,
    )


def browser(url):
    import webbrowser

    if not webbrowser.open_new_tab(url):
        raise RuntimeError("Browser unavailable")


def plan_for(client, scope):
    from .chatgpt_auth import Plan

    return Plan(client, scope.target_id)


def pool():
    from agent.credential_pool import load_pool

    from .chatgpt_auth import NAME

    return load_pool(NAME)


def selected(scope):
    from .chatgpt_auth import check

    native = pool()
    entries = native.entries()
    if not entries:
        return None
    check(len(entries) == 1, "Ambiguous target")
    entry = entries[0]
    check(
        entry.extra.get("ext_agent_host_id") == scope.target_id
        and entry.extra.get("telegram_owner") == scope.actor_id
        and entry.expires_at_ms > time.time() * 1000 + 30000,
        "Unavailable target",
    )
    chosen = native.select()
    check(chosen and chosen.id == entry.id, "Selection failed")
    return chosen


class TelegramLogin:
    def __init__(self):
        self.sessions = Sessions(ttl=900, limit=1)
        self.lock = Lock()
        self.pending = None
        self.outcome = "ChatGPT is signed out."

    def dispatch(self, raw, source, platform, ask_choice):
        if (
            getattr(platform, "value", platform) != "telegram"
            or type(raw) is not str
            or len(raw) > 80
        ):
            return None
        words = raw.lower().split()
        if words in ([], ["menu"]):
            action = "menu"
        elif words == ["help"]:
            action = "help"
        elif words == ["status"]:
            action = "status"
        elif len(words) == 2 and words[1] == "chatgpt" and words[0] in dict(MENU):
            action = words[0]
        else:
            return None
        try:
            scope = binding(source)
            if not scope:
                return None
            if action == "menu":
                if not callable(ask_choice):
                    return None
                action = ask_choice(
                    "ChatGPT · Approve only in the gateway browser. Never send codes here.",
                    [{"value": k, "label": v} for k, v in MENU],
                )
            if binding(source) != scope:
                return FAILED
            if action in ("status", "cancel", "login"):
                return self.control(action, source, scope)
            if action == "verify":
                import httpx

                entry = selected(scope)
                if not entry:
                    return "Sign in first with /subauth login chatgpt."
                with httpx.Client(trust_env=False, timeout=15) as client:
                    plan_for(client, scope).infer(entry)
                return "ChatGPT inference completed through Hermes."
            return "Use /subauth login chatgpt, /subauth status, /subauth cancel chatgpt or /subauth verify chatgpt (uses quota)."
        except Exception:  # noqa: BLE001 - never relay exceptions to Telegram
            return FAILED

    def control(self, action, source, scope):
        with self.lock:
            if self.pending:
                if action == "cancel" and self.sessions.cancel(scope, self.pending):
                    self.outcome = "ChatGPT sign-in cancelled."
                    return self.outcome
                return "ChatGPT sign-in in progress. Check /subauth status."
            if action == "cancel":
                return "No pending ChatGPT sign-in."
            if selected(scope):
                if self.outcome == "ChatGPT connected. Model discovery failed.":
                    return self.outcome
                return "ChatGPT connected. /subauth verify chatgpt tests inference and uses quota."
            if action == "status":
                return self.outcome
            attempt = self.sessions.begin(scope)
            if not attempt:
                return FAILED
            self.outcome = FAILED
            self.pending = attempt
            worker = Thread(
                target=copy_context().run,
                args=(self.login, source, scope, attempt),
                daemon=True,
            )
            try:
                worker.start()
            except RuntimeError:
                self.sessions.cancel(scope, attempt)
                self.pending = None
                raise
            if os.getenv("SUBAUTH_SSH_PORT", "0") != "0":
                return "Approve ChatGPT via open-gateway-login.py on your computer within 15 minutes. Check /subauth status."
            return "Approve ChatGPT in the gateway browser within 15 minutes. Check /subauth status or /subauth cancel chatgpt."

    def login(self, source, scope, attempt):
        result = FAILED
        try:
            import httpx

            from .chatgpt_auth import add_grant

            def active():
                return self.sessions.active(scope, attempt) and binding(source) == scope

            with httpx.Client(trust_env=False, timeout=15) as client:
                plan = plan_for(client, scope)
                from .browser_bridge import handoff

                port = int(os.getenv("SUBAUTH_SSH_PORT", "0"))
                with (
                    handoff(os.environ["SUBAUTH_HOME"], active)
                    if port
                    else nullcontext(browser)
                ) as launch:
                    grant = plan.authorize(launch, active, timeout=900, port=port)
                grant["extra"]["telegram_owner"] = scope.actor_id

                def save():
                    native = pool()
                    return not native.entries() and add_grant(native, grant)

                if not self.sessions.commit(attempt, lambda: binding(source), save):
                    plan.discard(grant["extra"]["client_id"], grant["refresh_token"])
                    return
                result = "ChatGPT grant saved."
                plan.model(selected(scope))
                result = "ChatGPT connected."
        except Exception:  # noqa: BLE001 - no provider exception text in gateway logs
            if result == "ChatGPT grant saved.":
                result = "ChatGPT connected. Model discovery failed."
        finally:
            with self.lock:
                self.sessions.cancel(scope, attempt)
                if self.outcome != "ChatGPT sign-in cancelled.":
                    self.outcome = result
                self.pending = None

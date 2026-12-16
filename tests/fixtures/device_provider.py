"""Offline provider fixture installed only in a throwaway Hermes home."""

from dataclasses import replace
from pathlib import Path

from hermes_constants import get_hermes_home
from providers import bundled_profile, get_provider_profile, register_provider
from providers.base import ProviderProfile


def record(event):
    with (Path(get_hermes_home()) / "device-events").open("a") as stream:
        stream.write(event + "\n")


def device_hooks(name):
    def start():
        if name == "subauth-control":
            active = get_provider_profile("openai-codex")
            if active is not override or get_provider_profile("codex") is not active:
                raise RuntimeError("Codex override missing")
            record("registered")
        record(name + ".start")
        return dict(user_code="fixture-choice", verification_url="https://example.invalid/",
                    expires_in=60, interval=1, state=name)

    def poll(state):
        if state != name:
            raise ValueError("Wrong fixture state")
        record(name + ".poll")
        return dict(status="approved", credential="fixture-" + name)

    def save(credential):
        if credential != "fixture-" + name:
            raise ValueError("Wrong fixture result")
        record(name + ".save")

    return dict(start_device_login=start, poll_device_login=poll, save_device_login=save)


def auth_handler(action, args):
    record("cli." + action)
    return False  # Delegate to the unchanged built-in CLI path.


# Preserve the actual bundled inference fields rather than reconstructing them.
original = bundled_profile("openai-codex")
override = replace(original, auth_handler=auth_handler, **device_hooks(original.name))
register_provider(override)
register_provider(ProviderProfile(
    name="subauth-control", display_name="Synthetic control",
    base_url="https://example.invalid/v1", env_vars=("SUBAUTH_FIXTURE_KEY",),
    account_card={"name": "Control"}, **device_hooks("subauth-control"),
))

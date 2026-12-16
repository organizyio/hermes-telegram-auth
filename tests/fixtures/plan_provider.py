"""Offline storage fixture. No real authorization, network or built-in override."""

import os
import time
from providers import register_provider
from providers.base import ProviderProfile

NAME = "subauth-plan-test" + os.environ.get("FIXTURE_SUFFIX", "")


def add(action, args):
    if action != "add":
        return False
    from agent.credential_pool import AUTH_TYPE_OAUTH, PooledCredential, load_pool

    account = args.label
    if account not in {"first", "second"}:
        raise ValueError("Unknown fixture")
    pool = load_pool(NAME)
    if any(item.id == account for item in pool.entries()):
        raise ValueError("Duplicate fixture")
    pool.add_entry(
        PooledCredential(
            provider=NAME,
            id=account,
            label=account,
            auth_type=AUTH_TYPE_OAUTH,
            source="manual:fixture",
            priority=0,
            access_token="synthetic-" + account,
            refresh_token="fixture-" + account,
            expires_at_ms=int(time.time() + 3600) * 1000,
            extra={
                "client_id": "client-" + account,
                "sub": "subject-" + account,
                "scope": "offline_access resource.invoke chatgpt.tokens.use.direct",
                "id_token": "synthetic-id-" + account,
            },
        )
    )
    return True


def rotate(entry):
    if (
        entry.extra["client_id"] != "client-" + entry.id
        or entry.refresh_token != "fixture-" + entry.id
    ):
        raise ValueError("Unexpected registration")
    return dict(
        access_token="rotated-" + entry.id,
        refresh_token="next-" + entry.id,
        expires_at_ms=int(time.time() + 7200) * 1000,
    )


register_provider(
    ProviderProfile(
        name=NAME,
        display_name="Offline plan test",
        base_url="https://example.invalid/v1",
        auth_type="oauth_external",
        api_mode="codex_responses",
        env_vars=(),
        auth_handler=add,
        refresh_credential=rotate,
    )
)

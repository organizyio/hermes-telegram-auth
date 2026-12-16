"""Fixed Hermes device login in a disposable, non-inheriting native home."""

import os
import re
import selectors
import subprocess
import sys
import tempfile
import uuid
from dataclasses import replace
from pathlib import Path
from time import monotonic

from .chatgpt_auth import Plan, check

PROVIDER = "openai-codex"
URL = "https://auth.openai.com/codex/device"
MAIN = "from hermes_cli.main import main; raise SystemExit(main())"
PROMPT = re.compile(
    r"(?m)^  1\. Open this URL in your browser:\n     "
    + re.escape(URL)
    + r"\n\n  2\. Enter this code:\n     ([A-Z0-9]{4,5}-[A-Z0-9]{4,5})"
    r"\n\nWaiting for sign-in\.\.\. \(press Ctrl\+C to cancel\)\n"
)


def challenge(data):
    clean = re.sub(rb"\x1b\[[0-9;]*m", b"", data)
    match = PROMPT.search(clean.decode("utf-8", "replace"))
    return match[1] if match else None


def monitor(child, active, present):
    deadline = monotonic() + 30
    data = b""
    shown = False
    with selectors.DefaultSelector() as selector:
        selector.register(child.stdout, selectors.EVENT_READ)
        while active() and monotonic() < deadline:
            if not selector.select(0.5):
                continue
            block = os.read(child.stdout.fileno(), 4096)
            if not block:
                return shown and child.wait(timeout=3) == 0
            if not shown:
                data += block
                check(len(data) <= 16384, "Unexpected CLI prompt")
                code = challenge(data)
                if code and active():
                    present(code)
                    shown = True
                    data = b""
                    deadline = monotonic() + 900
    return False


def authorize(active, present):
    from agent.credential_pool import SOURCE_MANUAL_DEVICE_CODE, PooledCredential
    from hermes_cli.auth import read_credential_pool
    from hermes_constants import (
        get_hermes_home,
        reset_hermes_home_override,
        set_hermes_home_override,
    )

    label = "subauth-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        home = root / ".hermes"
        home.mkdir(mode=0o700)
        with subprocess.Popen(
            [
                sys.executable,
                "-I",
                "-u",
                "-c",
                MAIN,
                "auth",
                "add",
                PROVIDER,
                "--label",
                label,
                "--no-browser",
            ],
            cwd=root,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={
                "HOME": str(root),
                "HERMES_HOME": str(home),
                "PATH": os.defpath,
                "TERM": "dumb",
                "HERMES_DISABLE_LAZY_INSTALLS": "1",
            },
        ) as child:
            try:
                check(
                    monitor(child, active, present) and active(), "Device login failed"
                )
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
        token = set_hermes_home_override(home)
        try:
            check(get_hermes_home() == home, "Unexpected staging home")
            (row,) = read_credential_pool(PROVIDER)
            entry = PooledCredential.from_dict(PROVIDER, row)
            check(
                entry.label == label
                and entry.source == SOURCE_MANUAL_DEVICE_CODE
                and entry.access_token
                and entry.refresh_token,
                "Unexpected CLI entry",
            )
            validate(entry)
            return entry
        finally:
            reset_hermes_home_override(token)


def validate(entry):
    from agent.codex_headers import CODEX_AUX_BASE_URL

    check(
        entry.base_url == CODEX_AUX_BASE_URL and not os.getenv("HERMES_CODEX_BASE_URL"),
        "Unsupported Codex route",
    )


def save(scope, entry):
    from agent.credential_pool import load_pool

    validate(entry)
    pool = load_pool(PROVIDER)
    if pool.entries():
        return False
    pool.add_entry(
        replace(
            entry,
            extra={
                **(entry.extra or {}),
                "telegram_owner": scope.actor_id,
                "ext_agent_host_id": scope.target_id,
            },
        )
    )
    return True


def selected(scope):
    from agent.credential_pool import load_pool

    pool = load_pool(PROVIDER)
    entries = pool.entries()
    if not entries:
        return None
    (entry,) = entries
    validate(entry)
    check(
        entry.extra.get("telegram_owner") == scope.actor_id
        and entry.extra.get("ext_agent_host_id") == scope.target_id,
        "Unbound account",
    )
    chosen = pool.select()
    check(chosen and chosen.id == entry.id, "Unavailable account")
    validate(chosen)
    return chosen


def refresh(entry):
    from hermes_cli.codex_models import get_codex_model_ids
    from hermes_cli.models import clear_provider_models_cache
    from hermes_cli.models_catalog_static import CuratedFallbackModels

    validate(entry)
    ids = get_codex_model_ids(access_token=entry.access_token, base_url=entry.base_url)
    if not ids or isinstance(ids, CuratedFallbackModels):
        return ()
    clear_provider_models_cache(PROVIDER)
    return tuple(ids)


def model(entry):
    from hermes_cli.codex_models import get_codex_model_ids

    ids = get_codex_model_ids(access_token=entry.access_token, base_url=entry.base_url)
    return "gpt-5.4-mini" if "gpt-5.4-mini" in ids else ids[0]


def infer(entry):
    from agent.auxiliary_client import resolve_provider_client

    name = model(entry)
    client, resolved = resolve_provider_client(PROVIDER, model=name, raw_codex=True)
    check(
        client
        and resolved == name
        and str(client.base_url).rstrip("/") == entry.base_url
        and client.api_key == entry.access_token,
        "Unexpected Hermes route",
    )
    Plan.check_response(client, name)

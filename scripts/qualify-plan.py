"""Run only against a temporary Hermes home. No OAuth material in the terminal."""

import os
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE_TIMEOUT = 15 * 60
PIN = "3158e0779add50282a6fa69e16e4eb2a26a9a623"


def browser(url):
    # Use stdin so the authorization URL never appears in process arguments.
    subprocess.run(
        ["/usr/bin/osascript"],
        input='open location "' + url + '"',
        text=True,
        check=True,
        capture_output=True,
        timeout=15,
    )
    print("Waiting for ChatGPT approval in the system browser.", flush=True)


def run(source, live, telegram):
    import httpx
    import providers
    from agent.credential_pool import load_pool

    sys.path.insert(0, str(HERE.parent))
    sys.path.insert(0, str(HERE / "plan_oauth"))
    from chatgpt_auth import NAME, Plan, check, register

    check(
        Path(providers.__file__).resolve().is_relative_to(source), "Unexpected Hermes"
    )
    home = Path.cwd() / ".hermes"
    check(
        home == Path(os.environ["HERMES_HOME"])
        and Path.home() == Path.cwd()
        and sys.flags.isolated,
        "Expected temporary home",
    )
    config = home / "config.yaml"
    initial = config.read_bytes()
    host = home / "qualification-host-id"
    host.write_text(uuid.uuid4().urn)

    def active():
        return (
            Path(os.environ["HERMES_HOME"]) == home and config.read_bytes() == initial
        )

    with httpx.Client(trust_env=False, follow_redirects=False, timeout=15) as client:
        if not live and os.getenv("SUBAUTH_MODE") != "native-cli":
            from simulator import simulate

            simulate(client, host.read_text(), active, telegram)
            return
        plan = Plan(client, host.read_text())
        if telegram:
            import asyncio

            from telegram_probe import run as run_telegram

            try:
                asyncio.run(
                    run_telegram(
                        plan,
                        browser,
                        active,
                        sys.argv[3]
                        in ("--telegram-bot-live", "--telegram-device-live"),
                    )
                )
            finally:
                for entry in load_pool(NAME).entries():
                    check(
                        plan.revoke(entry), "Temporary session revocation unconfirmed"
                    )
                    print("Temporary session revoked.")
            return
        register(plan, browser, active, timeout=LIVE_TIMEOUT)
        check(providers.get_provider_profile(NAME).auth_handler("add", None), "Login")
        entries = load_pool(NAME).entries()
        check(len(entries) == 1, "Persistence")
        try:
            selected = load_pool(NAME).select()
            check(
                selected and selected.id == entries[0].id and active(), "Pool selection"
            )
            print("Verified login and native Hermes selection.", flush=True)
            plan.infer(selected)
            check(active(), "Configuration changed")
            print("Verified live model listing and completed inference.", flush=True)
        finally:
            if plan.revoke(entries[0]):
                print("Temporary session revoked.")
            else:
                print(
                    "Revocation unconfirmed. Disconnect the test app in ChatGPT settings."
                )


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in (
        "--simulate",
        "--live",
        "--telegram-simulate",
        "--telegram-live",
        "--telegram-bot-live",
        "--telegram-device-live",
        "--telegram-device-simulate",
    ):
        raise SystemExit(
            "Usage: python scripts/qualify-plan.py <hermes-checkout> --simulate|--live|--telegram-simulate|--telegram-live|--telegram-bot-live|--telegram-device-live|--telegram-device-simulate"
        )
    source = Path(sys.argv[1]).resolve(strict=True)
    if subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=source, text=True
    ).strip() != PIN or subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=source
    ):
        raise SystemExit("Expected clean pinned Hermes checkout")
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        home = base / ".hermes"
        home.mkdir(mode=0o700)
        (home / "config.yaml").write_text(
            "plugins:\n  enabled: [hermes-telegram-auth]\nmodel:\n  provider: anthropic\n  default: fixture-model\n"
        )
        env = {
            "HOME": str(base),
            "HERMES_HOME": str(home),
            "HERMES_DISABLE_LAZY_INSTALLS": "1",
            "PATH": os.defpath,
        }
        if sys.argv[2] in ("--telegram-live", "--telegram-bot-live") and os.getenv(
            "SUBAUTH_SSH_PORT"
        ):
            env["SUBAUTH_SSH_PORT"] = str(int(os.environ["SUBAUTH_SSH_PORT"]))
            print("SSH helper home", home, flush=True)
        if sys.argv[2].startswith("--telegram-device-"):
            env["SUBAUTH_MODE"] = "native-cli"
        if sys.argv[2] in ("--telegram-bot-live", "--telegram-device-live"):
            import re

            from dotenv import dotenv_values

            path = Path.home() / ".config/hermes-telegram-auth/test.env"
            if (
                not path.is_file()
                or path.is_symlink()
                or path.stat().st_uid != os.getuid()
                or path.stat().st_mode & 0o077
            ):
                raise SystemExit(
                    "Expected a private test.env owned by this user (chmod 600)."
                )
            settings = dotenv_values(path, interpolate=False)
            owner = settings.get("TELEGRAM_ALLOWED_USERS") or ""
            token = settings.get("TELEGRAM_BOT_TOKEN") or ""
            if not re.fullmatch(r"[1-9][0-9]{0,15}", owner) or not re.fullmatch(
                r"[0-9]+:[A-Za-z0-9_-]{25,}", token
            ):
                raise SystemExit(
                    "Expected one Telegram owner ID and a dedicated bot token."
                )
            env.update(TELEGRAM_ALLOWED_USERS=owner, TELEGRAM_BOT_TOKEN=token)
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                str(Path(__file__).resolve()),
                "--child",
                str(source),
                sys.argv[2],
            ],
            check=False,
            env=env,
            cwd=base,
            timeout=1350 if sys.argv[2].endswith("-live") else 420,
        )
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        os.umask(0o077)
        try:
            run(
                Path(sys.argv[2]),
                sys.argv[3].endswith("-live"),
                sys.argv[3].startswith("--telegram-"),
            )
        except Exception as exc:  # noqa: BLE001 - redact OAuth exceptions at the process boundary
            Failure = getattr(sys.modules.get("chatgpt_auth"), "Failure", ())

            print(
                "Stopped:", str(exc) if isinstance(exc, Failure) else type(exc).__name__
            )
            sys.exit(1)
    else:
        main()

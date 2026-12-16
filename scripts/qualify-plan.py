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


def run(source, live):
    import httpx
    import providers
    from agent.credential_pool import load_pool

    sys.path.insert(0, str(HERE / "plan_oauth"))
    from provider import NAME, Plan, check, register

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
        if not live:
            from simulator import simulate

            simulate(client, host.read_text(), active)
            return
        plan = Plan(client, host.read_text())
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
    if len(sys.argv) != 3 or sys.argv[2] not in ("--simulate", "--live"):
        raise SystemExit(
            "Usage: python scripts/qualify-plan.py <hermes-checkout> --simulate|--live"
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
            "model:\n  provider: anthropic\n  default: fixture-model\n"
        )
        env = {
            "HOME": str(base),
            "HERMES_HOME": str(home),
            "HERMES_DISABLE_LAZY_INSTALLS": "1",
            "PATH": os.defpath,
        }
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
            timeout=LIVE_TIMEOUT + 180 if sys.argv[2] == "--live" else 420,
        )
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        os.umask(0o077)
        try:
            run(Path(sys.argv[2]), sys.argv[3] == "--live")
        except Exception as exc:  # noqa: BLE001 - redact OAuth exceptions at the process boundary
            Failure = getattr(sys.modules.get("provider"), "Failure", ())

            print(
                "Stopped:", str(exc) if isinstance(exc, Failure) else type(exc).__name__
            )
            sys.exit(1)
    else:
        main()

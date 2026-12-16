"""Test provider-owned OAuth storage on an isolated Hermes install with fake data."""

from pathlib import Path
import os
import json
import subprocess
import sys
import tempfile

PIN = "3158e0779add50282a6fa69e16e4eb2a26a9a623"
NAME = "subauth-plan-test"
FIXTURE = Path(__file__).resolve().parents[1] / "tests/fixtures/plan_provider.py"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def offline(event, args):
    if event in {
        "socket.connect",
        "socket.getaddrinfo",
        "socket.sendto",
        "subprocess.Popen",
        "os.posix_spawn",
        "os.system",
    }:
        raise PermissionError("External I/O disabled")


def child(source, step):
    home = Path(os.environ["HERMES_HOME"])
    require(
        sys.flags.isolated
        and Path.cwd() == Path.home()
        and home.is_relative_to(Path.cwd())
        and home.resolve() == home
        and (home / "plugins/model-providers" / NAME / "__init__.py").read_bytes()
        == FIXTURE.read_bytes(),
        "Expected isolated fixture",
    )
    sys.addaudithook(offline)
    import providers
    from agent.credential_pool import load_pool
    from hermes_cli.main import main as cli

    require(
        Path(providers.__file__).resolve().is_relative_to(source), "Unexpected host"
    )
    provider = NAME + os.environ.get("FIXTURE_SUFFIX", "")
    profile = providers.get_provider_profile(provider)
    require(profile is not None and callable(profile.auth_handler), "Missing provider")
    require(
        providers.get_provider_profile("codex")
        is providers.bundled_profile("openai-codex"),
        "Built-in registration changed",
    )

    commands = {
        "add-first": ["add", provider, "--label", "first"],
        "add-second": ["add", provider, "--label", "second"],
        "rotate": ["refresh", provider, "second"],
        "last": ["remove", provider, "first"],
        "remove": ["remove", provider, "second"],
    }
    if step in commands:
        sys.argv = ["hermes", "auth", *commands[step]]
        sys.exit(cli())

    pool = load_pool(provider)
    entries = pool.entries()
    if step == "empty":
        require(
            not entries and pool.select() is None,
            "Unrelated profile returned a credential",
        )
        return
    if step == "child":
        require([e.id for e in entries] == ["first"], "Review root fallback")
        require(pool.select().id == "first", "Review inherited selection")
        return
    ids = ["first", "second"] if step == "rotated" else ["first"]
    require([e.id for e in entries] == ids, "Unexpected account order")
    for row in entries:
        rotated = row.id == "second"
        require(
            row.access_token == ("rotated-" if rotated else "synthetic-") + row.id
            and row.refresh_token == ("next-" if rotated else "fixture-") + row.id
            and row.extra["client_id"] == "client-" + row.id
            and row.extra["sub"] == "subject-" + row.id
            and row.extra["id_token"] == "synthetic-id-" + row.id
            and "chatgpt.tokens.use.direct" in row.extra["scope"].split(),
            "Registration or token pair changed unexpectedly",
        )
    require(pool.select().id == "first", "Unexpected selected account")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python scripts/probe-provider-storage.py <clean-hermes-checkout>"
        )
    source = Path(sys.argv[1]).resolve(strict=True)
    require(
        subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=source, text=True
        ).strip()
        == PIN
        and not subprocess.check_output(["git", "status", "--porcelain"], cwd=source),
        "Expected clean pinned host",
    )
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        root = base / ".hermes"
        alice = root / "profiles/alice"
        bob = root / "profiles/bob"
        config = "model:\n  provider: anthropic\n  default: fixture-model\n"
        for home in (root, alice, bob):
            target = home / "plugins/model-providers" / NAME
            target.mkdir(parents=True)
            (target / "__init__.py").write_bytes(FIXTURE.read_bytes())
            (home / "config.yaml").write_text(config)

        def run(home, step, suffix=""):
            result = subprocess.run(
                [sys.executable, "-I", "-B", __file__, "--isolated", str(source), step],
                env={
                    "HOME": str(base),
                    "HERMES_HOME": str(home),
                    "PATH": os.defpath,
                    "HERMES_DISABLE_LAZY_INSTALLS": "1",
                    "FIXTURE_SUFFIX": suffix,
                },
                cwd=base,
                timeout=45,
                capture_output=True,
            )
            require(result.returncode == 0, f"Failed at {home.name}/{step}")
            for folder in (root, alice, bob):
                require(
                    (folder / "config.yaml").read_text() == config,
                    "Model configuration changed",
                )
                auth = folder / "auth.json"
                if auth.exists():
                    require(
                        not (auth.stat().st_mode & 0o077), "Store too broadly readable"
                    )
                    state = json.loads(auth.read_text())
                    require(
                        not state.get("active_provider"),
                        "Active provider marker changed",
                    )
                    require(
                        "openai-codex" not in state.get("credential_pool", {}),
                        "Native Codex pool unexpectedly populated",
                    )

        run(alice, "add-first")
        run(alice, "reload")
        run(bob, "empty")
        run(root, "empty")
        print(
            "PASS: named-profile grant survived restart and was absent from sibling and root"
        )
        run(alice, "add-second")
        run(alice, "rotate")
        run(alice, "rotated")
        run(alice, "remove")
        run(alice, "reload")
        print(
            "PASS: targeted rotation and removal preserved the first account and model config"
        )
        run(root, "add-first")
        run(bob, "child")
        print("OBSERVED: an empty named profile selected the root grant")

        # Keep the default provider populated and repeat with a separate
        # deterministic test key. A distinct pool name is not OS isolation.
        suffix = "-isolated"
        run(bob, "empty", suffix)
        run(bob, "add-first", suffix)
        run(bob, "reload", suffix)
        run(bob, "last", suffix)
        run(bob, "empty", suffix)
        run(root, "reload")
        print(
            "PASS: distinct provider key avoided root fallback before and after last removal"
        )


if __name__ == "__main__":
    if sys.argv[1:2] == ["--isolated"]:
        child(Path(sys.argv[2]), sys.argv[3])
    else:
        main()

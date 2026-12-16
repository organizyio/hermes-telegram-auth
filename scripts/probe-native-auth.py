"""Offline regression probe for Hermes v1.0.4 CLI behavior, never a plugin adapter.

Run with the Python interpreter from the pinned Hermes test installation.
Each CLI invocation runs in an isolated child with only synthetic data.
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile


PROVIDER = "openai-codex"

# Use -c so the CLI entry point is reachable only through the sandbox setup
# below. Never allow the probe to use an operator-supplied home or command.
CHILD = r"""
import sys
from pathlib import Path

def offline(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "socket.sendto", "subprocess.Popen", "os.posix_spawn", "os.system"):
        raise PermissionError("External I/O disabled for auth probe")

sys.addaudithook(offline)
import httpx
from unittest.mock import patch
from hermes_cli.main import main

label = "device" if sys.argv[1] == "auth" else sys.argv.pop(1)
sys.argv[0] = "hermes"

def reply(client, request, **kwargs):
    if request.url.host != "auth.openai.com" or request.method != "POST":
        raise RuntimeError("Unexpected HTTP request")
    match request.url.path:
        case "/api/accounts/deviceauth/usercode":
            body = dict(user_code="ABCD-1234", device_auth_id="probe", interval=3)
        case "/api/accounts/deviceauth/token":
            if label == "device":
                import time
                time.sleep(2)
            if label == "cancel":
                Path("interrupted").touch()
                raise KeyboardInterrupt()
            body = dict(authorization_code="synthetic", code_verifier="probe")
        case "/oauth/token":
            body = dict(access_token="synthetic-" + label, refresh_token="fixture-" + label)
        case _:
            raise RuntimeError("Unexpected HTTP request")
    return httpx.Response(200, request=request, json=body)

with patch.object(httpx.Client, "send", reply):
    sys.exit(main())
"""


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def invoke(home, label, *args):
    home.mkdir(exist_ok=True)
    result = subprocess.run(
        [sys.executable, "-I", "-c", CHILD, label, *args],
        env={"HOME": str(home), "HERMES_HOME": str(home / ".hermes"),
             "PATH": "/usr/bin:/bin", "TERM": "dumb"},
        cwd=home, stdin=subprocess.DEVNULL, capture_output=True, timeout=45,
    )
    if label == "cancel":
        check((home / "interrupted").exists(), "Device poll was not reached")
    else:
        check(result.returncode == 0, f"Unexpected CLI exit for {label}: {result.returncode}")


def state(home):
    path = home / ".hermes" / "auth.json"
    store = json.loads(path.read_text()) if path.exists() else {}
    rows = store.get("credential_pool", {}).get(PROVIDER, [])
    return store.get("active_provider"), rows


def add(home, label):
    invoke(home, label, "auth", "add", PROVIDER, "--label", label, "--no-browser")


def main():
    with tempfile.TemporaryDirectory() as root:
        alice = Path(root).resolve() / "alice"
        bob = Path(root).resolve() / "bob"
        add(alice, "cancel")
        check(state(alice) == (None, []), "Interrupted poll changed the pool")
        print("PASS: poll interruption left no active provider or pool entry")
        add(alice, "first")
        active, first = state(alice)
        check(active == PROVIDER and len(first) == 1, "First add activation changed")
        print("OBSERVED: first CLI add activated the previously unset provider")
        add(alice, "second")
        _, rows = state(alice)
        check(len(rows) == 2 and rows[0]["id"] != rows[1]["id"], "Expected independent rows")
        check([row["access_token"] for row in rows] == ["synthetic-first", "synthetic-second"],
              "Added account did not retain independent credentials")
        add(bob, "third")
        before = state(bob)
        check(len(before[1]) == 1 and before[1][0]["access_token"] == "synthetic-third",
              "Unexpected second home contents")
        check(state(alice)[1] == rows, "Second home affected first home")
        print("PASS: two independent accounts and a separate disposable home")
        invoke(alice, "remove", "auth", "remove", PROVIDER, "second")
        active, remaining = state(alice)
        check(active == PROVIDER and len(remaining) == 1 and remaining[0]["id"] == rows[0]["id"],
              "Targeted removal did not preserve the first account and provider")
        print("PASS: sequential removal preserved the other account and provider")
        add(alice, "replacement")
        check(len(state(alice)[1]) == 2, "Expected two entries before provider logout")
        invoke(alice, "logout", "logout", "--provider", PROVIDER)
        check(state(alice) == (None, []), "Provider logout behavior changed")
        check(state(bob) == before, "Provider logout affected a separate home")
        print("OBSERVED: provider logout removed both rows and cleared active provider")

        # A fresh home ensures this override cannot affect the baseline above.
        trial = Path(root).resolve() / "override"
        target = trial / ".hermes/plugins/model-providers/subauth-test"
        target.mkdir(parents=True)
        fixture = Path(__file__).resolve().parents[1] / "tests/fixtures/device_provider.py"
        (target / "__init__.py").write_bytes(fixture.read_bytes())
        add(trial, "override")
        events = (trial / ".hermes/device-events").read_text().splitlines()
        check(events == ["cli.add"], "Review CLI provider callback dispatch")
        check(len(state(trial)[1]) == 1, "Delegated CLI add did not save")
        print("OBSERVED: CLI offered add to auth_handler, then saved without device callbacks")


if __name__ == "__main__":
    main()

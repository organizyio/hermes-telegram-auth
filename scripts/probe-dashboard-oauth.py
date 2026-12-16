"""Offline evidence for the pinned dashboard contract. Never a plugin client."""

import asyncio
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch

PIN = "3158e0779add50282a6fa69e16e4eb2a26a9a623"
API = "/api/providers/oauth"
CODEX = API + "/openai-codex"


def require(condition, message):
    if not condition:
        print("CHECK FAILED: " + message, flush=True)
        raise RuntimeError(message)


def offline(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto",
                 "subprocess.Popen", "os.posix_spawn", "os.system"}:
        raise PermissionError("External I/O disabled for dashboard probe")


class Exchange:
    """Pause the fake provider response immediately before Hermes receives a grant."""

    def __init__(self):
        self.waiting = threading.Event()
        self.resume = threading.Event()
        self.worker = None

    def respond(self, request):
        import httpx

        require(request.url.host == "auth.openai.com" and request.method == "POST",
                "Unexpected HTTP request")
        match request.url.path:
            case "/api/accounts/deviceauth/usercode":
                data = dict(user_code="fixture", device_auth_id="fixture", interval=3)
            case "/api/accounts/deviceauth/token":
                data = dict(authorization_code="fixture", code_verifier="fixture")
            case "/oauth/token":
                self.worker = threading.current_thread()
                self.waiting.set()
                require(self.resume.wait(30), "Exchange wait timed out")
                data = dict(access_token="synthetic-access", refresh_token="synthetic-refresh")
            case _:
                raise RuntimeError("Unexpected provider endpoint")
        return httpx.Response(200, json=data, request=request)

    async def finish(self):
        self.resume.set()
        await asyncio.to_thread(self.worker.join, 15)
        require(not self.worker.is_alive(), "Dashboard worker did not exit")


def store(home):
    path = home / "auth.json"
    return json.loads(path.read_text()) if path.exists() else {}


def install_extension(home):
    target = home / "plugins" / "model-providers" / "subauth-test"
    target.mkdir(parents=True)
    fixture = Path(__file__).resolve().parents[1] / "tests/fixtures/device_provider.py"
    (target / "__init__.py").write_bytes(fixture.read_bytes())
    (target / "plugin.yaml").write_text(
        "name: subauth-test\nkind: model-provider\nversion: 0.0.1\ndescription: Offline fixture\n"
    )


def events(profile):
    path = profile / "device-events"
    return path.read_text().splitlines() if path.exists() else []


async def check_control(dashboard, alice, bob):
    control = API + "/subauth-control"
    denied = await dashboard.post(control + "/start?profile=bob")
    require(denied.status_code == 400, "Control leaked into an unconfigured profile")
    response = await dashboard.post(control + "/start?profile=alice")
    require(response.status_code == 200, f"Control start failed ({response.status_code})")
    data = response.json()
    require(data["user_code"] == "fixture-choice", "Control prompt mismatch")
    poll = control + "/poll/" + data["session_id"]
    for _ in range(60):
        status = (await dashboard.get(poll + "?profile=alice")).json()["status"]
        if status != "pending":
            break
        await asyncio.sleep(0.1)
    require(status == "approved", "Control did not complete")
    expected = ["registered", "subauth-control.start", "subauth-control.poll", "subauth-control.save"]
    require(events(alice) == expected and not events(bob), "Unexpected provider callback sequence")
    require(not store(alice), "Control unexpectedly created a host credential")
    print("PASS: profile-local registration and distinct provider start, poll and save")


async def exercise(source, root, extensions):
    import httpx
    from hermes_cli import web_server

    require(Path(web_server.__file__).resolve().is_relative_to(source), "Wrong host installation")
    alice, bob = [root / "profiles" / name for name in ("alice", "bob")]
    config = "model:\n  provider: anthropic\n  default: fixture-model\n"
    for profile in (alice, bob):
        profile.mkdir(parents=True)
        (profile / "config.yaml").write_text(config)

    if extensions:
        install_extension(alice)

    def client():
        return httpx.AsyncClient(transport=httpx.ASGITransport(app=web_server.app),
                                 base_url="http://127.0.0.1",
                                 headers={"X-Hermes-Session-Token": os.environ["HERMES_DASHBOARD_SESSION_TOKEN"]})

    async def signed_in(dashboard, profile):
        response = await dashboard.get(API, params={"profile": profile})
        require(response.status_code == 200, "Catalog failed")
        card = next(item for item in response.json()["providers"] if item["id"] == "openai-codex")
        return card["status"]["logged_in"]

    async with client() as guest:
        guest.headers.clear()
        denied = await guest.post(CODEX + "/start?profile=alice")
        require(denied.status_code in (401, 403), f"Unexpected guest response {denied.status_code}")
    print("PASS: unauthenticated start denied")

    async with client() as observer:
        require(await signed_in(observer, "alice") is False, "Expected a clean profile")
        if extensions:
            await check_control(observer, alice, bob)
    prior = events(alice)

    for cancel in (True, False):
        exchange = Exchange()
        with patch.object(httpx.HTTPTransport, "handle_request", lambda _, req: exchange.respond(req)):
            async with client() as dashboard:
                start = await dashboard.post(CODEX + "/start?profile=alice")
                require(start.status_code == 200, f"Start failed ({start.status_code})")
                data = start.json()
                require(data["flow"] == "device_code" and data["user_code"] == "fixture"
                        and data["verification_url"] == "https://auth.openai.com/codex/device",
                        "Unexpected device prompt")
                sid = data["session_id"]
                poll = CODEX + "/poll/" + sid
                stop = API + "/sessions/" + sid
                require((await dashboard.get(poll + "?profile=alice")).json()["status"] == "pending",
                        "Missing pending state")
                require((await dashboard.get(poll + "?profile=bob")).status_code == 400,
                        "Wrong profile could poll")
                require((await dashboard.delete(stop + "?profile=bob")).status_code == 400,
                        "Wrong profile could cancel")
                require(await asyncio.to_thread(exchange.waiting.wait, 15), "Exchange never reached")
                if cancel:
                    require((await dashboard.delete(stop + "?profile=alice")).json()["ok"] is True,
                            "Cancel failed")
            # No initiating client remains. The dashboard still owns the worker.
            await exchange.finish()
            async with client() as observer:
                result = await observer.get(poll + "?profile=alice")
                require(not store(bob) and not store(root), "Unrelated store changed")
                if cancel:
                    state = store(alice)
                    require(result.status_code == 404 and not any(
                        state.get(key) for key in ("providers", "credential_pool", "active_provider")),
                            "Cancelled session survived or wrote credentials")
                    print("PASS: profile mismatch rejected, cancellation during exchange prevented save")
                    continue
                require(result.json()["status"] == "approved", "Approval missing")
                saved = store(alice)
                require(saved["providers"]["openai-codex"]["tokens"]["access_token"] == "synthetic-access",
                        "Expected host-owned grant missing")
                require((alice / "config.yaml").read_text() == config, "Model configuration changed")
                print("OBSERVED: worker saved after client exit, model configuration unchanged")
                require(saved.get("active_provider") == "openai-codex", "Activation behavior changed")
                print("OBSERVED: previously unset active provider marker now set")
                late = await observer.delete(stop + "?profile=alice")
                require(late.json()["ok"] is True and store(alice) == saved,
                        "Post-approval cancellation behavior changed")
                print("OBSERVED: late cancel acknowledged without undoing the write")
                require(await signed_in(observer, "alice") is True, "Missing catalog login")
                require(await signed_in(observer, "bob") is False, "Other profile inherited login")
                print("PASS: only the intended profile reported a login")
                removal = await observer.delete(CODEX + "/accounts/fixture?profile=alice")
                require(removal.status_code == 400, "Review account-specific disconnect support")
                logout = await observer.delete(CODEX + "?profile=alice")
                require(logout.status_code == 200 and logout.json()["ok"] is True,
                        f"Disconnect failed ({logout.status_code})")
                require(not store(alice).get("providers", {}).get("openai-codex")
                        and not store(alice).get("active_provider"), "Disconnect behavior changed")
                require(await signed_in(observer, "alice") is False, "Unexpected login after logout")
                require((alice / "config.yaml").read_text() == config, "Logout changed model configuration")
                print("OBSERVED: per-account endpoint rejected Codex, provider disconnect cleared marker")

    if extensions:
        require(events(alice) == prior and not events(bob) and not events(root),
                "Codex routing changed, review provider callbacks")
        print("OBSERVED: built-in Codex flow skipped the registered device callbacks")


def main():
    if len(sys.argv) != 2 and sys.argv[2:] != ["--extensions"]:
        raise SystemExit("Usage: python scripts/probe-dashboard-oauth.py <clean-hermes-checkout> [--extensions]")
    source = Path(sys.argv[1]).resolve(strict=True)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
    require(revision == PIN and not subprocess.check_output(["git", "status", "--porcelain"], cwd=source),
            "Use a clean checkout of the pinned Hermes revision")
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        env = dict(HOME=str(base), HERMES_HOME=str(base / "host"), PATH=os.defpath,
                   HERMES_DISABLE_LAZY_INSTALLS="1", HERMES_DASHBOARD_SESSION_TOKEN=secrets.token_urlsafe(32))
        child = subprocess.run([sys.executable, "-I", "-B", __file__, str(source), *sys.argv[2:], "--isolated"],
                               cwd=base, env=env, timeout=100, capture_output=True, text=True)
        for line in child.stdout.splitlines():
            if line.startswith(("PASS: ", "OBSERVED: ", "CHECK FAILED: ")):
                print(line)
        require(child.returncode == 0, "Dashboard probe failed")


if __name__ == "__main__":
    if sys.argv[-1] == "--isolated":
        require(sys.flags.isolated and Path.cwd() == Path.home()
                and os.environ["HERMES_HOME"] == str(Path.cwd() / "host")
                and not Path("host").exists(), "Expected an empty isolated home")
        sys.addaudithook(offline)
        asyncio.run(exercise(Path(sys.argv[1]), Path("host").resolve(), "--extensions" in sys.argv))
    else:
        main()

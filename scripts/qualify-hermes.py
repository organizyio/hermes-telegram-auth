"""Exercise real Hermes discovery and dispatch in a disposable home, without a bot."""

import argparse
import asyncio
import inspect
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PIN = "3158e0779add50282a6fa69e16e4eb2a26a9a623"
PLUGIN = "hermes-telegram-auth"
ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


async def probe(source, home):
    require(sys.flags.isolated and Path.cwd() == home.parent and os.environ.get("HERMES_HOME") == str(home),
            "Run through the disposable host launcher")
    from gateway.session import Platform, SessionSource
    from hermes_cli import plugins
    from hermes_cli.plugin_command_dispatch import invoke_plugin_command

    require(Path(plugins.__file__).resolve().is_relative_to(source),
            "Install Hermes from the requested checkout in editable mode")
    plugins.discover_plugins()
    commands = plugins.get_plugin_commands()
    require(commands.get("subauth", {}).get("plugin") == PLUGIN, "Plugin did not register /subauth")
    handler = plugins.get_plugin_command_handler("subauth")
    require(callable(handler), "Hermes could not resolve /subauth")
    require(Path(inspect.getfile(handler)).resolve().is_relative_to(home / "plugins" / PLUGIN),
            "Command did not originate in the disposable install")

    actor = SessionSource(platform=Platform.TELEGRAM, chat_id="1234", user_id="1234", chat_type="dm")
    context = dict(source=actor, platform="telegram", session_id="test", session_key="synthetic")
    # Check opt-in identity forwarding independently of the plugin's current signature.

    def identity(raw_args, *, source, platform, session_id, session_key):
        return source, platform, session_id, session_key

    require(invoke_plugin_command(identity, "", **context) == (actor, "telegram", "test", "synthetic"),
            "Command dispatch changed its identity contract")
    for args in ("help", "status", "unknown synthetic-marker"):
        reply = invoke_plugin_command(handler, args, **context)
        if inspect.isawaitable(reply):
            reply = await reply
        require(isinstance(reply, str) and reply.strip() and "synthetic-marker" not in reply,
                "Missing response or raw argument echo")
        if args == "help":
            require("/subauth" in reply, "Help lacks command name")
        if args == "status":
            require(any(term in reply.lower() for term in ("unavailable", "not implemented")),
                    "Unconfigured status did not report unavailable authentication")

    # Hermes runs synchronous slash handlers on a worker thread. Bind only
    # the answer transport and exercise the actual host picker and dispatcher.
    from hermes_cli.plugin_choices import bind_asker

    def choose(question, labels):
        require(labels == ["ChatGPT", "Claude", "Help"], "Unexpected diagnostic choices")
        return labels[0]

    with bind_asker(choose):
        reply = await asyncio.to_thread(invoke_plugin_command, handler, "menu", **context)
        require(reply.startswith("ChatGPT") and "unavailable" in reply,
                "Native picker did not dispatch a diagnostic")

    from providers import get_provider_profile
    profile = get_provider_profile("openai-codex")
    require(profile is not None, "Missing built-in ChatGPT provider profile")
    hooks = {key: callable(getattr(profile, key, None)) for key in (
        "start_device_login", "poll_device_login", "save_device_login",
        "account_status", "disconnect_account",
    )}
    require(not list(home.rglob("auth.json")), "Unexpected credential store creation")
    # Inventory only. A new public name does not establish safe provider behavior.
    names = [name for name in dir(plugins.PluginContext) if not name.startswith("_")]
    require("register_command" in names, "Public register_command missing")
    print(json.dumps({
        "discovery": "passed", "dispatch": "passed", "picker": "passed", "telegram": "synthetic",
        "public_context_candidates": [name for name in names if any(
            word in name for word in ("auth", "credential", "profile", "login", "model", "account")
        )],
        "provider_auth": "unqualified", "codex_profile_hooks": hooks,
    }, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-source", required=True, type=Path)
    parser.add_argument("--latest-release", metavar="TAG", help="Observe this release tag instead of the pin")
    args = parser.parse_args()
    source = args.host_source.resolve(strict=True)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
    if args.latest_release:
        tag = f"refs/tags/{args.latest_release}^{{commit}}"
        expected = subprocess.check_output(["git", "rev-parse", "--verify", tag], cwd=source, text=True).strip()
    else:
        expected = PIN
    require(revision == expected, "Unexpected Hermes revision")
    require(not subprocess.check_output(["git", "status", "--porcelain"], cwd=source),
            "Use a clean disposable Hermes checkout")
    print(f"Hermes {revision} ({'release observation' if args.latest_release else 'pinned'})", flush=True)
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        home = base / "hermes-home"
        target = home / "plugins" / PLUGIN
        target.mkdir(parents=True)
        for path in [ROOT / "plugin.yaml", *ROOT.glob("*.py")]:
            shutil.copyfile(path, target / path.name)
        (home / "config.yaml").write_text(f"plugins:\n  enabled: [{PLUGIN}]\n  disabled: []\n")
        subprocess.run(
            [sys.executable, "-I", "-B", __file__, "--probe", str(source), str(home)],
            cwd=base, env={"HOME": str(base), "HERMES_HOME": str(home), "PATH": os.defpath},
            timeout=120, check=True,
        )


if __name__ == "__main__":
    if sys.argv[1:2] == ["--probe"]:
        asyncio.run(probe(Path(sys.argv[2]), Path(sys.argv[3])))
    else:
        main()

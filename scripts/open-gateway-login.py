"""Open an owner-requested ChatGPT login locally over an existing trusted SSH route."""

import argparse
import shlex
import subprocess
import webbrowser
from urllib.parse import parse_qs, urlsplit

READ = """
import socket,sys
with socket.socket(socket.AF_UNIX) as peer:
    peer.settimeout(930)
    peer.connect(sys.argv[1])
    with peer.makefile("rb") as stream:
        sys.stdout.buffer.write(stream.readline(8192))
        sys.stdout.buffer.flush()
        stream.read(1)
"""


def validate(url, port):
    parts = urlsplit(url)
    query = parse_qs(parts.query, keep_blank_values=True)
    if (
        parts.scheme != "https"
        or parts.netloc != "auth.openai.com"
        or parts.path != "/api/accounts/authorize"
        or parts.fragment
        or query.get("client_id") != ["dynamic_agent_client"]
        or query.get("redirect_uri") != [f"http://127.0.0.1:{port}/auth/callback"]
        or query.get("code_challenge_method") != ["S256"]
    ):
        raise SystemExit("Unexpected sign-in request")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "host", help="Trusted SSH alias for the dedicated gateway account"
    )
    parser.add_argument("home", help="Absolute remote HERMES_HOME")
    parser.add_argument("port", type=int, help="SUBAUTH_SSH_PORT on the gateway")
    parser.add_argument(
        "--ssh-config", help="Path to a trusted SSH client configuration"
    )
    args = parser.parse_args()
    if not args.home.startswith("/") or not 1024 <= args.port <= 65535:
        parser.error("Expected an absolute home and unprivileged port")
    remote = shlex.join(
        ["python3", "-c", READ, args.home + "/subauth-browser/pending.sock"]
    )
    forward = f"127.0.0.1:{args.port}:127.0.0.1:{args.port}"
    with subprocess.Popen(
        [
            "ssh",
            "-T",
            *(["-F", args.ssh_config] if args.ssh_config else []),
            "-o",
            "ExitOnForwardFailure=yes",
            "-o",
            "ControlMaster=no",
            "-S",
            "none",
            "-L",
            forward,
            "--",
            args.host,
            remote,
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
    ) as proc:
        try:
            url = proc.stdout.readline(8192).decode("ascii").strip()
            validate(url, args.port)
            if not webbrowser.open_new_tab(url):
                raise SystemExit("No local browser")
            if proc.wait(timeout=930):
                raise SystemExit("SSH disconnected. Check sign-in status in Telegram.")
        finally:
            if proc.poll() is None:
                proc.terminate()


if __name__ == "__main__":
    main()

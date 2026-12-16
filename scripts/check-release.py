#!/usr/bin/env python3
"""Check private, human-reviewed acceptance records without printing their contents."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PHASES = ("v0.1.0", "v0.2.0", "v1.0.0")
COMMON = ("ci", "install", "authorization", "callbacks", "redaction", "docs")
CORE = ("login", "status", "inference", "refresh", "cancel", "restart", "isolation", "logout")
ACCOUNTS = ("accounts", "fallback")


def template(phase, plugin, host):
    if not re.fullmatch("[0-9a-f]{40}", host) or host == "0" * 40:
        raise ValueError
    checks = list(COMMON)
    actions = CORE if phase == PHASES[0] else CORE + ACCOUNTS
    checks.extend("chatgpt-" + action for action in actions)
    if phase == PHASES[-1]:
        checks.extend("claude-" + action for action in actions)
        checks.extend(("remote-completion", "cross-provider"))
    return {
        "phase": phase, "plugin": plugin, "hermes": host,
        "checks": {name: {"passed": False, "sha256": ""} for name in checks},
    }


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def verify(path, expected):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError
    checks = data.get("checks")
    if not isinstance(checks, dict) or checks.keys() != expected["checks"].keys():
        raise ValueError
    if data != {**expected, "checks": checks}:
        raise ValueError
    for name, entry in checks.items():
        if not isinstance(entry, dict) or entry.get("passed") is not True:
            raise ValueError
        note = path.parent / (name + ".txt")
        if note.is_symlink() or not note.is_file():
            raise ValueError
        content = note.read_bytes()
        if not content.strip() or entry != {
            "passed": True, "sha256": hashlib.sha256(content).hexdigest()
        }:
            raise ValueError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=PHASES)
    parser.add_argument("--host-sha", required=True)
    parser.add_argument("--template", action="store_true")
    parser.add_argument("manifest", type=Path, nargs="?")
    args = parser.parse_args()
    if args.template == bool(args.manifest):
        parser.error("Supply a manifest or --template")
    try:
        def git(*command):
            return subprocess.check_output(
                ["git", *command], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
            ).strip()

        if git("status", "--porcelain", "--untracked-files=all"):
            sys.exit("Blocked: use a clean release checkout.")
        expected = template(args.phase, git("rev-parse", "HEAD"), args.host_sha)
        if args.template:
            print(json.dumps(expected, indent=2))
            return
        verify(args.manifest, expected)
    except (OSError, ValueError, RecursionError, subprocess.CalledProcessError):
        sys.exit("Blocked: incomplete, invalid or mismatched evidence. See docs/release-acceptance.md.")
    print("Acceptance record integrity verified. Human release review required.")


if __name__ == "__main__":
    main()

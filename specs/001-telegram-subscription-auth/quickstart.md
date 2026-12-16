# Pilot Quickstart

```sh
make check
./scripts/speckit.sh version
```

With a Hermes host available, run the plugin doctor with a disposable home as
shown in README.md. Install the plugin and invoke `/subauth menu` or `/subauth status` to inspect
its explicitly unavailable authentication status.

For work on this feature from main:

```sh
SPECIFY_FEATURE_DIRECTORY=specs/001-telegram-subscription-auth .specify/scripts/bash/check-prerequisites.sh --json --require-tasks --include-tasks
```

Then use the generated `$speckit-analyze` skill to review the packet before
implementing the unchecked tasks. Use synthetic
credentials for automated tests. Live acceptance requires owner consent in
the provider browser and a disposable environment. Save only redacted outcomes.

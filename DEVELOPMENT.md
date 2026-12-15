# Development

## Local setup

Use Python 3.11+, Make, Git, and [uv](https://docs.astral.sh/uv/). The pinned
pre-commit wrapper installs its isolated tool environment on first use. Markdown
linting installs pinned Node.js 22.24.0 automatically; no global Node.js installation
is required. First-time setup needs network access.

```sh
./scripts/precommit.sh install
make check
make lint
```

`make check` runs repository checks and any product checks added by the project.
`make lint` runs pinned pre-commit hooks over tracked files: file hygiene, JSON/YAML,
Markdown, and Citation File Format validation. Hooks may fix whitespace; review
and stage those changes before committing. To run one hook:

```sh
./scripts/precommit.sh run markdownlint-cli2 --all-files
```

Use `make test` for the checks currently assigned to the project's test target.
Product repositories should add their own formatter, type checker, build, tests,
and release checks. CI runs both `make check` and `make lint`.

## Development container

Open the repository using VS Code's **Dev Containers: Reopen in Container**, or
create a GitHub Codespace. Docker or a compatible container environment is needed
for local use. The container uses a digest-pinned Python 3.12 image and uv 0.11.7,
works as the non-root `vscode` user, installs the local Git hook, and runs
`make check` after creation. Run `make lint` before submitting a change.

The container does not install Hermes, sign in to providers, or mount host
credentials or the Docker socket. Install optional runtime dependencies only when
your task needs them. Test plugins with a disposable host profile.

## Specifications and upstream assets

Follow [the Spec Kit workflow](docs/spec-kit.md) for substantial features.
Generated upstream assets under `.agents/` and `.specify/` are maintained through
pinned upgrades. Their original formatting is excluded from hygiene/Markdown
hooks; project-owned prose and the constitution remain checked.

## Updating tools

Review version and source changes, update the corresponding pins, and run both
checks. Pre-commit hook revisions are commit hashes; the wrapper pins pre-commit.
The dev container pins the base image digest and uv. Record actual release metadata
in `CITATION.cff` only when a release exists; keep attribution accurate.

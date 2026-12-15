# Spec Kit workflow

Use [GitHub Spec Kit](https://github.com/github/spec-kit) for substantial features.
This repository includes upstream-generated Codex skills, shared scripts, templates,
and a local constitution. The release and source commit are recorded in
`.specify/toolchain.json`. The wrapper uses an exact CLI package version and does
not install or change a global tool. Python 3.11+ and uv are required.

```sh
./scripts/speckit.sh version
```

In Codex, invoke the generated skills in order (one at a time):

```text
$speckit-constitution Review the existing project principles for this project.
$speckit-specify Describe the user problem, behavior, and acceptance criteria.
$speckit-clarify
$speckit-plan Define architecture, interfaces, compatibility, and verification.
$speckit-tasks
$speckit-analyze
$speckit-implement
$speckit-converge
```

Review each artifact before continuing. Keep feature documents under
`specs/<number>-<feature>/`. Record implementation evidence against the acceptance
criteria; a completed planning document is not proof that the feature works.
Small fixes may use an issue and pull request with a reproduction and verification.

## Other agents

The checked-in skills target Codex. Use the pinned CLI's integration support for
other agents; inspect the result before committing generated files:

```sh
./scripts/speckit.sh integration --help
./scripts/speckit.sh integration install claude
```

Do not store credentials or machine-specific agent settings in Git. Generated
Spec Kit skills are reusable instructions, not local credentials.

## Upgrades

Update the exact version and matching upstream source commit in
`.specify/toolchain.json` in a dedicated change. Read upstream upgrade guidance,
run `./scripts/speckit.sh integration upgrade --help`, and regenerate in a clean
checkout. Review the generated diff, preserve the project constitution and specs,
and run `make check`. Never rerun initialization with `--force` over existing work
without reviewing what it will replace.

## Boundaries

Spec Kit owns feature specifications and plans. AOK may supply portable agent
roles and policy; swarmd may coordinate runtime attempts and leases. Integration
with those projects is future work. Do not maintain duplicate feature task lists
in multiple systems without an explicit synchronization contract.

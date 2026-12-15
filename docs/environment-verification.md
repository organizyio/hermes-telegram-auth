# Agent Environment Verification

## Scope

Repository entry points, schema validation, native setup, and non-root container
behavior are checked independently of desktop selection and platform publication.
Consult this PR's CI checks for exact head-commit results.

## Live Codex Cloud execution

A fresh default Codex Cloud task checked out commit `45be2fc9040db668f0f23f6abcdc4756de420385`
on `feat/agent-environments`. The task's command records confirm exit status zero
for bootstrap twice, full verification (`make check`, `make lint`, schema checks),
and all four environment boundary tests. Runtime: Debian 13, Linux x86_64,
Python 3.12.14. The final checkout was clean; all pinned tool versions matched.
Private task identifiers and command receipts are retained by the maintainer.

This verifies live execution in the default managed runtime. It does not establish
publication of a reusable repository-specific environment. The local receipt's
`managed_cloud_receipt` remains `null`.

## Managed-platform acceptance

| Surface | Status | Required evidence |
| --- | --- | --- |
| Codex fresh default cloud task | Passed at SHA above | Actual command records inspected |
| Codex reusable cloud environment | Pending | Published environment/version and fresh task |
| Codex local desktop selection/actions | Blocked | Computer-use access to the application is denied; app-selected action/worktree result still needed |
| Editor cloud managed Build | Blocked | Browser dashboard requires account sign-in; successful active Build/version and fresh task still needed |
| Local editor worktree UI | Pending | Native folder selection encountered computer-use capture errors; fresh worktree/setup result still needed |

Configuration files and container command simulation alone do not satisfy the
pending rows. No provider credentials are required for scaffold checks.

## macOS CI

The workflow uses the supported `macos-15` image explicitly and cancels superseded
runs for the same pull request. Earlier `macos-latest` jobs remained queued
without a runner assignment; no setup failure was reported. Pinning the image
removes moving-label ambiguity but does not establish the cause of that queue.
The GitHub checks remain the source of truth for the latest macOS execution.

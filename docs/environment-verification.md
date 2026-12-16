# Agent Environment Verification

## Scope

Repository entry points, schema validation, native setup, and non-root container
behavior are checked independently of desktop selection and platform publication.
Consult this PR's CI checks for exact head-commit results.

## Published Codex Cloud environment

Personal environment `hermes-telegram-auth-development` was published with Only me
visibility, repository `organizyio/hermes-telegram-auth`, and exact commit pin
`d3fbe0c6c7d9944e0441e6a058ee55259560b89f`.
The install script delegates to the repository bootstrap and full verification;
the Start skill follows `.agents/skills/start-environment/SKILL.md`.

A fresh task selected that named environment. Its platform status confirmed the
source version equals the latest published version. Command records were
inspected: bootstrap twice, full verification (schema, `make check`, `make lint`),
and all four environment boundary tests exited zero. Initial and final HEAD
matched the pin, and both Git statuses were clean. Runtime: Debian 13.7,
Linux x86_64, Python 3.12.14. All pinned development tools matched.

Restricted networking remained enforced, with package-manager domains and the
single additional host `cursor.com`. A fresh schema request returned HTTP 200 and
matched the reviewed SHA-256. No provider secrets, runtime credentials, source
changes, or Git identity changes were introduced by the verification tasks.

The original setup instances retained an older network policy after the draft
save. The fresh tasks received the published policy and verified actual access.

Private environment/version/task identifiers, publication observations, and
command receipts are retained by the maintainer. The local receipt remains
`managed_cloud_receipt: null`; publication is established by independent platform
metadata. These environments intentionally retain the tested commit pins even
when later documentation updates advance the PR branches.

## Earlier default Codex Cloud execution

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
| Codex reusable cloud environment | Passed at published pin above | Published source version and fresh-task command records inspected |
| Codex local desktop selection/actions | Blocked | Computer-use access to the application is denied; app-selected action/worktree result still needed |
| Editor cloud managed Build | Blocked | Account has exhausted included Cloud Agent usage; successful active Build/version and fresh task still needed |
| Local editor worktree UI | Passed as described below | App-created worktree, automatic setup, integrated-terminal verification |

Configuration files and container command simulation alone do not satisfy the
pending rows. No provider credentials are required for scaffold checks.

## Editor cloud launch

A cloud task was submitted from the signed-in Grok Build desktop for the template
feature branch. The service rejected it before execution: "You’ve used all
included Cloud Agent usage" and "Enable on-demand usage to continue using Cloud
Agents." Billing settings were not changed. This account-level limit blocks live
cloud verification for both repositories; no successful Build or task is claimed.
The separate browser environment dashboard also requires sign-in.

## Desktop worktree execution

Grok Build 3.34.23 selected the feature branch and created a new local worktree.
The UI confirmed automatic setup completed. Its integrated terminal then ran
bootstrap twice, full verification, and all four boundary tests with combined
exit status zero. Runtime: macOS x86_64, Python 3.14.6. Tested commit:
`d93764aeef8fc272da99d3d5c870e969e77c4fb0`.
The receipt records a clean checkout (`dirty: false`).

The agent response itself hit the account usage limit. The terminal results were
observed directly, so this establishes desktop setup and command execution but
makes no claim about agent response availability or Codex desktop actions.

## macOS CI

The workflow uses the supported `macos-15-intel` image explicitly and cancels superseded
runs for the same pull request. This matches the x86_64 desktop smoke-test
architecture. Earlier ARM jobs (`macos-latest` and `macos-15`) remained queued
without a runner assignment; no setup failure was reported. Pinning the image
removes moving-label ambiguity but does not establish the cause of that queue.
The GitHub checks remain the source of truth for the latest macOS execution.

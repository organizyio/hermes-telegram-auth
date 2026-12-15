# Agent Environment Verification

## Scope

Repository entry points, configuration parsing/schema validation, native clean
setup, and non-root container behavior are checked independently of managed
platform setup. Consult this PR's CI checks for exact head-commit results.

## Managed-platform acceptance

| Surface | Status | Required evidence |
| --- | --- | --- |
| Codex local desktop selection/actions | Not verified | App-selected environment and successful action/worktree setup |
| Codex Cloud managed environment | Not verified | Published environment/version, fresh task, exact SHA, check results |
| Editor cloud managed Build | Not verified | Successful active Build/version, fresh task, exact SHA, check results |
| Local editor worktree UI | Not verified | Fresh worktree and setup result |

Configuration files and Linux container command simulation alone do not satisfy
these rows. No provider credentials are required for the scaffold checks.

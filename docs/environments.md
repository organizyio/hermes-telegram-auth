# Local and Cloud Agent Environments

## Shared entry points

From the selected repository root:

```sh
./scripts/bootstrap.sh
./scripts/verify-environment.sh --full
```

Bootstrap requires Git, Make, and Python 3.11+ with `venv`. It installs the exact
versions in `requirements-dev.txt` into `.venv`, warms pinned pre-commit hooks and
the reviewed environment schema, and optionally installs the local Git hook.
It is safe to repeat. `--no-hooks` skips Git hook installation for CI/cloud setup.
It does not install agents, change Git identity, copy `.env` files, or authenticate
to providers. Application dependencies remain the product's responsibility.

Native scripts support macOS and Linux. On Windows, use WSL2 or a Linux development
container; native PowerShell setup is not supplied. Worktree installations are
independent; do not copy or symlink a `.venv` between checkouts.

Verification checks exact tool versions and the adapter configuration. `--full`
also runs `make check` and `make lint`. It writes `.tmp/environment-receipt.json`
with the commit, dirty flag, OS/architecture, tool versions, and actual check
results. It never captures environment variables, tokens, Git identity, or private
URLs. `managed_cloud_receipt` stays null: repository scripts cannot certify the
platform on which they run. Record real platform IDs and Build URLs separately.
A non-full receipt is tool/config readiness only, not product-test acceptance.

## Local Codex

`.codex/environments/environment.toml` uses the version-1 setup/actions layout
seen in [the upstream environment file](https://github.com/openai/codex/blob/8f3431054fe44dbf0d901bb12c522bb87c64fd47/.codex/environments/environment.toml).
It calls the shared bootstrap and provides Verify environment, Check, and Lint
actions. Review/select it in the desktop app's local-environment settings before
use; setup runs when a new worktree is created, not on every ordinary CLI launch.
An existing checkout can call the scripts directly. No model, provider, sandbox,
or account settings are imposed.

Only this shared environment file is allowed under `.codex/`; credentials and
machine-local files remain ignored and are rejected by repository checks if staged.
See [the official local-environment guide](https://learn.chatgpt.com/docs/environments/local-environment).
Configuration parsing and script execution can be verified without claiming that
the desktop application's worktree selection UI was exercised.

## Local editor and worktrees

Open the checkout in Cursor/Grok and run the shared scripts in its terminal, or
use the existing `.devcontainer/devcontainer.json` with a supported Dev Containers
client. The container's post-create command bootstraps and fully verifies setup
as the non-root development user.

`.cursor/worktrees.json` sets `setup-worktree-unix` to the same bootstrap for
macOS/Linux worktrees. It never copies another checkout's secrets. Existing
worktrees can run bootstrap manually. See
[the official worktree configuration](https://docs.grok.com/build/agents-window/configuration/worktrees).

## Codex Cloud

Codex Cloud environments are configured and published through the platform;
a repository JSON file does not create one. For each repository:

1. Create a personal environment, select the repository through your connected
   GitHub/GitLab account, and pin the reviewed commit containing this setup. The
   verified setup draft supports an exact commit pin. While the PRs are drafts,
   do not assume the default branch already contains their files.
2. Run the install script from the selected repository's actual mount directory
   (the saved Cloud wrapper can `cd` there first), delegating to:

   ```sh
   ./scripts/bootstrap.sh --no-hooks && ./scripts/verify-environment.sh --full
   ```

3. Use the repository's `start-environment` skill as startup guidance. This
   template and diagnostic plugin need no long-running application service.
4. Permit package-manager/GitHub/Node download hosts plus `cursor.com` for the
   pinned public schema during setup. Add no provider credentials for scaffold work.
5. Review setup results, save and publish, then run full verification in a fresh
   task. Record its environment/version/task identifier and exact checkout SHA.

The current Cloud install/start-skill flow is distinct from legacy setup and
maintenance scripts; use the surface actually offered by your account. Publishing
captures prepared files; installing dependencies in one task alone does not prove
that a fresh task uses a published environment. See
[the official cloud guide](https://learn.chatgpt.com/docs/environments/cloud-environments).

## Managed editor cloud

`.cursor/environment.json` reuses `.devcontainer/Dockerfile` and calls the shared
bootstrap/verification from the repository root. Its `build` paths are relative
to `.cursor/`, as required by the platform. The base image contains tools only;
the platform checks out the project. There are no unnecessary startup services.

1. Add the repository to an environment under your account and explicitly select
   its `.cursor/environment.json` as the configuration source. Saved environments
   may otherwise ignore the file.
2. Review any organization/team base configuration that overrides the image.
3. Save and build. Confirm a successful active Build and the repository SHA it used.
4. Start a fresh agent, select the intended branch, rerun bootstrap if dependencies
   differ from the Build, and run full verification. Record Build/environment/run
   IDs and the actual checkout SHA. A previous successful Build may remain active
   after a failed one; do not mistake it for validation of the new configuration.

Default-branch Builds and feature-branch checkouts are distinct. Self-hosted
machines do not boot managed Builds and should run the native bootstrap instead.
See [configuration in code](https://docs.grok.com/build/agents-window/cloud-agent/configuration-in-code),
[Docker path rules](https://docs.grok.com/build/agents-window/cloud-agent/docker-image),
and [Build behavior](https://docs.grok.com/build/agents-window/cloud-agent/builds).

## Verification and evidence

CI runs clean-checkout bootstrap twice on Ubuntu/macOS, full verification, and
configuration entry-point checks. A container job exercises the dev-container
post-create command and the cloud install command in disposable non-root clones.
This validates scripts and image behavior, not a managed vendor Build or UI.

For a live cloud acceptance record, include the platform, environment/version,
Build/task URL or identifier, exact Git SHA, tool versions, and check results from
a fresh run. Keep private IDs/URLs in private task evidence when appropriate.
Until that record exists, label managed-cloud execution **not verified**. See
[the environment verification record](environment-verification.md).

## Updating and extending

Keep setup logic in the shared scripts; adapters only delegate to them. Extend
project-specific dependencies and `make check` without embedding machine paths.
Review all exact tool pins and the Docker digest in a focused change. The public
cloud schema is cached by URL and SHA-256 from `config/environment-schema.json`;
a changed upstream schema fails closed until the pin is reviewed. Verification
uses the prepared cache and never downloads a schema itself.

Agent binaries, subscription login, account Git credentials, model choices, and
cloud secrets belong to the user's machine/platform settings. Use your own GitHub
account and repository-local Git identity for commits; setup never sets either.

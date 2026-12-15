# Plugin design

The repository root is the native Hermes plugin root: `plugin.yaml` and
`__init__.py` exporting `register(ctx)`. It is a general command plugin, not a
`kind: model-provider` plugin. No wrapper directory or `docs/superpowers/` tree
is required.

The current implementation is deliberately inert: one `/subauth` command returns
constant help/status text. It does not inspect the environment, call a provider,
load credentials, or modify Hermes configuration. Other subcommands return help.

The planned design adds owner authorization, a host-provider bridge, bounded
pending flows, and model refresh only after the compatible upstream APIs are
qualified. Proposed `security.py`, `chatgpt_auth.py`, `claude_auth.py`, and
`models_refresh.py` modules are deferred until those interfaces are established.
See the feature plan for boundaries and acceptance criteria.

Upstream plugin reference:
[Hermes plugin guide](https://hermesagent.com/docs/developer-guide/plugins)

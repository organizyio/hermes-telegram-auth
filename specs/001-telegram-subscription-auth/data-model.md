# Planned State Model

No state is stored by the current diagnostic scaffold.

A later pending flow may reference: active profile, authorized actor ID, private
chat ID, provider, host-owned opaque flow handle, expiry, and lifecycle status.
Use states `pending`, `completed`, `cancelled`, `expired`, and `failed`; terminal
states cannot transition back to pending. Completion is idempotent and scoped to
all identity fields. Enforce per-owner/provider concurrency bounds.

The host owns credentials and any secret flow material. Never serialize tokens,
passwords, callback URLs, or authorization codes into plugin state. The exact
state backend and host handle contract remain qualification gates.

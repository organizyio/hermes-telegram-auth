# Planned State Model

Diagnostic responses require no credentials. Keep callback state transient.
Associate one opaque action with its original bot, actor, chat, message, action,
expiry and, for sensitive operations, its profile, provider and target. Invalidate
on restart. Never put credential handles or identity fields in button data.

An account belongs to one profile and provider. Address it by a stable host ID.
Names are display labels and may collide. Revalidate the ID and target after
confirmation. Reject stale or ambiguous matches. Hermes owns fallback policy.

A later pending flow must bind a unique attempt ID, effective profile, authorized
actor ID, private chat ID, provider, resolved host-owned credential-target handle,
opaque operation/process handle, expiry, and lifecycle status. Generic login
readiness is not an attempt completion event; completion must be correlated with
the specific host operation and intended target.
Use states `pending`, `completed`, `cancelled`, `expired`, and `failed`; terminal
states cannot transition back to pending or authorize a late credential write. Completion is idempotent and scoped to
all identity fields. Enforce per-owner/provider concurrency bounds.

The host owns credentials and any secret flow material. Never serialize tokens,
passwords, callback URLs, or authorization codes into plugin state. The exact
state backend and host handle contract remain qualification gates.

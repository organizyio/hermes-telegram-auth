# Telegram UX acceptance

Use the [requirements](../spec.md#telegram-ux-requirements) and
[verification guide](../../../docs/verification.md#rich-dashboard-acceptance).
A checked item describes only the named test surface.

- [x] UX-001/002 — Live dashboard and ChatGPT selection. Disabled Claude and Close checked in simulation.
- [x] UX-003/004 — Live phone approval and synthetic clipboard payload and URL checks.
- [x] UX-005/006 — Live keyboard cancellation and automatic completion. Simulated deletion and keyboard removal requests.
- [x] UX-007 — Live refresh and listing with unchanged configuration. Synthetic fallback retention.
- [x] UX-008 — Completed live inference followed by successful actions.
- [x] UX-009 — Synthetic foreign and replayed callback rejection. Live retry after a device-page error.
- [x] UX-010 — Review confirms no account switch or logout control.
- [ ] Confirm clipboard paste, visual keyboard removal and Close on a named phone client. The last runner timed out before Close.
- [ ] Verify expiry and cleanup on each supported client, including a failed message deletion.

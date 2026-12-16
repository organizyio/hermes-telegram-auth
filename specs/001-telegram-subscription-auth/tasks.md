# Tasks: Telegram Subscription Authentication

## Phase 1 — Spec Kit Pilot Scaffold

- [x] T001 Generate the repository from `organizyio/oss-template`.
- [x] T002 Tailor the constitution and record spec, plan, research gates, and contracts.
- [x] T003 Implement flat-root native plugin registration in `__init__.py` and `plugin.yaml` (FR-001/002).
- [x] T004 [US1] Implement fixed help/status with no input echo or side effects in `auth_commands.py` (FR-003).
- [x] T005 [US1] Add diagnostic registration/non-echo tests in `tests/test_plugin.py` (SC-001).
- [x] T006 Wire repository checks and diagnostic tests into CI.

## Phase 2 — Host Qualification

Run T008 and T010 for ChatGPT first. T009 and the Claude portion of T010
gate Claude only. Repeat the common safety and release checks per provider.

- [x] T007 Record the exact Hermes source-research revision and identity interfaces in `research.md`; runtime support remains unqualified.
- [ ] T008 Qualify the ChatGPT adapter on an exact source revision, including scope, cancellation, token-save fencing, and unsupported-revision rejection (FR-006/008); offline CLI effects and missing provider hooks documented in [verification](../../docs/verification.md).
- [ ] T009 Qualify an exact Claude CLI revision, supported non-Telegram remote completion, mandatory target isolation, and attempt-correlated success (FR-005/006/008); URL capture alone is insufficient.
- [ ] T010 Qualify host-owned pool/directory/token precedence and identical effective targets for login, status, logout, refresh, and inference; test two-profile isolation and failure recovery.

## Phase 3 — Authorization and Flow Lifecycle

- [ ] T011 [US2] Implement authorization in `security.py`: stable owner ID, private chat, active profile, fail closed (FR-004/005).
- [ ] T012 [US2] Add denial, wrong-chat, missing/ambiguous effective-profile context, replay, and two-profile tests (SC-002/003).
- [ ] T013 [US2] Implement the bounded lifecycle in `contracts/auth-safety.md`, including attempt-bound completion, stale-success rejection, and cancellation/write fencing (FR-007).

Guard unit tests now cover owner and profile checks, independent scopes,
expiry, replay, restart and cancellation during reauthorization. T011–T013
remain open for trusted host binding and real provider write control.

## Phase 4 — Provider Integration

- [x] T014 [US2] Implemented the first-registration ChatGPT bridge in `chatgpt_auth.py` with success, error, cancellation and expiry checks. See T036–T037 for the supported scope.
- [ ] T015 [US2] Implement the Claude bridge in `claude_auth.py` only after T009/T010; test existing-login false success, concurrent login, callback completion, isolation, and cancellation fencing.
- [ ] T016 [US2] Verify replies/logs/exceptions never contain secrets (FR-009; SC-004).

## Phase 5 — Models and Release

- [ ] T017 [US3] Implement automatic post-login and manual model refresh in `models_refresh.py` with timeout/failure preservation tests (FR-008).
- [ ] T018 Run real private-Telegram and two-profile acceptance on pinned Hermes (SC-002 through SC-005).
- [ ] T019 Publish compatibility, release/support policy, and redacted verification evidence; update README maturity (FR-010).

Do not check off a task based on design text or scaffold checks alone. US1 is the
only implemented user story. Provider actions depend on host qualification.

## Source Research Evidence

- [x] T020 Record ChatGPT source-observed device flow and private API risks; no runtime qualification or live OAuth is claimed.
- [x] T021 Record Claude source inventory, callback limitation, and provider credential precedence; runtime qualification remains open.

## Additional v0.1.0 gates

- [x] T022 Check the pinned native plugin contract on PRs and detect new stable Hermes versions daily. Require manual qualification before enabling sensitive actions.
- [x] T023a Implement a diagnostic menu through the native picker and test private DM scope and cancellation (FR-011).
- [ ] T023b Verify button scope, expiry and replay in a live Telegram chat.
- [ ] T024 Connect sensitive buttons and commands to identical authorized operations. Test parity, changed profiles, wrong bot and missing context.
- [ ] T025 Qualify and implement targeted logout with confirmation, cancellation and preserved selection. Test simultaneous changes and last-account removal (FR-012).
- [ ] T026 Verify real ChatGPT inference, live model discovery and unchanged selection across login, refresh and sign-out. Distinguish stale results from successful discovery (FR-013).

## Later releases

- [ ] T027 [US4] Qualify native account add, list, rename, select, reauthenticate and disconnect. Implement supported actions with stable target IDs and concurrency tests.
- [ ] T028 [US4] Prove strict account selection and opt-in fallback through Hermes, including unavailable and excluded accounts. Expose only enforceable controls (FR-014).
- [ ] T029 [US4] Run two accounts per profile across two isolated profiles and record v0.2.0 acceptance.
- [ ] T030 Complete T009 and T015, repeat core and account checks for Claude, and verify independent provider behavior before v1.0.0 (SC-006).

## Dashboard qualification

- [x] T031 Test dashboard authorization, profile binding, cancellation during exchange, client departure, late cancellation, account status and disconnect with synthetic grants on Hermes v1.0.4. [Result](../../docs/verification.md#dashboard-oauth-on-hermes-v104) blocks plugin use.

## Provider extension qualification

- [x] T032 Compare same-name and separate provider registration, direct synthetic completion, CLI delegation and dashboard dispatch on the pinned host. [Results](../../docs/verification.md#provider-extension-on-hermes-v104) leave T008, T010 and T014 open.
- [x] T033 Investigate [provider-owned ChatGPT sign-in](research.md#provider-owned-chatgpt-sign-in) and [test native grant persistence, rotation, removal and profile inheritance](../../docs/verification.md#provider-owned-storage-on-hermes-v104) offline. Live sign-in remains unverified.
- [x] T034 Exercise first registration, PKCE exchange, OIDC checks, native credential selection, streaming inference and revocation with a [local simulator](../../docs/verification.md#provider-owned-callback-and-exchange).
- [x] T035 Verified [live desktop registration and inference](../../docs/verification.md#live-result-on-2026-12-16) in a disposable Hermes home. The successful session was revoked. Telegram acceptance remains open.

## Telegram integration

- [x] T036 Integrate owner-only commands, native inline choices, cancellable first registration and a scoped Hermes inference check. Verify synthetic Telegram callbacks with a live SSH browser handoff.
- [x] T037 Verified [live Telegram delivery](../../docs/verification.md#live-telegram-result-on-2026-12-16), browser approval over SSH, Hermes inference and session revocation on a dedicated test bot.
- [x] T038 Exercise native device login, cancellation, owner changes, pool selection and scoped inference routing with synthetic Telegram callbacks.
- [x] T039 Confirmed [phone approval and inference](../../docs/verification.md#live-device-result-on-2026-12-16) through the dedicated bot in one run without SSH.
- [x] T040 Add structured rich screens, labeled actions, clipboard and reply keyboard controls, automatic completion and manual refresh. Test replay rejection and fallback catalogs.
- [x] T041 Verified [rich phone sign-in](../../docs/verification.md#live-rich-message-result-on-2026-12-16), cancellation, catalog refresh and inference on the dedicated bot. Clipboard behavior requires operator observation.
- [x] T042 Map the [implemented journeys](../../docs/ux/README.md) to UX-001 through UX-010 and record [client verification gaps](checklists/ux.md).

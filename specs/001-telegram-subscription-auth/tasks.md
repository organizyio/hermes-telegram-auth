# Tasks: Telegram Subscription Authentication

## Phase 1 — Spec Kit Pilot Scaffold

- [x] T001 Generate the repository from `organizyio/oss-template`.
- [x] T002 Tailor the constitution and record spec, plan, research gates, and contracts.
- [x] T003 Implement flat-root native plugin registration in `__init__.py` and `plugin.yaml` (FR-001/002).
- [x] T004 [US1] Implement fixed help/status with no input echo or side effects in `auth_commands.py` (FR-003).
- [x] T005 [US1] Add diagnostic registration/non-echo tests in `tests/test_plugin.py` (SC-001).
- [x] T006 Wire repository checks and diagnostic tests into CI.

## Phase 2 — Host Qualification

- [x] T007 Record the exact Hermes source-research revision and identity interfaces in `research.md`; runtime support remains unqualified.
- [ ] T008 Qualify the ChatGPT adapter on an exact source revision, including scope, cancellation, token-save fencing, and unsupported-revision rejection (FR-006/008); source inventory alone is complete.
- [ ] T009 Qualify an exact Claude CLI revision, supported non-Telegram remote completion, mandatory target isolation, and attempt-correlated success (FR-005/006/008); URL capture alone is insufficient.
- [ ] T010 Qualify host-owned pool/directory/token precedence and identical effective targets for login, status, logout, refresh, and inference; test two-profile isolation and failure recovery.

## Phase 3 — Authorization and Flow Lifecycle

- [ ] T011 [US2] Implement authorization in `security.py`: stable owner ID, private chat, active profile, fail closed (FR-004/005).
- [ ] T012 [US2] Add denial, wrong-chat, missing/ambiguous effective-profile context, replay, and two-profile tests (SC-002/003).
- [ ] T013 [US2] Implement the bounded lifecycle in `contracts/auth-safety.md`, including attempt-bound completion, stale-success rejection, and cancellation/write fencing (FR-007).

## Phase 4 — Provider Integration

- [ ] T014 [US2] Implement the qualified ChatGPT bridge in `chatgpt_auth.py` with success/error/cancel/expiry tests.
- [ ] T015 [US2] Implement the Claude bridge in `claude_auth.py` only after T009/T010; test existing-login false success, concurrent login, callback completion, isolation, and cancellation fencing.
- [ ] T016 [US2] Verify replies/logs/exceptions never contain secrets (FR-009; SC-004).

## Phase 5 — Models and Release

- [ ] T017 [US3] Implement scoped model refresh in `models_refresh.py` with timeout/failure preservation tests (FR-008).
- [ ] T018 Run real private-Telegram and two-profile acceptance on pinned Hermes (SC-002 through SC-005).
- [ ] T019 Publish compatibility, release/support policy, and redacted verification evidence; update README maturity (FR-010).

Do not check off a task based on design text or scaffold checks alone. US1 is the
only implemented user story. The remaining phases depend on host qualification.

## Source Research Evidence

- [x] T020 Record ChatGPT source-observed device flow and private API risks; no runtime qualification or live OAuth is claimed.
- [x] T021 Record Claude source inventory, callback limitation, and provider credential precedence; runtime qualification remains open.

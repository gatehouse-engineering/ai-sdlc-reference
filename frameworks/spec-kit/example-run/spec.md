---
framework: spec-kit
spec_id: "001"
status: approved
risk_tier: high
approved_by: j.alvarez (Payments Eng Lead), r.okafor (Risk & Controls)
approved_at: 2026-12-15
allowed_paths:
  - src/transfers/**
  - src/tests/**
---

# Feature Specification: Idempotency Key for Transfer Creation

**Feature Branch**: `001-add-idempotency-key`

**Created**: 2026-12-12

**Status**: Approved

**Input**: User description: "Clients retry create_transfer after timeouts and sometimes move money twice. Make transfer creation idempotent."

> **Governance header.** The YAML front matter above is the Gatehouse addition to
> the standard Spec Kit template. CI reads `status` and `allowed_paths`, and the
> `gatehouse-audit` extension blocks `/speckit-implement` if either is missing.
> Changing this file needs a new spec-only PR and a new approval.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Safe retry of a transfer (Priority: P1)

A client app times out while creating a transfer and retries with the same
idempotency key. It gets back the original transfer, and no second transfer is created.

**Why this priority**: Duplicate transfers are direct customer financial harm (INC-2291).

**Independent Test**: Submit the same request twice with one key, and assert that one transfer ID comes back with `replayed=True` on the second call.

**Acceptance Scenarios**:

1. **Given** no prior request with key `K`, **When** a client creates a transfer with `K`, **Then** a new transfer is accepted with `replayed=False`.
2. **Given** a completed transfer created with key `K`, **When** the identical request is retried with `K`, **Then** the original `transfer_id` is returned with `replayed=True` and no new transfer exists.

---

### User Story 2 - Reject key reuse with a different payload (Priority: P2)

A buggy client reuses a key for a different amount. The request is rejected
instead of silently returning the wrong transfer.

**Why this priority**: Prevents masking client bugs that could misstate a payment.

**Independent Test**: Create a transfer with key `K`, then retry `K` with a different amount and assert that `IdempotencyConflict` is raised.

**Acceptance Scenarios**:

1. **Given** a transfer created with key `K` for 5,000 cents, **When** `K` is reused for 9,999 cents, **Then** the request fails with `IdempotencyConflict`.

### Edge Cases

- A missing or empty idempotency key is rejected with `ValueError`.
- A zero, negative or non-integer amount is rejected with `ValueError`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST require a non-empty `idempotency_key` on every transfer creation request.
- **FR-002**: System MUST return the original result, flagged `replayed=True`, when a key is reused with an identical payload.
- **FR-003**: System MUST raise `IdempotencyConflict` when a key is reused with a different payload.
- **FR-004**: System MUST represent amounts as positive integer minor units (cents).

### Key Entities

- **TransferResult**: the outcome of a creation request (`transfer_id`, `status`, `replayed`).
- **Idempotency record**: key → (payload fingerprint, original result). In-memory in this reference implementation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The duplicate-transfer rate drops to 0 within 7 days of rollout behind `transfers.v2`.
- **SC-002**: 100% of FR-001 to FR-004 are covered by automated tests that pass in CI.

## Assumptions

- Out of scope: persistent key storage, key TTL, auth changes (`src/auth/**` is protected) and infrastructure.

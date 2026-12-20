---
framework: aidlc
spec_id: "261215-idempotency-key"
status: approved
risk_tier: high
approved_by: j.alvarez (Payments Eng Lead), r.okafor (Risk & Controls)
approved_at: 2026-12-15
allowed_paths:
  - src/transfers/**
  - src/tests/**
---

# Requirements: Idempotency Key for Transfer Creation

> Sample AI-DLC **Requirements Analysis** deliverable. In a real install it lives at
> `aidlc/spaces/default/intents/261215-idempotency-key/inception/requirements-analysis/requirements.md`.
> The YAML front matter is the Gatehouse governance header (see `memory/org.md`, *Change Scope*).
> Humans approved it at the Requirements Analysis gate, and the approval is recorded as `GATE_APPROVED` in `audit.md`.

## Intent

Clients retry `create_transfer` after timeouts, and a retry can move money twice
(INC-2291). Make transfer creation idempotent.

## Functional Requirements

| ID | Requirement |
|---|---|
| FR-1 | Every transfer creation request requires a non-empty `idempotency_key`. |
| FR-2 | Reusing a key with an identical payload returns the original result with `replayed=True`, and creates no new transfer. |
| FR-3 | Reusing a key with a different payload raises `IdempotencyConflict`. |
| FR-4 | Amounts are positive integer minor units (cents). |

## Non-Functional Requirements

- Duplicate-transfer rate of 0 within 7 days of rollout behind `transfers.v2`.
- All FRs are covered by automated tests that pass in CI.

## Regulatory Impact

- Financial transaction flow, `risk_tier: high`, with a second approver from Risk & Controls.
- Maps to SOC 2 CC8.1 and ISO/IEC 27001:2022 A.8.32 through the CI evidence bundle.

## Out of Scope

Persistent key storage, key TTL, authentication changes (`src/auth/**` is protected) and infrastructure.

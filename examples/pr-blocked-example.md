# AI-SDLC Evidence Bundle

| Field | Value |
|---|---|
| Repository | `gatehouse-engineering/ai-sdlc-reference` |
| Pull request | #43 |
| Framework | AWS AI-DLC |
| Head commit | `ca738847244925f762a3d71846664f78c7f5d2a0` |
| Base | `origin/main` @ `f75652db84a56912a9caad276c4f6d0bad6f42b5` |
| Workflow run | https://github.com/gatehouse-engineering/ai-sdlc-reference/actions/runs/12904588 |
| Generated (UTC) | 2026-12-20T05:26:28+00:00 |

## 1. Spec linkage: PASS

- Spec: `frameworks/aidlc/example-run/requirements.md`
- SHA-256: `a0998c1762e98be0755aba390b9159d6fd6bc73ffaa302b7b4262307f8b342ac`
- spec_id: `261215-idempotency-key`
- status: `approved`
- risk_tier: `high`
- approved_by: `j.alvarez (Payments Eng Lead), r.okafor (Risk & Controls)`
- approved_at: `2026-12-15`
- Approval provenance (GitHub): PR #39, approved by j-alvarez, r-okafor

## 2. Change set

| File | + | - |
|---|---:|---:|
| `src/auth/session.py` | 2 | 0 |
| `src/tests/test_handler.py` | 23 | 0 |
| `src/transfers/handler.py` | 36 | 0 |

## 3. Scope guard: FAIL

```text
BLOCKED  src/auth/session.py  [protected path]
ok       src/tests/test_handler.py
ok       src/transfers/handler.py
pre-write-guard: 1 violation(s)
```

## 4. Tests: PASS

| Test | Result | Time (s) |
|---|---|---:|
| `src.tests.test_handler::test_replay_returns_original_transfer` | PASS | 0.000 |
| `src.tests.test_handler::test_key_reuse_with_different_payload_conflicts` | PASS | 0.000 |

## 5. Control mapping

| Control objective | SOC 2 | ISO 27001:2022 | Status |
|---|---|---|---|
| Change traces to an approved, hashed spec | CC8.1 | A.8.32 | PASS |
| AI agent confined to declared scope; governance files protected | CC6.1, CC8.1 | A.8.4, A.5.3 | FAIL |
| Change tested before merge | CC8.1 | A.8.29 | PASS |
| Independent human approval before merge | CC8.1 | A.5.3, A.8.32 | PENDING: enforced by branch protection |

## 6. Gate decision

**BLOCKED**: this PR cannot merge until every FAIL above is resolved and the gate re-runs.

---

<sub>**Sample output** for a simulated PR implementing the AWS AI-DLC example
(`frameworks/aidlc/example-run/`). The agent added a helper to `src/auth/`, a protected path. The
in-session `gatehouse-verify-scope` sensor blocked it, but **a developer overrode the sensor** under
deadline pressure (a logged decision, see `frameworks/aidlc/example-run/audit.md`). The CI gate re-ran
the same guard on the actual diff and blocked the merge anyway. That's the point of the outer loop:
in-session checks can be overridden, and the merge-time gate can't. The SHAs, PR numbers and run ID are
from a scratch repository. All names are fictional.</sub>

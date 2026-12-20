# AI-SDLC Evidence Bundle

| Field | Value |
|---|---|
| Repository | `gatehouse-engineering/ai-sdlc-reference` |
| Pull request | #45 |
| Framework | AWS AI-DLC |
| Head commit | `c1afd884e30475e44ea55745518203ad599f62ce` |
| Base | `origin/main` @ `f75652db84a56912a9caad276c4f6d0bad6f42b5` |
| Workflow run | https://github.com/gatehouse-engineering/ai-sdlc-reference/actions/runs/12905031 |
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
| `src/tests/test_handler.py` | 23 | 0 |
| `src/transfers/handler.py` | 36 | 0 |

## 3. Scope guard: PASS

```text
ok       src/tests/test_handler.py
ok       src/transfers/handler.py
pre-write-guard: all changed paths within policy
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
| AI agent confined to declared scope; governance files protected | CC6.1, CC8.1 | A.8.4, A.5.3 | PASS |
| Change tested before merge | CC8.1 | A.8.29 | PASS |
| Independent human approval before merge | CC8.1 | A.5.3, A.8.32 | PENDING: enforced by branch protection |

## 6. Gate decision

**ELIGIBLE FOR HUMAN REVIEW**: merge still requires an approving review from CODEOWNERS.

---

<sub>**Sample output** for a simulated PR implementing the AWS AI-DLC example
(`frameworks/aidlc/example-run/`). This is the follow-up to the [blocked PR](pr-blocked-example.md):
the out-of-scope `src/auth/` helper was dropped, the `gatehouse-verify-scope` sensor passed without an
override, and the CI gate confirmed the diff stays within the approved `allowed_paths`. Same spec and
same gate as the Spec Kit example, but a different framework. The SHAs, PR numbers and run ID are from a
scratch repository. All names are fictional.</sub>

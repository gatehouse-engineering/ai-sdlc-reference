# AI-SDLC Evidence Bundle

| Field | Value |
|---|---|
| Repository | `gatehouse-engineering/ai-sdlc-reference` |
| Pull request | #42 |
| Framework | GitHub Spec Kit |
| Head commit | `52e36229024116f90fb78ed3dcf17fd576059e50` |
| Base | `origin/main` @ `f75652db84a56912a9caad276c4f6d0bad6f42b5` |
| Workflow run | https://github.com/gatehouse-engineering/ai-sdlc-reference/actions/runs/12904417 |
| Generated (UTC) | 2026-12-20T05:26:27+00:00 |

## 1. Spec linkage: PASS

- Spec: `frameworks/spec-kit/example-run/spec.md`
- SHA-256: `6df2caa790491146c83b0bd2884b78b4e3ac7f2060a79132b380b731bac0d725`
- spec_id: `001`
- status: `approved`
- risk_tier: `high`
- approved_by: `j.alvarez (Payments Eng Lead), r.okafor (Risk & Controls)`
- approved_at: `2026-12-15`
- Approval provenance (GitHub): PR #38, approved by j-alvarez, r-okafor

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

<sub>**Sample output** for a simulated PR implementing the GitHub Spec Kit example
(`frameworks/spec-kit/example-run/`). The agent stayed inside the spec's `allowed_paths`, the
`gatehouse-audit` hooks passed in-session, and the CI gate confirmed it on the actual diff. The PR is
eligible for human review, not auto-merged. The SHAs, PR numbers and run ID are from a scratch
repository. All names are fictional.</sub>

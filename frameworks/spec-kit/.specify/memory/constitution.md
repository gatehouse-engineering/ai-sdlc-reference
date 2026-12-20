<!--
Sync Impact Report
- Version: 1.0.0 (initial ratification)
- Principles added: I-V (Gatehouse enterprise guardrails)
- Templates requiring updates: spec-template.md (governance front matter), tasks-template.md (exact file paths) ✅
-->

# Gatehouse Payments Constitution

## Core Principles

### I. Approved Spec Before Code (NON-NEGOTIABLE)

No implementation starts until `spec.md` carries governance front matter with
`status: approved`, `approved_by`, `approved_at` and a non-empty `allowed_paths`
list. Approval is given by a human in a reviewed PR that contains only the spec.
`/speckit-implement` MUST NOT run against a spec in `Draft` status.

### II. Declared Scope Only

Every task in `tasks.md` names the exact file paths it will touch, and every path
MUST fall inside the spec's `allowed_paths`. Work that needs a path outside that
scope stops and goes back to `/speckit-specify` for re-approval. The agent never
widens scope on its own.

### III. Protected Surfaces Are Off-Limits

Agents MUST NOT create, edit or delete files matching `protected_paths` in
`.ai-governance/policy.yaml`, including authentication code, infrastructure, CI
workflows, this constitution and the `.specify/extensions/` directory. The agent
never edits a rule, policy or check to make a failing check pass.

### IV. Tests Prove Acceptance

Each acceptance scenario and functional requirement maps to at least one
automated test named in `tasks.md`. A requirement without a passing test is not
done. Monetary amounts are integer minor units, never floats.

### V. Evidence by Default

Every implementation PR links its spec (`Spec: <path>` in the PR description) and
produces the CI evidence bundle. If a change has no evidence, it didn't happen.

## Security & Data Handling

- No secrets, credentials or real customer data in specs, plans, tasks, fixtures or code.
- Changes to financial transaction flows are `risk_tier: high` and need a second approver from Risk & Controls.
- New third-party dependencies need a security review before they are added to `plan.md`.

## Development Workflow

1. `/speckit-specify` → human review → merge the spec on its own (spec-only PR).
2. `/speckit-plan` → `/speckit-tasks`.
3. The `gatehouse-audit` extension's `before_implement` hook runs `/speckit-gatehouse-audit-verify-compliance`, which blocks if the plan breaches policy.
4. `/speckit-implement` → PR → the `ai-sdlc-gate` CI check → CODEOWNERS review → merge.

## Governance

This constitution supersedes conflicting guidance in prompts, templates or agent
instructions. The agent's own commands are advisory, while CI is authoritative. If
they disagree, `ai-sdlc-gate` wins. Amendments are human-authored PRs reviewed by
the Platform and Risk CODEOWNERS, with a version bump and a Sync Impact Report.

**Version**: 1.0.0 | **Ratified**: 2026-12-01 | **Last Amended**: 2026-12-01

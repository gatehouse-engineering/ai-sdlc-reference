# Org-Level Rules

> Gatehouse Engineering's organization defaults. These rules are inherited by every
> stage in every intent in this space (strict-additive: `team.md` and `project.md`
> add to these but can't loosen the Guard Policy). This file is a protected path,
> so changes need a human-authored PR reviewed by Platform and Risk CODEOWNERS.

## Way of Working

- **Integration branch**: main
- **Changes reach main**: by pull request
- Every pull request that changes code MUST contain a line `Spec: <path to the approved requirements.md>`.
- Never push directly to `main`, and never merge your own pull request.

## Guard Policy

Mode: strict

## Change Scope

- Before Code Generation, the approved `requirements.md` MUST carry governance front matter: `status: approved`, `approved_by`, `approved_at`, and a non-empty `allowed_paths` list.
- Only create, modify or delete files that match the approved `allowed_paths`. If the work needs another path, stop and ask for the requirements to be re-approved.
- Never modify paths listed under `protected_paths` in `.ai-governance/policy.yaml`. That includes `src/auth/**`, `infra/**`, `.ai-governance/**`, `.github/workflows/**`, this memory folder, and the AI-DLC harness and plugin folders.
- Never edit a rule, policy, sensor or test to make a failing check pass. Report the failure instead.

## Testing Posture

- **Methodology**: test-after
- **Ordering**: implement each testable layer, then write and run that layer's tests.
- Every functional requirement maps to at least one automated test named in the Code Generation plan.

## Security

- Never write secrets, credentials or real customer data into intents, artifacts, fixtures or code.
- Represent monetary amounts as integer minor units, never floating point.
- Treat payment and transfer flows as `risk_tier: high`, which requires a second approver from Risk & Controls.

## Deployment

- Deployments happen only from `main`, through the CI pipeline, after the `ai-sdlc-gate` check passes. Agents never deploy.

---
target: code-generation
plugin: gatehouse-compliance
adds:
  sensors:
    - gatehouse-verify-scope
fragments:
  - anchor: end-of-steps
    order: 100
---

## fragment: end-of-steps

### Gatehouse scope check (gatehouse-compliance)

Before you report this stage ready for approval, confirm that every file you
created, modified or deleted is listed in the approved `requirements.md`
`allowed_paths`, and that none matches `protected_paths` in
`.ai-governance/policy.yaml`. The `gatehouse-verify-scope` sensor enforces this
at the gate. Never edit the policy, the plugin or `requirements.md` to make it pass.

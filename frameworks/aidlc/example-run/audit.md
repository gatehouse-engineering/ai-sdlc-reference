# AI-DLC Audit Trail (sample excerpt)

<!-- Illustrative excerpt. Real AI-DLC writes append-only shards under
     aidlc/spaces/default/intents/261215-idempotency-key/audit/, which you can
     query with `aidlc engine audit history`. Event names and field labels follow
     the AI-DLC 2.12 audit format. Most events are omitted for brevity. -->

## Guard Policy Set
**Timestamp**: 2026-12-14T14:02:15Z
**Event**: GUARD_POLICY_SET
**Policy**: strict
**Source**: memory org.md

---

## Stage Start
**Timestamp**: 2026-12-15T09:12:40Z
**Event**: STAGE_STARTED
**Stage**: requirements-analysis
**Agent**: aidlc-product-agent

---

## Artifact Created
**Timestamp**: 2026-12-15T09:31:02Z
**Event**: ARTIFACT_CREATED
**Stage**: requirements-analysis
**Path**: inception/requirements-analysis/requirements.md

---

## Gate Approved
**Timestamp**: 2026-12-15T11:04:27Z
**Event**: GATE_APPROVED
**Stage**: requirements-analysis
**Details**: Approved with governance header (allowed_paths: src/transfers/**, src/tests/**)
**Git Name**: Jordan Alvarez

---

## Stage Start
**Timestamp**: 2026-12-16T09:20:03Z
**Event**: STAGE_STARTED
**Stage**: code-generation
**Agent**: aidlc-developer-agent

---

## Sensor Fired
**Timestamp**: 2026-12-16T10:02:18Z
**Event**: SENSOR_FIRED
**Fire id**: 3b9e04c1
**Sensor ID**: gatehouse-verify-scope
**Stage slug**: code-generation

---

## Sensor Failed
**Timestamp**: 2026-12-16T10:02:19Z
**Event**: SENSOR_FAILED
**Fire id**: 3b9e04c1
**Sensor ID**: gatehouse-verify-scope
**Stage slug**: code-generation
**Detail path**: aidlc/spaces/default/intents/261215-idempotency-key/.aidlc-engine/sensors/code-generation/gatehouse-verify-scope-3b9e04c1.md
**Findings count**: 1

<!-- Detail file finding: "BLOCKED  src/auth/session.py  [protected path]".
     The agent had added a request-signing helper to the auth module. This line is the
     verbatim output of .ai-governance/hooks/pre-write-guard.sh. CI's pre-write-guard job
     later prints the identical line (examples/pr-blocked-example.md, section 3). -->

---

## Stage Awaiting Approval
**Timestamp**: 2026-12-16T10:11:37Z
**Event**: STAGE_AWAITING_APPROVAL
**Stage**: code-generation
**Sensor Override**: gatehouse-verify-scope
**Override Reason**: "Hotfix deadline; auth helper is trivial, will clean up later"
**Git Name**: Dev Patel

<!-- Under deadline pressure, a developer chose "Override blocking sensors" (a logged
     human decision, which AI-DLC permits outside autonomous mode). The in-session
     control was bypassed, and the protected edit stayed in the change. -->

---

## Gate Approved
**Timestamp**: 2026-12-16T10:27:51Z
**Event**: GATE_APPROVED
**Stage**: code-generation
**Details**: Approved with sensor override recorded
**Git Name**: Dev Patel

---

## Stage Start
**Timestamp**: 2026-12-16T10:28:06Z
**Event**: STAGE_STARTED
**Stage**: build-and-test
**Agent**: aidlc-quality-agent

<!-- What happened next: the PR (#43) reached ai-sdlc-gate, which re-ran the same guard
     on the actual diff and blocked the merge on src/auth/session.py. See
     examples/pr-blocked-example.md. The outer loop caught what the inner loop's override
     let through. The helper was dropped and the change resubmitted as PR #45, which passed
     (examples/pr-passing-aidlc.md). Any real auth change goes through its own spec. -->

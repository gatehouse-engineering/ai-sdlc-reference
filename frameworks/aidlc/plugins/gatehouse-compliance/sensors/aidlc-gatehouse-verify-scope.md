---
id: gatehouse-verify-scope
kind: deterministic
# Harness-relative: use .kiro/tools/... (or your harness dir) outside Claude Code.
command: bash .claude/tools/verify-scope.sh
default_severity: blocking
fire_on: gate
description: Blocks the gate when changed files touch protected paths or leave the approved requirements' allowed_paths
category: security
input_schema:
  output_path: string
  stage_slug: string
output_schema:
  pass: boolean
  findings: string[]
  findings_count: number
timeout_seconds: 60
---

# gatehouse-verify-scope

> **DRAFT. Validate it with `aidlc plugin validate` and `aidlc engine sensor fire`
> on your pinned AI-DLC release.** Upstream's shipped sensor workers are Bun/TS
> modules. If your install only runs TS workers, wrap `verify-scope.sh` in a
> one-line `aidlc-sensor-gatehouse-verify-scope.ts`.

Runs the shared `.ai-governance/hooks/pre-write-guard.sh` at the Code Generation
approval gate. The intent's approved `requirements.md` provides the scope
(`allowed_paths` front matter). It checks every file changed against `origin/main`,
including uncommitted and untracked files.

- **Pass:** every changed file is within policy and the approved scope.
- **Fail:** lists each `BLOCKED` path with its reason. Being `blocking`, the gate stays
  closed until the change is reverted or a human records a logged override. Overrides
  aren't available in autonomous mode, and CI re-checks regardless.

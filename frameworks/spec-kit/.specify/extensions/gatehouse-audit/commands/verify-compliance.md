---
description: "Block implementation when the spec is unapproved or tasks touch paths outside policy"
scripts:
  sh: scripts/check-policy.sh
---

# Verify Compliance (gatehouse-audit)

Deterministic compliance check for the current feature. It runs automatically
before and after `/speckit-implement` (extension hooks), and you can run it by hand at any time.

## User Input

$ARGUMENTS

## Steps

1. **Resolve the feature directory.** Use the path in the user input if one is
   given (for example `specs/001-add-idempotency-key`). Otherwise use the feature
   directory that the current `/speckit-tasks` or `/speckit-implement` run is working in.
2. **Run the check.** Run `{SCRIPT} <feature-dir>` before implementation, and
   `{SCRIPT} <feature-dir> --diff` after implementation.
3. **Obey the exit code.**
   - Exit `0`: report `gatehouse-audit: PASS` and continue.
   - Any other exit code: **STOP.** Don't write or change any code. Show every
     `BLOCKED` / `FAIL` line exactly as printed and tell the user which approval is
     needed: a spec re-approval for scope, or a human-authored PR for protected paths.

## Hard rules

- Never edit `.ai-governance/`, `.specify/`, the constitution, or the spec's
  `allowed_paths` to make this check pass.
- Never skip or summarize away a failure. This command is advisory inside the
  agent session, and the same guard runs again in CI (`ai-sdlc-gate`), where it
  can't be bypassed.

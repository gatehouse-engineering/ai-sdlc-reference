# Contributing

Thanks for your interest! This repo is a reference implementation, so it follows
the same rules it demonstrates. Its own gate checks every PR.

## What kinds of PRs are welcome

| Change | Welcome? | What the gate expects |
|---|---|---|
| Docs, typos, clarifications (Markdown only) | Yes | A docs-only PR: spec linkage is N/A, and the guard and review still run |
| Framework blueprints (`frameworks/`) | Yes, open an issue first | CODEOWNERS review is required. Markdown-only changes pass the gate as docs-only; changes to scripts or manifests are merged by a maintainer via [break-glass](#break-glass-changing-the-governance-layer) |
| Governance layer (`.ai-governance/`, `.github/workflows/`, `CODEOWNERS`) | Open an issue first | Always fails the gate by design, and only maintainers merge via break-glass |

### Blueprint changes we'd love

The blueprints in `frameworks/aidlc/` and `frameworks/spec-kit/` show how to plug each
framework into the shared gate. Useful contributions include:

- **Keeping up with upstream:** a new AI-DLC or Spec Kit release changes a file format,
  sensor contract or hook name.
- **Supporting another agent tool:** for example, Kiro or Codex paths instead of Claude's
  (`.kiro/tools/` rather than `.claude/tools/`).
- **Fixing bugs** in the sensor (`verify-scope.sh`) or hook (`check-policy.sh`) scripts.
- **Extending the AI-DLC plugin** (`frameworks/aidlc/plugins/gatehouse-compliance/`):
  new sensors or stage contributions (for example a check at Build and Test), or the
  one-line TypeScript worker wrapper for installs that only run TS sensors. The Spec Kit
  extension (`gatehouse-audit`) welcomes the same kind of additions. Keep plugins
  strict-additive: never edit AI-DLC `core/`.
- **Adding a third framework:** a new `frameworks/<name>/` blueprint that calls the same
  `.ai-governance/hooks/pre-write-guard.sh` and `policy.yaml`.

Please open an issue first describing the change and the framework version you tested against.

## The spec-first flow

1. **Spec PR (docs-only).** Add or change a spec, for example in the Spec Kit format
   under `frameworks/spec-kit/example-run/`, with governance front matter:
   `status: approved`, `approved_by`, `allowed_paths`. It gets reviewed and merged on its own.
2. **Implementation PR.** Put `Spec: <path-to-spec.md>` in the PR description. The PR
   template has the line. Only touch files inside the spec's `allowed_paths`.
3. **The gate runs four checks:** `spec-linkage`, `pre-write-guard`, `pytest`,
   `evidence-bundle`. The evidence bundle appears in the job summary and as an artifact.
4. **CODEOWNERS review and merge.**

Run these locally before you push:

```bash
pip install -r requirements-dev.txt && pytest
.ai-governance/hooks/pre-write-guard.sh --spec <your-spec.md> <changed files...>
```

## Break-glass: changing the governance layer

Files in `protected_paths` (`.ai-governance/**`, `.github/workflows/**`,
`.github/CODEOWNERS`) are blocked for **everyone**, humans included. That's the
point: the rules can't be changed by the thing they govern. To change them:

1. A maintainer opens a human-authored PR that explains why.
2. The `pre-write-guard` check fails, as expected.
3. A second reviewer, where available, reviews the diff.
4. A maintainer on the ruleset **bypass list** merges it. GitHub records the
   bypass in the repository's audit log, and that record is the evidence.

The same process applies to **Dependabot PRs** that bump the pinned actions in
`.github/workflows/`. They fail the gate by design, and a maintainer reviews the new
commit SHA and merges via break-glass. It also applies to **blueprint script and
manifest changes** in `frameworks/`, which no example spec's `allowed_paths` covers.

## Code of conduct

Be kind and constructive. We're all trying to make AI-assisted engineering safer.

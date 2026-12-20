# GitHub Spec Kit blueprint

How to wire [GitHub Spec Kit](https://github.com/github/spec-kit) into the
shared, framework-agnostic gate in [`.ai-governance/`](../../.ai-governance/) and
[`ai-sdlc-gate.yml`](../../.github/workflows/ai-sdlc-gate.yml). Authored against
Spec Kit **1.5.x** `main` (Dec 2026). Re-test on upgrade.

## Before you start: install Spec Kit itself

This blueprint is an add-on and doesn't include Spec Kit. Install and learn the framework from its own project first:

- **Repo:** [github/spec-kit](https://github.com/github/spec-kit)
- **Docs:** [github.github.io/spec-kit](https://github.github.io/spec-kit/)
- **Install:** [Installation](https://github.github.io/spec-kit/installation.html) · [adding Spec Kit to an existing project](https://github.github.io/spec-kit/how-to/existing-projects.html)

At the time of writing, you need Python 3.11+, [uv](https://docs.astral.sh/uv/) and a supported coding agent. Then run `uv tool install specify-cli` and `specify init <project> --integration <agent>`. Upstream is the source of truth, so follow their docs for current commands.

The [Try it](#try-it) section below doesn't need Spec Kit installed.

## Inner loop vs. outer loop

| | Inner loop (in the agent session) | Outer loop (in CI) |
|---|---|---|
| Where | Constitution + the `gatehouse-audit` extension hooks | GitHub Actions, as a required status check |
| What enforces scope | `before_implement` / `after_implement` hooks run `check-policy.sh` | `pre-write-guard.sh` on the PR diff |
| Can the agent bypass it? | Yes, in principle. Hooks and the constitution are instructions the agent follows | No, once its checks are required and only break-glass maintainers can bypass (and every bypass is logged) |
| Evidence | Git history of `spec.md` / `tasks.md` | `evidence-bundle.md` artifact |

Spec Kit governance is **convention-driven**, so the outer loop matters more here than with AI-DLC. The extension catches problems early, and CI is what actually enforces them.

## What's here

| Path | Spec Kit concept | Purpose |
|---|---|---|
| `.specify/memory/constitution.md` | Constitution (`/speckit-constitution`) | Five enterprise principles: approved spec first, declared scope, protected surfaces, tests prove acceptance, evidence by default |
| `.specify/extensions/gatehouse-audit/extension.yml` | Extension manifest | `id`, semver, `speckit_version`, one command, mandatory `before_implement` and `after_implement` hooks |
| `.specify/extensions/gatehouse-audit/gatehouse-audit-config.yml` | Extension config | Points at the shared policy and guard (version-controlled) |
| `.specify/extensions/gatehouse-audit/commands/verify-compliance.md` | Slash command | `/speckit-gatehouse-audit-verify-compliance`: run the check, then stop on any failure |
| `.specify/extensions/gatehouse-audit/scripts/check-policy.sh` | Command script (`{SCRIPT}`) | Checks the spec is approved, the paths `tasks.md` plans are in scope, and (with `--diff`) the actual changes |
| `example-run/spec.md` | `/speckit-specify` output | Spec Kit template plus the governance front matter (`status`, `allowed_paths`) |
| `example-run/tasks.md` | `/speckit-tasks` output | Tasks naming exact file paths, which `check-policy.sh` verifies |

## Flow

```text
/speckit-constitution → /speckit-specify → human review → merge spec (docs-only PR)
  → /speckit-plan → /speckit-tasks
  → [before_implement] /speckit-gatehouse-audit-verify-compliance   (blocks if the plan breaches policy)
  → /speckit-implement
  → [after_implement]  verify-compliance --diff                     (blocks if the changes breach policy)
  → PR with "Spec: specs/001-…/spec.md" → ai-sdlc-gate → CODEOWNERS → merge
```

See the resulting evidence bundle: [`examples/pr-passing-spec-kit.md`](../../examples/pr-passing-spec-kit.md).

## Try it

```bash
# Pre-implementation check on the example (spec approved + planned paths in scope)
frameworks/spec-kit/.specify/extensions/gatehouse-audit/scripts/check-policy.sh frameworks/spec-kit/example-run
# -> gatehouse-audit: PASS - spec approved, plan and changes within policy
```

## Install into a real project

```bash
cp -R ai-sdlc-reference/.ai-governance ai-sdlc-reference/.github .
cp -R ai-sdlc-reference/frameworks/spec-kit/.specify/extensions/gatehouse-audit .specify/extensions/
# or: specify extension add --dev ./path/to/gatehouse-audit
# Merge the constitution principles into .specify/memory/constitution.md via /speckit-constitution
```

Then add the governance front matter (from `example-run/spec.md`) to your spec template, so every `/speckit-specify` run produces it.

## Caveats

- Hooks run inside the agent session, so they're only as reliable as the agent. CI is the backstop.
- `check-policy.sh` finds planned paths from backticked paths in `tasks.md` (Spec Kit's template asks for exact paths). If a task doesn't name its files, the check can't see what it will touch.

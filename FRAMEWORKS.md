# Framework comparison: AWS AI-DLC vs. GitHub Spec Kit

A neutral, one-page orientation. Both are good at shaping **what an AI agent
intends to do**. Neither, on its own, is a merge-time control that proves **what
the agent actually did**. This repo adds that outer loop once, and both
frameworks plug into it.

> Snapshot from each project's docs as of **December 2026** (AI-DLC 2.12.0, Spec Kit 1.5.x).
> Both release often, so re-verify before you rely on any row.
>
> **What's native and what's ours:** the shared gate (`.ai-governance/policy.yaml`, the guard, the
> evidence bundle) is a Gatehouse convention that **neither framework reads natively**. It plugs in
> through each framework's own extension points: an AI-DLC plugin sensor and a Spec Kit extension.
> The reference CI runs on GitHub Actions, and the pattern ports to any platform with server-side required checks.

| | **AWS AI-DLC** ([awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows)) | **GitHub Spec Kit** ([github/spec-kit](https://github.com/github/spec-kit)) |
|---|---|---|
| **What it is** | A full, governed lifecycle engine: Ideation → Inception → Construction → Operation, with stages, agents and scopes | A spec-driven development toolkit: constitution → specify → plan → tasks → implement |
| **Weight** | Heavy and comprehensive. Scopes trim it per kind of work | Medium. A handful of slash commands and templates |
| **Best fit** | Regulated or brownfield work that needs approval gates and a native audit trail | GitHub-native teams that want structure with low adoption cost |
| **Human approval** | First-class engine gates. Guard Policy `strict` reopens an approval when its inputs change | Convention: humans review the artifacts between commands |
| **Deterministic checks (in session)** | **Sensors**: write- or gate-fired, advisory or **blocking** at gates | **Extension hooks** (`before_implement`, …) that run commands and scripts |
| **Extension model** | Plugins (stages, sensors, contributions, scopes, knowledge), strict-additive, never editing `core/` | Extensions (`extension.yml`, commands, hooks, config) and presets |
| **Native audit trail** | Yes: per-intent `aidlc-state.md` plus append-only `audit/` shards, with approver Git Name | Git history of `spec.md`, `plan.md` and `tasks.md` |
| **Where enforcement really lives** | In the agent harness and engine. The docs call the write guard "a guardrail, not a security boundary" | In agent instructions. Hooks are steps the agent is asked to run |

## Enterprise auditability gaps (both frameworks)

| Gap | AI-DLC | Spec Kit | Closed here by |
|---|---|---|---|
| Nothing enforces anything at **merge time** | Session-only | Session-only | `ai-sdlc-gate.yml` as a required check |
| The spec isn't bound to the merged commit | Approval is in the audit log, not the PR | No binding | Spec SHA-256 + `Spec:` linkage in the evidence bundle |
| The agent can edit its own rules | Memory and plugin files are just files | The constitution and extensions are just files | `protected_paths` covers both frameworks' rule folders |
| No path-scope limit on code | Not built in | Not built in | `allowed_paths` in the spec + `pre-write-guard.sh` |
| "Approved by" is typed text | The Git Name comes from `git config` and isn't proof of identity | Free text | GitHub reviewer provenance from the spec's PR |
| No auditor-ready artifact | Raw audit shards | None | Per-PR evidence bundle mapped to SOC 2 / ISO 27001 |

## How they plug into the shared gate

| Shared contract | AI-DLC | Spec Kit |
|---|---|---|
| Approved spec with `status` + `allowed_paths` | Front matter on `requirements.md` (approved at the Requirements Analysis gate) | Front matter on `spec.md` |
| In-session scope check | `gatehouse-verify-scope` blocking gate sensor | `gatehouse-audit` `before_implement` / `after_implement` hooks |
| Rules the agent reads | `aidlc/spaces/<space>/memory/org.md` | `.specify/memory/constitution.md` |
| Merge-time enforcement | `ai-sdlc-gate.yml` (identical) | `ai-sdlc-gate.yml` (identical) |
| Evidence | Same bundle format, with Framework = AWS AI-DLC | Same bundle format, with Framework = GitHub Spec Kit |

**Choosing a framework:** use AI-DLC where you need engine-enforced gates and a native audit trail, and Spec Kit where adoption cost matters more. A mixed estate works too, because both produce the same evidence at merge time.

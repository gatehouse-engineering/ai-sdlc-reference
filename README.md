# AI-SDLC Reference: one governance gate for AWS AI-DLC and GitHub Spec Kit

[![ai-sdlc-gate](https://github.com/gatehouse-engineering/ai-sdlc-reference/actions/workflows/ai-sdlc-gate.yml/badge.svg)](https://github.com/gatehouse-engineering/ai-sdlc-reference/actions/workflows/ai-sdlc-gate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

This is a copyable pattern for letting AI coding agents work in **regulated codebases**.
Whichever spec-driven framework your teams use, the controls are deterministic,
and every PR produces SOC 2 / ISO 27001-oriented evidence.

**See the result first:** one gate, same evidence format for both frameworks:

| Example PR | Framework | Gate result |
|---|---|---|
| [Passing: Spec Kit](examples/pr-passing-spec-kit.md) | GitHub Spec Kit | ✅ Eligible for human review |
| [Blocked: AI-DLC](examples/pr-blocked-example.md) | AWS AI-DLC | ⛔ Blocked: the in-session sensor was overridden, CI caught the `src/auth/` edit |
| [Passing: AI-DLC](examples/pr-passing-aidlc.md) | AWS AI-DLC | ✅ Eligible for human review (the same change, redone in scope) |

## The 60-second version

- **Frameworks shape intent.** [AWS AI-DLC](frameworks/aidlc/) and [GitHub Spec Kit](frameworks/spec-kit/) guide the agent from an approved spec to code (the inner loop).
- **The gate proves behaviour.** One framework-agnostic outer loop, [`.ai-governance/`](.ai-governance/) plus [`ai-sdlc-gate.yml`](.github/workflows/ai-sdlc-gate.yml), checks every PR the same way:
  1. **spec-linkage:** the PR cites an approved spec that's already merged and unchanged.
  2. **pre-write-guard:** no protected paths, nothing outside the spec's `allowed_paths`.
  3. **pytest:** the tests pass.
  4. **evidence-bundle:** a Markdown artifact binds the spec hash, diff, guard result, tests and approvers to the commit.
- **The same guard runs in both loops.** The AI-DLC sensor and the Spec Kit hook both call `pre-write-guard.sh` with the same `policy.yaml`, so what passes in the session is exactly what passes in CI.

```mermaid
flowchart LR
  subgraph inner["Inner loop · in the agent session (advisory)"]
    direction TB
    A["AWS AI-DLC<br/>requirements.md approved at gate<br/>gatehouse-verify-scope sensor"]
    S["GitHub Spec Kit<br/>spec.md + constitution<br/>gatehouse-audit hooks"]
  end
  P[".ai-governance/<br/>policy.yaml + pre-write-guard.sh"]
  subgraph outer["Outer loop · ai-sdlc-gate (required check)"]
    direction TB
    L[spec-linkage] --> G[pre-write-guard] --> T[pytest] --> E[evidence-bundle]
  end
  A -- PR --> L
  S -- PR --> L
  A -. same guard .-> P
  S -. same guard .-> P
  G -. same guard .-> P
  E --> H["CODEOWNERS review → merge"]
```

## Repo map

| Path | What it is |
|---|---|
| [`FRAMEWORKS.md`](FRAMEWORKS.md) | A neutral comparison of AWS AI-DLC and GitHub Spec Kit, and the gaps this gate closes |
| [`.ai-governance/policy.yaml`](.ai-governance/policy.yaml) | Protected paths, allowed paths, framework record paths, required checks |
| [`.ai-governance/hooks/pre-write-guard.sh`](.ai-governance/hooks/pre-write-guard.sh) | The deterministic path and scope guard, shared by every loop |
| [`.ai-governance/evidence-generator.py`](.ai-governance/evidence-generator.py) | The evidence bundle generator (standard library only) |
| [`.github/workflows/ai-sdlc-gate.yml`](.github/workflows/ai-sdlc-gate.yml) | The PR gate |
| [`frameworks/aidlc/`](frameworks/aidlc/) | AI-DLC blueprint: plugin with a blocking gate sensor, space rules and knowledge, example run |
| [`frameworks/spec-kit/`](frameworks/spec-kit/) | Spec Kit blueprint: constitution, `gatehouse-audit` extension, example run |
| [`examples/`](examples/) | Real generator output: a passing Spec Kit PR, plus a blocked AI-DLC PR and its passing redo |
| [`src/`](src/) | A dummy transfers handler and tests, so the badge reflects a real build |

## Try it locally

```bash
pip install -r requirements-dev.txt && pytest                       # 2 passing tests

# The shared guard: protected path blocked, in-scope file ok
.ai-governance/hooks/pre-write-guard.sh --spec frameworks/spec-kit/example-run/spec.md \
  src/transfers/handler.py src/auth/session.py

# The Spec Kit extension check: approved spec + planned paths in scope
frameworks/spec-kit/.specify/extensions/gatehouse-audit/scripts/check-policy.sh frameworks/spec-kit/example-run
```

To see the in-session gate work in a real AI-DLC run, follow the [AI-DLC end-to-end test](frameworks/aidlc/E2E-TEST.md).

To open an implementation PR, put a line like `Spec: frameworks/spec-kit/example-run/spec.md` in the description.
The PR template includes it. PRs that only change Markdown are docs-only, so spec linkage shows as N/A, and they still run the guard and need human review.
See [CONTRIBUTING.md](CONTRIBUTING.md) for the full flow.

## How this fits your tools

**New to the frameworks?** This repo doesn't include them. Start with their own projects:

| Framework | Repo | Docs and install |
|---|---|---|
| AWS AI-DLC | [awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows) | [Docs](https://awslabs.github.io/aidlc-workflows/) · [Quick Start](https://github.com/awslabs/aidlc-workflows#quick-start) |
| GitHub Spec Kit | [github/spec-kit](https://github.com/github/spec-kit) | [Docs](https://github.github.io/spec-kit/) · [Installation](https://github.github.io/spec-kit/installation.html) |

- **`policy.yaml` is a Gatehouse convention, not a framework feature.** Neither AWS AI-DLC nor GitHub Spec Kit reads it natively. Each reaches it through its own extension point (an AI-DLC sensor, a Spec Kit extension), and CI reads it directly.
- **The frameworks guide, and the gate verifies.** The in-session checks give the agent fast feedback but can be overridden or skipped. The CI gate re-checks the actual diff at merge time, so compliance never depends on trusting the agent or the tool.
- **It's built on GitHub, and the pattern is portable.** This reference uses GitHub Actions and branch rulesets. The guard, policy, evidence format and framework blueprints are plain files, so they port to any platform with server-side required checks: GitLab merge request pipelines, Azure DevOps branch policies, Bitbucket merge checks. A local git hook alone isn't enough, because `--no-verify` skips it.

## Adopting it

1. Copy `.ai-governance/`, `.github/workflows/ai-sdlc-gate.yml` and `requirements-dev.txt`. In `policy.yaml`, delete the entries marked `[this-repo]` and adjust the globs to your folders.
2. **Make it non-bypassable.** On `main`, add a branch ruleset that requires all four checks (`spec-linkage`, `pre-write-guard`, `pytest`, `evidence-bundle`) and CODEOWNERS review. Limit the bypass list to your break-glass maintainers, and GitHub logs every bypass.
3. Add a `CODEOWNERS` file assigning `.ai-governance/`, `.github/workflows/` and your framework rule folders to a platform or risk team. This repo's [CODEOWNERS](.github/CODEOWNERS) is a starting point.
4. Wire in your framework: follow the [AI-DLC](frameworks/aidlc/README.md) or [Spec Kit](frameworks/spec-kit/README.md) blueprint.

## Limitations

- **This is a reference, not a product.** The YAML parsing is minimal (top-level lists only), and the AI-DLC sensor is a draft to validate on your pinned release.
- **Path controls limit where code changes, not whether it's correct.** Tests and human review are still the primary quality controls.
- **The guard blocks everyone, not just AI.** Governance changes, including Dependabot bumps to the pinned actions, go through a documented [break-glass process](CONTRIBUTING.md#break-glass-changing-the-governance-layer).
- **Control mappings are illustrative.** Confirm them with your auditor.

## Disclaimer

This is an independent project by Gatehouse Engineering. It isn't affiliated with, endorsed by or sponsored by Amazon Web Services or GitHub. "AWS", "AI-DLC", "GitHub" and "Spec Kit" are used only to refer to those projects. All people, approvals, incidents (such as `INC-2291`) and organizations in the samples are fictional.

## License

MIT. See [LICENSE](LICENSE). Borrow the pattern freely. Security issues: see [SECURITY.md](SECURITY.md).

---

Built and maintained by **Gatehouse Engineering**. Issues and PRs are welcome.
